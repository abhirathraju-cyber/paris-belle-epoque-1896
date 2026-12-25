"""The runtime uploads images with flipY on, so atlas faces need v turned over (glTF counts v from the top). Patches a raw, unpacked GLB in place.
python flipv.py x.glb signs,posters,leaves     run once per export; lib.export() already does it for signs and posters"""
import json, struct, sys
import numpy as np
def flip(path, mats):
    b = bytearray(open(path, 'rb').read()); n = struct.unpack_from('<I', b, 12)[0]; j = json.loads(b[20:20 + n]); base = 28 + n; done = set()
    if j.get('asset', {}).get('extras', {}).get('vflip'): print('already flipped', path); return
    for m in j['meshes']:
        for p in m['primitives']:
            if 'material' in p and j['materials'][p['material']]['name'].split('.')[0] in mats: done.add(p['attributes']['TEXCOORD_0'])
            elif 'TEXCOORD_0' in p['attributes']: assert p['attributes']['TEXCOORD_0'] not in done, 'shared uv accessor'
    for i in done:
        a = j['accessors'][i]; v = j['bufferViews'][a['bufferView']]; assert a['componentType'] == 5126 and v.get('byteStride', 8) == 8
        u = np.frombuffer(b, '<f4', a['count'] * 2, base + v.get('byteOffset', 0) + a.get('byteOffset', 0)); u[1::2] = 1 - u[1::2]
    j['asset'].setdefault('extras', {})['vflip'] = 1; h = json.dumps(j, separators=(',', ':')).encode(); h += b' ' * (-len(h) % 4); rest = bytes(b[20 + n:])
    open(path, 'wb').write(struct.pack('<4sIIII', b'glTF', 2, 20 + len(h) + len(rest), len(h), 0x4E4F534A) + h + rest); print('v flipped on', len(done), 'primitives', path)
if __name__ == '__main__': flip(sys.argv[1], sys.argv[2].split(','))
