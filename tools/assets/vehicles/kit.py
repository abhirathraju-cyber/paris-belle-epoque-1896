"""Modelling kit shared by bike, horse harness and vehicles. Runs inside Blender's Python (numpy + mathutils).

Everything is authored in the game's own axes (glTF: +X right, +Y up, front -Z, metres).
A Geo collects parts; a Scene holds nodes, works out normals, occlusion and dirt, writes a plain GLB,
and can draw itself with Cycles for judging. tools/pack-glb.mjs then compresses the GLB.
"""
import re, json, math, os, struct, subprocess, sys
import numpy as np

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'))
NODE = os.path.expanduser('node')
A = lambda *a: np.array(a, float)
X, Y, Z = A(1, 0, 0), A(0, 1, 0), A(0, 0, 1)
PI2 = 2 * math.pi

def unit(v):
    v = np.asarray(v, float); return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)
def smooth(a, b, x):
    t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def srgb(h):
    """'#rrggbb' -> linear rgb"""
    h = h.lstrip('#'); c = np.array([int(h[i:i+2], 16) / 255 for i in (0, 2, 4)]); return np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)
def rot(axis, a):
    x, y, z = unit(axis); c, s = math.cos(a), math.sin(a); C = 1 - c
    return np.array([[c+x*x*C, x*y*C-z*s, x*z*C+y*s], [y*x*C+z*s, c+y*y*C, y*z*C-x*s], [z*x*C-y*s, z*y*C+x*s, c+z*z*C]])
def frame(z, up=Y):
    """3x3 with columns x, y, z; z along the given vector"""
    z = unit(z); x = np.cross(up, z)
    if np.linalg.norm(x) < 1e-5: x = np.cross(X, z)
    x = unit(x); return np.stack([x, np.cross(z, x), z], 1)

# ---------------------------------------------------------------- noise
def _h(ix, iy, iz, s):
    n = (ix * 374761393 + iy * 668265263 + iz * 2147483647 + s * 1274126177) & 0xffffffff
    n = ((n ^ (n >> 13)) * 1274126177) & 0xffffffff; n = ((n ^ (n >> 16)) * 2246822519) & 0xffffffff
    return ((n ^ (n >> 15)) & 0xffff) / 65535.
def noise(p, f=1., seed=0):
    p = np.asarray(p, float) * f + 91.7; i = np.floor(p).astype(np.int64); t = p - i; t = t * t * (3 - 2 * t); r = 0
    for a in (0, 1):
        for b in (0, 1):
            for c in (0, 1):
                r = r + _h(i[:, 0]+a, i[:, 1]+b, i[:, 2]+c, seed) * (t[:, 0] if a else 1-t[:, 0]) * (t[:, 1] if b else 1-t[:, 1]) * (t[:, 2] if c else 1-t[:, 2])
    return r
def fbm(p, f=1., o=4, seed=0):
    r = 0; w = 0; a = 1.
    for k in range(o): r = r + a * noise(p, f, seed + k); w += a; a *= .5; f *= 2.03
    return r / w

# ---------------------------------------------------------------- curves
def spline(P, n, closed=False):
    """Catmull-Rom through P (centripetal enough for our shapes), n points evenly spaced by length"""
    P = np.asarray(P, float); m = len(P)
    Q = np.concatenate([P[-1:], P, P[:2]]) if closed else np.concatenate([2*P[:1]-P[1:2], P, 2*P[-1:]-P[-2:-1]])
    segs = m if closed else m - 1; out = []
    for i in range(segs):
        a, b, c, d = Q[i:i+4]; t = np.linspace(0, 1, 24, endpoint=False)[:, None]
        out.append(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    out.append((P[:1] if closed else P[-1:])); out = np.concatenate(out)
    return resample(out, n, closed)
def resample(P, n, closed=False):
    P = np.asarray(P, float); L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
    s = np.linspace(0, L[-1], n, endpoint=not closed); return np.stack([np.interp(s, L, P[:, k]) for k in range(P.shape[1])], 1)
def arc(c, r, a0, a1, n, ax=X, ay=Y):
    t = np.linspace(a0, a1, n)[:, None]; return np.asarray(c, float) + r*np.cos(t)*np.asarray(ax, float) + r*np.sin(t)*np.asarray(ay, float)
def circle(n, r=1., ry=None):
    t = np.arange(n)*PI2/n; return np.stack([r*np.cos(t), (r if ry is None else ry)*np.sin(t)], 1)
def rrect(w, h, r, k=1):
    """rounded rectangle section, counter-clockwise; k=1 gives a chamfer"""
    r = min(r, w/2*.999, h/2*.999); o = []
    for cx, cy, a in ((w/2-r, h/2-r, 0), (-w/2+r, h/2-r, 90), (-w/2+r, -h/2+r, 180), (w/2-r, -h/2+r, 270)):
        for i in range(k+1): t = math.radians(a + 90*i/k); o.append((cx+r*math.cos(t), cy+r*math.sin(t)))
    return np.array(o)
def frames(P, normal=None, closed=False):
    P = np.asarray(P, float); m = len(P)
    T = unit(np.roll(P, -1, 0)-np.roll(P, 1, 0)) if closed else unit(np.gradient(P, axis=0))
    if normal is not None:
        N = np.asarray(normal, float); N = np.tile(N, (m, 1)) if N.ndim == 1 else N
        return T, unit(N - (N*T).sum(1)[:, None]*T)
    n = np.cross(T[0], X if abs(T[0][0]) < .8 else Y); n = unit(n); N = [n]
    for i in range(1, m): n = n - T[i]*(n @ T[i]); n = unit(n); N.append(n)
    N = np.array(N)
    if closed:                                                  # spread the twist left over at the join
        e = math.atan2(np.dot(np.cross(N[-1]-T[0]*(N[-1] @ T[0]), N[0]), T[0]), np.dot(N[-1], N[0]))
        N = np.array([rot(T[i], e*i/m) @ N[i] for i in range(m)])
    return T, N
def offset2(P, d):
    """inset a closed counter-clockwise outline by d"""
    P = np.asarray(P, float); a = unit(P-np.roll(P, 1, 0)); b = unit(np.roll(P, -1, 0)-P)
    na = np.stack([-a[:, 1], a[:, 0]], 1); nb = np.stack([-b[:, 1], b[:, 0]], 1); m = unit(na+nb); k = np.clip((m*na).sum(1), .35, 1)
    return P + m*(d/k)[:, None]

# ---------------------------------------------------------------- geometry
class Geo:
    def __init__(s): s.parts = []; s.stack = [(np.eye(3), np.zeros(3))]
    def push(s, R=None, t=(0, 0, 0)):
        R0, t0 = s.stack[-1]; R = np.eye(3) if R is None else R; s.stack.append((R0 @ R, R0 @ np.asarray(t, float) + t0))
    def pop(s): s.stack.pop()
    def add(s, V, F, UV, mat, col=(1, 1, 1), ang=40, uvs=1., grime=1.):
        """F: polygons of vertex indices, UV: matching lists of (u, v) in metres"""
        V = np.asarray(V, float); T = []; U = []
        for f, u in zip(F, UV):
            for a in range(1, len(f)-1): T.append((f[0], f[a], f[a+1])); U.append((u[0], u[a], u[a+1]))
        return s.tri(V, np.array(T, int).reshape(-1, 3), np.array(U, float).reshape(-1, 3, 2)*uvs, mat, col, ang, grime)
    def tri(s, V, T, U, mat, col=(1, 1, 1), ang=40, grime=1.):
        R, t = s.stack[-1]; V = np.asarray(V, float) @ R.T + t
        if np.linalg.det(R) < 0: T = T[:, ::-1]; U = U[:, ::-1]
        a, b, c = V[T[:, 0]], V[T[:, 1]], V[T[:, 2]]; ok = np.linalg.norm(np.cross(b-a, c-a), axis=1) > 1e-12
        col = np.asarray(col, float); col = np.tile(col, (len(V), 1)) if col.ndim == 1 else col
        g = np.full(len(V), float(grime)) if np.ndim(grime) == 0 else np.asarray(grime, float)
        p = dict(V=V, T=T[ok], U=U[ok], C=col[:, :3].copy(), G=g, mat=mat, ang=ang); s.parts.append(p); return p
    def grid(s, P, mat, col=(1, 1, 1), wrap=False, ang=40, flip=False, uv=None, grime=1.):
        """P[i][j]: surface; normal is d/dj x d/di"""
        P = np.asarray(P, float); m, n = P.shape[:2]; V = P.reshape(-1, 3); J = n if wrap else n-1
        if uv is None:
            du = np.linalg.norm(np.diff(np.concatenate([P, P[:, :1]], 1) if wrap else P, axis=1), axis=2)
            u = np.concatenate([np.zeros((m, 1)), np.cumsum(du, 1)], 1); u = np.tile(u[np.argmax(u[:, -1])], (m, 1))
            dv = np.linalg.norm(np.diff(P, axis=0), axis=2).mean(1); v = np.concatenate([[0], np.cumsum(dv)]); uv = np.stack([u, np.tile(v[:, None], (1, u.shape[1]))], 2)
        i, j = np.meshgrid(np.arange(m-1), np.arange(J), indexing='ij'); i = i.ravel(); j = j.ravel(); k = (j+1) % n
        q = [i*n+j, i*n+k, (i+1)*n+k, (i+1)*n+j]; w = [uv[i, j], uv[i, j+1], uv[i+1, j+1], uv[i+1, j]]
        T = np.concatenate([np.stack([q[0], q[1], q[2]], 1), np.stack([q[0], q[2], q[3]], 1)]); U = np.concatenate([np.stack([w[0], w[1], w[2]], 1), np.stack([w[0], w[2], w[3]], 1)])
        if flip: T = T[:, ::-1]; U = U[:, ::-1]
        return s.tri(V, T, U, mat, col, ang, grime)
    def sweep(s, sec, P, mat, col=(1, 1, 1), normal=None, scale=None, closed=False, cap=0., ang=40, grime=1., ends=True):
        """section (k,2) counter-clockwise in (normal, binormal), swept along P. cap: chamfer at the ends in metres"""
        P = np.asarray(P, float); T, N = frames(P, normal, closed); sec = np.asarray(sec, float); m = len(P)
        sc = np.ones((m, 2)) if scale is None else np.asarray(scale, float); sc = np.stack([sc, sc], 1) if sc.ndim == 1 else sc
        if cap and not closed:
            r = np.abs(sec).max(0); e = np.maximum(1-cap/np.maximum(r, 1e-9), .05)
            P = np.concatenate([P[:1]-T[:1]*0, P[:1]+T[:1]*cap, P[1:-1], P[-1:]-T[-1:]*cap, P[-1:]]); N = np.concatenate([N[:1], N, N[-1:]]); T = np.concatenate([T[:1], T, T[-1:]])
            sc = np.concatenate([sc[:1]*e, sc, sc[-1:]*e]); m += 2
        B = np.cross(T, N); R = P[:, None]+N[:, None]*(sec[None, :, 0]*sc[:, :1])[..., None]+B[:, None]*(sec[None, :, 1]*sc[:, 1:])[..., None]
        if closed: R = np.concatenate([R, R[:1]])
        if np.ndim(col) == 2 and len(col) == m and len(col) != R.shape[0]*R.shape[1]: col = np.repeat(np.asarray(col), len(sec), 0)
        p = s.grid(R, mat, col, True, ang, grime=grime)
        if closed or not ends: return p
        for q, d in ((R[0], -1), (R[-1], 1)): s.poly(q[::d], mat, col if np.ndim(col) == 1 else (1, 1, 1), ang, grime if np.ndim(grime) == 0 else 1.)
        return s.weld(3)
    def weld(s, k):
        """join the last k parts into one smoothing part"""
        ps = s.parts[-k:]; del s.parts[-k:]; o = 0; T = []
        for p in ps: T.append(p['T']+o); o += len(p['V'])
        s.parts.append(dict(V=np.concatenate([p['V'] for p in ps]), T=np.concatenate(T), U=np.concatenate([p['U'] for p in ps]), C=np.concatenate([p['C'] for p in ps]), G=np.concatenate([p['G'] for p in ps]), mat=ps[0]['mat'], ang=ps[0]['ang']))
        return s.parts[-1]
    def poly(s, P, mat, col=(1, 1, 1), ang=40, grime=1.):
        """flat convex or mildly concave polygon, counter-clockwise seen from outside"""
        P = np.asarray(P, float); n = unit(np.cross(P-np.roll(P, 1, 0), np.roll(P, -1, 0)-P).sum(0)); F = frame(n); q = (P-P.mean(0)) @ F[:, :2]
        if len(P) > 4:
            from mathutils.geometry import tessellate_polygon
            tr = [t for t in tessellate_polygon([[(a, b, 0) for a, b in q]])]
            out = []
            for a, b, c in tr:
                out.append((a, b, c) if np.cross(q[b]-q[a], q[c]-q[a]) > 0 else (a, c, b))
        else: out = [(0, i, i+1) for i in range(1, len(P)-1)]
        return s.add(P, out, [[q[i] for i in t] for t in out], mat, col, ang, 1., grime)
    def tube(s, P, r, mat, col=(1, 1, 1), n=12, closed=False, cap=None, ends=True, grime=1., ry=None):
        P = np.asarray(P, float); rr = np.broadcast_to(np.asarray(r, float), (len(P),)) if np.ndim(r) == 0 else np.asarray(r, float); rr = rr if len(rr) == len(P) else np.interp(np.linspace(0, 1, len(P)), np.linspace(0, 1, len(rr)), rr); m = float(rr.max())
        return s.sweep(circle(n, m, ry), P, mat, col, scale=rr/m, closed=closed, cap=(m*.25 if cap is None else cap) if not closed else 0, ang=max(40, 414/n), grime=grime, ends=ends)
    def rod(s, a, b, r, mat, col=(1, 1, 1), n=10, cap=None, r2=None, seg=1, ends=True, grime=1.):
        P = np.linspace(a, b, seg+1); return s.tube(P, r if r2 is None else np.linspace(r, r2, seg+1), mat, col, n, cap=cap, ends=ends, grime=grime)
    def lathe(s, prof, mat, col=(1, 1, 1), o=(0, 0, 0), axis=Y, n=24, ang=35, a0=0., a1=PI2, grime=1., up=None):
        """prof: (radius, height) pairs, going up the outside"""
        F = frame(axis, Y if up is None else up); prof = np.asarray(prof, float); full = abs(a1-a0-PI2) < 1e-6
        t = np.linspace(a0, a1, n, endpoint=False) if full else np.linspace(a0, a1, n)
        d = np.cos(t)[:, None]*F[:, 0]+np.sin(t)[:, None]*F[:, 1]
        P = np.asarray(o, float)+prof[:, None, :1]*d[None]+prof[:, None, 1:]*F[:, 2]
        return s.grid(P, mat, col, full, max(ang, 414/n if full else ang), grime=grime)
    def box(s, c, size, mat, col=(1, 1, 1), b=.003, R=None, ang=40, grime=1., taper=None):
        """chamfered box; taper (tx, tz) scales the top"""
        h = np.asarray(size, float)/2; b = min(b, h.min()*.9); V = []; idx = {}
        for sx in (-1, 1):
            for sy in (-1, 1):
                for sz in (-1, 1):
                    q = A(sx, sy, sz)
                    for ax in range(3):
                        v = q*(h-b); v[ax] = q[ax]*h[ax]; idx[(sx, sy, sz, ax)] = len(V); V.append(v)
        V = np.array(V); F = []
        for ax in range(3):
            u, w = (ax+1) % 3, (ax+2) % 3
            for sg in (-1, 1):
                f = []
                for a, e in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                    q = [0, 0, 0]; q[ax] = sg; q[u] = a; q[w] = e; f.append(idx[(*q, ax)])
                F.append(f if sg > 0 else f[::-1])
            for su in (-1, 1):                                  # edges parallel to ax
                for sw in (-1, 1):
                    def k(e, k2): q = [0, 0, 0]; q[ax] = e; q[u] = su; q[w] = sw; return idx[(*q, k2)]
                    f = [k(-1, u), k(1, u), k(1, w), k(-1, w)]
                    F.append(f if su*sw < 0 else f[::-1])
        for sx in (-1, 1):
            for sy in (-1, 1):
                for sz in (-1, 1): f = [idx[(sx, sy, sz, a)] for a in range(3)]; F.append(f if sx*sy*sz > 0 else f[::-1])
        W = V.copy()
        if taper is not None: k = (V[:, 1]/h[1]+1)/2; W[:, 0] *= 1+(taper[0]-1)*k; W[:, 2] *= 1+(taper[1]-1)*k
        UV = []
        for f in F:
            n = np.abs(np.cross(V[f[1]]-V[f[0]], V[f[2]]-V[f[0]])); ax = int(np.argmax(n)); u, w = {0: (2, 1), 1: (0, 2), 2: (0, 1)}[ax]; UV.append([(V[i][u], V[i][w]) for i in f])
        W = W if R is None else W @ np.asarray(R).T
        return s.add(W+np.asarray(c, float), F, UV, mat, col, ang, 1., grime)
    def prism(s, out, t, mat, col=(1, 1, 1), M=None, o=(0, 0, 0), b=.0015, ang=40, holes=(), grime=1.):
        """outline in the x-y plane of M, thickness t centred on z, chamfered; holes are outlines too (either direction)"""
        from mathutils.geometry import tessellate_polygon
        M = np.eye(3) if M is None else M; ccw = lambda q: np.asarray(q, float) if np.sum(np.cross(q, np.roll(q, -1, 0))) > 0 else np.asarray(q, float)[::-1]
        L = [ccw(np.asarray(out, float))]+[ccw(np.asarray(h, float))[::-1] for h in holes]; V = []; F = []; U = []; rings = []
        for q in L:
            i = offset2(q, b); base = len(V); n = len(q); acc = np.concatenate([[0], np.cumsum(np.linalg.norm(np.roll(q, -1, 0)-q, axis=1))])
            for z, r in ((-t/2, i), (-t/2+b, q), (t/2-b, q), (t/2, i)): V += [(x, y, z) for x, y in r]
            for k in range(3):
                for j in range(n): j2 = (j+1) % n; F.append((base+k*n+j, base+k*n+j2, base+k*n+n+j2, base+k*n+n+j)); h = (k*b, k*b+b); U.append([(acc[j], h[0]), (acc[j+1], h[0]), (acc[j+1], h[1]), (acc[j], h[1])])
            rings.append((base, n, i))
        flat = np.concatenate([r[2] for r in rings]); mp = np.concatenate([np.arange(r[1])+r[0] for r in rings]); nn = np.concatenate([np.full(r[1], r[1]) for r in rings])
        for t3 in tessellate_polygon([[(x, y, 0) for x, y in r[2]] for r in rings]):
            a, b_, c = t3
            if np.cross(flat[b_]-flat[a], flat[c]-flat[a]) < 0: b_, c = c, b_
            F.append([mp[k]+3*nn[k] for k in (a, b_, c)]); U.append([flat[k] for k in (a, b_, c)])
            F.append([mp[k] for k in (a, c, b_)]); U.append([flat[k] for k in (a, c, b_)])
        return s.add(np.array(V, float) @ np.asarray(M).T+np.asarray(o, float), F, U, mat, col, ang, 1., grime)
    def shell(s, P, t, mat, col=(1, 1, 1), ang=50, flip=False, grime=1., inner=None, wrap=False):
        """surface grid given thickness t (inwards) with a closed rounded rim; inner: (material, colour)"""
        P = np.asarray(P, float); m, n = P.shape[:2]
        du = (np.roll(P, -1, 1)-np.roll(P, 1, 1)) if wrap else np.gradient(P, axis=1); N = unit(np.cross(du, np.gradient(P, axis=0)))*(-1 if flip else 1)
        Q = P-N*t; k = 1
        s.grid(P, mat, col, wrap, ang, flip, grime=grime); im, ic = inner or (mat, col); s.grid(Q, im, ic, wrap, ang, not flip, grime=grime)
        def rim(a, b, na, turn):
            mid = (a+b)/2; out = unit(turn)*t*.4; R = np.stack([a, a*.75+b*.25+out*.85, mid+out, a*.25+b*.75+out*.85, b]); s.grid(R, mat, np.asarray(col).mean(0) if np.ndim(col) > 1 else col, wrap and na, ang, not flip if na else flip); k_ = 1
        rim(P[0], Q[0], True, P[0]-P[1]); g = s.parts[-1]; rim(P[-1][::-1], Q[-1][::-1], True, (P[-1]-P[-2])[::-1])
        if not wrap: rim(P[:, 0][::-1], Q[:, 0][::-1], True, (P[:, 0]-P[:, 1])[::-1]); rim(P[:, -1], Q[:, -1], True, P[:, -1]-P[:, -2])
    def helix(s, a, b, R, r, turns, mat, col=(1, 1, 1), n=8, per=16, R2=None, grime=1.):
        F = frame(np.asarray(b, float)-a); m = int(turns*per)+1; t = np.linspace(0, 1, m); q = t*turns*PI2; rr = np.linspace(R, R if R2 is None else R2, m) if np.ndim(R2) == 0 or R2 is None else np.interp(t, np.linspace(0, 1, len(R2)), R2)
        L = np.linalg.norm(np.asarray(b, float)-a); w = np.clip(t*turns-.5, 0, turns-1)/(turns-1)
        return s.tube(np.asarray(a, float)+(rr*np.cos(q))[:, None]*F[:, 0]+(rr*np.sin(q))[:, None]*F[:, 1]+(w*(L-2*r)+r)[:, None]*F[:, 2], r, mat, col, n, grime=grime)
    def nut(s, o, axis, af, h, mat, col=(1, 1, 1), stud=0., sides=6, turn=0., grime=1.):
        F = frame(axis); c = circle(sides, af/2/math.cos(math.pi/sides)) @ np.array([[math.cos(turn), math.sin(turn)], [-math.sin(turn), math.cos(turn)]])
        s.prism(c, h, mat, col, F, np.asarray(o, float)+F[:, 2]*h/2, min(af, h)*.12, grime=grime)
        if stud: s.lathe([(af*.27, h*.9), (af*.27, h+stud*.75), (af*.2, h+stud), (0, h+stud)], mat, col, o, axis, 8, grime=grime)
    def rivet(s, o, axis, r, mat, col=(1, 1, 1), n=8, h=.45, grime=1.):
        s.lathe([(r, 0), (r*.92, r*h*.55), (r*.55, r*h*.92), (0, r*h)], mat, col, o, axis, n, 60, grime=grime)
    def merge(s, g, R=None, t=(0, 0, 0)):
        R = np.eye(3) if R is None else R; R0, t0 = s.stack[-1]
        for p in g.parts:
            q = dict(p); q['V'] = (p['V'] @ R.T+np.asarray(t, float)) @ R0.T+t0
            if np.linalg.det(R0 @ R) < 0: q['T'] = p['T'][:, ::-1]; q['U'] = p['U'][:, ::-1]
            s.parts.append(q)
    def tris(s): return sum(len(p['T']) for p in s.parts)

def corners(parts):
    """-> dict of per-material arrays P, N, U, C, G, T with split normals (area weighted within the crease angle)"""
    out = {}
    for p in parts:
        V, T = p['V'], p['T']
        if not len(T): continue
        fv = np.cross(V[T[:, 1]]-V[T[:, 0]], V[T[:, 2]]-V[T[:, 0]]); fn = unit(fv)
        _, wid = np.unique(np.round(V*2e6).astype(np.int64), axis=0, return_inverse=True); wid = wid.ravel(); cw = wid[T].ravel(); cf = np.repeat(np.arange(len(T)), 3)
        o = np.argsort(cw, kind='stable'); st = np.searchsorted(cw[o], np.arange(cw.max()+1)); ct = np.bincount(cw); acc = np.zeros((len(cw), 3)); cs = math.cos(math.radians(p['ang']))
        for k in range(ct.max()):                               # k-th neighbour of every corner
            has = np.nonzero(ct[cw] > k)[0]; other = cf[o[st[cw[has]]+k]]; ok = (fn[other]*fn[cf[has]]).sum(1) > cs; acc[has[ok]] += fv[other[ok]]
        N = unit(acc); P_ = V[T].reshape(-1, 3); U = p['U'].reshape(-1, 2); C = p['C'][T].reshape(-1, 3); G = p['G'][T].ravel()
        key = np.concatenate([np.round(P_*1e6), np.round(N*400), np.round(U*2e4), np.round(C*400)], 1).astype(np.int64)
        _, first, inv = np.unique(key, axis=0, return_index=True, return_inverse=True); d = out.setdefault(p['mat'], dict(P=[], N=[], U=[], C=[], G=[], T=[], n=0))
        if 'W' in p: d.setdefault('W', []).append(p['W'][T].reshape(-1, p['W'].shape[1])[first])
        d['P'].append(P_[first]); d['N'].append(N[first]); d['U'].append(U[first]); d['C'].append(C[first]); d['G'].append(G[first]); d['T'].append(inv.reshape(-1, 3)+d['n']); d['n'] += len(first)
    for d in out.values():
        for k in list(d):
            if k != 'n': d[k] = np.concatenate(d[k])
    return out

# ---------------------------------------------------------------- materials: name -> (base colour, metal, rough, coat, bump scale m, bump strength)
MATS = {
    'enamel': (1, 0, .22, 1., .0, 0), 'varnish': (1, 0, .30, .8, .0, 0), 'paintedWood': (1, 0, .55, 0, .004, .12), 'iron': (1, .0, .62, 0, .003, .15),
    'steel': (1, 1, .36, 0, .002, .03), 'nickel': (1, 1, .16, 0, .0, 0), 'brass': (1, 1, .28, 0, .003, .03), 'copper': (1, 1, .35, 0, 0, 0), 'gilt': (1, 1, .30, 0, 0, 0),
    'rubber': (1, 0, .78, 0, .002, .15), 'leather': (1, 0, .48, 0, .0035, .25), 'cork': (1, 0, .85, 0, .0015, .25), 'willow': (1, 0, .55, 0, .003, .2), 'wood': (1, 0, .6, 0, .006, .2),
    'glass': (1, 0, .03, 0, 0, 0), 'cloth': (1, 0, .95, 0, .002, .35), 'canvas': (1, 0, .95, 0, .0015, .35), 'horse': (1, 0, .6, 0, .003, .1), 'hair': (1, 0, .55, 0, .002, .3), 'hoof': (1, 0, .6, 0, .004, .2),
    'chain': (1, 1, .42, 0, 0, 0), 'flame': (1, 0, .5, 0, 0, 0), 'straw': (1, 0, .9, 0, 0, 0), 'eye': (1, 0, .05, 1, 0, 0), 'far': (1, 0, .55, 0, 0, 0),
}

NOUV = ('far', 'nickel', 'steel', 'enamel', 'chain', 'glass', 'flame', 'copper', 'eye')      # plain materials: no UVs written

# ---------------------------------------------------------------- scene
class Scene:
    def __init__(s): s.nodes = []; s.names = {}; s.anims = []; s.skin = None
    def node(s, name, geo=None, parent=None, t=(0, 0, 0), R=None, extras=None, morph=None, occl=True, ao=True):
        """geometry is given in the node's own space"""
        d = dict(name=name, geo=geo, parent=parent, t=np.asarray(t, float), R=np.eye(3) if R is None else np.asarray(R, float), extras=extras, morph=morph, occl=occl, ao=ao, data=None); s.names[name] = d; s.nodes.append(d); return d
    def world(s, d):
        R, t = d['R'], d['t']; p = d['parent']
        while p: q = s.names[p]; t = q['R'] @ t+q['t']; R = q['R'] @ R; p = q['parent']
        return R, t
    def finish(s, dist=.35, dirt=None, extra_occl=(), quiet=False, power=1.):
        """normals, occlusion (ray cast) and dirt. dirt(P world, N world, mat) -> multiplier for alpha, or (alpha, rgb multiplier)"""
        from mathutils.bvhtree import BVHTree
        V = []; T = []; o = 0
        for d in s.nodes:
            if d['geo'] is None: continue
            d['data'] = corners(d['geo'].parts); R, t = s.world(d)
            for m, c in d['data'].items():
                if d['occl'] and m not in ('glass',): V.append(c['P'] @ R.T+t); T.append(c['T']+o); o += len(c['P'])
        for v, f in extra_occl: V.append(v); T.append(f+o); o += len(v)
        V = np.concatenate(V); T = np.concatenate(T); bvh = BVHTree.FromPolygons(V.tolist(), T.tolist(), all_triangles=True, epsilon=0.)
        k = np.arange(72)+.5; ph = np.arccos(1-2*k/72); th = math.pi*(1+5**.5)*k; D = np.stack([np.cos(th)*np.sin(ph), np.cos(ph), np.sin(th)*np.sin(ph)], 1); Dl = [tuple(x) for x in D]
        n_v = 0
        for d in s.nodes:
            if d['data'] is None: continue
            R, t = s.world(d)
            for m, c in d['data'].items():
                P = c['P'] @ R.T+t; N = c['N'] @ R.T; W = N @ D.T; ao = np.ones(len(P))
                if d['ao']:
                    O = P+N*.0012; key, first, inv = np.unique(np.concatenate([np.round(P*3e3), np.round(N*6)], 1).astype(np.int64), axis=0, return_index=True, return_inverse=True); inv = inv.ravel(); val = np.zeros(len(first)); rc = bvh.ray_cast
                    for a, i in enumerate(first):
                        o_ = tuple(O[i]); w = W[i]; tot = 0.; hit = 0.
                        for j in np.nonzero(w > .08)[0]:
                            wj = w[j]; tot += wj; h = rc(o_, Dl[j], dist)
                            if h[0] is not None: hit += wj*(1-.6*(h[3]/dist))
                        val[a] = 1-hit/tot
                    ao = val[inv]; n_v += len(first)
                a = np.clip(ao**power*c['G'], 0, 1)
                if dirt:
                    q = dirt(P, N, m)
                    if isinstance(q, tuple): a = a*q[0]; c['C'] = c['C']*q[1]
                    else: a = a*q
                c['A'] = np.clip(a, 0, 1)
        if not quiet: print('occlusion on', n_v, 'points,', sum(len(c['T']) for d in s.nodes if d['data'] for c in d['data'].values()), 'triangles')
    def far(s, name, only=None, skip=(), tint=None):
        """one merged mesh of everything, material `far`, for the pack tool to simplify"""
        P = []; N = []; C = []; T = []; A_ = []; o = 0
        for d in s.nodes:
            if not d['data'] or d['name'] in skip or d['name'].endswith('_far') or (only and d['name'] not in only): continue
            R, t = s.world(d)
            for m, c in d['data'].items():
                P.append(c['P'] @ R.T+t); N.append(c['N'] @ R.T); k = {'glass': .10, 'nickel': .7, 'steel': .5}.get(m, 1.); C.append(np.clip(c['C'], 0, 1)*k); A_.append(c['A']); T.append(c['T']+o); o += len(c['P'])
        P = np.concatenate(P); d = s.node(name); d['data'] = {'far': dict(P=P, N=np.concatenate(N), U=np.zeros((len(P), 2)), C=np.concatenate(C), A=np.concatenate(A_), T=np.concatenate(T), G=np.ones(len(P)))}; d['hide'] = True; return d
    def write(s, path):
        from mathutils import Matrix
        buf = bytearray(); views = []; acc = []
        def put(a, ct, ty, mm=False, tgt=None):
            a = np.ascontiguousarray(a); o = len(buf); buf.extend(a.tobytes()); buf.extend(b'\0'*(-len(buf) % 4)); v = dict(buffer=0, byteOffset=o, byteLength=a.nbytes)
            if tgt: v['target'] = tgt
            views.append(v); e = dict(bufferView=len(views)-1, componentType=ct, count=len(a), type=ty)
            if mm: b = a.reshape(len(a), -1); e['min'] = b.min(0).tolist(); e['max'] = b.max(0).tolist()
            acc.append(e); return len(acc)-1
        mats = []; mi = {}; nodes = []; meshes = []; idx = {d['name']: i for i, d in enumerate(s.nodes)}; f32 = lambda a: np.asarray(a, np.float32)
        for d in s.nodes:
            n = dict(name=d['name']); q = Matrix(d['R'].tolist()).to_quaternion()
            if np.abs(d['t']).max() > 1e-9: n['translation'] = d['t'].tolist()
            if abs(q.w) < 1-1e-9: n['rotation'] = [q.x, q.y, q.z, q.w]
            if d['extras']: n['extras'] = d['extras']
            ch = [idx[e['name']] for e in s.nodes if e['parent'] == d['name']]
            if ch: n['children'] = ch
            twin = re.fullmatch(r'(wheel[FR]?)L', d['name']) and s.names.get(d['name'][:-1]+'R')
            if d['data'] and not (twin and twin['data']):
                pr = []
                for m, c in d['data'].items():
                    if m not in mi:
                        b = MATS[m]; mi[m] = len(mats); mt = dict(name=m, pbrMetallicRoughness=dict(baseColorFactor=[1, 1, 1, 1], metallicFactor=b[1], roughnessFactor=b[2]))
                        if m == 'glass': mt['alphaMode'] = 'BLEND'; mt['pbrMetallicRoughness']['baseColorFactor'] = [1, 1, 1, .25]
                        mats.append(mt)
                    at = dict(POSITION=put(f32(c['P']), 5126, 'VEC3', True), NORMAL=put(f32(c['N']), 5126, 'VEC3'), COLOR_0=put(f32(np.concatenate([np.clip(c['C'], 0, 1), c['A'][:, None]], 1)), 5126, 'VEC4'))
                    if m not in NOUV: at['TEXCOORD_0'] = put(f32(c['U']), 5126, 'VEC2')
                    if 'J' in c: at['JOINTS_0'] = put(np.asarray(c['J'], np.uint8), 5121, 'VEC4'); at['WEIGHTS_0'] = put(f32(c['Wt']), 5126, 'VEC4')
                    for k_, v_ in c.get('Cx', {}).items(): at['_COAT_'+k_.upper()] = put(f32(np.clip(v_, 0, 1)), 5126, 'VEC3')
                    p = dict(attributes=at, indices=put(np.asarray(c['T'], np.uint32).ravel(), 5125, 'SCALAR'), material=mi[m])
                    if d['morph']: dp, dn = d['morph'](c); p['targets'] = [dict(POSITION=put(f32(dp), 5126, 'VEC3', True))]
                    pr.append(p)
                n['mesh'] = len(meshes); ms = dict(name=d['name'], primitives=pr)
                if d['morph']: ms['weights'] = [0]; ms['extras'] = dict(targetNames=['advance'])
                meshes.append(ms)
                if any('J' in c for c in d['data'].values()): n['skin'] = 0
            nodes.append(n)
        for n in list(nodes):                                   # a left wheel is the right one turned half round, on a child node so that the wheel itself still spins about X
            w = n['name'][:-1]+'R'
            if re.fullmatch(r'wheel[FR]?L', n['name']) and 'mesh' not in n and w in idx and 'mesh' in nodes[idx[w]]: n['children'] = [len(nodes)]; nodes.append(dict(name='turned_'+n['name'][5:], rotation=[0, 1, 0, 0], mesh=nodes[idx[w]]['mesh']))
        g = dict(asset=dict(version='2.0', generator='paris-1896 kit.py'), scene=0, scenes=[dict(nodes=[i for i, d in enumerate(s.nodes) if not d['parent']])], nodes=nodes, meshes=meshes, materials=mats)
        if s.skin: g['skins'] = [dict(joints=[idx[j] for j in s.skin['joints']], skeleton=idx[s.skin['joints'][0]], inverseBindMatrices=put(f32(s.skin['ibm']), 5126, 'MAT4'))]
        for a in s.anims:                                       # dict(name, times, tracks=[(node, path, values)])
            ti = put(f32(a['times']), 5126, 'SCALAR', True); an = dict(name=a['name'], channels=[], samplers=[])
            if a.get('extras'): an['extras'] = a['extras']
            for nd, path_, val in a['tracks']: an['channels'].append(dict(sampler=len(an['samplers']), target=dict(node=idx[nd], path=path_))); an['samplers'].append(dict(input=ti, output=put(f32(val), 5126, 'VEC4' if path_ == 'rotation' else 'VEC3'), interpolation='LINEAR'))
            g.setdefault('animations', []).append(an)
        g['accessors'] = acc; g['bufferViews'] = views; g['buffers'] = [dict(byteLength=len(buf))]; j = json.dumps(g, separators=(',', ':')).encode(); j += b' '*(-len(j) % 4)
        with open(path, 'wb') as f: f.write(struct.pack('<III', 0x46546c67, 2, 28+len(j)+len(buf))+struct.pack('<II', len(j), 0x4e4f534a)+j+struct.pack('<II', len(buf), 0x004e4942)+buf)
    def pack(s, out, *args, raw=None):
        raw = raw or os.path.join(ROOT, 'artifacts/vehicles', os.path.basename(out)+'.raw'); os.makedirs(os.path.dirname(raw), exist_ok=True); s.write(raw)
        print(subprocess.run([NODE, os.path.join(ROOT, 'tools/pack-glb.mjs'), raw, os.path.join(ROOT, out), *args], check=True, capture_output=True, text=True, cwd=ROOT).stdout)

# ---------------------------------------------------------------- pictures
def B(p): p = np.asarray(p, float); return np.stack([p[..., 0], -p[..., 2], p[..., 1]], -1)
def studio(sun=(-.55, .75, -.45), strength=4.5, sky=1., ground='#8b8378', size=(1500, 1000), spp=64):
    import bpy
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.render.engine = 'CYCLES'; pr = bpy.context.preferences.addons['cycles'].preferences
    try: pr.compute_device_type = 'METAL'; pr.get_devices(); [setattr(d, 'use', d.type == 'METAL') for d in pr.devices]; sc.cycles.device = 'GPU'
    except Exception as e: print('CPU', e)
    sc.cycles.samples = spp; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 6; sc.render.resolution_x, sc.render.resolution_y = size; sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'
    w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; nt = w.node_tree; bg = next(n for n in nt.nodes if n.type == 'BACKGROUND'); tc = nt.nodes.new('ShaderNodeTexCoord'); sp = nt.nodes.new('ShaderNodeSeparateXYZ'); cr = nt.nodes.new('ShaderNodeValToRGB')
    nt.links.new(tc.outputs['Generated'], sp.inputs[0]); nt.links.new(sp.outputs['Z'], cr.inputs[0]); nt.links.new(cr.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = sky   # street-like: dark facades low, bright sky above
    e = cr.color_ramp.elements; e[0].position = 0; e[0].color = (.16, .14, .12, 1); e[1].position = 1; e[1].color = (.42, .60, .95, 1)
    for p, c in ((.10, (.22, .19, .16, 1)), (.34, (.30, .27, .23, 1)), (.40, (1.0, 1.0, 1.0, 1)), (.6, (.62, .76, 1., 1))): q = e.new(p); q.color = c
    l = bpy.data.lights.new('sun', 'SUN'); l.energy = strength; l.angle = .009; l.color = (1, .94, .84); lo = bpy.data.objects.new('sun', l); sc.collection.objects.link(lo); from mathutils import Vector; lo.rotation_euler = Vector(B(sun)).to_track_quat('Z', 'Y').to_euler()
    me = bpy.data.meshes.new('ground'); me.from_pydata([(-30, -30, 0), (30, -30, 0), (30, 30, 0), (-30, 30, 0)], [], [(0, 1, 2, 3)]); ob = bpy.data.objects.new('ground', me); sc.collection.objects.link(ob); m = bpy.data.materials.new('ground'); m.use_nodes = True; b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); ns = m.node_tree.nodes.new('ShaderNodeTexNoise'); ns.inputs['Scale'].default_value = 900; mx = m.node_tree.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'
    g = srgb(ground); cs = [i for i in mx.inputs if i.type == 'RGBA']; cs[0].default_value = (*g*.35, 1); cs[1].default_value = (*g*.75, 1); m.node_tree.links.new(ns.outputs[0], mx.inputs[0]); m.node_tree.links.new([o for o in mx.outputs if o.type == 'RGBA'][0], b.inputs['Base Color']); b.inputs['Roughness'].default_value = .9; me.materials.append(m)
_mats = {}
def bmat(name, tex=None):
    import bpy
    if name in bpy.data.materials: return bpy.data.materials[name]
    base, metal, rough, coat, bs, bump = MATS[name]; m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); L = nt.links.new; new = nt.nodes.new
    at = new('ShaderNodeAttribute'); at.attribute_name = 'Col'; gm = new('ShaderNodeAttribute'); gm.attribute_name = 'Grime'
    mx = new('ShaderNodeMix'); mx.data_type = 'RGBA'; fac = mx.inputs[0]; cs = [i for i in mx.inputs if i.type == 'RGBA']; out = [o for o in mx.outputs if o.type == 'RGBA'][0]
    inv = new('ShaderNodeMapRange'); inv.inputs[1].default_value = 1; inv.inputs[2].default_value = 0; inv.inputs[3].default_value = 0; inv.inputs[4].default_value = .85; L(gm.outputs['Fac'], inv.inputs[0]); L(inv.outputs[0], fac); L(at.outputs['Color'], cs[0]); cs[1].default_value = (.030, .025, .019, 1); L(out, b.inputs['Base Color'])
    if tex:
        uv = new('ShaderNodeUVMap'); im = new('ShaderNodeTexImage'); im.image = bpy.data.images.load(tex['c']); L(uv.outputs[0], im.inputs[0]); mu = new('ShaderNodeMix'); mu.data_type = 'RGBA'; mu.blend_type = 'MULTIPLY'; mu.inputs[0].default_value = 1; c2 = [i for i in mu.inputs if i.type == 'RGBA']; L(im.outputs[0], c2[0]); L(at.outputs['Color'], c2[1]); L([o for o in mu.outputs if o.type == 'RGBA'][0], cs[0])
        n_ = new('ShaderNodeTexImage'); n_.image = bpy.data.images.load(tex['n']); n_.image.colorspace_settings.name = 'Non-Color'; L(uv.outputs[0], n_.inputs[0]); nm = new('ShaderNodeNormalMap'); L(n_.outputs[0], nm.inputs['Color']); L(nm.outputs[0], b.inputs['Normal'])
    ns = new('ShaderNodeTexNoise'); ns.inputs['Scale'].default_value = 45; ns.inputs['Detail'].default_value = 6; tc = new('ShaderNodeTexCoord'); L(tc.outputs['Object'], ns.inputs['Vector']); mr = new('ShaderNodeMapRange'); mr.inputs[1].default_value = .3; mr.inputs[2].default_value = .7; mr.inputs[3].default_value = rough*.75; mr.inputs[4].default_value = min(rough*1.45, 1); L(ns.outputs[0], mr.inputs[0]); ad = new('ShaderNodeMath'); ad.operation = 'ADD'; ad.use_clamp = True; L(mr.outputs[0], ad.inputs[0]); hf = new('ShaderNodeMath'); hf.operation = 'MULTIPLY'; hf.inputs[1].default_value = .55; L(inv.outputs[0], hf.inputs[0]); L(hf.outputs[0], ad.inputs[1]); L(ad.outputs[0], b.inputs['Roughness'])
    b.inputs['Metallic'].default_value = metal; b.inputs['Coat Weight'].default_value = coat; b.inputs['Coat Roughness'].default_value = .06
    if metal: im_ = new('ShaderNodeMath'); im_.operation = 'SUBTRACT'; im_.inputs[0].default_value = 1; L(inv.outputs[0], im_.inputs[1]); L(im_.outputs[0], b.inputs['Metallic'])
    if bump and not tex: n2 = new('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value = 1/bs; n2.inputs['Detail'].default_value = 3; L(tc.outputs['Object'], n2.inputs['Vector']); bp = new('ShaderNodeBump'); bp.inputs['Strength'].default_value = bump; bp.inputs['Distance'].default_value = bs*.5; L(n2.outputs[0], bp.inputs['Height']); L(bp.outputs[0], b.inputs['Normal'])
    if name == 'glass':
        o = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'); tr = new('ShaderNodeBsdfTransparent'); gl = new('ShaderNodeBsdfGlossy'); gl.inputs['Roughness'].default_value = .02; fr = new('ShaderNodeFresnel'); fr.inputs[0].default_value = 1.5; ms = new('ShaderNodeMixShader'); L(fr.outputs[0], ms.inputs[0]); L(tr.outputs[0], ms.inputs[1]); L(gl.outputs[0], ms.inputs[2]); L(at.outputs['Color'], tr.inputs[0]); L(ms.outputs[0], o.inputs[0])
    if name == 'cloth': b.inputs['Sheen Weight'].default_value = .4
    return m
PREVIEW = {'wicker': np.array([.42, .27, .13]), 'oak': np.array([.26, .15, .075])}                  # what the runtime texture does to a white tint
def show(scene, only=None, tex=None, off=(0, 0, 0), R=None, pose=None):
    """put the finished scene into Blender; only: predicate on node names"""
    import bpy
    out = []
    for d in scene.nodes:
        if not d['data'] or (only and not only(d['name'])) or (not only and d.get('hide')): continue
        Rw, tw = scene.world(d)
        for m, c in d['data'].items():
            P = c['P'] @ Rw.T+tw; N = c['N'] @ Rw.T
            if pose: P, N = pose(d, c, P, N)
            if R is not None: P = P @ R.T; N = N @ R.T
            P = B(P+np.asarray(off, float)); N = B(N); me = bpy.data.meshes.new(d['name']+'.'+m); me.vertices.add(len(P)); me.vertices.foreach_set('co', P.ravel()); T = c['T']; me.loops.add(T.size); me.loops.foreach_set('vertex_index', T.ravel().astype(np.int32)); me.polygons.add(len(T)); me.polygons.foreach_set('loop_start', np.arange(0, T.size, 3, dtype=np.int32)); me.polygons.foreach_set('loop_total', np.full(len(T), 3, np.int32)); me.update(calc_edges=True)
            me.polygons.foreach_set('use_smooth', np.ones(len(T), bool)); me.normals_split_custom_set_from_vertices(N.tolist())
            a = me.attributes.new('Col', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', np.concatenate([c['C']*PREVIEW.get(m, 1.), np.ones((len(P), 1))], 1).ravel()); g = me.attributes.new('Grime', 'FLOAT', 'POINT'); g.data.foreach_set('value', c['A'].astype(np.float32))
            uv = me.uv_layers.new(name='UVMap'); w = c['U'][T.ravel()]*A(1, -1)+A(0, 1); uv.data.foreach_set('uv', w.ravel()); me.materials.append(bmat(m, (tex or {}).get(m))); ob = bpy.data.objects.new(me.name, me); bpy.context.scene.collection.objects.link(ob); out.append(ob)
    return out
def shoot(path, eye, look, lens=50, size=None, dof=None):
    import bpy
    from mathutils import Vector
    sc = bpy.context.scene; cam = bpy.data.cameras.new('c'); cam.lens = lens; cam.clip_start = .01; ob = bpy.data.objects.new('c', cam); sc.collection.objects.link(ob); e = Vector(B(eye)); l = Vector(B(look)); ob.location = e; ob.rotation_euler = (l-e).to_track_quat('-Z', 'Y').to_euler(); sc.camera = ob
    if dof: cam.dof.use_dof = True; cam.dof.focus_distance = (l-e).length; cam.dof.aperture_fstop = dof
    if size: sc.render.resolution_x, sc.render.resolution_y = size
    sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.quality = 90; path = os.path.join(ROOT, path); os.makedirs(os.path.dirname(path), exist_ok=True); sc.render.filepath = path; bpy.ops.render.render(write_still=True)
