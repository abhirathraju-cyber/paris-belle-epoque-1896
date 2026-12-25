"""relook.py [names]: writes the colourings of LOOKS (outfits.py) into the finished models, people-<name>.glb and near-<name>.glb, without building them again.
A dye is a multiplier of the vertex colour of a part, so the part's own mean colour is needed: it is worked out from a dye that is already in the file"""
import json, struct, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.modules.setdefault('bpy', type(sys)('bpy'))
import numpy as np, garments as g, outfits
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'public', 'models')
def base_of(old, L_old):
    """part -> mean colour, worked back from old dyes and the colours they were made from (for files made before the means were kept)"""
    A = {}
    for (n, d), x in zip(L_old['dyes'], old[1:]):
        for part, c in {**d, **({'gigot': d['coat']} if 'coat' in d else {})}.items():
            c = np.array(c)
            if part not in ('skin', 'hair'): c = (c * .66 + c.mean() * .34) * .84 + .009
            for t in (['hair', 'brow', 'moustache', 'beard'] if part == 'hair' else [part]):
                q = x.get('tint', {}).get(str(g.TAGS.index(t)))
                if q and part != 'skin': q = np.array(q); A.setdefault(g.TAGS.index(t), []).append(np.where(q >= 5.99, np.nan, c / (.6 if part == 'hair' else .8) * (.8 if part == 'hair' else .9) / np.maximum(q, 1e-4)))
    r = {k: np.nanmedian(np.array(v), 0) for k, v in A.items()}; r[0] = np.ones(3); return r
def patch(path, L, L_old=None):
    b = open(path, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20 + n]); rest = b[20 + n:]; done = 0
    for q in j['nodes']:
        ex = q.get('extras') or {}
        if 'dyes' not in ex: continue
        base = {int(k): np.array(v) for k, v in ex['base'].items()} if 'base' in ex else base_of(ex['dyes'], L_old or L); ex['base'] = {str(k): [round(float(x), 5) for x in v] for k, v in base.items()}; D, V = outfits.dyes(L, base), [dict(name='as made')]; had = {v['name'].replace(' again', ''): v for v in ex['variants']}
        for name, hide, hat in L.get('variants', []): o = had.get(name) or had.get(name.replace(' again', '')) or {}; V.append(dict(name=name, hide=[g.TAGS.index(t) for t in hide], **({'meshes': o['meshes']} if hat else {})))
        ex.update(dyes=D, variants=V); done += 1
    js = json.dumps(j, separators=(',', ':')).encode(); js += b' ' * (-len(js) % 4); out = b[:12] + struct.pack('<II', len(js), 0x4e4f534a) + js + rest; out = out[:8] + struct.pack('<I', len(out)) + out[12:]; open(path, 'wb').write(out); print(os.path.basename(path), done, 'levels,', len(D), 'dyes x', len(V), 'hats')
if __name__ == '__main__':
    for n in sys.argv[1:]:
        for p in (f'people-{n}', f'near-{n}'):
            if os.path.exists(f'{ROOT}/{p}.glb'): patch(f'{ROOT}/{p}.glb', outfits.LOOKS[n])
