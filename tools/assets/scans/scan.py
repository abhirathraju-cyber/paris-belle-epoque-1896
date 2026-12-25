"""Reading an HSRD-100 scan (LOD1 OBJ, Z up, front +Y) into our frame: metres, +Y up, front -Z, right hand +X. numpy only."""
import os, numpy as np
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '../../..')); RAW = os.path.join(ROOT, 'raw/people/hsrd/scan'); WORK = os.path.join(ROOT, 'artifacts/scans')

TURN = {'HSR0161-Body-006': (-.08, -.115, -47., 1.49, 1.57)}                          # heads that look aside, turned to the front: axis x, z, degrees, from and to height


def straight(name, V):
    if name not in TURN: return V
    x, z, a, y0, y1 = TURN[name]; t = np.clip((V[:, 1] - y0) / (y1 - y0), 0, 1); t = np.radians(a) * t * t * (3 - 2 * t) * (np.hypot(V[:, 0] - x, V[:, 2] - z) < .19); dx, dz = V[:, 0] - x, V[:, 2] - z; return np.c_[x + dx * np.cos(t) + dz * np.sin(t), V[:, 1], z - dx * np.sin(t) + dz * np.cos(t)]


def load(name, lod=1):
    """V (vertices, our frame), F (triangles), UV (triangle corners, v up)"""
    c = os.path.join(WORK, f'{name}-{lod}.npz')
    if not os.path.exists(c):
        V, T, F, I = [], [], [], []
        for l in open(os.path.join(RAW if lod else RAW.replace('/scan', '/lod0'), name, f'{name}_LOD{lod}.obj')):
            if l.startswith('v '): V.append([float(x) for x in l.split()[1:4]])
            elif l.startswith('vt '): T.append([float(x) for x in l.split()[1:3]])
            elif l.startswith('f '):
                p = [q.split('/') for q in l.split()[1:]]
                for k in range(1, len(p) - 1): F.append([int(p[j][0]) - 1 for j in (0, k, k + 1)]); I.append([int(p[j][1]) - 1 for j in (0, k, k + 1)])
        V, T = np.array(V), np.array(T); V = np.c_[V[:, 0], V[:, 2], -V[:, 1]]; os.makedirs(WORK, exist_ok=True)
        np.savez(c, V=V.astype(np.float32), F=np.array(F, np.int32), UV=T[np.array(I)].astype(np.float32))
    d = np.load(c); return straight(name, d['V'].astype(float)), d['F'], d['UV']


def texture(name, size=8192):
    from PIL import Image; Image.MAX_IMAGE_PIXELS = None
    im = Image.open(os.path.join(RAW, name, name + '_LOD1_u0_v0_diffuse.png')).convert('RGB'); return im if size == 8192 else im.resize((size, size), Image.LANCZOS)
