"""Colours of the stallholder. Hues are inferred: the photographs are black and white."""
from paint import *
A = Atlas('stallholder'); P = A.P; X = .061; y = P[..., 1]; k = A.k / 1000; L = lum(A.photo); ph = A.photo; hd = A.m('head')
md = np.median(L[hd & (y < 1.53) & (P[..., 2] < -.08)]); hair = blur((((L < .50 * md) & (y > 1.554)) | (y > 1.566)).astype(float) * hd, hd, 1.6 * A.k / 1000); hair = sm(hair, .35, .65)
arms = A.m('hand_r', 'hand_l'); g = ph[..., 1] > ph[..., 0] * 1.02; grey = (ph.max(-1) - ph.min(-1)) < .16 * ph.max(-1) + .01; watch = arms & (g | grey)
a, _ = A.skin((.34, .212, .152), .8, grey=(.105, .070, .042), mask=hair, bad=watch)
A.mix(hd & (hair < .3), [.36, .15, .10], .30 * np.exp(-((np.abs(P[..., 0] - X) - .042) / .020) ** 2 - ((y - 1.497) / .022) ** 2)); A.mix(hd & (hair < .3), [.30, .12, .08], .16 * np.exp(-((P[..., 0] - X) / .016) ** 2 - ((y - 1.502) / .012) ** 2))                                   # weather: cheeks and nose
nk = blur((hd & ((y < 1.428) | ((y < 1.50) & (P[..., 2] > -.075) & (L < .62 * md)))).astype(float), hd, 3 * k); A.mix(hd, np.array([.325, .200, .142]) * (1 + .06 * noise(P, 60, 77))[..., None], sm(nk, .2, .7))      # the neck, coloured by the hair that hung there
A.mix(arms, [.24, .12, .08], .16 + .12 * np.clip(noise(P, 70, 8), 0, 1))
line = lambda d, w: np.exp(-(d / w) ** 2)
def cloth(names, col, spread, seed, cre=.0004, flag=True): m = A.m(*names); A.plain(m, col, spread, seed, flag); A.h[m] = (cre * noise(P * [1, 1.6, 1], 55, seed + 20) + cre * .6 * noise(P, 130, seed + 21))[m]; return m
s = cloth(['scarf', 'scarfends'], [.112, .034, .030], .07, 3); u = A.met / .017; r = np.floor(u[..., 1:2])[..., 0]; d = np.hypot(((u[..., 0] + .5 * (r % 2)) % 1) - .5, (u[..., 1] % 1) - .5); A.mix(s, [.34, .25, .15], .6 * sm(-d, -.13, -.07))
b = cloth(['blouse', 'sleeve_r', 'sleeve_l'], [.200, .205, .212], .06, 5, .0006); A.mix(b, [.27, .265, .25], .35 * np.clip(noise(P, 38, 61), 0, 1))
w = cloth(['shawl'], [.088, .080, .074], .10, 7, .0005); q = A.met * [1, 1] / .0062; kn = np.abs(((q[..., 0] + .5 * (np.floor(q[..., 1]) % 2)) % 1) - .5) * 2; A.h[w] += (.0007 * (1 - kn) * np.sin(np.pi * (q[..., 1] % 1)))[w]; A.c[w] *= (1 - .30 * kn * np.ones_like(kn))[..., None][w]
t = cloth(['skirt'], [.066, .066, .073], .08, 9, .0006); hem = sm(-y, -.30, -.10); A.mix(t, [.20, .175, .14], .42 * hem * np.clip(.55 + .6 * noise(P, 34, 18), 0, 1))
p = cloth(['apron'], [.335, .318, .280], .05, 11, .0011); n1 = np.clip(noise(P, 22, 31) * .7 + noise(P, 60, 32) * .5, 0, 1); lap = np.exp(-((y - .80) / .16) ** 2); A.mix(p, [.21, .175, .125], np.clip(.38 * n1 * (.35 + .9 * lap) + .15 * lap, 0, .6)); A.mix(p, [.24, .20, .15], .35 * sm(-y, -.42, -.22) * np.clip(.5 + .6 * noise(P, 40, 33), 0, 1))
for cx, cy, r0 in ((.11, .86, .014), (.0, .78, .010), (.07, .70, .018), (-.02, .93, .008), (.13, .62, .012)): A.mix(p, [.16, .10, .06], .35 * sm(-(np.hypot(P[..., 0] - cx, y - cy) + .006 * noise(P, 120, 44)), -r0, -r0 * .5) * (P[..., 2] < 0))
for yy in (.42, .60, .78, .94): A.h[p] -= (.0007 * line(y - yy - .004 * noise(P, 9, 40), .0016) * (P[..., 2] < 0))[p]                                                                               # ironed folds
A.h[p] -= (.0008 * line(P[..., 0] - X, .0016) * (P[..., 2] < 0))[p]
l = A.m('boots'); A.plain(l, [.040, .031, .024], .15, 4, False); A.rough[l] = (.55 + .1 * noise(P, 80, 5))[l]; A.mix(l, [.20, .175, .14], .5 * sm(-y, -.10, -.0))
A.save()
