"""near_tex.py <near-name> : bakes the skin of a close-up person to public/tex/people-<name>/{c,n,r}.webp, 2048 square, from the points near.py left.
Relief is worked out in metres at every texel (about three million points on the head): folds, the photograph's own lines, pores and the net of fine creases.
c: colour. n: normal. r: R cavity, G roughness, B how thin the flesh is. Photographs: MakeHuman CC0 skins."""
import sys, os
import numpy as np
from PIL import Image
from scipy import ndimage as nd
import mh, sculpt, near
from near import P, beard_zone
from tex import SK, PK, lin, srgb, blob
N = 2048; rng = np.random.default_rng(1896); G = lambda a, s: nd.gaussian_filter(a, s, mode='nearest')
def noise(s): x = nd.gaussian_filter(rng.standard_normal((N, N)), s, mode='wrap'); return x / x.std()
two = lambda x, a, px, o, rx, ry, p=2.: np.exp(-(np.abs((x - px) / rx) ** p + np.abs((np.abs(a) - o) / ry) ** p))


def cells(step, jitter=1.):
    """distance to the nearest of many scattered points, a random number for each point, and the borders between their fields"""
    n = int((N / step) ** 2); m = np.ones((N, N), bool); y, x = rng.integers(0, N, (2, n)); m[y, x] = False; d, (iy, ix) = nd.distance_transform_edt(m, return_indices=True); r = rng.random((N, N))[iy, ix]; k = iy * N + ix; e = (k != np.roll(k, 1, 0)) | (k != np.roll(k, 1, 1)); return d, r, e.astype(float)


def photo(path):
    a = lin(np.asarray(Image.open(path).convert('RGB'), float) / 255); out = np.zeros((N, N, 3)); out[:] = np.median(a[900:1200, 1720:1840].reshape(-1, 3), axis=0)
    for (x0, x1, y0, y1), (sx, dx), (sy, dy) in P.values():
        X = np.interp(np.arange(dx[0], dx[-1]) + .5, dx, sx) - .5; Y = np.interp(np.arange(dy[0], dy[-1]) + .5, dy, sy) - .5; yy, xx = np.meshgrid(Y, X, indexing='ij'); out[dy[0]:dy[-1], dx[0]:dx[-1]] = np.dstack([nd.map_coordinates(a[..., k], [yy, xx], order=3, mode='nearest') for k in range(3)])
    return np.clip(out, .002, 1)


OLD, MID, YOUNG = ('old_caucasian_%s/old_lightskinned_%s_diffuse.png', 'middleage_caucasian_%s/middleage_lightskinned_%s_diffuse.png', 'young_caucasian_%s/young_lightskinned_%s_diffuse.png')
SKIN = {'near-gentleman': {}, 'near-lady': dict(want=(.458, .304, .232), beard=0, stub=(.040, .026, .018), red=1.0, pics=(MID, YOUNG, .30), lips=(.86, .54, .52), shine=.7),
        'near-customer': dict(want=(.440, .285, .210), beard=.22, stub=(.12, .075, .055), red=1., pics=(MID, YOUNG, .30), lips=(.82, .56, .54)), 'near-workman': dict(want=(.350, .208, .146), beard=.45, stub=(.075, .052, .040), red=1.25, pics=(OLD, MID, .5)),
        'near-marketwoman': dict(want=(.400, .232, .164), beard=0, stub=(.10, .078, .058), red=2.8, pics=(OLD, MID, .6), lips=(.80, .56, .54))}


def bake(name, want=(.408, .256, .186), beard=1., stub=(.055, .043, .036), red=1., pics=(OLD, MID, .72), lips=(.78, .60, .58), shine=1.):
    z = np.load(f'{mh.ROOT}/artifacts/people/raw/{name}-bake.npz'); X = z['X']; age, seed, fat, bone, man = z['par']; hd = dict(zip(('age', 'veins', 'cords'), z['hands'])); sex = 'male' if man else 'female'; F = near.sculpted(X, age, seed, fat, bone, man)
    px = np.full((N, N, 2), -999.); hgt, cav, nail, hit, lu, lv = (np.zeros((N, N)) for _ in range(6)); lu[:] = lv[:] = 1e-4; isH = np.zeros((N, N), bool)
    for part in ('head', 'hand'):
        im, h = sculpt.raster(z[part + '_uv'], z[part + '_F'], np.c_[z[part + '_V'], z[part + '_N'], z[part + '_px']], N); q, n = im[h][:, :3], im[h][:, 3:6]; n = n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9); idx = nd.distance_transform_edt(~h, return_distances=False, return_indices=True); W = im[..., :3][tuple(idx)]
        a, b = (np.linalg.norm(np.gradient(W, axis=k), axis=2) for k in (1, 0)); a, b = (G(np.where(h, np.clip(t, 3e-5, 6e-4), np.median(t[h])), 2) for t in (a, b)); lu[h], lv[h] = a[h], b[h]; px[h] = im[h][:, 6:8]
        if part == 'head': e, c = F(q, geo=False); e = e * (.35 + .65 * sculpt.keep_lids(F, q)); hgt[h], cav[h] = e, c; isH |= h
        else: e, c, k = sculpt.hand_field(F, q, n, **hd); hgt[h], cav[h], nail[h] = e * .8, c, k
        hit[h] = 1
    hit = hit > 0; x, y = px[..., 0], px[..., 1] - 1058; a = np.abs(y); mm = G((lu + lv) / 2 * 1000, 3); print('mm a texel on the cheek %.2f, on the hand %.2f' % (np.median(mm[isH & (a < 160) & (x > 1700) & (x < 1900)]), np.median(mm[hit & ~isH])))
    old, mid = (photo(SK + q % (sex, sex)) for q in pics[:2]); mouth = np.clip(two(x, a, 1865, 0, 26, 74, 4), 0, 1)[..., None]; eye = np.clip(two(x, a, 1735, 66, 13, 42, 4), 0, 1)[..., None]
    face = isH & (a < 190) & (x > 1720) & (x < 1840); old *= np.median(mid[face], axis=0) / np.median(old[face], axis=0); w = np.clip(pics[2] * (1 - mouth) * (1 - .6 * eye), 0, 1); c = old * w + mid * (1 - w); L = np.log(np.maximum(c.mean(2), .01))
    c = c * np.array(want) / np.median(c[face], axis=0); med = np.array(want); c = np.where(isH[..., None], med * np.exp(np.clip(np.log(c / med), -1.2, .5) * .92), c)
    # relief: photograph, pores, net of creases
    fine = np.clip(L - G(L, 5), -.22, .16); line = np.clip(G(L, 1.6) - G(L, 13), -.28, .2); s = np.where(isH, 1., .6); h = hgt + (fine * .00010 + line * .00030) * s * (1 - .8 * mouth[..., 0]) * (1 - .8 * eye[..., 0])
    nose = np.exp(-((x - 1782) / 34) ** 2 - (a / 46) ** 2); cheek = np.exp(-((x - 1795) / 60) ** 2 - ((a - 95) / 62) ** 2); brow = np.exp(-((x - 1630) / 60) ** 2 - (a / 170) ** 4); beardy = np.where(isH, beard_zone(x, a), 0); lip = np.exp(-((x - 1866) / 15) ** 2 - (a / 54) ** 4)
    d, r, e = cells(6.5); big = np.clip(.35 + 1.1 * nose + .75 * cheek + .35 * brow, 0, 1.4) * np.where(isH, 1, .25) * (1 - lip); pit = np.exp(-(d / (1.1 + .9 * r)) ** 2) * (r > .25) * big; h -= .000048 * pit
    d2, r2, e2 = cells(9.); net = G(e2, .8) + .6 * G(cells(17.)[2], 1.1); h -= .000020 * net * np.where(isH, 1., 2.2) * (1 - .6 * nose); h += .000010 * noise(1.4) + .000030 * noise(6) * np.where(isH, 1, .6)
    st1 = nd.gaussian_filter(rng.standard_normal((N, N)), (9, 1.1)); st1 /= st1.std(); h += .000035 * np.clip(st1, -2, 0) * lip * 2.2; su, sv = (np.gradient(h, axis=1) / lu).clip(-1, 1), (np.gradient(h, axis=0) / lv).clip(-1, 1); su[~hit] = sv[~hit] = 0
    ln = np.sqrt(su * su + sv * sv + 1); nrm = np.dstack([-su / ln, sv / ln, 1 / ln]) * .5 + .5
    # cavity: how far a point lies below its surroundings, at two sizes
    hm = np.where(hit, h, 0); ca = np.clip((hm - G(hm, 3)) / .00004, -1.6, .8) * .5 + np.clip((hm - G(hm, 11)) / .00016, -1.6, .8) * .5; cv = np.clip(1 + .30 * np.minimum(ca, 0) - .14 * cav, .5, 1)
    # colour: a little blood where bone, cold and wine put it; the shaded brow; veins; beard roots
    n14, n34, n5 = noise(16), noise(44), noise(5); patch = np.clip(1 + .30 * n14 + .15 * n5, .2, 1.8); ear = two(x, a, 1735, 293, 50, 34); bl = red * (.25 * nose + .24 * two(x, a, 1796, 118, 40, 42) + .55 * ear + .18 * two(x, a, 1716, 66, 14, 40) + .16 * two(x, a, 1940, 0, 22, 40)) * patch; c *= 1 - np.clip(bl, 0, .9)[..., None] * np.array([.05, .33, .34])
    c *= 1 + (n34[..., None] * np.array([.012, .030, .034]) + n14[..., None] * np.array([.012, .022, .022])).clip(-.12, .12); v = np.clip(1 - np.abs(noise(6)) / .05, 0, 1) * (noise(20) > .1) * np.clip(nose + .9 * two(x, a, 1798, 112, 26, 36), 0, 1); c *= 1 - (G(v, .9) * .55 * age)[..., None] * np.array([.12, .42, .36])
    spots = (r2 > .985) * np.exp(-(d2 / 5.) ** 2); spots = G(spots, 1.2) * np.where(isH, brow + .5 * cheek, .8); c *= 1 - (.9 * age * spots)[..., None] * np.array([.35, .48, .55]); c *= 1 - (.10 * pit)[..., None] * np.array([.8, 1, 1]); c *= (1 - .42 * (1 - cv))[..., None] ** np.array([.8, 1.15, 1.15])
    up = isH * sculpt.sm(1628 - x, -20, 25) * (a < 240); c *= 1 + up[..., None] * np.array([.08, .16, .18]); tan = np.where(isH & (np.isfinite(x)) & (x > 1975), 1, 0); c *= 1 - G(tan * 1., 9)[..., None] * np.array([.10, .16, .18])
    sock = two(x, a, 1737, 64, 18, 40); c *= 1 - (.22 * sock)[..., None] * np.array([.7, 1., .75]); c = c * (1 - .75 * lip[..., None]) + .75 * lip[..., None] * med * list(lips) * (1 + .08 * n5[..., None])
    hs = hit & ~isH; rim = nd.distance_transform_edt(hit) < 9; iy, ix = nd.distance_transform_edt(rim | ~hit, return_distances=False, return_indices=True); c = np.where((hs & rim)[..., None], c[iy, ix], c); nrm = np.where((hs & rim)[..., None], nrm[iy, ix], nrm)          # the photograph darkens along the seam of the arm
    hn = np.exp(-((x - 940) / 150) ** 2); c[hs] = (c[hs] / np.median(c[hs], axis=0)) ** .8 * med * [1.0, .96, .95]; c = np.where((hs & (cav > .1))[..., None], c * (1 - .22 * cav[..., None] * np.array([.6, 1.1, 1.])), c); c = c * (1 - G(nail, .7)[..., None]) + G(nail, .7)[..., None] * med * [1.08, 1.18, 1.18]
    fm = np.median(c[isH & (a > 60) & (a < 165) & (x > 1755) & (x < 1815)], axis=0); c[hs] *= fm / np.median(c[hs], axis=0) * [1.03, .96, .95]          # hands of the same skin as the face, a little ruddier
    dots = np.clip(cells(4.2)[0], 0, 9); dots = np.exp(-(dots / 1.05) ** 2); sh = np.clip(beardy * beard, 0, 1); c = c * (1 - .62 * sh[..., None]) + .62 * sh[..., None] * np.array(stub); c *= 1 - (.6 * sh * dots)[..., None]; edge = np.where(isH, np.exp(-((beardy - .12) / .16) ** 2), 0); c *= 1 - (.5 * edge * dots)[..., None]
    front = np.where(isH, sculpt.sm(1560 + np.clip((a - 120) / 90, 0, 1) * 150 - x, -10, 40), 0); scalp = np.where((a > 262) & (a < 337) & (x > 1686), 0, np.where(a > 330, sculpt.sm(1722 - x, -8, 30), front)) * isH * (x > 1200); c = c * (1 - .7 * scalp[..., None]) + .7 * scalp[..., None] * np.array(stub)
    gloss = np.clip(.95 * nose + .55 * brow + .30 * two(x, a, 1762, 112, 16, 40) + .9 * two(x, a, 1722, 60, 8, 34), 0, 1); ro = .60 - .19 * shine * gloss - .20 * lip + .06 * noise(9) + .10 * (1 - cv) + .10 * pit; ro = np.where(isH, ro, .56 + .05 * n5); ro = ro * (1 - nail) + .32 * nail; ro += .12 * np.maximum(sh, scalp)
    thin = np.clip(.18 + .9 * ear + .55 * nose + .3 * lip, 0, 1); thin = np.where(isH, thin, .42); out = np.dstack([cv, ro.clip(.28, .9), thin]); idx = nd.distance_transform_edt(~hit, return_distances=False, return_indices=True); c, out = c[tuple(idx)], out[tuple(idx)]
    d_ = f'{mh.ROOT}/public/tex/people-{name}'; os.makedirs(d_, exist_ok=True)
    for k, im, q, sz in (('c', srgb(np.clip(c, .006, .95)), 84, N), ('n', nrm, 74, N), ('r', out, 74, 1024)): im = Image.fromarray((np.clip(im, 0, 1) * 255 + .5).astype(np.uint8)); im = im.resize((sz, sz), 3) if sz != N else im; im.save(f'{d_}/{k}.webp', quality=q, method=6); print(k, os.path.getsize(f'{d_}/{k}.webp') // 1024, 'KB')


if __name__ == '__main__': [bake(n, **SKIN[n]) for n in sys.argv[1:]]
