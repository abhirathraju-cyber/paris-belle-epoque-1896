"""Wraps the MakeHuman base mesh on a scanned head: python scanfit.py <head of the bank>  ->  artifacts/people/raw/scanfit-<head>.npz
Landmarks are pixels of the .2 mm pictures that scanviews() draws, the same place on the scan and on our mesh. First a thin-plate warp of the whole mesh through them
(eye helpers and all), then the skin is drawn to the scan while an elastic sheet, softer at every round, keeps the quads even. Hair, the inside of the mouth, nostrils and lids follow without being drawn."""
import sys, os
import numpy as np
from scipy import sparse
from scipy.sparse.linalg import spsolve
from scipy.spatial import cKDTree
import mh, person, sculpt, scanned as sc
from mh import BI
OUT = mh.ROOT + '/artifacts/people/raw/'

# scan x y, ours x y, weight
CUSTOMER = dict(scan='HSR0040-Body-023', fine='HSR0040-Body-023-LOD0', size=.972, iris=dict(r=(420, 524), l=(752, 522)), eye=.0118, macro=(1, 45, .55, .66),
  front=[(362, 541, 385, 514), (377, 524, 400, 504), (397, 512, 420, 499), (420, 508, 440, 496), (442, 510, 460, 498), (464, 519, 480, 505), (486, 533, 495, 513), (513, 543, 520, 521), (482, 550, 490, 526), (458, 556, 470, 531), (422, 560, 440, 533), (400, 558, 420, 531), (380, 552, 400, 526),
         (430, 498, 440, 480), (385, 511, 400, 486), (480, 506, 480, 486),
         (668, 541, 681, 520), (695, 535, 704, 518), (712, 520, 720, 503), (733, 510, 740, 498), (755, 507, 760, 495), (778, 510, 780, 499), (800, 522, 800, 503), (817, 539, 815, 513), (716, 545, 720, 528), (736, 552, 740, 532), (757, 557, 760, 533), (778, 556, 780, 531), (799, 549, 800, 527),
         (750, 498, 760, 480), (700, 502, 720, 486), (800, 512, 800, 486),
         (488, 722, 514, 705), (678, 727, 688, 705), (510, 768, 520, 738), (662, 770, 688, 735), (583, 772, 602, 765), (585, 697, 604, 692), (583, 505, 600, 512), (583, 605, 600, 600),
         (445, 921, 481, 865), (725, 927, 719, 865), (578, 911, 600, 861), (508, 911, 540, 858), (645, 916, 660, 858), (577, 888, 600, 824), (535, 886, 560, 822), (622, 887, 640, 822), (578, 951, 600, 902), (520, 947, 545, 895), (640, 945, 655, 895), (585, 1012, 600, 930), (590, 1070, 600, 965), (590, 1135, 600, 1030)],
  right=[(622, 507, 585, 482), (547, 605, 527, 580), (725, 833, 625, 713), (690, 665, 630, 622), (680, 555, 632, 522), (748, 805, 658, 708), (585, 700, 545, 640)],
  left=[(520, 522, 615, 482), (581, 610, 673, 580), (428, 835, 575, 713), (470, 660, 570, 622), (482, 585, 568, 522), (400, 800, 542, 708), (545, 715, 655, 640)],
  brow=dict(l=[(505, 478), (460, 460), (400, 445), (340, 455), (290, 480)], r=[(655, 458), (700, 455), (760, 445), (820, 437), (880, 455)]))
CUSTOMER['hand'] = dict(scan='HSR0040-Body-086', centre=(-.1688, .8365, -.1264), yaws=(-.75, .25, 1.6, -2.5),          # a left hand hanging at rest, .222 mm a pixel: (picture, x, y)
  back={'index': [(0, 215, 400), (0, 215, 620)], 'middle': [(0, 325, 435), (0, 325, 680)], 'ring': [(0, 430, 440), (0, 430, 650)], 'pinky': [(0, 530, 430), (0, 530, 640)], 'thumb': [(1, 225, 320), (1, 190, 470)]},
  tip=dict(thumb=(1, 170, 622), index=(1, 226, 712), middle=(1, 264, 750), ring=(2, 352, 712), pinky=(2, 329, 680)), wrist=(0, 500, 60))
def marks(front, right, left, brow_l, brow_r, **k):
    """another scan: the same places, in the order of CUSTOMER's lists"""
    c = lambda q, u: [a + b[2:] for a, b in zip(u, CUSTOMER[q], strict=bool(u))]; return dict(front=c('front', front), right=c('right', right), left=c('left', left), brow=dict(l=brow_l, r=brow_r), eye=k.pop('eye', .0118), macro=k.pop('macro', CUSTOMER['macro']), **k)


MAN2 = marks([(384, 360), (399, 347), (418, 336), (440, 333), (460, 335), (478, 343), (493, 350), (510, 360), (490, 361), (462, 364), (430, 370), (410, 369), (394, 365), (440, 322), (400, 335), (480, 321),
              (664, 357), (690, 343), (703, 334), (720, 330), (738, 328), (757, 331), (775, 338), (795, 349), (700, 358), (718, 362), (740, 364), (760, 363), (780, 357), (735, 314), (695, 314), (775, 322),
              (490, 512), (692, 512), (516, 550), (660, 550), (592, 558), (592, 484), (592, 335), (592, 420),
              (462, 684), (748, 675), (598, 657), (530, 659), (660, 655), (598, 632), (560, 628), (635, 628), (600, 700), (540, 698), (660, 696), (605, 745), (605, 820), (605, 895)],
             [(725, 375), (639, 490), (795, 723), (785, 505), (800, 395), (848, 680), (690, 640)], [(445, 357), (535, 450), (372, 687), (400, 490), (398, 385), (332, 650), (490, 610)],
             [(500, 285), (460, 280), (400, 275), (350, 290), (315, 315)], [(665, 278), (715, 270), (770, 262), (820, 270), (860, 295)], scan='HSR0023-Body-017', fine='HSR0023-Body-017-LOD0', size=1.02, iris=dict(r=(440, 350), l=(738, 346)))
# women: ears lie under the hair, so those of the plain head stay (ears=False). above: where a fringe begins, in rows of the skin picture
BODY_W = (0, 40, .45, .50)
WOMAN1 = marks([(420, 443), (433, 428), (450, 418), (470, 411), (492, 411), (512, 417), (532, 431), (558, 446), (533, 450), (510, 455), (482, 458), (455, 455), (433, 449), (485, 384), (430, 397), (540, 404),
                (721, 449), (745, 433), (765, 421), (785, 414), (805, 414), (825, 420), (843, 432), (856, 446), (745, 455), (768, 462), (795, 467), (820, 466), (843, 459), (795, 399), (740, 412), (850, 420),
                (560, 622), (724, 625), (580, 657), (703, 658), (643, 665), (641, 585), (648, 420), (642, 500),
                (492, 784), (768, 793), (637, 784), (565, 779), (705, 785), (637, 747), (605, 743), (668, 745), (635, 833), (580, 823), (690, 825), (632, 865), (635, 940), (635, 1000)], [], [],
               [(570, 345), (530, 344), (490, 345), (450, 350), (415, 360)], [(725, 352), (765, 348), (805, 347), (845, 355), (880, 370)], scan='HSR0027-Body-053', fine='HSR0027-Body-053-LOD0', size=.975, iris=dict(r=(480, 432), l=(797, 440)), macro=BODY_W, ears=False, above=1712)
WOMAN2 = marks([(403, 365), (412, 350), (430, 343), (452, 338), (475, 336), (497, 343), (515, 357), (532, 380), (515, 380), (495, 385), (470, 388), (440, 383), (415, 372), (455, 328), (410, 345), (500, 336),
                (700, 362), (710, 350), (725, 333), (745, 323), (770, 318), (795, 322), (815, 333), (824, 349), (715, 366), (740, 370), (765, 369), (790, 364), (812, 357), (768, 310), (725, 326), (815, 324),
                (543, 540), (700, 540), (558, 570), (687, 567), (617, 573), (613, 505), (605, 345), (610, 430),
                (522, 683), (738, 682), (617, 674), (570, 670), (675, 673), (620, 635), (588, 630), (652, 630), (622, 728), (565, 720), (680, 722), (622, 745), (625, 810), (625, 885)], [], [],
               [(535, 275), (495, 262), (450, 257), (405, 268), (370, 285)], [(672, 262), (715, 247), (760, 235), (805, 228), (850, 243)], scan='HSR0028-Body-058', fine='HSR0028-Body-058-LOD0', size=1.05, iris=dict(r=(473, 357), l=(757, 340)), macro=BODY_W, ears=False, above=1632)
FIGURES = {'m1': CUSTOMER, 'm2': MAN2, 'w1': WOMAN1, 'w2': WOMAN2}          # heads of the bank; near.py mixes them, so that no figure is a likeness
from heads_more import more; FIGURES.update(more(marks))          # w3 w4 m3 m4: landmarks and repairs in heads_more.py


def scanviews(s):
    top = s.V[s.V[:, 1] > s.V[:, 1].max() - .25]; c = np.median(top, 0); f = [c[0], s.V[:, 1].max() - .16, c[2]]
    return {'front': sc.view(s, 0, 0, f, .12, 1200)[1], 'right': sc.view(s, 1.57, 0, f, .13, 1200)[1], 'left': sc.view(s, -1.57, 0, f, .13, 1200)[1]}


class Ours:
    def __init__(o, X):
        hw = mh.weights()[:, [BI[b] for b in ('head', 'neck_01', 'lid_l', 'lid_r')]].sum(1); m = mh.bodypart(X, 'body', lambda i: hw[i] > .3); o.m = m; o.V, o.F, o.N, o.uv = m.V, m.F, m.normals(), m.uv[m.F]; o.tex = np.zeros((4, 4, 3), np.uint8)
    def colour(o, uv): return sc.Scan.colour(o, uv)


def ourviews(o, X):
    C = person.CENTRES(X); f = (C['l'] + C['r']) / 2; return {n: sc.view(o, y, 0, [0, f[1] - .02, 0 if n == 'front' else f[2] + .08], h, 1200)[1] for n, y, h in (('front', 0, .12), ('right', 1.57, .13), ('left', -1.57, .13))}


def pick(P, x, y, axis, sign, r=4):
    """the frontmost of the points seen round a pixel; its place in the picture is kept"""
    w = P[max(0, y - r):y + r + 1, max(0, x - r):x + r + 1].reshape(-1, 3); w = w[np.isfinite(w[:, 0])]
    while not len(w): r += 3; w = P[max(0, y - r):y + r + 1, max(0, x - r):x + r + 1].reshape(-1, 3); w = w[np.isfinite(w[:, 0])]
    k = w[:, axis] * sign; near = w[k <= np.percentile(k, 25) + .0015]; return near.mean(0)


def similarity(A, B, s=None):
    """R, t, scale that take A to B"""
    a, b = A.mean(0), B.mean(0); U, S, Vt = np.linalg.svd((B - b).T @ (A - a)); D = np.diag([1, 1, np.sign(np.linalg.det(U @ Vt))]); R = U @ D @ Vt; s = (S * np.diag(D)).sum() / ((A - a) ** 2).sum() if s is None else s; return R, b - s * R @ a, s


def warp(A, B, X, reg=2e-5):
    """thin plates in space, phi = r"""
    n = len(A); K = np.linalg.norm(A[:, None] - A[None], axis=2) + np.eye(n) * reg; Q = np.c_[np.ones(n), A]; M = np.block([[K, Q], [Q.T, np.zeros((4, 4))]]); w = np.linalg.solve(M, np.r_[B - A, np.zeros((4, 3))]); return X + np.linalg.norm(X[:, None] - A[None], axis=2) @ w[:n] + np.c_[np.ones(len(X)), X] @ w[n:]


def closest(P, V, F, tree=None, k=12):
    """nearest point of a triangle mesh, by the nearest triangle centres"""
    T = V[F]; tree = tree or cKDTree(T.mean(1)); _, I = tree.query(P, k=k, workers=-1); a, b, c = (T[I][:, :, j] for j in range(3)); p = P[:, None]; ab, ac, ap = b - a, c - a, p - a; d = lambda x, y: (x * y).sum(-1)
    d00, d01, d11, d20, d21 = d(ab, ab), d(ab, ac), d(ac, ac), d(ap, ab), d(ap, ac); D = np.maximum(d00 * d11 - d01 * d01, 1e-20); v, w = (d11 * d20 - d01 * d21) / D, (d00 * d21 - d01 * d20) / D; B = np.clip(np.stack([1 - v - w, v, w], -1), 0, None); B /= B.sum(-1, keepdims=True)
    Q = (np.stack([a, b, c], 2) * B[..., None]).sum(2); e = np.linalg.norm(Q - p, axis=2); j = e.argmin(1); r = np.arange(len(P)); return Q[r, j], I[r, j], B[r, j], e[r, j]


def zones(m):
    """per vertex of the skin: x and |y| in MakeHuman's skin picture; hair = where the scan has hair"""
    x, a = m.uv[:, 0] * 2048, np.abs((1 - m.uv[:, 1]) * 2048 - 1058); line = 1585 + np.clip((a - 105) / 75, 0, 1) * 130; line = np.where((a > 175) & (a < 262), 1748, line); line = np.where(a >= 335, 1830, line); ear = (a >= 262) & (a < 337) & (x > 1686); return x, a, (x < line) & ~ear & (x > 1290), ear


def fit(name, show=False):
    k = FIGURES[name]; X = mh.body(mh.macro(*k['macro'])); s1 = sc.Scan(k['scan'], texture=False); s1.tex = np.zeros((4, 4, 3), np.uint8); o = Ours(X); vs, vo = scanviews(s1), ourviews(o, X); A, B = [], []
    for side, ax, sg in (('front', 2, 1), ('right', 0, -1), ('left', 0, 1)):
        for u in k[side]: B.append(pick(vs[side], u[0], u[1], ax, sg, 2)); A.append(pick(vo[side], u[2], u[3], ax, sg, 3))
    if k['macro'] != CUSTOMER['macro']:                                             # the places on our side were picked on the man's body: the same points of the mesh on this one
        om = Ours(mh.body(mh.macro(*CUSTOMER['macro']))); vm = ourviews(om, mh.body(mh.macro(*CUSTOMER['macro']))); A = [pick(vm[side], u[2], u[3], ax, sg, 3) for side, ax, sg in (('front', 2, 1), ('right', 0, -1), ('left', 0, 1)) for u in k[side]]; _, T, bc, _ = closest(np.array(A), om.V, om.F); A = list((o.V[o.F[T]] * bc[..., None]).sum(1))
    hd = sculpt.Head(X)
    for sg in (-1, 1):
        q0 = hd.at(1690, 1058 + sg * 60); pts = k['brow']['l' if q0[0] > 0 else 'r']          # the picture's left is the person's right
        for a, (x, y) in zip((25, 50, 78, 106, 132), pts): A.append(hd.at(1690 - 13 * np.sin(np.pi * np.clip((a - 18) / 125, 0, 1)) + .05 * a, 1058 + sg * a)); B.append(pick(vs['front'], x, y, 2, 1, 3))
    A, B = np.array(A), np.array(B); R, t, s = similarity(B, A, k['size']); to = lambda P: s * P @ R.T + t; B = to(B); print('landmarks', len(A), 'before the warp, mm', np.round(1000 * np.sqrt(((A - B) ** 2).sum(1).mean()), 1), 'turn', np.degrees(np.arccos((np.trace(R) - 1) / 2)).round(1))
    fs = s1
    if os.path.isdir(sc.where(k['fine'])): fs = sc.Scan(k['fine'], texture=False, floor=s1.floor)
    ok = fs.V[:, 1] > fs.V[:, 1].max() - .36; F = fs.F[ok[fs.F].all(1)]; SV = to(fs.V); SN = fs.N @ R.T; tree = cKDTree(SV[F].mean(1)); print('scan triangles near the head', len(F))
    hw = mh.weights()[:, [BI[b] for b in ('head', 'neck_01', 'lid_l', 'lid_r')]].sum(1); E0 = (person.CENTRES(X)['l'] + person.CENTRES(X)['r']) / 2; fade = sculpt.sm(X[:, 1], 1.485, 1.545)[:, None]
    Y = warp(A, B, X); Y = X + (Y - X) * fade
    # the elastic sheet: every base vertex of the skin of head and neck
    m = o.m; use = np.unique(m.src); at = -np.ones(len(X), int); at[use] = np.arange(len(use)); f = at[m.src][m.F]; e = np.unique(np.sort(np.r_[f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]], 1), axis=0); e = e[e[:, 0] != e[:, 1]]; n = len(use); w = 1 / np.maximum(np.linalg.norm(X[use[e[:, 0]]] - X[use[e[:, 1]]], axis=1), .0015)
    G = sparse.csr_matrix((np.r_[w, -w] * .004, (np.r_[np.arange(len(e))] .repeat(1).tolist() * 2, np.r_[e[:, 0], e[:, 1]])), (len(e), n)); Lp = sparse.diags(1 / np.maximum(np.asarray(abs(G).sum(0)).ravel(), 1e-9)) @ (G.T @ G)
    x, a, hair, ear = zones(m); H_, X_, A_, EAR = (np.zeros(n) for _ in range(4)); i = at[m.src]; np.maximum.at(H_, i, hair.astype(float)); X_[i], A_[i], EAR[i] = x, a, ear
    if not k.get('ears', True): H_[(A_ > 235) & (A_ < 345) & (X_ > 1640)] = 1
    H_[(X_ < k.get('above', 0)) & (X_ > 1290)] = 1
    lm = [cKDTree(m.V).query(p)[1] for p in A]; li = i[lm]; mesh = mh.Mesh(Y[use], f)
    eyehole = np.zeros(n, bool)                                                    # the rims turned into the eye socket
    C = person.CENTRES(X)
    for q in 'lr': r = np.linalg.norm((X[use] - C[q]) * [1, 1.3, 1], axis=1); eyehole |= r < .0128
    mouth = np.linalg.norm((X[use] - X[[493, 494]].mean(0)) * [.45, 1.6, 1], axis=1); hidden = (mouth < .030) & (mesh.V[:, 2] > Y[use][mouth < .02][:, 2].min() + .014)
    for r, (alpha, bend, near_, ang) in enumerate([(9, 30, .020, .5), (5, 20, .015, .55), (3, 12, .012, .6), (1.5, 8, .010, .6), (.8, 5, .008, .65), (.4, 3, .006, .65), (.25, 2, .005, .7), (.15, 1.4, .005, .7)]):
        V = Y[use]; mesh.V = V; N = mesh.normals(False); Q, T, bc, d = closest(V, SV, F, tree); NN = (SN[F[T]] * bc[..., None]).sum(1); NN /= np.linalg.norm(NN, axis=1, keepdims=True); W = ((NN * N).sum(1) > ang) & (d < near_ * (1.5 if r < 2 else 1)) & (H_ < .5) & ~eyehole & ~hidden; W = W * 1. * fade[use][:, 0] * np.where(EAR > 0, .5, 1)
        rows = [G * np.sqrt(alpha), Lp * np.sqrt(bend)]; rhs = [np.zeros((len(e), 3)), np.zeros((n, 3))]          # change against the last round stays even
        M = sum(q.T @ q for q in rows); b = np.zeros((n * 3)); P3 = np.einsum('ni,nj->nij', NN, NN) * .85 + np.eye(3) * .15; P3 = P3 * W[:, None, None]; big = sparse.kron(M, sparse.eye(3)).tolil(); I = np.arange(n); D3 = sparse.bsr_matrix((P3, I, np.arange(n + 1)), (3 * n, 3 * n)); b += np.einsum('nij,nj->ni', P3, Q - V).ravel()
        lw = np.zeros(n); lb = np.zeros((n, 3)); np.add.at(lw, li, 3.); np.add.at(lb, li, 3. * (B - m.V[lm] * 0 - V[li])); fix = np.where(fade[use][:, 0] < .02, 50., 0.) + 1e-4
        S_ = (big.tocsr() + D3 + sparse.diags(np.repeat(lw + fix, 3))).tocsc(); dlt = spsolve(S_, b + lb.ravel()).reshape(-1, 3); Y[use] += dlt; print('round %d: %d points drawn, off the scan by %.2f mm (median), %.2f (95th); moved %.2f' % (r, (W > 0).sum(), 1000 * np.median(d[W > 0]), 1000 * np.percentile(d[W > 0], 95), 1000 * np.abs(dlt).mean()))
    # everything that is not skin (eye helpers, lashes, teeth) follows the skin near it
    X0 = X[use]; T0 = cKDTree(X0); rest = np.where((hw > .3) & (at < 0))[0]; dd, j = T0.query(X[rest], k=24); ww = 1 / (dd + .002) ** 3; ww /= ww.sum(1, keepdims=True); Y[rest] = X[rest] + ((Y[use] - X0)[j] * ww[..., None]).sum(1)
    # eyeballs: round, of their own size, behind the man's own irises; the lids lie on them
    names = {q: np.array(sorted({v for g in mh.base()[2] if g.startswith(f'helper-{q}-eye') and 'lash' not in g for z in mh.base()[2][g] for v in z[0]})) for q in 'lr'}
    for q in 'lr':
        g = to(pick(vs['front'], *k['iris'][q], 2, 1, 4)[None])[0]; C1 = person.CENTRES(Y)[q]; P_ = mh.fitted(mh.PACKS + '/makehuman_system_assets/eyes/high-poly/high-poly.mhclo', Y)[0]; P_ = P_[P_[:, 0] * C1[0] > 0]; Rb = float((np.ptp(P_, axis=0) / 2)[:2].mean()); C0 = person.CENTRES(X)[q]; P0 = mh.fitted(mh.PACKS + '/makehuman_system_assets/eyes/high-poly/high-poly.mhclo', X)[0]; P0 = P0[P0[:, 0] * C0[0] > 0]; R0_ = float((np.ptp(P0, axis=0) / 2)[:2].mean()); tgt = g + [0, 0, k['eye'] * 1.02]
        v = names[q]; Y[v] = tgt + (X[v] - C0) * k['eye'] / R0_; print('eye', q, 'was', C1.round(4), 'now', person.CENTRES(Y)[q].round(4), 'radius was', round(R0_, 4))
        c = person.CENTRES(Y)[q]; r_ = Y[use] - c; ln = np.linalg.norm(r_, axis=1); near_eye = (ln < k['eye'] + .0004) & (r_[:, 2] < .004); Y[use[near_eye]] = c + r_[near_eye] / ln[near_eye][:, None] * (k['eye'] + .0004); print('   lids lifted off the ball:', near_eye.sum())
    np.savez(OUT + f'scanfit-{name}.npz', X=Y, SV=SV.astype('f4'), SF=F, R=R, t=t, s=s, above=k.get('above', 0), ears=k.get('ears', True), floor=s1.floor, A=A, B=B, eyes_l=names['l'], eyes_r=names['r']); return X, Y, o, fs, F, SV, SN


def sheet(V, f, X0, rounds, SV, F, SN, tree, weight, li=(), B=None, fixed=None, say=''):
    """the elastic sheet for any skin: V start, f triangles, X0 the shape whose edge lengths set the stiffness"""
    n = len(V); V = V.copy(); e = np.unique(np.sort(np.r_[f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]], 1), axis=0); e = e[e[:, 0] != e[:, 1]]; w = .004 / np.maximum(np.linalg.norm(X0[e[:, 0]] - X0[e[:, 1]], axis=1), .0012); k = np.arange(len(e))
    G = sparse.csr_matrix((np.r_[w, -w], (np.r_[k, k], np.r_[e[:, 0], e[:, 1]])), (len(e), n)); Lp = sparse.diags(1 / np.maximum(np.asarray(abs(G).sum(0)).ravel(), 1e-9)) @ (G.T @ G)
    for r, (al, be, near_, ang) in enumerate(rounds):
        N = mh.Mesh(V, f).normals(False); Q, T, bc, d = closest(V, SV, F, tree); NN = (SN[F[T]] * bc[..., None]).sum(1); NN /= np.maximum(np.linalg.norm(NN, axis=1, keepdims=True), 1e-9); W = ((NN * N).sum(1) > ang) & (d < near_); W = W * weight
        P3 = (np.einsum('ni,nj->nij', NN, NN) * .85 + np.eye(3) * .15) * W[:, None, None]; M = sparse.kron(al * G.T @ G + be * Lp.T @ Lp, sparse.eye(3)); D3 = sparse.bsr_matrix((P3, np.arange(n), np.arange(n + 1)), (3 * n, 3 * n)); b = np.einsum('nij,nj->ni', P3, Q - V); dg = np.full(n, 1e-4) + (0 if fixed is None else fixed)
        if len(li): np.add.at(dg, li, 1.); np.add.at(b, li, B - V[li])
        dl = spsolve((M + D3 + sparse.diags(np.repeat(dg, 3))).tocsc(), b.ravel()).reshape(-1, 3); V += dl
    k = W > 0; print(say, '%d of %d drawn, off by %.2f mm (median), %.2f (95th)' % (k.sum(), n, 1000 * np.median(d[k]), 1000 * np.percentile(d[k], 95))); return V


def hand(name):
    """our left hand takes the pose of the scanned one, then its shape; the shape comes back to the rest pose through the skin weights, so every clip still works"""
    from scipy.optimize import least_squares
    from scipy.spatial.transform import Rotation as Ro
    from scipy.sparse.csgraph import connected_components
    k = FIGURES[name]; h = k['hand']; X = mh.body(mh.macro(*k['macro'])); W0 = mh.weights(); H, T_ = mh.standard()['H'], mh.standard()['T']; s = sc.Scan(h['scan']); V = s.V; TC = V[s.F].mean(1); c = s.colour(s.uv.mean(1)); cx = np.array(h['centre'])
    skin = (c[:, 0] > c[:, 2] * 1.28) & (np.abs(TC - cx) < [.085, .19, .11]).all(1); F = s.F[skin]; n = len(V); _, l = connected_components(sparse.coo_matrix((np.ones(3 * len(F)), (F.T.ravel(), np.roll(F, -1, 1).T.ravel())), (n, n)), False); F = F[l[F[:, 0]] == np.bincount(l[F[:, 0]]).argmax()]; print('scan triangles of the hand', len(F))
    keep = np.zeros(len(s.F), bool); keep[np.where(skin)[0][l[s.F[skin][:, 0]] == np.bincount(l[s.F[skin][:, 0]]).argmax()]] = True; P = [sc.view(s, y, 0, cx, .10, 900, keep=keep)[1] for y in h['yaws']]
    def at(v, x, y, r=3):
        w = P[v][y - r:y + r + 1, x - r:x + r + 1].reshape(-1, 3); w = w[np.isfinite(w[:, 0])]
        while not len(w): r += 3; w = P[v][max(y - r, 0):y + r + 1, x - r:x + r + 1].reshape(-1, 3); w = w[np.isfinite(w[:, 0])]
        return np.median(w, 0)
    tree = cKDTree(V[F].mean(1)); cols = [i for i, b in enumerate(mh.BONES) if b.endswith('_l') and b[:4] in ('hand', 'inde', 'midd', 'ring', 'pink', 'thum', 'fore', 'lowe')]; aw = W0[:, cols].sum(1); a, hd = H[BI['lowerarm_l']], H[BI['hand_l']]; d = hd - a; u = ((X - a) @ d) / (d @ d); m = mh.bodypart(X, 'body', lambda i: (aw[i] > .6) & (u[i] > .74)); use = np.unique(m.src); ix = -np.ones(len(X), int); ix[use] = np.arange(len(use)); f = ix[m.src][m.F]; XR = X[use]; WR = W0[use]
    # frames of the fingers, as near.curl has them
    kn = {q: H[BI[q + '_01_l']] for q in mh.FINGERS}; back = np.cross(kn['pinky'] - kn['index'], kn['middle'] - hd); back /= np.linalg.norm(back); m1 = XR[WR[:, BI['middle_03_l']] > .5].mean(0) - H[BI['middle_02_l']]; back = -back if m1 @ back > 0 else back; bones = [(q, j) for q in mh.FINGERS for j in (1, 2, 3)]; axes = {}
    for q, j in bones: b = BI[f'{q}_0{j}_l']; e = H[BI[f'{q}_0{j+1}_l']] if j < 3 else T_[b]; dr = (e - H[b]) / np.linalg.norm(e - H[b]); ax = np.cross(dr, -back); ax /= np.linalg.norm(ax); axes[q, j] = (ax, np.cross(ax, dr), dr)
    def mats(p):
        """bone -> (R, t) taking rest points to the scan"""
        G = p[6] * Ro.from_rotvec(p[:3]).as_matrix(); g = p[3:6] + hd - G @ hd; M = {}; o = 7
        for q in mh.FINGERS:
            R, t = G, g
            for j in (1, 2, 3): b = BI[f'{q}_0{j}_l']; ax = axes[q, j]; v = ax[0] * p[o] + ax[1] * p[o + 1] + ax[2] * p[o + 2]; o += 3; r = Ro.from_rotvec(v).as_matrix(); t = R @ (H[b] - r @ H[b]) + t; R = R @ r; M[b] = (R, t)
        return G, g, M
    def pose(p, Q=None, Wq=None):
        Q = XR if Q is None else Q; Wq = WR if Wq is None else Wq; G, g, M = mats(p); A = np.repeat(np.c_[G, g][None], len(Q), 0) * (1 - Wq[:, list(M)].sum(1))[:, None, None]
        for b, (R, t) in M.items(): A += Wq[:, b][:, None, None] * np.c_[R, t]
        return np.einsum('nij,nj->ni', A[:, :, :3], Q) + A[:, :, 3], A
    li, B = [], []
    for q in mh.FINGERS:
        for j, w in enumerate(h['back'][q]):          # thumb: knuckle and last joint; fingers: knuckle and middle joint
            b = H[BI[f'{q}_0{j + (2 if q == "thumb" else 1)}_l']]; dr = axes[q, 1][1] if q == 'thumb' else back; r = XR - b; t = r @ dr; off = np.linalg.norm(r - np.outer(t, dr), axis=1); li.append(int(np.argmin(off - .4 * t + (t < 0)))); B.append(at(*w))
        b = H[BI[q + '_03_l']]; r = XR - b; on = WR[:, BI[q + '_03_l']] > .6; li.append(int(np.argmax(np.where(on, r @ axes[q, 3][2], -9)))); B.append(at(*h['tip'][q]))
    r = XR - (hd + (a - hd) * .22); t = r @ back; off = np.linalg.norm(r - np.outer(t, back), axis=1); li.append(int(np.argmin(off - .4 * t + (t < 0)))); B.append(at(*h['wrist'])); li, B = np.array(li), np.array(B)
    R0, t0, s0 = similarity(XR[li], B, 1.0); p0 = np.zeros(7 + 45); p0[:3] = Ro.from_matrix(R0).as_rotvec(); p0[3:6] = R0 @ hd + t0 - hd; p0[6] = 1.
    free = np.tile([.10, .55, 1.2], 1); prior = np.zeros(52); prior[7:] = np.tile([.0030, .012, .030, .0030, .05, .05, .0030, .05, .05], 5); prior[7:16] = [.004, .004, .008, .004, .012, .02, .003, .03, .03]; prior[6] = .04
    lm = lambda p: np.r_[((pose(p, XR[li], WR[li])[0] - B) * np.where(np.arange(len(li)) == len(li) - 1, .06, 1.)[:, None]).ravel(), (p - p0) * prior]; rs = least_squares(lm, p0); p = rs.x; print('hand landmarks off by', np.round(1000 * np.linalg.norm(pose(p, XR[li], WR[li])[0] - B, axis=1)).astype(int), 'mm, size', p[6].round(3))
    for near_ in (.020, .014, .010, .008, .006, .006):
        Vp, _ = pose(p); N = mh.Mesh(Vp, f).normals(False); Q, T, bc, dd = closest(Vp, V, F, tree); NN = (s.N[F[T]] * bc[..., None]).sum(1); NN /= np.linalg.norm(NN, axis=1, keepdims=True); on = ((NN * N).sum(1) > .4) & (dd < near_)
        rs = least_squares(lambda p: np.r_[((pose(p)[0] - Q) * NN).sum(1)[on] * .5, (pose(p)[0] - Q)[on].ravel() * .12, lm(p) * .35], p); p = rs.x
    print('posed: median %.2f mm, size %.3f' % (1000 * np.median(dd), p[6]), 'flex', np.degrees(p[7::3]).round().astype(int))
    Vp, A = pose(p); y = np.clip((u[use] - .78) / .06, 0, 1); V2 = sheet(Vp, f, Vp, [(4, 12, .010, .4), (2, 8, .008, .45), (1, 5, .006, .5), (.5, 3, .005, .55), (.25, 2, .004, .6), (.15, 1.5, .004, .6)], V, F, s.N, tree, y, say='hand sheet:')
    back_ = np.linalg.solve(A[:, :, :3], (V2 - A[:, :, 3])[..., None])[..., 0]; z = dict(np.load(OUT + f'scanfit-{name}.npz')); Y = z['X']; fade = np.clip((u[use] - .76) / .10, 0, 1)[:, None]; dv = (back_ - XR) * fade; z['hand_dv'] = np.zeros_like(Y); z['hand_dv'][use] = dv; Y[use] = XR + dv; S_ = np.full_like(Y, np.nan); S_[use] = V2
    mir = cKDTree(X * [-1, 1, 1]).query(X[use])[1]; Y[mir] = X[mir] + dv * [-1, 1, 1]; z['hand_dv'][mir] = dv * [-1, 1, 1]; z.update(X=Y, hand_S=S_, hand_T=np.where(keep)[0]); np.savez(OUT + f'scanfit-{name}.npz', **z); print('changed by %.1f mm on average, %.1f at most' % (1000 * np.linalg.norm(dv, axis=1).mean(), 1000 * np.linalg.norm(dv, axis=1).max())); return V2, f, V, F, s


if __name__ == '__main__':
    
    for n in sys.argv[1:]:
        fit(n)
        if 'hand' in FIGURES[n]: hand(n)
