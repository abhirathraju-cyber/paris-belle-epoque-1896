"""The carter: HSR0023-Body-017 (62, jersey and jeans) re-dressed for 1896: jersey, waistcoat, flannel sash, neckerchief, work trousers, boots, soft felt hat.
Blender -b --python carter.py : writes artifacts/scans/carter.npz (pieces in the scan's pose, with weights), painted by paint.py and joined by pack."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, scan, rig, pickle
from rig import BI, BONES, sm, unit
from wrap import *
from flesh import *

NAME = 'HSR0023-Body-017'; OUT = 'carter'
J = dict(pelvis=(-.012, .88, .0), neck=(-.022, 1.405, .045), head=(-.012, 1.485, .03),
         sh_r=(.165, 1.32, .045), el_r=(.235, 1.09, .025), wr_r=(.195, .865, -.165), ind_r=(.165, .797, -.228), pin_r=(.2175, .80, -.18), mid_r=(.185, .792, -.212),
         sh_l=(-.215, 1.32, .06), el_l=(-.275, 1.075, .10), wr_l=(-.30, .84, .055), ind_l=(-.2925, .7725, .0125), pin_l=(-.33, .775, .088), mid_l=(-.312, .765, .038),
         hip_r=(.09, .87, .0), kn_r=(.107, .485, .10), an_r=(.088, .115, .275), ba_r=(.11, .03, .16), hip_l=(-.11, .87, .0), kn_l=(-.12, .48, -.012), an_l=(-.08, .09, .02), ba_l=(-.10, .03, -.13))
pose = rig.Pose(J, .915); J = pose.J; V, F, UV = scan.load(NAME); S = Surf(V, F); FC = np.load(os.path.join(scan.WORK, NAME + '-fc1.npy'))        # colour of each face, RGB
mx, mn = FC.max(1), FC.min(1); SKIN = (FC[:, 0] > FC[:, 2] * 1.35) & (FC[:, 0] > .35); DENIM = (FC[:, 2] > FC[:, 0] * 1.55) & (FC[:, 1] > FC[:, 0] * 1.15)
pieces = []; nb = len(BONES)
def W0(n): return np.zeros((n, nb))
def put(W, b, v): W[:, BI[b]] += v


def torso_w(P):
    """pelvis to neck by height, and a share of the arm at the shoulder"""
    y = P[:, 1]; k = [J['pelvis'][1] + d for d in (.02, .10, .17, .30)]; a, b, c = sm(y, k[0] - .04, k[1]), sm(y, k[1] - .02, k[2] + .01), sm(y, k[2] - .02, k[3]); W = W0(len(P)); put(W, 'pelvis', 1 - a); put(W, 'spine_01', a * (1 - b)); put(W, 'spine_02', b * (1 - c)); put(W, 'spine_03', c)
    n = sm(y, J['neck'][1] - .01, J['neck'][1] + .06) * .7; W *= (1 - n)[:, None]; put(W, 'neck_01', n)
    for q, s in (('_r', 1), ('_l', -1)):
        x = (P - J['sh' + q]) @ np.array([s, .1, 0.]); up = sm(y, J['sh' + q][1] - .15, J['sh' + q][1] - .07); cl = .55 * sm(x, -.13, -.03) * up; ar = sm(x, -.05, .07) * up; W *= (1 - cl)[:, None]; put(W, 'clavicle' + q, cl); W *= (1 - ar)[:, None]; put(W, 'upperarm' + q, ar)
    return W


def unseen(miss, reach, gain): return np.clip(smooth(miss.astype(float), reach) * gain, 0, 1)


def soften(R, miss, k=14):
    """where the scan saw nothing the filled cloth runs smoothly into what it did see"""
    m = smooth(miss.astype(float), 8); m = np.clip(m * 2.2, 0, 1); return R * (1 - m) + smooth(R, k) * m


# ---- sleeves
def sleeve(q, s, rows=150, cols=97):
    sh, el, wr = J['sh' + q], J['el' + q], J['wr' + q]; hand = J['mid' + q]; e = wr + unit(wr - el) * .015 + unit(hand - wr) * .045; C, T, w = curve([sh + [-s * .075, .012, 0], sh, el, wr, e], rows, .028); D = dirs(T, np.array([-s, -.2, 0.]), cols); L = np.linalg.norm
    ws, we, wh = (w[np.argmin(L(C - p, axis=1))] for p in (sh, el, wr)); far = np.interp(w, [0, ws, ws + .08, we, wh], [.10, .10, .098, .088, .075]); R, K = cast(S, C, D, far[:, None])
    skin = (K >= 0) & SKIN[K]; end = np.array([(np.nonzero(skin[rows // 2:, j])[0].min() + rows // 2) if skin[rows // 2:, j].any() else rows - 1 for j in range(cols)]); end = np.minimum(end, rows - 1); med = np.median(end); end = np.where(np.abs(end - med) > 8, med, end); ek = np.convolve(np.r_[end[-7:-1], end, end[1:7]], np.ones(13) / 13, 'valid'); bad = np.arange(rows)[:, None] >= ek[None] - 1; R[bad] = np.nan
    # a thigh, the belly or the armpit is not the sleeve: radii that jump far above their row are left out
    med = np.array([np.median(r[~np.isnan(r)]) if (~np.isnan(r)).any() else np.nan for r in R]); med = np.interp(np.arange(rows), np.nonzero(~np.isnan(med))[0], med[~np.isnan(med)])[:, None]; inner = np.cos(np.linspace(0, 2 * np.pi, cols))[None] > .2; R[(R > med * 1.45) & inner & (np.arange(rows)[:, None] > rows * .2)] = np.nan; R = calm(R); miss = np.isnan(R); R = fill(R, most=med * 1.12 + (~miss) * 1.); arcw = w[:, None]; m_ = unseen(miss, 40, 3.2) * (1 - sm(arcw, we - .06, we + .02)); m_ = np.maximum(m_, unseen(miss, 8, 2.2)); R = R * (1 - m_) + smooth(R, 90) * m_; cap = 1 - sm(arcw, ws + .05, ws + .15); R = R * (1 - cap) + smooth(R, 45) * cap                    # the sleeve head: no torn folds where the armpit was hidden
    u = np.linspace(0, 1, rows)[:, None] * (ek[None] - 2); i0 = np.clip(np.floor(u).astype(int), 0, rows - 2); t = u - i0; j = np.arange(cols)[None]; Rr = R[i0, j] * (1 - t) + R[i0 + 1, j] * t; ix = lambda A: A[i0] * (1 - t)[..., None] + A[i0 + 1] * t[..., None]; Cc = ix(C); Dd = unit(D[i0, j] * (1 - t)[..., None] + D[i0 + 1, j] * t[..., None]); arc = (w[i0] * (1 - t) + w[i0 + 1] * t)
    Rr = Rr - .004 * (1 - sm(arc, 0, ws)); P = Cc + Dd * Rr[..., None]; P[:, -1] = P[:, 0]; a = arc.ravel(); W = W0(a.size); up = sm(a, ws - .05, ws + .07); fo = sm(a, we - .055, we + .055); f = (a - we) / (wh - we); tw = sm(f, .12, .85); hd = .35 * sm(f, .95, 1.15)
    put(W, 'spine_03', (1 - up) * .45); put(W, 'clavicle' + q, (1 - up) * .55); put(W, 'upperarm' + q, up * (1 - fo)); put(W, 'lowerarm' + q, up * fo * (1 - tw)); put(W, 'forearm_twist' + q, up * fo * tw * (1 - hd)); put(W, 'hand' + q, up * fo * tw * hd)
    th = np.broadcast_to(np.linspace(0, 1, cols)[None], arc.shape); p = Piece('sleeve' + q, P.reshape(-1, 3), quads(rows, cols), np.c_[th.ravel() * .40, a], W, 'jersey', True, 1., blind=(m_[i0, j]).ravel(), t=a / a.max()); mid = Cc.reshape(-1, 3); return lower(p.outward(mid), (rows, cols), (2, 2)), miss


for q, s in (('_r', 1), ('_l', -1)): p, m = sleeve(q, s); pieces.append(p); print('SLEEVE', q, 'missing %.2f' % m.mean(), 'twist %.0f' % pose.twist[q])

# ---- the body of the jersey, and the clothes cut from it
arms = [np.concatenate([np.linspace(J['sh' + q] + (J['el' + q] - J['sh' + q]) * .2, J['el' + q], 12), np.linspace(J['el' + q], J['wr' + q], 12), np.linspace(J['wr' + q], J['mid' + q] + (J['mid' + q] - J['wr' + q]), 8)]) for q in ('_r', '_l')]
LEV = lambda z: 1.418 + .42 * (z - .035)                                              # the neckerchief's ring
def not_arm(p, k):
    if p[1] > LEV(p[2]) + .006 and abs(p[0] + .015) < .10: return False
    for A, q, s in zip(arms, ('_r', '_l'), (1, -1)):
        if np.linalg.norm(A - p, axis=1).min() < .078 and s * (p[0] + .02) > .13: return False
        if s * (p[0] + .02) > (.212 if p[1] < 1.2 else .235): return False
    return not SKIN[k] or p[1] > 1.36
Y0, Y1, EL = .80, 1.14, np.radians(80); NR, NC = 190, 241; arcl = np.r_[np.linspace(0, Y1 - Y0, 110)[:-1], (Y1 - Y0) + np.linspace(0, .36, NR - 109)]; ph = np.clip((arcl - (Y1 - Y0)) / .36, 0, 1) * EL; yy = Y0 + np.minimum(arcl, Y1 - Y0); CC = np.c_[np.full(NR, -.018), yy, np.interp(yy, [.8, .9, 1.14], [.0, .0, .025])]
az = np.linspace(0, 2 * np.pi, NC); H = np.stack([np.sin(az), 0 * az, np.cos(az)], 1)                                   # 0 behind (+Z), then the person's right side, front half way round
DT = H[None] * np.cos(ph)[:, None, None] + np.array([0, 1., 0]) * np.sin(ph)[:, None, None]; RT, KT = cast(S, CC, DT, np.interp(arcl, [0, .34, .5, .7], [.32, .32, .36, .40])[:, None], not_arm); print('TORSO missing %.2f' % np.isnan(RT).mean()); RT = soften(fill(RT), np.isnan(RT), 20)
grid = lambda R: CC[:, None] + DT * R[..., None]
TUV = np.stack(np.broadcast_arrays(az[None] / (2 * np.pi) * 1.22, arcl[:, None]), -1).reshape(-1, 2); AZ = np.broadcast_to(az[None], RT.shape).ravel(); ARC = np.broadcast_to(arcl[:, None], RT.shape).ravel()
SCALE = {}
def body(name, R, kind, photo, **k): P = grid(R); P[:, -1] = P[:, 0]; P = P.reshape(-1, 3); return Piece(name, P, quads(NR, NC), TUV.copy(), torso_w(P), kind, photo, **k).outward(np.repeat(CC, NC, 0))
xo = lambda P, q: (P[:, 0] - J['sh' + q][0]) * (1 if q == '_r' else -1)

P0 = grid(RT); xs = np.maximum((P0[..., 0] - J['sh_r'][0]), -(P0[..., 0] - J['sh_l'][0])); m_ = sm(xs, -.10, -.045); RJ = RT * (1 - m_) + smooth(RT, 34) * m_          # round the armholes the scan is half arm, half body: smooth cloth there
jr = body('jersey', RJ, 'jersey', True); P = jr.V; keep = np.minimum(P[:, 1] - 1.12, np.where(np.abs(P[:, 0] + .015) < .11, LEV(P[:, 2]) + .006 - P[:, 1], .05)); keep = np.minimum(keep, np.minimum(.034 - xo(P, '_r'), .034 - xo(P, '_l'))); xm = np.maximum(xo(P, '_r'), xo(P, '_l')); jr.V = P - np.repeat(DT.reshape(-1, 3), 1, 0) * (.005 * sm(xm, -.05, -.01))[:, None]; jr = lower(jr, (NR, NC), (2, 2), keep); pieces.append(jr)

# sash: a long flannel band wound three times round, over the trousers' waist
SR = smooth(RT, 40); y = yy[:, None]; sr = np.random.default_rng(4); n = lambda k, m, p: np.sin(k * az[None] + m * y * 100 + p); fold = .0028 * np.abs(np.sin((y - .80) * 2 * np.pi / .046 + .55 * np.sin(az[None] + .4) + .5 * n(3, .2, 1.))) ** .7 + .0016 * n(2, .9, .3) + .0009 * n(7, 1.4, 2.)
SA = np.maximum(SR, smooth(np.broadcast_to(SR[14:15], SR.shape), 30) * .0) + .010 + fold + .004 * sm(y, .84, .90); sa = body('sash', SA, 'flannel', False); P = sa.V; lo = .838 + .010 * np.sin(AZ + .6); hi = .957; sa = lower(sa, (NR, NC), (1, 3), np.minimum(P[:, 1] - lo, hi - P[:, 1]), .006); pieces.append(sa)


# waistcoat: the knit smoothed out of the body, the broad folds kept, eased 9 mm out; V neck, armholes, two points
WR = smooth(RT, 26); WR = WR + .010; k = 1 - sm(yy[:, None], .99, 1.07); WR = np.maximum(WR, WR * (1 - k) + k * (smooth(SA, 12) + .0065)); wc = body('waistcoat', WR, 'wool', False); P = wc.V; front = np.cos(AZ) < 0; cx = -.018 + .008; dx = np.abs(P[:, 0] - cx); VB = 1.235; low = .925
hw = lambda y: .088 * np.clip((y - VB) / (1.40 - VB), 0, 1.2) ** .9
f = np.where(front, np.where(P[:, 1] > VB, dx - hw(P[:, 1]), .03), .05); f = np.minimum(f, np.where(P[:, 1] > 1.33, np.hypot(P[:, 0] + .02, (P[:, 2] - .045) * .95) - .088, .05))
pts = low - .032 * np.exp(-((dx - .05) / .040) ** 2) * front + .55 * np.clip(.04 - dx, 0, 1) * front * (P[:, 1] < low + .05); f = np.minimum(f, P[:, 1] - pts)
for q in ('_r', '_l'):                                          # armholes: a rounded opening from the shoulder point to a hand's breadth under it
    sh = J['sh' + q]; x = xo(P, q); y = P[:, 1] - (sh[1] - .045); r = (np.clip((.046 - x) / .104, 0, 9) ** 2.4 + np.abs(y / .128) ** 2.4) ** (1 / 2.4); f = np.minimum(f, np.where(x > -.10, (r - 1) * .1, .05))
wc = lower(wc, (NR, NC), (2, 2), f, .0045); pieces.append(wc)

# ---- legs: each its own tube up to the waist; the scan stops being trousers where the other leg begins
def leg(q, s, rows=190, cols=121):
    hip, kn, an = J['hip' + q], J['kn' + q], J['an' + q]; mid = -.012; C, T, w = curve([hip + [0, .10, .004], hip + [0, -.05, 0], kn, an, an + unit(an - kn) * .10], rows, .04); T = -T; C = C; D = dirs(T, np.array([-s, 0, .15]), cols); wk = w[np.argmin(np.linalg.norm(C - kn, axis=1))]; wa = w[np.argmin(np.linalg.norm(C - an, axis=1))]
    far = np.interp(w, [0, .16, .30, wk, wa], [.26, .25, .17, .125, .14]); ok = lambda p, k: (s * (p[0] - mid) > .001 or p[1] < .62) and p[1] < .846 and abs(p[0] + .012) < .228 and not SKIN[k] and (p[1] > .16 or DENIM[k])
    R, K = cast(S, C, D, far[:, None], ok); wall = np.where(D[..., 0] * -s > .05, (s * (C[:, None, 0] - mid) - .001) / np.maximum(D[..., 0] * -s, .05), 9.); top = C[:, None, 1] > .60; inn = np.isnan(R) & top & (wall < .2); R = np.where(inn, wall, R); R = np.where(top & ~np.isnan(R), np.minimum(R, wall), R)
    last = np.array([np.nonzero(~np.isnan(R[:, j]))[0].max() for j in range(cols)]).astype(float); med = np.median(last); last = np.clip(last, med - 14, med + 14); lk = np.convolve(np.r_[last[-5:-1], last, last[1:5]], np.ones(9) / 9, 'valid'); R = calm(R, 2, .012); miss = np.isnan(R); R = soften(fill(R), miss); hp = sm(C[:, None, 1], .60, .72); R = R * (1 - hp) + smooth(R, 7) * hp; hb = sm(C[:, None, 1], .60, .66) * sm(D[..., 2], .1, .45); R = R * (1 - hb) + smooth(R, 60) * hb; sd = np.exp(-(np.minimum(np.arange(cols), cols - 1 - np.arange(cols)) / 5.) ** 2)[None]; R = R * (1 - sd) + smooth(R, 14) * sd; R = R * (1 - (hq := sm(C[:, None, 1], .79, .82))) + smooth(R, 40) * hq; u = np.linspace(0, 1, rows)[:, None] * (lk[None] - .5); i0 = np.clip(np.floor(u).astype(int), 0, rows - 2); t = u - i0; j = np.arange(cols)[None]; Rr = R[i0, j] * (1 - t) + R[i0 + 1, j] * t; Cc = C[i0] * (1 - t)[..., None] + C[i0 + 1] * t[..., None]; Dd = unit(D[i0, j] * (1 - t)[..., None] + D[i0 + 1, j] * t[..., None]); arc = w[i0] * (1 - t) + w[i0 + 1] * t
    P = Cc + Dd * Rr[..., None]; P[:, -1] = P[:, 0]; P = P.reshape(-1, 3); a = arc.ravel(); W = W0(len(P)); x = s * (P[:, 0] - hip[0]); crease = P[:, 1] - (hip[1] - .02 + .45 * x); th = 1 - sm(crease, -.10, .05); inner = sm(-s * (P[:, 0] - mid), -.05, .0) * sm(P[:, 1], .64, .72); th *= 1 - .45 * inner; ca = sm(a, wk - .075, wk + .075)
    put(W, 'pelvis', 1 - th); put(W, 'thigh' + q, th * (1 - ca)); put(W, 'calf' + q, th * ca); sc = np.broadcast_to(np.linspace(0, 1, cols)[None], arc.shape).ravel(); print('LEG', q, 'missing %.2f' % (miss & ~inn).mean()); return lower(Piece('leg' + q, P, quads(rows, cols), np.c_[sc * .60, a], W, 'trousers', True, inner=inn[i0, j].ravel().astype(float), t=a / a.max()).outward(Cc.reshape(-1, 3)), (rows, cols), (2, 2), .858 - P[:, 1])


for q, s in (('_r', 1), ('_l', -1)): pieces.append(leg(q, s))

# ---- flesh, from the finest scan
V0, F0, _ = scan.load(NAME, 0); c0 = V0[F0].mean(1); EYE = np.array([-.003, 1.561, -.054]); hp = lambda z: 1.620 - .62 * (z + .065)                  # hp: where the hat sits, lower behind
def pick(box, colour):
    """faces of the fine scan in a box whose colour, looked up on the coarse one, passes"""
    i = np.nonzero(box(c0))[0]; k = np.array([S.near(p)[1] for p in c0[i]]); k = spread(F0[i], colour[k], len(V0), 3); return F0[i[k]]


mxr = FC[:, 2] - FC[:, 0]; NOTBLUE = mxr < .035
f = pick(lambda c: (c[:, 1] > 1.375) & (np.abs(c[:, 0] + .01) < .13) & (c[:, 1] < hp(c[:, 2]) + .012), NOTBLUE); v, f, _ = biggest(V0, f); print('HEAD fine', len(f))
face = lambda P: np.clip(sm(-P[:, 2], .0, .05) * sm(P[:, 1], 1.45, 1.48) * .6 + .4, 0, 1)
HV, HF, HU = thin(v, f, 17000, face, seam=lambda a, b: abs((a[0] + b[0]) / 2 + .006) < .003 and (a[2] + b[2]) / 2 > .04 and abs(a[1] - b[1]) > abs(a[0] - b[0]))
HV = comb(HV, HF, np.array([S.near(p)[1] for p in HV]), FC, lambda P: P[:, 2] > -.055)
# hair pressed flat where the hat goes over it
ax = np.array([-.004, 0, .022]); d = HV - ax; d[:, 1] = 0; t = sm(HV[:, 1] - hp(HV[:, 2]), -.022, .004) * sm(HV[:, 2], -.07, -.02); HV = HV - unit(d) * (t * np.clip(np.linalg.norm(d, axis=1) - .083, 0, .02))[:, None]
hw = lambda P: sm(P[:, 1] + .35 * P[:, 2], J['neck'][1] + .02, J['head'][1] + .03); W = W0(len(HV)); k = hw(HV); lo = .5 * (1 - sm(HV[:, 1], 1.385, 1.44)); put(W, 'head', k); put(W, 'neck_01', (1 - k) * (1 - lo)); put(W, 'spine_03', (1 - k) * lo)
pieces.append(Piece('head', HV, HF, HU, W, 'skin', True, 2.3))
for q, s_ in (('_r', 1), ('_l', -1)):
    m = J['mid' + q]; wr = J['wr' + q]; f = pick(lambda c: np.linalg.norm(c - m, axis=1) < .15, SKIN); v, f, _ = biggest(V0, f); v = v.copy(); e = border(f); bi = np.unique(e); ax = unit(J['el' + q] - wr); r = v[bi] - (v[bi].mean(0)); far = bi[(v[bi] - m) @ ax > .03]     # the wrist runs on into the sleeve
    mp = {x: len(v) + i for i, x in enumerate(far)}; cen = v[far].mean(0); v = np.r_[v, cen + (v[far] - cen) * .74 + ax * .025]; f = np.r_[f, np.array([t for a, b in e if a in mp and b in mp for t in ([b, a, mp[a]], [b, mp[a], mp[b]])])]
    pn = unit(np.cross(J['ind' + q] - J['pin' + q], m - wr)); hv, hf, hu = thin(v, f, 3600, islands=lambda c, n: (n @ pn > 0).astype(int)); W = W0(len(hv)); k = sm((hv - wr) @ -ax, -.02, .015); put(W, 'hand' + q, .35 + .65 * k); put(W, 'forearm_twist' + q, .65 - .65 * k); pieces.append(Piece('hand' + q, hv, hf, hu, W, 'skin', True, 1.6)); print('HAND', q, len(hf))

# ---- hat: a real felt hat, scanned on another head (HSR0161-Body-015), moved and eased to fit this one
hn = 'HSR0161-Body-015'; A, B, _ = scan.load(hn); hc = np.load(os.path.join(scan.WORK, hn + '-fc1.npy')); c = A[B].mean(1); ok = (hc[:, 0] - hc[:, 2] < .035) & (c[:, 1] > 1.575) & (c[:, 1] > 1.700 - .62 * (c[:, 2] - .01) - .050); ok &= ~((c[:, 1] < 1.722 - .62 * (c[:, 2] - .01) - .016) & (np.hypot(c[:, 0] - .098, c[:, 2] - .095) < .098)); ok = spread(B, ok, len(A), 2); v, f, _ = biggest(A, B[ok]); v, f = plug(v, f, .22); e161 = np.array([.098, 1.665, .06]); e23 = np.array([-.003, 1.561, -.012]); fit = np.array([1.13, 1.06, 1.07])
def hat_islands(c, n):
    """crown, top of the brim, under the brim"""
    p = (c - e23) / fit + e161; rel = p[:, 1] - (1.722 - .62 * (p[:, 2] - .01)); r = np.hypot(p[:, 0] - .098, p[:, 2] - .095); return np.where((rel > .012) & (r < .118), 0, np.where(n[:, 1] > .0, 1, 2))
hv, hf, hu = thin((v - e161) * fit + e23, f, 5200, islands=hat_islands, seam=lambda a, b: abs((a[0] + b[0]) / 2 + .003) < .004 and (a[2] + b[2]) / 2 > .05 and abs(a[0] - b[0]) < .6 * np.linalg.norm(a - b)); W = W0(len(hv)); put(W, 'head', 1.); pieces.append(Piece('hat', hv, hf, hu, W, 'felt', True, 1.)); pieces[-1].src = 'hat'; print('HAT', len(hf))

# ---- small things
J1 = Surf(*(lambda j: (j.V, j.F))(next(p for p in pieces if p.name == 'jersey'))); al = [(p.V, p.F) for p in pieces if p.name in ('jersey', 'waistcoat', 'head')]; o = np.cumsum([0] + [len(a) for a, _ in al]); ALL = Surf(np.concatenate([a for a, _ in al]), np.concatenate([b + k for (_, b), k in zip(al, o)]))
(v, f, u), h = kerchief(S, (-.014, .035), LEV, tails=.095); pieces.append(Piece('kerchief', v, f, u, torso_w(v), 'cotton', False, 1.2)); pieces[-1].hi = h[:2]
(v, f, u), h = moustache(Surf(HV, HF), np.array([-.004, 1.508, -.10])); W = W0(len(v)); put(W, 'head', 1.); pieces.append(Piece('moustache', v, f, u, W, 'hair', False, 2.2)); pieces[-1].hi = h[:2]
wv = next(p for p in pieces if p.name == 'waistcoat'); v, f, u = join_sheets(buttons(Surf(wv.V, wv.F), [(cx + .004, y) for y in np.linspace(VB - .014, low + .035, 6)])); pieces.append(Piece('buttons', v, f, u, torso_w(v), 'horn', False, 1.2))
for v, f, u, W, C, _ in boots(pose, grow=1.05): pieces.append(Piece('boots', v, f, u * .256, W, 'leather', False, .8, tone=C[:, 0]))
for p in pieces: p.W = p.W / p.W.sum(1, keepdims=True)
print({p.name: len(p.F) for p in pieces}); np.savez(os.path.join(scan.WORK, OUT + '-rig.npz'), A=pose.A, H=pose.H, s=pose.s)
from bake import finish
finish(OUT, pieces, pose, {'scan': (NAME, V, F, UV, Surf(V0, F0)), 'hat': (hn, (A - e161) * fit + e23, B, scan.load(hn)[2], None)}, int(os.environ.get('SIZE', 2048)))
