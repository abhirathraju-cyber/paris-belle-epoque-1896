"""Flesh: head, neck, hands, forearms and eyes of a person on the shared rig."""
import os
import numpy as np
import mh, uvmap, sculpt
from mh import BI, Mesh

HEAD = ['head', 'neck_01']


def flesh(X, cell=0, neck_y=1.47, arm=.0, tint=(1, 1, 1)):
    """arm: how much forearm to keep, 0 = cut just above the wrist, 1 = to the elbow"""
    W = mh.weights(); S = mh.standard(); H = S['H']; out = []
    hw = W[:, [BI[b] for b in HEAD]].sum(1)
    head = mh.bodypart(X, 'body', lambda i: (hw[i] > .02) & (X[i, 1] > neck_y - .03) & (np.abs(X[i, 0]) < .13))
    uv, n = uvmap.remap(head.uv, cell)
    px, py = head.uv[:, 0] * 2048, (1 - head.uv[:, 1]) * 2048
    ok = (n[head.F] == 0).all(1) | ((n[head.F] == 2).all(1))
    head.uv = uv; h2 = head.sub(ok); PX = [np.c_[px, py][h2.idx]]
    if 'F' in sculpt.LAST:                                                    # a finer front of the head, carrying the sculpture between the old points
        fld = sculpt.LAST['F']; hh = lambda V: fld(V)[0] * sculpt.keep_lids(fld, V); q = np.c_[PX[0], hh(h2.V)]; h2, q = sculpt.refine(h2, q); h2.V = h2.V + h2.normals() * (hh(h2.V) - q[:, 2])[:, None] * .8; PX = [q[:, :2]]
    out.append(h2)
    for s in '_r', '_l':
        a, h = BI['lowerarm' + s], BI['hand' + s]; d = H[h] - H[a]
        u = ((X - H[a]) @ d) / (d @ d); cols = [i for i, b in enumerate(mh.BONES) if b.endswith(s) and (b[:4] in ('hand', 'inde', 'midd', 'ring', 'pink', 'thum', 'fore', 'lowe') or b.startswith('upperarm'))]
        aw = W[:, cols].sum(1); lo = 1 - (.16 if arm == 0 else arm)
        m = mh.bodypart(X, 'body', lambda i: (aw[i] > .6) & (u[i] > lo - .04))
        uv, n = uvmap.remap(m.uv, cell); m.uv = uv; m = m.sub((n[m.F] >= 0).all(1)); out.append(m); PX.append(np.zeros((len(m.V), 2)))
    f = Mesh.join(out, 'skin'); f.C[:, :3] = tint; e = CENTRES(X); m = X[[493, 494]].mean(0); d = f.V - m          # what shows between the lips is dark
    inner = (np.abs(d[:, 0]) < .028) & (np.abs(d[:, 1]) < .012) & (d[:, 2] > .0075 + 15 * d[:, 0] ** 2) & (d[:, 2] < .09); f.C[inner, :3] = (.10, .045, .04)
    f.px = np.concatenate(PX); f.W = lids(X, f.V, f.W); return f


def opening(X, side):
    """upper and lower edge of the eyelids as functions of x, from the lash helpers"""
    G = mh.base()[2]; i = sorted({v for g in G if g.startswith(f'helper-{side}-eyelashes') for x in G[g] for v in x[0]}); P = X[i]; y0 = np.median(P[:, 1]); out = []
    for q in (P[P[:, 1] > y0], P[P[:, 1] <= y0]): q = q[q[:, 2] > np.median(q[:, 2]) - .004]; out.append(np.polyfit(q[:, 0], q[:, 1], 3))
    return P[:, 0].min(), P[:, 0].max(), out[0], out[1]


def lids(X, V, W, lash=False):
    """the upper lid goes with its own bone, fading out towards the crease and the corners"""
    W = np.array(W, np.float32); hd = BI['head']
    for side in 'lr':
        c = CENTRES(X)[side]; a, b, up, lo = opening(X, side); x = np.clip(V[:, 0], a, b); hi, lw = np.polyval(up, x), np.polyval(lo, x); t = (V[:, 1] - lw) / np.maximum(hi - lw, .002)
        k = sm(t, .45, .8) * (1 - sm(V[:, 1] - hi, .002, .011)) * sm(V[:, 0], a - .003, a + .006) * (1 - sm(V[:, 0], b - .006, b + .003)) * (V[:, 2] < c[2] + .004) * (np.abs(V[:, 1] - c[1]) < .03)
        W[:, BI['lid_' + side]] += W[:, hd] * k; W[:, hd] *= 1 - k
    return W


def sm(x, a, b): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


def CENTRES(X):
    """middle of each eyeball: +x is the person's right"""
    P, *_ = mh.fitted(mh.PACKS + '/makehuman_system_assets/eyes/high-poly/high-poly.mhclo', X); out = {}
    for side, sg in (('r', 1), ('l', -1)): p = P[P[:, 0] * sg > 0]; c = (p.min(0) + p.max(0)) / 2; c[2] = p[:, 2].min() + float((np.ptp(p, axis=0) / 2)[:2].mean()) * 1.035; out[side] = c
    return out


def eyes(X, kind=0, look=(0., 0.), white=1.):
    """Two front hemispheres with a corneal bulge. The iris sheet is projected straight on. look: yaw, pitch in radians.
    Vertex colour darkens under the upper lid and into the corners, as lashes and lids do."""
    P, *_ = mh.fitted(mh.PACKS + '/makehuman_system_assets/eyes/high-poly/high-poly.mhclo', X); out = []
    nr, na = 11, 28
    for sg in (1, -1):
        p = P[P[:, 0] * sg > 0]; c = (p.min(0) + p.max(0)) / 2; r = np.ptp(p, axis=0) / 2; R = float(r[:2].mean()); c[2] = p[:, 2].max() - 0  # back rim
        c[2] = p[:, 2].min() + R * 1.035
        V, U, C = [], [], []
        A = mh.rotm([0, 1, 0], look[0] - sg * .018) @ mh.rotm([1, 0, 0], look[1])
        for i in range(nr + 1):
            t = (i / nr) * 1.32
            for j in range(na):
                a = 2 * np.pi * j / na; d = np.array([np.sin(t) * np.cos(a), np.sin(t) * np.sin(a), -np.cos(t)])
                q = np.sin(t); bulge = .035 * max(0, 1 - (q / .45) ** 2)
                V.append(c + A @ (d * R * (1 + bulge)))
                rad = .283 * min(q * 1.13, 1.); U.append([.2951 + rad * np.cos(a), .7026 - rad * np.sin(a)])
                y = (V[-1][1] - c[1]) / R; x = (V[-1][0] - c[0]) / R
                k = np.clip((.52 - y) / .42, .55, 1) * np.clip((1.02 - abs(x)) / .4, .5, 1) * np.clip((y + .75) / .35, .5, 1); C.append([white * k ** .7] * 3 + [k])
        F = []
        for i in range(nr):
            for j in range(na):
                a, b, c2, d = i * na + j, i * na + (j + 1) % na, (i + 1) * na + j, (i + 1) * na + (j + 1) % na
                if i: F.append([a, b, c2])
                F.append([b, d, c2])
        m = Mesh(V, F, (np.array(U) + [kind % 2, kind // 2]) / 2, None, C, 'eye'); m.W[:, BI['eye_r' if sg > 0 else 'eye_l']] = 1; out.append(m)
    return Mesh.join(out)
