"""Soot. Works out for every point how open it lies, and from that how much rain washes it and how much smoke stays: blender -b ... --python shade.py -- in.npz out.npz [rays]
Vertex colour alpha: 1 washed and open, 0 dirty and closed."""
import sys, time, numpy as np
from mathutils.bvhtree import BVHTree
from mathutils import Vector
a = sys.argv[sys.argv.index('--') + 1:]; Z = dict(np.load(a[0])); R = int(a[2]) if len(a) > 2 else 20; t0 = time.time(); V, F, k = [], [], 0
def solid(P, I):
    global k
    V.append(P); F.append(I + k); k += len(P)
for n in list(Z):
    q = n.split('|')
    if q[0] == 'body' and q[2] == 'P' and q[1] not in ('iron', 'lampglass', 'flame', 'canvas'): solid(Z[n], Z[f'body|{q[1]}|I'])
    if q[0] == 'inst' and q[1] not in ('baluster', 'herald'):
        for m in {x.split('|')[2] for x in Z if x.startswith(f'part|{q[1]}|')}:
            P, I = Z[f'part|{q[1]}|{m}|P'], Z[f'part|{q[1]}|{m}|I']
            for M in Z[n]: solid(P @ M[:3, :3].T + M[:3, 3], I)
def tree(V, F): return BVHTree.FromPolygons(np.concatenate(V).tolist(), np.concatenate(F).tolist(), all_triangles=True)
T = tree(V, F); print('tree', k, round(time.time() - t0, 1), flush=True); g = np.random.RandomState(3); i = np.arange(R) + .5; ph = i * 2.399963; r = np.sqrt(i / R); HD = np.stack([r * np.cos(ph), r * np.sin(ph), np.sqrt(1 - r * r)], 1); RAIN = np.array([(0, 1, 0), (.18, .97, .1), (-.18, .97, .1), (0, .95, .3), (0, .95, -.3), (.35, .9, .1), (-.35, .9, .1)]); RAIN /= np.linalg.norm(RAIN, axis=1)[:, None]
def open_(tr, P, N, far=2.2, rain=True):
    """share of rays that get away (near and deep corners), share of the rain that arrives"""
    key = np.concatenate([np.round(P * 25), np.round(N * 6)], 1).astype(int); _, first, inv = np.unique(key, axis=0, return_index=True, return_inverse=True); inv = inv.ravel(); o = np.empty((len(first), 2)); cast = tr.ray_cast
    for j, f in enumerate(first):
        n = N[f] / (np.linalg.norm(N[f]) + 1e-9); u = np.cross(n, (0, 1, 0) if abs(n[1]) < .9 else (1, 0, 0)); u /= np.linalg.norm(u); w = np.cross(n, u); p = Vector((P[f] + n * .03).tolist()); s = 0.
        for d in (HD @ np.stack([u, w, n])).tolist(): h = cast(p, d, far)[3]; s += 1 if h is None else (h / far) ** .7 * .8
        e = 0
        if rain:
            for d in RAIN.tolist(): e += cast(p, d, 25)[3] is None
        o[j] = s / R, e / len(RAIN)
    return o[inv]
def grime(P, N, ao, rain):
    """pale where the rain runs, black under and on the ledges and round the flues, grey splash at the foot"""
    u, y, up = np.abs(P[:, 0]), P[:, 1], N[:, 1]; n = np.sin(P[:, 0] * 1.9 + P[:, 2] * 2.3) * np.sin(y * .7 + P[:, 0] * .6) * .05; sm = lambda a, b, x: np.clip((x - a) / (b - a), 0, 1) ** 2 * (3 - 2 * np.clip((x - a) / (b - a), 0, 1))
    a = .44 + .56 * np.clip((ao - .2) / .48, 0, 1) ** .75; a *= .8 + .2 * rain; run = .5 + .5 * np.sin(P[:, 0] * 3.7 + np.sin(P[:, 0] * 1.3) * 2 + P[:, 2] * 3.1)
    for e in (3.1, 9.4, 17.4, 24.8, 25.6): d = e - y; a -= .2 * run * np.where(d > -.1, np.exp(-np.clip(d, 0, 9) / .8), 0) * (1 - np.abs(up))
    flue = np.where((u > 50) | (P[:, 2] < -60), sm(31.5, 36, y), sm(35, 40.5, y)); a -= .62 * flue; a -= .16 * np.clip(1 - y / 1.2, 0, 1); a -= .26 * np.clip(-up, 0, 1) + .3 * np.clip(up - .3, 0, 1) * (y > 4); return np.clip(a + n, .08, 1)
for n in list(Z):
    q = n.split('|')
    if q[-1] != 'C' or q[-2] in ('iron', 'lampglass', 'flame', 'window', 'canvas', 'enamel', 'bronze'): continue
    P, N = Z[n[:-1] + 'P'], Z[n[:-1] + 'N']
    if q[0] == 'body': o = open_(T, P, N)
    else: s = .5 if q[1] in ('capital', 'bracket') else 1; o = open_(tree([P], [Z[n[:-1] + 'I']]), P, N, .5 * s, False); o[:, 1] = .7 if q[1] in ('capital', 'bracket') else .55; P = P * [1, 0, 1] + [0, 9, 0]
    Z[n][:, 3] = np.round(grime(P, N, o[:, 0], o[:, 1]) * 24) / 24; print(n, len(P), round(float(Z[n][:, 3].mean()), 2), round(time.time() - t0, 1), flush=True)
np.savez(a[1], **Z)
