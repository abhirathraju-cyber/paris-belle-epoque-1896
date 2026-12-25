"""City of Paris street furniture.   run.sh furniture.py [group ...]  groups: lamps street wallace trade plates -> public/models/street_<group>.glb
Lamps after Marville's record photographs (reference/lamps PH1636, PH1640, PH1644, PH1652, PH1665); Morris column PH1193; kiosk PH78725; urinal PH78093; bench and grille PH1193, PH1643."""
import sys, os; sys.path.insert(0, os.path.dirname(__file__)); from lib import *; import lib
G = '#27332b'      # the city's dark bronze green, dulled
def L0(): return lib.Q > .7
def L1(): return lib.Q > .4
def around(fn, n, r, z, start=0, mat=None):
    """fn() faces +Y at the origin; n copies on a circle, facing out"""
    o = move(fn(), (0, r, z)); return radial([o], n, start)
def leaf(w, h, out=.03, curl=.02, tint=G, mat='iron', n=5, base=.6):
    """acanthus-like leaf rising from the origin, face +Y, tip curling out"""
    n = n if L0() else 3; V = []; F = []
    for i in range(n + 1):
        t = i / n; k = w / 2 * (base + (1 - base) * math.sin(pi * min(1, t * 1.25)) if t < .8 else max(.12, (1 - t) / .2 * .8)) * (1 + .1 * math.cos(t * 28)); y = out * t ** 2.2; z = h * (t - .18 * max(0, t - .75) * 4 * t)
        V += [(-k, y - .12 * w, z), (-k * .5, y + .05 * w, z), (0, y - .02 * w, z), (k * .5, y + .05 * w, z), (k, y - .12 * w, z)]
    for i in range(n):
        for j in range(4): a = i * 5 + j; F.append((a + 1, a, a + 5, a + 6))
    return mesh(V, F, mat, tint)
def palmette(h, tint=G, mat='iron', petals=5):
    P = []
    for i in range(petals): a = (i - (petals - 1) / 2) * 2.1 / (petals - 1); l = h * (.95 - .22 * abs(a)); q = sphere(.5, segs=8, mat=mat, tint=tint, scale=(.2 * h, .16 * h, l * .8)); move(q, (0, 0, l * .45)); P.append(move(q, (0, 0, .08 * h), (0, a * .85, 0)))
    P.append(sphere(.13 * h, (0, .02 * h, .1 * h), 8, mat, tint)); return join(P, 'pal')
def fan(w, h, t=.006, tint=G): return prism([(-w/2, 0), (w/2, 0), (w*.5, h*.4), (w*.28, h*.45), (w*.24, h*.8), (0, h), (-w*.24, h*.8), (-w*.28, h*.45), (-w*.5, h*.4)], t, 'iron', tint, 0)
def lantern(z, k=1, crown=True, square=False, at=(0, 0), legs=True, lite=False):
    """city lantern, its glass sitting on z. Returns iron, glass, flame lists and flame height. Round type PH1636, square type PH1640"""
    L0 = lambda: lib.Q > .7 and not lite
    I, Gs = [], []; N = 4 if square else 28; turn = pi / 4 if square else 0; sq = 1.25 if square else 1; s = lambda q: q * k
    la = lambda pr, n=28, **kw: lathe([(s(r) * (sq if square else 1), z + s(h)) for r, h in pr], 4 if square else n, kw.pop('mat', 'iron'), kw.pop('tint', G), rot=(0, 0, turn), lo=4 if square else 7, **kw)
    r0, r1, H = (.145, .215, .37) if not square else (.105, .2, .4)
    if square and lib.Q != 1: pass
    ring = lambda r, h, w=.012, t=.016: la([(r - w, h), (r + w * .6, h), (r + w * .6, h + t), (r - w, h + t)], close=True)
    I += [ring(r0, -.014), ring(r1 + .004, H - .006)]; Gs.append(la([(r0, 0), (r1, H)], mat='lampglass', tint=(1, 1, 1), deg=80 if not square else 20))
    m = 4 if square else 6
    for i in range(m):
        a = tau * i / m + (pi / 4 if square else pi / 6); f = 1.25 if square else 1; I.append(tube([(s((r0 + .003) * f) * math.cos(a), s((r0 + .003) * f) * math.sin(a), z), (s((r1 + .003) * f) * math.cos(a), s((r1 + .003) * f) * math.sin(a), z + s(H))], s(.0065), 6, 'iron', G))
    if not square:
        I += [la([(r1 - .01, H + .012), (r1 + .026, H + .012), (r1 + .028, H + .022), (r1 + .016, H + .026)], deg=30), la([(r1 + .014, H + .066), (r1 + .03, H + .07), (r1 + .034, H + .082), (r1 + .018, H + .09), (r1 - .02, H + .092)], deg=30)]
        if L0(): I += around(lambda: box(s(.011), s(.006), s(.044), (0, 0, 0), 'iron', G, 0), 36, s(r1 + .014), z + s(H + .024))
        else: I.append(la([(r1 + .014, H + .024), (r1 + .014, H + .068)], tint='#0c100e'))
        I.append(la([(r1 - .005, H + .088), (.16, H + .12), (.115, H + .165), (.078, H + .2), (.07, H + .212), (.074, H + .22)], deg=60, tint=G))
        if L1(): I += around(lambda: palmette(s(.085)) if L0() else fan(s(.08), s(.085)), 6, s(r1 + .018), z + s(H + .086), pi / 6)
        if L1(): I += around(lambda: fan(s(.05), s(.04)), 24 if L0() else 12, s(r1 + .018), z + s(H + .086), pi / 24)
        if L0(): I += around(lambda: box(s(.012), s(.008), s(.05), (0, 0, 0), 'iron', G, 0), 12, s(.058), z + s(H + .218)) + [la([(.04, H + .215), (.04, H + .27)], tint='#080a09')]
        else: I.append(la([(.06, H + .215), (.06, H + .27)]))
        I += [la([(.03, H + .266), (.066, H + .266), (.07, H + .275), (.06, H + .282), (.066, H + .3), (.075, H + .312), (.07, H + .318), (.0, H + .316)], deg=40)]
        if crown and L1(): I += around(lambda: prism([(-s(.016), 0), (s(.016), 0), (s(.019), s(.045)), (s(.008), s(.045)), (s(.008), s(.034)), (-s(.008), s(.034)), (-s(.008), s(.045)), (-s(.019), s(.045))], s(.01), 'iron', G, 0), 8, s(.066), z + s(H + .31))
    else:
        I += [la([(r1 - .01, H + .01), (r1 + .022, H + .012), (r1 + .026, H + .026), (r1 + .008, H + .034), (r1 - .01, H + .036)], deg=20), la([(r1, H + .034), (.075, H + .175), (.06, H + .19)], deg=20), lathe([(s(.07), z + s(H + .185)), (s(.07), z + s(H + .245)), (s(.098), z + s(H + .25)), (s(.1), z + s(H + .262)), (s(.05), z + s(H + .295)), (s(.018), z + s(H + .305)), (s(.02), z + s(H + .325)), (0, z + s(H + .345))], 20, 'iron', G, deg=35)]
        if L1(): I += around(lambda: palmette(s(.055)) if L0() else fan(s(.05), s(.055)), 4, s((r1 + .015) * 1.22), z + s(H + .03), pi / 4)
    # white enamelled reflector inside the roof, burner
    Gs_ = la([(r1 - .02, H + .02), (.12, H + .1), (.05, H + .13)], mat='enamel', tint='#cfcabb', deg=80); Gs_.data.flip_normals(); I.append(Gs_)
    I += [tube([(0, 0, z - s(.17 if legs else .03)), (0, 0, z + s(.1))], s(.0075), 6, 'brass', '#8a7a58'), lathe([(s(.011), z + s(.09)), (s(.009), z + s(.125)), (s(.004), z + s(.13)), (0, z + s(.13))], 8, 'cream', '#d8d2c0')]
    for i in range(4 if L1() else 0): a = tau * i / 4 + pi / 4; I.append(tube([(0, 0, z - s(.004)), (s(r0 * (1.2 if square else 1)) * math.cos(a), s(r0 * (1.2 if square else 1)) * math.sin(a), z - s(.004))], s(.005), 4, 'iron', G))
    if legs:
        for i in range(4):
            a = tau * i / 4 + pi / 4; c, d = math.cos(a), math.sin(a); f = 1.2 if square else 1; P = lambda r, h: (s(r) * c, s(r) * d, z + s(h)); I.append(tube(spline([P(.034, -.19), P(.04, -.14), P(.062, -.085), P(.11 * f, -.05), P(r0 * f, -.012)], 5), s(.0085), 6, 'iron', G, squash=(1.3, .8)))
            if L0(): I.append(tube(spline([P(.11 * f, -.05), P(.14 * f, -.06), P(.158 * f, -.04), P(.15 * f, -.022), P(.138 * f, -.035)], 4), s(.0055), 5, 'iron', G)); I.append(sphere(s(.012), P(.138 * f, -.037), 6, 'iron', G))
    fl = [flame(s(.075), (0, 0, z + s(.128)))]; parts = (I, Gs, fl)
    if at != (0, 0): [move(o, (at[0], at[1], 0)) for g in parts for o in _flat(g)]
    return I, Gs, fl, z + s(.165)
from lib import _flat
def flame(h, at):   # fishtail gas flame: flat, broad at the top
    V = [(0, 0, 0)]; w = [.12, .42, .62, .6, .3]; F = []
    for i, k in enumerate(w): z = h * (i + 1) / 5; V += [(-k * h * .7, 0, z), (0, .0, z + (h * .06 if i == 4 else 0)), (k * h * .7, 0, z)]
    F = [(0, 2, 1), (0, 3, 2)]
    for i in range(4): a = 1 + i * 3; F += [(a, a+1, a+4, a+3), (a+1, a+2, a+5, a+4)]
    return move(mesh(V, F, 'flame', name='fl'), at)
def arms(z, r, k=1):       # the city's arms: shield with ship, mural crown, branches
    if not L1(): return []
    B = lambda x, h, d=0: Vector((k * x, r(z + k * h) + d, z + k * h)); P = [prism([(-.045 * k, .06 * k), (-.045 * k, -.02 * k), (-.03 * k, -.05 * k), (0, -.07 * k), (.03 * k, -.05 * k), (.045 * k, -.02 * k), (.045 * k, .06 * k)][::1], .014, 'iron', G, .003)]
    P += [prism([(-.03 * k, -.012 * k), (-.02 * k, -.03 * k), (.02 * k, -.03 * k), (.03 * k, -.012 * k), (0, -.018 * k)], .024, 'iron', G, .002), prism([(-.002 * k, -.015 * k), (.002 * k, -.015 * k), (.022 * k, .02 * k), (0, .034 * k)], .022, 'iron', G, .002), box(.092 * k, .02, .012 * k, (0, 0, .066 * k), 'iron', G, .002)] + [box(.02 * k, .02, .03 * k, (x * k, 0, .076 * k), 'iron', G, .002) for x in (-.032, 0, .032)]
    lean = math.atan2(r(z + .06 * k) - r(z - .06 * k), .12 * k); [move(o, (0, r(z) + .004, z), (-lean, 0, 0)) for o in P]
    if L0():
        for s in (-1, 1):
            q = [B(s * .01, -.095), B(s * .045, -.08), B(s * .068, -.035), B(s * .072, .02)]; P.append(tube(spline(q, 4), .0035, 5, 'iron', G))
            for i, c in enumerate(spline(q, 3)[1:-1:2]): P.append(move(sphere(.016 * k, segs=6, mat='iron', tint=G, scale=(.45, .3, 1)), c + Vector((s * .008, 0, .004)), (0, s * .7, 0)))
    return P
def candelabra(top):
    """plain city post, PH1636 and PH1643: drum, bell with the arms, vase collar, vined shaft, leaf cup at `top`"""
    r = lambda z: .152 - .055 * min(1, max(0, (z - .2) / .62)) ** .6
    pr = [(.172, 0, 1), (.172, .015, 1), (.168, .02, 1), (.168, .165, 1), (.174, .172, 1), (.174, .184, 1), (.156, .196, 1)] + [(r(z), z, i == 5) for i, z in enumerate(np.linspace(.2, .82, 6))] + [(.106, .826, 1), (.112, .838), (.106, .852, 1), (.097, .858, 1), (.09, .885, 1), (.1, .895, 1), (.1, .908, 1), (.07, .918), (.062, .94), (.075, .962), (.098, .985), (.103, 1.005), (.096, 1.028), (.068, 1.045), (.062, 1.06, 1), (.08, 1.068, 1), (.08, 1.082, 1), (.069, 1.092, 1)]
    sh = [(.066, 1.2), (.06, 1.62, 1), (.068, 1.63), (.068, 1.65), (.057, 1.66, 1), (.044, top - .27, 1), (.05, top - .262), (.05, top - .245), (.041, top - .235, 1), (.041, top - .2, 1), (.052, top - .19), (.058, top - .12), (.064, top - .05), (.06, top - .02, 1), (.042, top - .01, 1), (.036, top + .03, 1), (0, top + .03, 1)]
    P = [lathe(pr + sh, 28, 'iron', G, smooth=3, deg=40)] + arms(.52, r, 1.35)
    if L0():
        P += [sphere(.009, (.168 * math.cos(a), .168 * math.sin(a), .1), 6, 'iron', G) for a in (.6, 2.5, 4.1, 5.7)] + around(lambda: leaf(.05, .15, .014), 6, .05, top - .19)
        for j in (0, 1):
            for i in range(9): t = i / 9; z = 1.12 + .5 * t; a = j * pi + t * 7; P.append(move(leaf(.05, .075, .006, n=3), rot=(.05, .7 * (-1) ** i, 0))); move(P[-1], (0, .068 - .007 * t, z)); move(P[-1], rot=(0, 0, a))
            P.append(tube([((.069 - .008 * t) * math.cos(j * pi + t * 7 + pi / 2), (.069 - .008 * t) * math.sin(j * pi + t * 7 + pi / 2), 1.1 + .52 * t) for t in np.linspace(0, 1, 26)], .004, 5, 'iron', G))
        P += around(lambda: leaf(.055, .07, .012, n=3), 8, .06, .95)
    # ladder rest
    P += [tube([(-.24, 0, top - .3), (.24, 0, top - .3)], .009, 8, 'iron', G), sphere(.016, (-.245, 0, top - .3), 8, 'iron', G), sphere(.016, (.245, 0, top - .3), 8, 'iron', G)]
    return P
def flutes(n, d): return (lambda a, r, z: r * (1 - d * abs(math.sin(a * n / 2)) ** 1.0)) if lib.Q > .4 else None
def tallpost(top):          # PH1644: eight-sided pedestal, leaf brackets, fluted shaft
    o8 = lambda p: lathe(p, 8, 'iron', G, rot=(0, 0, pi / 8), deg=20, lo=8); P = [o8([(.24, 0), (.24, .1), (.225, .115), (.2, .135), (.2, .15), (.19, .16), (.182, .74), (.2, .755), (.215, .77), (.215, .8), (.16, .825), (0, .826)])]
    if L1(): P += around(lambda: prism([(-.05, 0), (.05, 0), (.05, .42), (0, .46), (-.05, .42)], .012, 'iron', G, .004), 8, .172, .22)
    for i in range(4):      # winged brackets
        a = tau * i / 4 + pi / 4; c, d = math.cos(a), math.sin(a); q = lambda r, z: (r * c, r * d, z); P.append(tube(spline([q(.15, .83), q(.175, .87), q(.14, .95), q(.1, 1.03), q(.115, 1.1), q(.15, 1.13), q(.15, 1.09), q(.13, 1.09)], 5), lambda t: .026 - .012 * t, 8, 'iron', G))
        if L0(): P.append(move(leaf(.075, .13, .03), (0, .12, .83))); move(P[-1], rot=(0, 0, a - pi / 2))
    P += [lathe([(.1, .82, 1), (.075, .87), (.06, .97), (.058, 1.1), (.075, 1.17), (.085, 1.2), (.07, 1.225, 1), (.062, 1.24, 1)], 24, 'iron', G, smooth=3)]
    f = flutes(12, .13); zz = [1.24, 1.26, 1.72, 1.76]; P.append(lathe([(.066, 1.24), (.066, 1.72)], 60, 'iron', G, rfn=f, lo=8, deg=60)); P.append(lathe([(.066, 1.715), (.08, 1.725), (.083, 1.745), (.078, 1.765), (.062, 1.775)], 24, 'iron', G))
    P.append(lathe([(.058, 1.77), (.046, top - .42)], 60, 'iron', G, rfn=f, lo=8, deg=60)); P.append(lathe([(.046, top - .425), (.06, top - .41), (.06, top - .385), (.046, top - .37), (.044, top - .26), (.055, top - .235), (.062, top - .18), (.07, top - .1), (.082, top - .06), (.08, top - .03), (.05, top - .015), (.04, top + .03), (0, top + .03)], 24, 'iron', G, deg=45))
    if L0(): P += around(lambda: leaf(.05, .17, .028), 8, .052, top - .25) + around(lambda: leaf(.05, .2, .01), 8, .06, 1.78) + around(lambda: leaf(.04, .1, .012), 10, .075, 1.23)
    return P
def bigpost(top):           # PH1652: granite drum, shaped foot, vase, leafy shaft
    P = [lathe([(.42, 0, 1), (.42, .06, 1), (.36, .062, 1), (.36, .24, 1), (.35, .25, 1), (.35, .27), (.345, .3), (.325, .315, 1), (.315, .33, 1), (.285, .86, 1), (.31, .87, 1), (.315, .885), (.315, .98), (.3, .995, 1), (0, .996, 1)], 40, 'granite', '#e2dcd2', smooth=2)]
    o = lathe([(.265, .99), (.265, 1.05), (.25, 1.06), (.235, 1.1), (.18, 1.3), (.165, 1.42), (.17, 1.47), (.155, 1.49), (0, 1.49)], 8, 'iron', G, rot=(0, 0, pi / 8), deg=22, lo=8); P.append(o)
    if L1():
        for i in range(4): a = tau * i / 4; c, d = math.cos(a), math.sin(a); q = lambda r, z: (r * c, r * d, z); P.append(tube(spline([q(.25, 1.02), q(.26, 1.08), q(.215, 1.16), q(.175, 1.3), q(.17, 1.42), q(.2, 1.47)], 4), .034, 8, 'iron', G, squash=(1.2, .8)))
        P += around(lambda: leaf(.12, .26, .0), 4, .185, 1.12, pi / 4)
    P += [lathe([(.15, 1.48), (.2, 1.5), (.215, 1.53), (.2, 1.57), (.14, 1.6), (.1, 1.64), (.1, 1.67), (.15, 1.71), (.19, 1.77), (.19, 1.82), (.165, 1.85), (.12, 1.87), (.115, 1.89), (.13, 1.9), (.13, 1.92), (.105, 1.935)], 32, 'iron', G, smooth=2)]
    if L0(): P += around(lambda: leaf(.09, .16, .03), 10, .115, 1.66) + around(lambda: leaf(.07, .07, .03, n=3), 12, .17, 1.51)
    P += [lathe([(.105, 1.93), (.098, 2.05), (.095, 2.7), (.104, 2.71), (.104, 2.74), (.09, 2.75)], 28, 'iron', G), lathe([(.085, 2.75), (.068, top - 1.42)], 64, 'iron', G, rfn=flutes(16, .11), lo=8, deg=60)]
    if L0(): P += around(lambda: leaf(.055, .3, .006), 10, .098, 1.95) + around(lambda: leaf(.05, .22, .004), 10, .096, 2.3, pi / 10)
    t = top; P += [lathe([(.068, t - 1.43), (.085, t - 1.41), (.085, t - 1.385), (.072, t - 1.37), (.078, t - 1.29), (.115, t - 1.2), (.15, t - 1.17), (.15, t - 1.14), (.1, t - 1.12), (.085, t - 1.05), (.09, t - .85), (.1, t - .8), (.075, t - .74), (.06, t - .6), (.075, t - .5), (.07, t - .42), (.05, t - .36), (.05, t - .2), (.06, t - .1), (.042, t - .03), (.03, t + .03), (0, t + .03)], 28, 'iron', G, deg=50)]
    if L0(): P += around(lambda: leaf(.06, .17, .05), 10, .072, t - 1.37)
    if L1():
        for i in range(8): a = tau * i / 8 + pi / 8; c, d = math.cos(a), math.sin(a); q = lambda r, z: (r * c, r * d, t + z); P.append(tube(spline([q(.05, -.62), q(.12, -.56), q(.15, -.42), q(.12, -.26), q(.075, -.24), q(.07, -.31), q(.1, -.33)], 5), .013, 6, 'iron', G))
    return P
def lamp(kind):
    """(iron, glass, flames, list of flame positions)"""
    if kind == 'street': z = 3.335; P = candelabra(z - .2); I, Gs, F, h = lantern(z); return P + I, Gs, F, [(0, 0, h)]
    if kind == 'rue': z = 3.335; P = candelabra(z - .2); I, Gs, F, h = lantern(z, square=True); return P + I, Gs, F, [(0, 0, h)]
    if kind == 'square': z = 4.19; P = tallpost(z - .24); I, Gs, F, h = lantern(z, 1.28); return P + I, Gs, F, [(0, 0, h)]
    if kind == 'multi':
        top = 4.9; P = bigpost(top); I, Gs, F, h = lantern(top + .23, 1.1); H = [(0, 0, h)]; P += I
        for i in range(4):
            a = tau * i / 4 + pi / 4; c, d = math.cos(a), math.sin(a); q = lambda r, z: (r * c, r * d, top + z); R = .66
            P.append(tube(spline([q(.08, -.98), q(.2, -.9), q(.32, -.98), q(.45, -1.08), q(R - .02, -1.03), q(R, -.9), q(R, -.82)], 6), lambda t: .027 - .008 * t, 10, 'iron', G)); P.append(lathe([(.02, -.84), (.045, -.8), (.055, -.74), (.042, -.71), (.03, -.68), (0, -.68)], 14, 'iron', G, at=(R * c, R * d, top)))
            if L1(): P += [tube(spline([q(.09, -.78), q(.2, -.72), q(.31, -.77), q(.34, -.88), q(.26, -.95), q(.19, -.89), q(.22, -.83), q(.265, -.86)], 5), lambda t: .018 - .008 * t, 7, 'iron', G), tube(spline([q(.38, -1.03), q(.46, -.95), q(.54, -.96), q(.53, -1.03), q(.49, -1.01)], 4), .011, 6, 'iron', G)]
            if L0(): P += [move(sphere(.03, segs=10, mat='iron', tint=G), q(.255, -.865)), move(leaf(.07, .15, .04), rot=(0, 0, a - pi / 2), at=q(.28, -.99))]
            I, Gs2, F2, h = lantern(top - .53, .84, crown=False, at=(R * c, R * d), lite=True); P += I; Gs += Gs2; F += F2; H.append((R * c, R * d, h))
        return P, Gs, F, H
    if kind == 'wall':      # PH1665's arm, fixed to a wall; origin on the wall at the foot of the bracket
        P = [prism([(-.07, -.16), (-.035, -.21), (.035, -.21), (.07, -.16), (.07, .42), (.035, .48), (-.035, .48), (-.07, .42)], .03, 'iron', G, .006, at=(0, .015, 0))] + [sphere(.012, (0, .034, z), 8, 'iron', G) for z in (-.14, .4)]
        q = lambda y, z: (0, y, z); T = lambda pts, r=.013, n=6: tube(spline([q(*p) for p in pts], n), r, 8, 'iron', G, squash=(1.25, .8), up=(1, 0, 0)); O = .78
        P += [T([(.03, .34), (.2, .36), (.42, .3), (.62, .22), (O, .2)], .017), T([(.03, -.1), (.12, -.08), (.27, .03), (.42, .2), (.5, .26)], .015), T([(.05, .3), (.13, .27), (.17, .17), (.12, .09), (.065, .12), (.08, .18), (.115, .17)], .011), T([(.2, .335), (.3, .3), (.33, .21), (.27, .15), (.215, .19), (.24, .24), (.27, .225)], .01)]
        P += [lathe([(0, .13), (.018, .14), (.026, .16), (.02, .18), (.034, .2), (.038, .23), (.03, .25), (.038, .28), (.05, .31), (.045, .33), (.03, .34), (0, .34)], 16, 'iron', G, at=(0, O, 0))]
        if L0(): P += [sphere(.022, q(*c), 10, 'iron', G) for c in ((.118, .172), (.268, .222))]
        I, Gs, F, h = lantern(.5, 1, at=(0, O)); return P + I, Gs, F, [(0, O, h)]
def lamp_nodes(kind):
    n = 'lamp_' + kind; out = []
    out += lods(n, lambda m: finish(m, lamp(kind)[0], ao=.14, grime=.34, rays=28, wear=.03, nscale=2.5, ground=kind != 'wall', low=.25 if kind != 'wall' else 0), (.8, .45, .2))
    out += lods(n + '_glass', lambda m: finish(m, lamp(kind)[1], ao=0, grime=.12, low=0, var=0), (1, .5)); out += lods(n + '_flame', lambda m: finish(m, lamp(kind)[2], ao=0, grime=0, low=0, var=0), (1,)); setq(1)
    for o in bpy.data.objects:
        if o.name not in [q.name for q in out]: o.hide_viewport = False
    print('SAY', n, 'flames x,y,z (three.js):', [(round(x, 3), round(z, 3), round(-y, 3)) for x, y, z in lamp(kind)[3]]); return out

# ---- pavement
def wrap(sheet, name, r, ang, z, w=None, lift=0, nx=10, nz=1, rz=0):
    """poster pasted on a cylinder, centred at angle ang (0 = front)"""
    uv, W, H = atlas(sheet, name); k = (w or W) / W; o = rect(W * k, H * k, uv, mat=sheet, nx=nx if L0() else 5, nz=nz)
    if rz: move(o, rot=(0, rz, 0))
    seed = hash_(name); return bend(o, lambda v: Vector(((r + lift + .0012) * math.sin(v.x / r + ang), (r + lift + .0012) * math.cos(v.x / r + ang), v.z + z)))
def hash_(s): return sum(ord(c) * (i + 3) for i, c in enumerate(s)) % 97 / 97
def dome_scales(r, z, h, rows=9, n=30, tint=G, lobes=6):
    if not L1(): return []
    P = []
    for j in range(rows):
        t = j / rows; a = t * pi / 2 * .92; R = r * math.cos(a) ** .8; Z = z + h * math.sin(a); m = max(8, int(n * math.cos(a) ** .5)) if L0() else 0
        if not m: continue
        w = tau * R / m; q = mesh([(-w * .5, 0, .0), (-w * .42, .012, -.045), (0, .017, -.07), (w * .42, .012, -.045), (w * .5, 0, .0), (0, .006, .01)], [(0, 1, 2, 5), (5, 2, 3, 4)], 'zinc', tint); q.data.flip_normals() if q.data.polygons[0].normal.y < 0 else None
        move(q, rot=(-a * .9, 0, 0)); move(q, (0, R + .004, Z + .05)); P += radial([q], m, (j % 2) * pi / m)
    return P
def lambrequin(R, n, z, h, tint, per=6, gap=.0):
    """scalloped, pleated sheet-iron valance round an n-gon of circumradius R"""
    P = []; s = 2 * R * math.sin(pi / n); ap = R * math.cos(pi / n); N = per * (6 if L0() else 3); V = []; F = []; M = 2
    for r in range(M + 1):
        for i in range(N + 1): u = i / N; f = abs(math.sin(pi * u * per)); V.append((-s / 2 + s * u, .012 * f * r / M + .02 * r / M, -(h * (.72 + .28 * f ** .5)) * r / M))
    for r in range(M):
        for i in range(N): a = r * (N+1) + i; F.append((a, a + 1, a + N + 2, a + N + 1))
    o = mesh(V, F, 'zinc', tint); o.data.flip_normals() if sum(p.normal.y for p in o.data.polygons) < 0 else None; b = dup(o, (0, -.003, 0)); b.data.flip_normals(); q = join([o, b], 'l'); move(q, (0, ap, z)); return radial([q], n, pi / n if n % 2 else 0)
def morris(n):
    T = '#2c3f33'; r = .53; P = [box(1.24, 1.24, .1, (0, 0, 0), 'granite', '#cfc8bc', .012), lathe([(.6, .1, 1), (.6, .13, 1), (.585, .15), (.55, .2), (.555, .3), (.575, .34), (.575, .37, 1), (.54, .385, 1), (r, .4, 1), (r, 3.32, 1), (r + .03, 3.33, 1), (r + .03, 3.4, 1), (0, 3.4, 1)], 48, 'iron', T, smooth=2)]
    P.append(lathe([(r + .0004, .42), (r + .0004, 1.6), (r + .0004, 3.05), (r + .0004, 3.3)], 48, 'paper', '#b9ab8a', deg=180)); P[-1] = paintfn(P[-1], lambda c, t: tuple(x * (.7 + .5 * noise.noise(c * 2)) for x in t))
    R, z = .97, 3.42       # hexagonal canopy, face to the front
    a6 = [(R * math.cos(tau * i / 6), R * math.sin(tau * i / 6)) for i in range(6)]
    P += [moulding([(-.42, -.1), (-.02, -.02), (0, 0), (0, .03), (-.02, .035), (-.02, .2), (0, .205), (.03, .23), (.035, .25), (.0, .262), (-.36, .36)], a6, 'zinc', T)]; move(P[-1], (0, 0, z)); P += lambrequin(R, 6, z + .01, .17, T, 7)
    if L1(): P += [card('signs', 'morris_spectacles', (0, 0, 0), w=.92)]; c = P.pop(); move(c, (0, R * math.cos(pi / 6) - .017, z + .045)); P += radial([c], 6); P += around(lambda: palmette(.13, T, 'zinc') if L0() else fan(.1, .13, tint=T), 6, R - .02, z + .2, pi / 6)
    if L0(): P += [q for q in lambrequin_up(R + .02, 6, z + .255, .05, T)]
    D = z + .36; P += [lathe([(.52, D - .03, 1), (.53, D + .01, 1), (.5, D + .03, 1), (.55, D + .1), (.57, D + .2), (.54, D + .34), (.44, D + .47), (.28, D + .56), (.12, D + .61), (.1, D + .62, 1), (.1, D + .64, 1), (.13, D + .655), (.13, D + .67), (.06, D + .69), (.05, D + .74), (.085, D + .78), (.05, D + .82), (.035, D + .84), (.06, D + .88), (.055, D + .94), (.025, D + 1.0), (.04, D + 1.04), (.02, D + 1.08), (.012, D + 1.12), (.028, D + 1.17), (0, D + 1.24)], 48, 'zinc', T, smooth=2, rfn=(lambda a, q, h: q * (1 - .035 * abs(math.sin(a * 6)) ** 8) if D + .05 < h < D + .6 else q))]
    if L0():
        for j in range(8):
            t = j / 8; zz = D + .08 + .5 * t; rr = float(np.interp(zz, [D + .1, D + .2, D + .34, D + .47, D + .56, D + .61], [.55, .57, .54, .44, .28, .12])); m = 36 if rr > .4 else 24; w = tau * rr / m; sl = float(np.interp(zz, [D + .1, D + .34, D + .56], [0, .5, 1.05]))
            q = mesh([(-w * .5, -.002, .02), (-w * .45, .008, -.03), (0, .012, -.055), (w * .45, .008, -.03), (w * .5, -.002, .02)], [(4, 3, 2, 1, 0)], 'zinc', T); q.data.flip_normals() if q.data.polygons[0].normal.y < 0 else None; move(q, rot=(sl, 0, 0)); move(q, (0, rr + .004, zz)); P += radial([q], m, (j % 2) * pi / m)
    C = tau * r       # posters, edge to edge in two tall rows and a strip; older bills show between
    rows = [(.44, ['notice_theatre', 'steinlen_chat_noir', 'notice_bal', 'lautrec_divan', 'notice_concert']), (1.72, ['lautrec_jane_avril', 'notice_concert', 'cheret_palais_glace', 'notice_theatre']), (2.98, ['notice_defense', 'steinlen_bodiniere', 'notice_logement', 'steinlen_bodiniere', 'notice_defense'])]
    old = ('notice_vente', 'notice_bal', 'notice_logement', 'notice_theatre', 'notice_course', 'notice_concert', 'notice_defense')
    for a, z0 in enumerate((.44, 1.2, 1.95, 2.42)):
        for i in range(7):
            q = old[(i * 3 + a * 2) % 7]; h = atlas('posters', q)[2]; w = min(C / 7 * 1.03, atlas('posters', q)[1] * .86 / h * 1.35); P.append(wrap('posters', q, r, tau * (i + a * .4) / 7, z0, w, .0002 * i, nx=5))
    j = 0
    for z0, names in rows:
        ws = [atlas('posters', q)[1] for q in names]; gap = (C - sum(ws)) / len(ws); u = .3 * z0
        for q, w in zip(names, ws):
            h = atlas('posters', q)[2]; k = min(1, (1.25 if z0 < 2.9 else .31) / h, ); P.append(wrap('posters', q, r, (u + w / 2) / r, z0 + (0 if z0 > 2.9 else (1.25 - h * k) * .8), w * k, .002 * (1 + j % 3), rz=.006 * (-1) ** j)); j += 1
            if z0 < 2.9 and h < .95: P.append(wrap('posters', 'notice_course' if j % 2 else 'notice_vente', r, (u + w / 2) / r, z0 - .02, min(w * .62, .42), .0012))
            u += w + gap
    return finish(n, P, ao=.3, grime=.3, wear=0, nscale=1.6, rays=28, low=.3)
def lambrequin_up(R, n, z, h, tint):
    s = 2 * R * math.sin(pi / n); k = 9; o = move(join([move(prism([(-s / k * .5, 0), (s / k * .5, 0), (s / k * .42, h * .6), (0, h), (-s / k * .42, h * .6)], .006, 'zinc', tint, 0), (-s / 2 + s * (i + .5) / k, 0, 0)) for i in range(k)], 'u'), (0, R * math.cos(pi / n), z)); return radial([o], n)
def hexwall(R, z0, z1, mat, tint, skip=(), t=.03): 
    s = 2 * R * math.sin(pi / 6) ; ap = R * math.cos(pi / 6); return [move(box(s, t, z1 - z0, (0, ap - t / 2, z0), mat, tint, 0), rot=(0, 0, tau * i / 6)) for i in range(6) if i not in skip]
def kiosk(n):
    T, T2 = '#22382c', '#8c2f22'; R = .72; ap = R * math.cos(pi / 6); P = [lathe([(R + .04, 0), (R + .04, .12), (R + .01, .14), (0, .141)], 6, 'iron', T, deg=20, lo=6), lathe([(0, .15), (R, .15)], 6, 'oak', '#8a7458', lo=6)]
    P += hexwall(R, .14, 2.12, 'paintedWood', T, (0,)); P += [box(R - .02, .03, .82, (0, ap - .015, .14), 'paintedWood', T, 0)]
    back = [move(box(R - .02, .004, 1.1, (0, ap - .034, .98), 'paintedWood', '#4a4234', 0), rot=(0, 0, tau * i / 6)) for i in range(1, 6)]; P += back
    for i in range(6): a = tau * i / 6 ; P += [tube([(R * math.cos(a), R * math.sin(a), .12), (R * math.cos(a), R * math.sin(a), 2.16)], .034, 10, 'iron', T), lathe([(.045, 0), (.05, .02), (.05, .1), (.036, .13)], 10, 'iron', T, at=(R * math.cos(a), R * math.sin(a), .12))]
    if L1():
        for i in range(6): P += [move(q, rot=(0, 0, tau * i / 6)) for q in [box(.56, .012, .03, (0, ap + .004, z), 'paintedWood', T, .003) for z in (.24, .82)] + [box(.03, .012, .58, (x, ap + .004, .25), 'paintedWood', T, .003) for x in (-.265, .265)]]
    P += [box(.86, .34, .03, (0, ap + .1, .96), 'oak', '#a88a64', .005), prism([(0, 0), (.2, .2), (0, .2)], .02, 'iron', T, .002, (-.3, ap + .005, .76), (0, 0, pi / 2)), prism([(0, 0), (.2, .2), (0, .2)], .02, 'iron', T, .002, (.3, ap + .005, .76), (0, 0, pi / 2))]
    for i, x in enumerate((-.29, -.02, .25)):    # piles on the counter
        h = .03 + .02 * i; P.append(box(.25, .19, h, (x, ap + .13, .99), 'paper', '#d9d0b8', .002)); uv, W, H = atlas('signs', 'newspaper'); m = uv[1] + (uv[3] - uv[1]) * .42; c = rect(.25, .19, (uv[0], uv[1], uv[2], m)); P.append(bend(c, lambda v, x=x, h=h: Vector((x + v.x, ap + .13 + .095 - v.z, .9915 + h))))
    for z, x0 in ((1.98, -.24), (1.98, .02), (1.98, .27)): c = card('signs', 'newspaper', w=.24); P.append(move(c, (x0, ap - .05, z - .36)));  P.append(box(.24, .001, .32, (x0, ap - .053, z - .36), 'paper', '#cfc5aa', 0))
    P += [tube([(-.36, ap - .045, 1.985), (.36, ap - .045, 1.985)], .005, 6, 'brass')]
    for s, rot in ((-1, .5), (1, -.42)):  # opened shutters hung with papers and bills
        q = [box(.62, .028, 1.12, (s * .33, 0, .98), 'paintedWood', T, .004)] + [move(card('signs', 'newspaper', w=.27), (s * .33 + x, .016, 1.42)) for x in (-.145, .145)] + [move(card('posters', 'notice_concert' if s < 0 else 'notice_theatre', w=.27), (s * .33 - .145, .0165, 1.01)), move(card('posters', 'lautrec_divan' if s > 0 else 'defeure_cent', w=.24), (s * .33 + .145, .0165, 1.03))]
        P += [move(o, (s * .37, ap + .01, 0), (0, 0, rot * 1.0)) for o in q]
    a6 = [((R + .16) * math.cos(tau * i / 6), (R + .16) * math.sin(tau * i / 6)) for i in range(6)]
    P += [moulding([(-.3, -.02), (0, -.02), (0, .0), (-.015, .01), (-.015, .16), (.02, .18), (.03, .2), (0, .21), (-.32, .32)], a6, 'zinc', T)]; move(P[-1], (0, 0, 2.14)); P += lambrequin(R + .16, 6, 2.13, .13, T2, 6)
    c = card('signs', 'kiosk_journaux', w=.84); move(c, (0, (R + .16) * math.cos(pi / 6) - .012, 2.155)); P += radial([c], 6)
    r2 = .56; a2 = r2 * math.cos(pi / 6); z = 2.42     # lit drum with bills behind glass
    P += hexwall(r2 - .01, z, z + .92, 'paper', '#d8ccb0', t=.01) + [tube([(r2 * math.cos(tau * i / 6), r2 * math.sin(tau * i / 6), z - .02), (r2 * math.cos(tau * i / 6), r2 * math.sin(tau * i / 6), z + .96)], .02, 8, 'iron', T) for i in range(6)]
    for i, q in enumerate(('cheret_lidia', 'lautrec_divan', 'cheret_jeannette', 'defeure_cent', 'galice_fleurs', 'lautrec_mirliton')): uv, W, H = atlas('posters', q); w = min(.5, .84 / H * W); c = move(card('posters', q, w=w), (0, a2 - .004, z + .04 + (.84 - H * w / W) / 2)); P.append(move(c, rot=(0, 0, tau * i / 6)))
    a6 = [((r2 + .02) * math.cos(tau * i / 6), (r2 + .02) * math.sin(tau * i / 6)) for i in range(6)]; m = moulding([(-.1, -.02), (0, -.02), (.02, 0), (.02, .03), (.05, .05), (.09, .09), (.09, .11), (-.05, .14)], a6, 'zinc', T); P.append(move(m, (0, 0, z + .95))); P += radial([move(join([fan(.09, .07, tint=T) for _ in range(1)], 'f'), (0, a2 + .085, z + 1.055))], 6)
    D = z + 1.07; P += [lathe([(r2 - .01, D), (r2 + .0, D + .02), (r2 + .01, D + .12), (r2 - .05, D + .3), (r2 - .17, D + .46), (r2 - .33, D + .57), (.09, D + .63), (.07, D + .66), (.1, D + .7), (.05, D + .74), (.035, D + .8), (.05, D + .84), (.015, D + .9), (0, D + 1.0)], 6 if not L1() else 48, 'zinc', '#5f6a66', rfn=lambda a, q, h: q * (math.cos(pi / 6) / math.cos((a + 1e-6) % (pi / 3) - pi / 6)) if h < D + .6 else q, deg=28)]
    P += [tube([( (rr) * math.cos(tau * i / 6), rr * math.sin(tau * i / 6), zz) for rr, zz in ((r2 + .012, D + .02), (r2 + .02, D + .12), (r2 - .04, D + .3), (r2 - .16, D + .465), (r2 - .32, D + .575), (.1, D + .63))], .012, 6, 'zinc', '#5f6a66') for i in range(6)] if L1() else []
    return finish(n, P, ao=.35, grime=.3, nscale=1.6, rays=28)
def bench(n):       # Davioud's double bench, about 1855
    T, W = '#1d2f25', '#3a5240'; P = []; L = 2.35
    for x in (-.82, .82):
        c = [(-.055, 0), (.055, 0), (.05, .05), (.09, .1), (.07, .2), (.1, .3), (.3, .345), (.47, .385), (.49, .405), (.48, .42), (.05, .425), (.04, .52), (.055, .6), (.04, .72), (.05, .86), (.03, .9), (0, .93)]; c = c + [(-a, b) for a, b in c[::-1][1:-1]]
        holes = [[(.035 * math.cos(t), .19 + .055 * math.sin(t)) for t in np.linspace(0, -tau, 13)[:-1]], [(.2 + .06 * math.cos(t), .375 + .018 * math.sin(t)) for t in np.linspace(0, -tau, 9)[:-1]], [(-.2 + .06 * math.cos(t), .375 + .018 * math.sin(t)) for t in np.linspace(0, -tau, 9)[:-1]]] if L0() else []
        P.append(prism(c, .045, 'iron', T, .007, (x, 0, 0), (0, 0, pi / 2), holes)); P += [box(.2, .24, .03, (x, 0, 0), 'iron', T, .008), sphere(.03, (x, 0, .945), 12, 'iron', T)]
        if L0():
            for s in (-1, 1): P += [tube(spline([(x, s * .09, .08), (x, s * .17, .1), (x, s * .19, .19), (x, s * .13, .22), (x, s * .11, .17), (x, s * .145, .15)], 5), .011, 7, 'iron', T), tube(spline([(x, s * .04, .5), (x, s * .1, .52), (x, s * .11, .6), (x, s * .06, .63)], 4), .009, 6, 'iron', T), lathe([(0, 0), (.035, 0), (.03, .008), (.012, .012), (0, .012)], 12, 'iron', T, at=(x + s * .024, 0, .8), rot=(0, s * pi / 2, 0))]
    for s in (-1, 1):
        P += [box(L, .3, .036, (0, s * .29, .424 - .0), 'paintedWood', W, .008, 3, rot=(s * -.03, 0, 0)), box(L, .07, .036, (0, s * .478, .419), 'paintedWood', W, .01, 3)]
        P += [box(L, .024, .17, (0, s * .037, .7), 'paintedWood', W, .006, 3)] 
        if L0(): P += [sphere(.011, (x, s * y, z), 8, 'iron', T, (1, 1, .45)) for x in (-.82, .82) for y, z in ((.2, .4605), (.38, .464), (.478, .456))]
    return finish(n, P, ao=.25, grime=.35, wear=.05)
def grille(n):      # cast-iron tree grating in quarters, PH1193; flush with the pavement
    T = '#2a2a28'; P = [lathe([(.26, -.02), (1.02, -.02)], 32, 'soil', '#8a7a68')]; rs = np.linspace(.31, .93, 7); bar = lambda r, w, h=.006: lathe([(r - w, -.012), (r - w, h), (r + w, h), (r + w, -.012)], 48, 'iron', T, deg=30)
    if L1(): P += [bar(r, .011) for r in rs] + [bar(.285, .022, .01), bar(.985, .028, .01)]; m = 40 if L0() else 0
    else: return finish(n, [lathe([(.27, .006), (1.01, .006)], 24, 'iron', '#1a1a18')], ao=0, grime=.4)
    for j in range(8):      # staggered spokes
        a, b = ([.3] + list(rs) + [.96])[j:j + 2]; k = [18, 24, 30, 36, 42, 48, 54, 60][j] if L0() else 16; P += radial([box(.012, b - a, .016, (0, (a + b) / 2, -.011), 'iron', T, 0)], k, (j % 2) * pi / k)
    P += radial([box(.03, .72, .02, (0, .64, -.012), 'iron', T, .002)], 4, pi / 4); return finish(n, P, ao=.05, grime=.4, low=0, ground=False)
def corset(n):      # PH1643: flat bars tied by hoops, spreading at the foot
    T = '#24302a'; P = []; q = lambda a: [(r * math.cos(a), r * math.sin(a), z) for r, z in ((.31, -.01), (.255, .14), (.21, .4), (.185, .8), (.18, 1.55), (.2, 1.68), (.235, 1.74))]
    N = 12 if L1() else 8; P += [tube(spline(q(tau * i / N), 4), .008, 5 if L0() else 4, 'iron', T, squash=(1.5, .5), up=(0, 0, 1)) for i in range(N)]
    for r, z in ((.253, .16), (.205, .52), (.187, .98), (.186, 1.5)): P.append(lathe([(r - .003, z), (r + .006, z), (r + .006, z + .026), (r - .003, z + .026)], 24, 'iron', T, close=True))
    return finish(n, P, ao=.1, grime=.35, wear=.05)
def urinal(n):      # PH78093: sheet-iron drum on feet, pierced band, small lit turret, side screens
    T = '#33473a'; r = .78; P = []; op = 1.05; arc = tau - op; rot = (0, 0, pi / 2 + op / 2 + pi)     # opening at the back, away from the street
    def shell(rr, z0, z1, w=.006, mat='iron', t=T): return [lathe([(rr, z0), (rr, (z0 + z1) / 2), (rr, z1)], 40, mat, t, arc=arc, rot=rot, deg=80), _flip(lathe([(rr - w, z0), (rr - w, (z0 + z1) / 2), (rr - w, z1)], 40, mat, '#4a5a4c', arc=arc, rot=rot, deg=80))]
    P += shell(r, .32, 1.62) + [tube([(rr * math.cos(a), rr * math.sin(a), z) for a in np.linspace(rot[2], rot[2] + arc, seg(40))], w, 8, 'iron', T) for rr, z, w in ((r, .33, .016), (r, 1.62, .018), (r, 1.92, .02))]
    for i in range(9): a = rot[2] + arc * i / 8; P.append(tube([(r * math.cos(a), r * math.sin(a), 0), (r * math.cos(a), r * math.sin(a), 1.95)], .02, 8, 'iron', T))
    if L1():
        m = 44 if L0() else 22; bars = [move(box(.012, .008, .3, (0, 0, 0), 'iron', T, 0), (0, r, 1.62)) for _ in (0,)]
        for i in range(m): a = rot[2] + arc * (i + .5) / m - pi / 2; P.append(dup(bars[0], rot=(0, 0, a)))
        bpy.data.objects.remove(bars[0]); 
        for i in range(8): a = rot[2] + arc * (i + .5) / 8 - pi / 2; P.append(move(prism([(-.05, 0), (0, .06), (.05, 0), (0, -.06)], .01, 'iron', T, .002), (0, r + .008, .98))); move(P[-1], rot=(0, 0, a))
    P += [lathe([(.88, 1.93), (.9, 1.96), (.9, 1.99), (.82, 2.03), (.6, 2.15), (.44, 2.21), (.42, 2.24)], 40, 'zinc', '#6a756f', deg=35), lathe([(.86, 1.935), (.0, 1.94)], 24, 'iron', '#59675c')]; P[-1].data.flip_normals() if P[-1].data.polygons[0].normal.z > 0 else None
    P += [lathe([(.4, 2.22), (.4, 2.9)], 32, 'lampglass', deg=80), lathe([(.385, 2.24), (.385, 2.88)], 32, 'paper', '#d8ccb0', deg=80), lathe([(.4, 2.9), (.47, 2.92), (.48, 2.95), (.44, 2.98), (.3, 3.1), (.14, 3.16), (.1, 3.18), (.1, 3.26), (.14, 3.28), (.08, 3.33), (.03, 3.35), (.04, 3.39), (0, 3.44)], 32, 'zinc', '#6a756f', deg=35)] + [tube([(.405 * math.cos(tau * i / 8), .405 * math.sin(tau * i / 8), 2.22), (.405 * math.cos(tau * i / 8), .405 * math.sin(tau * i / 8), 2.92)], .011, 6, 'iron', T) for i in range(8)]
    P += [wrap('posters', 'notice_concert', .386, 0, 2.27, .42), wrap('posters', 'notice_bal', .386, 2.0, 2.28, .42), wrap('posters', 'notice_theatre', .386, -2.0, 2.28, .4)]
    P += [lathe([(.17, 0), (.17, 1.94)], 16, 'slate', '#b8b8b4')] + [box(.03, .5, 1.45, (0, .42, .12), 'slate', '#a8a8a4', .004), move(box(.03, .5, 1.45, (0, .42, .12), 'slate', '#a8a8a4', .004), rot=(0, 0, 1.2)), move(box(.03, .5, 1.45, (0, .42, .12), 'slate', '#a8a8a4', .004), rot=(0, 0, -1.2)), lathe([(0, .012), (.8, .012), (.82, .0)], 32, 'granite', '#a8a49c')]
    P += [box(.9, .014, 1.35, (0, -1.3, .38), 'iron', T, .003), tube([(-.45, -1.3, 0), (-.45, -1.3, 1.85), (.45, -1.3, 1.85), (.45, -1.3, 0)], .017, 8, 'iron', T)] + ([move(card('posters', 'notice_defense', w=.42), (0, -1.309, 1.15), (0, 0, pi))] if L1() else [])
    return finish(n, P, ao=.4, grime=.42, nscale=1.8, rays=28)
def _flip(o): o.data.flip_normals(); return o
def flush(n):       # bouche de lavage: iron box in the kerb line, lid on the pavement, mouth to the gutter
    T = '#34332f'; P = [box(.5, .32, .012, (0, 0, -.002), 'iron', T, .004), box(.4, .23, .008, (0, -.005, .008), 'iron', T, .003), box(.5, .03, .15, (0, .175, -.15), 'iron', T, .004), box(.2, .014, .075, (0, .19, -.12), 'iron', '#080808', .006)]
    if L0(): P += [box(.36, .008, .003, (0, y, .0155), 'iron', T, .001) for y in np.linspace(-.1, .09, 8)] + [lathe([(0, .0155), (.02, .0155), (.02, .017), (0, .017)], 10, 'iron', '#101010', at=(.14, 0, 0))]
    return finish(n, P, ao=.08, grime=.45, low=0, ground=False)
def drain(n):       # avaloir: granite kerb slab 1.2 m with a mouth; top 0, gutter -0.16
    hole = [(-.36, -.15), (.36, -.15), (.36, -.055), (.32, -.035), (-.32, -.035), (-.36, -.055)]; P = [prism([(-.6, -.3), (.6, -.3), (.6, 0), (-.6, 0)], .3, 'granite', '#d8d4cc', .012, holes=[hole[::-1]]), box(.74, .02, .13, (0, -.12, -.16), 'soil', '#080706', 0), box(.74, .3, .004, (0, -.02, -.155), 'soil', '#1a1612', 0)]
    return finish(n, P, ao=.12, grime=.35, low=0, ground=False)
def kerb(n, L=1.0): return finish(n, [box(L - .006, .3, .3, (0, 0, -.3), 'granite', '#d8d4cc', .012, 3)], ao=0, grime=.3, low=0, ground=False, nscale=4)
def hoarding(n):
    P = []; x = -1.2; R = random.Random(4); i = 0
    while x < 1.19: w = min(R.uniform(.14, .2), 1.2 - x); P.append(box(w - .004, .022, 2.45 + R.uniform(-.02, .03), (x + w / 2, R.uniform(-.003, .003), .04), 'oak', [c * R.uniform(.8, 1.15) for c in lin('#a8947a')], .002)); x += w
    P += [box(2.4, .05, .09, (0, -.037, z), 'oak', '#8f7c62', .004) for z in (.35, 1.25, 2.15)] + [box(.09, .09, 2.55, (s * .75, -.105, 0), 'oak', '#8f7c62', .005) for s in (-1, 1)] + [box(2.42, .07, .025, (0, 0, 2.5), 'oak', '#8f7c62', .004)]
    for q, px, z, w in (('concert_epoque', -.78, .95, .72), ('meunier_bullier', .02, .98, .8), ('notice_vente', .78, 1.3, .56), ('notice_course', .8, .62, .54), ('notice_defense', -.75, 2.2, .5), ('notice_logement', .1, 2.24, .3)): P.append(card('posters', q, (px, .0165 + .0004 * i, z), (0, .008 * (-1) ** i, 0), w, nx=3, nz=4)); i += 1
    return finish(n, P, ao=.12, grime=.4, nscale=2)
def shutter(n):     # one wooden shop shutter, the kind carried out and barred at night
    T = '#3c4a3c'; P = []; w, h = .52, 2.3
    P += [box(.07, .03, h, (s * (w / 2 - .035), 0, 0), 'paintedWood', T, .003) for s in (-1, 1)] + [box(w - .14, .03, .09, (0, 0, z), 'paintedWood', T, .003) for z in (0, .72, 1.5, h - .09)] + [box(w - .14, .014, h - .1, (0, 0, .05), 'paintedWood', T, 0)] + [box(w - .22, .024, b - a - .09, (0, 0, a + .045), 'paintedWood', T, .01) for a, b in ((.09, .72), (.81, 1.5), (1.59, h - .09))]
    P += [box(w, .006, .035, (0, .018, 1.12), 'iron', '#2a2a28', .001), sphere(.018, (0, .022, 1.137), 8, 'iron', '#2a2a28')]; return finish(n, P, ao=.08, grime=.35)
def shutters(n):
    a = shutter('a'); P = [a] + [dup(a, (.012 * i * (-1) ** i, -.036 * i, 0), (0, .004 * (-1) ** i, 0)) for i in range(1, 5)]; [move(p, rot=(.06, 0, 0)) for p in P]; return join(P, n)

# ---- trade goods
def barrel(n, H=.88, R=.27, r=.34):
    f = lambda a, q, z: q * (1 - .012 * (abs(math.sin(a * 11)) < .1)); pr = [(R * .93, .035), (R * .97, 0), (R + .003, .0), (R + (r - R) * .5, H * .2), (r, H * .5), (R + (r - R) * .5, H * .8), (R + .003, H), (R * .97, H), (R * .93, H - .035)]
    P = [lathe([(a, b, i in (0, 1, 2, 6, 7, 8)) for i, (a, b) in enumerate(pr)], 44, 'oak', '#b09068', smooth=3, deg=50, rfn=f if L0() else None), lathe([(0, H - .035), (.1, H - .035), (R * .935, H - .035)], 32, 'oak', '#a88a62', deg=180), lathe([(R * .935, .035), (0, .035)], 24, 'oak', '#a88a62')]
    P[1].data.uv_layers.remove(P[1].data.uv_layers['UV0'])
    for z, w in ((.02, .045), (.15, .035), (.29, .035)):
        for t in (z, 1 - z - w / H): c = lambda s: R + (r - R) * math.sin(pi * s) ** 1.25 + .0035; P.append(lathe([(c(t) - .003, t * H), (c(t) + .001, t * H), (c(t + w / H) + .001, t * H + w), (c(t + w / H) - .003, t * H + w)], 44, 'iron', '#3a332c', deg=30))
    P.append(lathe([(0, 0), (.022, 0), (.02, .018), (0, .02)], 10, 'oak', '#d8c0a0', at=(0, r, H * .5), rot=(-pi / 2, 0, 0))); return finish(n, P, ao=.12, grime=.4, nscale=3)
def crate(n):
    P = []; W, D, H = .62, .42, .3; C = '#c8b08a'
    for z in (.02, .115, .21): P += [box(W, .012, .085, (0, s * D / 2, z), 'oak', C, .0015) for s in (-1, 1)] + [box(.012, D - .012, .085, (s * W / 2, 0, z), 'oak', C, .0015) for s in (-1, 1)]
    P += [box(W, .1, .012, (0, y, .008), 'oak', C, .0015) for y in np.linspace(-.155, .155, 4)] + [box(.03, .03, H, (sx * (W / 2 - .022), sy * (D / 2 - .022), 0), 'oak', C, .002) for sx in (-1, 1) for sy in (-1, 1)]; return finish(n, P, ao=.15, grime=.4)
def basketbody(R0, R1, H, C='#d8b888'):
    P = [lathe([(0, .01), (R0, .01), (R0 * 1.03, .02), ((R0 + R1) / 2 * 1.02, H * .55), (R1, H)], 40, 'wicker', C, deg=60), _flip(lathe([(0, .02), (R0 - .01, .02), ((R0 + R1) / 2, H * .55), (R1 - .012, H)], 40, 'wicker', '#a88a60', deg=60))]
    ring = lambda r, z, ph: tube([((r + .006 * math.cos(a * 14 + ph)) * math.cos(a), (r + .006 * math.cos(a * 14 + ph)) * math.sin(a), z + .006 * math.sin(a * 14 + ph)) for a in np.linspace(0, tau, seg(72, 14) + 1)[:-1]], .009, 5, 'wicker', C, closed=True); P += [ring(R1 - .004, H, 0), ring(R1 - .004, H, pi)] + [ring(R0, .012, 0)]; return P
def heap(fn, n, R, z, h, seed=1):
    r = random.Random(seed); P = []
    for i in range(int(n * max(.45, lib.Q))): t = math.sqrt((i + .5) / n); a = i * 2.39996; P.append(move(fn(r), (R * t * math.cos(a), R * t * math.sin(a), z + h * (1 - t * t) + r.uniform(-.01, .01)), (r.uniform(-.5, .5), r.uniform(-.5, .5), r.uniform(0, 6))))
    return P
def shell(s, a0, w, z0, z1, k, tint, rnd):      # cabbage leaf: a patch of sphere, ruffled and opening at the rim
    n, m = (7, 5) if L0() else (4, 3); V = []; F = []; ph = rnd.uniform(0, 6)
    for j in range(m + 1):
        t = j / m; e = z0 + (z1 - z0) * t; half = w * (.45 + .55 * math.sin(pi * min(1, .25 + t * .62)))
        for i in range(n + 1): u = i / n * 2 - 1; R = s * (k + .1 * t * t + .05 * math.sin(u * 9 + ph) * t * t + (.05 * abs(u) ** 2)) * (1 - .012 * (abs(u) < .1)); a = a0 + u * half; V.append((R * math.cos(e) * math.cos(a), R * math.cos(e) * math.sin(a), s * .9 + R * math.sin(e)))
    F = [(j * (n+1) + i, j * (n+1) + i + 1, (j+1) * (n+1) + i + 1, (j+1) * (n+1) + i) for j in range(m) for i in range(n)]; o = mesh(V, F, 'veg', tint); c = lin('#b9cc9a')
    return paintfn(o, lambda p, t: tuple(x * (.8 + 2.2 * max(0, p.z / s - .4) * .25) for x in t))
def cabbage(r):
    s = r.uniform(.08, .1); P = [sphere(s * .93, (0, 0, s * .9), 14, 'veg', '#8fa868')]
    for i in range(3): P.append(shell(s, i * 2.1 + r.uniform(0, 1), 1.15, -.5, 1.25, .97 + .02 * i, '#7f9c5e', r))
    for i in range(6 if L1() else 3): a = i * 1.05 + r.uniform(-.2, .2); o = shell(s, a, .75, -1.2, .75, 1.1 + .05 * (i % 2), ('#56774a', '#648555', '#4d6e46')[i % 3], r); P.append(o); b = dup(o, scale=.985); b.data.flip_normals(); P.append(b)
    return join(P, 'c')
def carrots(r):
    P = []
    for i in range(7): x, y = .02 * math.cos(i * 2.4) * i ** .5, .02 * math.sin(i * 2.4) * i ** .5; P.append(move(lathe([(0, -.13), (.004, -.11), (.011, -.05), (.015, 0), (.012, .008), (0, .01)], 8, 'veg', '#c9601c'), (x, y, 0), (r.uniform(-.1, .1), r.uniform(-.1, .1), 0))); P += [tube(spline([(x, y, .0), (x * 1.5, y * 1.5, .08), (x * 4 + r.uniform(-.02, .02), y * 4, .15)], 3), .0025, 4, 'veg', '#4f7a35')]
    o = join(P, 'k'); return move(o, rot=(pi / 2, 0, 0))
def basket_cabbage(n): return finish(n, basketbody(.2, .29, .24) + heap(cabbage, 12, .2, .17, .09), ao=.15, grime=.25)
def basket_carrots(n): return finish(n, basketbody(.2, .29, .2) + heap(carrots, 16, .19, .17, .07, 3), ao=.12, grime=.25)
def cherries(n):        # shallow basket, late May
    r = random.Random(7); P = basketbody(.2, .26, .09) + [lathe([(.245, .082), (.15, .112), (0, .125)], 24, 'veg', '#3a0a0a', deg=180)]
    for i in range(270 if L0() else 90 if L1() else 24): t = math.sqrt((i + .5) / (270 if L0() else 90 if L1() else 24)); a = i * 2.39996; P.append(sphere(.0125 * (1 if L0() else 1.5), (.238 * t * math.cos(a), .238 * t * math.sin(a), .086 + .042 * (1 - t * t) + .006 * (i % 3)), 8, 'veg', r.choice(['#8a0f14', '#6a0a12', '#a51c1a', '#7a0c10'])))
    for i in range(18 if L0() else 0): a, t = r.uniform(0, 6.28), r.uniform(0, .2); P.append(tube([(t * math.cos(a), t * math.sin(a), .11), (t * math.cos(a) + r.uniform(-.03, .03), t * math.sin(a) + r.uniform(-.03, .03), .14)], .0009, 3, 'veg', '#6a7a30'))
    return finish(n, P, ao=.05, grime=.1)
def asparagus(n):      # tied bundles of Argenteuil asparagus
    r = random.Random(3); P = []
    for b in range(3):
        q = []
        for i in range(24 if L0() else 10): t = math.sqrt((i + .5) / 24) * .048; a = i * 2.4; x, y = t * math.cos(a), t * math.sin(a); o = lathe([(0, 0), (.008, 0), (.0085, .15), (.0085, .2), (.0075, .215), (.004, .235), (0, .24)], 7, 'veg', '#e8dfc4', at=(x, y, r.uniform(-.006, .006))); q.append(paintfn(o, lambda c, k: tuple(np.array(k) * (1 - s_(c.z)) + np.array(lin('#8d7a86')) * s_(c.z))))
        q += [lathe([(.057, z), (.06, z + .004), (.06, z + .012), (.057, z + .016)], 18, 'straw', '#c8a860') for z in (.05, .14)]; P += [move(o, (.125 * (b - 1), 0, .062), (-pi / 2, 0, .05 * (b - 1))) for o in q]
    return finish(n, P, ao=.05, grime=.1)
def s_(z): return max(0, min(1, (z - .13) / .08))
def sack(n, fill=True):
    N, M = seg(40, 12), seg(22, 7); V = []; F = []; H = .62
    for j in range(M + 1):
        t = j / M; z = H * (t if t < .86 else .86 + (t - .86) * -.35); rr = (.2 + .055 * math.sin(pi * min(1, t * 1.05)) ** .7) * (1 if t < .86 else 1 + (t - .86) * .75) * (min(1, .84 + t * 2.2))
        for i in range(N): a = tau * i / N; p = Vector((math.cos(a), math.sin(a), z * 2)); w = 1 + .05 * noise.noise(p * 2.1) + .02 * math.sin(a * 9 + 4 * noise.noise(p)) * (.3 + t); sq = 1 / max(abs(math.cos(a)), abs(math.sin(a))) ** .25; V.append((rr * w * sq * math.cos(a) * 1.12, rr * w * sq * math.sin(a) * .92, max(0, z + .012 * noise.noise(p * 3) * (t < .7))))
    F = [(j * N + i, j * N + (i + 1) % N, (j+1) * N + (i + 1) % N, (j+1) * N + i) for j in range(M) for i in range(N)]; P = [mesh(V, F, 'canvas', '#b8a27c')]
    P.append(lathe([(.255, H * .8), (.17, H * .86), (.08, H * .9), (0, H * .91)], 24, 'veg', '#9a7a4a', deg=180)); P += heap(lambda r: sphere(.032, segs=8, mat='veg', tint=r.choice(['#a8895a', '#8f7044', '#b89a68']), scale=(1.25, 1, .85)), 46 if fill else 0, .22, H * .815, .06); return finish(n, P, ao=.12, grime=.35)
def broom(n):       # birch besom
    r = random.Random(2); P = [tube([(0, 0, .5), (.004, 0, 1.0), (0, .003, 1.55)], .013, 8, 'oak', '#a89070')]
    for i in range(70 if L0() else 24 if L1() else 9): a = i * 2.4; t = math.sqrt((i + .5) / 70) if L0() else math.sqrt((i + .5) / 24); x, y = math.cos(a), math.sin(a); P.append(tube(spline([(x * .018, y * .018, .72), (x * .03 * t, y * .03 * t, .52), (x * .075 * t, y * .06 * t, .22), (x * (.12 * t + .01), y * .08 * t, r.uniform(0, .05))], 3), (lambda q: .004 - .0024 * q) if L0() else .006, 4 if L0() else 3, 'oak', r.choice(['#4a3222', '#5c4030', '#3a281c']), lo=3))
    P += [lathe([(.03, z), (.034, z + .004), (.034, z + .014), (.03, z + .018)], 14, 'wicker', '#b89a68') for z in (.56, .64)]; return finish(n, P, ao=.05, grime=.3)
def bucket(n):
    T = '#b8bcbc'; P = [lathe([(.1, .012), (.1, 0), (.104, 0), (.108, .02), (.142, .27), (.147, .272), (.15, .278), (.147, .284), (.14, .28)], 36, 'zinc', T, deg=45), _flip(lathe([(0, .016), (.102, .016), (.138, .278)], 32, 'zinc', '#8a8e8e', deg=60)), lathe([(.121, .1), (.125, .105), (.1262, .112), (.1235, .118)], 36, 'zinc', T), lathe([(0, .2), (.127, .2)], 28, 'liquid', '#6a6a60')]
    P += [tube(spline([(-.15, 0, .262), (-.145, .05, .22), (-.09, .125, .14), (0, .158, .11), (.09, .125, .14), (.145, .05, .22), (.15, 0, .262)], 4), .0035, 6, 'iron', '#4a4844'), tube([(-.045, .152, .113), (.045, .152, .113)], .011, 8, 'oak', '#a88a62')] + [box(.03, .008, .05, (s * .144, 0, .235), 'zinc', T, .002, rot=(0, 0, pi / 2)) for s in (-1, 1)]; return finish(n, P, ao=.08, grime=.3)
def plate(n, key):      # enamelled street plate, domed, on four screws; origin on the wall at its centre
    uv, W, H = atlas('signs', key); P = [box(W, .012, H, (0, .006, -H / 2), 'enamel', '#1b3f2c', .003)]; c = card('signs', key, (0, .0128, -H / 2)); P.append(c)
    if L0(): P += [sphere(.009, (x * (W / 2 - .022), .013, z * (H / 2 - .022)), 8, 'iron', '#5a4a3c', (1, .5, 1)) for x in (-1, 1) for z in (-1, 1)]
    return finish(n, P, ao=0, grime=.25, low=0, ground=False)

from functools import partial
GR = dict(street=[('morris', morris), ('kiosk', kiosk), ('urinal', urinal), ('bench', bench), ('tree_grille', grille), ('tree_corset', corset), ('hoarding', hoarding)],
 trade=[('barrel', barrel), ('barrel_small', lambda n: barrel(n, .52, .165, .205)), ('crate', crate), ('basket_cabbage', basket_cabbage), ('basket_carrots', basket_carrots), ('basket_cherries', cherries), ('asparagus', asparagus), ('sack', sack), ('broom', broom), ('bucket', bucket), ('shutter', shutter), ('shutters_stacked', shutters), ('flush_box', flush), ('drain', drain), ('kerb_1m', kerb)])
if __name__ == '__main__':
    arg = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    for g in (arg or ['lamps', *GR, 'plates']):
        reset(); out = []
        if g == 'lamps':
            for k in ('street', 'rue', 'square', 'multi', 'wall'): out += lamp_nodes(k)
        elif g == 'plates':
            json.load(open(os.path.join(ROOT, 'public/tex/signs.json')))
            for k in json.load(open(os.path.join(ROOT, 'public/tex/signs.json')))['signs']:
                if k.startswith('rue_'): out += lods('plate_' + k[4:], partial(plate, key=k), (1,))
        else:
            for name, fn in GR[g]: out += lods(name, fn, (.85, .45, .2) if g == 'street' else (.8, .4))
        export(f'artifacts/street/street_{g}.glb', out); pack(f'artifacts/street/street_{g}.glb', f'public/models/street_{g}.glb')
