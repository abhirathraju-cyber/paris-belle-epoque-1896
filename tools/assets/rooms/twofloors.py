"""twofloors.py room_raw.glb...: looks for two faces at the same height over the same place, which break into speckles in the game. Prints where, how large, and which materials."""
import sys, json, struct, numpy as np
CT = {5120: 'i1', 5121: 'u1', 5122: 'i2', 5123: 'u2', 5125: 'u4', 5126: 'f4'}; N = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}
for f in sys.argv[1:]:
    d = open(f, 'rb').read(); n = struct.unpack('<I', d[12:16])[0]; J = json.loads(d[20:20 + n]); B = d[28 + n:]
    def acc(i):
        a = J['accessors'][i]; v = J['bufferViews'][a['bufferView']]; o = v.get('byteOffset', 0) + a.get('byteOffset', 0); k = N[a['type']]; dt = np.dtype(CT[a['componentType']]); s = v.get('byteStride') or dt.itemsize * k
        return np.lib.stride_tricks.as_strided(np.frombuffer(B, dt, count=1, offset=o), (a['count'], k), (s, dt.itemsize)).copy() if False else np.array([np.frombuffer(B, dt, k, o + s * r) for r in range(a['count'])]) if s != dt.itemsize * k else np.frombuffer(B, dt, a['count'] * k, o).reshape(-1, k)
    T, M = [], []
    for nd in J['nodes']:
        if 'mesh' not in nd: continue
        t = np.array(nd.get('translation', [0, 0, 0]), float); sc = np.array(nd.get('scale', [1, 1, 1]), float)
        for p in J['meshes'][nd['mesh']]['primitives']:
            P = acc(p['attributes']['POSITION']).astype(float) * sc + t; I = acc(p['indices']).reshape(-1, 3).astype(int); T.append(P[I]); M += [J['materials'][p['material']]['name'] if 'material' in p else '?'] * len(I)
    T = np.concatenate(T); M = np.array(M); C = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); L = np.linalg.norm(C, axis=1) + 1e-12
    print(f.split('/')[-1])
    for ax, name in ((1, 'up'), (0, 'x'), (2, 'z')):
        for sg in (1, -1):
            if ax == 1 and sg < 0: continue
            k = np.where((sg * C[:, ax] / L > .9995) & (L > 2e-4))[0]; o = [i for i in range(3) if i != ax]; cell = {}; bad = {}
            for i in k:
                q = T[i][:, o]; h = T[i][:, ax].mean(); a = np.floor(q.min(0) / .05).astype(int); b = np.ceil(q.max(0) / .05).astype(int)
                if (b - a).max() > 600: b = np.minimum(b, a + 600)
                X, Y = np.meshgrid(np.arange(a[0], b[0]), np.arange(a[1], b[1]), indexing='ij'); x, y = X * .05 + .025, Y * .05 + .025; e = []
                for j in range(3): u, v = q[j], q[(j + 1) % 3]; e.append((v[0] - u[0]) * (y - u[1]) - (v[1] - u[1]) * (x - u[0]))
                e = np.array(e); ins = (e > 1e-6).all(0) | (e < -1e-6).all(0)
                for c in zip(X[ins], Y[ins]):
                    l = cell.setdefault(c, [])
                    for hh, m in l:
                        if abs(hh - h) < .0025: bad.setdefault((round(h, 2), *sorted((m, M[i]))), set()).add(c)
                    l.append((h, M[i]))
            for (h, m, w), s in sorted(bad.items(), key=lambda e: -len(e[1]))[:6]:
                if len(s) > 12: g = np.array(list(s)) * .05; print('  ', name, 'at', h, m, w, '%.2f m2' % (len(s) * .0025), 'from', g.min(0).round(1), 'to', g.max(0).round(1))
