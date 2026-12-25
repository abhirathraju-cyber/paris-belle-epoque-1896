"""python head_tex.py <near-name> [...] | eyes : the skin of a fine head (heads.py) with the hands on the same sheet, 2048 across, to public/tex/people-<name>/{c,n,r}.webp; and the eyes' own sheets, people-eyes/<colour>.webp.
Unlike scan_tex.paint nothing is averaged: one man's photograph and relief stay whole (their coherence is what reads as flesh). Only what would name him goes: marks and moles."""
import sys, os
import numpy as np
from PIL import Image
from scipy import ndimage as nd
import mh, sculpt, near, scanfit as sf
from scan_tex import unit
from near_tex import two, noise, G, N
from tex import lin, srgb
sm = sculpt.sm; OUT = os.environ.get('PUB', mh.ROOT + '/public') + '/tex/people-'          # PUB=raw/pending/<name>/public while nobody has looked at it
SKIN = {'near-customer': dict(of='m1', burns=30, thin=.25, tone=(.70, .73, .74), beard=(.052, .040, .032), blood=.20),
        'near-gentleman': dict(of='m2', burns=60, thin=.25, tone=(.68, .77, .72), beard=(.060, .052, .046), blood=.15),
        'near-waiter': dict(of='m1', burns=20, thin=.6, smooth=.85, tone=(.80, .80, .78), beard=(.075, .058, .048), blood=.12),
        'near-oldworkman': dict(of='m2', burns=60, thin=.15, spots=-.08, tone=(.62, .67, .63), beard=(.17, .16, .145), blood=.24),
        'near-marketwoman': dict(bank='women', of='w4', burns=None, thin=.5, tone=(.86, .82, .77), blood=.55, smooth=.6, spots=-.075),
        'near-grandmother': dict(bank='women', of='w4', burns=None, thin=.35, tone=(1.04, 1.0, .95), blood=.5, smooth=.75, spots=-.05, edge=1830),
        'near-schoolgirl': dict(bank='women', of='w3', burns=None, thin=.5, tone=(1.0, .95, .91), blood=.6, smooth=1., spots=-.05, lip=-.4, edge=1826),
        'near-schoolboy': dict(bank='women', of='w3', burns=0, thin=.5, tone=(.95, .90, .86), blood=.6, smooth=1., spots=-.05, lip=-.45),
        'near-lady': dict(bank='women', of='w1', top='w3', burns=None, thin=.4, tone=(1.12, 1.15, 1.15), blood=.50, smooth=.9, spots=-.06, lip=1.15, edge=1837),
        'near-laundress': dict(bank='women', of='w3', burns=None, thin=.35, tone=(.80, .73, .67), blood=.80, spots=-.07, edge=1826),
        'near-porter': dict(of='m2', burns=30, thin=.25, tone=(.70, .67, .63), beard=(.11, .075, .05), blood=.35, spots=-.2),
        'near-workman': dict(of='m1', top='m2', burns=30, thin=.25, tone=(.62, .60, .56), beard=(.045, .035, .028), blood=.45, spots=-.1),
        'near-cabman': dict(of='m2', top='m1', burns=110, thin=.2, tone=(.66, .66, .62), beard=(.12, .11, .10), blood=.60, spots=-.08),
        'near-policeman': dict(of='m1', top='m2', burns=15, thin=.45, tone=(.76, .76, .73), beard=(.075, .055, .038), blood=.28, smooth=.8, spots=-.08),
        'near-rider': dict(of='m1', burns=20, thin=.7, tone=(.96, 1.01, .99), beard=(.072, .052, .038), blood=.18, smooth=1.1, spots=-.045, cool=.92, young=.85),
        'near-student': dict(of='m3', burns=10, thin=.45, tone=(1.10, 1.06, 1.04), beard=(.018, .014, .012), blood=.12, spots=-.10, curl=True, even=.5),
        'near-doctor': dict(of='m4', burns=40, thin=.3, tone=(1.0, .96, .94), beard=(.042, .033, .027), blood=.10, spots=-.12, curl=True, even=.8),
        'near-bourgeoise': dict(bank='women', of='w2', burns=None, thin=.35, tone=(.86, .81, .76), blood=.60, spots=-.055)}


def save(d, k, im, q, size=None):
    im = Image.fromarray((np.clip(im, 0, 1) * 255 + .5).astype('u1')); im = im.resize((size, size), 3) if size else im; os.makedirs(d, exist_ok=True); im.save(f'{d}/{k}.webp', quality=q, method=6); print(d.split('/')[-1], k, os.path.getsize(f'{d}/{k}.webp') // 1024, 'KB')


def her(c, nrm, ok, h, x, a, low):
    """what the scans of women lack: ears come from a man's scan in her own tone and softened, throat and nape get the tone of the cheek"""
    face = h & (a > 100) & (a < 150) & (x > 1760) & (x < 1800); fm = np.median(c[face], 0); M = np.load(f'{sf.OUT}skin-m1.npz'); mc = np.maximum(M['c'].astype(float), .004); em = (G(((a > 250) & (a < 342) & (x > 1672)).astype(float), 6) * h)[..., None]
    c = c * (1 - em) + (mc / np.median(mc[face], 0)) ** .7 * fm * em; nrm = unit(nrm * (1 - em) + M['n'] * [.7, .7, 1] * em); th = (np.maximum(sm(x, 1915, 1965), (x < 1290) * 1.) * h)[..., None]; c = c * (1 + th * (fm * .96 / np.maximum(low(c, 30), .004) - 1)); fo = (np.maximum(1 - sm(x, 1640, 1690), sm(a, 124, 150) * (1 - sm(a, 205, 235)) * (1 - sm(x, 1735, 1765))) * h)[..., None]; c = c * (1 + .85 * fo * (fm * [.98, 1., 1.] / np.maximum(low(c, 20), .004) - 1)); f2 = np.clip(1.6 * fo * (1 - np.exp(-((x - 1690) / 22) ** 4) * (a < 150))[..., None], 0, 1); c = c * (1 - .9 * f2) + .9 * f2 * low(c, 9); nrm = unit(nrm * (1 - f2) + np.array([0, 0, 1.]) * f2); mo = two(x, a, 1868, 60, 13, 14)[..., None] * h[..., None]; c = c * (1 - mo) + mo * np.maximum(c, low(c, 22) * .92); return c, nrm, ok | (em[..., 0] > .5)


MARKS = {'m2': [(776, 617, 16, 0, 40)]}          # what would name a man and is too large for the search for moles: row, column, radius, and where like skin is found


def scan(n):
    s = dict(np.load(f"{sf.OUT}skin-{n}.npz"))
    for i, j, q, di, dj in MARKS.get(n, ()):
        u, v = np.mgrid[-2 * q:2 * q + 1, -2 * q:2 * q + 1]; w = 1 - sm(np.hypot(u, v), q * .75, q * 1.35)[..., None]
        for k in 'cn': a = s[k]; to = (slice(i - 2 * q, i + 2 * q + 1), slice(j - 2 * q, j + 2 * q + 1)); a[to] = a[to] * (1 - w) + a[i - 2 * q + di:i + 2 * q + 1 + di, j - 2 * q + dj:j + 2 * q + 1 + dj] * w
    return s


def skin(name):
    k = SKIN[name]; z = dict(np.load(f"{sf.OUT}bank-{k.get('bank', 'men')}.npz")); im, h = sculpt.raster(z['uv'], z['F'], z['px'], N); idx = tuple(nd.distance_transform_edt(~h, return_distances=False, return_indices=True)); px = im[idx]; x, y = px[..., 0], px[..., 1] - 1058; a = np.abs(y)
    s = scan(k['of']); c, nrm, ok = np.maximum(s['c'].astype(float), .003), s['n'].astype(float), s['ok']; low = lambda c, q: np.stack([G(c[..., j] * h, q) for j in range(3)], -1) / np.maximum(G(h * 1., q), 1e-3)[..., None]; lum = lambda c: c @ [.2126, .7152, .0722]
    woman = k.get('bank') == 'women'; capped = (h & ok & (a < 90) & (x > 1625) & (x < 1650)).sum() < 200          # his hat hid the forehead in the scan
    if k.get('top'):          # brow and eyes of one person over nose and mouth of another, in one tone; the seam runs through the plain skin under the eyes
        o = scan(k['top']); oc = np.maximum(o['c'].astype(float), .003); q = lambda c: np.median(c[h & (a > 100) & (a < 150) & (x > 1760) & (x < 1800)], 0); oc = oc * (q(c) / q(oc)); f = ((1 - sm(x + .10 * a, 1752, 1786)) * (1 - sm(a, 190, 235)) * h); g_ = f[..., None]; c = c * (1 - g_) + oc * g_; nrm = unit(nrm * (1 - g_) + o['n'].astype(float) * g_); seam = (np.exp(-((x + .10 * a - 1772) / 24) ** 2) * sm(a, 16, 34) * (1 - sm(a, 190, 235)) * h)[..., None]; c = c * (1 + .8 * seam * (q(c) * .96 / np.maximum(low(c, 12), .004) - 1).clip(-.4, 1.2)); ok = np.where(f > .5, o['ok'], ok)
    if woman: c, nrm, ok = her(c, nrm, ok, h, x, a, low)
    if woman: q = (.85 * sm(a, 140, 185) * (1 - sm(a, 240, 262)) * sm(x, 1735, 1775) * h)[..., None]; fm = np.median(c[h & (a > 100) & (a < 150) & (x > 1760) & (x < 1800)], 0); c = c * (1 + q * (fm / np.maximum(low(c, 9), .004) - 1).clip(-.5, 1.))          # the edge where her photograph ends, along the jaw
    if k.get('even'): q = (k['even'] * np.maximum(sm(a, 120, 175) * (1 - sm(a, 240, 262)), sm(x, 1900, 1950)) * sm(x, 1700, 1740) * h)[..., None]; fm = np.median(c[h & (a > 100) & (a < 150) & (x > 1760) & (x < 1800)], 0); c = c * (1 + q * (fm / np.maximum(low(c, 12), .004) - 1).clip(-.5, 1.))          # patches of the cap's and the hood's shade
    hid = h & (x < 1622 + .05 * a) & (x > 1290) & (not woman); f = G(hid.astype(float), 7)[..., None]; base = np.median(c[h & ((a > 100) & (a < 150) & (x > 1760) & (x < 1800) if woman or capped else ok & (a < 90) & (x > 1625) & (x < 1650))], 0); c = c * (1 - f) + f * base; nrm = unit(nrm * (1 - f) + np.array([0, 0, 1.]) * f); ok = ok & ~hid          # under the hair of his forehead: scraps
    # moles: round spots darker than what lies about them, away from brow, eye, beard and nostril
    L = np.log(lum(c)); spot = (G(L, 1.5) - G(L, 9)); plain = h & ok & ((near.beard_zone(x, a) < .05) | (woman & (a > 75))) & ((x < 1655) | ((x > 1735) & (a > 60))); m = nd.binary_dilation((spot < k.get('spots', -.13)) & plain, iterations=6); f = G(m.astype(float), 2)[..., None]; c = c * (1 - f) + f * low(c, 16) * 1.02
    # what hair hid in the scan: the broad tone is there, the grain of skin is borrowed from the cheek
    ck = (slice(1010, 1138), slice(560, 688)); patch = np.log(c[ck] / low(c, 8)[ck]); patch = patch - patch.mean((0, 1)); w = np.hanning(128)[:, None] * np.hanning(128)[None]; acc = np.zeros((N + 256, N + 256, 3)); ww = np.zeros((N + 256, N + 256, 1)); r = np.random.default_rng(4)
    for i in range(0, N + 128, 48):
        for j in range(0, N + 128, 48): q = np.rot90(patch, r.integers(4)); acc[i:i + 128, j:j + 128] += q * w[..., None]; ww[i:i + 128, j:j + 128] += w[..., None] ** 2
    grain = (acc / np.maximum(ww, 1e-4) ** .5)[64:64 + N, 64:64 + N]; bare = G((~ok & h).astype(float), 5)[..., None]; c = c * np.exp(grain * bare * .9)
    # the rims of lids and lips are filled in the scan with a flat tone: they take the colour next to them instead
    fr = h & ~ok & (((np.abs(x - 1722) < 34) & (np.abs(a - 66) < 46)) | ((np.abs(x - 1866) < 34) & (a < 66))); j = tuple(nd.distance_transform_edt(~(h & ok & ~nd.binary_dilation(fr, iterations=3)), return_distances=False, return_indices=True)); f = G(nd.binary_dilation(fr, iterations=3).astype(float), 1.2)[..., None] * h[..., None]; c = c * (1 - f) + f * c[j] * [1., .90, .88]
    if woman: q = (.62 * two(x, a, 1836, 26, 13, 46) * (x < k.get('edge', 1843)) * h); q = G(q, 2)[..., None]; c = c * (1 + q * (np.median(c[h & (a > 100) & (a < 150) & (x > 1760) & (x < 1800)], 0) * .97 / np.maximum(low(c, 9), .004) - 1).clip(0, 1.5))          # the shadow on her upper lip
    if k.get('lip'): q = (k['lip'] * np.exp(-((a / 50) ** 2 + ((x - 1861) / 23) ** 2) ** 3) * h)[..., None]; c = c * (1 - q * np.array([.06, .42, .36]))
    if k.get('smooth'):          # the furrows of his forehead belong to the man of the scan, and to his age
        q = (k['smooth'] * h * (1 - np.exp(-((a - 72) / 52) ** 6) * sm(x, 1662, 1676)) * (1 - sm(x, 1700, 1716)) * (1 - sm(a, 150, 185)))[..., None]; c = c * (1 - q) + q * low(c, 11) * np.exp(grain * .8); nrm = unit(nrm * (1 - q) + np.array([0, 0, 1.]) * q)
    if k.get('young'):          # crow's feet, bags, the furrow under the eye and the folds beside nose and chin are the scanned man's fifty years: only the broad tone and the grain stay, with half of the shade. Lids, lips, brows and nostrils are left alone
        d_ = lambda x0, a0, p, q: np.exp(-(((x - x0) / p) ** 2 + ((a - a0) / q) ** 2) ** 3); q = sm(x, 1700, 1712) * (1 - sm(x, 1962, 1990)) * (1 - sm(a, 205, 235)) * (1 - d_(1722, 64, 13, 35)) * (1 - d_(1866, 0, 19, 62)) * (1 - d_(1801, 0, 15, 50)); q = (k['young'] * G(q * h, 3))[..., None]; fm = np.median(c[h & (a > 100) & (a < 150) & (x > 1760) & (x < 1800)], 0); lo = low(c, 15); c = c * (1 - q) + q * lo * (1 + .5 * (fm * .92 / np.maximum(lo, .004) - 1).clip(0, 1.2)) * np.exp(grain * .8); nrm = unit(nrm * (1 - q) + np.array([0, 0, 1.]) * q)
    # the studio's soft shade in the sockets comes half off: the street has its own light
    e = np.exp(-(((x - 1722) / 34) ** 2 + ((a - 66) / 60) ** 2) ** 2)[..., None] * h[..., None]; lo = low(c, 12); br = np.exp(-((x - (1690 - 13 * np.sin(np.pi * np.clip((a - 18) / 125, 0, 1)) + .05 * a)) / 15) ** 4) * sm(a, 10, 26) * (1 - sm(a, 125, 160)); c = c * (1 + .45 * e * (1 - br[..., None]) * (np.median(c[h & (a > 100) & (a < 150) & (x > 1760) & (x < 1800)], 0) * .80 / lo).clip(1, 2.4) - .45 * e * (1 - br[..., None]))
    if woman:          # yellow and grey patches about mouth, bridge and jaw: half way to the hue of her cheek, light and dark stay
        fm = np.median(c[h & (a > 100) & (a < 150) & (x > 1760) & (x < 1800)], 0); lo = low(c, 14); hue = (fm / lum(fm)) / (lo / np.maximum(lum(lo), .002)[..., None]); w_ = .6 * h * (1 - np.exp(-((x - 1866) / 17) ** 4 - (a / 60) ** 4)) * (1 - np.exp(-((x - 1722) / 24) ** 4 - ((a - 66) / 50) ** 4)); c = c * (1 + w_[..., None] * (hue.clip(.6, 1.7) - 1))
    # blood: nose, cheeks, ears and lips redder, forehead a little yellower
    nose = two(x, a, 1786, 0, 30, 34); cheek = two(x, a, 1772, 112, 36, 44); ear = two(x, a, 1735, 293, 50, 34); red = k['blood'] * (.9 * nose + .75 * cheek + .12 * ear) * h; mott = np.exp(.10 * noise(6) + .07 * noise(14)); red = (red * mott)[..., None]; c = c * (1 - red * np.array([.04, .34, .30])); c = c * np.array(k['tone']); c = c * (1 - ear[..., None] * h[..., None] * np.array([.06, .02, .02]))
    # his stubble is grey: it takes the colour of the beard that grows out of it, and stays patchy
    b = (near.beard_zone(x, a) * h * (not woman) * (1 - .85 * sm(a, 165, 228)))[..., None]; mus = (not woman) * (sm(x, 1804, 1814) * (1 - sm(x, 1846, 1857)) * (1 - sm(a, 62, 84)) * h)[..., None]; b = b * (1 - .8 * (sm(x, 1796, 1806) * (1 - sm(x, 1862, 1880)) * (1 - sm(a, 78, 105)))[..., None]) if k.get('young') else np.maximum(b, mus); hair = np.clip((low(c, 24) - c) / low(c, 24), 0, 1).mean(2, keepdims=True); c = c * (1 - b * .55) + b * .55 * (np.array(k.get('beard', (0, 0, 0))) * 1.1 + .25 * c)
    e1 = (sm(a, 226, 262) * (1 - sm(a, 335, 352)) * sm(x, 1655, 1680) * h)[..., None]; fm = np.median(c[h & (a > 100) & (a < 150) & (x > 1760) & (x < 1800)], 0); c = c * (1 + .72 * e1 * (fm * [1.03, .94, .92] / np.maximum(low(c, 26), .004) - 1))          # an ear is of one flesh with the cheek
    e1 = (sm(a, 342, 368) * sm(x, 1800, 1850) * h)[..., None]; c = c * (1 - e1) + e1 * (low(c, 34) * .3 + fm * .66) * np.exp(grain * .9); nrm = unit(nrm * (1 - e1) + np.array([0, 0, 1.]) * e1)          # scraps of collar and hair in his neck
    sh = (near.scalped(px.reshape(-1, 2), k['burns']).reshape(N, N) * h); sh = G(sh, 3)[..., None]; rs = np.random.default_rng(5); comb = sum(w * nd.gaussian_filter(rs.standard_normal((N, N)), (q, (1.2 if k.get('curl') else 26) * q), mode='wrap') * q * 9 for q, w in ((1.1, .5), (2.4, .35), (6, .2))); comb = np.clip(.27 * np.exp(.55 * comb), .07, .62)[..., None]; e_ = G(np.where(a > 330, nd.minimum_filter(sh[..., 0], 160), nd.minimum_filter(sh[..., 0], 34)), 9)[..., None]; c = c * (1 - sh) + comb * sh * (np.array([.34, .20, .13]) * (1 - e_) + e_)          # combed hair in greys: the points dye it
    # his brows go in part: thinned everywhere, gone at the inner ends and along the lower edge. Those of the figure grow over it, on a line of their own
    line = 1690 - 13 * np.sin(np.pi * np.clip((a - 18) / 125, 0, 1)) + .05 * a; gone = br * np.clip(k.get('thin', .5) + .5 * sm(x - line, 0, 7) + .5 * (1 - sm(a, 22, 40)), 0, 1); over = low(c, 26); tone_ = base if woman or capped else np.median(c[h & ok & (a < 90) & (x > 1640) & (x < 1665)], 0); c = c * (1 - gone[..., None]) + (np.minimum(over * 1.1, tone_) * .4 + tone_ * .6) * np.exp(grain * .9) * gone[..., None]
    # relief: the scan's own, and pores read from the photograph (dark = deep), finest on nose and cheek
    L = np.log(np.maximum(lum(np.maximum(s['c'].astype(float), .003)), .004)); fine = np.clip(L - G(L, 3.2), -.30, .20) + bare[..., 0] * grain.mean(2); k_ = 1 - .75 * np.maximum(br * h, sh[..., 0]); hgt = fine * .00011 * k_ * (1 - .5 * b[..., 0]); su, sv = np.gradient(hgt, axis=1) / .00025, np.gradient(hgt, axis=0) / .00025
    if woman: st = nd.binary_dilation((np.hypot(nrm[..., 0], nrm[..., 1]) > .30) & h, iterations=4); nrm = unit(nrm * (1 - G(st.astype(float), 3)[..., None] * [.92, .92, 0]))          # torn edges of the scan at lids and nostrils stand up like cliffs
    nrm[..., :2] *= 1.15; nrm[..., :2] *= (1 - .7 * br * h)[..., None]; nrm[..., 0] -= su.clip(-.5, .5); nrm[..., 1] += sv.clip(-.5, .5); nrm = unit(nrm)
    fore = np.exp(-((x - 1630) / 60) ** 2 - (a / 170) ** 4); lip = np.exp(-((x - 1866) / 15) ** 2 - (a / 54) ** 4); under = np.exp(-((x - 1738) / 16) ** 2 - ((a - 66) / 40) ** 2); rough = .56 - .13 * nose - .08 * fore - .14 * lip - .05 * under - .04 * cheek + .10 * sh[..., 0] + .10 * b[..., 0] - .25 * np.clip(fine, -.2, .2) + .02 * noise(7); cav = np.clip(1 + 1.1 * np.minimum(fine, 0) * k_, .55, 1); thin = np.clip(.18 + .9 * ear + .55 * nose + .3 * lip, 0, 1)
    if k.get('cool'):          # the rider is seen from behind all day: nape and ears no redder than his face, and ears that let little sun through (that light knows no shadow and glowed in shaded streets)
        e1 = (sm(a, 205, 262) * sm(x, 1640, 1690) * (1 - sh[..., 0]) * h)[..., None]; v_, u_ = np.mgrid[0:N, 0:N] / N; e1 = np.maximum(e1, ((u_ > .67) & (v_ > .50) & (v_ < .77) & h)[..., None]); c = c * (1 - e1 * k['cool']) + e1 * k['cool'] * .88 * lum(c)[..., None] / .659 * np.array([1, .585, .385]); thin = thin * (1 - .9 * e1[..., 0] * k['cool'])
    # the hands, from the scan of a hand, in the tone of this face
    Hd = np.load(f'{sf.OUT}skin-hand.npz'); hs = Hd['h'] & ~h; hc = Hd['c'].astype(float); med = np.median(c[h & (a > 100) & (a < 150) & (x > 1760) & (x < 1800)], 0); c[hs] = (hc * (med / np.median(hc[hs], 0)) ** np.array([.85, .92, .92]) * k.get('handtint', .95))[hs]; nrm[hs] = Hd['n'][hs]; nail = Hd['nail'] * hs; rough = np.where(hs, .58 * (1 - nail) + .34 * nail, rough); cav = np.where(hs, 1, cav); thin = np.where(hs, .42, thin); hit = (h & s['h']) | hs
    idx = tuple(nd.distance_transform_edt(~hit, return_distances=False, return_indices=True)); c, nrm, R = c[idx], nrm[idx], np.dstack([cav, rough.clip(.26, .9), thin])[idx]; away = nd.distance_transform_edt(~hit); far = away > 24; q_ = hs & (np.arange(N)[:, None] > .78 * N) & (np.arange(N)[None] < .953 * N); arm = np.median(c[q_], 0) if q_.any() else med; t_ = sm(away, 2, 90)[..., None]; c = np.where(hit[..., None], c, c * (1 - t_) + (arm * .75 + med * .25) * np.exp(grain * .7) * t_); nrm[far] = [0, 0, 1];          # beyond the scanned wrist a rolled-up sleeve bares more arm: it goes over into the wrist's own tone, no step
    print(name, 'skin, linear', med.round(3)); d = OUT + name; save(d, 'c', srgb(c), 88); save(d, 'n', nrm * .5 + .5, 86); save(d, 'r', R, 80, 1024)


def eyes():
    """seen from straight ahead, 25 mm across: iris 11.7 mm, fibres, collar, dark rim, and a white that is not white: warm, veined, redder to the corners"""
    n = 1024; r_ = np.random.default_rng(8); v, u = np.mgrid[0:n, 0:n]; X, Y = (u + .5) / n * 25 - 12.5, (v + .5) / n * 25 - 12.5; R = np.hypot(X, Y); A = np.arctan2(Y, X)
    def ring(k, seed):          # noise that runs along the radius
        q = np.random.default_rng(seed).standard_normal((64, k)); q = nd.gaussian_filter(q, (7, .8), mode='wrap'); q /= q.std(); return nd.map_coordinates(q, [np.clip(R / 5.85, 0, 1) * 63, (A / (2 * np.pi) + .5) * k + .9 * np.sin(R * .8 + 3 * A)], order=1, mode='grid-wrap')
    for name, outer, inner, rim in (('brown', (.062, .030, .014), (.135, .062, .024), (.018, .011, .008)), ('grey', (.066, .080, .084), (.125, .105, .066), (.028, .034, .040))):
        t = R / 5.85; fib = np.exp(.34 * ring(150, 1) + .22 * ring(320, 2)); collar = 2.55 + .25 * np.sin(5 * A) + .22 * np.sin(11 * A + 1); m = sm(R, collar - .5, collar + 1.0)[..., None]; iris = (np.array(inner) * (1 - m) + np.array(outer) * m) * fib[..., None]; iris = iris * (1 + .5 * np.exp(-((R - collar) / .22) ** 2))[..., None]
        iris = iris * (1 - .75 * sm(t, .80, .99))[..., None] + np.array(rim) * sm(t, .84, .99)[..., None]; iris = iris * sm(R, 1.72, 1.92)[..., None] + .0022
        w = np.array([.31, .262, .225]) * np.exp(.03 * nd.gaussian_filter(r_.standard_normal((n, n)), 24) * 60)[..., None]; side = sm(np.abs(X), 7.5, 12.5)[..., None]; w = w * (1 - side * [.10, .34, .40]); vein = np.zeros((n, n))
        for i in range(150):          # fine vessels creeping in from the corners
            sg = 1 if i % 2 else -1; p = np.array([sg * r_.uniform(9.5, 12.4), r_.uniform(-6, 6)]); d = np.array([-sg, r_.normal(0, .35)]); s_ = r_.uniform(.25, 1)
            for j in range(int(r_.uniform(30, 120))):
                d = d + r_.normal(0, .20, 2); d /= np.linalg.norm(d); p = p + d * .05; q = ((p + 12.5) / 25 * n).astype(int)
                if np.hypot(*p) < 6.6 or (q < 1).any() or (q > n - 2).any(): break
                vein[q[1], q[0]] = max(vein[q[1], q[0]], s_)
        vein = np.clip(nd.gaussian_filter(vein, .9) * 3, 0, 1)[..., None]; w = w * (1 - vein * [.12, .50, .52]); e = sm(R, 5.55, 6.25)[..., None]; c = iris * (1 - e) + w * e; c = np.where(((np.abs(X - 12.1) < .5) & (np.abs(Y - 12.1) < .5))[..., None], np.array([.40, .15, .115]), c)          # uv .985, .985: the red corner
        save(OUT + 'eyes', name, srgb(c), 90)


for q in sys.argv[1:]: eyes() if q == 'eyes' else skin(q)
