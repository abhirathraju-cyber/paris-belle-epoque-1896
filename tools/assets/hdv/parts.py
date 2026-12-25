"""Statues and ornaments of the Hotel de Ville, carved as distance fields and turned into meshes (numpy, skimage). No portraits: a small set of types.
Run: py parts.py <out dir> [names]. Each part becomes <name>.raw (counts, P, N, I), then thin.mjs makes <name>.near and <name>.far, metres, origin at the foot, front to +z."""
import sys, math, os, zlib
import numpy as np
from skimage.measure import marching_cubes
V = lambda *a: np.array(a, 'f4')
def ln(p): return np.sqrt((p * p).sum(-1))
def cap(p, a, b, r0, r1=None):
    """tapered bar with round ends"""
    a, b = V(*a), V(*b); r1 = r0 if r1 is None else r1; d = b - a; t = np.clip(((p - a) @ d) / (d @ d), 0, 1); return ln(p - a - t[..., None] * d) - (r0 + (r1 - r0) * t)
def ell(p, c, r): q = (p - V(*c)) / V(*r); k = ln(q); return (k - 1) * min(r) * np.where(k < 1, 1, .5 + .5 / np.maximum(k, 1))
def box(p, c, h, r=.01, rot=None):
    q = p - V(*c); q = q @ rot if rot is not None else q; q = np.abs(q) - V(*h) + r; return ln(np.maximum(q, 0)) + np.minimum(q.max(-1), 0) - r
def U(*d):
    o = d[0]
    for x in d[1:]: o = np.minimum(o, x)
    return o
def S(k, *d):
    o = d[0]
    for x in d[1:]: h = np.clip(.5 + .5 * (x - o) / k, 0, 1); o = x + (o - x) * h - k * h * (1 - h)
    return o
def I_(a, b): return np.maximum(a, b)
def ry(a): c, s = math.cos(a), math.sin(a); return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]], 'f4')
def rz(a): c, s = math.cos(a), math.sin(a); return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]], 'f4')
def rx(a): c, s = math.cos(a), math.sin(a); return np.array([[1, 0, 0], [0, c, -s], [0, s, c]], 'f4')
sm = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
ridge = lambda x: 1 - 2 * np.abs(np.sin(x * .5)) ** .7              # sharp valleys, round backs: hanging cloth
def warp(p, s, k): return np.sin(p[..., 0] * s + 1.3 * np.sin(p[..., 1] * s * .7 + k)) * .5 + np.sin(p[..., 2] * s * 1.1 + p[..., 1] * s * .4 + k * 2) * .5

def head(p, c, turn=0, hair='short', beard=0, tilt=0):
    q = (p - V(*c)) @ ry(turn) @ rx(tilt); d = S(.03, ell(q, (0, .02, 0), (.078, .105, .095)), ell(q, (0, -.05, .025), (.055, .065, .06)))
    d = S(.012, d, cap(q, (0, .012, .088), (0, -.018, .112), .011, .016)); d = S(.02, d, ell(q, (0, .032, .076), (.055, .012, .022)))
    d = np.maximum(d, -ell(q, (.03, .008, .097), (.017, .012, .016))); d = np.maximum(d, -ell(q, (-.03, .008, .097), (.017, .012, .016))); d = S(.01, d, ell(q, (0, -.047, .083), (.025, .009, .014)))
    curl = (np.sin(q[..., 0] * 95 + 2 * np.sin(q[..., 1] * 60)) * np.sin(q[..., 1] * 85 + np.sin(q[..., 2] * 70))) * .012
    if hair == 'short': d = S(.012, d, np.maximum(ell(q, (0, .05, -.022), (.105, .108, .118)), -(q[..., 1] - .035 + .75 * q[..., 2])) - curl)
    if hair == 'long': d = S(.015, d, np.maximum(S(.03, ell(q, (0, .045, -.02), (.108, .112, .116)), ell(q, (.09, -.07, -.015), (.045, .12, .065)), ell(q, (-.09, -.07, -.015), (.045, .12, .065)), ell(q, (0, -.06, -.07), (.1, .14, .06))), -(q[..., 1] + .35 - .33 * (1 - np.clip(q[..., 2] * 14, 0, 1)) - np.abs(q[..., 0]) * 4)) - curl)
    if hair == 'bun': d = S(.012, d, np.maximum(ell(q, (0, .05, -.025), (.106, .1, .115)), -(q[..., 1] - .025 + .7 * q[..., 2])) - curl * .8, ell(q, (0, .03, -.145), (.055, .055, .05)))
    if hair == 'mural':      # a city: the crown of walls and towers
        d = S(.015, d, ell(q, (0, .02, -.04), (.095, .11, .09)) - curl, ell(q, (.05, -.12, -.06), (.04, .1, .04)), ell(q, (-.05, -.12, -.06), (.04, .1, .04))); r = np.hypot(q[..., 0], q[..., 2] + .01); a = np.arctan2(q[..., 0], q[..., 2]); d = U(d, np.maximum(np.abs(r - .085) - .016, np.abs(q[..., 1] - .125) - .035 - .022 * (np.cos(a * 6) > .1)))
    if hair == 'cap': d = U(d, np.maximum(ell(q, (0, .06, -.01), (.125, .05, .12)), -(q[..., 1] - .05)), S(.02, ell(q, (.03, .1, -.02), (.09, .05, .09)), ell(q, (0, .0, -.04), (.088, .1, .08))))
    if beard: d = S(.015, d, ell(q, (0, -.09 - .03 * beard, .055), (.05, .06 + .03 * beard, .04)) - curl)
    return d
def body(p, wide=1., lean=0.):
    """trunk and neck, 1.8 m tall figure"""
    x = p.copy(); x[..., 0] -= lean * sm(.9, 1.5, p[..., 1]); return S(.06, ell(x, (0, 1.32, .0), (.185 * wide, .2, .125)), ell(x, (0, 1.12, .01), (.15 * wide, .18, .115)), ell(x, (0, .97, -.005), (.17 * wide, .14, .13)), cap(x, (-.16 * wide, 1.44, -.01), (.16 * wide, 1.44, -.01), .062), cap(x, (0, 1.45, 0), (0, 1.6, .015), .056, .05))
def arm(p, sh, el, ha, r=.05, sleeve=0):
    d = S(.02, cap(p, sh, el, r * 1.15, r * .85), cap(p, el, ha, r * .85, r * .55)); h = V(*ha) + (V(*ha) - V(*el)) / np.linalg.norm(V(*ha) - V(*el)) * .05; d = S(.015, d, ell(p, h, (.036, .046, .036)))
    if sleeve: m = V(*el) + (V(*ha) - V(*el)) * .55; f = np.sin((p @ V(9, 31, 14)) * 2.2) * .008; d = S(.02, d, cap(p, sh, el, r * 1.45, r * 1.5) + f, cap(p, el, m, r * 1.45, r * (1.3 + sleeve)) + f)
    return d
def leg(p, hip, kn, an, toe, r=.08): return S(.025, cap(p, hip, kn, r, r * .62), cap(p, kn, an, r * .66, r * .42), cap(p, an, toe, .036, .03))
def robe(p, top=1.1, wide=.235, waist=.165, folds=11, amp=.03, seed=0, knee=None, low=.0):
    """cloth from the waist to the ground, its folds hanging from hip and knee"""
    y = p[..., 1]; t = np.clip((top - y) / top, 0, 1); x, z = p[..., 0], p[..., 2]; a = np.arctan2(x, z); r = waist + (wide - waist) * t ** .75; e = np.hypot(x, z * 1.22)
    w = seed + 1.1 * np.sin(y * 2.3 + seed) + .5 * np.sin(a * 2 + seed); f = ridge(a * folds * .5 + w * 2) * .6 + ridge(a * folds * .5 * 1.7 + w * 3 + 1) * .4; d = (e - r - amp * (.15 + t) * f) * .72
    if knee is not None: d = S(.09, d, ell(p, knee, (.085, .3, .1)))
    return np.maximum(np.maximum(d, y - top), low - y)
def mantle(p, core, off=.035, dirn=(.75, .9, .2), n=30, amp=.017, seed=0.):
    """a cloak laid over a shape: the shape grown, its surface in folds across a direction"""
    q = p @ (V(*dirn) / np.linalg.norm(dirn)); w = np.sin(p[..., 1] * 5 + seed) * .7 + np.sin(p[..., 0] * 7 + seed) * .5; return core - off - amp * (ridge(q * n + w) * .7 + ridge(q * n * 1.63 + w * 1.5 + 2) * .3)
def plinth(p, w=.27, h=.07): return box(p, (0, -h / 2, 0), (w, h / 2, w * .85), .008)

def scholar(p):          # long gown, open over a tunic; a book held to the chest, the other hand low with a scroll
    b = body(p, 1.02); g = S(.05, robe(p, 1.2, .25, .17, 10, .035, .4, (.07, .55, .06)), b - .02); sh = p.copy(); cloak = np.maximum(mantle(p, S(.08, b, robe(p, 1.3, .27, .19, 6, .02, 2.)), .03, (.2, .15, 1), 22, .014, 1), np.minimum(p[..., 2] - .1 + .5 * np.abs(p[..., 0]) * 0 - 1.2 * np.maximum(0, np.abs(p[..., 0]) - .075), 9)); cloak = np.maximum(cloak, .12 - p[..., 1])
    return U(S(.02, g, cloak), S(.02, arm(p, (-.2, 1.43, 0), (-.27, 1.14, .05), (-.08, 1.2, .2), .053, .5), arm(p, (.2, 1.43, 0), (.28, 1.13, -.01), (.25, .88, .1), .053, .5)), box(p, (-.05, 1.25, .2), (.075, .1, .022), .006, rz(.25)), cap(p, (.24, .74, .08), (.27, .92, .14), .025), head(p, (0, 1.7, .03), .25, 'cap', 1), cap(p, (.08, .03, .12), (.1, .03, .24), .045), plinth(p))
def cavalier(p):         # doublet, short cloak, breeches; one hand on the hip, the other on a stick
    b = body(p, 1.); y = p[..., 1]; a = np.arctan2(p[..., 0], p[..., 2]); skirt = np.maximum(np.maximum((np.hypot(p[..., 0], p[..., 2] * 1.15) - .155 - (1.06 - y) * .35 - .008 * np.cos(a * 16)) * .8, y - 1.07), .86 - y); br = S(.04, cap(p, (.09, .9, 0), (.11, .62, .04), .105, .1), cap(p, (-.09, .9, 0), (-.12, .6, .0), .105, .1)) + np.sin(a * 9 + y * 3) * .006
    lg = U(leg(p, (.09, .9, 0), (.12, .5, .07), (.14, .08, .04), (.18, .035, .17), .085), leg(p, (-.09, .9, 0), (-.11, .5, .0), (-.1, .08, -.02), (-.13, .035, .13), .085)); cl = np.maximum(mantle(p, S(.1, b, ell(p, (0, 1.05, -.13), (.27, .5, .13))), .03, (.95, .1, .3), 26, .018, 0), np.maximum(p[..., 2] - .02 - .35 * np.maximum(0, np.abs(p[..., 0]) - .1), .72 - y))
    ruff = np.maximum(np.abs(np.hypot(p[..., 0], p[..., 2] - .01) - .08) - .045, np.abs(y - 1.575 - .01 * np.cos(a * 14)) - .018); return U(S(.015, b - .012, skirt), br, lg, cl, ruff, arm(p, (-.2, 1.43, 0), (-.38, 1.2, -.05), (-.2, 1.05, .08), .055), arm(p, (.2, 1.43, 0), (.3, 1.18, .05), (.27, 1.0, .24), .055), cap(p, (.29, .03, .28), (.28, 1.06, .28), .014), head(p, (0, 1.7, .02), -.3, 'short', .5), cap(p, (-.2, .0, -.12), (-.14, .75, -.12), .07, .05), plinth(p, .29))
def city(p):             # a woman as a city: girdled tunic, mantle over one shoulder and across, crown of walls, hand on a shield
    b = body(p, .93); br = U(ell(p, (.075, 1.34, .1), (.06, .06, .055)), ell(p, (-.075, 1.34, .1), (.06, .06, .055))); r = robe(p, 1.18, .25, .145, 13, .032, 1.2, (-.09, .56, .09)); over = np.maximum((np.hypot(p[..., 0], p[..., 2] * 1.15) - .175 - .012 * np.cos(np.arctan2(p[..., 0], p[..., 2]) * 13 + p[..., 1] * 4)) * .8, np.abs(p[..., 1] - 1.0) - .1)
    t = S(.05, b - .012 - .006 * np.sin(p[..., 0] * 60 + np.sin(p[..., 1] * 9)), br, r); m = np.maximum(mantle(p, S(.08, b, robe(p, 1.2, .26, .17, 7, .015, 0)), .04, (.8, 1, .1), 27, .02, 2), np.maximum((p[..., 1] - 1.02) - p[..., 0] * 1.7 * np.where(p[..., 2] > 0, 1, .3), (.42 - .9 * p[..., 0]) - p[..., 1])); m = np.minimum(m, np.maximum(mantle(p, cap(p, (.2, 1.45, -.04), (.25, .35, -.1), .085, .1), .0, (1, .15, .6), 34, .015), .2 - p[..., 1]))
    sd = np.maximum(ell(p, (-.33, .33, .1), (.17, .33, .07)), -ell(p, (-.33, .33, .17), (.13, .28, .05))); sd = U(sd, ell(p, (-.33, .35, .14), (.06, .09, .035))); return U(S(.02, t, over, m), sd, arm(p, (-.18, 1.42, 0), (-.3, 1.15, .0), (-.3, .8, .1), .045), arm(p, (.18, 1.42, 0), (.28, 1.17, .07), (.08, 1.25, .19), .045, .3), head(p, (0, 1.69, .02), .35, 'mural'), plinth(p, .29))
def orator(p):           # coat to the knee, waistcoat, wig; one arm raised a little, papers in the other
    b = body(p, 1.); y = p[..., 1]; a = np.arctan2(p[..., 0], p[..., 2]); x = np.abs(p[..., 0]); coat = np.maximum((np.hypot(p[..., 0], p[..., 2] * 1.05) - .16 - (1.12 - y) * .17 - .016 * (1.2 - y) * ridge(a * 5 + 1) * 1.5) * .8, np.maximum(y - 1.13, .55 - y)); coat = np.maximum(coat, -np.maximum(x - .04 - .22 * (1.35 - y), -p[..., 2])); wc = np.maximum((np.hypot(p[..., 0], p[..., 2] * 1.1) - .15 - (1.12 - y) * .1) * .8, np.maximum(y - 1.13, .84 - y))
    lap = np.maximum(b - .03, -np.maximum(x - .03 - .1 * np.clip(1.5 - y, 0, 1), -p[..., 2])); lg = U(leg(p, (.08, .9, 0), (.1, .5, .05), (.12, .08, .0), (.16, .035, .15), .09), leg(p, (-.08, .9, 0), (-.12, .5, .02), (-.16, .08, .06), (-.2, .035, .2), .09)); return U(b - .01, coat, lap, wc, lg, ell(p, (0, 1.5, .1), (.05, .08, .035)), arm(p, (.2, 1.43, 0), (.33, 1.2, .08), (.32, 1.32, .3), .052, .35), arm(p, (-.2, 1.43, 0), (-.29, 1.16, -.02), (-.24, .95, .16), .052, .35), box(p, (-.25, .9, .2), (.07, .1, .012), .004, rx(.3)), head(p, (0, 1.7, .03), -.35, 'long'), S(.03, cap(p, (-.02, 0, -.15), (.0, .78, -.15), .1, .07), ell(p, (.05, .2, -.14), (.13, .2, .08))), plinth(p, .29))
def ancient(p):          # wrapped in a great mantle, beard, chin on the hand
    b = body(p, 1.04); co = S(.09, b, robe(p, 1.35, .27, .19, 7, .02, .3, (.08, .55, .08))); m = np.maximum(mantle(p, co, .03, (-.7, 1, .15), 21, .027, .6), .16 - p[..., 1]); r = robe(p, .5, .25, .2, 15, .03, 2.); a = S(.03, arm(p, (.2, 1.42, 0), (.24, 1.13, .13), (.05, 1.45, .17), .05, .2), arm(p, (-.2, 1.42, 0), (-.27, 1.14, .05), (.12, 1.1, .19), .06, .6)); f = cap(p, (-.24, 1.4, .02), (-.3, .3, .02), .06, .085) - .012 * ridge(p[..., 0] * 70 + p[..., 2] * 50); return U(S(.02, m, a, f), r, head(p, (0, 1.68, .05), .2, 'short', 1.6, .12), cap(p, (.06, .03, .12), (.07, .03, .23), .042), cap(p, (-.09, .03, .12), (-.12, .03, .22), .042), plinth(p, .28))
def artist(p):           # shirt and loose cloak off one shoulder, hand up with a tool, bareheaded; breeches and stockings
    b = body(p, 1., .02); y = p[..., 1]; lg = U(leg(p, (.09, .92, 0), (.1, .5, .02), (.1, .08, -.02), (.13, .035, .14), .09), leg(p, (-.09, .92, 0), (-.14, .54, .1), (-.15, .1, .04), (-.19, .04, .18), .09)); br = S(.05, cap(p, (.085, .93, 0), (.1, .56, .02), .11, .085), cap(p, (-.085, .93, 0), (-.135, .58, .09), .11, .085)); jack = np.maximum(b - .02 - .006 * np.sin(y * 50 + p[..., 0] * 20), .92 - y)
    m = np.maximum(mantle(p, S(.1, cap(p, (-.2, 1.46, -.02), (-.24, .5, -.1), .1, .14), cap(p, (-.2, 1.44, .02), (.17, .98, .04), .08, .12), cap(p, (.17, .98, -.02), (-.2, .7, -.12), .13, .12)), 0, (.9, .55, .4), 30, .02, 1.), -(y - .35)); st = cap(p, (.17, 0, -.14), (.12, .7, -.13), .09, .07); return U(jack, lg, br, m, st, arm(p, (.2, 1.44, 0), (.36, 1.27, .06), (.25, 1.48, .2), .052, .3), cap(p, (.22, 1.5, .22), (.3, 1.66, .2), .012), arm(p, (-.2, 1.44, 0), (-.29, 1.15, .06), (-.13, 1.02, .2), .055, .4), head(p, (0, 1.7, .03), .5, 'long', .4), plinth(p, .29))
def herald(p):           # man at arms on the roof: armour, one hand up on a staff with a pennon
    b = body(p, 1.05); y = p[..., 1]; a = np.arctan2(p[..., 0], p[..., 2]); sk = np.maximum(np.maximum((np.hypot(p[..., 0], p[..., 2]) - .15 - (1.05 - y) * .3 - .01 * np.cos(a * 12)) * .8, y - 1.06), .82 - y); lg = U(leg(p, (.09, .9, 0), (.14, .5, .05), (.15, .08, .0), (.19, .035, .15), .095), leg(p, (-.09, .9, 0), (-.14, .5, .02), (-.17, .08, -.02), (-.22, .035, .11), .095)); q = p - V(0, 1.7, .02); h = S(.02, ell(q, (0, .02, 0), (.1, .125, .115)), ell(q, (0, .14, -.04), (.025, .07, .13))); staff = cap(p, (.36, .0, .12), (.36, 2.75, .12), .017); fl = np.maximum(np.abs(p[..., 2] - .12 - .03 * np.sin(p[..., 0] * 14)) - .012, np.maximum(np.abs(p[..., 1] - 2.55) - .13 * (1 - np.clip((p[..., 0] - .36) / .5, 0, .8)), np.maximum(.36 - p[..., 0], p[..., 0] - .82))); return U(S(.02, b - .02, ell(p, (0, 1.32, .05), (.17, .19, .13))), sk, lg, h, ell(p, (.22, 1.45, 0), (.085, .08, .085)), ell(p, (-.22, 1.45, 0), (.085, .08, .085)), arm(p, (.22, 1.44, 0), (.42, 1.5, .04), (.36, 1.75, .12), .06), arm(p, (-.22, 1.44, 0), (-.38, 1.2, .0), (-.24, 1.02, .1), .06), staff, fl, plinth(p, .24, .06))
def reclining(p):        # a draped woman half lying on the slope beside the clock, leaning towards -x; about 2.4 long
    hip, ch = (-.1, .3, 0), (-.42, .78, .04); tr = S(.07, cap(p, (-.55, .9, .05), (-.27, .94, .07), .07), ell(p, (-.4, .76, .03), (.17, .21, .15)), ell(p, (-.24, .5, .01), (.15, .19, .14)), ell(p, hip, (.2, .19, .18))); lg = S(.06, cap(p, (-.05, .32, .07), (.42, .5, .14), .13, .1), cap(p, (.42, .5, .14), (.78, .16, .12), .1, .07), cap(p, (-.05, .25, -.05), (.5, .27, -.02), .13, .1), cap(p, (.5, .27, -.02), (1.0, .08, .0), .1, .06)); dr = mantle(p, S(.12, lg, ell(p, (.2, .15, .05), (.45, .16, .2))), .015, (1, .5, .4), 24, .03, .5)
    up = cap(p, (-.43, .92, .03), (-.41, 1.06, .05), .09, .072); wing = mantle(p, cap(p, (-.55, .9, -.06), (-.7, .1, -.05), .1, .16), 0, (1, .2, .4), 30, .02); return U(S(.03, tr - .008 * ridge(p[..., 1] * 45 + p[..., 0] * 30), dr), up, arm(p, (-.54, .9, .06), (-.72, .62, .12), (-.8, .28, .14), .055), arm(p, (-.3, .93, .1), (-.1, .7, .24), (.12, .72, .28), .055), head(p, (-.4, 1.135, .07), .6, 'bun'), wing, ell(p, (.1, -.02, 0), (1.15, .13, .28)))
def seated(p):           # great bronze figure on the terrace wall: a draped woman sitting, one arm up
    lap = S(.07, cap(p, (.1, .78, 0), (.15, .82, .42), .13, .11), cap(p, (.15, .82, .42), (.16, .1, .44), .1, .07), cap(p, (-.1, .78, 0), (-.16, .74, .4), .13, .11), cap(p, (-.16, .74, .4), (-.2, .1, .3), .1, .07)); q = p.copy(); q[..., 1] += -.72 + .86; b = body(q, .98); dr = mantle(p, S(.12, lap, ell(p, (0, .4, .25), (.24, .4, .2))), .015, (1, .25, .3), 26, .028, .2); st = box(p, (0, .36, -.06), (.3, .36, .26), .03); return U(S(.03, b - .012 - .008 * ridge(p[..., 0] * 40 + p[..., 1] * 18), np.maximum(dr, .03 - p[..., 1])), st, arm(p, (.19, 1.29, 0), (.34, 1.1, .1), (.38, 1.32, .26), .05, .3), cap(p, (.4, .95, .3), (.4, 1.6, .28), .013), arm(p, (-.19, 1.29, 0), (-.3, 1.02, .08), (-.16, .92, .3), .05), box(p, (-.13, .95, .36), (.13, .02, .1), .006, rz(.1)), head(p, (0, 1.555, .03), .3, 'bun'), plinth(p, .4, .08))
def beast(p):            # winged beast sitting at a corner of the tower
    x = np.abs(p[..., 0]); q = np.stack([x, p[..., 1], p[..., 2]], -1); b = S(.09, ell(p, (0, .82, .1), (.22, .3, .23)), ell(p, (0, .38, -.14), (.26, .32, .32)), cap(p, (0, 1.0, .15), (0, 1.3, .2), .17, .13)); h = S(.04, ell(p, (0, 1.4, .24), (.14, .15, .17)), cap(p, (0, 1.36, .32), (0, 1.31, .46), .085, .06), cap(q, (.06, 1.5, .18), (.1, 1.64, .14), .035, .01)); l = U(cap(q, (.13, .75, .24), (.16, .06, .32), .09, .06), S(.05, ell(q, (.24, .3, -.02), (.1, .24, .2)), cap(q, (.25, .1, .0), (.25, .05, .26), .07, .05)))
    w = np.maximum(ell((q - V(.27, 1.0, -.2)) @ rx(.45), (0, 0, 0), (.06, .62, .24)) - .016 * np.sin(p[..., 1] * 30 + p[..., 2] * 40), .2 - p[..., 1]); return U(S(.03, b, h), l, w, box(p, (0, .0, 0), (.36, .06, .38), .01))
def lion(p):             # sitting lion for the doors in the Rue de Lobau, about 1.8 high
    x = np.abs(p[..., 0]); q = np.stack([x, p[..., 1], p[..., 2]], -1); b = S(.1, ell(p, (0, .86, .1), (.25, .34, .25)), ell(p, (0, .4, -.28), (.3, .36, .36)), cap(p, (0, .62, -.12), (0, 1.0, .1), .24, .2)); mn = S(.05, ell(p, (0, 1.36, .16), (.31, .33, .26)), ell(p, (0, 1.05, .2), (.27, .36, .2))) - .022 * np.sin(p[..., 1] * 26 + 9 * x) * np.sin(p[..., 0] * 30 + p[..., 2] * 18)
    h = S(.04, ell(p, (0, 1.45, .34), (.15, .17, .16)), cap(p, (0, 1.4, .42), (0, 1.38, .54), .09, .075), ell(p, (0, 1.29, .46), (.07, .05, .08)), ell(q, (.09, 1.51, .44), (.05, .03, .04)), ell(q, (.17, 1.63, .22), (.055, .065, .03))); h = np.maximum(h, -ell(q, (.065, 1.47, .475), (.025, .018, .03))); h = np.maximum(h, -ell(p, (0, 1.335, .56), (.06, .012, .08)))
    l = U(S(.04, cap(q, (.17, .85, .22), (.18, .1, .36), .11, .075), ell(q, (.18, .06, .42), (.095, .07, .14))), S(.06, ell(q, (.29, .33, -.18), (.12, .28, .26)), cap(q, (.3, .1, -.1), (.3, .07, .22), .09, .07))); tl = U(cap(p, (.1, .1, -.6), (.42, .07, -.45), .04), cap(p, (.42, .07, -.45), (.46, .07, .05), .04, .06)); return U(S(.04, S(.05, b, mn), h), l, tl, box(p, (0, -.02, -.1), (.5, .05, .68), .015))
def scroll(q, c, r, t=.3, turn=1, n=1.6, start=0., z=.04, w=1.):
    """a rolled scroll in the x-y plane: a bar that winds inwards, swelling to a boss in the middle"""
    k = max(8, int(n * 11)); P = [(c[0] + turn * r * (1 - .8 * i / k) * math.cos(start + i / k * n * math.tau), c[1] + r * (1 - .8 * i / k) * math.sin(start + i / k * n * math.tau), z + .35 * r * i / k * w) for i in range(k + 1)]
    return S(r * .06, *[cap(q, P[i], P[i + 1], r * t * (1 - .45 * i / k)) for i in range(k)], ell(q, (c[0], c[1], z + .3 * r * w), (r * .26,) * 3))
def leaf(q, a, b, w, h=.03):
    """a leaf lying on the ground from a to b, ribbed"""
    a, b = V(*a), V(*b); d = b - a; L = np.linalg.norm(d); d = d / L; e = V(-d[1], d[0]); r = q[..., :2] - a; s = r @ d / L; t = r @ e; ww = w * np.sqrt(np.clip(np.sin(math.pi * np.clip(s, 0, 1) ** .7), 0, 1)) * (1 + .25 * np.sin(s * 22)) + .002; return np.maximum(np.maximum(np.abs(t) - ww, np.abs(s - .5) * L - L / 2), q[..., 2] - h * (1.6 - np.abs(t) / (ww + .01)) - .02) * .7
def cartouche(p):        # arms of the city: oval shield, crown of towers, scrolls and leaves; 1 wide, 1 high, .22 deep
    x = np.abs(p[..., 0]); q = np.stack([x, p[..., 1], p[..., 2]], -1); sh = U(ell(q, (0, .46, .05), (.2, .28, .1)), np.maximum(ell(q, (0, .46, .05), (.27, .36, .13)), -ell(q, (0, .46, .15), (.215, .295, .13)))); boat = U(cap(q, (0, .38, .14), (.11, .42, .125), .03, .014), cap(q, (0, .4, .14), (0, .58, .125), .012), np.maximum(ell(q, (.03, .5, .13), (.06, .06, .03)), -9)); cr = U(box(q, (0, .84, .08), (.17, .035, .07), .01), box(q, (0, .92, .09), (.04, .075, .05), .006), box(q, (.13, .915, .08), (.035, .065, .05), .006))
    sc = U(scroll(q, (.37, .2), .15, .3, -1, 1.5, 2.2, .05), scroll(q, (.35, .69), .11, .32, -1, 1.4, -1.6, .05), S(.03, cap(q, (.45, .3, .05), (.43, .5, .06), .045, .035), cap(q, (.43, .5, .06), (.44, .64, .05), .035, .04)), S(.03, cap(q, (0, .06, .06), (.24, .12, .06), .07, .045))); lf = U(leaf(q, (.1, .1), (.56, .02), .06), leaf(q, (.42, .35), (.57, .47), .05), leaf(q, (.2, .74), (.46, .86), .05)); return np.maximum(U(sh, boat, cr, sc, lf), -p[..., 2])
def relief(p):           # a strip of scrolling leaves with a shield in the middle: 2 wide, .5 high
    x = np.abs(p[..., 0]); q = np.stack([x, p[..., 1], p[..., 2]], -1); d = U(ell(q, (0, .25, .03), (.11, .18, .1)), np.maximum(ell(q, (0, .25, .02), (.16, .23, .07)), -ell(q, (0, .25, .09), (.12, .19, .07))))
    return np.maximum(U(d, scroll(q, (.36, .24), .17, .27, 1, 1.5, 3.4, .03), scroll(q, (.72, .26), .15, .27, 1, 1.4, 2.6, .03), leaf(q, (.14, .06), (.4, .03), .045), leaf(q, (.46, .42), (.66, .47), .045), leaf(q, (.52, .1), (.62, .38), .045), leaf(q, (.84, .4), (1.06, .3), .05), leaf(q, (.8, .1), (1.04, .14), .05), leaf(q, (.18, .42), (.32, .48), .04)), -p[..., 2])
def console(p):          # the leafy bracket under a statue: 1 wide, 1 high; top shelf, bell of leaves, mask
    y = p[..., 1]; x, z = p[..., 0], p[..., 2]; a = np.arctan2(x, z); r = np.hypot(x, z); prof = .1 + .36 * sm(.05, .75, y) ** 1.2; f = np.cos(a * 7) * .035 * sm(0, .3, y); lip = .06 * np.exp(-((y - .42) / .05) ** 2) + .08 * np.exp(-((y - .72) / .05) ** 2); d = np.maximum((r - prof - f - lip * (np.cos(a * 7) > -.3)) * .6, np.maximum(-y, y - .8)); return np.maximum(U(d, np.maximum(np.maximum(r - .5, np.abs(y - .87) - .06), -9), np.maximum(r - .56, np.abs(y - .965) - .035), ell(p, (0, .05, .05), (.09, .1, .09)), ell(p, (0, .3, .27), (.1, .13, .1))), -z)
def garland(p):          # bunch of fruit and leaves that hangs: .4 wide, 1.6 high
    q = p.copy(); y = p[..., 1]; r = np.random.RandomState(4); d = cap(p, (0, .05, 0), (0, 1.55, 0), .025)
    for i in range(34): t = i / 33; w = .085 * abs(math.sin(math.pi * t * 3)) + .015; d = S(.012, d, ell(p, (r.uniform(-w, w), .08 + 1.44 * t, .02 + r.uniform(0, .04)), (.055, .055, .06)))
    return np.maximum(U(d, box(p, (0, 1.52, 0), (.16, .05, .05), .01)), -p[..., 2])
def capital(p):          # leafy capital: 1 high, neck .5 radius, abacus 1.5 wide
    y = p[..., 1]; x, z = p[..., 0], p[..., 2]; a = np.arctan2(x, z); r = np.hypot(x, z); d = np.maximum((r - .46 - .1 * sm(.5, .9, y)) * .8, np.maximum(-y, y - .86))
    for ro, (h, n, ph) in enumerate(((.42, 8, 0), (.68, 8, math.pi / 8))):
        w = np.abs(((a + ph) * n / math.tau + .5) % 1 - .5) * math.tau / n * .5; out = .5 + .03 * ro + .16 * sm(h * .55, h, y) ** 2; lw = .17 * np.sqrt(np.clip(1.06 - (y / h) ** 4, 0, 1)) + .012 * np.sin(y * 60); l = np.maximum(np.maximum(np.abs(r - out) - .035 - .025 * (w < .02), w * 1. - lw), np.maximum(y - h, -y)) * .7; d = U(d, l)
    for i in range(4):
        t = math.pi / 4 + i * math.pi / 2; q = p @ ry(t); d = U(d, np.maximum(np.hypot(q[..., 2] - .72, y - .78) - .12, np.abs(q[..., 0]) - .07), cap(q, (0, .5, .5), (0, .8, .66), .05, .04))
    q = np.abs(np.stack([x, z], -1)); ab = np.maximum(q.max(-1) - .74 + .13 * np.clip(1 - q.min(-1) / .74, 0, 1), np.abs(y - .94) - .06); return U(d, ab, ell(p, (0, .93, .62), (.09, .08, .07)), ell(p, (0, .93, -.62), (.09, .08, .07)), ell(p, (.62, .93, 0), (.07, .08, .09)), ell(p, (-.62, .93, 0), (.07, .08, .09)))
def bracket(p):          # scroll bracket under a cornice: 1 deep (z), 1 high, .5 wide
    y, z, x = p[..., 1], p[..., 2], np.abs(p[..., 0]); s = np.maximum(U(np.hypot(z - .72, y - .66) - .26, np.hypot(z - .17, y - .2) - .19, np.maximum(np.abs(y - .2 - .62 * sm(.05, .8, z)) - .17, np.maximum(-z, z - .8))), x - .21); s = np.maximum(s, -np.maximum(np.abs(np.hypot(z - .72, y - .66) - .14) - .025, .17 - x)); leaf = np.maximum(U(cap(p, (0, .02, .25), (0, .3, .72), .07, .1)), x - .12); return np.maximum(U(s, leaf, box(p, (0, .95, .5), (.25, .05, .5), .01)), -z)

SPEC = {  # name: function, low corner, high corner, cell, scale, triangles wanted
 'scholar': (scholar, (-.45, -.08, -.4), (.45, 1.95, .42), .0125, 1.45, 2600), 'cavalier': (cavalier, (-.5, -.08, -.42), (.45, 1.95, .42), .0125, 1.45, 2600), 'city': (city, (-.56, -.08, -.42), (.45, 1.95, .42), .0125, 1.45, 2800),
 'orator': (orator, (-.45, -.08, -.42), (.5, 1.95, .46), .0125, 1.45, 2600), 'ancient': (ancient, (-.46, -.08, -.42), (.45, 1.95, .42), .0125, 1.45, 2600), 'artist': (artist, (-.5, -.08, -.42), (.5, 1.95, .42), .0125, 1.45, 2600),
 'herald': (herald, (-.5, -.07, -.32), (.86, 2.8, .34), .014, 1.35, 1800), 'reclining': (reclining, (-1.05, -.12, -.4), (1.2, 1.45, .45), .015, 1.7, 3200), 'seated': (seated, (-.48, -.09, -.42), (.5, 1.75, .62), .014, 1.35, 3200), 'beast': (beast, (-.46, -.08, -.62), (.46, 1.72, .62), .018, 1.3, 1500),
 'lion': (lion, (-.62, -.1, -.86), (.62, 1.8, .72), .0145, 1, 5000), 'cartouche': (cartouche, (-.58, -.06, -.02), (.58, 1.02, .24), .0125, 1, 1500), 'relief': (relief, (-1.1, -.03, -.02), (1.1, .56, .18), .0125, 1, 1300), 'console': (console, (-.62, -.06, -.02), (.62, 1.02, .64), .02, 1, 700), 'garland': (garland, (-.26, 0, -.02), (.26, 1.62, .12), .014, 1, 700), 'capital': (capital, (-.86, -.04, -.86), (.86, 1.03, .86), .024, 1, 1100), 'bracket': (bracket, (-.3, -.06, -.02), (.3, 1.02, 1.05), .025, 1, 260)}
def make(name):
    f, lo, hi, h, k, want = SPEC[name]; ax = [np.arange(a, b + h, h, 'f4') for a, b in zip(lo, hi)]; g = np.stack(np.meshgrid(*ax, indexing='ij'), -1); d = f(g).astype('f4'); d[0] = np.maximum(d[0], .01); d[-1] = np.maximum(d[-1], .01); d[:, 0] = np.maximum(d[:, 0], .01); d[:, -1] = np.maximum(d[:, -1], .01); d[..., 0] = np.maximum(d[..., 0], .01); d[..., -1] = np.maximum(d[..., -1], .01)
    P, I, N, _ = marching_cubes(d, 0, spacing=(h, h, h)); P = P + np.array(lo); 
    e = h * .75; G = lambda q: f(q.astype('f4')).astype('f8'); N = np.stack([G(P + np.eye(3)[i] * e) - G(P - np.eye(3)[i] * e) for i in range(3)], -1); N /= np.maximum(np.linalg.norm(N, axis=1), 1e-9)[:, None]
    t = P[I]; fn = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); 
    if (fn * N[I].mean(1)).sum() < 0: I = I[:, ::-1]
    return P * k, N, I, want
if __name__ == '__main__':
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    for n in (sys.argv[2:] or SPEC): P, N, I, w = make(n); open(f'{out}/{n}.raw', 'wb').write(np.array([len(P), len(I), w], 'u4').tobytes() + P.astype('f4').tobytes() + N.astype('f4').tobytes() + I.astype('u4').tobytes()); print(n, len(I), P.min(0).round(2), P.max(0).round(2), flush=True)
