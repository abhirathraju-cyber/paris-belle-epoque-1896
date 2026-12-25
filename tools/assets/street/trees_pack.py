"""Leaf atlas (six cells of 512: three plane leaves, chestnut leaf, chestnut candle, spare) and the leafy shoots.
python3 tools/assets/street/trees_pack.py   -> public/tex/leaves.webp, leaves.json, public/models/trees_leaves.bin (gzip)"""
import os, json, gzip, struct, numpy as np
from PIL import Image
from scipy.ndimage import distance_transform_edt as edt
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '../../..')); R = ROOT + '/raw/street/trees'; T = ROOT + '/public/tex'; C = 512
im = np.zeros((C * 2, C * 3, 4), 'u1'); im[..., :3] = (88, 104, 52)
for i, f in enumerate(('t_pa_u', 't_pb_u', 't_pc_u', 'cell_cleaf_c', 'cell_candle_c')):
    a = Image.open(f'{R}/{f}.png').convert('RGBA'); p = np.asarray(a).astype(float); m = p[..., 3] > 200; ix = edt(~m, return_distances=False, return_indices=True); col = Image.fromarray(p[..., :3][ix[0], ix[1]].astype('u1')).resize((C, C), Image.LANCZOS); al = a.split()[3].resize((C, C), Image.LANCZOS)
    y, x = divmod(i, 3); q = np.dstack([np.asarray(col), np.asarray(al)]); q[:3, :, 3] = q[-3:, :, 3] = 0; q[:, :3, 3] = q[:, -3:, 3] = 0; im[y*C:y*C+C, x*C:x*C+C] = q
Image.fromarray(im, 'RGBA').save(T + '/leaves.webp', quality=86, alpha_quality=80, method=6, exact=True)
json.dump(dict(size=[C * 3, C * 2], alphaTest=.42, cells=dict(plane_1=[0, 0], plane_2=[1, 0], plane_3=[2, 0], chestnut=[0, 1], candle=[1, 1]), note='512 px cells, column and row from the top left. Built into leaf meshes by src/world/trees.ts'), open(T + '/leaves.json', 'w'), indent=1)
head, data = {}, b''
for n in ('plane_a', 'plane_b', 'plane_c', 'chestnut_a'):
    z = np.load(f'{ROOT}/artifacts/street/trees/{n}.npz'); A = z['A']; P = A[:, [0, 2, 1]] * (1, 1, -1); lo, hi = P.min(0), P.max(0)                     # Blender to three: (x, z, -y)
    Q = A[:, 3:7][:, [0, 2, 1, 3]] * (1, 1, -1, 1); Q *= np.sign(Q[:, 3:]) + (Q[:, 3:] == 0); u8 = lambda v: np.clip(np.round(v * 255), 0, 255).astype('u1')
    cols = [np.round((P - lo) / (hi - lo) * 65535).astype('<u2').T.tobytes(), np.round(Q[:, :3] * 127).astype('i1').T.tobytes(), u8(A[:, 7] / .7).tobytes(), u8(A[:, 8]).tobytes(), u8(A[:, 9]).tobytes(), u8(A[:, 10]).tobytes(), u8(A[:, 11]).tobytes(), A[:, 12].astype('u1').tobytes()]
    c, r = z['c'], z['r']; head[n] = dict(n=len(A), at=len(data), lo=lo.tolist(), hi=hi.tolist(), c=[c[0], c[2], -c[1]], r=[r[0], r[2], r[1]]); b = b''.join(cols); data += b + b'\0' * (-len(b) % 4)
h = json.dumps(head).encode(); h += b' ' * (-len(h) % 4); f = ROOT + '/public/models/trees_leaves.bin'; open(f, 'wb').write(gzip.compress(struct.pack('<I', len(h)) + h + data, 9, mtime=0)); print(os.path.getsize(f) // 1024, 'kB leaves', os.path.getsize(T + '/leaves.webp') // 1024, 'kB atlas')
