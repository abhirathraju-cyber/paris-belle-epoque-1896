"""Clean, evenly gridded cloth wrapped over a scan by rays, so that sleeves, legs and bodies become separate garments with simple uvs. Runs in Blender's Python (numpy, mathutils)."""
import numpy as np
from mathutils.bvhtree import BVHTree
from rig import sm, unit


class Surf:
    def __init__(s, V, F):
        s.V, s.F = V, F; s.t = BVHTree.FromPolygons(V.tolist(), F.tolist(), all_triangles=True); a = V[F]; s.N = unit(np.cross(a[:, 1] - a[:, 0], a[:, 2] - a[:, 0]) + 1e-15)
    def hits(s, o, d, far, n=6):
        """every crossing along a ray: (distance, face)"""
        out = []; t = 0.; o = np.asarray(o); d = np.asarray(d)
        for _ in range(n):
            h = s.t.ray_cast(tuple(o + d * t), tuple(d), far - t)
            if h[0] is None: break
            t += h[3]; out.append((t, h[2])); t += 1e-5
        return out
    def near(s, p): h = s.t.find_nearest(tuple(p)); return np.array(h[0]), h[2], h[3]


def curve(P, n, soft=.03):
    """an even line through points, corners rounded over soft metres; returns points, tangents, arc length"""
    P = np.array(P, float); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; u = np.linspace(0, L[-1], 400); Q = np.stack([np.interp(u, L, P[:, k]) for k in range(3)], 1); h = max(1, int(soft / (L[-1] / 400)))
    for _ in range(3): E = np.pad(Q, ((h, h), (0, 0)), mode='reflect', reflect_type='odd'); c = np.cumsum(np.r_[np.zeros((1, 3)), E]  , 0); Q = (c[2 * h + 1:] - c[:-2 * h - 1]) / (2 * h + 1)
    l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]; w = np.linspace(0, l[-1], n); C = np.stack([np.interp(w, l, Q[:, k]) for k in range(3)], 1); return C, unit(np.gradient(C, axis=0)), w


def dirs(T, ref, nth, a0=0., a1=2 * np.pi):
    """ray directions (rows, columns, 3) round a line, angle 0 towards ref"""
    e1 = unit(ref - T * (T @ np.array(ref, float))[:, None]); e2 = np.cross(T, e1); th = np.linspace(a0, a1, nth); return e1[:, None] * np.cos(th)[None, :, None] + e2[:, None] * np.sin(th)[None, :, None]


def cast(S, C, D, far, ok=None, inner=False):
    """outermost accepted crossing for each ray, nan where there is none. far: number or (rows, columns)"""
    R = np.full(D.shape[:2], np.nan); K = np.full(D.shape[:2], -1); far = np.broadcast_to(far, R.shape)
    for i in range(R.shape[0]):
        for j in range(R.shape[1]):
            f = far[i, j]; d = D[i, j]
            for t, k in S.hits(C[i] + d * f, -d, f):
                if S.N[k] @ d > .05 and (ok is None or ok(C[i] + d * (f - t), k)): R[i, j] = f - t; K[i, j] = k; break
    return R, K


def fill(R, wrap=True, it=3000, most=None):
    """missing radii from their neighbours (membrane). wrap: first and last column are the same line"""
    m = np.isnan(R); 
    if not m.any(): return R
    row = np.nanmean(np.where(np.isnan(R).all(1, keepdims=True), np.nanmean(R), R), axis=1); Q = np.where(m, row[:, None], R)
    for _ in range(it):
        A = np.pad(Q, ((1, 1), (0, 0)), mode='edge'); l = np.c_[Q[:, -2] if wrap else Q[:, 0], Q[:, :-1]]; r = np.c_[Q[:, 1:], Q[:, 1] if wrap else Q[:, -1]]; Q = np.where(m, (A[:-2] + A[2:] + l + r) / 4, R)
    return np.minimum(Q, most) if most is not None else Q


def smooth(R, k, wrap=True, keep=0.):
    Q = R.copy()
    for _ in range(k):
        A = np.pad(Q, ((1, 1), (0, 0)), mode='edge'); l = np.c_[Q[:, -2] if wrap else Q[:, 0], Q[:, :-1]]; r = np.c_[Q[:, 1:], Q[:, 1] if wrap else Q[:, -1]]; Q = Q * .5 + (A[:-2] + A[2:] + l + r) / 8
    return Q * (1 - keep) + R * keep


def quads(n, m, flip=False):
    i = np.arange(n * m).reshape(n, m); a, b, c, d = i[:-1, :-1].ravel(), i[:-1, 1:].ravel(), i[1:, 1:].ravel(), i[1:, :-1].ravel(); F = np.r_[np.c_[a, b, c], np.c_[a, c, d]]; return F[:, ::-1] if flip else F


class Piece:
    """V, F, uv (metres, later the atlas), W, A: extra fields for each vertex. kind: what it is made of. photo: colour and folds come from the scan"""
    def __init__(p, name, V, F, uv, W=None, kind='wool', photo=False, scale=1., grid=None, **A): p.name, p.V, p.F, p.uv, p.W, p.kind, p.photo, p.scale, p.A = name, np.asarray(V, float), np.asarray(F, np.int32), np.asarray(uv, float), W, kind, photo, scale, A; p.hi = None; p.src = 'scan'
    def outward(p, c=None):
        """faces must look away from the inside"""
        N = p.normals(); d = p.V - (p.V.mean(0) if c is None else c)
        if (N * d).sum() < 0: p.F = p.F[:, ::-1]
        return p
    def normals(p):
        a = p.V[p.F]; n = np.cross(a[:, 1] - a[:, 0], a[:, 2] - a[:, 0]); _, inv = np.unique(np.round(p.V, 6), axis=0, return_inverse=True); inv = inv.ravel(); N = np.zeros((inv.max() + 1, 3))
        for k in range(3): np.add.at(N, inv[p.F[:, k]], n)
        return unit(N + 1e-15)[inv]
    def clip(p, f):
        """keep f > 0, cutting triangles exactly along f = 0"""
        f = np.asarray(f, float); s = f > 0; n = s[p.F].sum(1); F = [p.F[n == 3]]; cols = [p.V, p.uv, f[:, None]] + ([p.W] if p.W is not None else []) + [v[:, None] for v in p.A.values()]; w = [c.shape[1] for c in cols]; X = np.concatenate(cols, 1); new = {}; add = []; T = []
        def cut(a, b):
            k = (min(a, b), max(a, b))
            if k not in new: t = f[a] / (f[a] - f[b]); new[k] = len(X) + len(add); add.append(X[a] + (X[b] - X[a]) * t)
            return new[k]
        for t in p.F[(n == 1) | (n == 2)]:
            q = []
            for i in range(3):
                a, b = t[i], t[(i + 1) % 3]
                if s[a]: q.append(a)
                if s[a] != s[b]: q.append(cut(a, b))
            for i in range(1, len(q) - 1): T.append([q[0], q[i], q[i + 1]])
        X = np.r_[X, np.array(add)] if add else X; F = np.concatenate([F[0], np.array(T, int).reshape(-1, 3)]); u, inv = np.unique(F, return_inverse=True); X = X[u]; o = np.r_[0, np.cumsum(w)]; C = [X[:, o[i]:o[i + 1]] for i in range(len(w))]; q = Piece(p.name, C[0], inv.reshape(-1, 3), C[1], None, p.kind, p.photo, p.scale); k = 3
        if p.W is not None: q.W = C[3]; k = 4
        q.A = {n: C[k + i][:, 0] for i, n in enumerate(p.A)}; return q
    def rim(p, depth):
        """turn the open edges in, so that cloth has a thickness"""
        N = p.normals(); e = np.sort(np.r_[p.F[:, [0, 1]], p.F[:, [1, 2]], p.F[:, [2, 0]]], 1); d = np.r_[p.F[:, [0, 1]], p.F[:, [1, 2]], p.F[:, [2, 0]]]; _, inv, c = np.unique(e, axis=0, return_inverse=True, return_counts=True); b = d[c[inv.ravel()] == 1]
        key = np.round(p.V, 6); _, w = np.unique(key, axis=0, return_inverse=True); w = w.ravel(); ends = {}
        for a, c_ in b: ends.setdefault((min(w[a], w[c_]), max(w[a], w[c_])), []).append(1)
        b = np.array([x for x in b if len(ends[(min(w[x[0]], w[x[1]]), max(w[x[0]], w[x[1]]))]) == 1])        # not the uv seam
        if not len(b): return p
        u = np.unique(b); m = {v: len(p.V) + i for i, v in enumerate(u)}; V2 = p.V[u] - N[u] * depth; F = [];
        for a, c_ in b: F += [[c_, a, m[a]], [c_, m[a], m[c_]]]
        p.V = np.r_[p.V, V2]; p.uv = np.r_[p.uv, p.uv[u]]; p.W = None if p.W is None else np.r_[p.W, p.W[u]]; p.A = {k: np.r_[v, v[u]] for k, v in p.A.items()}; p.F = np.r_[p.F, np.array(F)]; return p


def lower(p, shape, step, f=None, rim=0.):
    """the game's coarser grid of a dense piece; the dense one is kept as p.hi and gives the normal map. f > 0 is kept"""
    n, m = shape; ri = np.unique(np.r_[np.arange(0, n, step[0]), n - 1]); ci = np.unique(np.r_[np.arange(0, m, step[1]), m - 1]); I = (ri[:, None] * m + ci[None]).ravel(); G = quads(len(ri), len(ci)); a = p.V[p.F[0]]; q0 = quads(n, m)[0]; same = set(p.F[0][:2].tolist()) == set(q0[:2].tolist()) and list(p.F[0]) == list(q0)
    q = Piece(p.name, p.V[I], G if same else G[:, ::-1], p.uv[I], None if p.W is None else p.W[I], p.kind, p.photo, p.scale, **{k: v[I] for k, v in p.A.items()}); h = p
    if f is not None: h = p.clip(f); q = q.clip(np.asarray(f)[I])
    if rim: h.rim(rim); q.rim(rim)
    q.hi = (h.V, h.F); return q
