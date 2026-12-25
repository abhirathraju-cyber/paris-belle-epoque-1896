"""Colours of the working girl. Hues are inferred: the photographs are black and white."""
from paint import *
from hairline import above
from scipy.spatial import cKDTree
A = Atlas('midinette'); P = A.P; X = .089; y = P[..., 1]; k = A.k / 1000; hd = A.m('head'); up = above('midinette', P)
# her left cheek is the right one turned over (midinette.py): its picture too
lf = hd & (P[..., 0] < X - .034); rt = hd & (P[..., 0] > X) & A.hit; far, j = cKDTree(P[rt]).query(P[lf] * [-1, 1, 1] + [2 * X, 0, 0]); ok = far < .004
for a in (A.photo, A.nor): v = a[lf]; v[ok] = a[rt][j[ok]]; a[lf] = v
hv = A.hit[lf]; hv[:] = ok; A.hit[lf] = hv
ph = A.photo; L = lum(ph); dx = np.abs(P[..., 0] - X); md = np.median(L[hd & (y < 1.57) & (y > 1.52) & (dx < .05)])
brow = (((np.abs(dx - .029) < .018) & (np.abs(y - 1.594) < .013)) | ((np.abs(dx - .032) < .027) & (np.abs(y - 1.613) < .011))); lips = (dx < .034) & (np.abs(y - 1.529) < .015); dark = hd & (L < np.where(y > 1.626, np.where(y > 1.640, 9., .90), np.where(dx > .046, .78, .62)) * md) & ~brow & ~lips & ((dx > .046) | (y > 1.622)); dark = hd & cv2.dilate(dark.astype(np.uint8), np.ones((7, 7))).astype(bool)      # loose hair on the brow and the temples
lw = sm(ph[..., 0] / (ph[..., 1] + 1e-4), np.median((ph[..., 0] / (ph[..., 1] + 1e-4))[hd & (y < 1.57) & (dx < .05)]) * 1.12, np.median((ph[..., 0] / (ph[..., 1] + 1e-4))[hd & (y < 1.57) & (dx < .05)]) * 1.45)[..., None] * (hd & lips)[..., None]; ph[:] = ph * (1 - lw) + ph * [.92, 1.16, 1.06] * lw                                                                                                                 # no lipstick
a, _ = A.skin((.375, .245, .185), .62, mask=np.zeros(hd.shape), bad=dark); A.mix(A.m('hand_l'), [.29, .16, .115], .10 + .08 * np.clip(noise(P, 90, 8), 0, 1))
gone = np.maximum(blur(dark.astype(float), hd, 4 * k), sm(up, -.018, -.006)); g_ = sm(gone, .05, .45)[..., None]; A.nor[hd] = (A.nor * (1 - g_) + np.array([0, 0, 1.]) * g_)[hd]; A.cav[hd] = (A.cav * (1 - g_[..., 0]) + g_[..., 0])[hd]
s_ = blur(A.nor, hd, 1.6 * k); A.nor[hd] = (A.nor * .45 + s_ * .55)[hd]; ey = np.maximum(np.exp(-((dx - .032) / .020) ** 4 - ((y - 1.592) / .013) ** 4), 1 - sm(y, 1.492, 1.508))[..., None]; A.nor[hd] = (A.nor * (1 - ey) + np.array([0, 0, 1.]) * ey)[hd]; A.cav[hd] = (A.cav * (1 - ey[..., 0]) + ey[..., 0])[hd]; A.mix(hd, [.375, .245, .185], .75 * (1 - sm(y, 1.486, 1.512)) * sm(P[..., 2], -.15, -.11))                                             # young skin
A.mix(hd, [.42, .17, .125], .20 * np.exp(-((dx - .042) / .018) ** 2 - ((y - 1.553) / .018) ** 2)); A.mix(hd, [.20, .135, .095], .34 * sm(up, -.008, .004))
A.mix(hd, [.375, .245, .185], .92 * sm(y, 1.622, 1.629)); nk = A.m('neck'); A.plain(nk, [.470, .310, .235], .05, 21, False); A.flag[nk] = 1; A.rough[nk] = .62
h, gg, w = A.strands(['hair', 'bun'], A.met[..., 0] * 1e3, [.036, .022, .013], [.120, .074, .042], how=.32); hr = A.m('hair'); A.a[hr] = np.clip((up + .0035 + .0016 * gg(w * 3.1, 7000) + .0012 * gg(w * .7, 8000)) / .0040 + .5, 0, 1)[hr]; t = sm(up, -.006, .016); A.c[hr] *= (.86 + .14 * t)[hr][:, None]
def cloth(names, col, spread, seed, cre=.0004, weave=True): m = A.m(*names); A.plain(m, col, spread, seed, weave); A.h[m] = (cre * noise(P * [1, 1.6, 1], 55, seed + 20) + cre * .6 * noise(P, 130, seed + 21))[m]; return m
line = lambda d, wd: np.exp(-(d / wd) ** 2)
b = cloth(['blouse', 'sleeve_r', 'sleeve_l', 'collar'], [.500, .480, .425], .03, 5, .0003, False); w1 = A.met * 1e3; A.h[b] += (.00005 * (np.sin(w1[..., 0] * 5.6) + np.sin(w1[..., 1] * 5.6)))[b]
q = A.met / .0125; ix = np.floor(q); o = .5 * (ix[..., 1] % 2); fx, fy = (q[..., 0] + o) % 1 - .5, q[..., 1] % 1 - .5; A.mix(b, [.075, .085, .150], .85 * sm(-np.hypot(fx, fy), -.115, -.075))                                                 # a small printed spot
bd = A.m('blouse') & (P[..., 2] < -.06); cx = P[..., 0] - (X - .075 * (1.40 - y)); A.h[bd] += (.0012 * sm(-np.abs(cx), -.0140, -.0125) - .0006 * line(np.abs(cx) - .0105, .0008))[bd]
A.mix(A.m('sleeve_l', 'sleeve_r'), [.36, .33, .28], .22 * sm(-y, -.96, -.84)); A.mix(b, [.36, .34, .30], .20 * np.clip(noise(P, 30, 61), 0, 1))
t = cloth(['skirt', 'yoke'], [.060, .064, .086], .07, 9, .0005); A.mix(t, [.125, .115, .100], .34 * sm(-y, -.24, -.05) * np.clip(.55 + .6 * noise(P, 34, 18), 0, 1)); yk = A.m('yoke'); A.h[yk] -= (.0006 * line(y - .918 - .012 * np.cos((P[..., 0] - .05) * 12), .0012))[yk]
l = A.m('belt'); A.plain(l, [.040, .028, .021], .10, 4, False); A.rough[l] = .46; A.h[l] -= (.0004 * line(np.abs(y - 1.088 - .0) - .013, .0008))[l]
n = A.m('buttons'); A.plain(n, [.52, .49, .43], .06, 3, False); A.rough[n] = .38
l = A.m('boots'); A.plain(l, [.036, .030, .026], .15, 4, False); A.rough[l] = (.50 + .1 * noise(P, 80, 5))[l]; A.mix(l, [.20, .175, .14], .45 * sm(-y, -.10, -.0))
A.save()
