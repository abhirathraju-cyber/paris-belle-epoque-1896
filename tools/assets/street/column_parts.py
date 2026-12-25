"""Ornament for the July Column: lettering, lions, cockerels, garlands, scrolls, medallions."""
import sys, os; sys.path.insert(0, os.path.dirname(__file__)); import lib; from lib import *
import column_figures as CF
BR = (.74, .72, .66); BRD = (.52, .50, .45); GI = (.92, .92, .92); V = Vector
def near(): return lib.Q > .7
def mid(): return lib.Q > .35

# ---- capitals drawn as strokes. (x, y) in 0..1 of the letter height; thick/thin by direction
C8 = lambda cx, cy, rx, ry, a0, a1, n: [(cx + rx * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cy + ry * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]
def glyphs(n):
    o = lambda *a: C8(*a, max(n, round(abs(a[5] - a[4]) / 58)) if n < 5 else round(n * max(1, abs(a[5] - a[4]) / 220)))
    return {'A': (.78, [(0,0),(.39,1)], [(.39,1),(.78,0)], [(.14,.34),(.64,.34)]), 'B': (.6, [(0,0),(0,1)], [(0,1),(.25,1)]+o(.25,.76,.27,.24,90,-90)+[(0,.52)], [(0,.52),(.28,.52)]+o(.28,.26,.31,.26,90,-90)+[(0,0)]),
     'C': (.75, o(.45,.5,.45,.5,48,312)), 'D': (.75, [(0,0),(0,1)], [(0,1),(.25,1)]+o(.25,.5,.48,.5,90,-90)+[(0,0)]), 'E': (.55, [(0,0),(0,1)], [(0,1),(.53,1)], [(0,.52),(.42,.52)], [(0,0),(.55,0)]), 'F': (.53, [(0,0),(0,1)], [(0,1),(.53,1)], [(0,.52),(.42,.52)]),
     'G': (.8, o(.45,.5,.45,.5,48,330)+[(.82,.42),(.55,.42)]), 'H': (.7, [(0,0),(0,1)], [(.7,0),(.7,1)], [(0,.52),(.7,.52)]), 'I': (.02, [(0,0),(0,1)]), 'J': (.35, [(.33,1),(.33,.2)]+o(.13,.2,.2,.2,0,-150)), 'K': (.65, [(0,0),(0,1)], [(.6,1),(0,.42)], [(.17,.58),(.65,0)]), 'L': (.52, [(0,1),(0,0)], [(0,0),(.52,0)]),
     'M': (.86, [(.04,0),(.08,1)], [(.08,1),(.43,.1)], [(.43,.1),(.78,1)], [(.78,1),(.84,0)]), 'N': (.72, [(0,0),(0,1)], [(0,1),(.72,0)], [(.72,0),(.72,1)]), 'O': (.9, o(.45,.5,.45,.5,0,360)), 'P': (.56, [(0,0),(0,1)], [(0,1),(.25,1)]+o(.25,.73,.30,.27,90,-90)+[(0,.46)]), 'Q': (.9, o(.45,.5,.45,.5,0,360), [(.5,.2),(.9,-.12)]),
     'R': (.62, [(0,0),(0,1)], [(0,1),(.25,1)]+o(.25,.75,.29,.25,90,-90)+[(0,.5)], [(.22,.5),(.64,0)]), 'S': (.52, o(.27,.75,.23,.25,40,270)+o(.25,.25,.27,.25,90,-140)), 'T': (.66, [(.33,0),(.33,1)], [(0,1),(.66,1)]), 'U': (.68, [(0,1),(0,.3)]+o(.34,.3,.34,.3,180,360)+[(.68,1)]), 'V': (.76, [(0,1),(.38,0)], [(.38,0),(.76,1)]), 'W': (1.1, [(0,1),(.28,0)], [(.28,0),(.55,.95)], [(.55,.95),(.82,0)], [(.82,0),(1.1,1)]),
     'X': (.72, [(0,1),(.72,0)], [(0,0),(.70,1)]), 'Y': (.7, [(0,1),(.35,.48)], [(.7,1),(.35,.48),(.35,0)]), 'Z': (.62, [(0,1),(.6,1),(0,0),(.62,0)]), '.': (.06, [(0,.0),(.07,.0)]), "'": (.08, [(.05,1),(.02,.8)]), ' ': (.3,), '-': (.3, [(0,.45),(.3,.45)]),
     '0': (.55, o(.27,.5,.27,.5,0,360)), '1': (.22, [(.02,.82),(.16,1),(.16,0)]), '2': (.55, o(.26,.72,.25,.28,160,-35)+[(0,0),(.55,0)]), '3': (.52, o(.24,.75,.23,.25,140,-90), o(.24,.26,.27,.26,90,-140)), '7': (.52, [(0,1),(.52,1),(.16,0)]), '8': (.54, o(.27,.75,.22,.25,0,360), o(.27,.25,.27,.25,0,360)), '9': (.55, o(.27,.7,.27,.3,0,360), [(.54,.7),(.44,.25),(.14,0)])}
def strokes(s, h, res=8, w=.15, thin=.075, serif=True, space=.2):
    """-> quads [(x, y) * 4], total width; as the reader sees them, x to the right"""
    G = glyphs(res); x = 0; out = []
    for ch in s:
        g = G.get(ch, G['O']); 
        for pl in g[1:]:
            for i, (a, b) in enumerate(zip(pl, pl[1:])):
                d = V((b[0] - a[0], b[1] - a[1])); L = d.length
                if L < 1e-6: continue
                d /= L; t = (thin + (w - thin) * abs(d.y) ** 1.5) / 2; n = V((-d.y, d.x)) * t; e = d * (t * .5 if len(pl) > 2 else 0)
                p0, p1 = V(a) - e, V(b) + e; out.append([((x + q.x) * h, q.y * h) for q in (p0 - n, p1 - n, p1 + n, p0 + n)])
            if serif and len(pl) == 2 and abs(pl[0][0] - pl[1][0]) < .5 and abs(pl[0][1] - pl[1][1]) > .5:
                for q in pl: y = min(max(q[1], .025), .975); out.append([((x + q[0] + u) * h, (y + v) * h) for u, v in ((-.13, -.025), (.13, -.025), (.13, .025), (-.13, .025))])
        x += g[0] + space
    return out, (x - space) * h
def lettering(quads, place, mat='gilt', tint=GI, depth=0):
    """place(x, y, proud) -> 3D. depth > 0 gives the letters sides"""
    VV, F = [], []
    for q in quads:
        k = len(VV); VV += [place(x, y, depth) for x, y in q]; F.append((k, k + 1, k + 2, k + 3))
        if depth: VV += [place(x, y, 0) for x, y in q]; F += [(k + (i + 1) % 4, k + i, k + 4 + i, k + 4 + (i + 1) % 4) for i in range(4)]
    return mesh(VV, F, mat, tint, smooth=False)
def flat_text(s, h, cx, z, y, depth=.02, mat='gilt', **k):
    q, w = strokes(s, h, res=6 if near() else 3, **k); return lettering(q, lambda x, yy, d: (cx - (x - w / 2) * 1, y + d, z + yy), mat, depth=depth if near() else 0)

# ---- sculpting: closed shapes fused in a voxel grid, smoothed, reduced
def fuse(parts, vox, smooth=4, target=3000, mat='bronze', tint=BR):
    o = join(parts, 'fuse'); m = o.modifiers.new('r', 'REMESH'); m.mode = 'VOXEL'; m.voxel_size = vox; m.adaptivity = 0; s = o.modifiers.new('s', 'SMOOTH'); s.factor = .5; s.iterations = smooth; apply_mods(o)
    t = tris(o); 
    if t > target: decimate(o, target / t)
    o.data.materials.clear(); o.data.materials.append(material(mat)); o.data.polygons.foreach_set('use_smooth', [True] * len(o.data.polygons))
    for l in list(o.data.uv_layers): o.data.uv_layers.remove(l)
    for l in list(o.data.color_attributes): o.data.color_attributes.remove(l)
    return paint(o, tint)
def ell(c, r, rot=None): o = sphere(1, segs=16, scale=r); return move(o, c, rot)
def hiq(fn):
    def w(*a, **k):
        q = lib.Q; lib.Q = 1.
        try: return fn(*a, **k)
        finally: lib.Q = q
    return w
_cache = {}
def master(key, fn):
    """build once, keep the mesh datablock, hand out copies"""
    if key not in _cache or key not in bpy.data.meshes: o = fn(); o.data.name = key; o.data.use_fake_user = True; _cache[key] = 1; bpy.data.objects.remove(o)
    me = bpy.data.meshes[key].copy(); o = bpy.data.objects.new(key, me); bpy.context.scene.collection.objects.link(o); return o
@hiq
def _lionhead(target):
    rnd = random.Random(7); P = [ell((0, 0, .05), (.26, .24, .27)), ell((0, .22, -.05), (.145, .18, .11)), tube([(0, .12, .20), (0, .27, .10), (0, .385, -.005)], [.085, .068, .055], 12), ell((0, .415, -.02), (.062, .032, .034)),
        ell((0, .20, -.235), (.10, .13, .055)), ell((0, .295, -.225), (.06, .04, .05))]
    for s in (-1, 1): P += [ell((s*.066, .335, -.095), (.078, .088, .062)), tube([(s*.045, .235, .155), (s*.115, .235, .165), (s*.19, .15, .13)], [.03, .044, .025], 10), ell((s*.165, .13, -.04), (.10, .10, .12)), ell((s*.27, .03, .245), (.075, .035, .08)), ell((s*.09, .20, .085), (.052, .05, .036))]
    for ring, (n, r0, r1, y0, y1, w) in enumerate([(17, .22, .40, .14, .10, .046), (20, .28, .50, .04, -.02, .055), (20, .34, .56, -.08, -.16, .06)]):
        for i in range(n):
            a = tau * (i + .5 * (ring % 2)) / n + rnd.uniform(-.06, .06); 
            if ring == 0 and abs(a - 1.5 * pi) < .30: continue
            c, s = math.cos(a), math.sin(a); k = 1.22 if s < 0 else 1.0; R1 = r1 * k * rnd.uniform(.92, 1.08); tw = rnd.uniform(.10, .26) * (1 if c > 0 else -1)
            pts = [(c * r0, y0, s * r0 + .02), (math.cos(a + tw * .1) * (r0 * .5 + R1 * .5), y0 * .4 + y1 * .6 + .055, math.sin(a + tw * .1) * (r0 * .5 + R1 * .5) + .02), (math.cos(a - tw * .5) * R1 * .86, y1 + .02, math.sin(a - tw * .5) * R1 * .86), (math.cos(a - tw) * R1, y1 - .0, math.sin(a - tw) * R1)]
            P.append(tube(spline(pts, 5), lambda t, w=w: w * (.75 + .5 * math.sin(pi * t)) * (1 - .72 * t * t), 8, squash=(1, .8)))
    P.append(ell((0, -.08, .0), (.36, .12, .38))); o = fuse(P, .0125, 2, target)
    ey = [sphere(.026, (s * .098, .238, .088), 8, 'bronze', BR) for s in (-1, 1)]; return join([o] + ey, 'lh')
def lionhead(size, mat='bronze', tint=BR, target=2600):
    o = master('lionhead%d' % target, lambda: _lionhead(target)); o.data.materials.clear(); o.data.materials.append(material(mat)); paint(o, tint); return move(o, scale=size)
@hiq
def _lion():
    """Barye's walking lion, 2.3 m; walks to the reader's left. local X = -reader's right, Y out"""
    L = lambda x, y, z: (-x, y, z); rnd = random.Random(4)
    P = [tube(spline([L(-.55, .13, .80), L(-.2, .13, .80), L(.15, .13, .79), L(.42, .13, .83), L(.66, .12, .78)], 4), lambda t: [.25, .235, .20, .205, .19][min(4, int(t * 4.99))], 14, squash=(1, .85)),
         ell(L(-.42, .20, .72), (.19, .13, .26)), ell(L(.50, .20, .70), (.20, .13, .25)), ell(L(-.10, .16, .70), (.30, .15, .17)), ell(L(-.66, .15, .86), (.24, .17, .30)), ell(L(-.60, .16, .60), (.17, .14, .24))]
    def leg(pts, r): return [tube(spline([L(*p) for p in pts], 5), lambda t: np.interp(t, np.linspace(0, 1, len(r)), r), 10)]
    P += leg([(-.44, .24, .72), (-.40, .26, .47), (-.42, .25, .27), (-.45, .24, .07)], [.13, .095, .062, .066]) + [ell(L(-.50, .25, .055), (.115, .075, .055))]
    P += leg([(-.62, .07, .62), (-.76, .08, .44), (-.82, .08, .24), (-.90, .08, .08)], [.12, .085, .06, .06]) + [ell(L(-.95, .09, .055), (.115, .07, .055))]
    P += leg([(.52, .24, .72), (.36, .27, .50), (.50, .24, .27), (.44, .24, .07)], [.17, .115, .058, .06]) + [ell(L(.39, .25, .055), (.115, .075, .055))]
    P += leg([(.60, .07, .66), (.62, .08, .46), (.84, .07, .29), (.84, .07, .08)], [.15, .10, .055, .058]) + [ell(L(.79, .08, .055), (.11, .07, .055))]
    P.append(tube(spline([L(.76, .10, .88), L(.92, .11, .78), L(.95, .12, .55), L(1.05, .13, .38), L(1.22, .13, .40)], 6), [.045 - .001 * i for i in range(25)][:25], 8)); P.append(tube(spline([L(1.16, .13, .37), L(1.26, .14, .42), L(1.36, .13, .55)], 4), lambda t: .055 * math.sin(pi * (t * .85 + .12)) + .008, 8))
    for i in range(64):                       # mane falling back and down over neck, shoulder and chest
        u, v = rnd.random(), rnd.random(); x0 = -.84 + .34 * u; z0 = 1.12 - .62 * v; y0 = .30 - .16 * abs(v - .45) + .01; dx = .10 + .09 * (1 - v); dz = -.15 - .06 * v
        P.append(tube(spline([L(x0, y0 - .035, z0 + .03), L(x0 + dx * .3, y0 + .03, z0 + dz * .35), L(x0 + dx * .9, y0 + .015, z0 + dz * .8), L(x0 + dx * 1.2, y0 - .02, z0 + dz * 1.25)], 4), lambda t: .042 * (1 - t) ** .5 + .006, 7))
    b = fuse(P, .0165, 3, 5500); h = master('lionhead3000', lambda: _lionhead(3000)); move(h, scale=.50); move(h, L(-.88, .22, .95), (0, 0, math.radians(-58))); return join([b, h], 'li')
def lion(): return master('lion', _lion) if near() else decimate(master('lion', _lion), .25 if mid() else .06)
@hiq
def _cock():
    P = [tube(spline([(0, -.20, .56), (0, -.06, .49), (0, .10, .50), (0, .19, .60), (0, .215, .74), (0, .24, .84)], 4), lambda t: np.interp(t, [0, .2, .4, .6, .8, 1], [.07, .15, .155, .115, .07, .055]), 14), ell((0, .25, .865), (.05, .065, .055)), tube([(0, .30, .865), (0, .37, .845)], [.026, .003], 8)]
    for s in (-1, 1): P += [tube(spline([(s*.075, -.02, .42), (s*.085, .02, .30), (s*.08, -.01, .18)], 4), [.085, .08, .073, .065, .058, .05, .042, .034, .028], 10), tube([(s*.08, -.01, .18), (s*.08, .01, .07)], .022, 8), ell((s*.033, .275, .79), (.018, .025, .04))] + [tube([(s*.08, .01, .075), (s*.08 + dx, .01 + dy, .06)], [.02, .012], 6) for dx, dy in ((0, .12), (-.06, .09), (.06, .09), (0, -.08))]
    b = fuse(P, .012, 3, 2200); O = [b]
    comb = [(-.02, .03), (.0, .10), (.02, .055), (.045, .125), (.065, .06), (.09, .115), (.10, .045), (.115, .07), (.12, .0), (.05, -.01)]
    c = prism([(p[0], p[1]) for p in comb][::-1], .018, 'bronze', BR, .004); move(c, rot=(0, 0, pi / 2)); move(c, (0, .19, .895)); O.append(c)
    rnd = random.Random(2)
    def f(base, d, n, L, w, bend): d = V(d).normalized(); n = V(n); n = (n - d * n.dot(d)).normalized(); e = n.cross(d); q = CF.blade(L, w, 3, 2, bend, thick=.012); M = Matrix((d, e, n)).transposed().to_4x4(); M.translation = V(base); q.data.transform(M); O.append(CF.dress(q, 'bronze', BR))
    for s in (-1, 1):
        for i in range(6): f((s*(.148 - .003*i), .10 - .03*i, .58 - .012*i), (0, -.9, -.42 - .05*i), (s, 0, .1), .34 - .02*i, .036, -.03)
        for i in range(6): f((s*.155, .12 - .04*i, .60 - .012*i), (0, -.65, -.6), (s, 0, .2), .14, .036, -.02)
    for i in range(16): a = tau * i / 16; f((math.cos(a)*.06, .215 + math.sin(a)*.055, .78), (math.cos(a)*.42, math.sin(a)*.42 - .25, -1), (math.cos(a), math.sin(a), .2), .21, .024, -.02)
    for i in range(11):
        s = (i % 2) * 2 - 1; k = i / 10; h = .98 - .42 * k; O.append(tube(spline([(s*.02, -.17, .55), (s*(.03+.03*k), -.27, .55 + (h-.55)*.75), (s*(.04+.05*k), -.42, h), (s*(.05+.06*k), -.57, h - .10), (s*(.05+.07*k), -.63 + .05*k, h - .30)], 4), lambda t: .034 * math.sin(pi * min(1, .15 + t * .86)) + .003, 5, 'bronze', BR, squash=(.35, 1.2), up=(1, 0, 0)))
    return join(O, 'co')
def cock(): o = master('cock', _cock); return o if near() else decimate(o, .3 if mid() else .08)
def garland(pts, r, dens=1., leaf=1., up=(0, 1, 0), mat='bronze', tint=BR):
    """swag of leaves and berries along a path; r = fn(t)"""
    core = tube(pts, (lambda t: r(t) * .86), 8, mat, BRD); 
    core['keep'] = 0
    if not mid(): return [paint(core, tint)]
    P, T, U = frames(pts); L = sum((b - a).length for a, b in zip(P, P[1:])); rm = max(r(i / 10) for i in range(11)); step = rm * .72 * leaf / dens * (1 if near() else 2.2); n = int(L / step); VV, F = [], []; rnd = random.Random(int(L * 1000))
    for i in range(n):
        t = (i + .5) / n; q = t * (len(P) - 1); k = min(len(P) - 2, int(q)); p = P[k].lerp(P[k+1], q - k); tn = T[k]; u = U[k]; w = tn.cross(u); R = r(t); m = 5; dirs = 1 if t < .5 else -1
        for j in range(m):
            a = tau * (j + .5 * (i % 2)) / m + rnd.uniform(-.2, .2); o = u * math.cos(a) + w * math.sin(a)
            if o.dot(V(up)) < -.45: continue
            b = p + o * R * .80; s = rm * .74 * leaf * rnd.uniform(.8, 1.15); e = tn.cross(o); k0 = len(VV)
            if (i * 7 + j * 3) % 5 == 0:       # berry
                c = b + o * s * .15; q_ = s * .42; VV += [c + o * q_, c + e * q_, c + tn * q_, c - e * q_, c - tn * q_]; F += [(k0, k0+1, k0+2), (k0, k0+2, k0+3), (k0, k0+3, k0+4), (k0, k0+4, k0+1)]
            else:
                d = (tn * dirs + o * .42 + e * rnd.uniform(-.5, .5)).normalized(); e2 = o.cross(d).normalized(); VV += [b - d * s * .55, b + e2 * s * .42 + o * s * .05, b + d * s * .95 + o * s * .12, b - e2 * s * .42 + o * s * .05, b + d * s * .1 + o * s * .28]; F += [(k0+4, k0+0, k0+3), (k0+4, k0+3, k0+2), (k0+4, k0+2, k0+1), (k0+4, k0+1, k0+0)]
    lv = mesh(VV, F, mat, tint); 
    # outward winding
    sharp(lv, 115); lv['keep'] = 0; return [core, lv]
def spiral(c, r, turns, a0, d, n=14, grow=.12):
    """2D scroll, from outside in: list of (x, y)"""
    n = max(6, int(n * min(1, lib.Q + .2))); return [(c[0] + r * (1 - (1 - grow) * i / n) * math.cos(a0 + d * tau * turns * i / n), c[1] + r * (1 - (1 - grow) * i / n) * math.sin(a0 + d * tau * turns * i / n)) for i in range(n + 1)]
def palmette(w, h, lobes=7, out=.0, thick=.05, mat='bronze', tint=BR, curl=0., fine=True):
    """ribbed shell leaf in the XZ plane, front +Y, base at the origin; curl throws the tips forward"""
    c = 4 if near() and fine else 2; lobes = lobes if mid() else 3; rows = 6 if near() and fine else 4 if mid() else 2; N = lobes * c; VV, F = [], []; am = 1.15
    for j in range(rows + 1):
        t = j / rows
        for i in range(N + 1):
            s = 2 * i / N - 1; a = s * am; ph = abs(math.sin(pi * i / c)); L = h * (1 - .40 * abs(s) ** 1.8) * (.86 + .14 * ph ** .7 if t > .7 else 1); q = t ** .85
            x = math.sin(a) * L * q * (w * .5 / (h * .60 * math.sin(am))); z = L * q * math.cos(a * .82); y = thick * (.45 + .55 * ph) * math.sin(pi * min(1, .12 + t * .80)) + curl * t ** 2.2
            z -= curl * .35 * max(0, t - .8) * 5 * (1 if curl > 0 else 0) * .5; VV.append((-x, y, z))
    for j in range(rows):
        for i in range(N): k = j * (N + 1) + i; F.append((k, k + 1, k + N + 2, k + N + 1))
    k = len(VV); 
    if curl: VV += [(x, y - .02, z - .01) for x, y, z in VV]; F += [tuple(q + k for q in f[::-1]) for f in F]          # a back, where it can be seen
    return [sharp(mesh(VV, F, mat, tint), 80)]
def medallion(k, r=.37):
    """bronze roundel facing +Y: 0 cross of July, 1 Medusa, 2 the Charter, 3 scales"""
    P = [lathe([(r * .1, .0), (r * .74, .0), (r * .79, .03), (r * .87, .03), (r * .93, .055), (r, .045), (r, -.02)][::-1], 22, 'bronze', BRD, rot=(-pi / 2, 0, 0), lo=8)]; P[0]['keep'] = 1
    if not mid(): return P
    if near(): P += []
    q = r / .37
    if k == 0:
        for i in range(3 * 4): a = tau * i / 12; P.append(tube([(0, .02, 0), (.24 * q * math.cos(a), .02, .24 * q * math.sin(a))], [.012, .03 if i % 2 else .045], 4, 'bronze', BR, squash=(1, .7)))
        P.append(ell2((0, .03, 0), (.10, .035, .10)))
    elif k == 1:
        P += [ell2((0, .03, -.01), (.115, .075, .145)), ell2((0, .10, -.02), (.018, .03, .045)), ell2((0, .085, -.085), (.04, .02, .014))] + [ell2((s * .045, .085, .03), (.026, .015, .014)) for s in (-1, 1)]
        rnd = random.Random(k)
        for i in range(16 if near() else 8): a = tau * i / (16 if near() else 8); P.append(tube(spline([(.09*math.cos(a), .03, .12*math.sin(a)), (.17*math.cos(a+.2), .06, .18*math.sin(a+.2)), (.235*math.cos(a-.05), .03, .235*math.sin(a-.05))], 3), [.026, .025, .024, .022, .018, .012, .006], 5, 'bronze', BR))
    elif k == 2: P += [box(.13, .03, .30, (s * .072, .02, -.15), 'bronze', BR, .008) for s in (-1, 1)] + [ell2((0, .04, .19), (.05, .02, .05))] + [box(.09, .01, .012, (s * .072, .038, -.10 + .045 * i), 'bronze', BRD, 0) for s in (-1, 1) for i in range(5)]
    else: P += [tube([(0, .03, -.2), (0, .03, .2)], .014, 6, 'bronze', BR), tube([(-.17, .03, .15), (0, .035, .17), (.17, .03, .15)], .012, 6, 'bronze', BR)] + [ell2((s * .165, .03, -.05), (.075, .03, .022)) for s in (-1, 1)] + [tube([(s * .165, .03, .15), (s * (.165 + e * .065), .03, -.04)], .005, 4, 'bronze', BR) for s in (-1, 1) for e in (-1, 1)] + [ell2((0, .03, .21), (.03, .03, .03))]
    return P
def ell2(c, r): return move(sphere(1, segs=8 if max(r) > .06 else 6, mat='bronze', tint=BR, scale=r), c)
NAMES = '''ADAM ALLARD ANDRE ARNOUX AUBERT AUBRY BAILLY BARBIER BARON BARRE BAUDIN BAZIN BEGUIN BELIN BENARD BERGER BERNARD BERTHELOT BERTIN BERTRAND BESSON BIGOT BLANCHARD BLONDEL BOIVIN BONNET BOUCHER BOULANGER BOURDON BOURGEOIS BOUVIER BOYER BRETON BRUNEAU BRUNET BUISSON CAMUS CARLIER CARON CARPENTIER CARRE CHARLES CHARPENTIER CHAUVIN CHEVALIER CLEMENT COLAS COLIN COLLET CORDIER COURTOIS COUSIN DANIEL DAVID DELAUNAY DENIS DESCHAMPS DEVAUX DIDIER DUBOIS DUCHESNE DUFOUR DUMAS DUMONT DUPONT DUPUIS DURAND DUVAL ETIENNE FAIVRE FERRAND FLEURY FONTAINE FOURNIER FRANCOIS GAILLARD GARNIER GAUTHIER GERARD GERMAIN GILBERT GILLET GIRARD GIRAUD GODARD GUERIN GUILLOT HAMEL HEBERT HENRY HERVE HUBERT HUET HUMBERT JACOB JACQUET JOLY JOUBERT JULIEN KLEIN LACROIX LAMBERT LAMY LANGLOIS LAPORTE LAURENT LEBLANC LEBRUN LECLERC LECOMTE LEFEVRE LEGER LEGRAND LEJEUNE LEMAIRE LEROUX LEROY LESAGE LUCAS MAILLARD MALLET MARCHAL MARCHAND MARECHAL MARIE MARTEL MARTIN MASSON MATHIEU MENARD MERCIER MEUNIER MICHEL MILLET MOREAU MOREL MORIN MOULIN MULLER NANCY NICOLAS NOEL OLIVIER PARIS PASQUIER PELLETIER PERRET PERRIN PETIT PHILIPPE PICARD PIERRE POIRIER PREVOST PRUDHOMME RAYMOND REMY RENARD RENAUD RENAULT RICHARD RIVIERE ROBERT ROGER ROLLAND ROUSSEAU ROUSSEL ROUX ROYER SAUER SCHNEIDER SIMON THIERRY THOMAS TESSIER VALLEE VASSEUR VERDIER VIDAL VINCENT VOISIN WEBER ALEXANDRE ANCEL ANTOINE ARNAUD AUGER BACHELET BARBE BARDIN BARTHELEMY BASSET BAUDRY BEAUFILS BEAUMONT BECKER BELLANGER BENOIT BERNIER BERTHIER BIDAULT BILLARD BINET BLIN BLOT BOCQUET BODIN BOIS BONNEAU BOSSU BOUCHARD BOUDET BOULAY BOUQUET BOURGUIGNON BOUTIN BRIAND BROSSARD BUREAU CADET CAILLOT CALLOT CARTIER CHAMPION CHAPELLE CHAPUIS CHARDIN CHARRON CHAUVEAU CHEVREAU CLAUDEL COCHET COLLIN COMBES CONSTANT CORNU COSTE COTTIN COULON CREPIN DAUPHIN DEBRAY DELACOUR DELAMARE DELATTRE DELMAS DESBOIS DESCHAMP DESNOYERS DEVILLE DORE DOUCET DROUET DUBUISSON DUCLOS DUMOULIN DUPRE DURIEUX DUTHEIL DUVIVIER EVRARD FABRE FAUCHER FAURE FAVRE FERRY FLAMENT FOUCHER FOUQUET FOURNEL FREMONT GABRIEL GALLET GAUDIN GEOFFROY GIBERT GODEFROY GOSSELIN GOUJON GRANDJEAN GRANGER GRENIER GROS GUIBERT GUILLAUME GUYOT HARDY HENNEQUIN HOUDIN IMBERT JACQUEMIN JAMET JOURDAN LABBE LACOMBE LAFON LAINE LALLEMAND LANDRY LAROCHE LAVIGNE LEBEAU LEBON LEDOUX LEFORT LEGAY LELONG LEMOINE LENOIR LEPAGE LERAY LETELLIER LEVASSEUR LHOMME LOISEAU MAGNIER MAHIEU MAITRE MANGIN MARTINET MARTY MAURICE MAURY MENAGER MERLE MEYER MIGNOT MOLLET MONNIER MORAND MOUTON NAUDIN NORMAND PAGES PARENT PASCAL PAYEN PEPIN PERRAULT PETITJEAN PICHON PINEAU POTIER POULAIN PROST PRUVOST RAGOT RAVEL REGNIER REY RIGAUD ROCHE RODIER ROLLIN ROSSIGNOL ROUSSET SABATIER SALMON SAVARY SCHMITT SEGUIN SERGENT TANGUY TARDIEU THIBAULT THUILLIER TOURNIER TOUTAIN TRICOT VACHER VAILLANT VALENTIN VERNET VIARD VILLAIN VILLETTE WAGNER WALTER'''.split()
