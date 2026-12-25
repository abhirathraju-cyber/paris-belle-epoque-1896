"""Colours of the carter. Hues are inferred: the photographs of 1895 to 1900 are black and white."""
from paint import *
A = Atlas('carter'); P = A.P; y = P[..., 1]; L = A.photo; k = A.k / 1000                                   # texels a millimetre
a, hair = A.skin((.315, .195, .138), .72, (.30, .275, .24)); hands = A.m('hand_r', 'hand_l'); A.mix(hands, [.10, .065, .045], .16 + .10 * np.clip(noise(P, 90, 8), 0, 1))
A.cloth(A.m('jersey'), [.100, .106, .116], keep=.9, big=.35)
st = (L[..., 0] > L[..., 2] * .62) | (lum(L) > blur(lum(L), A.m('trousers'), 8 * k) * 1.55)
A.cloth(A.m('trousers'), [.115, .092, .068], keep=.55, big=.35, stitch=st)
# ---- waistcoat: worn black-brown wool; edge, seams, welts and strap raised in the normal map
w = A.m('waistcoat'); A.plain(w, [.056, .050, .044], .09, 2); f = P[..., 2] < -.02; cx = -.010; x = P[..., 0] - cx; h = np.zeros(x.shape)
line = lambda d, wd: np.exp(-(d / wd) ** 2)
h += .0022 * sm(-x, -.0165, -.0150) * f * (np.abs(x) < .08) * (1 - sm(np.abs(x), .03, .08)); h -= .0005 * line(x - .0115, .0009) * f                                     # his left side laps over the right
for s_ in (-1, 1):
    for yy, hw in ((1.075, .055), (1.215, .042)): X = s_ * x - .088; Y = y - yy - .10 * X; ins = sm(hw - np.abs(X), 0, .0012) * sm(.0085 - np.abs(Y), 0, .0012); h += .0016 * ins * f; h -= .0014 * line(Y - .0095, .0012) * sm(hw - np.abs(X), 0, .002) * f; A.mix(w & f, [.008, .007, .006], .7 * line(Y - .0095, .0012) * sm(hw - np.abs(X), 0, .002))
for by in np.linspace(1.221, .960, 6): d = np.hypot(x - .004, y - by); an = np.arctan2(y - by, x - .004); h += .0011 * np.cos(an * 6 + by * 40) * np.exp(-d / .035) * sm(d, .008, .018) * f; X = x + .004; hole = line(y - by, .0011) * sm(.011 - np.abs(X + .004), 0, .002) * f; h -= .0008 * hole
b = P[..., 2] > .05; h += .0018 * sm(.0135 - np.abs(y - 1.045 - .02 * np.abs(x)), 0, .0015) * b * sm(.12 - np.abs(x), 0, .01); h -= .0009 * line(x + .008, .0011) * b; h -= .0009 * line(np.abs(x + .008) - .095 - .25 * np.clip(y - 1.1, -.2, .2) ** 2, .0011) * b
h += .0009 * noise(P * [1, 2.2, 1], 34, 11) * .5 + .0005 * noise(P, 95, 12); A.h[w] = h[w]; A.mix(w, [.075, .068, .060], .30 * sm(noise(P, 40, 21), .1, 1.) + .25 * line(x - .015, .004) * f)
dirt = np.clip(noise(P, 26, 51) * .6 + noise(P, 75, 52) * .5, 0, 1); belly = np.exp(-((y - .985) / .07) ** 2) * f; A.mix(w, [.125, .108, .085], np.clip(.55 * dirt * (.35 + .65 * belly) + .22 * belly * np.clip(noise(P * [1, 3, 1], 60, 53) + .4, 0, 1), 0, .7)); A.mix(w, [.026, .022, .018], .55 * np.exp(-((np.abs(x) - .085) / .03) ** 2 - ((y - 1.05) / .025) ** 2) * f)
for sx, sy, sr in ((.035, 1.03, .012), (-.05, 1.10, .009), (.06, 1.16, .007), (-.02, .975, .014), (-.075, .99, .010)): A.mix(w, [.024, .021, .018], .6 * sm(-(np.hypot(x - sx, y - sy) + .004 * noise(P, 160, 60)), -sr, -sr * .55) * f)
# ---- sash, neckerchief, hat, moustache, buttons, boots
s = A.m('sash'); A.plain(s, [.105, .034, .028], .09, 5); A.h[s] = (.0006 * noise(P * [1, 5, 1], 60, 6) + .0004 * noise(P * [.5, 9, .5], 90, 7))[s]
q = A.m('kerchief'); A.plain(q, [.044, .052, .078], .08, 9); u = A.met / .0125; g = np.floor(u[..., 1:2]); d = np.hypot(((u[..., 0] + .5 * (g[..., 0] % 2)) % 1) - .5, (u[..., 1] % 1) - .5); A.mix(q, [.26, .25, .22], .62 * sm(-d, -.20, -.13)); A.h[q] = (.0005 * noise(P, 170, 13))[q]
t = A.m('hat'); A.cloth(t, [.056, .050, .044], keep=.25, big=.35, lim=(.75, 1.25)); A.nor[t] = blur(A.nor, t, 1.6 * k)[t]; A.flag[t] = 0; band = lum(L) < blur(lum(L), t, 30 * k) * .55; A.mix(t, [.030, .028, .027], .8 * blur(band.astype(float), t, 1.5 * k)); A.mix(t, [.10, .088, .070], .14 * sm(noise(P, 45, 31), 0, 1.2))
A.whiskers([.27, .235, .19])
n = A.m('buttons'); A.plain(n, [.034, .029, .023], .1, 3, False); A.rough[n] = .45
l = A.m('boots'); A.plain(l, [.040, .031, .024], .15, 4, False); A.rough[l] = (.50 + .1 * noise(P, 80, 5))[l]; dust = np.array([.20, .175, .14]); A.h[l] = (.0005 * noise(P, 150, 40) + .0006 * noise(P * [1, 1, 3], 60, 41))[l]
low = lambda a, b, s_: sm(-y, -b, -a) * np.clip(.6 + .5 * noise(P, 50, s_), 0, 1); A.mix(l, dust, .55 * sm(-y, -.10, -.0) * np.clip(.6 + .5 * noise(P, 70, 17), 0, 1)); tr = A.m('trousers'); A.mix(tr, dust, .30 * low(.06, .34, 18)); A.mix(tr, [.16, .13, .10], .28 * np.exp(-(((y - .49) / .07) ** 2)) * (P[..., 2] < .06))
A.save()
