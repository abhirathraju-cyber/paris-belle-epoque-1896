"""Plain GLB writer (float data, identity rest rotations). pack.mjs quantises and makes the LODs."""
import json, struct
import numpy as np
from mh import BONES, PARENT


def write(path, meshes, H, extras=None, clips=None, name='person', spare=(), maps=False, iris='brown'):
    """meshes: list of Mesh; H: rest joints; clips: {name: dict(R=(frames,bones,4 xyzw), P=(frames,3), fps, extras)}"""
    buf = bytearray(); views, acc = [], []
    def add(a, typ, ct, target=None, mm=False):
        while len(buf) % 4: buf.append(0)
        v = {'buffer': 0, 'byteOffset': len(buf), 'byteLength': a.nbytes}
        if target: v['target'] = target
        views.append(v); buf.extend(a.tobytes())
        d = {'bufferView': len(views) - 1, 'componentType': ct, 'count': len(a), 'type': typ}
        if mm: d['min'] = np.atleast_1d(a.min(0)).astype(float).tolist(); d['max'] = np.atleast_1d(a.max(0)).astype(float).tolist()
        acc.append(d); return len(acc) - 1
    n = len(BONES); nodes = []
    for i, b in enumerate(BONES):
        p = PARENT[i]; t = H[i] - (H[p] if p >= 0 else 0)
        nodes.append({'name': b, 'translation': [float(x) for x in t]})
        k = [j for j in range(n) if PARENT[j] == i]
        if k: nodes[-1]['children'] = k
    ibm = np.repeat(np.eye(4, dtype=np.float32)[None], n, 0); ibm[:, 3, :3] = -H
    g = {'asset': {'version': '2.0', 'generator': 'paris-1896 tools/assets/people'}, 'nodes': nodes}
    g['skins'] = [{'name': 'parisian', 'joints': list(range(n)), 'skeleton': 0, 'inverseBindMatrices': add(ibm.reshape(n, 16), 'MAT4', 5126)}]
    roots = [0]
    if meshes:
        mats, sets = [], []
        for ms in [meshes] + [s for _, s in spare]:
          prims = []; sets.append(prims)
          for m in ms:
              if m.mat not in mats: mats.append(m.mat)
              o = np.argsort(-m.W, axis=1)[:, :4]; w = np.take_along_axis(m.W, o, 1); w[w < .01] = 0
              w = w / np.maximum(w.sum(1, keepdims=True), 1e-6)
              N = m.normals() if m.N is None else m.N
              at = {'POSITION': add(m.V.astype(np.float32), 'VEC3', 5126, 34962, True),
                    'NORMAL': add(N.astype(np.float32), 'VEC3', 5126, 34962),
                    'TEXCOORD_0': add(m.uv.astype(np.float32), 'VEC2', 5126, 34962),
                    'COLOR_0': add(np.clip(m.C[:, :4], 0, 1).astype(np.float32), 'VEC4', 5126, 34962),
                    '_LOOK': add(np.c_[m.C[:, 4:6], np.zeros((len(m.V), 2))].astype(np.float32), 'VEC4', 5126, 34962),
                    'TEXCOORD_1': add((m.C[:, 6:8] if m.C.shape[1] > 7 else np.zeros((len(m.V), 2))).astype(np.float32), 'VEC2', 5126, 34962),
                    'JOINTS_0': add(np.where(w > 0, o, 0).astype(np.uint16), 'VEC4', 5123, 34962),
                    'WEIGHTS_0': add(w.astype(np.float32), 'VEC4', 5126, 34962)}
              prims.append({'attributes': at, 'indices': add(m.F.astype(np.uint32).ravel(), 'SCALAR', 5125, 34963), 'material': mats.index(m.mat)})
        g['materials'] = [{'name': f'{x}@{name}' if (x.startswith(('cloth', 'silk')) and maps) or x in ('skinhd', 'skinhdf') else 'eyehd@' + iris if x == 'eyehd' else x, 'doubleSided': x.startswith('hair')} for x in mats]
        g['meshes'] = [{'name': name if i == 0 else name + '_' + spare[i - 1][0], 'primitives': p} for i, p in enumerate(sets)]
        nodes.append({'name': name, 'mesh': 0, 'skin': 0, 'extras': extras or {}}); roots.append(len(nodes) - 1)
    if clips:
        g['animations'] = []
        for c, d in clips.items():
            f = len(d['R']); t = add((np.arange(f) / d.get('fps', 30)).astype(np.float32), 'SCALAR', 5126, mm=True)
            ch, sa = [], []
            for i in range(n):
                q = d['R'][:, i].astype(np.float32)
                sa.append({'input': t, 'output': add(q, 'VEC4', 5126)}); ch.append({'sampler': len(sa) - 1, 'target': {'node': i, 'path': 'rotation'}})
            sa.append({'input': t, 'output': add(d['P'].astype(np.float32), 'VEC3', 5126)}); ch.append({'sampler': len(sa) - 1, 'target': {'node': 0, 'path': 'translation'}})
            g['animations'].append({'name': c, 'samplers': sa, 'channels': ch, 'extras': d.get('extras', {})})
    g['scenes'] = [{'nodes': roots}]; g['scene'] = 0
    while len(buf) % 4: buf.append(0)
    g.update(accessors=acc, bufferViews=views, buffers=[{'byteLength': len(buf)}])
    j = json.dumps(g).encode(); j += b' ' * (-len(j) % 4)
    with open(path, 'wb') as f:
        f.write(struct.pack('<III', 0x46546C67, 2, 28 + len(j) + len(buf))); f.write(struct.pack('<II', len(j), 0x4E4F534A) + j)
        f.write(struct.pack('<II', len(buf), 0x004E4942) + bytes(buf))
