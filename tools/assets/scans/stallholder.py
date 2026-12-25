"""The stallholder: HSR0027-Body-053 (stout, bare forearms) re-dressed for 1896: headscarf tied under the chin, crossed woollen shawl, cotton blouse with turned-up sleeves, linen apron, wool skirt to the ankle, boots.
Compare the market women in reference/street-trades. Skirt and apron are the simulated ones of our own market woman, fitted to her."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from body import *
J = dict(pelvis=(.053, .88, -.025), neck=(.062, 1.375, -.01), head=(.062, 1.455, -.035), sh_r=(.205, 1.30, .035), el_r=(.25, 1.045, .08), wr_r=(.288, .825, .153), ind_r=(.345, .785, .185), pin_r=(.30, .79, .19), mid_r=(.322, .785, .19),
         sh_l=(-.115, 1.30, -.035), el_l=(-.14, 1.045, -.155), wr_l=(-.13, .884, -.286), ind_l=(-.10, .845, -.345), pin_l=(-.115, .80, -.325), mid_l=(-.108, .825, -.335),
         hip_r=(.135, .86, -.02), kn_r=(.1, .434, -.03), an_r=(.08, .10, -.01), ba_r=(.075, .03, -.12), hip_l=(-.04, .86, -.02), kn_l=(-.11, .434, .01), an_l=(-.13, .167, .27), ba_l=(-.12, .04, .21))
b = Body('HSR0027-Body-053', J, .915, lambda C: np.ones(len(C), bool), bare=True); X = .061; rng = np.random.default_rng(5)
# ---- head: the face inside the scarf
G0 = np.array([X, 1.51, -.03])
def oval(P):
    """1 on the edge of the scarf round the face"""
    d = P - G0; a = np.degrees(np.arctan2(np.abs(d[..., 0]), -d[..., 2])); e = np.degrees(np.arctan2(d[..., 1], np.hypot(d[..., 0], d[..., 2]))); return np.hypot(a / 64, (e + 4) / np.where(e > -4, 35, 47))
HAIR = b.FC @ [.3, .6, .1] < .47                                                                        # brown hair against pale skin and shirt
def nohair(c): i = np.nonzero(c[:, 1] < 1.475)[0]; i = i[(np.abs(c[i, 0] - X) < .1) & (c[i, 1] > 1.33) & (c[i, 2] < .02)]; o = np.ones(len(c), bool); o[i] = ~HAIR[[b.S.near(p)[1] for p in c[i]]] | (c[i, 2] < -.10); return o
b.add(b.head(lambda c: (((oval(c) < 1.22) & (c[:, 1] > 1.40) & (c[:, 2] < -.01) & (np.abs(c[:, 0] - X) < np.interp(c[:, 1], [1.44, 1.50], [.074, .090]))) | ((c[:, 1] > 1.335) & (c[:, 1] < 1.43) & (np.abs(c[:, 0] - X) < .066) & (c[:, 2] < .01))) & nohair(c), lambda C: np.ones(len(C), bool), 16000, 2.4, face=lambda P: np.clip(sm(-P[:, 2], .02, .08) * .5 + .5, 0, 1), dark=.47, hair=lambda P: P[:, 1] > 1.550))
HEAD = Surf(b.pieces[-1].V, b.pieces[-1].F)
# ---- headscarf
el, az, D, R = b.globe(G0, lambda p, k: p[1] < 1.625); R = fill(R); hy = G0[1] + R * D[..., 1]; back = np.clip(D[..., 2] / np.maximum(np.cos(el)[:, None], .05), 0, 1)
cap = np.interp(hy, [1.33, 1.40, 1.46, 1.52, 1.58], [.080, .080, .092, .101, .098]) + .022 * back * sm(hy, 1.40, 1.50) + .024 * np.clip(-D[..., 2] / np.maximum(np.cos(el)[:, None], .05), 0, 1) * sm(hy, 1.50, 1.55); R = np.minimum(R, cap / np.maximum(np.cos(el)[:, None], .05)); R = np.where(el[:, None] > 0, np.minimum(R, 1 / np.sqrt((np.cos(el)[:, None] / .150) ** 2 + (np.sin(el)[:, None] / .116) ** 2)), R); R = smooth(R, 26)
R = R + .006 + .010 * back * np.exp(-((hy - 1.50) / .045) ** 2)                                                                                             # the knot of hair behind
a = az[None] - np.pi; chin = np.degrees(el)[:, None]; pull = np.arctan2(np.abs(np.sin(a)) * np.cos(el)[:, None], .55 + np.sin(el)[:, None]); f1 = fold(pull * 17 + 1.3 * np.sin(3 * a + 1) + .8 * np.sin(5 * pull), .8); f2 = fold(pull * 31 + 2 * np.sin(2 * a), .8); ease = sm(np.abs(a), .7, 1.4) * .5 + .5 * sm(-chin, -20, 40); R = R + (.0042 * f1 + .0016 * f2) * np.clip(ease, .12, 1) + .0012 * np.sin(7 * a + 5 * chin / 40)
P = G0 + D * R[..., None]; P[:, -1] = P[:, 0]; P = P.reshape(-1, 3); ao_ = np.abs((np.arctan2(P[:, 0] - X, -(P[:, 2] - G0[2])))); lowr = 1.405 - .055 * sm(ao_, .9, 1.6) - .030 * sm(ao_, 2.2, 3.1); f = np.minimum(oval(P) - 1, (P[:, 1] - lowr) * 14)
W = b.head_w(P); s_ = Piece('scarf', P, quads(*R.shape), np.stack(np.broadcast_arrays(az[None] / (2 * np.pi) * .60, el[:, None] * .11), -1).reshape(-1, 2), W, 'cotton', False, 1.1).outward(np.repeat(G0[None], len(P), 0)); b.add(lower(s_, R.shape, (2, 2), f, .003))
# ---- blouse
RT = b.torso(.90, 1.13, .36, thick=.074, avoid=HAIR & (b.V[b.F][:, :, 1].mean(1) > 1.2)); dx_ = lambda R: np.abs(b.CC[:, :1] + b.DT[..., 0] * R - X)
for _ in range(12): RT = np.where(b.DT[..., 1] > .12, np.minimum(RT, (1.392 - .50 * np.clip(dx_(RT) - .062, 0, 1) - b.CC[:, 1:2]) / np.maximum(b.DT[..., 1], .12)), RT)                # the line of the shoulders, which the hair hid
RT = smooth(RT, 8); K = b.az[None]; ar = b.arc[:, None]; y_ = b.yy[:, None]
LEV = lambda z: 1.388 + .35 * (z + .01)
gath = .0035 * fold(K * 21 + 2 * np.sin(4 * K) + 6 * ar) * (1 - sm(ar, .05, .22)) + .0018 * fold(K * 13 + 9 * ar + np.sin(3 * K), 1)
b.add(b.shell('blouse', smooth(RT, 40) + .007 + gath, 'cotton', lambda P: np.minimum(np.where(np.abs(P[:, 0] - X) < .12, LEV(P[:, 2]) - P[:, 1], .05), np.minimum(P[:, 1] - 1.022, .045 - np.maximum(P[:, 0] - J['sh_r'][0], J['sh_l'][0] - P[:, 0]))), .003))
for q, s in (('_r', 1), ('_l', -1)):
    A = b.arm(q, s, far=(.105, .10, .080, .070)); puff = lambda e, A=A: .010 - .024 * (1 - sm(e, A['ws'] - .01, A['ws'] + .08)) + .018 * np.exp(-((e - A['ws'] - .085) / .05) ** 2) + .010 * sm(e, A['we'] - .14, A['we'] - .05); ph = rng.uniform(0, 6, 4)
    fl = lambda e, th, ph=ph: .0045 * fold(th * 2.5 + 26 * e + 1.6 * np.sin(2 * th + ph[0]) + ph[1]) * sm(e, .10, .20) + .0028 * fold(th * 4 - 38 * e + 1.2 * np.sin(3 * th + ph[2]) + ph[3]) + .004 * fold(th * 9 + ph[0]) * np.exp(-((e - .09) / .05) ** 2)
    end = A['we'] + .020; b.add(b.sleeve(A, end, puff, fl, roll=.040)); b.add(b.forearm(A, end - .05, 5200, 1.5, junk=(lambda C: (C[:, 1] > C[:, 0] * 1.05)) if q == '_r' else (lambda C: np.abs(C[:, 0] - C[:, 2]) < .13 * C.max(1) + .02), name='hand'))
# ---- shawl, crossed in front and tucked into the apron
ys = b.CC[:, 1:2] + b.DT[..., 1] * RT; xs = b.CC[:, :1] + b.DT[..., 0] * RT - X; across = np.where(np.cos(K) < 0, 1, 0); g_ = ys + .9 * np.abs(xs); pl = .0045 * fold(g_ * 60 + 1.2 * np.sin(5 * K) + 1.5 * np.sin(22 * xs), .75) * across + .0045 * fold(xs * 50 + 5 * ys + 1.5 * np.sin(18 * ys), .8) * (1 - across) + .0016 * np.sin(xs * 90 + ys * 70)
def shawl(P):
    dx = np.abs(P[:, 0] - X); y = P[:, 1]; front = P[:, 2] < J['neck'][2] + .02; inn = dx - .078 * np.clip((y - 1.17) / .20, 0, 1.3) ** .85 + .0; out = .035 + .19 * np.clip((y - .985) / .27, 0, 2) - dx; fr = np.minimum(np.where(y > 1.17, inn, .05), np.minimum(out, y - 1.032)); bk = np.minimum((y - (1.02 + .75 * dx)) * .8, np.where(dx < .10, 1.392 - y, .05)); side = .170 - dx + .006 * np.sin(P[:, 2] * 40); return np.minimum(np.where(front, fr, bk), side)
b.add(b.shell('shawl', smooth(RT, 60) + .019 + pl, 'wool', shawl, .006))
# ---- skirt and apron
RW = smooth(RT, 90)
def fit(off, tight):
    def go(P):
        d = P[:, [0, 2]] - np.array(b.c); r = np.linalg.norm(d, axis=1); T = b.ring(P, RW) + off; i = P[:, 1] > .98; med = np.median(r[i]) if i.any() else 0; w = sm(P[:, 1], .90, 1.0); n = (1 - w) * (T + np.logaddexp(0, (r - T) / .012) * .012 - .008) + w * (T + tight * np.clip(r - med, -.02, .02)); n = np.where(P[:, 1] < .82, r + (n - r) * sm(P[:, 1], .60, .82), n); return np.c_[b.c[0] + d[:, 0] / r * n, P[:, 1], b.c[1] + d[:, 1] / r * n]
    return go
b.add(b.ours('near-marketwoman', 'cloth_wool', 22, fit(.013, .2), 'skirt', 'wool', scale=.55)); b.add(b.ours('near-marketwoman', 'cloth_cotton', 20, fit(.026, .2), 'apron', 'cotton', scale=.62))
# ---- small things
al = [(p.V, p.F) for p in b.pieces if p.name in ('head', 'blouse', 'shawl')]; o = np.cumsum([0] + [len(a) for a, _ in al]); ALL = Surf(np.concatenate([a for a, _ in al]), np.concatenate([q + k for (_, q), k in zip(al, o)]))
(v, f, u), h = kerchief(ALL, (X, G0[2]), LEV, tails=.085, seed=8, knot=P[np.argmin(np.abs(P[:, 0] - X) * 3 + np.abs(oval(P) - 1.12) * .3 + (P[:, 2] > -.06) + (P[:, 1] > 1.45))] + [0, -.004, -.006]); b.add(Piece('scarfends', v, f, u, b.head_w(v), 'cotton', False, 1.1)).hi = h[:2]
for v, f, u, W, C, _ in boots(b.pose, 'near-marketwoman', grow=1.): b.add(Piece('boots', v, f, u * .256, W, 'leather', False, .5))
b.finish('stallholder')
