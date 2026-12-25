"""Photographic scans (HSRD-100, Digital Reality Lab, CC BY 4.0) in our frame: metres, +Y up, front -Z, the person's right hand +X. Plain numpy."""
import glob, os
import numpy as np
from PIL import Image
import mh
Image.MAX_IMAGE_PIXELS = None
DIR = mh.RAW + '/hsrd/scan/'
def where(name): return DIR + name + '/' if not name.endswith('-LOD0') or os.path.isdir(DIR + name) else mh.RAW + '/hsrd/lod0/' + name[:-5] + '/'


def lin(a): return np.where(a <= .04045, a / 12.92, ((a + .055) / 1.055) ** 2.4)
def srgb(a): a = np.clip(a, 0, 1); return np.where(a <= .0031308, a * 12.92, 1.055 * a ** (1 / 2.4) - .055)


class Scan:
    """V, F, uv per corner, N smooth normals, tex the photograph (8 bit)"""
    def __init__(s, name, texture=True, floor=None):
        c = where(name) + '.scan.npz'
        if not os.path.exists(c):
            V, T, F = [], [], []
            for l in open(glob.glob(where(name) + '*.obj')[0]):
                if l[:2] == 'v ': V.append(l.split()[1:4])
                elif l[:3] == 'vt ': T.append(l.split()[1:3])
                elif l[:2] == 'f ': F.append([q.split('/')[:2] for q in l.split()[1:4]])
            F = np.array(F, int) - 1; np.savez(c, V=np.array(V, float), T=np.array(T, float), F=F[..., 0], Q=F[..., 1])
        z = np.load(c); P = z['V']; s.V = np.c_[P[:, 0], P[:, 2], -P[:, 1]]; s.F = z['F']; s.floor = s.V[:, 1].min() if floor is None else floor; s.V -= [0, s.floor, 0]          # their Z is up and they face +Y
        s.uv = z['T'][z['Q']]; f = np.cross(s.V[s.F[:, 1]] - s.V[s.F[:, 0]], s.V[s.F[:, 2]] - s.V[s.F[:, 0]]); s.N = np.zeros_like(s.V); [np.add.at(s.N, s.F[:, k], f) for k in range(3)]; s.N /= np.maximum(np.linalg.norm(s.N, axis=1, keepdims=True), 1e-12); s.name = name
        if texture: s.tex = np.asarray(Image.open(glob.glob(where(name) + '*diffuse.png')[0]).convert('RGB'))
    def colour(s, uv):
        h, w = s.tex.shape[:2]; x, y = uv[..., 0] * w - .5, (1 - uv[..., 1]) * h - .5; i, j = np.floor(x).astype(int), np.floor(y).astype(int); a, b = (x - i)[..., None], (y - j)[..., None]; g = lambda j, i: s.tex[np.clip(j, 0, h - 1), np.clip(i, 0, w - 1)].astype(np.float32) / 255
        return (g(j, i) * (1 - a) + g(j, i + 1) * a) * (1 - b) + (g(j + 1, i) * (1 - a) + g(j + 1, i + 1) * a) * b


def splat(V, F, R, centre, half, n, keep=None):
    """what a far camera sees: looks along R's third row. Returns triangle, barycentric and hit per pixel"""
    P = (V - centre) @ R.T; T = np.arange(len(F)) if keep is None else np.where(keep)[0]; q = P[F[T]]; t = n / (2 * half); e, g = q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]; a = np.abs(e[:, 0] * g[:, 1] - e[:, 1] * g[:, 0]) / 2 * t * t; ok = (np.abs(q[..., :2]).min(1) < half).all(1); T, q, a = T[ok], q[ok], a[ok]
    m = np.maximum(3, (a * 5).astype(int)); i = np.repeat(np.arange(len(T)), m); r = np.random.default_rng(1).random((len(i), 2)); f = r.sum(1) > 1; r[f] = 1 - r[f]; b = np.c_[1 - r.sum(1), r]; p = (q[i] * b[..., None]).sum(1); x = ((p[:, 0] + half) * t).astype(int); y = ((half - p[:, 1]) * t).astype(int); ok = (x >= 0) & (x < n) & (y >= 0) & (y < n); o = np.where(ok)[0]; o = o[np.argsort(-p[o, 2])]
    tri = np.full((n, n), -1); B = np.zeros((n, n, 3)); tri[y[o], x[o]] = T[i[o]]; B[y[o], x[o]] = b[o]; return tri, B


def view(s, yaw=0., pitch=0., centre=(0, 1.6, 0), half=.16, n=900, keep=None, clay=False):
    """yaw 0 looks at the front; positive walks round to the person's right (+X). Picture and the point behind each pixel"""
    cy, sy, cp, sp = np.cos(yaw), np.sin(yaw), np.cos(pitch), np.sin(pitch); d = np.array([-sy * cp, -sp, cy * cp]); x = np.array([-cy, 0, -sy]); u = np.cross(d, x); u = u if u[1] > 0 else -u; tri, B = splat(s.V, s.F, np.stack([x, u, d]), np.array(centre), half, n, keep)
    h = tri >= 0; P = np.full((n, n, 3), np.nan); P[h] = (s.V[s.F[tri[h]]] * B[h][..., None]).sum(1); im = np.zeros((n, n, 3)) + .15
    if clay: N = (s.N[s.F[tri[h]]] * B[h][..., None]).sum(1); im[h] = (.25 + .7 * np.clip(N @ (-d * .6 + u * .55 + x * .5), 0, 1))[:, None]
    else: im[h] = s.colour((s.uv[tri[h]] * B[h][..., None]).sum(1))
    return im, P
