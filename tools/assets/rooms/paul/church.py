"""Saint-Paul-Saint-Louis, inside (1627-41, the Jesuits' church): one tall nave of three bays with chapels and galleries behind arches, shallow transepts, dome on a drum over the crossing, round apse.
Blender frame: origin on the floor under the dome, +Y towards the high altar (walking in), +X right, z up, metres. Plan and order of things known (docs/SOURCES.md); sizes are a little smaller than the real ones and inferred.
Walls are drawn flat, x along the wall, y into it, and turned into place. Uses the Temple's tools (tools/assets/temple)."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../temple'))
from things import *; import lib, things
A = 4.6; BAY_ = 6.2; NB = 3; Y0 = -A - NB * BAY_; TOP = 15.2; DEEP = 4.6; DR0, DR1 = TOP + A, TOP + A + 6.6
S1 = (.60, .565, .49); S2 = (.64, .60, .515); FL = (.36, .335, .29); GOLD = (.62, .44, .16); DK2 = '#3a2415'; rr = random.Random(1641)
XS = [(-NB * BAY_ / 2 + BAY_ * (i + .5)) for i in range(NB)]; YC = (Y0 - A) / 2
def put(o, side, y, off=0):
    s = 1 if side == 'e' else -1; return [move(turn(q, 90 * s), (s * (A + off), y, 0)) for q in lib._flat([o])]
def wall(line, th, holes=(), sx=.5, sz=.7, t=S1, hide=lambda P: False):
    o = prism(line, th, 'stone', t, 0, (0, th / 2, 0), holes=list(holes)); cuts(o, sx, sz); x0, x1 = min(p[0] for p in line), max(p[0] for p in line); return drop(o, lambda P: min(p.y for p in P) > th - .005 or max(p.z for p in P) < .002 or min(p.x for p in P) > x1 - .002 or max(p.x for p in P) < x0 + .002 or hide(P))      # no caps: they lie in the next wall's face
half = [(-A, 0), (A, 0), (A, TOP)] + arc(0, TOP, A, 0, pi, 32)[1:]
def vault(L, holes=(), th=.9):
    """half a barrel, unrolled: x along, z up the curve. Gives the piece over the right-hand wall (+X), its long way on Y"""
    q = A * pi / 2; o = prism([(-L / 2, 0), (L / 2, 0), (L / 2, q), (-L / 2, q)], th, 'stone', S1, 0, (0, th / 2, 0), holes=list(holes)); cuts(o, .5, .32); drop(o, lambda P: min(p.y for p in P) > th - .005 or max(p.z for p in P) < .002 or min(p.z for p in P) > q - .002 or min(p.x for p in P) > L / 2 - .002 or max(p.x for p in P) < -L / 2 + .002)
    def f(v): t = v.z / A; r = A + v.y; return Vector((r * math.cos(t), -v.x, TOP + r * math.sin(t)))
    lib._boxuv(o.data); bend(o, f); return sharp(o, 32)
def barrel(yc, L, holes=()):
    return [move(vault(L, holes), (0, yc, 0)), move(vault(L, holes), (0, yc, 0), (0, 0, pi))]
def drum(p): a = p.x / A; r = A + p.y; return Vector((r * math.sin(a), r * math.cos(a), p.z))
def keep_y(o, y):
    """only what lies beyond y"""
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, y, 0), plane_no=(0, -1, 0), clear_outer=True); bm.to_mesh(o.data); bm.free(); return o
# ---------------------------------------------------------------- great surfaces
CH_X = 9.9; CEIL = 8.5; GAL = 8.8       # outer face of the chapels, their ceiling, floor of the galleries
def great():
    out = []; L = NB * BAY_
    arches = [arched(x, 3.9, .002, 5.7, None, 20) for x in XS]; gal = [arched(x, 3.0, GAL + .02, 11.6, None, 16) for x in XS]
    for s in ('e', 'w'):
        sg = 1 if s == 'e' else -1; out += put(wall([(-L / 2, 0), (L / 2, 0), (L / 2, TOP), (-L / 2, TOP)], .9, arches + gal), s, YC)
        low = [arched(x, 1.5, 3.4, 5.9, None, 10) for x in XS]; high = [arched(x, 1.5, 10.0, 12.2, None, 10) for x in XS]
        out += put(wall([(-L / 2, 0), (L / 2, 0), (L / 2, 14.4), (-L / 2, 14.4)], .6, low + high, .7, .9), s, YC, CH_X - A)
        W = CH_X - A - .9; X = sg * (A + .9 + W / 2)
        for i in range(NB + 1): out.append(cuts(box(W, .9 if 0 < i < NB else .5, 14.4, (X, Y0 + BAY_ * i + (.27 if i == 0 else -.27 if i == NB else 0), 0), 'stone', S1, 0), 0, .9))
        out += [box(W + .02, L, GAL - CEIL, (X, YC, CEIL), 'stone', S1, 0), box(W + 1.9, L, .2, (X, YC, 14.4), 'stone', S1, 0)]
        # transept: its end wall with a tall window, two short sides; the choir's bay has the same sides
        for y, d in ((A, 0), (-A, 180)): out.append(move(turn(wall([(-DEEP / 2, 0), (DEEP / 2, 0), (DEEP / 2, TOP), (-DEEP / 2, TOP)], .5), d), (sg * (A + DEEP / 2), y, 0)))
        out += put(wall(half, .8, [arched(0, 2.6, 7.6, 11.2, None, 16), arched(0, 3.6, 16.0, 17.0, None, 16)], .5, .7), s, 0, DEEP); out += [move(o, (sg * (A + DEEP / 2), 0, 0), (0, 0, pi / 2)) for o in barrel(0, DEEP)]
        out += put(wall([(-DEEP / 2, 0), (DEEP / 2, 0), (DEEP / 2, TOP), (-DEEP / 2, TOP)], .5), s, A + DEEP / 2)
    clere = [arched(x, 1.9, .75, 2.3, None, 12) for x in XS]; out += barrel(YC, L, clere) + barrel(A + DEEP / 2, DEEP)
    out.append(move(turn(wall(half, .9, [arched(0, 2.3, .002, 4.3, .35, 10), arched(0, 3.0, 9.6, 14.2, None, 16)]), 180), (0, Y0, 0)))
    # crossing: four hanging corners, drum with eight windows, dome
    R2 = A * math.sqrt(2)
    for k in range(4):
        V, F = [], []; n, m = 14, 18
        for j in range(n + 1):
            h = A * j / n * .9999; r = math.sqrt(R2 * R2 - h * h); a0 = math.acos(min(1, A / r))
            for i in range(m + 1): a = a0 + (pi / 2 - 2 * a0) * i / m; V.append((r * math.cos(a), r * math.sin(a), TOP + h))
        for j in range(n):
            for i in range(m): q = j * (m + 1) + i; F.append((q + m + 1, q + m + 2, q + 1, q))
        out.append(move(mesh(V, F, 'stone', S1), (0, 0, 0), (0, 0, k * pi / 2)))
    e = A * pi / 8
    for k in range(8): o = wall([(-e, DR0), (e, DR0), (e, DR1), (-e, DR1)], .8, [arched(0, 1.35, DR0 + 1.7, DR0 + 4.6, None, 12)], .3, .6, hide=lambda P: min(p.x for p in P) > e - .002 or max(p.x for p in P) < -e + .002 or min(p.z for p in P) > DR1 - .002 or max(p.z for p in P) < DR0 + .002); lib._boxuv(o.data); bend(o, drum); out.append(turn(o, k * 45 + 22.5))
    tc = math.acos(1.0 / A); zt = DR1 + A * 1.05 * math.sin(tc); d = lathe([(A * math.cos(t), DR1 + A * 1.05 * math.sin(t)) for t in np.linspace(0, tc, 18)] + [(1.0, zt + 1.9), (.7, zt + 2.4), (0, zt + 2.6)], 96, 'stone', S1, deg=180); d.data.flip_normals(); out.append(d)
    # apse
    w = A * pi / 5
    for i in range(5): o = wall([(-w / 2, 0), (w / 2, 0), (w / 2, TOP), (-w / 2, TOP)], .8, [arched(0, 1.6, 8.6, 12.6, None, 12)] if i in (1, 2, 3) else [], .3, .7, hide=lambda P: min(p.x for p in P) > w / 2 - .002 or max(p.x for p in P) < -w / 2 + .002); lib._boxuv(o.data); bend(o, drum); out.append(move(turn(o, -72 + 36 * i), (0, A + DEEP, 0)))
    c = lathe([(A * math.cos(t), A * math.sin(t)) for t in np.linspace(0, pi / 2, 18)], 96, 'stone', S1, deg=180); c.data.flip_normals(); out.append(move(keep_y(c, 0), (0, A + DEEP, TOP)))
    # floor: stone, two steps up to the choir
    def flat(x0, x1, y0, y1, z, mat='flag', t=FL): return cuts(box(x1 - x0, y1 - y0, .17, ((x0 + x1) / 2, (y0 + y1) / 2, z - .17), mat, t, 0), .9, 0)
    out += [flat(-CH_X, CH_X, Y0 - 1, -A, 0), flat(-A - DEEP, A + DEEP, -A, A, 0), flat(-A, A, A, A + DEEP + A + .2, .34, 'flag', (.42, .38, .31)), flat(-A, A, A - .35, A + .02, .17)]
    return out
# ---------------------------------------------------------------- carved work
def pil(h, w=.92):
    """giant Corinthian pilaster, foot to under the entablature at h"""
    k = h - .96; out = [block(0, 0, w + .30, .9, .34), block(0, .9, w + .36, .08, .37), block(0, .98, w + .2, .16, .28), block(0, 1.14, w + .08, .06, .23), cuts(block(0, 1.2, w, k - 1.26, .18, t=S2, b=.012), .3, .7), bar([(-w / 2 - .02, k - .06), (w / 2 + .02, k - .06)], .06, .22)]
    c = capital(w)
    for o in c: move(o, (0, 0, k - 7.92))
    return out + c
ENT = [(.0, 0), (.20, 0), (.20, .22), (.24, .25), (.24, .50), (.31, .60), (.31, .66), (.20, .68), (.20, 1.22), (.27, 1.27), (.33, 1.36), (.33, 1.52), (.42, 1.55), (.42, 1.72), (.86, 1.74), (.86, 1.88), (.96, 2.0), (.96, 2.06), (.4, 2.16), (.0, 2.2)]
def entablature_(z=TOP - 2.2):
    """one unbroken line round nave, transepts, choir and apse; dentils under its shelf"""
    c = [(A, Y0), (A, -A), (A + DEEP, -A), (A + DEEP, A), (A, A), (A, A + DEEP)] + [(A * math.cos(t), A + DEEP + A * math.sin(t)) for t in np.linspace(0, pi, 41)[1:-1]] + [(-A, A + DEEP), (-A, A), (-A - DEEP, A), (-A - DEEP, -A), (-A, -A), (-A, Y0)]
    o = moulding([(-p, z + q) for p, q in ENT], c, 'stone', S2, False); o.data.flip_normals(); bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.subdivide_edges(bm, edges=[e for e in bm.edges if e.calc_length() > 1.2], cuts=9); bm.to_mesh(o.data); bm.free(); out = [sharp(o, 35)]
    for a, b in zip(c, c[1:]):
        a, b = Vector((*a, 0)), Vector((*b, 0)); L = (b - a).length; d = (b - a) / L; n = Vector((-d.y, d.x, 0)); k = max(1, int(L / .34))
        for i in range(k): p = a + d * ((i + .5) * L / k) + n * .40; out.append(box(.17, .22, .17, (p.x, p.y, z + 1.55), 'stone', S2, .006, rot=(0, 0, math.atan2(d.y, d.x))))
    return out
def ribs(yc):
    P = arc(0, 0, A, 0, pi, 40); out = []
    for y in yc:
        V = [(x * (1 - e / A), y + s, TOP + z * (1 - e / A)) for x, z in P for s, e in ((-.46, 0), (-.46, .10), (-.36, .16), (.36, .16), (.46, .10), (.46, 0))]; F = [(i * 6 + k, i * 6 + k + 1, i * 6 + 7 + k, i * 6 + 6 + k) for i in range(40) for k in range(5)]; o = mesh(V, F, 'stone', S2)
        if o.data.polygons[2 + 5 * 20].normal.z > 0: o.data.flip_normals()
        out.append(sharp(o, 30))
    return out
def balusters(w, z, out_=.10):
    o = [block(0, z, w, .10, .2 + out_, t=S2), block(0, z + .86, w, .10, .24 + out_, t=S2)]; n = int(w / .26)
    for i in range(n): x = -w / 2 + w * (i + .5) / n; o.append(lathe([(.07, z + .10), (.07, z + .16), (.045, z + .2), (.085, z + .38), (.04, z + .66), (.055, z + .74), (.07, z + .78), (.07, z + .86)], 8, 'stone', S2, at=(x, -.12, 0)))
    return o
def painting(w, h, seed):
    """an old dark canvas in a gilt frame: warm figures coming out of brown shadow. Nothing copied"""
    n, m = 34, int(34 * h / w); V = [((i / n - .5) * w, -.03, j / m * h) for j in range(m + 1) for i in range(n + 1)]; o = mesh(V, [(j * (n + 1) + i, j * (n + 1) + i + 1, j * (n + 1) + i + n + 2, j * (n + 1) + i + n + 1) for j in range(m) for i in range(n)], 'paper', (.05, .035, .02)); q = random.Random(seed); fig = [(q.uniform(-.32, .32), q.uniform(.12, .5), q.uniform(.07, .13), q.uniform(.17, .30), q.choice([(.30, .05, .03), (.05, .09, .20), (.34, .26, .16), (.24, .16, .05), (.10, .14, .09)])) for _ in range(6)]
    def f(c, k):
        x, y = c.x / w, c.z / h; b = np.array((.045, .032, .018)) * (.6 + fbm(c, 1.1, 3)); s = max(0, 1 - math.hypot((x - .08) / .55, (y - .86) / .34)); b = b + np.array((.42, .30, .12)) * s * s * .8
        for a, z, rw, rh, t in fig:
            e = math.hypot((x - a - .12 * (y - z)) / rw, (y - z) / rh); g = max(0, 1 - e) ** .6; b = b * (1 - g) + np.array(t) * g * (.45 + .75 * max(0, .5 + (a - x) / rw * .5 + (y - z)))
            e2 = math.hypot((x - a - .02) / .036, (y - z - rh * .95) / (.036 * w / h)); g = max(0, min(1, (1.1 - e2) * 3)); b = b * (1 - g) + np.array((.40, .25, .14)) * g * (.7 + .5 * (a - x) / .04)
        return tuple(float(max(0, v)) for v in b)
    paintfn(o, f); return [o, bar([(w / 2, 0), (w / 2, h), (-w / 2, h), (-w / 2, 0)], .15, .10, 'brass', GOLD, True)]
def altar(w=2.4, M_=(.42, .30, .25)):
    LIN = (.70, .68, .62); o = [box(w + .9, 1.5, .16, (0, -.75, 0), 'flag', FL, .012), box(w, .75, .92, (0, -.48, .16), 'marblework', M_, .012), box(w + .2, .86, .07, (0, -.49, 1.08), 'marblework', (.62, .58, .52), .012), box(w + .24, .5, .008, (0, -.62, 1.152), 'velvet', LIN, 0), box(w + .24, .008, .24, (0, -.925, .92), 'velvet', LIN, 0), box(w * .92, .22, .24, (0, -.14, 1.15), 'marblework', (.55, .5, .44), .01), box(.44, .34, .52, (0, -.22, 1.39), 'brass', GOLD, .02)]
    return o + [move(bar([(w * .4, .32), (w * .4, .95), (-w * .4, .95), (-w * .4, .32)], .05, .025, 'brass', GOLD, True), (0, -.86, 0))]
def confessional():
    T = '#4b2e1a'; o = [box(2.5, .95, .12, (0, -.48, 0), 'oakwork', T, .01), box(2.5, .06, 2.5, (0, -.03, .12), 'oakwork', T, .0), box(2.62, 1.05, .14, (0, -.5, 2.6), 'oakwork', T, .03), box(.8, .05, .95, (0, -.93, .12), 'oakwork', T, .005), move(bar([(.32, .24), (.32, .96), (-.32, .96), (-.32, .24)], .05, .03, 'oakwork', T, True), (0, -.955, 0))]
    for x in (-1.23, -.45, .45, 1.23): o.append(cuts(box(.07, .95, 2.5, (x, -.48, .12), 'oakwork', T, .006), 0, .4))
    for x, w in ((-.84, .66), (0, .74), (.84, .66)):
        n = 16; z0 = 1.05 if x == 0 else .25; V = [(x + (i / n - .5) * w, -.80 + .035 * math.sin(i * 1.9), z) for z in (z0, 1.5, 2.55) for i in range(n + 1)]; o.append(mesh(V, [(j * (n + 1) + i, j * (n + 1) + i + 1, j * (n + 1) + i + n + 2, j * (n + 1) + i + n + 1) for j in range(2) for i in range(n)], 'velvet', (.085, .05, .10)))
    return o
def statue(h=1.5, t=(.60, .57, .50)):
    """a draped standing woman with a child, simplified; seen by candlelight"""
    f = lambda a, r, z: r * (1 + (.13 * math.sin(a * 7 + z * 2.2) + .07 * math.sin(a * 13 - z * 4 + 1)) * max(0, 1.05 - z) + .10 * math.exp(-((a % 6.283 - 4.2 - z * .5) / .5) ** 2) * (z < 1)); b = lathe([(0, 0), (.27, 0), (.262, .04), (.235, .22), (.215, .5), (.20, .8), (.172, .98), (.19, 1.10), (.20, 1.19), (.165, 1.28), (.08, 1.34), (.055, 1.37)], 72, 'ivory', t, rfn=f, deg=80); b.data.transform(Matrix.Diagonal((1, .78, 1, 1))); o = [b, sphere(.085, (0, -.01, 1.47), 16, 'ivory', t, (.85, .95, 1.15)), lathe([(.225, 1.02), (.215, 1.14), (.18, 1.27), (.128, 1.37), (.112, 1.48), (.085, 1.57), (0, 1.60)], 40, 'ivory', (.30, .38, .50), at=(0, .045, 0), rfn=lambda a, r, z: r * (1 + .05 * math.sin(a * 11) * max(0, 1.4 - z) / .3)), sphere(.12, (.10, -.13, 1.12), 12, 'ivory', t, (.8, .8, 1.25)), sphere(.055, (.10, -.16, 1.31), 12, 'ivory', t), tube(spline([(-.18, 0, 1.22), (-.23, -.08, 1.02), (-.06, -.21, 1.0), (.10, -.22, 1.04)], 5), .05, 8, 'ivory', t), tube(spline([(.18, 0, 1.22), (.25, -.06, 1.05), (.16, -.2, 1.06)], 5), .05, 8, 'ivory', t)]
    return [move(q, (0, 0, 0), None, h / 1.6) for q in o]
def shell_font():
    """one of the two great shells that Victor Hugo gave for holy water"""
    V, F = [], []; n, m = 40, 12
    for j in range(m + 1):
        s = j / m
        for i in range(n + 1): a = -1.35 + 2.7 * i / n; w = 1 + .05 * math.cos(i * pi * .5) * s; r = .40 * s * w * (1 - .10 * abs(math.sin(a)) ** 3); V.append((r * math.sin(a) * 1.15, -.04 - r * math.cos(a) * .95, 1.02 + .17 * s ** 2.2 + .016 * math.cos(i * pi * .5) * s))
    for j in range(m):
        for i in range(n): q = j * (n + 1) + i; F.append((q, q + 1, q + n + 2, q + n + 1))
    o = mesh(V, F, 'ivory', (.68, .60, .52)); s = o.modifiers.new('s', 'SOLIDIFY'); s.thickness = .02; apply_mods(o); return [o, lathe([(0, 1.115), (.23, 1.115)], 24, 'tablet', (.10, .12, .12), at=(0, -.21, 0)), lathe([(.16, 0), (.16, .08), (.09, .14), (.075, .5), (.10, .86), (.16, .98), (.05, 1.02)], 24, 'marblework', (.28, .12, .10), at=(0, -.21, 0))]
_PRO = []
def seat(x, y, a):
    """a straw chair, one of eight made once and copied: hundreds of them stand here. wrapped, join_: given by build.py"""
    if len(_PRO) < 8: o = join_(wrapped(list(lib._flat(chair(0, 0, 0)))), f'chair{len(_PRO)}'); o['done'] = 1; _PRO.append(o)
    q = rr.choice(_PRO); o = q.copy(); o.data = q.data.copy(); bpy.context.scene.collection.objects.link(o); return [move(o, (x, y, 0), (0, 0, a))]
