"""Mesh builder for the Hotel de Ville. Plain numpy, no Blender.
Building frame: u to the right as seen from the square (south), y up, v out towards the square (west); origin at the middle of the west front, on the ground.
A Frame lays a wall in it: x along the wall to the right, y up, z out of the wall."""
import math, json, struct
import numpy as np
A = lambda *p: np.array(p, float)

class Frame:
    def __init__(s, u=0, v=0, n=(0, 1), y=0):
        s.o = A(u, y, v); l = math.hypot(*n); s.n = A(n[0] / l, 0, n[1] / l); s.t = A(s.n[2], 0, -s.n[0])
    def p(s, q): q = np.asarray(q, float); return s.o + q[..., 0:1] * s.t + q[..., 1:2] * A(0, 1, 0) + q[..., 2:3] * s.n
    def d(s, q): q = np.asarray(q, float); return q[..., 0:1] * s.t + q[..., 1:2] * A(0, 1, 0) + q[..., 2:3] * s.n
    def at(s, x, z=0, y=0): f = Frame(); f.o = s.p(A(x, y, z)); f.n, f.t = s.n, s.t; return f
    def side(s, x, z, right=True):
        """the return wall of this one: facing right (+x) or left"""
        f = Frame(); f.o = s.p(A(x, 0, z)); f.n = s.t * (1 if right else -1); f.t = -s.n * (1 if right else -1); return f

class Mesh:
    def __init__(s, q=1): s.q = q; s.b = {}; s.inst = {}; s.F = Frame(); s.tint = {}; s.rs = np.random.RandomState(7); s.coarse = 1
    def seg(s, n, lo=3): return max(lo, int(round(n * ((1 if s.coarse == 1 else .7) if s.q else .25))))
    # ---- raw
    def add(s, mat, P, N, UV, I, tint=(1, 1, 1), room=None, world=False, a=1.):
        P = np.asarray(P, float).reshape(-1, 3); N = np.asarray(N, float).reshape(-1, 3); n = len(P)
        if not world: P, N = s.F.p(P), s.F.d(N)
        c = np.empty((n, 4)); c[:, :3] = tint; c[:, 3] = a
        s.b.setdefault(mat, []).append((P, N, np.asarray(UV, float).reshape(-1, 2), c, np.asarray(I, int).reshape(-1, 3), np.tile(room, (n, 1)) if room is not None else None))
    def quads(s, mat, Q, uv=None, tint=(1, 1, 1), N=None, a=1.):
        """Q: k x 4 x 3 local corners, counter-clockwise from outside"""
        Q = np.asarray(Q, float).reshape(-1, 4, 3); k = len(Q)
        if not k: return
        if N is None:
            n = np.cross(Q[:, 2] - Q[:, 0], Q[:, 3] - Q[:, 1]); l = np.linalg.norm(n, axis=1); ok = l > 1e-9; Q, n, k = Q[ok], n[ok] / l[ok, None], int(ok.sum()); N = np.repeat(n[:, None], 4, 1)
            if uv is not None: uv = np.asarray(uv).reshape(-1, 4, 2)[ok]
        N = np.asarray(N, float).reshape(-1, 4, 3)
        if uv is None: uv = s.boxuv(Q, N)
        i = np.arange(k)[:, None] * 4; s.add(mat, Q, N, uv, np.concatenate([i + [[0, 1, 2]], i + [[0, 2, 3]]]), tint, a=a)
    @staticmethod
    def boxuv(Q, N):
        m = np.argmax(np.abs(N[:, 0]), axis=1); uv = np.empty(Q.shape[:2] + (2,)); uv[...] = Q[..., [0, 1]]
        uv[m == 0] = Q[m == 0][..., [2, 1]]; uv[m == 1] = Q[m == 1][..., [0, 2]]; return uv
    # ---- shapes
    def box(s, x0, x1, y0, y1, z0, z1, mat='limestone', tint=(1, 1, 1), skip='b', step=9):
        """skip: faces left out: l r d u b(ack) f(ront)"""
        if not s.q and mat.startswith('limestone') and sorted((x1 - x0, y1 - y0, z1 - z0))[1] < .72 and max(x1 - x0, y1 - y0, z1 - z0) < 5: return       # too small to see from 340 m
        c = lambda x, y, z: (x, y, z); Q = []
        if 'f' not in skip: Q.append([c(x0, y0, z1), c(x1, y0, z1), c(x1, y1, z1), c(x0, y1, z1)])
        if 'b' not in skip: Q.append([c(x1, y0, z0), c(x0, y0, z0), c(x0, y1, z0), c(x1, y1, z0)])
        if 'l' not in skip: Q.append([c(x0, y0, z0), c(x0, y0, z1), c(x0, y1, z1), c(x0, y1, z0)])
        if 'r' not in skip: Q.append([c(x1, y0, z1), c(x1, y0, z0), c(x1, y1, z0), c(x1, y1, z1)])
        if 'u' not in skip: Q.append([c(x0, y1, z1), c(x1, y1, z1), c(x1, y1, z0), c(x0, y1, z0)])
        if 'd' not in skip: Q.append([c(x0, y0, z0), c(x1, y0, z0), c(x1, y0, z1), c(x0, y0, z1)])
        s.quads(mat, Q, tint=tint)
    def panel(s, x0, x1, y0, y1, z, d=.05, w=.09, mat='limestone', tint=(1, 1, 1)):
        """a sunk field: four sloping sides and the floor"""
        a = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]; b = [(x0 + w, y0 + w), (x1 - w, y0 + w), (x1 - w, y1 - w), (x0 + w, y1 - w)]
        s.quads(mat, [[(*a[i], z), (*a[(i + 1) % 4], z), (*b[(i + 1) % 4], z - d), (*b[i], z - d)] for i in range(4)] + [[(*p, z - d) for p in b]], tint=tint)
    def cuts(s, a, b, marks, step):
        step = 99 if not s.q else step * s.coarse
        c = sorted({round(a, 4), round(b, 4), *[round(m, 4) for m in marks if a < m < b]}); o = [c[0]]
        for p, q in zip(c, c[1:]): k = max(1, math.ceil((q - p) / step - 1e-6)); o += [p + (q - p) * i / k for i in range(1, k + 1)]
        return o
    def wall(s, x0, x1, y0, y1, z=0, holes=(), mat='limestoneAshlar', tint=(1, 1, 1), step=1.3, marksy=()):
        """holes: dicts x (middle), w, y0, y1 (top; for an arch the crown), arch, d (depth of the reveal), rmat"""
        if not s.q: holes = [h for h in holes if h['w'] > 2.8 or (mat == 'zinc' and h.get('rmat'))]
        H = [dict(h) for h in holes]; mx, my = [], list(marksy)
        for h in H:
            h['a'], h['b'] = h['x'] - h['w'] / 2, h['x'] + h['w'] / 2; h['s'] = h['y1'] - h['w'] / 2 * h.get('flat', 1) if h.get('arch') else h['y1']; mx += [h['a'], h['b']]; my += [h['y0'], h['s'], h['y1']]
        X, Y = s.cuts(x0, x1, mx, step), s.cuts(y0, y1, my, step); Q = []
        for i in range(len(X) - 1):
            for j in range(len(Y) - 1):
                cx, cy = (X[i] + X[i + 1]) / 2, (Y[j] + Y[j + 1]) / 2
                if any(h['a'] < cx < h['b'] and h['y0'] < cy < h['y1'] for h in H): continue
                Q.append([(X[i], Y[j], z), (X[i + 1], Y[j], z), (X[i + 1], Y[j + 1], z), (X[i], Y[j + 1], z)])
        for h in H:
            d, a, b, y0_, sp, t = h.get('d', .4), h['a'], h['b'], h['y0'], h['s'], h['y1']; R = [[(a, y0_, z), (a, y0_, z - d), (a, sp, z - d), (a, sp, z)], [(b, y0_, z - d), (b, y0_, z), (b, sp, z), (b, sp, z - d)]]
            if not h.get('nosill'): R.append([(a, y0_, z), (b, y0_, z), (b, y0_, z - d), (a, y0_, z - d)])
            if h.get('arch'):
                c = s.arc(h); 
                for p, q in zip(c, c[1:]): Q.append([(p[0], p[1], z), (p[0], t, z), (q[0], t, z), (q[0], q[1], z)] if p[0] > q[0] else [(p[0], p[1], z), (q[0], q[1], z), (q[0], t, z), (p[0], t, z)])
                n = np.array([[(-(p[0] - h['x']), -(p[1] - sp) / h.get('flat', 1) ** 2, 0)] for p in c], float).reshape(-1, 3); n /= np.linalg.norm(n, axis=1)[:, None]
                qq = [[(q[0], q[1], z), (p[0], p[1], z), (p[0], p[1], z - d), (q[0], q[1], z - d)] for p, q in zip(c, c[1:])]; L = np.concatenate([[0], np.cumsum([math.dist(p, q) for p, q in zip(c, c[1:])])])
                s.quads(h.get('rmat', 'limestone'), qq, N=[[n[i + 1], n[i], n[i], n[i + 1]] for i in range(len(c) - 1)], uv=[[(L[i + 1], 0), (L[i], 0), (L[i], d), (L[i + 1], d)] for i in range(len(c) - 1)], tint=tint)
            else: R.append([(b, t, z), (a, t, z), (a, t, z - d), (b, t, z - d)])
            s.quads(h.get('rmat', 'limestone'), R, tint=tint)
        s.quads(mat, Q, tint=tint)
    def arc(s, h, grow=0, n=None):
        """points of an arch from left to right"""
        r = h['w'] / 2 + grow; f = h.get('flat', 1); sp = h['y1'] - h['w'] / 2 * f; n = n or s.seg(16, 5)
        return [(h['x'] - r * math.cos(math.pi * i / n), sp + r * f * math.sin(math.pi * i / n) if 0 < i < n else sp) for i in range(n + 1)]
    @staticmethod
    def pnorm(pr, deg=38):
        """profile (out, up) -> segments with a normal at each end; soft where the bend is small"""
        P = np.asarray(pr, float); d = P[1:] - P[:-1]; l = np.linalg.norm(d, axis=1); n = np.stack([d[:, 1], -d[:, 0]], 1) / np.maximum(l, 1e-9)[:, None]; o = []
        for i in range(len(d)):
            a = n[i] + n[i - 1] if i and n[i] @ n[i - 1] > math.cos(math.radians(deg)) else n[i]; b = n[i] + n[i + 1] if i + 1 < len(d) and n[i] @ n[i + 1] > math.cos(math.radians(deg)) else n[i]
            o.append((P[i], P[i + 1], a / np.linalg.norm(a), b / np.linalg.norm(b)))
        return o
    def run(s, path, prof, mat='limestone', tint=(1, 1, 1), y=0, closed=False, step=None, caps=True):
        """a moulding: profile (out, up), from below upwards, swept along a line of local (x, z), walked to the right as seen from outside; mitred"""
        step = step or 1.6 * s.coarse; P = [np.array(p, float) for p in path]; n = len(P)
        if not s.q and len(prof) > 5: prof = [prof[0], max(prof, key=lambda p: p[0]), prof[-1]]
        S = s.pnorm(prof); D = []
        for i in range(n):
            a = P[i] - P[i - 1] if (i or closed) else None; b = P[(i + 1) % n] - P[i] if (i < n - 1 or closed) else None
            a = b if a is None else a; b = a if b is None else b; a = a / np.linalg.norm(a); b = b / np.linalg.norm(b); na, nb = np.array([-a[1], a[0]]), np.array([-b[1], b[0]]); m = na + nb
            m = na if np.linalg.norm(m) < 1e-6 else m / np.linalg.norm(m); D.append(m / max(.25, m @ na))
        for i in range(n if closed else n - 1):
            j = (i + 1) % n; e = P[j] - P[i]; L = np.linalg.norm(e); e = e / L; nn = np.array([-e[1], e[0]]); k = max(1, math.ceil(L / step)) if s.q else 1; run = 0
            for p, q, n0, n1 in S:
                w = math.dist(p, q); Q, NN, U = [], [], []; al, ar = np.dot(D[i], e), np.dot(D[j], e)
                for c in range(k):
                    f0, f1 = c / k, (c + 1) / k; pt = lambda f, o: P[i] + e * ((1 - f) * (al * o) + f * (L + ar * o)) + nn * o
                    c0, c1, c2, c3 = pt(f0, p[0]), pt(f1, p[0]), pt(f1, q[0]), pt(f0, q[0]); Q.append([(c0[0], y + p[1], c0[1]), (c1[0], y + p[1], c1[1]), (c2[0], y + q[1], c2[1]), (c3[0], y + q[1], c3[1])])
                    N0, N1 = (nn[0] * n0[0], n0[1], nn[1] * n0[0]), (nn[0] * n1[0], n1[1], nn[1] * n1[0]); NN.append([N0, N0, N1, N1]); U.append([(L * f0, run), (L * f1, run), (L * f1, run + w), (L * f0, run + w)])
                s.quads(mat, Q, N=NN, uv=U, tint=tint); run += w
        if caps and not closed:
            for i, sg in ((0, 1), (n - 1, -1)):
                e = (P[1] - P[0]) if i == 0 else (P[-1] - P[-2]); e = e / np.linalg.norm(e); nn = np.array([-e[1], e[0]]); f = [(P[i][0] + nn[0] * o, y + h, P[i][1] + nn[1] * o) for o, h in prof]; g = [(P[i][0], y + h, P[i][1]) for o, h in prof]
                s.quads(mat, [([f[k], f[k + 1], g[k + 1], g[k]] if sg > 0 else [f[k + 1], f[k], g[k], g[k + 1]]) for k in range(len(prof) - 1)], tint=tint)
    def archrun(s, h, prof, z=0, mat='limestone', tint=(1, 1, 1), legs=0):
        """archivolt round an arch: profile (inwards to outwards across, out of the wall)"""
        n = s.seg(18, 6); f = h.get('flat', 1); sp = h['y1'] - h['w'] / 2 * f; r = h['w'] / 2; S = s.pnorm([(b, a) for a, b in prof]); 
        A_ = [(math.pi * i / n, 0) for i in range(n + 1)]
        for p, q, n0, n1 in S:
            Q, NN, U = [], [], []; pt = lambda t, o, dy: (h['x'] - (r + o[1]) * math.cos(t), sp + (r + o[1]) * f * math.sin(t) + dy, z + o[0]); nr = lambda t, m: (-math.cos(t) * m[1], math.sin(t) * m[1], m[0])
            for i in range(n):
                t0, t1 = math.pi * i / n, math.pi * (i + 1) / n; Q.append([pt(t0, p, 0), pt(t1, p, 0), pt(t1, q, 0), pt(t0, q, 0)]); NN.append([nr(t0, n0), nr(t1, n0), nr(t1, n1), nr(t0, n1)]); U.append([(r * t0, p[1]), (r * t1, p[1]), (r * t1, q[1]), (r * t0, q[1])])
            if legs:
                for t in (0, math.pi):
                    c = [pt(t, p, -legs), pt(t, p, 0), pt(t, q, 0), pt(t, q, -legs)]; m = [nr(t, n0), nr(t, n0), nr(t, n1), nr(t, n1)]
                    if t: c, m = c[::-1], m[::-1]
                    Q.append(c); NN.append(m); U.append([(a[1], a[0]) for a in c])
            s.quads(mat, Q, N=NN, uv=U, tint=tint)
    def frame(s, h, w=.2, d=.08, z=0, mat='limestone', tint=(1, 1, 1), sill=False, ears=0):
        """moulded surround of a square opening"""
        a, b, y0, y1 = h['x'] - h['w'] / 2, h['x'] + h['w'] / 2, h['y0'], h['y1']; pr = [(0, 0), (.02, d * .55), (w * .45, d * .55), (w * .5, d), (w * .95, d), (w, 0)]
        if not s.q: pr = [(0, d), (w, d), (w, 0)]
        for (o0, z0), (o1, z1) in zip(pr, pr[1:]):
            q = lambda o, zz: [(a - o, y0 - (o if sill else 0), z + zz), (a - o, y1 + o, z + zz), (b + o, y1 + o, z + zz), (b + o, y0 - (o if sill else 0), z + zz)]; i, o = q(o0, z0), q(o1, z1)
            Q = [[i[k], i[k + 1], o[k + 1], o[k]] for k in range(3)] + ([[i[3], i[0], o[0], o[3]]] if sill else []); s.quads(mat, Q, tint=tint)
    def lathe(s, prof, x=0, z=0, y=0, n=16, mat='limestone', tint=(1, 1, 1), a0=0, a1=math.tau, sx=1, sz=1, deg=38, rfn=None):
        """(r, y) from below; a0, a1: angle from +x through +z (front = pi/2)"""
        n = s.seg(n, 6); T = np.linspace(a0, a1, n + 1); S = s.pnorm(prof, deg); run = 0
        for p, q, n0, n1 in S:
            Q, NN, U = [], [], []; w = math.dist(p, q)
            for i in range(n):
                t0, t1 = T[i], T[i + 1]; g = lambda t, r, h: (x + math.cos(t) * r * sx, y + h, z + math.sin(t) * r * sz); m = lambda t, k: (math.cos(t) * k[0], k[1], math.sin(t) * k[0]); R = max(p[0], q[0])
                Q.append([g(t1, *p), g(t0, *p), g(t0, *q), g(t1, *q)]); NN.append([m(t1, n0), m(t0, n0), m(t0, n1), m(t1, n1)]); U.append([(-R * t1, run), (-R * t0, run), (-R * t0, run + w), (-R * t1, run + w)])
            s.quads(mat, Q, N=NN, uv=U, tint=tint); run += w
    def vrun(s, line, y0, y1, k0=1, k1=1, c=(0, 0), mat='limestone', tint=(1, 1, 1), smooth=False, step=2.4):
        """an upright strip: line of (x, z) walked to the right as seen from outside, from y0 to y1; k scales it about c at the foot and the top"""
        P = np.array(line, float) - c; m = max(1, math.ceil((y1 - y0) / step)) if s.q else 1; L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); Q, U = [], []
        for j in range(m):
            a, b = j / m, (j + 1) / m; pa, pb = P * (k0 + (k1 - k0) * a) + c, P * (k0 + (k1 - k0) * b) + c; ya, yb = y0 + (y1 - y0) * a, y0 + (y1 - y0) * b
            for i in range(len(P) - 1): Q.append([(pa[i][0], ya, pa[i][1]), (pa[i + 1][0], ya, pa[i + 1][1]), (pb[i + 1][0], yb, pb[i + 1][1]), (pb[i][0], yb, pb[i][1])]); U.append([(L[i], ya), (L[i + 1], ya), (L[i + 1], yb), (L[i], yb)])
        s.quads(mat, Q, uv=U, tint=tint)
    def slope(s, a, b, c, d, mat='slate', tint=(1, 1, 1), step=3):
        """a roof plane in the building frame (u, y, v): a, b along the eave to the right as seen from outside, c, d the top"""
        a, b, c, d = [np.array(p, float) for p in (a, b, c, d)]; e = (b - a) / np.linalg.norm(b - a); n = np.cross(b - a, d - a) + np.cross(c - b, a - b) * -1; n = np.cross(c - a, d - b); n /= np.linalg.norm(n); up = np.cross(n, e)
        nx, ny = (max(1, math.ceil(np.linalg.norm(b - a) / step)), max(1, math.ceil(np.linalg.norm(d - a) / step))) if s.q else (1, 1); P = lambda i, j: (a + (b - a) * i / nx) * (1 - j / ny) + (d + (c - d) * i / nx) * j / ny
        Q = np.array([[P(i, j), P(i + 1, j), P(i + 1, j + 1), P(i, j + 1)] for i in range(nx) for j in range(ny)]); uv = np.stack([(Q - a) @ e, (Q - a) @ up], -1); k = len(Q); i = np.arange(k)[:, None] * 4
        s.add(mat, Q, np.tile(n, (k * 4, 1)), uv, np.concatenate([i + [[0, 1, 2]], i + [[0, 2, 3]]]), tint, world=True)
    def sweep(s, pts, r, n=6, mat='iron', tint=(1, 1, 1)):
        """a round bar through local points"""
        P = [np.array(p, float) for p in pts]; R = r if isinstance(r, (list, tuple)) else [r] * len(P); n = s.seg(n, 3); rings = []
        for i, p in enumerate(P):
            t = P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]; t /= np.linalg.norm(t); a = np.cross(t, (0, 1, 0) if abs(t[1]) < .9 else (0, 0, 1)); a /= np.linalg.norm(a); b = np.cross(t, a); rings.append([(p + (a * math.cos(k * math.tau / n) + b * math.sin(k * math.tau / n)) * R[i], a * math.cos(k * math.tau / n) + b * math.sin(k * math.tau / n)) for k in range(n)])
        Q, N = [], []
        for A_, B_ in zip(rings, rings[1:]):
            for k in range(n): l = (k + 1) % n; c = [A_[k], A_[l], B_[l], B_[k]]; Q.append([x[0] for x in c]); N.append([x[1] for x in c])
        q = np.array(Q); s.quads(mat, Q, N=N, uv=np.stack([q[..., 0] + q[..., 2] * .7, q[..., 1]], -1), tint=tint)       # by place, so that neighbours share their points
    # ---- instances
    def put(s, name, x, y, z, k=1, turn=0, tilt=0):
        """a repeated part at a local place; its own front looks along z. k: one number or three"""
        k = (k,) * 3 if np.isscalar(k) else k; c, w = math.cos(turn), math.sin(turn); ct, st = math.cos(tilt), math.sin(tilt); R = np.array([[c, 0, w], [0, 1, 0], [-w, 0, c]]) @ np.array([[ct, -st, 0], [st, ct, 0], [0, 0, 1]]); B = np.stack([s.F.t, A(0, 1, 0), s.F.n], 1); M = np.eye(4); M[:3, :3] = B @ R @ np.diag(k); M[:3, 3] = s.F.p(A(x, y, z)); s.inst.setdefault(name, []).append(M)
    # ---- out
    def merged(s):
        o = {}
        for m, l in s.b.items():
            k = 0; I = []
            for p in l: I.append(p[4] + k); k += len(p[0])
            o[m] = dict(P=np.concatenate([p[0] for p in l]), N=np.concatenate([p[1] for p in l]), UV=np.concatenate([p[2] for p in l]), C=np.concatenate([p[3] for p in l]), I=np.concatenate(I), R=np.concatenate([p[5] for p in l]) if l[0][5] is not None else None)
        return o

TURN = np.diag([-1., 1., -1., 1.])      # building frame -> model: front looks to -Z
def write_glb(path, nodes):
    """nodes: list of dict(name, parts={mat: dict(P,N,UV,C,I,R)}, at=[4x4...] or None)"""
    g = dict(asset=dict(version='2.0', generator='tools/assets/hdv'), scene=0, scenes=[dict(nodes=[])], nodes=[], meshes=[], materials=[], accessors=[], bufferViews=[], buffers=[]); B = []; size = 0; mats = {}
    def acc(a, ct, ty, mm=False, tgt=34962):
        nonlocal size
        a = np.ascontiguousarray(a); b = a.tobytes(); b += b'\0' * (-len(b) % 4); g['bufferViews'].append(dict(buffer=0, byteOffset=size, byteLength=len(b), target=tgt)); B.append(b); size += len(b); d = dict(bufferView=len(g['bufferViews']) - 1, componentType=ct, count=len(a) if ty != 'SCALAR' else a.size, type=ty)
        if mm: d['min'] = [float(x) for x in a.min(0)]; d['max'] = [float(x) for x in a.max(0)]
        g['accessors'].append(d); return len(g['accessors']) - 1
    for nd in nodes:
        pr = []
        for m, p in nd['parts'].items():
            if m not in mats: mats[m] = len(mats); g['materials'].append(dict(name=m))
            flip = np.array([-1, 1, -1], 'f4') if nd.get('at') is None else np.array([1, 1, 1], 'f4')
            at = dict(POSITION=acc((p['P'] * flip).astype('f4'), 5126, 'VEC3', True), NORMAL=acc((p['N'] * flip).astype('f4'), 5126, 'VEC3'), TEXCOORD_0=acc(p['UV'].astype('f4'), 5126, 'VEC2'), COLOR_0=acc(np.clip(p['C'], 0, 1).astype('f4'), 5126, 'VEC4'))
            if p.get('R') is not None: at['_ROOM'] = acc(p['R'].astype('f4'), 5126, 'VEC4')
            pr.append(dict(attributes=at, indices=acc(p['I'].astype('u4').ravel(), 5125, 'SCALAR', tgt=34963), material=mats[m]))
        g['meshes'].append(dict(name=nd['name'], primitives=pr)); n = dict(name=nd['name'], mesh=len(g['meshes']) - 1)
        if nd.get('at') is not None: n['extras'] = dict(at=[round(float(x), 4) for M in nd['at'] for x in (TURN @ M)[:3].T.ravel()])       # 12 numbers a place: the three axes and the position
        g['scenes'][0]['nodes'].append(len(g['nodes'])); g['nodes'].append(n)
    g['buffers'] = [dict(byteLength=size)]; js = json.dumps(g, separators=(',', ':')).encode(); js += b' ' * (-len(js) % 4); body = b''.join(B)
    open(path, 'wb').write(struct.pack('<III', 0x46546C67, 2, 28 + len(js) + len(body)) + struct.pack('<II', len(js), 0x4E4F534A) + js + struct.pack('<II', len(body), 0x004E4942) + body)
