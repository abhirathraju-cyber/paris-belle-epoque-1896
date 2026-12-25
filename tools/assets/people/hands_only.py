"""python hands_only.py old.glb new.glb out.glb : the clips of old.glb with the finger tracks of new.glb, where they differ. Every other bone, all times and extras stay byte for byte.
For clip files that were made before a change elsewhere (feet, skirts) and must not take it over with the hands."""
import json, struct, sys
import numpy as np
def read(p):
    b = open(p, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; return b, json.loads(b[20:20 + n]), 28 + n
def tracks(g):
    return {(a['name'], g['nodes'][c['target']['node']]['name'], c['target']['path']): (a['samplers'][c['sampler']]['input'], a['samplers'][c['sampler']]['output']) for a in g['animations'] for c in a['channels']}
def where(g, i, base): a = g['accessors'][i]; v = g['bufferViews'][a['bufferView']]; k = {'SCALAR': 1, 'VEC3': 3, 'VEC4': 4}[a['type']]; assert a['componentType'] == 5126 and 'byteStride' not in v; o = base + v.get('byteOffset', 0) + a.get('byteOffset', 0); return o, o + 4 * k * a['count'], k
old, go, bo = read(sys.argv[1]); new, gn, bn = read(sys.argv[2]); out = bytearray(old); O, N = tracks(go), tracks(gn); done = {}
for key, (t, v) in O.items():
    if key[1].split('_')[0] not in ('index', 'middle', 'ring', 'pinky', 'thumb') or key not in N: continue
    a, b, k = where(go, v, bo); c, d, _ = where(gn, N[key][1], bn); x, y = np.frombuffer(old[a:b], np.float32).reshape(-1, k), np.frombuffer(new[c:d], np.float32).reshape(-1, k)
    if x.shape != y.shape: print('left alone, another length:', key); continue
    if np.minimum(np.abs(x - y).max(1), np.abs(x + y).max(1)).max() < .004: continue
    assert [i for i in O.values()].count((t, v)) == 1; out[a:b] = new[c:d]; done.setdefault(key[0], set()).add(key[1][-1])
open(sys.argv[3], 'wb').write(out); print(len(done), 'clips with other hands:', ', '.join(f"{k} ({''.join(sorted(v))})" for k, v in sorted(done.items())))
