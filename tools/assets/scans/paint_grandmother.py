"""Colours of the older woman. Hues are inferred: the photographs are black and white."""
from paint import *
from hairline import above
A = Atlas('grandmother'); P = A.P; X = .107; y = P[..., 1]; k = A.k / 1000; L = lum(A.photo); ph = A.photo; hd = A.m('head'); up = above('grandmother', P)
md = np.median(L[hd & (y < 1.55) & (y > 1.44) & (P[..., 2] < -.24)]); dark = hd & (((L < .60 * md) & (y > 1.560)) | (((L < .42 * md) | ((ph.max(-1) - ph.min(-1)) < .30 * ph.max(-1))) & (P[..., 2] > -.235)))      # what is left of the cropped hair is painted over with skin
dark |= hd & (np.abs(P[..., 0] - X) > .050) & (y > 1.532) & (L < .80 * md)
dark = hd & cv2.dilate(dark.astype(np.uint8), np.ones((9, 9))).astype(bool) & ((P[..., 2] > -.235) | (y > 1.556) | (np.abs(P[..., 0] - X) > .048))
a, _ = A.skin((.335, .212, .155), .72, mask=np.zeros(hd.shape), bad=dark); hands = A.m('hand_r'); A.mix(hands, [.25, .13, .09], .14 + .10 * np.clip(noise(P, 90, 8), 0, 1))
gone = np.maximum(blur(dark.astype(float), hd, 4 * k), sm(y, 1.545, 1.580) * (P[..., 2] < -.20)); A.mix(hd, np.array([.345, .222, .164]) * (1 + .05 * noise(P, 70, 77))[..., None], sm(gone, .15, .6)); g_ = sm(np.maximum(gone, sm(up, -.022, -.008)), .05, .45)[..., None]; A.nor[hd] = (A.nor * (1 - g_) + np.array([0, 0, 1.]) * g_)[hd]; A.cav[hd] = (A.cav * (1 - g_[..., 0]) + g_[..., 0])[hd]      # the bumps of the cropped hair are in the baked normals too
A.mix(hd, [.36, .15, .11], .20 * np.exp(-((np.abs(P[..., 0] - X) - .043) / .018) ** 2 - ((y - 1.497) / .020) ** 2)); A.mix(hd, [.33, .14, .10], .14 * np.exp(-((P[..., 0] - X) / .015) ** 2 - ((y - 1.498) / .012) ** 2))
A.mix(hd, [.20, .15, .12], .45 * sm(up, -.012, .004))                                                         # roots showing under the edge of the hair
h, gg, w = A.strands(['hair', 'bun'], A.met[..., 0] * 1e3, [.070, .060, .052], [.265, .250, .228], how=.44); hr = A.m('hair'); A.a[hr] = np.clip((up + .0035 + .0030 * gg(w * 3.1, 7000) + .0022 * gg(w * .7, 8000)) / .0016 + .5, 0, 1)[hr]; t = sm(up, -.006, .030); A.c[hr] *= (.62 + .38 * t)[hr][:, None]
def cloth(names, col, spread, seed, cre=.0004): m = A.m(*names); A.plain(m, col, spread, seed); A.h[m] = (cre * noise(P * [1, 1.6, 1], 55, seed + 20) + cre * .6 * noise(P, 130, seed + 21))[m]; return m
line = lambda d, wd: np.exp(-(d / wd) ** 2)
b = cloth(['bodice', 'sleeve_r', 'sleeve_l', 'collar'], [.056, .052, .060], .07, 5, .0006); A.mix(b, [.095, .088, .088], .35 * np.clip(noise(P, 38, 61), 0, 1)); bd = A.m('bodice') & (P[..., 2] < -.15); A.h[bd] += (.0014 * sm(-(P[..., 0] - .100), -.0145, -.0130) * sm(np.abs(P[..., 0] - .1), .05, .03) - .0006 * line(P[..., 0] - .1105, .0010))[bd]; A.mix(A.m('collar'), [.50, .48, .43], .85 * sm(A.met[..., 1], .0400, .0412))     # a thread of white at the throat
s = cloth(['shawl'], [.118, .088, .094], .10, 7, .0005); q = A.met / .0062; kn = np.abs(((q[..., 0] + .5 * (np.floor(q[..., 1]) % 2)) % 1) - .5) * 2; A.h[s] += (.0007 * (1 - kn) * np.sin(np.pi * (q[..., 1] % 1)))[s]; A.c[s] *= (1 - .30 * kn)[s][:, None]
t = cloth(['skirt'], [.054, .052, .056], .08, 9, .0006); A.mix(t, [.20, .175, .14], .40 * sm(-y, -.28, -.09) * np.clip(.55 + .6 * noise(P, 34, 18), 0, 1))
p = cloth(['apron'], [.115, .140, .190], .06, 11, .0010); lap = np.exp(-((y - .80) / .18) ** 2); A.mix(p, [.22, .245, .285], np.clip(.45 * np.clip(noise(P, 18, 31) * .6 + noise(P, 55, 32) * .5, 0, 1) + .22 * lap, 0, .6)); A.mix(p, [.20, .175, .14], .35 * sm(-y, -.42, -.20) * np.clip(.5 + .6 * noise(P, 40, 33), 0, 1))
for yy in (.44, .62, .80, .96): A.h[p] -= (.0006 * line(y - yy - .004 * noise(P, 9, 40), .0016) * (P[..., 2] < -.1))[p]
n = A.m('buttons'); A.plain(n, [.030, .027, .026], .1, 3, False); A.rough[n] = .40
l = A.m('boots'); A.plain(l, [.036, .030, .026], .15, 4, False); A.rough[l] = (.55 + .1 * noise(P, 80, 5))[l]; A.mix(l, [.20, .175, .14], .5 * sm(-y, -.10, -.0))
A.save()
