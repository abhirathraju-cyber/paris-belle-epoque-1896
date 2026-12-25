"""raw/m3/temple_raw.glb -> temple_slim.glb: the two baked lights of each corner as two brightnesses in one attribute (_COATL: day, candles; roots, 64 steps), coordinates that nothing reads left out. Their colour comes from the room (light tint in places.json). Then tools/pack-glb.mjs."""
import json, struct, os, sys, numpy as np
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../..', (sys.argv[1:] or ['raw/m3'])[0], ''); NAME = (sys.argv[2:] or ['temple'])[0]; b = open(D + NAME + '_raw.glb', 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20 + n]); B = bytearray(b[28 + n:])
def view(i):
    a = j['accessors'][i]; v = j['bufferViews'][a['bufferView']]; c = {'VEC2': 2, 'VEC3': 3, 'VEC4': 4}[a['type']]; assert a['componentType'] == 5126 and 'byteStride' not in v; return np.frombuffer(memoryview(B), '<f4', a['count'] * c, v.get('byteOffset', 0) + a.get('byteOffset', 0)).reshape(-1, c)
L = np.array([.2126, .7152, .0722]); tot = np.zeros(3); w = 0
for m in j['meshes']:
    for p in m['primitives']:
        A = p['attributes']; k = j['materials'][p['material']]['name'].split('.')[0]
        if '_COATDAY' not in A: continue
        d, g = view(A['_COATDAY']), view(A['_COATGAS']); d2 = d[:, :3] ** 2; tot += d2.sum(0); w += (d2 @ L).sum(); q = lambda c: np.round(np.sqrt(np.maximum(c[:, :3] ** 2 @ L, 0)) * 63) / 63
        out = np.stack([q(d), q(g), np.zeros(len(d)), np.ones(len(d))], 1).astype('f4'); d[:] = out; A['_COATL'] = A.pop('_COATDAY'); A.pop('_COATGAS'); A.pop('TEXCOORD_1', None)
        if k in ('stone', 'iron', 'brass', 'tin', 'wax', 'paper', 'globe', 'ivory', 'tablet', 'velvet', 'leather'): A.pop('TEXCOORD_0', None)
if NAME == 'temple':      # the floors of the two chapels reach under the top step before them at the same height: 6 mm lower, or the two break into speckles
    for m in j['meshes']:
        for p in m['primitives']:
            if j['materials'][p['material']]['name'].split('.')[0] != 'flag': continue
            V = view(p['attributes']['POSITION']); far = np.abs(V[:, 0]); k = (np.abs(V[:, 1] - .45) < .002) & (np.abs(V[:, 2]) < 3.2); i = np.where(k)[0]
            for run in np.split(i, np.where(np.diff(i) > 1)[0] + 1):
                if len(run) and far[run].max() > 9: V[run, 1] -= .006; print('chapel floor', len(run))
P = json.load(open(D + 'places.json')); P['daytint'] = (tot / w).tolist(); json.dump(P, open(D + 'places.json', 'w'))
J = json.dumps(j, separators=(',', ':')).encode(); J += b' ' * (-len(J) % 4); B = bytes(B) + b'\0' * (-len(B) % 4)
open(D + NAME + '_slim.glb', 'wb').write(struct.pack('<4sII', b'glTF', 2, 28 + len(J) + len(B)) + struct.pack('<I4s', len(J), b'JSON') + J + struct.pack('<I4s', len(B), b'BIN\0') + B); print('tint', P['daytint'])
