"""Boulevard trees: London plane x3, horse chestnut. Space colonisation for the wood; foliage is stored as leafy shoots, one row each; src/world/trees.ts gives every shoot its 6 to 16 leaves at load.
tools/assets/street/run.sh trees.py [plane_a,...]   -> artifacts/street/trees/<name>.glb (wood: near, _L1, _L2) and <name>.npz (shoots in random order, so that the first n are a fair thinner crown)
Then trees_pack.py writes public/models/trees_leaves.bin, which src/world/trees.ts turns into leaves at load. trees.sh runs it all."""
import sys, os; sys.path.insert(0, os.path.dirname(__file__)); from lib import *
#            height, clear trunk, crown radius (x, y), widest at (0..1 of crown), trunk radius at 1.3 m, seed, leafy shoots
SPEC = dict(plane_a=dict(H=9., clear=3.0, rad=(2.6, 2.4), wide=.38, dbh=.115, seed=4, n=2700, cut=.0068, kind='p'), plane_b=dict(H=11., clear=3.3, rad=(3.25, 2.95), wide=.36, dbh=.16, seed=9, n=4000, cut=.0080, kind='p'),
            plane_c=dict(H=13., clear=3.5, rad=(3.9, 3.5), wide=.34, dbh=.20, seed=21, n=5200, cut=.0090, kind='p'), chestnut_a=dict(H=11., clear=2.9, rad=(3.4, 3.1), wide=.34, dbh=.18, seed=33, n=1300, cut=.0085, kind='c'))
def env(S, z):
    """crown radius 0..1 at height z"""
    t = (z - S['clear'] + .5) / (S['H'] - S['clear'] + .5); w = S['wide']
    if t <= 0 or t >= 1: return 0
    return (math.sin(pi / 2 * t / w) ** .62 if t < w else math.cos(pi / 2 * (t - w) / (1 - w)) ** (.58 if S['kind'] == 'p' else .52))
def grow(S):
    rs = np.random.RandomState(S['seed']); H, cl = S['H'], S['clear']; rx, ry = S['rad']; A = []; off = Vector(rs.rand(3) * 50)
    want = int(170 * rx * ry * (H - cl) / 14) + 500
    while len(A) < want:
        z = rs.uniform(cl - .3, H); a = rs.uniform(0, tau); e = env(S, z); q = rs.rand() ** .42; lump = .90 + .46 * noise.noise(Vector((math.cos(a) * 1.3, math.sin(a) * 1.3, z * .55)) + off)
        r = e * q * lump; p = Vector((r * rx * math.cos(a), r * ry * math.sin(a), z + .5 * noise.noise(Vector((a, z, 3)) + off)))
        if noise.noise(p * .75 + off) > .24 and q > .45: continue                 # holes between the boughs
        if math.hypot(p.x, p.y) < .32 * rx * max(0, 1 - (z - cl) / 2.4): continue        # bare forks: pruned clean near the trunk
        A.append(p)
    A = np.array(A); P = [np.zeros(3)]; par = [-1]; step = .2; lean = rs.randn(2) * .012; x = np.zeros(2); top = cl + (H - cl) * S.get('lead', .30)
    while P[-1][2] < top:                                                          # leader
        z = P[-1][2]; x = x + lean * step + rs.randn(2) * (.006 if z < cl else .022); P.append(np.array([x[0], x[1], z + step])); par.append(len(P) - 2)
    base = len(P); mind = np.full(len(A), 9e9); near = np.zeros(len(A), int)
    def upd(k0):
        for k in range(k0, len(P)):
            if P[k][2] < cl - .1: continue
            d = np.linalg.norm(A - P[k], axis=1); m = d < mind; mind[m] = d[m]; near[m] = k
    PA = np.full((9000, 3), 1e3); PA[:len(P)] = P; dead = set()
    upd(0); alive = np.ones(len(A), bool)
    for it in range(170):
        alive &= mind > .30; act = alive & (mind < 2.6)
        if not act.any(): break
        D = {}
        for i in np.nonzero(act)[0]: v = A[i] - P[near[i]]; D.setdefault(near[i], []).append(v / np.linalg.norm(v))
        k0 = len(P)
        for k, vs in D.items():
            v = np.sum(vs, 0); v /= np.linalg.norm(v) + 1e-6; pv = P[k] - P[par[k]] if par[k] >= 0 else np.array([0, 0, 1.]); pv = pv / np.linalg.norm(pv); v = v * .75 + pv * (.45 if k >= base else .12) + np.array([0, 0, .16 if len(P) - base > 260 else .42]) + rs.randn(3) * .10; v /= np.linalg.norm(v); n = P[k] + v * step
            if min(np.linalg.norm(PA[:len(P)] - n, axis=1)) < step * .62: dead.add(k); continue
            PA[len(P)] = n; P.append(n); par.append(k)
        upd(k0)
        if len(P) - k0 == 0:
            if not dead: break
            for i in np.nonzero(act)[0]: alive[i] &= near[i] not in dead
            dead.clear()
    P = np.array(P); par = np.array(par); N = len(P); ch = [[] for _ in range(N)]
    for i in range(1, N): ch[par[i]].append(i)
    tips = np.zeros(N)
    for i in range(N - 1, -1, -1): tips[i] = 1 if not ch[i] else sum(tips[c] for c in ch[i])
    r0 = .0042; ex = math.log(tips[0]) / math.log(S['dbh'] / r0); R = r0 * tips ** (1 / ex); dt = np.zeros(N)
    for i in range(1, N):                                                         # scaffold limbs are stout where they leave the trunk
        if tips[i] > 9 and R[par[i]] > .03: R[i] = max(R[i], R[par[i]] * min(.80, .42 + .55 * (tips[i] / tips[par[i]]) ** .5))
    for i in range(N - 1, -1, -1): dt[i] = 0 if not ch[i] else max(dt[c] for c in ch[i]) + 1       # nodes to the furthest tip
    limb = np.zeros(N, int)
    for i in range(1, N): limb[i] = limb[par[i]] if R[par[i]] < .035 or limb[par[i]] == 0 and R[i] > .045 and i < base else (limb[par[i]] if ch[par[i]] and i == max(ch[par[i]], key=lambda c: R[c]) else i)
    print('SAY wood', N, 'tips', int(tips[0]), 'pipe exponent', round(ex, 2)); return P, par, ch, R, dt, limb, base
class Acc:
    def __init__(s): s.v, s.f, s.u, s.c, s.w, s.n, s.m = [], [], [], [], [], [], []
    def build(s, name):
        me = bpy.data.meshes.new(name); me.from_pydata(s.v, [], s.f); me.update(); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); me.materials.append(material('bark'))
        me.polygons.foreach_set('material_index', s.m); me.polygons.foreach_set('use_smooth', [True] * len(s.f)); li = np.empty(len(me.loops), int); me.loops.foreach_get('vertex_index', li)
        for nm, d in (('UV0', s.u), ('UV1', s.w)):
            l = me.uv_layers.new(name=nm); l.data.foreach_set('uv', np.array(d, 'f')[li].ravel())
        a = me.color_attributes.new('Color', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', np.array(s.c, 'f').ravel()); me.normals_split_custom_set_from_vertices([tuple(x) for x in s.n]); return o
def phase(limb, k): return (math.sin(limb * 12.9898 + 4.1) * 43758.5453) % 1
def wood(ac, S, G, lod):
    P, par, ch, R, dt, limb, base = G; bs = SETS.get('bark', 1); cut = (S.get('cut', .0054), .011, .028)[lod]; off = Vector((S['seed'], 0, 0)); starts = [0]; plane = S['kind'] == 'p'
    while starts:
        s = starts.pop(); C = [par[s]] if par[s] >= 0 else []; k = s; C.append(k) if k != par[s] else None
        while ch[k]:
            m = max(ch[k], key=lambda c: R[c]); starts += [c for c in ch[k] if c != m and R[c] >= cut]; k = m
            if R[k] < cut: break
            C.append(k)
        if len(C) < 2: continue
        rr = [R[c] for c in C]
        if par[s] >= 0: rr[0] = min(rr[0], rr[1] * 1.25)                          # branch collar
        rmax = max(rr[1:]); pts = [Vector(P[c]) for c in C]; trunk = s == 0
        if not trunk and len(pts) > 3: pts = [pts[0]] + [(pts[i-1] + pts[i] * 2 + pts[i+1]) / 4 for i in range(1, len(pts) - 1)] + [pts[-1]]
        sides = ((20 if trunk else 8 if rmax > .03 else 6 if rmax > .013 else 3), (12 if trunk else 6 if rmax > .03 else 4), (8 if trunk else 4))[lod]
        sub = ((2 if trunk or rmax > .035 else 1), 1, 1)[lod]; thin = lod or rmax < .02; pp, r2, ks = [], [], []
        for i in range(len(pts) - 1):
            a, b = pts[i], pts[i+1]; p0 = pts[i-1] if i else a * 2 - b; p3 = pts[i+2] if i + 2 < len(pts) else b * 2 - a
            for j in range(sub): t = j / sub; pp.append(.5 * (2*a + (b-p0)*t + (2*p0-5*a+4*b-p3)*t*t + (3*a-p0-3*b+p3)*t**3)); r2.append(rr[i] * (1-t) + rr[i+1] * t); ks.append(C[i+1])
        pp.append(pts[-1]); r2.append(rr[-1] * .6 if not ch[C[-1]] else rr[-1]); ks.append(C[-1])
        if thin: keep = [i for i in range(len(pp)) if i in (0, len(pp) - 1) or i % (3 if lod == 2 else 2) == 0]; pp, r2, ks = [pp[i] for i in keep], [r2[i] for i in keep], [ks[i] for i in keep]
        Pf, T, U = frames(pp); b0 = len(ac.v); L = 0; per = max(1, round(tau * rmax / bs * 2)) / 2 if rmax > .03 else tau * rmax / bs
        for i, p in enumerate(Pf):
            if i: L += (p - Pf[i-1]).length
            w = T[i].cross(U[i]); r = r2[i]; z = p.z
            for q in range(sides + 1):
                a = tau * (q % sides) / sides; d = U[i] * math.cos(a) + w * math.sin(a); g = r
                if trunk: g *= 1 + (.42 + .22 * math.sin(a * 5 + S['seed']) + .12 * math.sin(a * 3)) * math.exp(-max(0, z) / .13) + .055 * noise.noise(Vector((d.x * 1.4, d.y * 1.4, z * 1.1)) + off) + .10 * max(0, noise.noise(Vector((d.x * 2.2, d.y * 2.2, z * 1.9)) + off * 2) - .32) * 3
                v = p + d * g
                if trunk and i == 0: v.z = -.05
                ac.v.append(tuple(v)); ac.n.append(d + (Vector((0, 0, .25)) if trunk and z < .15 else Vector())); ac.u.append((per * q / sides, L / bs))
                if plane:                                                         # flaking bark: pale buff and olive plates on grey-brown
                    m = noise.noise(Vector((v.x * 6, v.y * 6, v.z * 3.1)) + off); m2 = noise.noise(Vector((v.x * 11, v.y * 11, v.z * 6)) - off); f = min(1, max(0, (m + .02) * 14)) * min(1, r / .03); h = min(1, max(0, (m2 - .10) * 14)) * min(1, r / .03)
                    c = Vector((.50, .45, .39)).lerp(Vector((1.3, 1.2, .93)), f).lerp(Vector((.74, .80, .52)), h * .8); so = min(1, max(0, (z - .2 + .5 * noise.noise(v * 2.5)) / 2.6)) if trunk else 1; c = c.lerp(Vector((.36, .34, .31)), .62 * (1 - so)) * (.62 + .38 * so)
                else: c = Vector((.62, .55, .50)) * (1 + .3 * noise.noise(v * 5))
                if r < .012: c = c.lerp(Vector((.55, .46, .34)), .7)
                ac.c.append((*(round(min(1, v / 1.3) * (32 if r > .03 else 12)) / (32 if r > .03 else 12) for v in c), 1)); k = ks[i]; st = min(1, .15 + (R[k] / .06) ** .7) if not (trunk and z < S['clear']) else 1; ac.w.append((round(phase(limb[k], k) * 32) / 32, 1 - round(st * 16) / 16))
        n = sides + 1
        for i in range(len(Pf) - 1):
            for q in range(sides): ac.f.append((b0+i*n+q, b0+i*n+q+1, b0+(i+1)*n+q+1, b0+(i+1)*n+q)); ac.m.append(0)
def leaves(S, G):
    """one row per leafy shoot: foot, turn (quaternion x, y, z, w: +Y along the shoot, +Z its upper side), length, tone, light, phase, stiffness, kind"""
    P, par, ch, R, dt, limb, base = G; rs = np.random.RandomState(S['seed'] + 5); H, cl = S['H'], S['clear']; rx, ry = S['rad']; rz = (H - cl) * .55; c0 = Vector((0, 0, cl + (H - cl) * .42)); p = S['kind'] == 'p'; off = Vector((S['seed'] * 3.3, 1, 2)); out = []
    # all thin wood bears shoots: most at the ends, enough further in to close the heart of the crown; some boughs are fuller than others, which makes the clumps and the few gaps
    tw = [i for i in range(1, len(P)) if R[i] < .022 and dt[i] <= 14 and P[i][2] > cl - .4 and math.hypot(P[i][0], P[i][1]) > .22 * rx * max(0, 1 - (P[i][2] - cl) / 1.6)]
    w = np.array([(2.2 if dt[i] == 0 else 1. / (1 + .16 * dt[i])) * min(1.8, max(.10, 1 + 2.5 * noise.noise(Vector(P[i]) * .95 + off))) for i in tw]); w /= w.sum()
    for t in rs.choice(len(tw), S['n'], p=w):
        i = tw[t]; a, b = Vector(P[par[i]]), Vector(P[i]); q = a.lerp(b, rs.rand()); o = Vector((q.x / rx, q.y / ry, (q.z - c0.z) / rz)); od = Vector((q.x / rx**2, q.y / ry**2, (q.z - c0.z) / rz**2)); od = od.normalized() if od.length > 1e-4 else Vector((0, 0, 1))
        d = ((b - a).normalized() * .6 + od * .5 + Vector(rs.randn(3)) * .5 + Vector((0, 0, .12))).normalized(); L = rs.uniform(.24, .50) if p else rs.uniform(.12, .28); L *= .8 + .3 * min(1, o.length)
        up = Vector((0, 0, 1)) * .9 + od * .45 + Vector(rs.randn(3)) * .3; x = d.cross(up)
        if x.length < .05: continue
        x.normalize(); z = x.cross(d); qu = Matrix((x, d, z)).transposed().to_quaternion(); k0 = min(.6, .15 + (R[i] / .06) ** .7)
        out.append((*q, qu.x, qu.y, qu.z, qu.w, L, np.clip(.5 + .55 * noise.noise(q * .6 + off) + .17 * rs.randn() + max(0, o.length - .8) * .4, 0, 1), 1, (phase(limb[i], i) + rs.rand() * .2) % 1, 1 - .9 * (1 - k0), 0 if p else 3))
    if not p:                                                                    # a few candles going over
        for i in rs.choice([i for i in tw if dt[i] == 0], 60, replace=False):
            q = Vector(P[i]); o = Vector((q.x / rx, q.y / ry, (q.z - c0.z) / rz))
            if o.length > .72 and o.z > -.2: g = (Vector((0, 0, 1)) + o.normalized() * .5).normalized(); x = g.orthogonal().normalized(); z = x.cross(g); qu = Matrix((x, g, z)).transposed().to_quaternion(); out.append((*q, qu.x, qu.y, qu.z, qu.w, .235, .5, 1, .3, .4, 4))
    A = np.array(out); ar = np.where(A[:, 12] < 3, .066, np.where(A[:, 12] < 4, .13, .01)); g = .3; lo = np.array([-rx - 1.2, -ry - 1.2, cl - 1.4]); dim = np.ceil((np.array([rx + 1.2, ry + 1.2, H + 1]) - lo) / g).astype(int); D = np.zeros(dim); np.add.at(D, tuple(np.clip(((A[:, :3] - lo) / g).astype(int), 0, dim - 1).T), ar / g**3)
    dirs = [(Vector((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e))), k) for e, m, k in ((-.25, 4, .4), (.2, 8, .9), (.7, 6, 1.), (1.3, 3, 1.1)) for a in (tau * j / m + e * 3 for j in range(m))]
    def sky(Q):
        Q = np.array(Q); tot = np.zeros(len(Q))
        for d, k in dirs:
            s = np.zeros(len(Q))
            for j in range(1, 14): ix = ((Q + np.array(d) * j * .3 - lo) / g).astype(int); ok = ((ix >= 0) & (ix < dim)).all(1); s[ok] += D[tuple(ix[ok].T)] * .3
            tot += k * np.exp(-.5 * s)
        return tot / sum(k for _, k in dirs)
    v = sky(A[:, :3]); hi = np.percentile(v, 97); A[:, 9] = np.clip((v - .03) / (hi - .03), 0, 1) ** .9; rs.shuffle(A)
    print('SAY shoots', len(A), 'leaf area', round(ar.sum()), 'm2 over', round(pi * rx * ry), 'm2 of ground'); return A, sky, dict(c=[0, 0, c0.z], r=[rx, ry, rz], n=len(A))
def main():
    a = sys.argv[sys.argv.index('--') + 1:]
    for name in (a[0].split(',') if a else SPEC):
        reset(); S = SPEC[name]; G = grow(S); obs = []; A, sky, info = leaves(S, G); np.savez(f'{ROOT}/artifacts/street/trees/{name}.npz', A=A, c=info['c'], r=info['r'])
        for lod in (0, 1, 2):
            ac = Acc(); wood(ac, S, G, lod); up = [i for i in range(len(ac.v)) if ac.v[i][2] > S['clear'] - .5]; B = sky([ac.v[i] for i in up])
            for i, b in zip(up, B): ac.c[i] = (*ac.c[i][:3], round(float(np.clip(.12 + 1.1 * b, .1, 1)) * 16) / 16)
            o = ac.build(name + (f'_L{lod}' if lod else '')); obs.append(o); print('NODE', o.name, 'tris', tris(o))
        export(f'artifacts/street/trees/{name}.glb', obs)
main()
