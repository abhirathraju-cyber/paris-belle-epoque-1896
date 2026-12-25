"""Wallace fountain, large model of 1872 (2.71 m of iron on a granite kerb), after the photograph of Place de la Republique, 1898 (Musee Carnavalet, PH35323).
run.sh wallace.py -> public/models/street_wallace.glb. Bodies: Blender Studio human base mesh (CC0), posed with column_figures.body, robed here."""
import sys, os; sys.path.insert(0, os.path.dirname(__file__)); from lib import *; import lib, column_figures as CF
from furniture import leaf, L0, L1, around, dome_scales, _flat
T = '#24382d'; YZ = (0, 0, pi / 2)
def octo(a, c): return [(a - c, -a), (a, -a + c), (a, a - c), (a - c, a), (-a + c, a), (-a, a - c), (-a, -a + c), (-a + c, -a)]
def caryatid(k):
    """robed woman holding up the cornice, feet at 0, front +Y; k picks which knee is forward"""
    s = 1 if k % 2 else -1
    pose = {'pelvis': (0, .02, 1), 'waist': (.02 * s, .04, 1), 'chest': (0, -.03, 1), 'neck': (0, .1, 1), 'head': (.1 * s, .12, 1), 'uar.R': (.75, .05, .62), 'far.R': (-.12, .06, 1), 'uar.L': (-.75, .05, .62), 'far.L': (.12, .06, 1), 'han.R': (-.15, .5, .8), 'han.L': (.15, .5, .8), 'thi.R': (.08, .3 if s > 0 else .02, -1), 'shi.R': (.03, -.25 if s > 0 else 0, -1), 'thi.L': (-.08, .3 if s < 0 else .02, -1), 'shi.L': (-.03, -.25 if s < 0 else 0, -1)}
    o, H = CF.body(pose, 0, ratio={.75: .32, .4: .13}.get(lib.Q, .06), slim=.86, headscale=1.05); CF.dress(o, 'iron', T); P = [o]
    me = o.data; tree = BVHTree.FromPolygons([v.co.copy() for v in me.vertices], [p.vertices[:] for p in me.polygons])
    N, M = seg(64, 14), seg(32, 8); z0, z1 = .02, 1.30; ang = [tau * i / N for i in range(N)]; R = np.zeros((M + 1, N)); Z = [z0 + (z1 - z0) * j / M for j in range(M + 1)]
    for j, z in enumerate(Z):
        for i, a in enumerate(ang):
            d = Vector((math.cos(a), math.sin(a), 0)); c = Vector((0, -.015, z)); h = tree.ray_cast(c + d * .6, -d, .6); r = (h[0] - c).length if h[0] else .06; R[j, i] = min(r, .24)
    for _ in range(3): R = np.maximum(R, (np.roll(R, 1, 1) + np.roll(R, -1, 1)) / 2)      # cloth bridges the hollows
    for _ in range(2): R[1:-1] = np.maximum(R[1:-1], (R[2:] + R[:-2]) / 2 * .99)
    V = []
    for j, z in enumerate(Z):
        t = 1 - (z - z0) / (z1 - z0)
        for i, a in enumerate(ang):
            f = max(0, math.sin(a)); knee = math.exp(-((z - .5) / .2) ** 2 - ((a - pi / 2 - (-.35 * s)) / .5) ** 2)
            fold = (abs(math.sin(a * 6.5 + z * 3 * s + .8 * math.sin(z * 5))) ** .8 * .075 * t ** .6 + .02 * math.sin(a * 17 + z * 6)) * (1 - .85 * knee)
            belt = -.016 * math.exp(-((z - 1.12) / .02) ** 2); pep = .024 * (1 / (1 + math.exp((abs(z - .9) - .0 if z < .9 else -1) * 0 + (.86 + .05 * math.sin(a * 5) - z) * 70))) * (z < 1.12)
            bust = .05 * (math.exp(-((z - 1.225) / .055) ** 2 - ((a - pi / 2 - .5) / .3) ** 2) + math.exp(-((z - 1.225) / .055) ** 2 - ((a - pi / 2 + .5) / .3) ** 2))
            r = R[j, i] * (1.0 + .12 * math.exp(-((z - .9) / .12) ** 2)) + .012 * (z < 1.28) + fold + belt + pep + bust + .05 * max(0, t - .8) * 2; V.append((r * math.cos(a), r * math.sin(a) - .015, z))
    F = [(j * N + i, j * N + (i + 1) % N, (j+1) * N + (i + 1) % N, (j+1) * N + i) for j in range(M) for i in range(N)]; P.append(mesh(V, F, 'iron', T))
    if L0():      # strap folds from the shoulders, scarf falling from the hip
        for q in (-1, 1): P.append(tube(spline([(q * .1, -.06, 1.4), (q * .1, .03, 1.42), (q * .085, .095, 1.33), (q * .05, .125, 1.24)], 4), .02, 6, 'iron', T, squash=(1.6, .5)))
        P.append(tube(spline([(-.17 * s, .06, .93), (0, .17, .86), (.13 * s, .12, .96), (.2 * s, 0, .9), (.22 * s, -.03, .6), (.2 * s, .0, .3)], 5), lambda t: .03 - .008 * t, 7, 'iron', T, squash=(1, .55)))
    hp, tp, Rm = H['head']; q0 = lib.Q; lib.Q = .3; P += CF.hair(hp, Rm, 1.05, 'iron') if q0 > .4 else []; lib.Q = q0; [paint(x, T) for x in _flat(P)]
    c = Vector(tp) + Vector((0, .0, .02))
    for q in (-1, 1): P.append(move(lathe([(0, -.05), (.05, -.05), (.055, 0), (.05, .05), (0, .05)], 12, 'iron', T), c + Vector((q * .13, .0, .035)), (pi / 2, 0, 0)))
    P.append(box(.3, .14, .05, c + Vector((0, 0, .04)), 'iron', T, .01)); top = c.z + .09
    lo = min(v.co.z for x in _flat(P) for v in x.data.vertices); return P, lo, top
def wallace(n):
    g = -.0; P = []; K = .17        # granite kerb blocks, iron starts at K
    for i in range(4): P += [move(q, rot=(0, 0, tau * i / 4)) for q in [box(.34, .3, K + .1, (.42, .42, -.1), 'granite', '#d4d0c8', .02, 3), box(.5, .2, K + .07, (0, .47, -.1), 'granite', '#c4c0b8', .015, 3)]]
    at = lambda z: K + z; M = lambda pr, a, c: P.append(move(moulding(pr, octo(a, c), 'iron', T), (0, 0, K)))
    M([(0, -.02), (.0, .085), (-.012, .1), (-.03, .105), (-.035, .125), (-.05, .14), (-.05, .15), (-.4, .16)], .375, .12)
    P += [move(box(.52, .52, .88, (0, 0, .1), 'iron', T, .012, taper=(.76, .76)), (0, 0, K))]
    for i in range(4):
        q = []; w = lambda z: .26 - .062 * (z - .1) / .88
        lean = math.atan2(.062, .88)
        fr = [prism([(-.115, .0), (.115, .0), (.098, .62), (-.098, .62)], .016, 'iron', T, .005)] if L1() else []; q += [move(o, (0, w(.27) + .002, .27), (lean, 0, 0)) for o in fr]
        if L1():      # serpent on a trident
            y = lambda z: w(z) + .016; q += [tube([(0, y(.36), .36), (0, y(.86), .86)], .005, 6, 'iron', T)]
            q += [tube(spline([(-.022, y(.4), .4), (.03, y(.44), .44), (.045, y(.5), .5), (0, y(.55) + .01, .55), (-.042, y(.6), .6), (-.03, y(.67), .67), (.015, y(.7) + .01, .7), (.045, y(.735), .735), (.03, y(.78), .78), (-.01, y(.775) + .008, .775)], 5), lambda t: .006 + .009 * math.sin(pi * min(1, t * 1.15)) , 8, 'iron', T), sphere(.014, (-.015, y(.775) + .01, .773), 8, 'iron', T, (1.3, .8, .9))]
            if L0(): q += [tube(spline([(0, y(.82), .82), (sx * .022, y(.835), .835), (sx * .024, y(.88), .885)], 3), .004, 5, 'iron', T) for sx in (-1, 1)] + [move(leaf(.045, .07, .008, tint=T, n=3), (dx, y(.35) - .006, .335), (0, r, 0)) for dx, r in ((0, 0), (.02, .8), (-.02, -.8), (.025, 1.5), (-.025, -1.5))]
        # corner buttress: S scroll in the diagonal plane
        out = [(.2, .12), (.44, .12), (.46, .16), (.455, .21), (.425, .3), (.385, .42), (.355, .56), (.335, .72), (.33, .84), (.35, .9), (.345, .95), (.2, .96)]
        so = smooth_profile([(a, b) for a, b in out[1:-1]], 3); ol = [out[0]] + [(a, b) for a, b, _ in so] + [out[-1]]; b = move(prism(ol, .125, 'iron', T, .012, segs=2), rot=(0, 0, pi / 4)); q.append(b); d = Vector((math.cos(pi / 4), math.sin(pi / 4), 0)); e = Vector((-d.y, d.x, 0))
        for sd in (-1, 1):
            if L1(): q += [move(lathe([(0, 0), (.014, .008), (.02, .003), (.03, .01), (.042, .003), (.045, -.01)], 16, 'iron', T), d * .4 + e * sd * .064 + Vector((0, 0, .215)), Matrix.Rotation(pi / 4, 4, 'Z') @ Matrix.Rotation(-sd * pi / 2, 4, 'X')), move(lathe([(0, 0), (.012, .008), (.018, .003), (.028, .008), (.032, -.01)], 14, 'iron', T), d * .325 + e * sd * .064 + Vector((0, 0, .9)), Matrix.Rotation(pi / 4, 4, 'Z') @ Matrix.Rotation(-sd * pi / 2, 4, 'X'))]
        if L0():
            pt = [(a, z) for a, z, _ in so if .24 < z < .86]
            for sd in (-1, 1): q += [sphere(.0075, d * (np.interp(z, [p[1] for p in pt], [p[0] for p in pt]) + .003) + e * sd * .04 + Vector((0, 0, z)), 6, 'iron', T) for z in np.linspace(.26, .84, 22)]
            q.append(move(leaf(.1, .2, .02, tint=T), d * .335 + Vector((0, 0, .66)), Matrix.Rotation(-pi / 4, 4, 'Z')))
        P += [move(o, (0, 0, K), None) for o in [dup(x, rot=(0, 0, tau * i / 4)) for x in q]]; [bpy.data.objects.remove(x) for x in q]
    M([(-.1, .955), (-.02, .955), (-.01, .965), (-.01, 1.0), (.0, 1.01), (.03, 1.02), (.045, 1.035), (.045, 1.055), (.03, 1.062), (-.02, 1.075), (-.08, 1.12), (-.1, 1.16), (-.14, 1.165), (-.27, 1.165)], .285, .09)
    P.append(lathe([(.17, 1.16), (.175, 1.2), (.2, 1.24), (.19, 1.245), (.12, 1.2), (.05, 1.185), (0, 1.183)], 28, 'iron', T, at=(0, 0, K)))      # basin
    P += [lathe([(.001, 1.93), (.03, 1.93), (.03, 1.88), (.016, 1.84), (.016, 1.8), (.011, 1.79), (0, 1.79)][::-1], 12, 'iron', T, at=(0, 0, K))]
    if L1(): P += [tube([(0, 0, K + 1.19), (0, 0, K + 1.79)], .0035, 6, 'glass')]
    zf, ht = 1.19, .735
    for i in range(4):
        C, lo, hi = caryatid(i); s = ht / (hi - lo)
        for o in _flat(C): move(o, (0, 0, -lo)); move(o, None or (0, 0, 0), None, s); move(o, (0, .205, zf + K)); move(o, rot=(0, 0, tau * i / 4))
        P += C; P.append(move(box(.15, .15, .05, (0, .205, zf - .05 + K), 'iron', T, .006, taper=(.9, .9)), rot=(0, 0, tau * i / 4)))
    M([(-.3, 1.92), (-.05, 1.92), (-.04, 1.925), (-.04, 1.965), (-.02, 1.975), (0, 1.985), (.03, 2.02), (.05, 2.03), (.052, 2.055), (.04, 2.06), (-.09, 2.09), (-.1, 2.12), (-.13, 2.125), (-.13, 2.14), (-.3, 2.15)], .27, .085)
    if L0():
        for i in range(8): P.append(move(leaf(.05, .045, .012, tint=T, n=3), (.09 * (-1) ** i, .245, K + 1.925), None)); move(P[-1], rot=(0, 0, tau * (i // 2) / 4))
    D = 2.14; pr = [(.195, D), (.195, D + .02), (.185, D + .1), (.155, D + .18), (.105, D + .245), (.07, D + .26), (.055, D + .265), (.05, D + .3), (.075, D + .31), (.07, D + .33), (.03, D + .35), (.025, D + .41), (.03, D + .425), (.012, D + .44), (.022, D + .48), (.016, D + .52), (0, D + .575)]
    P.append(lathe(pr, 32, 'iron', T, at=(0, 0, K), deg=50))
    if L1():
        for j in range(8 if L0() else 0):
            t = j / 8; z = D + .03 + .2 * t; rr = float(np.interp(z, [p[1] for p in pr[1:6]], [p[0] for p in pr[1:6]])); m = 26 if rr > .14 else 18; w = tau * rr / m; q = mesh([(-w*.5, -.001, .012), (-w*.42, .004, -.014), (0, .006, -.026), (w*.42, .004, -.014), (w*.5, -.001, .012)], [(4, 3, 2, 1, 0)], 'iron', T); q.data.flip_normals() if q.data.polygons[0].normal.y < 0 else None; move(q, rot=(t * 1.1, 0, 0)); move(q, (0, rr + .003, K + z)); P += radial([q], m, (j % 2) * pi / m)
        for i in range(4):      # dolphins riding the ribs, tails to the finial
            a = tau * i / 4 + pi / 4; c, d = math.cos(a), math.sin(a); q = lambda r, z: (r * c, r * d, K + D + z)
            P += [tube(spline([q(.27, .0), q(.245, .035), q(.215, .075), q(.195, .13), q(.155, .2), q(.1, .27), q(.1, .3)], 5), lambda t: (.036 * (1 - t) ** .7 + .009) * min(1, .45 + t * 9), 9, 'iron', T), sphere(.034, q(.262, .016), 10, 'iron', T, (1, 1, .85)), sphere(.013, q(.292, .008), 8, 'iron', T)]
            if L0(): P += [sphere(.013 - .0008 * k, q(*p), 6, 'iron', T) for k, p in enumerate(((.255, .075), (.232, .115), (.21, .16), (.18, .205), (.145, .25)))] + [sphere(.032, q(.085, .285), 8, 'iron', T, (1, 1, .8))]
        if L0(): P += around(lambda: leaf(.035, .06, .025, tint=T, n=3), 8, .022, K + D + .39)
        for s in (-1, 1): P += [lathe([(0, 0), (.018, 0), (.024, .05), (.0225, .05), (.0165, .003), (0, .003)], 14, 'nickel', '#8a8a84', at=(s * .225, .235, K + 1.075)), tube(spline([(s * .2, .235, K + 1.12), (s * .17, .24, K + 1.09), (s * .14, .2, K + 1.12), (s * .12, .12, K + 1.2)], 5), .0035, 5, 'iron', '#1a1a18')]
    return finish(n, P, ao=.14, grime=.36, rays=28, wear=.03, nscale=3)
if __name__ == '__main__':
    reset(); out = lods('wallace', wallace, (.75, .4, .2)); export('artifacts/street/street_wallace.glb', out); pack('artifacts/street/street_wallace.glb', 'public/models/street_wallace.glb')
