"""Sculpted anatomy. Folds, lids, lips, jowls, knuckles and nails are curves and masses in millimetres, laid on the real head from landmarks in
MakeHuman skin pixels (x runs down the face, y = 1058 is the middle, o = distance from it). The same field moves the geometry of each person (head)
and is baked to normals and colour for each face family (tex.py). Plain numpy: Blender and the venv both run it."""
import numpy as np
import mh
from mh import BI

MM = .001


def sm(x, a, b): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


class Head:
    def __init__(s, X):
        hw = mh.weights()[:, [BI['head'], BI['neck_01'], BI['lid_l'], BI['lid_r']]].sum(1); s.X = X; s.m = mh.bodypart(X, 'body', lambda i: hw[i] > .3); s.p = np.c_[s.m.uv[:, 0] * 2048, (1 - s.m.uv[:, 1]) * 2048]; s.N = s.m.normals()
        P = s.p[s.m.F]; s.ok = (np.ptp(P, axis=1).max(1) < 260) & (P[:, :, 0].min(1) > 1290); s.T = P[s.ok]; s.F = s.m.F[s.ok]; a, b, c = s.T[:, 0], s.T[:, 1], s.T[:, 2]; s.D = (b[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (c[:, 0] - a[:, 0]) * (b[:, 1] - a[:, 1]); s.D[np.abs(s.D) < 1e-9] = 1e-9
        V = s.m.V[s.F]; s.front = V[:, :, 2].mean(1) < np.median(s.m.V[:, 2]) - .01; s.V3 = V
    @staticmethod
    def _bary(T, q):
        a, b, c = T[:, 0], T[:, 1], T[:, 2]; D = (b[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (c[:, 0] - a[:, 0]) * (b[:, 1] - a[:, 1]); D = np.where(np.abs(D) < 1e-14, 1e-14, D)
        v = ((q[0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (c[:, 0] - a[:, 0]) * (q[1] - a[:, 1])) / D; w = ((b[:, 0] - a[:, 0]) * (q[1] - a[:, 1]) - (q[0] - a[:, 0]) * (b[:, 1] - a[:, 1])) / D; return np.c_[1 - v - w, v, w]
    def at(s, x, y):
        """skin pixel -> point on the head"""
        k = s._bary(s.T, (x, y)); i = int(np.argmax(k.min(1))); q = np.clip(k[i], 0, 1); q /= q.sum(); return q @ s.V3[i]
    def ahead(s, x, y):
        """point of the face straight behind (x, y) as seen from the front"""
        k = s._bary(s.V3[s.front][:, :, :2], (x, y)); j = np.where(k.min(1) > -.02)[0]
        if not len(j): j = [int(np.argmax(k.min(1)))]
        z = (k[j] * s.V3[s.front][j][:, :, 2]).sum(1); return np.array([x, y, z.min()])


def smooth_line(P, n=40):
    P = np.asarray(P, float); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; t = np.linspace(0, d[-1], n)
    Q = np.c_[[np.interp(t, d, P[:, i]) for i in range(3)]].T
    for _ in range(max(2, n // 6)): Q[1:-1] = (Q[:-2] + 2 * Q[1:-1] + Q[2:]) / 4
    return Q


class Field:
    """all features of one head. age 0..1.2 deepens folds; man: brow, jaw and larynx; seed: which side sags"""
    def __init__(s, X, age=.5, man=True, seed=1, fat=.3):
        from person import opening, CENTRES
        s.h = h = Head(X); s.items = []; r = np.random.default_rng(seed); s.age = age; s.man = man; A = age; C = CENTRES(X); s.eyes = C; E = (C['l'] + C['r']) / 2; s.E = E
        side = lambda o, sg: 1058 + sg * o
        s.sag = {sg: r.uniform(.75, 1.3) for sg in (-1, 1)}
        test = h.at(1712, 1058 + 70)[0] > 0; pick = {1: 'r' if test else 'l', -1: 'l' if test else 'r'}; out = {sg: np.array([1. if pick[sg] == 'r' else -1., 0, 0]) for sg in (-1, 1)}; up = np.array([0, 1., 0]); s.out = out; s.pick = pick
        for sg in (-1, 1):
            g = s.sag[sg]; o = out[sg]; S = o[0]; L = lambda *q: [h.at(x, side(y, sg)) for x, y in q]
            a, b, hi, lo = opening(X, pick[sg]); inner, outer = (a, b) if S > 0 else (b, a); w = abs(b - a)
            # upper lid: crease above the margin, a fold of skin that hangs over it further out with age
            ln = [h.ahead(inner + (outer - inner) * t, np.polyval(hi, inner + (outer - inner) * min(t, .97)) + (.0022 + .0042 * np.sin(np.pi * min(1, .15 + t * .8)) - .0012 * A * t)) for t in np.linspace(.02, 1.12, 12)]
            s.fold(ln, .85 + .25 * A, .9, .9 + 1.1 * A * g, 3.2, up, geo=1., lid=1); s.up = ln
            # lower lid: rim, tear trough and bag
            rim = [h.ahead(inner + (outer - inner) * t, np.polyval(lo, inner + (outer - inner) * np.clip(t, .04, .96)) - .0022) for t in np.linspace(0, 1, 10)]; s.fold(rim, .35, 1.1, .0, 2, -up, geo=.6, lid=1)
            bag = [h.ahead(inner + (outer - inner) * t, np.polyval(lo, inner + (outer - inner) * np.clip(t, .1, .9)) - (.0050 + .0052 * np.sin(np.pi * np.clip(t * .9 + .08, 0, 1)))) for t in np.linspace(-.10, .95, 12)]
            s.fold(bag, .35 + .95 * A * g, 1.7, .15 + 1.0 * A * g, 3.4, up, geo=.9, lid=1); s.fold([q + [0, -.0032, .0004] for q in bag[1:8]], .55 * A * g, .8, .2 * A, 1.2, up, geo=.2)
            # crow's feet
            for k, an in enumerate((28, 8, -12, -30)):
                p0 = h.ahead(outer + S * .005, np.polyval(hi, outer) + .0005 - .002 * k); ln = [h.ahead(p0[0] + S * .017 * t * np.cos(np.radians(an)), p0[1] + .017 * t * np.sin(np.radians(an)) - .002 * t * t) for t in np.linspace(0, r.uniform(.7, 1.1), 6)]; s.fold(ln, .75 * max(0, A - .22) * r.uniform(.6, 1.2), .55, .18 * A, 1.1, up, geo=.0)
            # nose: the wing's groove and the rim of the nostril
            s.fold(L((1762, 26), (1768, 36), (1780, 44), (1793, 45), (1802, 38)), .9, 1.3, .5, 2.4, -o, geo=.7)
            # nose to mouth, and mouth to chin
            s.fold(L((1770, 47), (1790, 60), (1815, 74), (1842, 86), (1868, 92 + 6 * A)), (.35 + 1.05 * A) * g, 2.4, (.5 + 1.9 * A) * g, 7, o, geo=.85)
            s.fold(L((1868, 60), (1884, 68), (1905, 76), (1928, 80)), (.10 + .95 * max(0, A - .15)) * g, 2.2, 1.2 * A * g, 6., o, geo=.85)
            s.fold(L((1858, 52), (1864, 58), (1871, 62)), .55 + .4 * A, 1.1, .5, 2.2, o, geo=.6)
            # lines down the cheek of a lean old face
            for q in range(2): j = r.uniform(-6, 6); s.fold(L((1790 + 10 * q, 112 + 26 * q + j), (1830 + 8 * q, 122 + 24 * q + j), (1872, 124 + 20 * q)), .55 * max(0, A - .5) * r.uniform(.5, 1.2), 1.8, .3 * A, 4, o, geo=.4)
            # masses: cheekbone, hollow under it, jowl, temple, brow
            lump = lambda x, y, am, ra: s.lump(h.at(x, side(y, sg)), am, ra)
            lump(1762, 118, 1.3 if man else 1.0, 11); lump(1836, 138, -(1.5 + 1.6 * A) * (1 - 1.3 * fat), 14); lump(1925, 112, (.4 + 2.6 * A) * g * (.5 + fat), 11); lump(1655, 190, -(1.0 + 1.5 * A) * (1 - fat), 13); lump(1686, 62, 1.9 if man else .2, 8); lump(1700, 100, (.8 - 1.9 * A * g) * (.6 if man else .4), 8)
            lump(1745, 36, -.8, 5); lump(1790, 78, .8 * fat + .4, 8)
            s.asym = r.uniform(-1, 1)
        L = lambda *q: [h.at(x, 1058 + y) for x, y in q]
        for k in range(4):                                                   # forehead
            x = 1604 + 19 * k; j = r.uniform(-3, 3, 7); w = 92 - 9 * k; s.fold(L(*[(x + j[i] - 7 * np.cos((i - 3) * .75), (i - 3) / 3 * w + r.uniform(-6, 6)) for i in range(7)]), 1.05 * max(0, A - .2) * r.uniform(.5, 1.1), .95, .45 * A, 3, up, geo=.25)
        for sg in (-1, 1): s.fold(L((1650, sg * 9), (1672, sg * (12 + r.uniform(-3, 3))), (1692, sg * 10)), (.18 + .95 * max(0, A - .15)) * r.uniform(.5, 1.2) * (1.2 if man else .6), 1.0, .4 * A, 2.4, out[sg], geo=.3)
        s.fold(L((1706, -14), (1709, 0), (1706, 14)), .7 * max(0, A - .3), .9, .3 * A, 2, up, geo=.2)
        # philtrum, edge of the lips, the groove over the chin
        for sg in (-1, 1): s.fold(L((1812, sg * 7), (1828, sg * 9), (1842, sg * 11)), -.45, 1.1, 0, 1, out[sg], geo=.5)
        s.fold(L((1812, 0), (1826, 0), (1841, 0)), .55, 1.9, 0, 1, up, geo=.5)
        s.fold(L((1859, -52), (1849, -30), (1842, -11), (1845, 0), (1842, 11), (1849, 30), (1859, 52)), -.40, .75, .0, 1, up, geo=.35); s.fold(L((1870, -48), (1881, -28), (1885, 0), (1881, 28), (1870, 48)), .35, 1.2, .35, 1.6, up, geo=.45)
        s.fold(L((1901, -34), (1897, 0), (1901, 34)), .9 + .4 * A, 2.8, .4, 5, -up, geo=.8); s.lump(h.at(1938, 1058), 1.2 if man else .5, 9)
        s.lump(h.at(1938, 1058 - 11), .5 if man else 0, 4.5); s.lump(h.at(1938, 1058 + 11), .5 if man else 0, 4.5); s.lump(h.at(1798, 1058), .7 * A + .2, 6)
        s.k = r.uniform(-1, 1, (6, 3)); s.ph = r.uniform(0, 6.28, 6); s.tw = r.uniform(-1, 1, 4)
    def fold(s, line, depth, w, bulge, bw, to, geo=.5, lid=0): 
        if abs(depth) + abs(bulge) > .02: s.items.append(('f', smooth_line(line), depth, w * MM, bulge, bw * MM, np.asarray(to, float), geo, lid))
    def lump(s, c, amp, r): s.items.append(('l', np.asarray(c, float), amp, r * MM))
    def __call__(s, Q, geo=True):
        """height in metres at points Q; geo: what the mesh carries, else what the map adds. Also how deep in a crease each point lies (0..1)"""
        Q = np.asarray(Q, float); H = np.zeros(len(Q)); cav = np.zeros(len(Q))
        for it in s.items:
            if it[0] == 'l':
                if geo: d2 = ((Q - it[1]) ** 2).sum(1); H += it[2] * np.exp(-d2 / (1.6 * it[3] ** 2))
                continue
            _, L, dp, w, bu, bw, to, gk, lid = it; reach = max(3 * w, 3.2 * bw); near = ((Q > L.min(0) - reach) & (Q < L.max(0) + reach)).all(1); i = np.where(near)[0]
            if not len(i): continue
            q = Q[i]; best = np.full(len(i), 9.); tt = np.zeros(len(i)); sd = np.zeros(len(i))
            for j in range(len(L) - 1):
                a, d = L[j], L[j + 1] - L[j]; t = np.clip(((q - a) @ d) / max(d @ d, 1e-12), 0, 1); v = q - a - t[:, None] * d; e = np.linalg.norm(v, axis=1); m = e < best; best[m] = e[m]; tt[m] = (j + t[m]) / (len(L) - 1); sd[m] = v[m] @ to
            ta = np.sin(np.pi * np.clip(tt, 0, 1)) ** .6; sg = np.clip(sd / np.maximum(best, 1e-6), -1, 1); k = gk if geo else 1 - .6 * gk
            cr = np.exp(-(best / w) ** 2) * ta; bl = np.where(sg > 0, sg, 0) * np.exp(-((best - bw) / (.8 * bw)) ** 2) * (1 - np.exp(-(best / w) ** 2)) * ta
            H[i] += (-dp * cr + bu * bl) * k; cav[i] = np.maximum(cav[i], np.clip(dp / 1.6, 0, 1) * min(1, .0011 / w) * np.exp(-(best / (1.1 * w)) ** 2) * ta)
        return H * MM, cav
    def lopsided(s, V):
        """nobody's two halves agree: the nose leans, one mouth corner and one eyebrow sit lower, the jaw is off centre. Offsets in metres"""
        d = V - s.E; t = -d[:, 1]; f = 1 - sm(d[:, 2], .02, .08); nose = np.exp(-(d[:, 0] / .02) ** 2) * sm(t, .0, .04) * (1 - sm(t, .05, .065)); out = np.zeros_like(V); x = np.clip(d[:, 0] / .03, -1.5, 1.5)
        out[:, 0] = f * (s.tw[0] * .0018 * nose + s.tw[1] * .0022 * sm(t, .045, .1)); out[:, 1] = f * (s.tw[2] * .0011 * x * sm(t, .04, .06) + s.tw[3] * .0011 * x * sm(-t, .012, .022) * (1 - sm(-t, .03, .05)))
        for k, p in zip(s.k, s.ph): out += f[:, None] * .00035 * np.sin(d @ (k * 90) + p)[:, None] * k * sm(np.abs(t - .02), .02, .035)[:, None]
        return out


def head(X, age=.5, man=True, seed=1, fat=.3):
    """the whole base mesh with this person's sculpted head; the field is kept for the finer mesh made in person.flesh"""
    F = Field(X, age, man, seed, fat); W = mh.weights()[:, [BI['head'], BI['neck_01'], BI['lid_l'], BI['lid_r']]].sum(1); m = F.h.m; h, _ = F(m.V); h *= sm(m.V[:, 1], F.E[1] - .165, F.E[1] - .13) * keep_lids(F, m.V)
    D = F.h.N; mv = np.zeros_like(X); n = np.zeros(len(X)); i = np.asarray(m.src); np.add.at(mv, i, D * h[:, None]); np.add.at(n, i, 1); X = X + mv / np.maximum(n, 1)[:, None]
    X = X + F.lopsided(X) * sm(X[:, 1], F.E[1] - .165, F.E[1] - .12)[:, None] * (np.abs(X[:, 0]) < .12)[:, None]; X = np.asarray(X); LAST.update(F=F); return X


LAST = {}


def keep_lids(F, V):
    """nothing moves within a millimetre or two of the opening of an eye or the mouth, so eyeballs, lashes and lips still close"""
    from person import opening
    k = np.ones(len(V))
    for q in 'lr':
        a, b, hi, lo = opening(F.h.X, q); x = np.clip(V[:, 0], a, b); u, l = np.polyval(hi, x), np.polyval(lo, x); d = np.maximum(np.maximum(V[:, 1] - u, l - V[:, 1]), np.abs(V[:, 0] - x)); k = np.minimum(k, np.where(V[:, 2] < F.E[2] + .02, sm(d, .0006, .0026), 1))
    return k


def refine(m, px, limit=.0045, passes=2):
    """split the long edges of the front of the head, new points on the curve the normals give, so that masses and folds have a mesh to live on"""
    from mh import Mesh
    E = LAST['F'].E if LAST else None
    for _ in range(passes):
        V, N = m.V, m.normals(); F = m.F; C = V[F].mean(1); zone = (np.abs(C[:, 0]) < .085) & (C[:, 1] > E[1] - .135) & (C[:, 1] < E[1] + .075) & (C[:, 2] < E[2] + .055)
        key = {}; new = []
        def mid(a, b):
            k = (a, b) if a < b else (b, a); 
            if k not in key: key[k] = len(V) + len(new); new.append(k)
            return key[k]
        long_ = set(); ends = {}
        _, w = np.unique(np.round(V, 6), axis=0, return_inverse=True); w = w.ravel()
        for f in F[zone]:
            for a, b in ((f[0], f[1]), (f[1], f[2]), (f[2], f[0])):
                if np.linalg.norm(V[a] - V[b]) > limit: long_.add((min(w[a], w[b]), max(w[a], w[b])))
        G = []
        for f in F:
            a, b, c = map(int, f); s = [(min(w[p], w[q]), max(w[p], w[q])) in long_ for p, q in ((a, b), (b, c), (c, a))]; n = sum(s)
            if n == 0: G.append((a, b, c)); continue
            while not (s[0] and (n != 2 or s[1])): a, b, c = b, c, a; s = s[1:] + s[:1]
            if n == 1: q = mid(a, b); G += [(a, q, c), (q, b, c)]
            elif n == 2: q, r = mid(a, b), mid(b, c); G += [(q, b, r), (a, q, r), (a, r, c)]
            else: q, r, t = mid(a, b), mid(b, c), mid(c, a); G += [(a, q, t), (q, b, r), (t, r, c), (q, r, t)]
        if not new: break
        K = np.array(new); a, b = K[:, 0], K[:, 1]; d = V[b] - V[a]; P = (V[a] + V[b]) / 2 + ((d * N[b]).sum(1)[:, None] * N[b] - (d * N[a]).sum(1)[:, None] * N[a]) / 8
        av = lambda x: np.concatenate([x, (x[a] + x[b]) / 2]); m2 = Mesh(np.concatenate([V, P]), np.array(G), av(m.uv), av(m.W), av(m.C), m.mat); m = m2; px = av(px)
    return m, px


# ---------------------------------------------------------------- hands and the bake
def hand_field(F, Q, N, age, side='_r', veins=1., cords=1.):
    """knuckles, creases, tendons, veins and nails of one hand: height in metres, crease depth, nail mask (0..1)"""
    S = mh.standard(); H, T = S['H'], S['T']; h = np.zeros(len(Q)); cav = np.zeros(len(Q)); nail = np.zeros(len(Q)); r = np.random.default_rng(7)
    seg = lambda q, a, b: (np.clip(((q - a) @ (b - a)) / ((b - a) @ (b - a)), 0, 1), )
    hd = H[BI['hand' + side]]; k1 = [H[BI[f + '_01' + side]] for f in ('index', 'middle', 'ring', 'pinky')]; across = k1[3] - k1[0]; along = k1[1] - hd; back = np.cross(across, along); back /= np.linalg.norm(back)
    if (N[np.linalg.norm(Q - k1[1], axis=1) < .02] @ back > 0).mean() < .5: pass
    m = np.linalg.norm(Q - (k1[1] + hd) / 2, axis=1) < .03; top = Q[m][(N[m] @ back) > .5]; bot = Q[m][(N[m] @ back) < -.5]
    c = (hd + k1[1]) / 2
    if len(top) and len(bot) and np.abs((top - c) @ back).mean() > np.abs((bot - c) @ back).mean(): back = -back        # the bones lie nearer the back of the hand
    for fi, f in enumerate(('index', 'middle', 'ring', 'pinky', 'thumb')):
        J = [H[BI[f'{f}_0{j}{side}']] for j in (1, 2, 3)] + [T[BI[f'{f}_03{side}']]]
        ax = [J[i + 1] - J[i] for i in range(3)]; ax = [a / np.linalg.norm(a) for a in ax]
        up = back if f != 'thumb' else None
        if up is None: near = np.linalg.norm(Q - (J[2] + J[3]) / 2, axis=1) < .02; lat = np.cross(ax[2], back); up = np.cross(lat, ax[2]) * .45 + lat * (.9 if (lat @ (J[2] - k1[1])) > 0 else -.9); up /= np.linalg.norm(up)
        for j in (0, 1, 2):
            a = ax[max(0, j - 1)] + ax[j]; a /= np.linalg.norm(a); u = up - a * (up @ a); u /= np.linalg.norm(u); lt = np.cross(a, u); d = Q - J[j]; x, y = d @ a, d @ lt; on = np.linalg.norm(d, axis=1) < (.017 if j == 0 else .0125); dor = sm(N @ u, .1, .6) * on; pal = sm(-(N @ u), .1, .6) * on
            if j == 0:
                if f != 'thumb': h += dor * .0011 * np.exp(-(x / .006) ** 2 - (y / .006) ** 2)
                continue
            h += dor * (.0005 * np.exp(-(x / .0055) ** 2))                                    # knuckle, and the slack skin over it
            for z in (-.0026, -.0006, .0016, .0032): w = z + .0011 * np.cos(y / .0028) * (1 if z > 0 else -1); e = np.exp(-((x - w) / .00055) ** 2) * dor * np.exp(-(y / .006) ** 2); h -= .00045 * e * (.5 + age); cav = np.maximum(cav, e * .55)
            for z in (-.0008, .0012): e = np.exp(-((x - z) / .0007) ** 2) * pal; h -= .0006 * e; cav = np.maximum(cav, e * .7)
        a = ax[2]; u = up - a * (up @ a); u /= np.linalg.norm(u); lt = np.cross(a, u); tip = J[3]; ln = np.linalg.norm(J[3] - J[2]); d = Q - J[2]; x, y = d @ a, d @ lt; hw = (.0052 if f != 'pinky' else .0042) * (1.22 if f == 'thumb' else 1.); near = (np.linalg.norm(d - a * x[:, None], axis=1) < .013) & (x > 0)
        far = np.percentile(x[near], 99.5) if near.any() else ln; x0, x1 = far - .0135 * (1.15 if f == 'thumb' else 1), far - .0012; mid, hf = (x0 + x1) / 2, (x1 - x0) / 2; q = (np.abs(x - mid) / hf) ** 3 + (np.abs(y) / hw) ** 3; up_ = sm(N @ u, .0, .35) * near
        n = (1 - sm(q, .72, .98)) * up_; ring = np.exp(-((q - 1.05) / .22) ** 2) * up_; nail = np.maximum(nail, n); h += .00025 * n - .0004 * ring + .0003 * np.exp(-((q - 1.7) / .4) ** 2) * up_; cav = np.maximum(cav, ring * .75)
        if f != 'thumb':                                                                      # tendon
            L = np.array([hd + (J[0] - hd) * .25, J[0]]); d = Q - L[0]; e = L[1] - L[0]; t = np.clip(d @ e / (e @ e), 0, 1); v = d - t[:, None] * e; y = np.linalg.norm(np.cross(v, back), axis=1); h += cords * .0007 * (.6 + .5 * age) * np.exp(-(y / .0026) ** 2) * sm(N @ back, .3, .8) * np.sin(np.pi * np.clip(t, 0, 1)) ** .5
    for k in range(4):                                                                        # veins on the back
        a, b = hd + across * r.uniform(-.2, .7), k1[min(k, 3)] + across * .14; e = b - a; d = Q - a; t = np.clip(d @ e / (e @ e), 0, 1); lt = np.cross(e / np.linalg.norm(e), back); y = d @ lt - .003 * np.sin(t * 7 + k); h += veins * .00055 * (.25 + age) * np.exp(-(y / .0014) ** 2) * sm(N @ back, .3, .8) * np.sin(np.pi * t) ** .6
    return h, cav, nail


def raster(uv, F, attrs, n):
    """atlas uv (0..1, v down) triangles -> images of the attributes, and the mask"""
    out = np.zeros((n, n, attrs.shape[1])); hit = np.zeros((n, n), bool); P = uv * n - .5
    for f in F:
        a, b, c = P[f]; x0, y0 = np.floor(np.minimum(np.minimum(a, b), c)).astype(int).clip(0); x1, y1 = np.ceil(np.maximum(np.maximum(a, b), c)).astype(int).clip(max=n - 1) + 1
        if x1 - x0 > 300 or y1 - y0 > 300 or x1 <= x0 or y1 <= y0: continue
        D = (b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1])
        if abs(D) < 1e-9: continue
        yy, xx = np.mgrid[y0:y1, x0:x1]; v = ((xx - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (yy - a[1])) / D; w = ((b[0] - a[0]) * (yy - a[1]) - (xx - a[0]) * (b[1] - a[1])) / D; m = (v >= -.02) & (w >= -.02) & (v + w <= 1.02)
        if m.any(): k = np.c_[1 - v[m] - w[m], v[m], w[m]]; out[yy[m], xx[m]] = k @ attrs[f]; hit[yy[m], xx[m]] = True
    return out, hit


def bake(cell, macro, age, man, fat, n=1024):
    """slopes (du, dv) of the sculpture for one cell of the skin sheet, with crease depth and nails"""
    import uvmap; from scipy import ndimage as nd
    X = mh.body(macro); F = Field(X, age, man, 5, fat); W = mh.weights(); hw = F.h.m; hh = mh.bodypart(X, 'body', lambda i: W[i][:, [k for k, b in enumerate(mh.BONES) if b.endswith('_r') and b[:4] in ('hand', 'inde', 'midd', 'ring', 'pink', 'thum')]].sum(1) > .3)
    H, cav, nail, dU, dV = (np.zeros((n, n)) for _ in range(5)); keep = lambda V: keep_lids(F, V)
    for part, m in (('head', hw), ('hand', hh)):
        uv, pc = uvmap.remap(m.uv, 0); want = list(uvmap.P).index('head' if part == 'head' else 'hand'); f = m.F[(pc[m.F] == want).all(1)]; img, hit = raster(uv * 2, f, np.c_[m.V, m.normals()], n); q, N = img[hit][:, :3], img[hit][:, 3:]; N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-6)
        if part == 'head': h, c = F(q, geo=False); h = h * (.35 + .65 * keep(q)); k = 0 * c
        else: h, c, k = hand_field(F, q, N, age)
        z = np.zeros((n, n)); z[hit] = h; P = img[..., :3]; idx = nd.distance_transform_edt(~hit, return_distances=False, return_indices=True); z = z[tuple(idx)]; P = P[tuple(idx)]
        lu, lv = (np.maximum(np.linalg.norm(np.gradient(P, axis=a), axis=2), 5e-5) for a in (1, 0)); lu, lv = (nd.gaussian_filter(np.where(hit, l, np.median(l[hit])), 1.5) for l in (lu, lv)); su, sv = np.gradient(z, axis=1) / lu, np.gradient(z, axis=0) / lv
        dU[hit], dV[hit] = su[hit].clip(-1.2, 1.2), sv[hit].clip(-1.2, 1.2); cav[hit] = c; nail[hit] = k; H[hit] = h
    return dU, dV, cav, nail, H
