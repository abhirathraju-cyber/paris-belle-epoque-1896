"""Garment kit. Clothes grow from MakeHuman's 'tights' surface or from rings round the body, are simulated as
cloth on the rest pose (Blender), cut along exact curves, and given hems, collars, panels and buttons.
All in the game frame: +Y up, front -Z, right hand +X, metres."""
import numpy as np
import mh
from mh import BI, BONES, Mesh
SET = .256          # metres covered by one cloth texture tile
ARM = {s: [BI[b + s] for b in ('upperarm', 'lowerarm', 'forearm_twist', 'hand')] for s in ('_r', '_l')}
LEG = {s: [BI[b + s] for b in ('thigh', 'calf', 'foot', 'ball')] for s in ('_r', '_l')}
smooth = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))


class Poly:
    """working mesh: welded vertices, quads or triangles, skin weights, and named per-vertex fields in A"""
    def __init__(s, V, F, W, A=None): s.V = np.asarray(V, float); s.F = [tuple(f) for f in F]; s.W = np.asarray(W, np.float32); s.A = A or {}
    def copy(s): return Poly(s.V.copy(), list(s.F), s.W.copy(), {k: v.copy() for k, v in s.A.items()})
    def tris(s):
        o = []
        for f in s.F:
            for j in range(1, len(f) - 1): o.append((f[0], f[j], f[j + 1]))
        return np.array(o, int).reshape(-1, 3)
    def normals(s): return Mesh(s.V, s.tris()).normals(False)
    def edges(s):
        if not hasattr(s, '_e') or s._e[0] != len(s.F):
            e = np.array([(f[i], f[(i + 1) % len(f)]) for f in s.F for i in range(len(f))]); e.sort(1); s._e = (len(s.F), np.unique(e, axis=0))
        return s._e[1]
    def lap(s, X, n=1, lam=.5, mask=None):
        """Laplacian smoothing of any per-vertex data"""
        e = s.edges(); d = np.bincount(e.ravel(), minlength=len(s.V)).astype(float); d[d == 0] = 1; X = X.copy(); q = X.reshape(len(X), -1)
        k = lam if mask is None else (lam * mask)[:, None]
        for _ in range(n):
            a = np.zeros_like(q)
            for c in range(q.shape[1]): a[:, c] = np.bincount(e[:, 0], q[e[:, 1], c], len(q)) + np.bincount(e[:, 1], q[e[:, 0], c], len(q))
            q = q + (a / d[:, None] - q) * k
        return q.reshape(X.shape)
    def keep(s, ok):
        """keep faces whose vertices are all ok"""
        F = [f for f in s.F if all(ok[i] for i in f)]; u = np.unique([i for f in F for i in f]); r = -np.ones(len(s.V), int); r[u] = np.arange(len(u))
        return Poly(s.V[u], [tuple(r[i] for i in f) for f in F], s.W[u], {k: v[u] for k, v in s.A.items()})


def fields(p, X=None):
    """arm parameter ua (0 shoulder, 1 elbow, 2 wrist), leg parameter ul (0 hip, 1 knee, 2 ankle), region 0 torso 1/2 arms r/l 3/4 legs r/l"""
    H, T = mh.standard()['H'], mh.standard()['T']; W, V = p.W, p.V
    aw = np.stack([W[:, ARM[s]].sum(1) for s in ('_r', '_l')], 1); lw = np.stack([W[:, LEG[s]].sum(1) for s in ('_r', '_l')], 1)
    reg = np.zeros(len(V), int); ua = np.zeros(len(V)) - 1; ul = np.zeros(len(V)) - 1
    def par(a, b, c):
        t1 = ((V - a) @ (b - a)) / ((b - a) @ (b - a)); t2 = ((V - b) @ (c - b)) / ((c - b) @ (c - b)); return np.where((t1 < 1) | (t2 < 0), np.minimum(t1, 1), 1 + np.maximum(t2, 0))
    for i, s in enumerate(('_r', '_l')):
        m = aw[:, i] > .5; u = par(H[BI['upperarm' + s]], H[BI['lowerarm' + s]], H[BI['hand' + s]]); reg[m] = 1 + i; ua[m] = u[m]
        m = lw[:, i] > .5; u = par(H[BI['thigh' + s]], H[BI['calf' + s]], H[BI['foot' + s]]); reg[m] = 3 + i; ul[m] = u[m]
    p.A.update(reg=reg, ua=ua, ul=ul, aw=aw.max(1), lw=lw.max(1)); return p


def suit(X, sub=1):
    """the tights helper as a welded quad mesh, subdivided"""
    V0, _, G = mh.base(); f = [x[0] for g in G if g == 'helper-tights' for x in G[g]]; W = mh.weights()
    u = np.unique([i for q in f for i in q]); r = {i: k for k, i in enumerate(u)}; p = Poly(X[u], [tuple(r[i] for i in q) for q in f], W[u])
    for _ in range(sub): p = subdivide(p)
    return fields(p)


def subdivide(p):
    E = {}; V, W = list(p.V), list(p.W); F = []
    A = {k: list(v) for k, v in p.A.items() if v.dtype.kind == 'f'}
    def add(ix):
        V.append(p.V[ix].mean(0)); W.append(p.W[ix].mean(0)); [A[k].append(p.A[k][ix].mean()) for k in A]; return len(V) - 1
    def mid(a, b):
        k = (min(a, b), max(a, b))
        if k not in E: E[k] = add(list(k))
        return E[k]
    for f in p.F:
        c = add(list(f)); m = [mid(f[i], f[(i + 1) % len(f)]) for i in range(len(f))]
        for i in range(len(f)): F.append((f[i], m[i], c, m[i - 1]))
    q = Poly(V, F, W, {k: np.array(v) for k, v in A.items()}); q.V = q.lap(q.V, 2, .35); return q


# ---------------------------------------------------------------- nearest surface (Blender BVH)
def bvh(V, F):
    from mathutils.bvhtree import BVHTree
    return BVHTree.FromPolygons([tuple(v) for v in V], [tuple(int(i) for i in f) for f in F])


def join_solid(ms):
    V, F, o = [], [], 0
    for m in ms: V.append(m.V); F += [tuple(i + o for i in f) for f in (m.F if isinstance(m.F, list) else m.F.tolist())]; o += len(m.V)
    return np.concatenate(V), F


def clear(p, tree, gap, it=2):
    """push vertices out until they are at least gap (number or array) outside the surface"""
    gap = np.broadcast_to(gap, len(p.V))
    for _ in range(it):
        for i, v in enumerate(p.V):
            h = tree.find_nearest(tuple(v), .12)
            if h[0] is None: continue
            c, n = np.array(h[0]), np.array(h[1]); d = (v - c) @ n
            if d < gap[i]: p.V[i] = v + n * (gap[i] - d)
        p.V = p.lap(p.V, 1, .3)
    return p


# ---------------------------------------------------------------- cloth
def simulate(p, collide, pin, frames=45, grow=0., stiff=12., bend=.6, mass=.25, gap=.003, damp=6., gravity=1., press=0., selfc=False, friction=8., growmap=None, air=1.5):
    """Blender cloth on the rest pose. pin: 0..1 per vertex. grow: how much longer the cloth is than its starting shape."""
    import bpy, hashlib, os
    h = hashlib.sha1(repr((frames, grow, stiff, bend, mass, gap, damp, gravity, press, selfc, friction, air, len(p.F), 'v1')).encode())
    for q in [p] + list(collide or []): h.update(np.round(q.V, 5).tobytes())
    h.update(np.round(np.asarray(pin, float), 4).tobytes()); h.update(np.round(np.asarray(growmap if growmap is not None else 0, float), 4).tobytes()); cache = mh.ROOT + '/artifacts/people/cache'; os.makedirs(cache, exist_ok=True); cf = f'{cache}/{h.hexdigest()}.npy'
    if os.path.exists(cf): q = p.copy(); q.V = np.load(cf); return q
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
    B = lambda V: np.c_[V[:, 0], -V[:, 2], V[:, 1]]
    def obj(name, V, F):
        me = bpy.data.meshes.new(name); me.from_pydata(B(V).tolist(), [], [tuple(int(i) for i in f) for f in F]); me.update(); o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); return o
    if collide:
        c = obj('body', *join_solid(collide)); c.modifiers.new('c', 'COLLISION'); c.collision.thickness_outer = gap; c.collision.thickness_inner = .02; c.collision.cloth_friction = friction
    o = obj('cloth', p.V, p.F); g = o.vertex_groups.new(name='pin')
    for i, w in enumerate(pin):
        if w > .001: g.add([i], float(w), 'REPLACE')
    m = o.modifiers.new('cloth', 'CLOTH'); s = m.settings; s.quality = 6; s.mass = mass; s.air_damping = air
    s.tension_stiffness = s.compression_stiffness = stiff; s.shear_stiffness = stiff * .5; s.bending_stiffness = bend; s.tension_damping = s.compression_damping = s.shear_damping = damp; s.bending_damping = .5
    s.vertex_group_mass = 'pin'; s.pin_stiffness = 1.; s.effector_weights.gravity = gravity
    if growmap is not None:
        h = o.vertex_groups.new(name='grow'); [h.add([i], float(w), 'REPLACE') for i, w in enumerate(growmap) if w > 0]; s.vertex_group_shrink = 'grow'; s.shrink_min = 0; s.shrink_max = -grow
    else: s.shrink_min = -grow
    if press: s.use_pressure = True; s.uniform_pressure_force = press
    m.collision_settings.use_collision = True; m.collision_settings.distance_min = gap; m.collision_settings.collision_quality = 2; m.collision_settings.use_self_collision = selfc; m.collision_settings.self_distance_min = .004
    import time; t0 = time.time(); sc.frame_start = 1; sc.frame_end = frames; m.point_cache.frame_start = 1; m.point_cache.frame_end = frames
    for f in range(1, frames + 1): sc.frame_set(f)
    e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); V = np.empty(len(p.V) * 3); e.data.vertices.foreach_get('co', V); V = V.reshape(-1, 3)
    q = p.copy(); q.V = np.c_[V[:, 0], V[:, 2], -V[:, 1]]
    if not np.isfinite(q.V).all(): raise RuntimeError('cloth blew up')
    np.save(cf, q.V)
    print('   cloth %d faces %.0f s: mean %.1f mm, max %.1f mm' % (len(p.F), time.time() - t0, np.linalg.norm(q.V - p.V, axis=1).mean() * 1e3, np.linalg.norm(q.V - p.V, axis=1).max() * 1e3)); return q


# which garment a vertex belongs to, and how rumpled that garment is; written to _LOOK by glb.py and read by src/render/people.ts
RUMPLE = dict(trousers=.78, coat=.27, shirt=.65, vest=.35, skirt=0., bodice=.20, gigot=.38, long_apron=.35, cape=.30, shawl=.30, stockings=.2, garter=.4, hat=.10)
TAGS = ['skin', 'eye', 'hair', 'brow', 'moustache', 'beard', 'linen', 'button', 'ribbon', 'flowers', 'hat', 'boots', 'trousers', 'shirt', 'vest', 'coat', 'collar', 'tie', 'chain', 'cuffs', 'long_apron', 'belt', 'skirt', 'bodice', 'gigot', 'shawl', 'cape', 'stockings', 'garter', 'braid', 'other']
def tagged(m, tag):
    n = len(m.V); m.C = np.c_[m.C[:, :4], np.full(n, TAGS.index(tag) / 255), np.zeros(n), m.C[:, 6:]]; return m


def folds(p, rng, arm=.004, leg=.005, torso=0., wl=.042):
    """lasting creases the coarse cloth cannot find by itself: diagonal folds that gather inside the elbow, behind the knee, at the cuff and on the boot"""
    H = mh.standard()['H']; N = p.normals(); d = np.zeros(len(p.V)); A = p.A
    def ridge(x): s = np.sin(x); return np.sign(s) * np.abs(s) ** .8 * .5 + .5 * (1 - 2 * np.abs(np.sin(x / 2 + .6)) ** .7)
    for i, s in enumerate(('_r', '_l')):
        for reg, u, amp, js, sg in ((1 + i, A['ua'], arm, ('upperarm', 'lowerarm', 'hand'), -1), (3 + i, A['ul'], leg, ('thigh', 'calf', 'foot'), 1)):
            m = A['reg'] == reg
            if not m.any() or not amp: continue
            a, b, c = (H[BI[j + s]] for j in js); L = np.linalg.norm(b - a) + np.linalg.norm(c - b); x = np.clip(u[m], 0, 2.1); P = p.V[m]; o = np.where((x < 1)[:, None], a + (b - a) * x[:, None], b + (c - b) * (x[:, None] - 1)); r = P - o; th = np.arctan2(r[:, 0], -r[:, 2]); z = x / 2 * L; side = np.where(th > 0, 1, -1)
            inner = .5 + .5 * np.cos(th if reg < 3 else th + np.pi); q = np.zeros(len(z))
            for k in range(3):
                ph, sl, w = rng.uniform(0, 6.28), rng.uniform(.5, 1.6) * rng.choice([-1, 1]), wl * rng.uniform(.75, 1.5); q += ridge(2 * np.pi * z / w + sl * th + ph + .8 * np.sin(th * 2 + ph)) * (.4 + .6 * np.sin(z / L * 9 + ph * 2 + th) ** 2)
            env = .22 + 1.25 * np.exp(-((x - 1) / .20) ** 2) * (.35 + .65 * inner) + (.75 if reg < 3 else 1.5) * np.exp(-((x - (1.86 if reg < 3 else 1.90)) / (.20 if reg < 3 else .16)) ** 2) + .5 * np.exp(-((x - .12) / .15) ** 2); env *= smooth(x, .0, .12) * (1 if reg > 2 else 1 - .8 * smooth(x, 1.88, 1.96)); d[m] += amp * q * env * .5 + (.013 * np.exp(-((x - .97) / .13) ** 2) * np.clip(np.cos(th), 0, 1) if reg > 2 else 0)
    if torso:
        m = A['reg'] == 0; V = p.V[m]; y, th = V[:, 1], np.arctan2(V[:, 0], -V[:, 2]); wy = H[BI['spine_01']][1] + .07; q = sum(ridge(2 * np.pi * (y + .35 * k_ * np.abs(th) * .1) / rng.uniform(.045, .07) + rng.uniform(0, 6.28) + rng.uniform(-1, 1) * th) for k_ in (-1, 0, 1)); d[m] += torso * q * np.exp(-((y - wy) / .07) ** 2) * .5 * (.4 + .6 * np.abs(np.sin(th)))
    b = np.zeros(len(p.V)); [b.__setitem__(L[0], 1) for L in loops(p)]; p.V = p.V + N * (d * (1 - b))[:, None]; return p


# ---------------------------------------------------------------- cutting
def clip(p, f):
    """keep where f >= 0, with a clean edge on f = 0"""
    f = np.asarray(f, float).copy(); T = p.tris(); e = p.edges(); L = np.linalg.norm(p.V[e[:, 0]] - p.V[e[:, 1]], axis=1).mean()
    # snap near vertices onto the curve so that no slivers appear
    g = np.zeros(len(f)); cnt = np.zeros(len(f)); df = np.abs(f[e[:, 0]] - f[e[:, 1]]) / np.maximum(np.linalg.norm(p.V[e[:, 0]] - p.V[e[:, 1]], axis=1), 1e-9)
    for k in (0, 1): np.maximum.at(g, e[:, k], df)
    V, W, A = p.V.copy(), p.W, p.A
    for a, b in ((e[:, 0], e[:, 1]), (e[:, 1], e[:, 0])):
        m = (np.sign(f[a]) != np.sign(f[b])) & (np.abs(f[a]) < .22 * np.abs(f[a] - f[b])) & (f[a] != 0)
        for i, j in zip(a[m], b[m]):
            if f[i] == 0 or f[i] == f[j]: continue
            t = f[i] / (f[i] - f[j]); V[i] = V[i] + (V[j] - V[i]) * t; f[i] = 0
    nV, nW, nA, new, out = [V], [W], {k: [v] for k, v in A.items()}, {}, []; n = len(V); ex = []
    def cut(i, j):
        k = (min(i, j), max(i, j))
        if k not in new: new[k] = n + len(ex); a, b = k; ex.append((a, b, f[a] / (f[a] - f[b])))
        return new[k]
    for t in T:
        s = f[t]; pos = s > 0; neg = s < 0
        if not neg.any(): 
            if pos.any() or True: out.append(tuple(t))
            continue
        if not pos.any(): continue
        poly = []
        for k in range(3):
            i, j = t[k], t[(k + 1) % 3]
            if f[i] >= 0: poly.append(i)
            if f[i] * f[j] < 0: poly.append(cut(i, j))
        for k in range(1, len(poly) - 1): out.append((poly[0], poly[k], poly[k + 1]))
    if ex:
        a, b, t = np.array([x[0] for x in ex]), np.array([x[1] for x in ex]), np.array([x[2] for x in ex])
        mixv = lambda Y: Y[a] + (Y[b] - Y[a]) * (t[:, None] if Y.ndim > 1 else t)
        nV.append(mixv(V)); nW.append(mixv(W)); [nA[k].append(mixv(A[k].astype(float)) if A[k].dtype.kind == 'f' else A[k][a]) for k in A]
    q = Poly(np.concatenate(nV), out, np.concatenate(nW), {k: np.concatenate(v) for k, v in nA.items()}); return q.keep(np.ones(len(q.V), bool))


def largest(p, share=.1):
    """drop scraps: keep connected pieces with at least this share of the faces"""
    r = np.arange(len(p.V))
    def root(i):
        while r[i] != i: r[i] = r[r[i]]; i = r[i]
        return i
    for a, b in p.edges():
        x, y = root(a), root(b)
        if x != y: r[x] = y
    R = np.array([root(i) for i in range(len(p.V))]); c = np.bincount([R[f[0]] for f in p.F], minlength=len(p.V)); return p.keep(c[R] >= share * len(p.F))


def loops(p):
    """open boundary loops as ordered vertex lists, direction of the faces"""
    T = p.tris(); d = {}; E = set()
    for t in T:
        for k in range(3): E.add((t[k], t[(k + 1) % 3]))
    nxt = {a: b for a, b in E if (b, a) not in E}; out = []
    while nxt:
        a, b = next(iter(nxt.items())); L = [a]; del nxt[a]
        while b in nxt and b != a: L.append(b); b = nxt.pop(b)
        out.append((L, b == a))
    return out


def hems(p, t=.0022, turn=.014, test=None):
    """thickness at the open edges: a rim, then a narrow turned-in band. Returns extra Poly pieces"""
    N = p.normals(); out = []; e = p.edges(); nb = np.zeros_like(p.V); c = np.zeros(len(p.V))
    for a, b in ((0, 1), (1, 0)): np.add.at(nb, e[:, a], p.V[e[:, b]]); np.add.at(c, e[:, a], 1)
    ind = nb / np.maximum(c, 1)[:, None] - p.V; ind -= N * (ind * N).sum(1, keepdims=True); ind /= np.maximum(np.linalg.norm(ind, axis=1, keepdims=True), 1e-9)
    for L, closed in loops(p):
        if len(L) < 5 or (test is not None and not test(p.V[L].mean(0), p.V[L])): continue
        L = np.array(L); n = len(L); d = ind[L]
        for _ in range(3): d = (np.roll(d, 1, 0) + d * 2 + np.roll(d, -1, 0)) / 4 if closed else d
        v0 = p.V[L]; v1 = v0 - N[L] * t - d * .0004; v2 = v1 - N[L] * .001 + d * turn; F = []
        for i in range(n if closed else n - 1):
            j = (i + 1) % n
            if np.linalg.norm(v0[j] - v0[i]) > .04 or np.linalg.norm(v2[j] - v2[i]) > .05: print('   hem gap left open'); continue
            for r in (0, 1): F.append((r * n + j, r * n + i, (r + 1) * n + i, (r + 1) * n + j))
        out.append(Poly(np.concatenate([v0, v1, v2]), F, np.concatenate([p.W[L]] * 3), {k: np.concatenate([v[L]] * 3) for k, v in p.A.items()}))
    return out


# ---------------------------------------------------------------- rings: skirts, aprons, tails, blouses
def hull_radius(X, ys, na=72, legs=True, arms=False):
    """radius of the body's smooth convex outline at heights ys for na angles (0 = front, + to the right), and the centres (x,z)"""
    W = mh.weights(); n = 13380; aw = W[:n, [i for i, b in enumerate(BONES) if b[:4] in ('uppe', 'lowe', 'fore', 'hand', 'inde', 'midd', 'ring', 'pink', 'thum')]].sum(1); V = X[:n][(aw < .35) | arms]; th = np.arange(na) * 2 * np.pi / na; D = np.c_[np.sin(th), -np.cos(th)]; R, C = [], []
    for y in ys:
        s = V[np.abs(V[:, 1] - y) < .02][:, [0, 2]]
        if len(s) < 4: s = V[np.argsort(np.abs(V[:, 1] - y))[:60]][:, [0, 2]]
        c = np.array([0, (s[:, 1].min() + s[:, 1].max()) / 2]); h = ((s - c) @ D.T).max(0)      # support function
        # polar radius of the hull from its support lines
        a = th[:, None] - th[None]; cs = np.cos(a); r = np.where(cs > .05, h[None] / np.maximum(cs, .05), 9).min(1); R.append(r); C.append(c)
    return th, np.array(R), np.array(C)


SK_W = None
def skirt_weights(V, top, mid, hem, swing=1.):
    """weights of a hanging cloth: pelvis at the band, then the skirt bones by angle, upper to lower at the knee"""
    H = mh.standard()['H']; c = (H[BI['thigh_l']] + H[BI['thigh_r']]) / 2; W = np.zeros((len(V), len(BONES)), np.float32); th = np.arctan2(V[:, 0], -(V[:, 2] - c[2]))
    f = np.clip(np.cos(th), 0, 1) ** 1.; b = np.clip(-np.cos(th), 0, 1); r = np.clip(np.sin(th), 0, 1); l = np.clip(-np.sin(th), 0, 1); a = np.stack([f, b, l, r], 1) ** 1.5; a /= a.sum(1, keepdims=True)
    k = smooth(-V[:, 1], -top, -(top - .16)) * swing; m = smooth(-V[:, 1], -(mid + .16), -(mid - .16))
    W[:, BI['pelvis']] = 1 - k
    for i, s in enumerate('fblr'): W[:, BI[f'skirt_{s}_01']] = a[:, i] * k * (1 - m); W[:, BI[f'skirt_{s}_02']] = a[:, i] * k * m
    return W


def ring_cloth(X, y0, y1, rows, a0, a1, cols, ease, flare, waves=None, mono=True, na=72):
    """a hanging sheet from height y0 down to y1 (y1 may be a function of angle), angles a0..a1 (radians, 0 front). closed if a full turn"""
    ys0 = np.linspace(y0, y1 if not callable(y1) else min(y1(a) for a in np.linspace(a0, a1, 40)), rows + 1); th, R, C = hull_radius(X, ys0, na)
    if mono: 
        for i in range(1, len(R)): R[i] = np.maximum(R[i], R[i - 1] * .995)
        C[:, 1] = np.where(np.arange(len(C)) > 0, np.r_[C[0, 1], np.convolve(np.pad(C[:, 1], 2, 'edge'), np.ones(5) / 5, 'valid')[1:]], C[:, 1])
    closed = abs(a1 - a0 - 2 * np.pi) < 1e-6; nc = cols if closed else cols + 1; ang = a0 + (a1 - a0) * np.arange(nc) / cols; V, U, D = [], [], []
    for i, y in enumerate(ys0):
        t = i / rows; r = np.interp(np.mod(ang, 2 * np.pi), np.r_[th, 2 * np.pi], np.r_[R[i], R[i][0]]) + (ease(t, ang) if callable(ease) else ease) + (flare(t, ang) if callable(flare) else flare * t)
        if waves: r = r + waves(t, ang)
        yy = y0 + ((np.array([y1(a) for a in ang]) if callable(y1) else y1) - y0) * t
        V.append(np.c_[C[i, 0] + np.sin(ang) * r, np.broadcast_to(yy, r.shape), C[i, 1] - np.cos(ang) * r]); U.append(ang); D.append(np.full(nc, t))
    V = np.concatenate(V); F = []
    for i in range(rows):
        for j in range(cols):
            k = (j + 1) % nc; a, b, c, d = i * nc + j, i * nc + k, (i + 1) * nc + j, (i + 1) * nc + k; F.append((a, b, d, c))
    knee = mh.standard()['H'][BI['calf_l']][1]; n = len(V)
    p = Poly(V, F, skirt_weights(V, y0, knee, 0)); p.A = dict(reg=np.zeros(n, int), ua=np.zeros(n) - 1, ul=np.zeros(n) - 1, aw=np.zeros(n), lw=np.zeros(n), ang=np.concatenate(U), t=np.concatenate(D)); return p


# ---------------------------------------------------------------- finishing: uvs, colour, mesh
def finish(ps, mat, tint, mean=.8, grain=None, dirt=0., uvscale=1., jitter=.0, free=False):
    """Polys -> one Mesh with cylindrical uvs per region (metres / tile) and the tint in vertex colour"""
    H = mh.standard()['H']; S = SET / uvscale; ps = ps if isinstance(ps, list) else [ps]; ms = []
    ax = {0: (np.array([0, 1.2, 0.0]), None)}
    for i, s in enumerate(('_r', '_l')):
        ax[1 + i] = (H[BI['upperarm' + s]], H[BI['lowerarm' + s]], H[BI['hand' + s]], .062); ax[3 + i] = (H[BI['thigh' + s]], H[BI['calf' + s]], H[BI['foot' + s]], .085)
    for p in ps:
        Q0 = np.c_[p.A['x0'], p.A['y0'], p.A['z0']] if 'x0' in p.A else p.V                    # simulated cloth is laid out by its shape before the folds came
        T = p.tris(); rv = p.A['reg'].astype(int); rt = np.where((rv[T[:, 0]] == rv[T[:, 1]]) | (rv[T[:, 0]] == rv[T[:, 2]]), rv[T[:, 0]], rv[T[:, 1]]); th = np.zeros((len(T), 3)); vv = np.zeros((len(T), 3)); R = np.zeros(len(T))
        for r in range(5):
            m = rt == r
            if not m.any(): continue
            P = Q0[T[m]]
            if r == 0: th[m] = np.arctan2(P[..., 0], -(P[..., 2] - .0)); vv[m] = P[..., 1]; R[m] = .16
            else:
                a, b, c, rad = ax[r]; u1 = (b - a) / np.linalg.norm(b - a); L1 = np.linalg.norm(b - a); u2 = (c - b) / np.linalg.norm(c - b); up = (P - a) @ u1; lo = up > L1
                d = np.where(lo[..., None], P - b - ((P - b) @ u2)[..., None] * u2, P - a - up[..., None] * u1); th[m] = np.arctan2(d[..., 0], -d[..., 2]); vv[m] = -np.where(lo, L1 + (P - b) @ u2, up); R[m] = rad
        if 'su' in p.A: th = np.arctan2(p.A['su'], p.A['cu'])[T]; R[:] = p.A['uk'][T].mean(1).mean(); rt = np.zeros(len(T), int)
        k = np.round((th - th[:, :1]) / (2 * np.pi)); th = th - 2 * np.pi * k
        key = np.stack([T.ravel(), np.repeat(rt, 3), np.round(th / (2 * np.pi) - .0).ravel().astype(int) * 0 + np.round((th - np.arctan2(np.sin(th), np.cos(th))) / (2 * np.pi)).astype(int).ravel()], 1)
        uq, first, inv = np.unique(key, axis=0, return_index=True, return_inverse=True); u = (th * R[:, None]).ravel()[first] / S; v = -vv.ravel()[first] / S; src = uq[:, 0]
        if 'su' in p.A: v = p.A['vv'][src] / S
        m = Mesh(p.V[src], inv.ravel().reshape(-1, 3), np.c_[u, v], p.W[src], None, mat); m.C = np.c_[m.C, np.zeros((len(src), 4)), np.full(len(src), -1.)]
        if hasattr(p, 'HN'):
            import drape
            for r in np.unique(uq[:, 1]):                      # one chart for each sleeve, leg and body
                k = uq[:, 1] == r; f = k[m.F].all(1); part = m.sub(f); e, i = drape.chart(p, part, src[part.idx], part.uv * S, int(r)); m.C[part.idx, 6:8] = e; m.C[part.idx, 8] = i
        c = np.array(tint, float) / mean; m.C[:, :3] = c
        if 'tint' in p.A: g_ = p.A['tint'][src][:, None]; m.C[:, :3] *= g_ ** np.array([1., 1.03, 1.09])       # shade goes warm and grey, never blue
        if dirt: m.C[:, :3] *= 1 - dirt * (1 - smooth(m.V[:, 1], .02, .30))[:, None] * np.array([.8, .9, 1.])
        m.N = p.normals()[src] if not hasattr(p, 'N') else p.N[src]; ms.append(m)
    r = Mesh.join(ms, mat); r.outer = len(ms[0].F); r.free = free; return r         # outer: the garment proper comes first, hems after it


def dusty(m, k=.5, top=.24, colour=(.150, .132, .108)):
    """street dust on the lowest part of a garment: pale on dark cloth, in patches, thickest at the edge"""
    V = m.V; a = np.arctan2(V[:, 0], -V[:, 2]); n = .55 + .22 * np.sin(5 * a + 1.3) + .18 * np.sin(11 * a + 9 * V[:, 1]) + .14 * np.sin(23 * a - 31 * V[:, 1]); q = np.clip(k * n * (1 - smooth(V[:, 1], .01, top)) ** 1.6, 0, .8)[:, None]; m.C[:, :3] = m.C[:, :3] * (1 - q) + np.array(colour) / .8 * q; return m


# ---------------------------------------------------------------- things laid on a surface
class Surface:
    """rays and nearest points on finished clothes, with skin weights taken from what is hit"""
    def __init__(s, ps):
        ps = ps if isinstance(ps, (list, tuple)) else [ps]; s.V, F = join_solid(ps); s.W = np.concatenate([p.W for p in ps]); s.F = [t for f in F for t in ([f] if len(f) == 3 else [(f[0], f[1], f[2]), (f[0], f[2], f[3])])]; s.tree = bvh(s.V, s.F)
    def _w(s, i, q):
        f = s.F[i]; a, b, c = s.V[list(f)]; v0, v1, v2 = b - a, c - a, q - a; d00, d01, d11, d20, d21 = v0 @ v0, v0 @ v1, v1 @ v1, v2 @ v0, v2 @ v1; D = d00 * d11 - d01 * d01 or 1; v = (d11 * d20 - d01 * d21) / D; w = (d00 * d21 - d01 * d20) / D
        k = np.clip([1 - v - w, v, w], 0, 1); return (s.W[list(f)] * (k / k.sum())[:, None]).sum(0)
    def ray(s, o, d):
        h = s.tree.ray_cast(tuple(o), tuple(d), 3.)
        if h[0] is None: h = s.tree.find_nearest(tuple(np.asarray(o) + np.asarray(d) * (abs(o[2]) if abs(o[2]) > .3 else .1)))
        q, n = np.array(h[0]), np.array(h[1]); n = n if n @ np.asarray(d) < 0 else -n; return q, n, s._w(h[2], q)
    def near(s, q):
        h = s.tree.find_nearest(tuple(q)); c, n = np.array(h[0]), np.array(h[1]); return c, n, s._w(h[2], c)


def sheet(grid, W, closed_u=False, reg=0):
    """rows x cols x 3 points -> Poly, faces outward when columns run right to left seen from outside"""
    r, c = grid.shape[:2]; F = []
    for i in range(r - 1):
        for j in range(c if closed_u else c - 1): k = (j + 1) % c; F.append((i * c + j, i * c + k, (i + 1) * c + k, (i + 1) * c + j))
    n = r * c; p = Poly(grid.reshape(-1, 3), F, W.reshape(n, -1)); p.A = dict(reg=np.full(n, reg), ua=np.zeros(n), ul=np.zeros(n), aw=np.zeros(n), lw=np.zeros(n)); return p


def panel(surf, XY, off=.002, thick=.002, side='front', roll=None, flip=False):
    """Lay a grid of points (rows x cols x 2) on the clothes and give it thickness.
    front/back: (x, y); left/right: (z, y). roll(i, j) in metres lifts points. Rows go down, columns towards +x."""
    r, c = XY.shape[:2]; G, N, W = np.zeros((r, c, 3)), np.zeros((r, c, 3)), np.zeros((r, c, len(BONES)), np.float32)
    for i in range(r):
        for j in range(c):
            a, y = XY[i, j]; o, d = {'front': ([a, y, -1], [0, 0, 1]), 'back': ([a, y, 1], [0, 0, -1]), 'right': ([1, y, a], [-1, 0, 0]), 'left': ([-1, y, a], [1, 0, 0])}[side]
            G[i, j], N[i, j], W[i, j] = surf.ray(o, d)
    M = N.copy()
    for _ in range(3): M[1:-1] = (M[:-2] + M[2:] + 2 * M[1:-1]) / 4; M[:, 1:-1] = (M[:, :-2] + M[:, 2:] + 2 * M[:, 1:-1]) / 4
    M /= np.linalg.norm(M, axis=2, keepdims=True); lift = np.full((r, c), off + thick)
    if roll is not None: lift = lift + np.array([[roll(i / max(r - 1, 1), j / max(c - 1, 1)) for j in range(c)] for i in range(r)])
    top = G + M * lift[..., None]
    for _ in range(1): top[1:-1, 1:-1] = top[1:-1, 1:-1] * .6 + .1 * (top[:-2, 1:-1] + top[2:, 1:-1] + top[1:-1, :-2] + top[1:-1, 2:])
    if side in ('back', 'left'): top, G, W, M = top[:, ::-1], G[:, ::-1], W[:, ::-1], M[:, ::-1]
    # with front looking to -z and columns towards +x the sheet must be wound the other way
    top, G, W, M = top[:, ::-1], G[:, ::-1], W[:, ::-1], M[:, ::-1]
    a = sheet(top, W); idx = [(i, 0) for i in range(r)] + [(r - 1, j) for j in range(1, c)] + [(i, c - 1) for i in range(r - 2, -1, -1)] + [(0, j) for j in range(c - 2, 0, -1)]
    e0 = np.array([top[i, j] for i, j in idx]); e1 = np.array([G[i, j] - M[i, j] * .001 for i, j in idx]); w = np.array([W[i, j] for i, j in idx]); b = sheet(np.stack([e1, e0]), np.stack([w, w]), True)
    if (a.normals() * M.reshape(-1, 3)).sum() < 0: a.F = [f[::-1] for f in a.F]
    k = len(idx); out = e0 - top.reshape(-1, 3).mean(0); bn = b.normals()[k:]
    if (bn * out).sum() < 0: b.F = [f[::-1] for f in b.F]
    return [a, b]


def rows_between(A, B, ny, nx):
    """grid of (x, y) between two polylines [(x,y)..] sampled by length, rows down, columns from A to B"""
    def rs(P, n):
        P = np.array(P, float); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; t = np.linspace(0, s[-1], n); return np.c_[np.interp(t, s, P[:, 0]), np.interp(t, s, P[:, 1])]
    a, b = rs(A, ny + 1), rs(B, ny + 1); u = np.linspace(0, 1, nx + 1)[None, :, None]; return a[:, None] * (1 - u) + b[:, None] * u


def loft(curve, out, prof, W, closed=False, up=(0, 1, 0)):
    """sweep a profile [(outward, up)..] along a curve; out: outward unit vectors per point; W per point"""
    up = np.asarray(up, float); g = np.stack([curve + out * a + up * b for a, b in prof]); return sheet(g, np.repeat(np.asarray(W)[None], len(prof), 0), closed)


def lathe(prof, seg=28, sx=1., sz=1., centre=(0, 0, 0), bone='head', bend=None, squash=None):
    """profile [(radius, height)..] from inside bottom outwards; elliptical; bend(x, z) lifts the brim"""
    a = np.arange(seg) * 2 * np.pi / seg; g = []
    for r, h in prof:
        x, z = np.sin(a) * r * sx, -np.cos(a) * r * sz; y = np.full(seg, float(h))
        if bend is not None: y = y + bend(x, z, r)
        g.append(np.c_[x + centre[0], y + centre[1], z + centre[2]])
    W = np.zeros((len(prof), seg, len(BONES)), np.float32); W[..., BI[bone]] = 1; return sheet(np.stack(g)[:, ::-1], W, True)


def button(q, n, w, r=.0085, h=.0035, holes=True, k=10):
    n = n / np.linalg.norm(n); t = np.cross(n, [0, 1, 0]); t /= np.linalg.norm(t); b = np.cross(t, n); a = np.arange(k) * 2 * np.pi / k; g = []
    for rr, hh in ((.95, -.3), (1, .45), (.86, .95), (.62, .8), (.02, .62)) if k == 10 else ((.93, -.3), (1, .25), (.99, .65), (.90, 1.), (.74, .95), (.64, .55), (.02, .5)): g.append(q + np.outer(np.cos(a) * r * rr, t) + np.outer(np.sin(a) * r * rr, b) + n * h * hh)
    p = sheet(np.stack(g)[:, ::-1], np.broadcast_to(w, (len(g), k, len(BONES))).copy(), True); return p


# ---------------------------------------------------------------- occlusion
def occlusion(meshes, rays=40, dist=.35, seed=3):
    """cosine-weighted hemisphere, stored in vertex alpha (1 open, 0 closed). Things that move apart (arm and body, leg and hanging
    skirt) shade each other only a little, or a raised arm would carry the dark of the resting pose with it"""
    from mathutils import Vector
    V, F = join_solid(meshes); t = bvh(V, F); Wa = np.concatenate([m.W for m in meshes]); grp = lambda W: np.where(W[:, ARMS].sum(1) > .5, 1, np.where(W[:, SKIRTS].sum(1) > .35, 2, np.where(W[:, LEGS].sum(1) > .6, 3, 0))); GV = grp(Wa); GF = GV[np.array([f[0] for f in F])]; rng = np.random.default_rng(seed); a = rng.random(rays) * 2 * np.pi; r = np.sqrt((np.arange(rays) + .5) / rays); L = np.c_[r * np.cos(a), r * np.sin(a), np.sqrt(1 - r * r)]
    for m in meshes:
        N = m.normals() if m.N is None else m.N; q_ = 4 if m.mat == 'hairstrand' else 1; key, inv = np.unique(np.round(np.c_[m.V / q_, N * .1 / q_ ** 2], 3), axis=0, return_index=True, return_inverse=True)[1:]; inv = inv.ravel(); ao = np.zeros(len(key)); gm = grp(m.W)
        for k, i in enumerate(key):
            n = N[i]; s = np.array([0, 1, 0]) if abs(n[1]) < .9 else np.array([1, 0, 0]); x = np.cross(s, n); x /= np.linalg.norm(x) or 1; y = np.cross(n, x); D = L @ np.stack([x, y, n]); o = Vector(m.V[i] + n * (.0040 if m.mat[:4] == 'skin' else .0025)); c = 0; mine = gm[i]
            for d in D:
                h = t.ray_cast(o, Vector(d), dist)
                q = 1 if h[0] is None else min(1, (h[3] / dist)) ** .7 * .9; c += q if q == 1 or GF[h[2]] == mine else .62 + .38 * q
            ao[k] = c / rays
        a = ao[inv]; m.C[:, 3] *= np.clip(a * 1.08, 0, 1)
    return meshes


ARMS = [i for i, b in enumerate(BONES) if b[:4] in ('uppe', 'lowe', 'fore', 'hand', 'inde', 'midd', 'ring', 'pink', 'thum')]


SKIRTS = [i for i, b in enumerate(BONES) if b.startswith('skirt')]; LEGS = [i for i, b in enumerate(BONES) if b[:4] in ('thig', 'calf', 'foot', 'ball')]


def hide(meshes, reach=.065, margin=.028, snug=.009, floor=None):
    """Delete cloth and skin that a later garment always covers, so that it cannot poke through in any pose.
    A point goes only if the later garment also covers it margin metres to every side. An arm never counts as cover for the body, nor the
    body for an arm, because they move apart. floor: below this height nothing is hidden (legs swing free of a hem)."""
    from mathutils import Vector
    floor = floor if floor is not None else mh.standard()['H'][BI['calf_l']][1] + .10; info = []
    for m in meshes: info.append((bvh(m.V, m.F), m.W[:, ARMS].sum(1)) if m.mat.startswith('cloth') and len(m.F) > 400 and not hasattr(m, 'thin') else None)          # thin: laps and lapels, which run into the cloth they lie on
    out = []
    for k, m in enumerate(meshes):
        later = [(t, meshes[j].F, info[j][1], meshes[j].W[:, SKIRTS].sum(1) + getattr(meshes[j], 'free', False)) for j, t in [(j, info[j][0]) for j in range(k + 1, len(meshes)) if info[j]]]
        if not later or not (m.mat.startswith('cloth') or m.mat in ('skin', 'skinhd', 'horn', 'brass')): out.append(m); continue
        N = m.normals() if m.N is None else m.N; key, inv = np.unique(np.round(m.V, 4), axis=0, return_index=True, return_inverse=True)[1:]; inv = inv.ravel(); arm = m.W[:, ARMS].sum(1); skw = m.W[:, SKIRTS].sum(1); leg = m.W[:, [i for i, b in enumerate(mh.BONES) if b.startswith(('thigh', 'calf', 'foot'))]].sum(1); hid = np.zeros(len(key), bool)
        for q, i in enumerate(key):
            v, n = m.V[i], N[i]
            if v[1] < getattr(m, 'whole', -9): continue          # kept entire below this height
            hang = m.mat.startswith('cloth') and skw[i] > .5 and arm[i] < .3          # a skirt under an apron
            if hasattr(m, 'bare') and v[2] < 0 and v[1] > m.bare[1] and abs(v[0]) < (m.bare[0] if len(m.bare) < 3 else min(m.bare[0], m.bare[2] + .4 * (v[1] - m.bare[1]))): continue          # a shirt front in the opening of a jacket
            if (v[1] < floor and not hang) or (m.mat[:6] == 'skinhd' and v[1] > mh.standard()['H'][BI['head']][1]): continue          # a near head is trimmed to its hat already
            if arm[i] < .3 and m.mat[:4] != 'skin' and len(m.F) < 1500: n = v * [1, 0, 1]; n = n / (np.linalg.norm(n) or 1)      # small parts look outwards from the body
            for n in ([n] + ([np.array([v[0], 0, v[2]]) / (np.hypot(v[0], v[2]) or 1)] if leg[i] >= .25 or hang else [])):          # also straight out from the body: the inside of a leg faces the other leg
                x = np.cross(n, [0, 1, 0] if abs(n[1]) < .9 else [1, 0, 0]); x /= np.linalg.norm(x) or 1; y = np.cross(n, x)
                low = (leg[i] >= .25 or hang) and arm[i] < .3                       # legs swing under a hem: stay 14 cm clear of it
                for t, F, aw, sk in later:
                    ok = True; mg = margin
                    for a, b in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)):
                        h = t.ray_cast(Vector(v + (x * a + y * b * ((1.2 if hang else 5) if low and b * y[1] < 0 else 1)) * mg - n * .004), Vector(n), .17 if low else reach)
                        if h[0] is not None and a == b == 0: mg = snug if m.mat[:4] != 'skin' and sk[F[h[2]]].mean() < .1 and arm[i] < .3 and leg[i] < .25 else margin       # layers that move as one need little margin
                        if h[0] is None or abs(aw[F[h[2]]].mean() - arm[i]) > .5: ok = False; break
                    if ok: hid[q] = True; break
                if hid[q]: break
        if m.mat.startswith('cloth'):                                    # islands that slipped through: most of their neighbours are hidden
            f = inv[m.F]; e = np.unique(np.sort(np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]), 1), axis=0); e = np.concatenate([e, e[:, ::-1]]); deg = np.maximum(np.bincount(e[:, 0], minlength=len(key)), 1)
            for _ in range(14): hid |= np.bincount(e[:, 0], hid[e[:, 1]].astype(float), minlength=len(key)) / deg > .5
        H_ = hid[inv]; r = m.sub(~H_[m.F].all(1)); print('   hidden %5d of %5d %s' % (len(m.F) - len(r.F), len(m.F), m.mat)); out.append(r)
    return out


def tuck(meshes, near=.024, gap=.004, edge=.018):
    """Under a later garment the cloth is pressed to at least gap below it and moves with the same bones. Edges of the later garment are left alone."""
    from mathutils import Vector
    from mathutils.kdtree import KDTree
    big = [m.mat.startswith('cloth') and len(m.F) > 1500 for m in meshes]; body = lambda m: m.F[:getattr(m, 'outer', len(m.F))]
    for k in range(len(meshes) - 1, -1, -1):                 # outermost first, so that each layer goes under where the next one ends up
        m = meshes[k]
        if not big[k]: continue
        arm = m.W[:, ARMS].sum(1); key, inv = np.unique(np.round(m.V, 5), axis=0, return_index=True, return_inverse=True)[1:]; inv = inv.ravel(); n_ = 0
        for j in range(k + 1, len(meshes)):
            if not big[j] or getattr(meshes[j], 'free', False): continue
            o = meshes[j]; oF = body(o); uq, idx = np.unique(np.round(o.V, 5), axis=0, return_inverse=True); F = idx.ravel()[oF]; e = np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]); s = np.sort(e, 1); u, c = np.unique(s, axis=0, return_counts=True); bd = np.unique(u[c == 1]); kd = KDTree(len(bd)); [kd.insert(Vector(uq[b]), i) for i, b in enumerate(bd)]; kd.balance(); t = bvh(o.V, oF); aw = o.W[:, ARMS].sum(1)
            V, W = m.V[key].copy(), m.W[key].copy()
            for q in range(len(V)):
                h = t.find_nearest(Vector(V[q]), near)
                if h[0] is None: continue
                f = oF[h[2]]
                if abs(aw[f].mean() - arm[key[q]]) > .6: continue
                if o.W[f][:, SKIRTS].sum(1).mean() > .10: continue           # free-hanging cloth lets go of what is under it
                de = kd.find(h[0])[2] if len(bd) else 1.
                if de < .0008: continue
                P, N = np.array(h[0]), np.array(h[1]); d = (V[q] - P) @ N; x = o.V[f]; w = 1 / (np.linalg.norm(x - P, axis=1) + 1e-5); w /= w.sum(); r = float(smooth(de, .0008, .006)); rw = float(smooth(de, .0008, edge))
                if d > -gap: V[q] = V[q] - N * (d + gap) * r; n_ += 1
                W[q] = W[q] * (1 - rw) + (o.W[f] * w[:, None]).sum(0) * rw
            m.V, m.W = V[inv], W[inv]
        if n_: print('   tucked in %d points of %s' % (n_, m.mat))
    return meshes


def creases(p, k=.24, size=.0024):
    """old washing-grey that stays in the hollows of folds: 1 on ridges, down to 1 - k in the valleys"""
    N = p.normals(); d = ((p.lap(p.V, 5, .5) - p.V) * N).sum(1); d = p.lap(np.clip(d / size, -.3, 1.), 1, .4); return 1 - k * np.clip(d, 0, 1)


def grime(p, y0, y1, k=.3, rng=None):
    """dirt that climbs from the hem at y0 up to y1, uneven round the figure"""
    th = np.arctan2(p.V[:, 0], -p.V[:, 2]); w = .5 + .25 * np.sin(3 * th + 1.) + .25 * np.sin(7 * th + p.V[:, 1] * 9); t = 1 - smooth(p.V[:, 1], y0, y0 + (y1 - y0) * (.45 + .75 * w)); return 1 - k * t
