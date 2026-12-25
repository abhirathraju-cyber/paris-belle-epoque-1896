"""near_s.npz + far.npz -> one GLB: node "body" (merged, by material), one node for each repeated part (extras.at: 12 numbers a place), node "far" (all in one).
Run: py join.py <dir> out.glb. Moves the origin from the middle of the west front to the middle of the plan."""
import sys, json, numpy as np
from mesh import write_glb
BACK = 44.7; d, out = sys.argv[1:3]; N, F = np.load(f'{d}/near_s.npz'), np.load(f'{d}/far.npz')
def tree(Z):
    b, p, i = {}, {}, {}
    for k in Z.files:
        q = k.split('|')
        if q[0] == 'body': b.setdefault(q[1], {})[q[2]] = Z[k].copy()
        elif q[0] == 'part': p.setdefault(q[1], {}).setdefault(q[2], {})[q[3]] = Z[k].copy()
        else: i[q[1]] = Z[k].copy()
    return b, p, i
b, p, i = tree(N); fb, fp, fi = tree(F)
for n, Ms in fi.items():          # far: the statues go into the walls
    for m, q in fp[n].items():
        for M in Ms: t = fb[m]; k = len(t['P']); t['P'] = np.concatenate([t['P'], q['P'] @ M[:3, :3].T + M[:3, 3]]); t['N'] = np.concatenate([t['N'], q['N'] @ M[:3, :3].T]); t['UV'] = np.concatenate([t['UV'], q['UV']]); t['C'] = np.concatenate([t['C'], q['C']]); t['I'] = np.concatenate([t['I'], q['I'] + k])
for m, q in fb.items():
    if m in ('limestone', 'limestoneAshlar', 'zinc', 'slate', 'bronze'): q['C'][:, 3] = np.clip(.72 - .35 * np.clip(-q['N'][:, 1], 0, 1) - .25 * (q['P'][:, 1] > 38), .1, 1)
for t in (b, fb):
    for q in t.values(): q['P'][:, 2] += BACK
for M in i.values(): M[:, 2, 3] += BACK
write_glb(out, [dict(name='body', parts=b)] + [dict(name=n, parts=p[n], at=i[n]) for n in i] + [dict(name='far', parts=fb)])
c = lambda t: sum(len(q['I']) for q in t.values()); print('near', c(b) + sum(c(p[n]) * len(i[n]) for n in i), 'draws', len(b) + sum(len(p[n]) for n in i), 'far', c(fb), 'draws', len(fb), {m: len(q['I']) for m, q in fb.items()})
