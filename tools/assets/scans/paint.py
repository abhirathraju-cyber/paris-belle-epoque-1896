"""paint.py <name> : from the baked atlas to the three pictures the game loads, public/tex/scan-<name>/{c,n,r}.webp
c: colour. n: normal (x along u, y along v, as three's normalMap builds them). r: R cavity, G roughness, B what it is (255 skin, 128 woven cloth that takes the thread detail, 0 other)."""
import os, sys, numpy as np, cv2
from scipy import ndimage as nd
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import scan


def lin(c): c = np.asarray(c, float) / 255; return np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)
def srgb(c): c = np.clip(c, 0, 1); return np.where(c <= .0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - .055)
def sm(x, a, b): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def lum(c): return c @ np.array([.2126, .7152, .0722])
def blur(a, m, s):
    """gaussian that takes nothing from outside the mask"""
    w = cv2.GaussianBlur(m.astype(np.float32), (0, 0), s); f = m[..., None] if a.ndim == 3 else m; b = cv2.GaussianBlur((a * f).astype(np.float32), (0, 0), s); return b / np.maximum(w[..., None] if a.ndim == 3 else w, 1e-4)
def heal(a, ok, area):
    """fill what is not ok, inside area, from the nearest good texels, then soften the patch"""
    i = nd.distance_transform_edt(~ok, return_distances=False, return_indices=True); f = a[i[0], i[1]]; g = blur(f, area, 6); out = np.where((ok | ~area)[..., None] if a.ndim == 3 else (ok | ~area), a, g); return out
def noise(P, f, seed):
    """soft lumps in space, -1..1"""
    r = np.random.default_rng(seed); v = 0
    for k in range(7): d = r.normal(size=3); d /= np.linalg.norm(d); v = v + np.sin(P @ d * f * r.uniform(.7, 1.6) + r.uniform(0, 7) + 1.3 * np.sin(P @ r.normal(size=3) * f * .4))
    return v / 3.


class Atlas:
    def __init__(s, name):
        d = np.load(os.path.join(scan.WORK, name + '-bake.npz')); m = np.load(os.path.join(scan.WORK, name + '-mesh.npz')); s.name, s.id, s.hit, s.met, s.P, s.k = name, d['id'], d['hit'], d['met'], d['pos'].astype(float), float(d['k']); s.photo = lin(d['col']); s.nor = d['nor'].astype(float); s.names, s.kinds = list(m['names']), list(m['kinds']); n = s.id.shape; s.c = np.zeros(n + (3,)); s.rough = np.full(n, .9); s.cav = np.ones(n); s.flag = np.zeros(n); s.h = np.zeros(n); s.a = np.ones(n)
    def m(s, *names): return np.isin(s.id, [i for i, n in enumerate(s.names) if n in names or s.kinds[i] in names])
    def cloth(s, area, tint, keep=.8, big=.25, stitch=None, fine=1., lim=(.25, 1.9)):
        """dye photographed cloth: its own light and dark, evened over broad distances, with a new colour"""
        ok = area & s.hit
        if stitch is not None: ok &= ~cv2.dilate((stitch & area).astype(np.uint8), np.ones((3, 3))).astype(bool)
        L = heal(lum(s.photo), ok, area); q = s.k / 1000; b1, b2 = blur(L, area, 9 * q), blur(L, area, 60 * q); t = (L / np.maximum(b1, 1e-4)); t = 1 + (t - 1) * keep * fine; t *= (b1 / np.maximum(b2, 1e-4)) ** big; s.c[area] = (np.clip(t, *lim)[..., None] * np.array(tint))[area]; s.flag[area] = .5; z = area & ~s.hit; flat = np.where(z[..., None], [0, 0, 1.], heal(s.nor, ok | z, area)); near = sm(nd.distance_transform_edt(~z), 0, 9 * q)[..., None]; s.nor[area] = (flat * near + blur(flat, area, 5 * q) * (1 - near))[area]
    def plain(s, area, tint, spread=.05, seed=1, weave=True): t = 1 + spread * noise(s.P, 60, seed) + spread * .8 * noise(s.P, 210, seed + 3); s.c[area] = (np.clip(t, .5, 1.5)[..., None] * np.array(tint))[area]; s.flag[area] = .5 if weave else 0
    def mix(s, area, col, a): a = np.broadcast_to(a, s.id.shape); s.c[area] = (s.c * (1 - a[..., None]) + np.array(col) * a[..., None])[area]
    def save(s, q=86, gutter=True):
        gy, gx = np.gradient(s.h * s.k); w = s.id < 255; ed = nd.binary_erosion(w, iterations=1); n = s.nor.copy(); n[..., 0] -= gx * ed; n[..., 1] -= gy * ed; n /= np.linalg.norm(n, axis=-1, keepdims=True) + 1e-9; i = nd.distance_transform_edt(~w, return_distances=False, return_indices=True); g = lambda a: a[i[0], i[1]]; out = os.path.join(scan.ROOT, 'public/tex/scan-' + s.name); os.makedirs(out, exist_ok=True)
        R = np.stack([s.cav, s.rough, s.flag], -1); e8 = lambda a: np.clip(a * 255 + .5, 0, 255).astype(np.uint8); tot = 0
        al = [] if s.a.min() == 1 else [e8(g(s.a))]
        for nme, a, qq in (('c', np.dstack([e8(srgb(g(s.c)))] + al), q), ('n', e8(g(n) * .5 + .5), q - 2), ('r', e8(g(R))[::2, ::2], 80)): f = os.path.join(out, nme + '.webp'); Image.fromarray(a).save(f, quality=qq, method=6, exact=True); tot += os.path.getsize(f); print(f, os.path.getsize(f) // 1024, 'KB')
        print('TEX', tot // 1024, 'KB')
    # ---- shared recipes
    def skin(s, target=(.33, .205, .145), red=.55, grey=None, where=None, back=.02, name='skin', mask=None, bad=None):
        """the photograph, brought to a measured colour of skin (its median), blotches of red held back by `red`; hair gets strands. grey: a colour for the hair"""
        a = s.m(name); c = heal(s.photo, s.hit & a if bad is None else s.hit & a & ~cv2.dilate((bad & a).astype(np.uint8), np.ones((25, 25))).astype(bool), a); mx = c.max(-1); sat = (mx - c.min(-1)) / (mx + 1e-4); y = lum(c); hair = sm(-sat, -.42, -.30)
        hair = np.maximum(hair, sm(blur(hair, a, 6 * s.k * 2 / 1000), .16, .40) * sm(s.P[..., 2], back, back + .02))
        bk = sm(s.P[..., 2], back + .015, back + .035); hair = hair * (1 - bk) + bk * sm(blur(hair, a, 9 * s.k / 1000), .30, .62) * a                    # the nape: one soft edge, no spots
        if mask is not None: hair = mask * a
        if where is not None: hair = np.maximum(hair * where, where * sm(-y, -.10, -.04))
        g = a & (hair < .2); md = np.median(c[g & (y > np.median(y[g]) * .6)], 0); c = c / md; l = lum(c)[..., None]; c = l + (c - l) * red; c = np.where(c > 1.12, 1.12 + (c - 1.12) * .45, c) * np.array(target); L = np.clip(y / max(np.median(y[a & (hair > .5)]) if (a & (hair > .5)).any() else 1, 1e-4), .45, 1.5)
        P = s.P; st = .5 * noise(P * [1.6, .10, 1.6], 1500, 71) + .5 * noise(P * [1.6, .16, 1.6], 3100, 72); hc = (np.array(grey)[None, None] * (L ** .6)[..., None] if grey is not None else c * .8) * np.clip(1 + .30 * st, .5, 1.6)[..., None]
        s.c[a] = (c * (1 - hair[..., None]) + hc * hair[..., None])[a]; s.flag[a] = np.where(hair > .4, 0, 1)[a]; s.rough[a] = (.64 + .14 * hair + .05 * noise(P, 150, 4))[a]; b = blur(y, a, 4 * s.k / 1000); s.cav[a] = np.clip(1 + (y / np.maximum(b, 1e-3) - 1) * .5 * (1 - hair), .4, 1)[a]; s.nor[a & ~s.hit] = [0, 0, 1]
        n = blur(s.nor, a, 2.5 * s.k / 1000); s.nor[a] = (s.nor * (1 - .85 * hair[..., None]) + n * .5 * hair[..., None] + np.array([0, 0, 1]) * .35 * hair[..., None])[a]; return a, hair
    def strands(s, names, u, col, pale, seed=5, how=.35):
        """long hair along lines of equal u (millimetres): locks, strands, single pale hairs"""
        m = s.m(*names); r = np.random.default_rng(seed).normal(size=16384); gg = lambda z, o: r[(np.floor(z).astype(int) + o) % 16384] * (1 - z % 1) + r[(np.floor(z).astype(int) + 1 + o) % 16384] * (z % 1); w = u + .8 * noise(s.P, 45, seed) + .25 * noise(s.P, 160, seed + 1)
        hh = gg(w * 2.6, 0) * .42 + gg(w * 5.5, 900) * .34 + gg(w * .45, 1700) * .45; pl = np.clip(how + .16 * gg(w * .22, 4000) + .35 * gg(w * 3.3, 5200), 0, 1)
        s.c[m] = ((np.array(col) * (1 - pl[..., None]) + np.array(pale) * pl[..., None]) * np.clip(1 + .34 * hh, .35, 1.8)[..., None])[m]; s.h[m] = (hh * .00020 + gg(w * .45, 1700) * .0005)[m]; s.rough[m] = .62; s.flag[m] = 0; return m, gg, w
    def whiskers(s, col, half=.040, deep=.028, seed=3, name='moustache', wild=1.):
        """strands of the moustache, rooted in the lip at the top, thinning to single hairs at the edge (alpha)"""
        m = s.m(name); u, v = s.met[..., 0] - half, s.met[..., 1] / deep; r = np.random.default_rng(seed).normal(size=8192); z = (u * (1 + .0 * v) - np.sign(u) * v * .010 * np.clip(np.abs(u) / .008, 0, 1)) * 1e3
        gg = lambda z, o: r[(np.floor(z).astype(int) + o) % 8192] * (1 - z % 1) + r[(np.floor(z).astype(int) + 1 + o) % 8192] * (z % 1); hh = gg(z * 2.4, 0) * .5 + gg(z * 5.2, 900) * .45 + gg(z * .5, 1700) * .35; e1, e2 = np.abs(gg(z * 3.1, 2500)), np.abs(gg(z * 3.7, 3300))
        s.c[m] = (np.array(col) * np.clip(1 + .36 * hh, .35, 1.8)[..., None] * (1 - .40 * (1 - sm(v, .02, .34)))[..., None])[m]; s.h[m] = (hh * .00022)[m]; s.rough[m] = .72; s.flag[m] = 0
        s.a[m] = np.clip(np.minimum((v - .03 - .10 * e1 * wild) / .05, np.minimum((.97 - .13 * e2 * wild - v) / .05, (half * (.99 - .05 * e2) - np.abs(u)) / .002)) + .5, 0, 1)[m]
