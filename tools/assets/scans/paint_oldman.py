"""Colours of the old man. Hues are inferred: the photographs are black and white. Skin: a dark brown one, as his own."""
from paint import *
A = Atlas('oldman'); P = A.P; y = P[..., 1]; k = A.k / 1000; L = lum(A.photo); hd = A.m('head'); X = -.083
ph = A.photo; mx = ph.max(-1); grey = hd & ((mx - ph.min(-1)) < .34 * mx); md = np.median(L[hd & ~grey]); bad = grey | hd & ((L > 2.1 * md) | (L < .16 * md)) & (np.abs(P[..., 0] - X) > .056)      # shine on wet skin, the brim's shadow and bits of the hat are not him
eye = (np.abs(np.abs(P[..., 0] - X) - .031) < .020) & (np.abs(y - 1.649) < .012) & (P[..., 2] < -.17); lips = (np.abs(P[..., 0] - X) < .034) & (np.abs(y - 1.583) < .014) & (P[..., 2] < -.18); bad &= ~(eye | lips)
a, hr = A.skin((.150, .082, .052), .80, mask=np.zeros(hd.shape), bad=bad); hands = A.m('hand_r'); A.mix(hands, [.070, .040, .028], .14 + .10 * np.clip(noise(P, 90, 8), 0, 1)); A.mix(hd & eye, [.26, .22, .19], .0)
nk = A.m('neck'); A.plain(nk, [.135, .074, .047], .08, 21, False); A.flag[nk] = 1; A.rough[nk] = .66
st = hd & (y < 1.612) & (P[..., 2] < -.06); r = np.random.default_rng(4); stub = cv2.GaussianBlur(r.normal(size=y.shape).astype(np.float32), (0, 0), .7) * 1.9; beard = sm(-y, -1.612, -1.590) * (1 - np.exp(-(((P[..., 0] - X) / .030) ** 2 + ((y - 1.583) / .011) ** 2) ** 2)); A.mix(st, [.26, .235, .215], .34 * sm(stub, .9, 1.9) * beard); A.mix(st, [.105, .072, .056], .20 * beard)                         # some days' grey stubble
crop = (hd | nk) * sm(P[..., 2], -.112, -.096) * sm(y + .03 * noise(P, 200, 41) * .12, 1.607, 1.622); A.mix(hd | nk, np.array([.175, .165, .155]) * np.clip(1 + .30 * noise(P * [1, .3, 1], 1900, 43), .5, 1.6)[..., None], crop * np.clip(.86 + .25 * noise(P, 900, 42), 0, 1)); A.flag[(hd | nk) & (crop > .5)] = 0                        # cropped grey hair under the cap
def cloth(names, col, spread, seed, cre=.0005, weave=True): m = A.m(*names); A.plain(m, col, spread, seed, weave); A.h[m] = (cre * noise(P * [1, 1.6, 1], 55, seed + 20) + cre * .6 * noise(P, 130, seed + 21))[m]; return m
line = lambda d, wd: np.exp(-(d / wd) ** 2)
b = cloth(['blouse', 'sleeve_r', 'sleeve_l'], [.118, .142, .182], .04, 5, .0002, False); w1 = A.met * 1e3; A.h[b] += (.00006 * (np.sin(w1[..., 0] * 5.2) + np.sin(w1[..., 1] * 5.2)) + .0006 * noise(P * [1, .35, 1], 60, 71) + .0003 * noise(P * [.6, 1.4, .6], 120, 72))[b]; fade = np.clip(noise(P, 16, 61) * .6 + noise(P, 48, 62) * .5, 0, 1); A.mix(b, [.200, .222, .252], .50 * fade); sh = sm(y, 1.30, 1.46); A.mix(b, [.225, .243, .268], .32 * sh)                # indigo cotton, washed out on the shoulders
bl = A.m('blouse'); f = P[..., 2] < -.08; x = P[..., 0] + .034; A.h[bl] += ((.0012 * sm(-np.abs(x), -.018, -.0165) * sm(y, 1.225, 1.228) - .0006 * line(np.abs(x) - .0145, .0008) * (y > 1.225)) * f)[bl]; A.h[bl] -= (.0006 * line(y - .684, .0010))[bl]
A.mix(bl, [.17, .15, .125], np.clip(.35 * np.clip(noise(P, 26, 51), 0, 1) * np.exp(-((y - 1.0) / .18) ** 2) * f + .30 * sm(-y, -.80, -.67) * np.clip(.5 + .5 * noise(P, 40, 52), 0, 1), 0, .6)); A.mix(A.m('sleeve_r', 'sleeve_l'), [.16, .145, .12], .35 * sm(-y, -1.0, -.88))
A.cloth(A.m('trousers'), [.088, .080, .070], keep=.55, big=.3); tr = A.m('trousers'); A.mix(tr, [.20, .175, .14], .32 * sm(-y, -.36, -.08) * np.clip(.6 + .5 * noise(P, 50, 18), 0, 1)); A.mix(tr, [.13, .118, .10], .28 * np.exp(-((y - .49) / .07) ** 2))
h = cloth(['hat'], [.062, .058, .056], .10, 9, .0005); A.mix(h, [.115, .105, .092], .22 * np.clip(noise(P, 40, 31), 0, 1)); A.h[h] -= (.0007 * line(np.abs((np.arctan2(P[..., 0] - X, P[..., 2] + .103) * 8 / (2 * np.pi)) % 1 - .5), .010) * (y > 1.69))[h]
p = A.m('peak'); A.plain(p, [.030, .027, .025], .12, 4, False); A.rough[p] = (.42 + .12 * noise(P, 120, 5))[p]
q = cloth(['kerchief'], [.150, .046, .036], .08, 13, .0005); g = A.met / .030; ln = np.minimum(np.abs(g[..., 0] % 1 - .5), np.abs(g[..., 1] % 1 - .5)); A.mix(q, [.36, .33, .27], .55 * sm(-ln, -.05, -.03))                                                                       # a checked cotton one
A.whiskers([.40, .385, .355], half=.036)
n = A.m('buttons'); A.plain(n, [.42, .39, .33], .06, 3, False); A.rough[n] = .45
l = A.m('boots'); A.plain(l, [.044, .034, .027], .15, 4, False); A.rough[l] = (.55 + .1 * noise(P, 80, 5))[l]; A.mix(l, [.20, .175, .14], .5 * sm(-y, -.10, -.0))
A.save()
