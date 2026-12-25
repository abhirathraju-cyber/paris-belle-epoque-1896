"""Pieces to one atlas: hidden cloth thrown away, uvs packed, colour looked up in the photographs, normals from the fine surfaces, shade from rays. Runs in Blender's Python."""
import os, time, numpy as np
import scan
from rig import sm, unit
from wrap import Surf, Piece


def cull(pieces, depth=.035, rings=4):
    """cloth that lies well under other cloth is never seen"""
    o = np.cumsum([0] + [len(p.V) for p in pieces]); A = Surf(np.concatenate([p.V for p in pieces]), np.concatenate([p.F + k for p, k in zip(pieces, o)])); own = np.repeat(np.arange(len(pieces)), [len(p.F) for p in pieces]); out = []
    for i, p in enumerate(pieces):
        if p.name in ('waistcoat', 'hat', 'kerchief', 'buttons', 'moustache'): out.append(p); continue
        N = p.normals(); hid = np.zeros(len(p.V), bool)
        for k in range(len(p.V)): hid[k] = any(own[f] != i and own[f] >= 0 and A.N[f] @ N[k] > .2 for t, f in A.hits(p.V[k] + N[k] * .0005, N[k], depth, 3))
        _, w = np.unique(np.round(p.V, 6), axis=0, return_inverse=True); w = w.ravel(); h = np.ones(w.max() + 1, bool); np.logical_and.at(h, w, hid)
        for _ in range(rings): bad = ~h[w[p.F]].all(1); h[w[p.F[bad]].ravel()] = False
        F = p.F[~h[w[p.F]].all(1)]; u, inv = np.unique(F, return_inverse=True); q = Piece(p.name, p.V[u], inv.reshape(-1, 3), p.uv[u], p.W[u], p.kind, p.photo, p.scale, **{a: v[u] for a, v in p.A.items()}); q.hi, q.src = p.hi, p.src; print('CULL', p.name, len(p.F), '->', len(F)); out.append(q)
    return out


def pack(pieces, size, pad=6):
    """shelves; long pieces may lie on their side. Finds the largest scale that fits"""
    box = [(p.uv.max(0) - p.uv.min(0)) * p.scale for p in pieces]
    def fit(k):                                                           # largest free rectangles, best short side
        free = [(0, 0, size, size)]; at = {}
        for i in sorted(range(len(box)), key=lambda i: -box[i][0] * box[i][1] - max(box[i]) * .1):
            w, h = (int(v * k) + 2 * pad for v in box[i]); best = None
            for x, y, W, H in free:
                for a, b, t in ((w, h, False), (h, w, True)):
                    if a <= W and b <= H and (best is None or (min(W - a, H - b), max(W - a, H - b)) < best[0]): best = ((min(W - a, H - b), max(W - a, H - b)), x, y, a, b, t)
            if best is None: return None
            _, x, y, a, b, t = best; at[i] = (x + pad, y + pad, t); new = []
            for X, Y, W, H in free:
                if x >= X + W or x + a <= X or y >= Y + H or y + b <= Y: new.append((X, Y, W, H)); continue
                if x > X: new.append((X, Y, x - X, H))
                if x + a < X + W: new.append((x + a, Y, X + W - x - a, H))
                if y > Y: new.append((X, Y, W, y - Y))
                if y + b < Y + H: new.append((X, y + b, W, Y + H - y - b))
            free = [r for n, r in enumerate(new) if not any(n != m and q[0] <= r[0] and q[1] <= r[1] and q[0] + q[2] >= r[0] + r[2] and q[1] + q[3] >= r[1] + r[3] and (q != r or m < n) for m, q in enumerate(new))]
        return at
    lo, hi = 200., 4000.
    for _ in range(22):
        m = (lo + hi) / 2
        if fit(m): lo = m
        else: hi = m
    at = fit(lo)
    for i, p in enumerate(pieces): x, y, t = at[i]; q = (p.uv - p.uv.min(0)) * p.scale * lo; p.metre = p.uv.copy(); p.uv = (np.c_[q[:, 1], q[:, 0]] if t else q) + [x, y]
    print('ATLAS %.0f px a metre (cloth), head %.0f' % (lo, lo * max(p.scale for p in pieces if p.name == 'head'))); return lo


def raster(P, F, size, keep):
    """for every texel whose middle lies in a triangle: face and barycentrics"""
    for k, t in enumerate(F):
        a, b, c = P[t[0]], P[t[1]], P[t[2]]; x0, x1 = max(int(min(a[0], b[0], c[0]) - 1), 0), min(int(max(a[0], b[0], c[0]) + 2), size); y0, y1 = max(int(min(a[1], b[1], c[1]) - 1), 0), min(int(max(a[1], b[1], c[1]) + 2), size)
        if x1 <= x0 or y1 <= y0: continue
        d = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
        if abs(d) < 1e-9: continue
        X, Y = np.meshgrid(np.arange(x0, x1) + .5, np.arange(y0, y1) + .5); u = ((X - a[0]) * (c[1] - a[1]) - (Y - a[1]) * (c[0] - a[0])) / d; v = ((b[0] - a[0]) * (Y - a[1]) - (b[1] - a[1]) * (X - a[0])) / d; e = -.02; m = (u >= e) & (v >= e) & (u + v <= 1 - e)
        if m.any(): yy, xx = np.nonzero(m); keep(k, xx + x0, yy + y0, u[m], v[m])


def shade(pieces, n=48, far=.35):
    """how open each vertex is to the sky, from rays over the hemisphere"""
    o = np.cumsum([0] + [len(p.V) for p in pieces]); A = Surf(np.concatenate([p.V for p in pieces]), np.concatenate([p.F + k for p, k in zip(pieces, o)])); r = np.random.default_rng(0); i = np.arange(n) + .5; z = np.sqrt(1 - i / n); a = np.pi * (1 + 5 ** .5) * i; L = np.stack([np.sqrt(1 - z * z) * np.cos(a), np.sqrt(1 - z * z) * np.sin(a), z], 1)
    for p in pieces:
        N = p.normals(); e = unit(np.cross(N, np.where(np.abs(N[:, 1:2]) > .9, [[1., 0, 0]], [[0, 1., 0]]))); b = np.cross(N, e); ao = np.zeros(len(N))
        for k in range(len(N)):
            D = L @ np.stack([e[k], b[k], N[k]]); s = p.V[k] + N[k] * .0015; c = 0
            for d in D:
                h = A.t.ray_cast(tuple(s), tuple(d), far)
                if h[0] is None: c += 1
                else: c += min(1, h[3] / far) ** 2 * .6
            ao[k] = c / n
        p.A['ao'] = ao


def finish(out, pieces, pose, sources, size):
    import bpy
    t0 = time.time(); pieces = cull(pieces); shade(pieces); print('SHADE %.0f s' % (time.time() - t0)); k = pack(pieces, size); ID = np.full((size, size), 255, np.uint8); COL = np.zeros((size, size, 3), np.uint8); NOR = np.zeros((size, size, 3), np.float16); NOR[..., 2] = 1; HIT = np.zeros((size, size), bool); MET = np.zeros((size, size, 2), np.float32); POS = np.zeros((size, size, 3), np.float32); tex = {}
    for pi, p in enumerate(pieces):
        sname, sV, sF, sUV, fine = sources[p.src]; S1 = sources[p.src + '_s'] if p.src + '_s' in sources else sources.setdefault(p.src + '_s', Surf(sV, sF)); H = (fine or S1) if p.photo else Surf(*(p.hi if p.hi else (p.V, p.F))); hv, hf = H.V, H.F
        key = p.src if p.photo else p.name; HN = sources.get(key + '_n')
        if HN is None:
            a = hv[hf]; n = np.cross(a[:, 1] - a[:, 0], a[:, 2] - a[:, 0]); _, w = np.unique(np.round(hv, 6), axis=0, return_inverse=True); w = w.ravel(); HN = np.zeros((w.max() + 1, 3)); [np.add.at(HN, w[hf[:, j]], n) for j in range(3)]; HN = unit(HN + 1e-15)[w]; sources[key + '_n'] = HN
        if p.photo and sname not in tex:
            f = os.path.join(scan.WORK, sname + '-photo.npy')
            if not os.path.exists(f):
                im = bpy.data.images.load(os.path.join(scan.RAW, sname, sname + '_LOD1_u0_v0_diffuse.png')); b = np.empty(im.size[0] * im.size[1] * 4, np.float32); im.pixels.foreach_get(b); np.save(f, (b.reshape(im.size[1], im.size[0], 4)[..., :3] * 255 + .5).astype(np.uint8)); bpy.data.images.remove(im); del b      # rows from the bottom, as v runs
            tex[sname] = np.load(f, mmap_mode='r')
        PN = p.normals(); T = p.V[p.F]; UVt = p.uv[p.F]; e1, e2 = T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]; d1, d2 = UVt[:, 1] - UVt[:, 0], UVt[:, 2] - UVt[:, 0]; det = d1[:, 0] * d2[:, 1] - d1[:, 1] * d2[:, 0]; det = np.where(np.abs(det) < 1e-9, 1e-9, det)[:, None]
        # gradients of u and v along the surface, as three's normalMap builds them; both turn round where the uvs are mirrored
        g = unit(np.cross(e1, e2) + 1e-15); area = np.linalg.norm(np.cross(e1, e2), axis=1, keepdims=True) + 1e-12; w1, w2 = np.cross(e2, g) / area, np.cross(g, e1) / area; TU = unit(w1 * d1[:, :1] + w2 * d2[:, :1] + 1e-12); TV = unit(w1 * d1[:, 1:] + w2 * d2[:, 1:] + 1e-12); hit = 0; tot = 0; blind = p.A.get('blind', np.zeros(len(p.V))); tn = tex.get(sname) if p.photo else None; reach = .016 if p.photo else .010; half = not p.photo and size >= 2048 and p.name not in ('moustache', 'hair', 'bun')                                       # cloth: every second texel each way, the rest between them
        def keep(f, xx, yy, u, v):
            nonlocal hit, tot
            t = p.F[f]; w = np.stack([1 - u - v, u, v], 1); P = w @ p.V[t]; N = unit(w @ PN[t]); M = w @ p.metre[t]; ID[yy, xx] = pi; MET[yy, xx] = M; POS[yy, xx] = P; tot += len(xx); bl = w @ blind[t]
            for i in range(len(xx)):
                n = N[i]; q = P[i]; best = None
                if bl[i] > .5 or half and (xx[i] | yy[i]) & 1: continue
                for sg in (1, -1):
                    h = H.t.ray_cast(tuple(q - n * sg * .0003), tuple(n * sg), reach)
                    if h[0] is not None and H.N[h[2]] @ n > .1 and (best is None or h[3] < best[3]): best = h
                if best is None: continue
                c = np.array(best[0]); tr = hf[best[2]]; A, B, C = hv[tr]; vv0, vv1, vv2 = B - A, C - A, c - A; d00, d01, d11, d20, d21 = vv0 @ vv0, vv0 @ vv1, vv1 @ vv1, vv2 @ vv0, vv2 @ vv1; de = d00 * d11 - d01 * d01 + 1e-18; b1 = (d11 * d20 - d01 * d21) / de; b2 = (d00 * d21 - d01 * d20) / de; m = HN[tr[0]] * (1 - b1 - b2) + HN[tr[1]] * b1 + HN[tr[2]] * b2
                nx, ny, nz = m @ TU[f], m @ TV[f], m @ n; l = (nx * nx + ny * ny + nz * nz) ** .5 + 1e-9; NOR[yy[i], xx[i]] = nx / l, ny / l, max(nz / l, .05); HIT[yy[i], xx[i]] = True; hit += 1
                if tn is not None:
                    fc = best[2]
                    if fine is not None: h = S1.t.find_nearest(tuple(c)); c = np.array(h[0]); fc = h[2]
                    A, B, C = sV[sF[fc]]; vv0, vv1, vv2 = B - A, C - A, c - A; d00, d01, d11, d20, d21 = vv0 @ vv0, vv0 @ vv1, vv1 @ vv1, vv2 @ vv0, vv2 @ vv1; de = d00 * d11 - d01 * d01 + 1e-18; b1 = (d11 * d20 - d01 * d21) / de; b2 = (d00 * d21 - d01 * d20) / de; U = sUV[fc]; s = U[0] * (1 - b1 - b2) + U[1] * b1 + U[2] * b2; sz = tn.shape[0]; x, y = min(max(int(s[0] * sz), 1), sz - 2), min(max(int(s[1] * sz), 1), sz - 2); COL[yy[i], xx[i]] = tn[y - 1:y + 2, x - 1:x + 2].reshape(9, 3).mean(0)
        raster(p.uv, p.F, size, keep)
        if half:
            me = ID == pi; w = np.zeros((size + 2, size + 2)); q = np.zeros((size + 2, size + 2, 3)); w[1:-1, 1:-1] = HIT & me; q[1:-1, 1:-1] = NOR * (HIT & me)[..., None]
            for ax in (0, 1): w = w + .5 * (np.roll(w, 1, ax) + np.roll(w, -1, ax)); q = q + .5 * (np.roll(q, 1, ax) + np.roll(q, -1, ax))
            w, q = w[1:-1, 1:-1], q[1:-1, 1:-1]; t = me & (w > 0); NOR[t] = unit(q[t]); HIT |= t
        print('BAKE', p.name, 'texels', tot, 'hit %.2f' % (hit / max(tot, 1)), '%.0f s' % (time.time() - t0), flush=True)
    np.savez(os.path.join(scan.WORK, out + '-bake.npz'), id=ID, col=COL, nor=NOR, hit=HIT, met=MET, pos=POS, k=k)
    o = np.cumsum([0] + [len(p.V) for p in pieces]); V = np.concatenate([p.V for p in pieces]); W = np.concatenate([p.W for p in pieces]); N = np.concatenate([p.normals() for p in pieces]); F = np.concatenate([p.F + a for p, a in zip(pieces, o)]); R, RN = pose.rest(V, W, N); own = np.repeat(np.arange(len(pieces)), [len(p.V) for p in pieces])
    np.savez(os.path.join(scan.WORK, out + '-mesh.npz'), V=R, N=RN, F=F, uv=np.concatenate([p.uv for p in pieces]) / size, W=W, ao=np.concatenate([p.A['ao'] for p in pieces]), own=own, k=k, size=size, H=pose.H, s=pose.s, scanV=V, names=[p.name for p in pieces], kinds=[p.kind for p in pieces]); print('DONE', len(F), '%.0f s' % (time.time() - t0))
