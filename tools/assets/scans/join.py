"""join.py <name> : the dressed scan as one skinned mesh in the rest pose, artifacts/scans/<name>.glb (float data); pack.mjs thins it to three levels as public/models/people-s-<name>.glb.
COLOR_0: dye (a quarter: the shader multiplies by four) and openness. _LOOK.x: number of the piece, for dress(). _FAR: colour of the place, _REST: position on the shared joints; both for the lower levels, which have no picture."""
import json, os, struct, sys, numpy as np, cv2
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import scan, rig, looks, face
name = sys.argv[1]; m = dict(np.load(os.path.join(scan.WORK, name + '-mesh.npz'))); H = m['H']; buf = bytearray(); views, acc = [], []; L = looks.PEOPLE[name]
def add(a, typ, ct, target=None):
    while len(buf) % 4: buf.append(0)
    views.append({'buffer': 0, 'byteOffset': len(buf), 'byteLength': a.nbytes, **({'target': target} if target else {})}); buf.extend(a.tobytes()); d = {'bufferView': len(views) - 1, 'componentType': ct, 'count': len(a), 'type': typ}
    if typ == 'VEC3': d['min'], d['max'] = a.min(0).astype(float).tolist(), a.max(0).astype(float).tolist()
    acc.append(d); return len(acc) - 1
n = len(rig.BONES); SAME = {}
if 'mirror' in L:                                                     # one good hand for both: the other wears the same picture the other way round
    a, b = L['mirror']; nm = [str(q) for q in m['names']]; i = nm.index(a); j = np.nonzero(m['own'] == i)[0]; k = np.full(len(m['V']), -1); k[j] = np.arange(len(j)) + len(m['V']); f0 = m['F'][m['own'][m['F'][:, 0]] == i]; X = np.array([-1., 1, 1]); swap = [rig.BI[q[:-2] + ('_l' if q.endswith('_r') else '_r')] if q[-2:] in ('_r', '_l') else rig.BI[q] for q in rig.BONES]
    ha, hb = rig.BI['hand_' + a[-1]], rig.BI['hand_' + b[-1]]; W1 = np.zeros((len(j), n)); W1[:, swap] = m['W'][j]
    new = dict(V=(m['V'][j] - H[ha]) * X + H[hb], N=m['N'][j] * X, uv=m['uv'][j], W=W1, ao=m['ao'][j], own=np.full(len(j), len(nm)), scanV=m['scanV'][j] * X + [10, 0, 0]); [m.__setitem__(q, np.concatenate([m[q], v])) for q, v in new.items()]; m['F'] = np.concatenate([m['F'], k[f0][:, ::-1]]); m['names'] = np.array(nm + [b]); m['kinds'] = np.array([str(q) for q in m['kinds']] + ['skin']); SAME[len(nm)] = i
if 'patch' in L:                                                      # triangles too small to have texels of their own wear the picture of the nearest one that has
    from scipy.spatial import cKDTree
    ID_ = np.load(os.path.join(scan.WORK, name + '-bake.npz'))['id']; z_ = ID_.shape[0]; nm = [str(q) for q in m['names']]; at = lambda uv: ID_[np.clip((uv[:, 1] * z_).astype(int), 0, z_ - 1), np.clip((uv[:, 0] * z_).astype(int), 0, z_ - 1)]
    for part in L['patch']:
        i = nm.index(part); t = m['uv'][m['F']]; bad = np.nonzero((m['own'][m['F'][:, 0]] == i) & ((at(t.mean(1)) != i) | np.any([at(t[:, q] * .8 + t.mean(1) * .2) != i for q in range(3)], 0)))[0]; mine = np.nonzero(m['own'] == i)[0]; good = mine[(at(m['uv'][mine]) == i) & ~np.isin(mine, m['F'][bad])]
        near = good[cKDTree(m['V'][good]).query(m['V'][m['F'][bad]].mean(1))[1]]; old = m['F'][bad].ravel(); k = np.arange(len(old)) + len(m['V'])
        for q in ('V', 'N', 'uv', 'W', 'ao', 'own', 'scanV'): m[q] = np.concatenate([m[q], m['uv'][np.repeat(near, 3)] if q == 'uv' else m[q][old]])
        m['F'] = m['F'].copy(); m['F'][bad] = k.reshape(-1, 3); print('PATCH', part, len(bad), 'triangles')
V, W = m['V'].copy(), m['W']; o = np.argsort(-W, 1)[:, :4]; w = np.take_along_axis(W, o, 1); w[w < .01] = 0; w /= w.sum(1, keepdims=True); f = m['F']; own = m['own']; f = f[np.argsort(own[f[:, 0]], kind='stable')]
names = [str(a) for a in m['names']]
# another face (face.py): moved in the scan's pose, where the head stands upright; the head bone's turn is none there, only its size
P0 = m['scanV']; P1 = P0.copy(); on = np.isin(own, [i for i, a in enumerate(names) if a in ('head', 'moustache', 'beard', 'hair', 'bun')]); P1[on] = face.warp(P0[on], L['landmarks'], L['face'])
if 'hat' in L: j = own == names.index('hat'); c0 = P0[j].mean(0); P1[j] = c0 + (P0[j] - c0) * L['hat']
def iron(part, x, y, z, r):                           # crumples of the scan, smoothed away round a point; lower side of a brim kept under its upper side
    j = np.nonzero(own == names.index(part))[0]; _, i = np.unique(np.round(P0[j], 6), axis=0, return_inverse=True); i = i.ravel(); n = i.max() + 1; Q = np.zeros((n, 3)); Q[i] = P1[j]; k = np.full(len(P0), -1); k[j] = i; f0 = k[m['F'][k[m['F'][:, 0]] >= 0]]; E = np.r_[f0[:, [0, 1]], f0[:, [1, 2]], f0[:, [2, 0]]]; E = np.r_[E, E[:, ::-1]]; d = np.bincount(E[:, 0], minlength=n)[:, None] + 1e-9; g = np.exp(-(np.linalg.norm(Q - [x, y, z], axis=1) / r) ** 4)[:, None]
    for _ in range(40): Q = Q + .6 * g * (np.stack([np.bincount(E[:, 0], Q[E[:, 1], c], n) for c in range(3)], 1) / d - Q)
    down = np.zeros(n); np.add.at(down, i, m['N'][j, 1]); Q[:, 1] -= .004 * g[:, 0] * (down < 0) * (part == 'hat'); P1[j] = Q[i]
for q in L.get('iron', []): iron(*q)
if 'tuck' in L:                                                       # what a hat hides of the forehead, drawn in so that it cannot come through: from this height, over this much, by this much
    y0, dy, by = L['tuck']; j = own == names.index('head'); t = np.clip((P0[j, 1] - y0) / dy, 0, 1); d = P1[j] - P1[j].mean(0); d[:, 1] = 0; P1[j] = P1[j] - by * (t * t * (3 - 2 * t))[:, None] * d / (np.linalg.norm(d, axis=1)[:, None] + 1e-9) * (P0[j, 2] < -.02)[:, None]
    P1[j, 1] -= .85 * np.clip(P0[j, 1] - y0 - dy, 0, 1)
def vn(P): t = P[m['F']]; q = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); _, i = np.unique(np.round(P0, 6), axis=0, return_inverse=True); i = i.ravel(); N = np.zeros((i.max() + 1, 3)); [np.add.at(N, i[m['F'][:, k]], q) for k in range(3)]; return (N / (np.linalg.norm(N, axis=1, keepdims=True) + 1e-15))[i]
V += (P1 - P0) / float(m['s']); mv = (on | np.isin(own, [names.index(q[0]) for q in L.get('iron', [])])) & (np.abs(P1 - P0).max(1) > 1e-5); NN = m['N'].copy(); NN[mv] = vn(P1)[mv]; print('FACE moved, most %.1f mm, mean %.1f' % (np.linalg.norm(P1 - P0, axis=1)[on].max() * 1e3, np.linalg.norm(P1 - P0, axis=1)[mv].mean() * 1e3))
print('low', V[:, 1].min(), 'high', V[:, 1].max(), 'scale', float(m['s'])); nodes = []
for i, b in enumerate(rig.BONES): t = H[i] - (H[rig.PARENT[i]] if rig.PARENT[i] >= 0 else 0); k = [j for j in range(n) if rig.PARENT[j] == i]; nodes.append({'name': b, 'translation': [float(x) for x in t], **({'children': k} if k else {})})
ibm = np.repeat(np.eye(4, dtype=np.float32)[None], n, 0); ibm[:, 3, :3] = -H; cnt = [int((own[f[:, 0]] == i).sum()) for i in range(len(names))]
# the colour of the place, averaged over a centimetre or so, never across the edge of a piece
c = np.array(Image.open(os.path.join(scan.ROOT, 'public/tex/scan-' + name, 'c.webp')).convert('RGB')) / 255.; c = np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4).astype(np.float32); ID = np.load(os.path.join(scan.WORK, name + '-bake.npz'))['id']; z = c.shape[0]; far = np.zeros((len(V), 3)); q = np.clip((m['uv'] * z).astype(int), 0, z - 1)
for i in range(len(names)):
    a = (ID == SAME.get(i, i)).astype(np.float32); s = max(1., (.003 if names[i] == 'head' else .010) * float(m['k'])); g = cv2.GaussianBlur(a, (0, 0), s); b = cv2.GaussianBlur(c * a[..., None], (0, 0), s) / np.maximum(g, 1e-4)[..., None]; j = own == i; far[j] = b[q[j, 1], q[j, 0]]
ao = m['ao'].copy(); E_ = np.r_[m['F'][:, [0, 1]], m['F'][:, [1, 2]], m['F'][:, [2, 0]]]; E_ = np.r_[E_, E_[:, ::-1]]; d_ = np.bincount(E_[:, 0], minlength=len(ao)) + 1e-9
for _ in range(6): ao = .4 * ao + .6 * np.bincount(E_[:, 0], ao[E_[:, 1]], len(ao)) / d_                # no saw teeth where a thin mesh meets a dark edge
rest = V + np.einsum('ijk,ij->ik', (rig.CANON - H)[o], w)
look = np.stack([own / 255., own * 0], 1); dyes = [{'name': a, **({'tint': {str(i): v for i, p in enumerate(names) for k, v in t.items() if p.split('_')[0] == k}} if t else {})} for a, t in L['dyes']]
at = dict(POSITION=add(V.astype('f4'), 'VEC3', 5126, 34962), NORMAL=add(NN.astype('f4'), 'VEC3', 5126, 34962), TEXCOORD_0=add(m['uv'].astype('f4'), 'VEC2', 5126, 34962), COLOR_0=add(np.c_[np.full((len(V), 3), .25), ao].astype('f4'), 'VEC4', 5126, 34962), JOINTS_0=add(np.where(w > 0, o, 0).astype('u2'), 'VEC4', 5123, 34962), WEIGHTS_0=add(w.astype('f4'), 'VEC4', 5126, 34962), _LOOK=add(look.astype('f4'), 'VEC2', 5126, 34962), _FAR=add(far.astype('f4'), 'VEC3', 5126, 34962), _REST=add(rest.astype('f4'), 'VEC3', 5126, 34962))
ex = {'scale': round(float(m['s']), 4), 'height': round(float(V[:, 1].max() * m['s']), 3), 'clips': L['clips'], 'dyes': dyes, 'variants': [{'name': 'as made', 'hide': []}], 'parts': [[a, c] for a, c in zip(names, cnt)]}
g = {'asset': {'version': '2.0', 'generator': 'paris-1896 tools/assets/scans'}, 'nodes': nodes + [{'name': 's-' + name, 'mesh': 0, 'skin': 0, 'extras': ex}], 'skins': [{'name': 'parisian', 'joints': list(range(n)), 'skeleton': 0, 'inverseBindMatrices': add(ibm.reshape(n, 16), 'MAT4', 5126)}], 'materials': [{'name': f"scan@{name}:{round(float(m['size'] / m['k']) * 1000)}"}, {'name': 'horn'}], 'meshes': [{'name': 's-' + name, 'primitives': [{'attributes': at, 'indices': add(f.astype('u4').ravel(), 'SCALAR', 5125, 34963), 'material': 0}]}], 'scenes': [{'nodes': [0, n]}], 'scene': 0, 'accessors': acc, 'bufferViews': views}
while len(buf) % 4: buf.append(0)
g['buffers'] = [{'byteLength': len(buf)}]; j = json.dumps(g).encode(); j += b' ' * (-len(j) % 4)
open(os.path.join(scan.WORK, name + '.glb'), 'wb').write(struct.pack('<III', 0x46546C67, 2, 28 + len(j) + len(buf)) + struct.pack('<II', len(j), 0x4E4F534A) + j + struct.pack('<II', len(buf), 0x004E4942) + bytes(buf))
