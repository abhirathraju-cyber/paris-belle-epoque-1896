"""The older woman: HSR0112-Body-044 re-dressed for 1896: grey hair pinned up in a knot, dark bodice with a high collar and full sleeves, knitted shawl pinned at the throat, working apron, wool skirt, boots.
After the stallkeeper of reference/street-trades/1895-marchande-au-sacre-coeur. The left hand held a measuring rod: join.py gives her the right one, mirrored."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from body import *
from hairline import above
J = dict(pelvis=(.092, .885, -.13), neck=(.10, 1.375, -.155), head=(.105, 1.455, -.18), sh_r=(.248, 1.30, -.15), el_r=(.292, 1.07, -.15), wr_r=(.288, .80, -.208), ind_r=(.283, .735, -.245), pin_r=(.29, .735, -.185), mid_r=(.289, .73, -.217),
         sh_l=(-.068, 1.30, -.075), el_l=(-.105, 1.07, -.03), wr_l=(-.150, .828, .033), ind_l=(-.158, .755, .005), pin_l=(-.166, .755, .065), mid_l=(-.163, .75, .038),
         hip_r=(.175, .86, -.10), kn_r=(.17, .46, -.02), an_r=(.16, .13, .11), ba_r=(.17, .03, .0), hip_l=(.01, .86, -.14), kn_l=(-.01, .45, -.16), an_l=(-.01, .09, -.14), ba_l=(-.02, .03, -.26))
N_ = 'grandmother'; b = Body('HSR0112-Body-044', J, .915); J = b.J; X = .107; rng = np.random.default_rng(6); G0 = np.array([X, 1.565, -.165])
# ---- head without the cropped hair
b.add(b.head(lambda c: (c[:, 1] > 1.365) & (np.abs(c[:, 0] - X) < .105) & (above(N_, c) < .016) & ((c[:, 1] > 1.41) | (np.hypot(c[:, 0] - .102, c[:, 2] + .165) < .082)), lambda C: C[:, 0] > -1, 17000, 2.4, face=lambda P: np.clip(sm(-P[:, 2], .17, .23) * .40 + .35, 0, 1), hair=lambda P: P[:, 1] > 1.562, dark=.50))
q = b.pieces[-1]; d = q.V - G0; rho = np.hypot(d[:, 0] / .080, d[:, 2] / np.interp(q.V[:, 1], [1.555, 1.60, 1.62], [.129, .121, .112])); t = sm(q.V[:, 1], 1.558, 1.572) * sm(-q.V[:, 2], .19, .21) * np.clip(1 - 1 / np.maximum(rho, 1), 0, .4); q.V[:, [0, 2]] -= d[:, [0, 2]] * t[:, None]      # the cut fringe pressed on to the brow
HEAD = Surf(q.V, q.F)
# ---- hair: up from the brow and the nape to a knot on the crown
el, az, D, R = b.globe(G0, None, rows=140, lo=-74, hi=89.5); R = np.where(R > .15, np.nan, R); R = smooth(np.minimum(fill(R), 1 / np.sqrt((D[..., 0] / .087) ** 2 + (D[..., 2] / np.where(D[..., 2] > 0, .104, .124)) ** 2 + (D[..., 1] / np.where(D[..., 1] > 0, .110, .150)) ** 2)), 30); Rh = cast(HEAD, np.repeat(G0[None], len(el), 0), D, .2)[0]; Rh = smooth(fill(Rh), 3); P = G0 + D * Rh[..., None]; up = above(N_, P); k = sm(up, -.002, .030)
a = az[None] - np.pi; e_ = el[:, None]; puff = .001 + .006 * np.exp(-(a / .9) ** 2) * sm(e_, .1, .5) + .003 * sm(np.abs(a), 1.1, 1.7); lock = .0016 * fold(a * 9 + .8 * np.sin(3 * a) + .6 * e_, .7) + .0010 * fold(a * 17 + 1.1 * np.sin(2 * a + 1), .8); RR = smooth((Rh + .0018) * (1 - k) + k * (np.maximum(R, Rh) + puff), 5) + lock * k * (1 - sm(e_, 1.2, 1.5))
P = G0 + D * RR[..., None]; P[:, -1] = P[:, 0]; P = P.reshape(-1, 3); s_ = Piece('hair', P, quads(*RR.shape), np.stack(np.broadcast_arrays(az[None] / (2 * np.pi) * .62, e_ * .115), -1).reshape(-1, 2), b.head_w(P), 'hair', False, 1.5).outward(np.repeat(G0[None], len(P), 0)); b.add(lower(s_, RR.shape, (2, 2), above(N_, P) + .009))
t, c = np.meshgrid(np.linspace(.02, np.pi * .80, 40), np.linspace(0, 2 * np.pi, 73), indexing='ij'); top = G0 + [0, RR[-1].mean() + .002, .030]; r = 1 + .085 * fold(c * 1.5 + 5.5 * t, .55) + .03 * np.sin(2 * c + 1); P = top + np.stack([np.sin(t) * np.sin(c) * .043, np.cos(t) * .031, np.sin(t) * np.cos(c) * .046], -1) * r[..., None]; P[:, -1] = P[:, 0]; P = P.reshape(-1, 3); W = W0(len(P)); put(W, 'head', 1.)
s_ = Piece('bun', P, quads(*t.shape), np.stack([c * .030, t * .034], -1).reshape(-1, 2), W, 'hair', False, 1.3).outward(np.repeat(top[None], len(P), 0)); b.add(lower(s_, t.shape, (1, 2)))
# ---- bodice, over stays
RT = b.torso(.90, 1.13, .36, thick=.066); K = b.az[None]; ar = b.arc[:, None]; y_ = b.yy[:, None]; w_ = np.interp(y_, [.90, .97, 1.03, 1.10, 1.17, 1.25], [.190, .172, .152, .160, .180, .30]); d_ = np.interp(y_, [.90, .97, 1.03, 1.10, 1.17, 1.25], [.160, .142, .126, .140, .158, .30]); RT = np.minimum(RT, np.where(ar < .33, 1 / np.sqrt((np.sin(K) / w_) ** 2 + (np.cos(K) / d_) ** 2), 9.)); RT = smooth(RT, 60)
LEV = lambda z: 1.392 + .42 * (z + .155); gath = .0022 * fold(K * 17 + 2 * np.sin(3 * K) + 5 * ar, 1.) * (1 - sm(ar, .05, .25))
b.add(b.shell('bodice', RT + .006 + gath, 'wool', lambda P: np.minimum(np.where(np.hypot(P[:, 0] - .10, P[:, 2] + .16) < .15, LEV(P[:, 2]) - P[:, 1], .05), np.minimum(P[:, 1] - 1.022, .045 - np.maximum(P[:, 0] - J['sh_r'][0], J['sh_l'][0] - P[:, 0]))), .003))
for q, s in (('_r', 1), ('_l', -1)):
    A = b.arm(q, s, far=(.105, .105, .09, .08)); ph = rng.uniform(0, 6, 4); ws, we, wh = A['ws'], A['we'], A['wh']
    ease = lambda e: .006 - .013 * (1 - sm(e, ws - .03, ws + .04)) + .014 * np.exp(-((e - ws - .075) / .07) ** 2) + .006 * sm(e, we - .10, we) - .010 * sm(e, wh - .10, wh - .04)
    fl = lambda e, th, ph=ph: .0045 * fold(th * 2.5 + 20 * e + 1.6 * np.sin(2 * th + ph[0]) + ph[1]) * sm(e, .10, .2) * (1 - .5 * sm(e, we, wh)) + .0045 * fold(e * 42 + 1.4 * np.sin(th + ph[2]), .8) * np.exp(-((e - we) / .06) ** 2) + .004 * fold(th * 9 + ph[0]) * np.exp(-((e - ws - .02) / .05) ** 2)
    b.add(b.sleeve(A, wh + .002, ease, fl, roll=.032, kind='wool'))
    if q == '_r': b.add(b.forearm(A, wh - .014, 4600, 1.7))
# collar: a band round the neck
C = np.linspace(LEV(-.16) - .012, LEV(-.16) + .034, 14)[:, None] * [0, 1, 0] + [.103, 0, -.163]; aa = np.linspace(0, 2 * np.pi, 97); Dn = np.stack([np.sin(aa), 0 * aa, np.cos(aa)], 1); Rn = cast(b.S, C, np.repeat(Dn[None], 14, 0), .10, lambda p, k: b.SKIN[k])[0]; Rn = np.clip(smooth(fill(Rn), 40), .050, .072); P = C[:, None] + Dn * (Rn + .0045)[..., None]; P[..., 1] += .42 * (P[..., 2] + .163); P[:, -1] = P[:, 0]; P = P.reshape(-1, 3); p = Piece('collar', P, quads(14, 97), np.stack(np.broadcast_arrays(aa[None] * .06, np.linspace(0, .046, 14)[:, None]), -1).reshape(-1, 2), b.head_w(P), 'wool', False, 1.).outward(np.repeat(C, 97, 0)); b.add(lower(p, (14, 97), (1, 2), np.full(len(P), 1.), .003))
# ---- shawl: a knitted three-cornered one, its ends pinned under the collar and hanging apart
RS = np.maximum(smooth(b.torso(.90, 1.13, .36, whole=True, reach=.30, avoid=(b.V[b.F].mean(1)[:, 1] > 1.42)), 30) + .020 * sm(np.abs(np.sin(K)), .6, .95), smooth(RT, 60) + .010)
sl = [(p.V, p.F) for p in b.pieces if p.name.startswith('sleeve')]; o = np.cumsum([0] + [len(v) for v, _ in sl]); Q = cast(Surf(np.concatenate([v for v, _ in sl]), np.concatenate([f + k for (_, f), k in zip(sl, o)])), b.CC, b.DT, .36, lambda p, k: p[1] > 1.12)[0]; Q = np.where(np.isnan(Q), 0, Q); Q = np.maximum.reduce([np.roll(np.pad(Q, ((3, 3), (0, 0)), mode='edge'), (i, j), (0, 1))[3:-3] for i in (-3, 0, 3) for j in (-3, 0, 3)])      # clear of the sleeves
for _ in range(6): RS = np.maximum(smooth(RS, 10), Q + .004)
ys = b.CC[:, 1:2] + b.DT[..., 1] * RS; xs = b.CC[:, :1] + b.DT[..., 0] * RS - .10; pl = .0050 * fold((ys + .8 * np.abs(xs)) * 44 + 1.2 * np.sin(5 * K), .8) + .0015 * np.sin(xs * 90 + ys * 70)
def shawl(P):
    dx = np.abs(P[:, 0] - .10); y = P[:, 1]; front = P[:, 2] < -.14; inn = dx - .004 - .34 * np.clip(1.335 - y, 0, 1) - .9 * np.clip(y - 1.352, 0, 1); lowf = y - (1.075 + .55 * np.abs(dx - .085) - .010 * np.sin(dx * 60)); bk = np.minimum((y - (1.0 + .72 * dx)) * .8, np.where(np.hypot(dx, P[:, 2] + .16) < .10, 1.395 + .3 * (P[:, 2] + .155) - y, .05)); t = sm(P[:, 2], -.19, -.09); low = lowf * (1 - t) + (y - (1.0 + .72 * dx)) * .8 * t; return np.minimum(low, np.where(front, inn, bk))
b.add(b.shell('shawl', smooth(RS, 12) + .010 + pl, 'wool', shawl, .006))
# ---- skirt and apron
RW = smooth(RT, 60)
def fit(off, tight):
    def go(P):
        d = P[:, [0, 2]] - np.array(b.c); r = np.linalg.norm(d, axis=1); T = b.ring(P, RW) + off; i = P[:, 1] > .98; med = np.median(r[i]) if i.any() else 0; w = sm(P[:, 1], .90, 1.0); n = (1 - w) * (T + np.logaddexp(0, (r - T) / .012) * .012 - .008) + w * (T + tight * np.clip(r - med, -.02, .02)); n = np.where(P[:, 1] < .82, r + (n - r) * sm(P[:, 1], .60, .82), n); return np.c_[b.c[0] + d[:, 0] / r * n, P[:, 1], b.c[1] + d[:, 1] / r * n]
    return go
b.add(b.ours('near-marketwoman', 'cloth_wool', 22, fit(.012, .2), 'skirt', 'wool', scale=.55)); b.add(b.ours('near-marketwoman', 'cloth_cotton', 20, fit(.024, .2), 'apron', 'cotton', scale=.62))
bv = next(p for p in b.pieces if p.name == 'bodice'); v, f, u = join_sheets(buttons(Surf(bv.V, bv.F), [(.10, y) for y in np.arange(1.32, 1.06, -.036)], r=.0055)); b.add(Piece('buttons', v, f, u, b.torso_w(v), 'horn', False, 1.2))
for v, f, u, W, C, _ in boots(b.pose, 'near-marketwoman', grow=1.): b.add(Piece('boots', v, f, u * .256, W, 'leather', False, .5))
b.finish(N_)
