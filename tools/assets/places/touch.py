"""Last touches to the fused statue without Blender: the off fore hoof set under its leg, the crown of the head rounded inside the laurel, normals made anew.
python touch.py raw/places/louis13.glb raw/places/louis13b.glb   (reads horse.obj.json and king.obj.json beside it)"""
import sys, json, struct, os, numpy as np
src, out = sys.argv[1:3]; d = os.path.dirname(src); K = 1.32; f = open(src, 'rb').read(); n = struct.unpack('<I', f[12:16])[0]; g = json.loads(f[20:20 + n]); b = bytearray(f[28 + n:])
king = json.load(open(d + '/king.obj.json')); fet = np.array(json.load(open(d + '/horse.obj.json'))['footFR']) * K
el, er = (np.array(king['eyes'][s][0]) for s in 'lr'); side = (er - el) / np.linalg.norm(er - el); fwd = np.cross([0, 1, 0], side); fwd *= -np.sign(fwd[2]); C = ((el + er) / 2 - fwd * .085 + [0, .012, 0]) * K
def view(i, t, c): a = g['accessors'][i]; v = g['bufferViews'][a['bufferView']]; assert not v.get('byteStride') or v['byteStride'] == c * np.dtype(t).itemsize; return np.frombuffer(b, t, a['count'] * c, v.get('byteOffset', 0) + a.get('byteOffset', 0)).reshape(-1, c)
done = set()
for m in g['meshes']:
    p = m['primitives'][0]; A = p['attributes']
    if g['accessors'][A['POSITION']]['bufferView'] in done: continue      # two levels may share one set of points
    done.add(g['accessors'][A['POSITION']]['bufferView']); P = view(A['POSITION'], '<f4', 3); N = view(A['NORMAL'], '<f4', 3); I = view(p['indices'], '<u2' if g['accessors'][p['indices']]['componentType'] == 5123 else '<u4', 1).reshape(-1, 3); Q = P.astype(float).copy()
    s = (abs(Q[:, 0] - fet[0]) < .13) & (Q[:, 1] < fet[1] + .02) & (Q[:, 1] > .04) & (Q[:, 2] > fet[2] - .06) & (Q[:, 2] < fet[2] + .3)
    if s.any():
        c = Q[s] - fet; h = c[np.linalg.norm(c, axis=1) > .08].mean(0); a0 = np.arctan2(-h[1], -h[2]); w = np.clip((np.linalg.norm(c, axis=1) - .02) / .07, 0, 1) * (np.radians(48) - a0); y, z = c[:, 1].copy(), c[:, 2].copy(); print(m['name'], 'hoof', s.sum(), 'at', round(np.degrees(a0)), 'degrees below forward')
        c[:, 2] = z * np.cos(w) + y * np.sin(w); c[:, 1] = y * np.cos(w) - z * np.sin(w); t = c + fet; t[:, 1] = np.maximum(t[:, 1], .012); Q[s] = t
    r = Q - C; rad = np.hypot(r[:, 0], r[:, 2]) / K; up = r[:, 1] / K; k = (rad < .092) & (up > .05); Q[k, 1] += .055 * K * (1 - (rad[k] / .092) ** 2); print(m['name'], 'crown', k.sum(), 'top', round(Q[:, 1].max(), 2))
    P.setflags(write=True) if not P.flags.writeable else None; P[:] = Q; a = g['accessors'][A['POSITION']]; a['min'], a['max'] = P.min(0).tolist(), P.max(0).tolist()
    _, inv = np.unique(np.round(Q, 5), axis=0, return_inverse=True); inv = inv.ravel(); F = np.cross(Q[I[:, 1]] - Q[I[:, 0]], Q[I[:, 2]] - Q[I[:, 0]]); S = np.zeros((inv.max() + 1, 3)); [np.add.at(S, inv[I[:, j]], F) for j in range(3)]; S /= np.maximum(np.linalg.norm(S, axis=1, keepdims=True), 1e-12); N[:] = S[inv]
j = json.dumps(g, separators=(',', ':')).encode(); j += b' ' * (-len(j) % 4); open(out, 'wb').write(struct.pack('<III', 0x46546c67, 2, 28 + len(j) + len(b)) + struct.pack('<II', len(j), 0x4e4f534a) + j + struct.pack('<II', len(b), 0x004e4942) + bytes(b))
