"""People textures: public/tex/people-*/{c,n,r}.webp. Run with Python 3 (numpy, scipy, Pillow, scikit-image).
Skins and eyes start from CC0 MakeHuman files; everything else is made here."""
import os, sys, json
import numpy as np
from PIL import Image
from scipy import ndimage as nd
import uvmap, mh, sculpt
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '../../..')); PK = ROOT + '/raw/people/packs/'
rng = np.random.default_rng(1896)
G = lambda a, s, m='wrap': nd.gaussian_filter(a, s, mode=m)
lin = lambda c: np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)
srgb = lambda c: np.where(c <= .0031308, c * 12.92, 1.055 * np.maximum(c, 0) ** (1 / 2.4) - .055)


def save(name, c=None, n=None, r=None, q=86, a=None):
    d = f'{ROOT}/public/tex/people-{name}'; os.makedirs(d, exist_ok=True)
    for k, x, qq in (('c', c, q), ('n', n, 62 if name == 'skin' else 68 if name[:5] == 'cloth' else 88), ('r', r, 66 if name == 'skin' else 80)):
        if x is None: continue
        x = np.clip(x * 255 + .5, 0, 255).astype(np.uint8)
        if k == 'c' and a is not None: x = np.dstack([x, np.clip(a * 255, 0, 255).astype(np.uint8)])
        im = Image.fromarray(x)
        if name == 'skin' and k != 'c': im = im.resize((2048, 2048) if k == 'n' else (1024, 1024), 3)      # occlusion and roughness can be small
        im.save(f'{d}/{k}.webp', quality=qq, method=6, exact=True, alpha_quality=70)
    print(name, [f'{f}:{os.path.getsize(d+"/"+f)//1024}K' for f in sorted(os.listdir(d))])


def normal(h, k, m='wrap'):
    """height in pixels -> OpenGL normal"""
    gx = nd.sobel(h, 1, mode=m) / 8 * k; gy = nd.sobel(h, 0, mode=m) / 8 * k
    n = np.dstack([-gx, gy, np.ones_like(h)]); n /= np.linalg.norm(n, axis=2, keepdims=True)
    return n * .5 + .5


def pack(ao, ro, h): return np.dstack([ao, ro, h])
def noise(n, s, seed=None): x = G(rng.standard_normal((n, n)), s); return x / x.std()
def grey(l): l = srgb(np.clip(l, 0, 1)); return np.dstack([l, l, l]) if l.ndim == 2 else l


# ------------------------------------------------------------------ skin
SK = PK + 'makehuman_system_assets/skins/'
SKINS = [
 ([(SK + 'middleage_caucasian_male/middleage_lightskinned_male_diffuse.png', .7), (PK + 'skins02/skins/onlytheghosts_old_eurasian_male/old_eurasian_male_diffuse.png', .3)], (.400, .222, .150), 1.5),
 ([(SK + 'old_caucasian_male/old_lightskinned_male_diffuse.png', 1.)], (.345, .186, .124), 1.8),
 ([(SK + 'young_caucasian_female/young_lightskinned_female_diffuse.png', 1.)], (.475, .285, .208), .95),
 ([(SK + 'old_caucasian_female/old_lightskinned_female_diffuse.png', .6), (SK + 'middleage_caucasian_female/middleage_lightskinned_female_diffuse.png', .4)], (.410, .240, .172), 1.7),
]


def resample(img, cell_piece):
    """piecewise linear crop of a source image into the 1024 cell"""
    (x0, x1, y0, y1), (sx, dx), (sy, dy) = uvmap.P[cell_piece]
    X = np.interp(np.arange(dx[0], dx[-1]), dx, sx); Y = np.interp(np.arange(dy[0], dy[-1]), dy, sy)
    gy, gx = np.meshgrid(Y, X, indexing='ij')
    return np.dstack([nd.map_coordinates(img[..., k], [gy, gx], order=3, mode='nearest') for k in range(img.shape[2])]), (int(dx[0]), int(dy[0]))


def blob(yy, xx, y, x, ry, rx, p=2.): return np.exp(-(np.abs((yy - y) / ry) ** p + np.abs((xx - x) / rx) ** p))


FAMILY = [(mh.macro(1, 38, .5, .5), .5, True, .3), (mh.macro(1, 56, .45, .6), 1.0, True, .4), (mh.macro(0, 30, .4, .5), .16, False, .3), (mh.macro(0, 58, .5, .7), .9, False, .5)]


def skins():
    N = 2048; C, NN, R = np.zeros((N, N, 3)), np.zeros((N, N, 3)), np.zeros((N, N, 3))
    yy, xx = np.mgrid[0:N, 0:N].astype(float)
    # source pixel layout, face centre line y = 1058 (x to the right is down the face)
    for ci, (src, want, wr) in enumerate(SKINS):
        a = sum(np.asarray(Image.open(f).convert('RGB'), float) / 255 * w for f, w in src); a = lin(a)
        face = blob(yy, xx, 1058, 1790, 260, 170, 4) > .4
        cheek = np.median(a[face], axis=0); a = a * (np.array(want) / cheek)
        l = a.mean(2)
        # scalp stubble: soften so that any hair colour can sit on it
        scalp = np.clip((1640 - xx) / 90, 0, 1) * (xx > 1280) * ((yy > 520) | (xx > 1560)); scalp = G(scalp, 12, 'nearest')
        a = a * (1 - scalp[..., None] * .55) + (scalp * .55)[..., None] * np.array([.17, .12, .095])
        mott = np.clip(1 + .45 * noise(N, 14) + .25 * noise(N, 4), .1, 2.4)
        lp = np.clip(1.2 * blob(yy, xx, 1058, 1865, 56, 19), 0, 1)[..., None]
        big = np.clip(noise(N, 34), -2, 2)[..., None]; a *= 1 + big * np.array([.018, .040, .040]) + np.clip(noise(N, 15), -2, 2)[..., None] * np.array([.015, .026, .028])      # patches, redder and yellower
        a *= (1 + .06 * noise(N, 7) + .04 * noise(N, 1.6))[..., None]            # mottling
        med = np.median(a[face], axis=0); a = np.clip(med + (a - med) * np.where(a > med, .7, .78) * (.62 if ci == 2 else .9), .01, 1) * [1.10, 1.20, 1.25]          # daylight makes the rest of the contrast
        # painted: blood in nose, cheeks, ears, chin and knuckles, with broken veins; blue-grey shaven jaw; tired eyes; pale brow under the hat, brown neck and hands
        two = lambda x, o, ry, rx, p=2.: blob(yy, xx, 1058 - o, x, ry, rx, p) + blob(yy, xx, 1058 + o, x, ry, rx, p); old = [.45, 1., .12, .8][ci]
        red = 1.0 * blob(yy, xx, 1058, 1792, 30, 22) + .75 * two(1790, 36, 16, 16) + (.62 if ci != 2 else .50) * two(1796, 122, 52, 42) + .85 * (blob(yy, xx, 765, 1735, 45, 50) + blob(yy, xx, 1350, 1735, 45, 50)) + .35 * blob(yy, xx, 1058, 1938, 40, 22) + .42 * two(1716, 68, 46, 22) + .10 * blob(yy, xx, 1058, 1840, 260, 120, 4) + .55 * blob(yy, xx, 1960, 940, 45, 130, 3)
        red = np.clip(red * np.clip(mott, .45, 1.5) * [.62, .76, .40, .62][ci], 0, 1); a = a * (1 - red[..., None] * np.array([.07, .43, .42]))
        vein = np.clip(1 - np.abs(noise(N, 5)) / .07, 0, 1) * (noise(N, 16) > .2) * np.clip(blob(yy, xx, 1058, 1792, 46, 26) + two(1800, 118, 46, 34), 0, 1) * old; a = a * (1 - G(vein, .7)[..., None] * np.array([.12, .42, .38]))
        if ci < 2:
            jaw = np.clip(blob(yy, xx, 1058, 1932, 190, 62, 4) + .9 * two(1880, 172, 62, 85) + .9 * blob(yy, xx, 1058, 1830, 58, 15, 3), 0, 1) * (1 - .9 * blob(yy, xx, 1058, 1865, 54, 17)); dots = np.clip(noise(N, 1.0) - .2, 0, 1.6); jaw = G(jaw, 9, 'nearest') * (.75 + .25 * np.clip(noise(N, 20), -1, 1))
            a = a * (1 - jaw[..., None] * (np.array([.33, .25, .19]) + dots[..., None] * np.array([.20, .19, .17])))
        a = a * (1 - np.clip(two(1733, 66, 34, 13), 0, 1)[..., None] * (.25 + .75 * old) * np.array([.22, .27, .20]))
        if ci != 2: brow = G(np.clip((1622 - xx) / 40, 0, 1) * (np.abs(yy - 1058) < 190), 10); a = a * (1 + brow[..., None] * np.array([.10, .20, .22]) * (1 if ci < 2 else .3)); a = np.where(((xx < 1040) & (yy < 345))[..., None], a * np.array([.88, .78, .73]), a)
        a = np.where((((yy > 1600) & (xx < 1200)) | ((yy < 520) & (yy > 230) & (xx > 1225) & (xx < 1560)))[..., None], a * np.array([[.94, .87, .84], [.90, .81, .78], [.98, .95, .93], [.92, .83, .80]][ci]), a)
        a = a * (1 - .62 * lp) + .62 * lp * np.median(a[face], axis=0) * ([.80, .60, .57] if ci != 2 else [.86, .56, .54])
        a = np.clip(a * [1.05, .96, .92], .008, 1)
        # height: the photo's own fine shading, then pores and fine lines
        ld = np.log(np.maximum(l, .02)); fine = ld - G(ld, 7, 'nearest'); mid = G(ld, 2, 'nearest') - G(ld, 16, 'nearest')
        fine = np.clip(fine, -.25, .2); mid = np.clip(mid, -.3, .25)
        p = noise(N, 1.0); pores = -np.clip(p - .9, 0, 3); q = noise(N, 2.2)
        lines = G(rng.standard_normal((N, N)), (1.0, 6)); lines /= lines.std()
        zone = .6 + .8 * blob(yy, xx, 1058, 1790, 190, 80)                       # larger pores on nose and cheeks
        a *= (1 + 1.5 * np.clip(mid, -.25, .05) * min(wr, 1.3))[..., None]           # dirt and shade in the lines
        h = 2.4 * fine * wr + 4.0 * mid * wr + (.24 * pores + .09 * q) * zone + .08 * lines * wr
        h = h * (1 - .7 * scalp)
        n = normal(h, 1.15, 'nearest')
        # roughness: greasy T zone, lips, dry cheeks
        oil = .9 * blob(yy, xx, 1058, 1770, 26, 45) + .55 * blob(yy, xx, 1058, 1620, 140, 45) + .4 * blob(yy, xx, 1058, 1900, 60, 26)
        lips = blob(yy, xx, 1058, 1862, 60, 20)
        ro = .72 - .10 * np.clip(oil, 0, 1) - .08 * lips + .05 * noise(N, 5) + .07 * pores * -1 * .5 + scalp * .15 + (.03 if ci in (1,) else 0)
        ro = np.where((yy > 1600) & (xx < 1200), .58 + .04 * noise(N, 4), ro)
        ao = np.clip(1 + 1.3 * np.clip(mid, -.3, 0), .4, 1)
        th = .15 + .85 * np.clip(blob(yy, xx, 765, 1735, 50, 60, 3) + blob(yy, xx, 1350, 1735, 50, 60, 3) + .7 * blob(yy, xx, 1058, 1800, 45, 30) + .4 * lips, 0, 1)
        th = np.where((yy > 1600) & (xx < 1200), .5, th)
        full = np.dstack([a, n, ao, np.clip(ro, .25, .9), th])
        ox, oy = 1024 * (ci % 2), 1024 * (ci // 2)
        cell = np.zeros((1024, 1024, 9)); cell[:] = np.r_[want, .5, .5, 1, 1, .55, .3]
        for k in uvmap.P:
            im, (dx, dy) = resample(full, k); cell[dy:dy + im.shape[0], dx:dx + im.shape[1]] = im
        # the sculpture of this family: its slopes are added to the photograph's, its creases darken and redden
        sx, sy, cav, nail, _ = sculpt.bake(ci, FAMILY[ci][0], *FAMILY[ci][1:]); n0 = cell[..., 3:6] * 2 - 1; z = np.maximum(n0[..., 2], .3); nx, ny = n0[..., 0] / z * .42 - sx, n0[..., 1] / z * .42 + sy; l = np.sqrt(nx * nx + ny * ny + 1); cell[..., 3:6] = np.dstack([nx / l, ny / l, 1 / l]) * .5 + .5
        cv = np.clip(G(cav, .8, 'nearest') * 1.15, 0, 1)[..., None]; cell[..., :3] *= 1 - cv * np.array([.34, .50, .50]); cell[..., 6] *= 1 - .55 * cv[..., 0]; nl = G(nail, .6)[..., None]; cell[..., :3] = cell[..., :3] * (1 - nl) + nl * np.array(want) * [1.18, 1.22, 1.20]; cell[..., 7] = cell[..., 7] * (1 - nl[..., 0]) + .34 * nl[..., 0]
        C[oy:oy + 1024, ox:ox + 1024] = srgb(np.clip(cell[..., :3], 0, 1)); NN[oy:oy + 1024, ox:ox + 1024] = cell[..., 3:6]; R[oy:oy + 1024, ox:ox + 1024] = cell[..., 6:]
    save('skin', C, NN, R, 84)


def eyes():
    """four irises in one 1024 sheet, 512 each: brown, grey-blue, hazel green, dark brown"""
    d = PK + 'makehuman_system_assets/eyes/materials/'; S = np.zeros((1024, 1024, 3))
    for i, (f, m) in enumerate((('brown', .8), ('bluegreen', .72), ('brownlight', .8), ('brown', .5))):
        a = np.asarray(Image.open(d + f + '_eye.png').convert('RGB').resize((512, 512), Image.LANCZOS), float) / 255
        a = lin(a) * m; w = np.clip((a.max(2) - a.min(2)) / (a.max(2) + 1e-3) * 1.6 - .5, 0, 1)[..., None]; g = a.mean(2, keepdims=True)
        a = a * (1 - w) + w * (g * [.62, .60, .62, .38][i] + a * [.38, .03, .38, .3][i]) * np.array([[1.25, 1.02, .85], [.97, 1.02, 1.05], [1.12, 1.02, .82], [1.2, 1.02, .85]][i]) * [1.3, .62, .85, .9][i]
        if i == 1: a = (a * .10 + a.mean(2, keepdims=True) * .90 * np.array([1., 1., .98])) * .60          # grey-blue, not turquoise
        S[512 * (i // 2):512 * (i // 2) + 512, 512 * (i % 2):512 * (i % 2) + 512] = srgb(a)
    save('eye', S, None, None, 88)


# ------------------------------------------------------------------ cloth. c has linear mean MEAN: tint = albedo / MEAN
MEAN = .8
def cloth(name, h, tone, k, ro, colour=None, q=80):
    t = MEAN * (1 + tone); c = grey(t) if colour is None else srgb(np.clip(colour * t[..., None], 0, 1))
    hh = (h - h.min()) / (h.max() - h.min()); save(name, c, normal(h, k), pack(np.clip(.6 + .5 * hh, 0, 1), np.clip(ro, 0, 1), hh), q)


def wrinkles():
    """lasting rumples of worn cloth, 1.02 m square: normal x, y and height, laid over the weave of every garment"""
    n = 1024; r = np.random.default_rng(77); yy, xx = np.mgrid[0:n, 0:n].astype(float); W = lambda s: (lambda x: x / x.std())(G(r.standard_normal((n, n)), s)); H = np.zeros((n, n))
    wx, wy = 26 * W(60) + 9 * W(22), 26 * W(60) + 9 * W(22)
    def ridges(ang, k, sharp):                      # long broken creases across direction ang: broad backs, tight valleys
        c, s = int(round(k * np.cos(ang))), int(round(k * np.sin(ang))); ph = 2 * np.pi * (c * (xx + wx) + s * (yy + wy)) / n + 1.6 * W(70); return -(1 - np.abs(np.sin(ph / 2))) ** sharp
    for ang, k, a, sh in ((1.45, 13, 1., 3.), (1.05, 10, .9, 3.5), (2.05, 11, .9, 3.5), (1.75, 24, .45, 2.5), (.35, 8, .5, 4.)):
        H += a * 11 * ridges(ang, k, sh) * np.clip(.35 + .75 * W(48), 0, 1.6)
    H += 5 * W(34) + 1.6 * W(12) + .35 * W(4); H = G(H, 1.6); gx, gy = nd.sobel(H, 1, mode='wrap') / 8, nd.sobel(H, 0, mode='wrap') / 8
    q = lambda g: np.clip(g * .55, -.5, .5) + .5; hh = np.clip((H - np.percentile(H, 2)) / (np.percentile(H, 98) - np.percentile(H, 2)), 0, 1); save('folds', None, np.dstack([q(-gx), q(gy), hh]), None)


def fabrics():
    n = 512; yy, xx = np.mgrid[0:n, 0:n].astype(float)
    fuzz = noise(n, .8); slub = noise(n, 1.); mel = G(rng.standard_normal((n, n)), (6, .7)); mel /= mel.std(); mel2 = G(rng.standard_normal((n, n)), (.7, 6)); mel2 /= mel2.std()
    crump = noise(n, 22) + .5 * noise(n, 10)
    ln = G(rng.standard_normal((n, n)), (28, 2.2)); ln2 = G(rng.standard_normal((n, n)), (2.2, 28)); creases = np.clip(ln / ln.std() - 1.2, 0, 2) + np.clip(ln2 / ln2.std() - 1.2, 0, 2)
    # wool: twill under a felted nap, 256 mm
    tw = np.sin((xx + yy) * 2 * np.pi / 4)
    cloth('cloth_wool', .30 * tw + .35 * fuzz + .9 * noise(n, 30), .05 * tw + .07 * fuzz + .045 * mel + .04 * noise(n, 25), .55, .86 + .03 * fuzz)
    # tweed: herringbone with coloured flecks, 256 mm
    s = 32; z = np.abs((xx % s) - s / 2); hb = np.sin((yy + z * 1.0) * 2 * np.pi / 6.4 * (n / 512))
    hb = np.sin(2 * np.pi * (yy / 8 + z / 8))
    fl = np.ones((n, n, 3)); 
    for col in ((1.5, 1.05, .6), (.6, .9, 1.25), (.55, .45, .4), (1.45, 1.35, 1.2)):
        m = np.clip(G((rng.random((n, n)) > .996).astype(float), (.8, 1.8)) * 9, 0, 1)[..., None]; fl = fl * (1 - m) + np.array(col) * m
    cloth('cloth_tweed', .5 * hb + .5 * fuzz, .20 * hb + .10 * fuzz + .05 * mel, .7, .9 + .02 * fuzz, fl)
    # cotton and linen: plain weave with slubs, washed crumple, 256 mm
    wv = np.sin(xx * np.pi / 1.5) * np.sin(yy * np.pi / 1.5)
    cloth('cloth_cotton', .2 * wv + .18 * mel + .18 * mel2 + 1.0 * crump + .5 * creases, .025 * mel + .025 * mel2 + .02 * fuzz + .015 * crump, .42, .8 + .03 * fuzz)
    # ribbed velvet (velours a cotes) of the building trades, wales 4 mm, 256 mm
    w = np.abs(np.sin(np.pi * xx / 8)) ** .6; wear = noise(n, 18)
    cloth('cloth_velvet', 2.6 * w + .3 * fuzz, .34 * (w - w.mean()) + .05 * fuzz + .06 * wear, .8, .82 - .08 * w)
    # knitted wool stocking, 128 mm
    kx = np.abs(np.sin(np.pi * xx / 8)); ky = np.abs(np.sin(np.pi * (yy / 8 + .5 * np.abs((xx % 8) - 4) / 4)))
    cloth('cloth_knit', 1.6 * kx * (.5 + .5 * ky) + .25 * fuzz, .22 * (kx * (.4 + .6 * ky) - .45) + .05 * fuzz, .8, .88 + .02 * fuzz)
    # leather with creases, 256 mm
    v = noise(n, 2.4); gr = -np.clip(np.abs(v) * -1 + .35, 0, 1); cr = G(rng.standard_normal((n, n)), (2, 14)); cr /= cr.std()
    cloth('leather', .9 * gr + .5 * -np.clip(cr - 1, 0, 2) + .6 * noise(n, 12), .06 * noise(n, 20) + .05 * gr - .06 * np.clip(cr - 1, 0, 2), .6, .42 + .07 * noise(n, 9) + .1 * np.clip(cr - 1, 0, 2))
    # plaited straw and willow, 64 mm
    u = xx / 32; r = np.floor(yy / 32); s = np.abs(np.sin(np.pi * (yy / 32))); ph = np.sin(2 * np.pi * (u / 2 + .5 * (r % 2)))
    cloth('straw', 6 * s * (.75 + .4 * ph) + .5 * mel2, .30 * (s - .6) + .12 * ph * s + .10 * mel2, .8, .62 + .05 * fuzz)
    # hatter's silk plush, brushed round the crown (u), 256 mm
    br = G(rng.standard_normal((n, n)), (.8, 22)); br /= br.std()
    cloth('silk', .5 * br, .10 * br, .35, .27 + .05 * br)


def hair():
    """c.webp has alpha. Four 256 px columns, roots at the top: 0 dense lock, 1 medium lock, 2 thin wisps, 3 short tuft"""
    W, H = 1024, 1024; A, L, Z = np.zeros((H, W)), np.zeros((H, W)), np.zeros((H, W))
    yy = np.arange(H)
    for col, (cnt, spread, l0, l1, wid) in enumerate(((150, .98, .50, 1., 1.75), (84, .98, .42, .98, 1.6), (17, .95, .5, .98, 1.5), (86, .95, .30, .92, 1.7))):
        for s in range(cnt):
            x0 = float(np.clip(rng.normal(0, .27), -.5, .5)) * spread * 236; y0 = rng.random() ** 1.3 * H * (.10 if col < 2 else .2) * (.6 + abs(x0) / 60); ln = H * (l0 + (l1 - l0) * rng.random() ** .7) * (1 - .25 * (abs(x0) / 118) ** 2)
            t = yy / ln; am = rng.normal(0, 15); fr = rng.uniform(.5, 1.6); ph = rng.uniform(0, 6.28)
            x = 128 + x0 * (1 - .22 * t ** 2) + am * t * np.sin(fr * 3 * t + ph) + rng.normal(0, 14) * t ** 1.5
            w = wid * np.clip(1 - t, 0, 1) ** .45 * rng.uniform(.6, 1.2) * np.clip((yy - y0) / 40, 0, 1); ok = (t < 1) & (w > .15); z = rng.random(); lum = np.clip(rng.normal(.78, .26), .22, 1.3)
            for dx in range(-3, 4):
                xi = np.floor(x + dx).astype(int); cov = np.clip(w - np.abs(xi + .5 - x) + .5, 0, 1) * ok; m = (xi >= 1) & (xi < 255) & (cov > .02)
                y, xk = yy[m], xi[m] + 256 * col; cv = cov[m]; top = z >= Z[y, xk] - .02
                f = np.where(top, cv, cv * .15); L[y, xk] = L[y, xk] * (1 - f) + lum * (.72 + .28 * z) * (1 - .18 * (abs(dx) > 1)) * f
                A[y, xk] = 1 - (1 - A[y, xk]) * (1 - cv); Z[y, xk] = np.maximum(Z[y, xk], z * (cv > .4))
    im = lambda x: np.asarray(Image.fromarray(x.astype(np.float32)).resize((1024, 512), Image.LANCZOS))
    A, L = im(A), im(L); A2, L2 = np.zeros((2048, 2048)), np.zeros((2048, 2048))            # lower half drawn at double size
    def hairline(x, y, ang, ln, w, bend, lum):
        n = int(ln * 1.5); t = np.linspace(0, 1, n); a = ang + bend * t; X = x + np.cumsum(np.cos(a)) * ln / n; Y = y - np.cumsum(np.sin(a)) * ln / n
        for k in range(n):
            r = w * (1 - t[k]) ** .5 * min(1, .4 + t[k] * 4); i0, j0 = int(X[k]), int(Y[k])
            if not (4 < i0 < 2043 and 4 < j0 < 2043): continue
            yy, xx = np.mgrid[j0 - 3:j0 + 4, i0 - 3:i0 + 4]; c = np.clip(r + .5 - np.hypot(xx + .5 - X[k], yy + .5 - Y[k]), 0, 1); s_ = np.s_[j0 - 3:j0 + 4, i0 - 3:i0 + 4]; A2[s_] = np.maximum(A2[s_], c); L2[s_] = np.where(c > .3, lum, L2[s_])
    for i in range(330):                                                    # brow: inner end left, 1024 x 512
        t = rng.random() ** .85; e = rng.normal(0, .5); mid = 300 - 70 * np.sin(np.pi * min(1, t * .8 + .1)) + 40 * t; h = 62 * (1 - .75 * t ** 1.5) * min(1, .55 + t * 3)
        up = np.radians(78 - 95 * min(1, t * 1.25) - 22 * e); hairline(70 + 860 * t + rng.normal(0, 8), mid + e * h, up, rng.uniform(55, 105) * (1 - .25 * t), rng.uniform(1.2, 2.1), -.5 + .3 * rng.random(), np.clip(rng.normal(.75, .15), .3, 1.1))
    for i in range(95):                                                     # lashes: root at the bottom edge, fan to the right, 1024 x 512
        t = (i + rng.random()) / 95; hairline(1034 + 1000 * t, 505, np.radians(100 - 62 * t + rng.normal(0, 6)), rng.uniform(210, 420) * (.6 + .4 * np.sin(np.pi * t)), 4.2, -.55 * (1 - t) + .55, .6)
    half = lambda x: np.asarray(Image.fromarray(x.astype(np.float32)).resize((1024, 1024), Image.LANCZOS))[:512]
    A, L = np.vstack([A, half(A2)]), np.vstack([L, half(L2)])
    A[514:531, 0:17] = 1; L[514:531, 0:17] = .8                                # solid patch for single hairs (hair.SOLID)
    b = L * A                                                               # bleed colour under the alpha
    F = L.copy()
    for s in (1.5, 5, 18): m = G(A, s, 'nearest') + 1e-4; F = np.where(A > .5, F, G(b, s, 'nearest') / m)
    h = G(L * A, (1.5, .5), 'nearest')
    save('hair', grey(np.clip(F, 0, 1) * .85), normal(h, 5, 'nearest'), None, 70, a=np.clip(A, 0, 1))


if __name__ == '__main__':
    for f in (sys.argv[1:] or ['skins', 'eyes', 'fabrics', 'hair', 'wrinkles']): globals()[f]()
