"""The old man: HSR0161-Body-006 (his head, turned aside in the scan, set straight) re-dressed for 1896: long cotton blouse over wool trousers, neckerchief, peaked cap, boots, grey moustache.
The blouse of the carters and market porters: reference/street-trades (tondeurs de chiens, marchand de fouets)."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from body import *
J = dict(pelvis=(-.03, .92, -.045), neck=(-.035, 1.47, -.06), head=(-.06, 1.56, -.09), sh_r=(.155, 1.39, -.03), el_r=(.225, 1.115, -.03), wr_r=(.235, .885, -.115), ind_r=(.238, .79, -.155), pin_r=(.215, .79, -.105), mid_r=(.23, .785, -.13),
         sh_l=(-.205, 1.39, .02), el_l=(-.285, 1.115, .03), wr_l=(-.295, .845, -.01), ind_l=(-.30, .755, -.045), pin_l=(-.275, .755, .015), mid_l=(-.292, .745, -.015),
         hip_r=(.06, .89, -.03), kn_r=(.09, .49, .06), an_r=(.075, .15, .20), ba_r=(.09, .04, .08), hip_l=(-.13, .89, -.05), kn_l=(-.135, .48, -.05), an_l=(-.125, .10, .0), ba_l=(-.13, .03, -.14))
b = Body('HSR0161-Body-006', J, .96, lambda C: (C[:, 0] > C[:, 2] * 1.3) & (C[:, 0] > .11)); J = b.J; X = -.083; rng = np.random.default_rng(8)
BAND = lambda z: 1.628 - .22 * z                                                      # the lower edge of the cap
C0 = np.array([X, 0, -.103]); rho = lambda c: np.hypot((c[:, 0] - C0[0]) / .100, (c[:, 2] - C0[2]) / .108)
FL = b.FC @ [.3, .6, .1] < .62
def warm(c, g):
    """of the faces g, those that are skin: the hood and the brim touch it and are grey; the middle of the face is taken as it is"""
    core = (c[:, 2] < -.150) & (np.abs(c[:, 0] - X) < .060) & (c[:, 1] > 1.545) & (c[:, 1] < 1.690); side = (c[:, 0] < X - .030) & (c[:, 1] < 1.612 + .10 * (c[:, 2] + .06)) | (c[:, 1] > BAND(c[:, 2]) - .010); i = np.nonzero(g & ~core & side)[0]; C = b.FC[np.array([b.S.near(p)[1] for p in c[i]])]; ok = spread(b.F0[i], C[:, 0] > 1.15 * C[:, 2] + .002, len(b.V0), 4); g = g.copy(); g[i] = ok; return g
b.add(b.head(lambda c: warm(c, (c[:, 1] > 1.604 + .52 * (c[:, 2] + .013)) & (c[:, 1] > 1.485) & (c[:, 1] < BAND(c[:, 2]) + .006) & (np.where(c[:, 1] > 1.55, rho(c), rho(c) * .92) < np.where((c[:, 2] < -.17) & (c[:, 1] < 1.652), 1.6, np.where(c[:, 2] < -.15, 1.22, 1.05))) & (np.abs(c[:, 0] - X) < .105) & ((c[:, 1] < BAND(c[:, 2]) - .014) | (c[:, 2] < -.150) | (rho(c) < .97))), lambda C: C @ [.3, .6, .1] < .62, 17000, 2.4, face=lambda P: np.clip(sm(-P[:, 2], .10, .15) * .40 + .35, 0, 1)))
HEAD = Surf(b.pieces[-1].V, b.pieces[-1].F)
t = np.linspace(0, 1, 18)[:, None]; C = (1 - t) * [-.042, 1.435, -.065] + t * [-.079, 1.640, -.080]; aa = np.linspace(0, 2 * np.pi, 73); Dn = np.stack([np.sin(aa) * .061, 0 * aa, np.cos(aa) * .064], 1); P = C[:, None] + Dn[None] * (1 + .12 * (1 - t[..., None])); P[:, -1] = P[:, 0]; P = P.reshape(-1, 3); b.add(Piece('neck', P, quads(18, 73), np.stack(np.broadcast_arrays(aa[None] * .062, t * .15), -1).reshape(-1, 2), b.head_w(P), 'skin', False, 1.).outward(np.repeat(C, 73, 0)))      # hidden by his hood in the scan
# ---- blouse: from the neck to half way down the thigh
c1 = b.V[b.F].mean(1); hood = (c1[:, 1] > 1.36) & (c1[:, 2] > .035) | (c1[:, 1] > 1.44); RT = b.torso(.60, 1.20, .38, thick=.082, avoid=hood, reach=.36)
dx_ = lambda R: np.abs(b.CC[:, :1] + b.DT[..., 0] * R + .035)
for _ in range(14): RT = np.where(b.DT[..., 1] > .12, np.minimum(RT, (1.482 + .5 * np.clip(b.CC[:, 2:] + b.DT[..., 2] * RT + .03, 0, .06) - .42 * np.clip(dx_(RT) - .066, 0, 1) - b.CC[:, 1:2]) / np.maximum(b.DT[..., 1], .12)), RT)
up_ = (b.DT[..., 1] > .12) & (b.DT[..., 2] > -.15); lim = np.minimum(.112 / np.maximum(np.abs(b.DT[..., 2]), 1e-3), .180 / np.maximum(np.abs(b.DT[..., 0]), 1e-3))
for _ in range(14): RT = np.where(up_, np.maximum(RT, np.minimum(lim, (1.472 + .5 * np.clip(b.CC[:, 2:] + b.DT[..., 2] * RT + .03, 0, .06) - .58 * np.clip(dx_(RT) - .066, 0, 1) - b.CC[:, 1:2]) / np.maximum(b.DT[..., 1], .12))), RT)      # a yoke where the hood hid the shoulders
K = b.az[None]; ar = b.arc[:, None]; y_ = b.yy[:, None]; i0 = np.argmin(np.abs(b.yy - 1.08)); low = sm(-y_, -1.10, -1.0); wide = smooth(np.broadcast_to(RT[i0:i0 + 1], RT.shape).copy(), 80) + .075 * np.clip(1.08 - y_, 0, 1); RB = RT * (1 - low) + low * np.maximum(wide, smooth(RT, 60) * .93); RB = smooth(RB, 55) + .018 * sm(np.abs(np.sin(K)), .6, .95) * sm(y_, .95, 1.12)
drape = .0075 * fold(K * 7 + 1.4 * np.sin(2 * K + 1) + 1.5 * (y_ - .9), 1.2) * (1 - sm(y_, .70, 1.12)) + .0035 * fold(K * 15 + 2 * np.sin(3 * K) + 5 * y_, 1.) * (1 - sm(ar, .2, .6)) + .0030 * fold(y_ * 34 + 2.2 * np.sin(2 * K + .5) + 1.2 * np.sin(5 * K), .9) * np.exp(-((y_ - 1.02) / .10) ** 2) + .0030 * fold(K * 26 + 2 * np.sin(4 * K), .9) * sm(ar, .70, .80)
LEV = lambda z: 1.482 + .40 * (z + .06); hem = lambda P: .665 + .010 * np.sin(5 * P[:, 0] * 6)
bl = b.shell('blouse', RB + .006 + drape, 'cotton', lambda P: np.minimum(np.where(np.abs(P[:, 0] + .035) < .11, LEV(P[:, 2]) + .012 + .6 * np.clip(np.abs(P[:, 0] + .035) - .045, 0, .06) - P[:, 1], .05), np.minimum(P[:, 1] - hem(P), np.where(P[:, 1] > 1.12, np.minimum(.100 - (P[:, 0] - J['sh_r'][0]), .110 - (J['sh_l'][0] - P[:, 0])), .05))), .004); bl.W = .5 * b.hem_w(bl.V, bl.W, .90, .66) + .5 * bl.W; b.add(bl)
for q, s in (('_r', 1), ('_l', -1)):
    A = b.arm(q, s, far=(.115, .11, .10, .085)); ph = rng.uniform(0, 6, 4); end = A['wh'] + .004
    ease = lambda e, A=A: .004 - .022 * (1 - sm(e, A['ws'] - .07, A['ws'] - .01)) - .010 * sm(e, A['wh'] - .05, A['wh'] - .035)
    fl = lambda e, th, ph=ph, A=A: .0040 * fold(th * 2 + 22 * e + 1.8 * np.sin(2 * th + ph[0]) + ph[1]) * sm(e, .08, .2) + .0050 * fold(e * 40 + 1.5 * np.sin(th + ph[2]) + .8 * np.sin(3 * th), .8) * np.exp(-((e - A['we']) / .07) ** 2) + .0040 * fold(th * 8 + ph[0]) * np.exp(-((e - A['wh'] + .075) / .035) ** 2)
    sl = b.set_in(b.sleeve(A, end, ease, fl), bl, s, q); ax = unit(J['el' + q] - J['sh' + q]); k = 1 - sm((sl.V - J['sh' + q]) @ ax, .06, .17); SB = Surf(bl.V, bl.F)          # the head of the sleeve moves with the blouse it is sewn to: with the arm drawn back a dark gap opened there
    for i in np.nonzero(k > 0)[0]: sl.W[i] = sl.W[i] * (1 - k[i]) + bl.W[bl.F[SB.near(sl.V[i])[1]]].mean(0) * k[i]
    out = (sl.V - J['sh' + q]) @ ax; c_ = np.array([J['sh' + q][0] - s * .13, J['sh' + q][1] - .10, J['sh' + q][2]]); sl.V = sl.V + unit(c_ - sl.V) * (.028 * (1 - sm(out, -.045, .035)))[:, None]          # its open end stays well inside
    b.add(sl); q == '_r' and b.add(b.forearm(A, A['wh'] - .012, 4400, 1.6)); b.add(b.leg(q, s, end=.045, low=.145, folds=lambda w, th, wk, wa: -.022 * (1 - sm(w, .10, .36))))
# ---- cap, moustache, neckerchief, buttons, boots
cr, pk = b.cap((X, 1.6505, -.103), (.0895, .1090), .024); b.add(cr); b.add(pk)
(v, f, u), h = moustache(HEAD, np.array([X, 1.592, -.215]), half=.036, drop=.010); W = W0(len(v)); put(W, 'head', 1.); b.add(Piece('moustache', v, f, u, W, 'hair', False, 2.2)).hi = h[:2]
al = [(p.V, p.F) for p in b.pieces if p.name == 'neck']; o = np.cumsum([0] + [len(a) for a, _ in al]); ALL = Surf(np.concatenate([a for a, _ in al]), np.concatenate([q + k for (_, q), k in zip(al, o)]))
(v, f, u), h = kerchief(ALL, (-.045, -.075), LEV, tails=.075, seed=11, lift=.004, th=(.013, .028)); b.add(Piece('kerchief', v, f, u, b.torso_w(v), 'cotton', False, 1.2)).hi = h[:2]
bv = next(p for p in b.pieces if p.name == 'blouse'); v, f, u = join_sheets(buttons(Surf(bv.V, bv.F), [(-.034, y) for y in (1.385, 1.325, 1.265)], r=.0065)); b.add(Piece('buttons', v, f, u, b.torso_w(v), 'horn', False, 1.2))
for v, f, u, W, C, _ in boots(b.pose, grow=1.05): b.add(Piece('boots', v, f, u * .256, W, 'leather', False, .8, tone=C[:, 0]))
b.finish('oldman')
