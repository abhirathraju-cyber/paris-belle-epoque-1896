"""blender -b --factory-startup --python-exit-code 1 --python tools/assets/people/build.py -- <name> [...]   -> artifacts/people/raw/<name>.glb; then pack.mjs"""
import sys, os, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import builtins; _p = builtins.print; builtins.print = lambda *a, **k: _p(*a, **{**k, 'flush': True})
import numpy as np, mh, glb, drape, garments as g, outfits, person, near
from mh import Mesh
OUT = mh.ROOT + '/artifacts/people/raw'; os.makedirs(OUT, exist_ok=True)
a = sys.argv[sys.argv.index('--') + 1:]; fast = 'fast' in a
if a[0] == 'bank': near.bank(a[2:], near.WOMAN if a[1] == 'women' else near.MACRO, a[1]); sys.exit(0)
for n in [x for x in a if x != 'fast'] or outfits.CAST:
    t = time.time(); drape.CHARTS.clear(); near.BARE = n.startswith('bare-'); file = n; n = n.replace('bare-', 'near-'); p = outfits.CAST[n](); ms = [p['skin']] + p['wear'].out + p.get('extra', []); mats = {}
    g.tagged(p['skin'], 'skin'); g.tagged(p['eyes'], 'eye')
    if 'scalp' in p: p['skin'].C[p['scalp'], 4] = g.TAGS.index('hair') / 255          # dyed with the hair
    for m, j in zip((p['skin'], p['hair']), p.get('jaw', ())): m.C[:, 5] = .45 * j          # below .5, or the packer would keep every point
    ms = g.hide(g.tuck(ms))
    if 'under' in p: near.covered(ms, p['wear'], *p['under'])
    if not fast: g.occlusion(ms + [p['hair']], 36)
    if p.get('fine'): import heads; heads.after(ms, p)
    elif n.startswith('near-'):          # strands of brow and lash are not solid: under them the lid would go black, most of all when it shuts
        L_ = lambda m: m.W[:, [mh.BI['lid_l'], mh.BI['lid_r']]].sum(1); q = max((m for m in ms if m.mat.startswith('skin')), key=lambda m: L_(m).max()); assert L_(q).max() > .9          # the skin as hide() left it: p['skin'] is no longer the one that is written
        C = p.get('centres') or person.CENTRES(p['X']); e = np.min([np.linalg.norm((q.V - C[i]) * [1, 1, .6], axis=1) for i in 'lr'], 0); w = np.clip((.040 - e) / .014, 0, 1); lid = q.W[:, [mh.BI['lid_l'], mh.BI['lid_r']]].sum(1); w = w * (.78 + .12 * np.clip(lid, 0, 1)); q.C[:, 3] += (1 - q.C[:, 3]) * w
        N_ = q.normals() if q.N is None else q.N.copy(); s_ = np.array([C['r' if x > 0 else 'l'] for x in q.V[:, 0]]) if C['r'][0] > 0 else np.array([C['l' if x > 0 else 'r'] for x in q.V[:, 0]]); r_ = q.V - s_; r_ /= np.linalg.norm(r_, axis=1)[:, None]; k_ = (.75 * np.clip(lid * 1.4, 0, 1) * (q.V[:, 2] < s_[:, 2]))[:, None]; N_ = N_ * (1 - k_) + r_ * k_; q.N = N_ / np.linalg.norm(N_, axis=1)[:, None]          # the skin of an open lid faces down under the brow: rolled shut it would face the ground, so it takes the eyeball's own direction
        q.C[:, 3] = np.maximum(q.C[:, 3], .85 * np.clip(lid * 1.4, 0, 1)); print('   lids: %d points turned to the eyeball' % (lid > .3).sum())
        h = p['hair']; c, i_ = np.unique(np.floor(h.V / .009).astype(int), axis=0, return_inverse=True); i_ = i_.ravel(); k = np.bincount(i_); ao = np.bincount(i_, h.C[:, 3]) / k; at = {tuple(q): j for j, q in enumerate(c)}; s1, s2 = np.zeros(len(c)), np.zeros(len(c))
        for d in np.ndindex(3, 3, 3):          # one strand beside another must not be black and its neighbour light: shade belongs to the mass of hair
            o = np.array([at.get((q[0] + d[0] - 1, q[1] + d[1] - 1, q[2] + d[2] - 1), -1) for q in c]); f = o >= 0; w_ = k[o[f]] * .5 ** np.abs(np.array(d) - 1).sum(); s1[f] += ao[o[f]] * w_; s2[f] += w_
        h.C[:, 3] = .15 * h.C[:, 3] + .85 * (s1 / s2)[i_]
    for m in ms:
        if hasattr(m, 'bare'): m.C[:, 3] = np.maximum(m.C[:, 3], .62)          # light cotton in an opening is never black
    if 'match' in p: near.match(p, ms, p['match'])
    look = outfits.looks(p, ms); maps = drape.atlas(ms + [p['eyes'], p['hair']] + [m for _, l in p.get('spare', []) for m in l], f'{OUT}/drape-{file}.npy', N=p.get('atlas', 1024))
    for m in ms + [p['eyes'], p['hair']]: mats.setdefault(m.mat, []).append(m)
    for m in p.get('wet', []): mats.setdefault(m.mat, []).append(m)
    order = ['skin', 'skinhd', 'skinhdf', 'eye', 'eyehd', 'eyewet', 'cornea', 'hair', 'hairstrand', 'hairhd']; J = [Mesh.join([Mesh(m.V, m.F, m.uv, m.W, m.C, k, m.normals() if m.N is None else m.N) for m in v], k) for k, v in sorted(mats.items(), key=lambda kv: (order.index(kv[0]) if kv[0] in order else 9, kv[0]))]
    if p.get('clothes_only'): J = [m for m in J if m.mat.startswith('cloth')]; p['spare'] = []
    ex = dict(lod=0, scale=p['scale'], height=p['height'], clips=p['clips'], triangles=int(sum(len(m.F) for m in J)), **look)
    spare = []
    for k, alt in p.get('spare', []):
        if not fast: g.occlusion(alt, 36)
        by = {}; [by.setdefault(m.mat, []).append(m) for m in alt]; spare.append((k, [Mesh.join([Mesh(m.V, m.F, m.uv, m.W, m.C, q, m.normals() if m.N is None else m.N) for m in v], q) for q, v in by.items()]))
    H = mh.standard()['H'].copy()
    for q, c in (p.get('centres') or person.CENTRES(p['X'])).items(): H[mh.BI['eye_' + q]] = H[mh.BI['lid_' + q]] = c
    glb.write(f'{OUT}/{file}.glb', J, H, ex, name=n, spare=spare, maps=bool(maps), iris=p.get('iris', 'brown')); print('BUILT', n, {m.mat: len(m.F) for m in J}, 'total', ex['triangles'], '%.0f s' % (time.time() - t))
