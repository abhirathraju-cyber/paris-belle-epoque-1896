"""python scan_tex.py bank men m1 m2 : the skins of the bank's heads, once; then python scan_tex.py <near-name>... : the skin of a figure mixed from them, to public/tex/people-<name>/{c,n,r}.webp.
Every texel looks up the nearest point of the scan: colour from the photograph, normal from the million-triangle mesh. What the scan can not show (under hair, inside lids, between the lips) is filled from the skin round it."""
import sys, os
import numpy as np
from PIL import Image
from scipy import ndimage as nd
from scipy.spatial import cKDTree
import mh, sculpt, near, person, scanned as sc, scanfit as sf
from near_tex import two, noise, G, N
from tex import lin, srgb


def look(P, Nn, V, F, NV, tree):
    """nearest triangle, weights, distance and smooth normal, in pieces"""
    T, B, D, M = [], [], [], []
    for i in range(0, len(P), 150000):
        _, t, b, d = sf.closest(P[i:i + 150000], V, F, tree, 6)
        m = (NV[F[t]] * b[..., None]).sum(1)
        T.append(t); B.append(b); D.append(d); M.append(m / np.maximum(np.linalg.norm(m, axis=1, keepdims=True), 1e-9))
    return np.concatenate(T), np.concatenate(B), np.concatenate(D), np.concatenate(M)


def fill(c, ok):
    """what is missing, from coarse to fine"""
    lv = [(c * ok[..., None], ok.astype(float))]
    while lv[-1][0].shape[0] > 8:
        a, w = lv[-1]; n = a.shape[0] // 2
        lv.append((a.reshape(n, 2, n, 2, -1).sum((1, 3)), w.reshape(n, 2, n, 2).sum((1, 3))))
    out = lv[-1][0] / np.maximum(lv[-1][1], 1e-9)[..., None]; out[lv[-1][1] == 0] = np.median(c[ok], axis=0)
    for a, w in lv[-2::-1]:
        up = nd.zoom(out, (2, 2, 1), order=1); out = np.where(w[..., None] > 0, a / np.maximum(w, 1e-9)[..., None], up)
    return out


def G2(a): return np.stack([nd.gaussian_filter(a[..., j], 1.5, mode='nearest') for j in range(3)], -1)
def unit(a): return a / np.maximum(np.linalg.norm(a, axis=-1, keepdims=True), 1e-9)


def frame(im, h, n):
    """directions of the sheet's x and y on the skin"""
    idx = nd.distance_transform_edt(~h, return_distances=False, return_indices=True); W = im[..., :3][tuple(idx)]; Tx, Ty = G2(np.gradient(W, axis=1))[h], G2(np.gradient(W, axis=0))[h]
    Tx = unit(Tx - n * (Tx * n).sum(1, keepdims=True)); Ty = Ty - n * (Ty * n).sum(1, keepdims=True); return Tx, unit(Ty - Tx * (Ty * Tx).sum(1, keepdims=True))


def tangent(M, n, Tx, Ty, bad):
    ts = np.stack([(M * Tx).sum(1), -(M * Ty).sum(1), (M * n).sum(1)], 1); return np.where((bad | (ts[:, 2] < .3))[:, None], [0, 0, 1], ts)


def bank(which, name):
    """one head of the bank on our sheet: colour (linear, holes filled), relief, and where the scan was really seen"""
    z = dict(np.load(f'{sf.OUT}bank-{which}.npz')); f = dict(np.load(f'{sf.OUT}scanfit-{name}.npz')); k = sf.FIGURES[name]; X = z['X_' + name]; C = person.CENTRES(X)
    im, h = sculpt.raster(z['uv'], z['F'], np.c_[z['V_' + name], z['N_' + name], z['px']], N); q = im[h]; P, n = q[:, :3], unit(q[:, 3:6]); Tx, Ty = frame(im, h, n)
    s = sc.Scan(k['scan']); V = f['s'] * s.V @ f['R'].T + f['t']; NV = s.N @ f['R'].T; F = np.where((V[s.F][:, :, 1] > 1.42).all(1))[0]; T, B, D, M = look(P, n, V, s.F[F], NV, cKDTree(V[s.F[F]].mean(1))); col = s.colour((s.uv[F[T]] * B[..., None]).sum(1)); del s
    SV, SF = f['SV'].astype(float), f['SF']; NF = np.zeros_like(SV); fn = np.cross(SV[SF[:, 1]] - SV[SF[:, 0]], SV[SF[:, 2]] - SV[SF[:, 0]])
    for j in range(3): np.add.at(NF, SF[:, j], fn)
    _, _, D2, M2 = look(P, n, SV, SF, unit(NF), cKDTree(SV[SF].mean(1)))
    e = np.min([np.where((n * (P - C[j])).sum(1) < .004, 0, 9) + np.linalg.norm(P - C[j], axis=1) for j in 'lr'], 0)          # turned towards the eyeball
    good = ((M * n).sum(1) > .35) & (D < .0030) & ~near.scalp(q[:, 6:8]) & ~(e < .0165) & (P[:, 1] > 1.50) & (q[:, 6] > max(1290, k.get('above', 0))); good &= bool(k.get('ears', True)) | ~((np.abs(q[:, 7] - 1058) > 235) & (np.abs(q[:, 7] - 1058) < 345) & (q[:, 6] > 1640))
    B2 = f['B'][:len(k['front']), :2]          # the first landmarks run round each eye: what lies inside is eyeball, not skin
    for i0, i1 in ((0, 13), (16, 29)):
        O = B2[i0:i1]; m = O.mean(0); O = O[np.argsort(np.arctan2(O[:, 1] - m[1], O[:, 0] - m[0]))]; O = m + (O - m) * [1.03, 1.10]; w = np.zeros(len(P), bool)
        for u, v in zip(O, np.roll(O, -1, 0)): cr = (u[1] > P[:, 1]) != (v[1] > P[:, 1]); w ^= cr & (P[:, 0] < (v[0] - u[0]) * (P[:, 1] - u[1]) / (v[1] - u[1] + 1e-12) + u[0])
        good &= ~(w & (P[:, 2] < C['l'][2]))
    a = np.abs(q[:, 7] - 1058); lum = col.mean(1); med = np.median(col[good & (a < 170) & (q[:, 6] > 1700)], axis=0); good &= ~((col[:, 0] / col[:, 2] < .86 * med[0] / med[2]) & ((q[:, 6] < 1665) | (a > 170)))          # stray hairs of his own
    nape = a > 225; good &= ~(nape & (q[:, 6] > 1700) & (lum < .80 * np.median(lum[nape & good])) & ~((a > 255) & (a < 340) & (q[:, 6] < 1840))); d = P - X[[493, 494]].mean(0); good &= ~((np.abs(d[:, 0]) < .026) & (np.abs(d[:, 1]) < .010) & (n[:, 2] > -.1))
    c, nrm, ok = np.zeros((N, N, 3)), np.zeros((N, N, 3)), np.zeros((N, N), bool); nrm[..., 2] = 1; c[h] = lin(col); ok[h] = good; ok = nd.binary_erosion(ok, iterations=2); nrm[h] = tangent(M2, n, Tx, Ty, ~good | (D2 > .003)); nrm[~ok] = [0, 0, 1]; c = np.where((h & ~ok)[..., None], fill(c, ok), c)
    np.savez(f'{sf.OUT}skin-{name}.npz', c=c.astype('f4'), n=nrm.astype('f4'), ok=ok, h=h); print(name, 'from the scan %.0f %%' % (100 * good.mean()), 'skin', np.median(c[ok], axis=0).round(3))
    if 'hand' in k and 'hand_V' in z:
        im, h = sculpt.raster(z['hand_uv'], z['hand_F'], np.c_[z['hand_S'], z['hand_SN'], z['hand_px'], z['hand_V'], z['hand_N']], N); q = im[h]; P, n = q[:, :3], unit(q[:, 3:6]); Tx, Ty = frame(im, h, n); s = sc.Scan(k['hand']['scan']); F = f['hand_T']; T, B, D, M = look(P, n, s.V, s.F[F], s.N, cKDTree(s.V[s.F[F]].mean(1)))
        col = s.colour((s.uv[F[T]] * B[..., None]).sum(1)); med = np.median(col, 0); R0 = np.percentile((s.V[s.F[F]].mean(1) - s.V[s.F[F]].mean((0, 1)))[:, 1], 5); good = ((M * n).sum(1) > .45) & (D < .0025) & (col[:, 0] / col[:, 2] > .84 * med[0] / med[2]) & (col.mean(1) > .55 * med.mean()) & (col.mean(1) < 1.35 * med.mean())          # not the dark joins between fingers, not the backdrop
        c, nrm, ok, nail = np.zeros((N, N, 3)), np.zeros((N, N, 3)), np.zeros((N, N), bool), np.zeros((N, N)); nrm[..., 2] = 1; c[h] = lin(col); ok[h] = good; ok = nd.binary_erosion(nd.binary_opening(ok, iterations=3), iterations=3); nrm[h] = tangent(M, n, Tx, Ty, ~good); soft = nd.gaussian_filter(ok.astype(float), 6)[..., None] ** 1.5; t = fill(c, ok); t = np.stack([nd.gaussian_filter(t[..., j], 5) for j in range(3)], -1)
        c = np.where(ok[..., None], c * soft + t * (1 - soft), t); nrm = unit(nrm * soft + np.array([0, 0, 1]) * (1 - soft)); nail[h] = sculpt.hand_field(None, q[:, 8:11] * [-1, 1, 1], unit(q[:, 11:14]) * [-1, 1, 1], .5)[2]; np.savez(f'{sf.OUT}skin-hand.npz', c=c.astype('f4'), n=nrm.astype('f4'), h=h, nail=nail.astype('f4')); print('hand from the scan %.0f %%' % (100 * good.mean()))


def zone(px, seed, k):
    """soft patches of the face, each from another skin: which one wins, 0..1 for each of k"""
    x, y = px[..., 0], px[..., 1] - 1058; r = np.random.default_rng(seed); w = []
    for i in range(k): p = r.uniform(0, 6.28, 6); w.append(np.sin(x / 95 + p[0]) + np.sin(y / 120 + p[1]) + np.sin((x + y) / 140 + p[2]) + .8 * np.sin((x - y) / 70 + p[3]))
    w = np.exp(3 * np.stack(w)); return w / w.sum(0)


def paint(name, size=1024):
    """the skin of one figure: broad colour from all its heads, fine marks from one here and another there"""
    k = near.SKINS[name]; z = dict(np.load(f"{sf.OUT}bank-{k.get('bank', 'men')}.npz")); im, h0 = sculpt.raster(z['uv'], z['F'], z['px'], N); idx = nd.distance_transform_edt(~h0, return_distances=False, return_indices=True); px = im[tuple(idx)]; x, y = px[..., 0], px[..., 1] - 1058; a = np.abs(y); y_ = lambda v, i, j: np.interp(v, [i, j], [0, 1])
    names = [n for n in k['mix'] if n != 'plain']; S = [np.load(f'{sf.OUT}skin-{n}.npz') for n in names]; v = np.array([k['mix'][n] for n in names], float); v /= v.sum(); age = k.get('age', 1.); low = lambda c, s=26: np.stack([G(c[..., j], s) for j in range(3)], -1); isH = S[0]['h']
    br = np.exp(-((x - (1690 - 13 * np.sin(np.pi * np.clip((a - 18) / 125, 0, 1)) + .05 * a)) / 17) ** 4) * sculpt.sm(a, 10, 26) * (1 - sculpt.sm(a, 125, 160))          # brows: the first head's, greyed or darkened below
    Z = zone(px, k.get('seed', 1), len(S)); Z = Z * v[:, None, None] ** .5; Z[0] += 9 * br; Z /= Z.sum(0); C, D, Nn = 0, 0, 0
    for i, s in enumerate(S): c = np.maximum(s['c'].astype(float), .004); lo = np.maximum(low(c), .004); C = C + v[i] * lo; D = D + Z[i][..., None] * np.log(c / lo); Nn = Nn + Z[i][..., None] * s['n']
    if k.get('bank') == 'women':          # stray hairs over the forehead go, and moles, by which a person would be known
        plain = (a > 42) & (x > 1735) & ~((x > 1835) & (a < 75)); D = np.where(plain[..., None], D.clip(-.16, .3), D); fo = G(np.where((x < 1668) | ((a > 128) & (x < 1735)), 1., 0.), 4)[..., None]; D = D * (1 - .9 * fo); Nn = Nn * [1, 1, 1] + fo * (np.array([0, 0, 1]) - Nn) * .85
    else: fo = (G(np.where(x < 1590, 1., 0.), 10) * isH)[..., None]; D = D * (1 - .8 * fo); Nn = Nn * [1, 1, 1] + fo * (np.array([0, 0, 1]) - Nn) * .75          # marks high on the brow
    ok = np.minimum.reduce([s['ok'] for s in S]); c = C * np.exp(D * (1 - .45 * (1 - age))); nrm = Nn * [.35 + .65 * age, .35 + .65 * age, 1]; c = c * np.array(k.get('tint', (.93, 1.08, 1.12))); woman = k.get('bank') == 'women'
    H = np.load(f'{sf.OUT}skin-hand.npz'); hs = H['h'] & ~isH; hc = H['c'].astype(float); face = isH & ok & (a > 60) & (a < 165) & (x > 1755) & (x < 1815); fm, hm = np.median(c[face], axis=0), np.median(hc[hs], axis=0); c[hs] = (hc * (fm / hm) ** np.array([.8, .9, .9]) * k.get('handtint', 1.))[hs]; nrm[hs] = H['n'][hs]
    if woman:          # ears and hands were scanned on men only: their shape of light and dark is kept, smoother and in her colour
        M1 = np.load(f'{sf.OUT}skin-m1.npz'); mc = np.maximum(M1['c'].astype(float), .004); em = G(((a > 250) & (a < 342) & (x > 1672)).astype(float), 6) * isH; ec = (mc / np.median(mc[face], axis=0)) ** .8 * fm; c = c * (1 - em[..., None]) + ec * em[..., None]; nrm = unit(nrm * (1 - em[..., None]) + M1['n'] * em[..., None]); hl = low(c, 14); c[hs] = (hl * (c / np.maximum(hl, .004)) ** .55)[hs]; nrm[hs] = unit(nrm * [.55, .55, 1])[hs]
    if woman:          # throat and nape are bare: one tone with the cheek, the photograph's marks kept
        th = np.maximum(sculpt.sm(x, 1915, 1965), (x < 1290) * 1.) * isH; lo = np.maximum(low(c, 30), .004); tp = sculpt.sm(a, 98, 122) * (1 - sculpt.sm(a, 205, 235)) * sculpt.sm(x, 1650, 1672) * (1 - sculpt.sm(x, 1735, 1765)) * (1 - br) * isH; c = c * (1 + .9 * tp[..., None] * (fm * .98 / np.maximum(low(c, 16), .004) - 1)); c = c * (1 + th[..., None] * (np.median(c[isH & (a > 110) & (a < 180) & (x > 1800) & (x < 1850)], axis=0) * .96 / lo - 1))
    lid = sculpt.sm(x - (1690 - 13 * np.sin(np.pi * np.clip((a - 18) / 125, 0, 1)) + .05 * a), 12, 18) * (1 - sculpt.sm(x, 1710, 1721)) * sculpt.sm(a, 12, 26) * (1 - sculpt.sm(a, 108, 130)) * isH; lo = np.maximum(low(c, 9), .004); c = c * (1 + lid[..., None] * .92 * (np.maximum(1, fm * [.80, .72, .70] / lo) - 1))          # the photograph's shade in the socket: the light of the game makes its own, and a shut lid is skin
    nail = G(H['nail'] * hs, .7); hit = isH | hs
    L = np.log(np.maximum(c.mean(2), .01)); fine = np.clip(L - G(L, 4), -.25, .18); beard = np.where(isH, near.beard_zone(x, a), 0); mus = np.where(isH, sculpt.sm(x, 1800, 1812) * (1 - sculpt.sm(x, 1845, 1856)) * (1 - sculpt.sm(a, 70, 95)), 0); beard, mus = (0 * beard, 0 * mus) if woman else (beard, mus); hairy = np.maximum(np.maximum(beard, mus), br * isH)
    c = c * (1 - k.get('brow', .4) * (br * sculpt.sm(a, 40, 90) * isH)[..., None]); nrm[..., :2] *= (1 - .75 * br * isH)[..., None]
    hgt = fine * .00006 * (1 - .7 * hairy); su, sv = np.gradient(hgt, axis=1) / .00025, np.gradient(hgt, axis=0) / .00025; nrm[..., 0] -= su.clip(-.4, .4) * hit; nrm[..., 1] += sv.clip(-.4, .4) * hit; nrm = unit(nrm)          # pores, read from the photograph
    stub = np.array(k.get('stub', (.085, .072, .062))); sh = near.scalped(px.reshape(-1, 2), k.get('burns')).reshape(N, N) * isH; sh = G(sh, 2) * isH; na = sculpt.sm(a, 190, 230) * sculpt.sm(x, 1780, 1812) * isH; c = c * (1 - na[..., None]) + na[..., None] * np.median(c[isH & (a > 110) & (a < 180) & (x > 1800) & (x < 1850)], axis=0) * .96; nrm[..., :2] *= (1 - na)[..., None]; rs = np.random.default_rng(5); comb = sum(w * nd.gaussian_filter(rs.standard_normal((N, N)), (q, 26 * q), mode='wrap') * q * 9 for q, w in ((1.1, .5), (2.4, .35), (6, .2))); comb = np.clip(.27 * np.exp(.55 * comb), .07, .62)          # combed hair in greys: the vertices dye it
    nrm[..., 1] += np.clip(np.gradient(comb, axis=0) * 6, -.5, .5) * sh; nrm = unit(nrm); c = c * (1 - sh[..., None]) + comb[..., None] * sh[..., None]; b_ = k.get('beard', 0.) * (beard * isH)[..., None]; c = c * (1 - b_) + b_ * stub * 1.4
    ck = sculpt.sm(a, 75, 100) * (1 - sculpt.sm(a, 185, 215)) * sculpt.sm(x, 1745, 1765) * (1 - sculpt.sm(x, 1825, 1850)) * isH; c = c * (np.median(c[ck > .5], axis=0) / np.maximum(low(c, 20), .01)) ** (.7 * ck[..., None])          # no blotch of shaven beard high on the cheek
    red = k.get('red', 0.) * (np.exp(-((x - 1782) / 34) ** 2 - (a / 50) ** 2) + .8 * np.exp(-((x - 1775) / 40) ** 2 - ((a - 110) / 50) ** 2)) * isH; c = c * (1 - red[..., None] * np.array([0, .45, .40]))
    nose = np.exp(-((x - 1782) / 34) ** 2 - (a / 46) ** 2); fore = np.exp(-((x - 1630) / 60) ** 2 - (a / 170) ** 4); lip = np.exp(-((x - 1866) / 15) ** 2 - (a / 54) ** 4); ear = two(x, a, 1735, 293, 50, 34)
    cv = np.clip(1 + .8 * np.minimum(fine, 0) * (1 - hairy), .6, 1); ro = np.where(isH, .60 - .16 * nose - .09 * fore - .16 * lip + .10 * sh, .58) * (1 - nail) + .34 * nail + .05 * (1 - cv) + .015 * noise(7); thin = np.where(isH, np.clip(.18 + .9 * ear + .55 * nose + .3 * lip, 0, 1), .42)
    idx = tuple(nd.distance_transform_edt(~hit, return_distances=False, return_indices=True)); c, nrm, r = c[idx], nrm[idx], np.dstack([cv, ro.clip(.28, .9), thin])[idx]; far = 1 - G(hit.astype(float), 9); far = np.clip(far * 2 - .1, 0, 1)[..., None] * ~hit[..., None]; b1 = nd.uniform_filter(c, (90, 90, 1)); c = c * (1 - far) + far * b1 * np.exp(.05 * noise(3) + .06 * noise(24))[..., None]; nrm = unit(nrm * (1 - far) + np.array([0, 0, 1]) * far);          # a bare forearm goes on in the even tone of the wrist
    d_ = f'{mh.ROOT}/public/tex/people-{name}'; os.makedirs(d_, exist_ok=True)
    for q, im, ql, sz in (('c', srgb(np.clip(c, .004, .95)), k.get('quality', 84), size), ('n', nrm * .5 + .5, 80, size), ('r', r, 74, 512)):
        im = Image.fromarray((np.clip(im, 0, 1) * 255 + .5).astype(np.uint8)); im = im.resize((sz, sz), 3) if sz != N else im; im.save(f'{d_}/{q}.webp', quality=ql, method=6); print(name, q, os.path.getsize(f'{d_}/{q}.webp') // 1024, 'KB')


if __name__ == '__main__':
    if sys.argv[1] == 'bank': [bank(sys.argv[2], n) for n in sys.argv[3:]]
    else: [paint(n) for n in sys.argv[1:]]
