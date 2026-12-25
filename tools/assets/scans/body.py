"""The parts every dressed scan is made of, for any scan whose joints are known: Body(name, joints, size). carter.py is older and has its own copies."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, scan, rig
from rig import BI, BONES, sm, unit
from wrap import *
from flesh import *
nb = len(BONES)
def W0(n): return np.zeros((n, nb))
def put(W, b, v): W[:, BI[b]] += v
def fold(x, k=.6): return np.abs(np.sin(x)) ** k


class Body:
    def __init__(b, name, J, s, skin=None, bare=False):
        b.name = name; b.bare = bare;  # bare: skin and cloth have the same colour, go by place only
        b.pose = rig.Pose(J, s); b.J = b.pose.J; b.V, b.F, b.UV = scan.load(name); b.S = Surf(b.V, b.F); b.FC = C = np.load(os.path.join(scan.WORK, name + '-fc1.npy')); b.SKIN = skin(C) if skin else (C[:, 0] > C[:, 2] * 1.35) & (C[:, 0] > .35); b.pieces = []; b.V0, b.F0, _ = scan.load(name, 0); b.c0 = b.V0[b.F0].mean(1); b.mid = np.array(b.J['neck']) * [1, 0, 0]
    def add(b, p, src=None): b.pieces.append(p); p.src = src or p.src; print('PIECE', p.name, len(p.F), flush=True); return p
    def torso_w(b, P, arms=1.):
        J = b.J; y = P[:, 1]; k = [J['pelvis'][1] + d for d in (.02, .10, .17, .30)]; a, c, d = sm(y, k[0] - .04, k[1]), sm(y, k[1] - .02, k[2] + .01), sm(y, k[2] - .02, k[3]); W = W0(len(P)); put(W, 'pelvis', 1 - a); put(W, 'spine_01', a * (1 - c)); put(W, 'spine_02', c * (1 - d)); put(W, 'spine_03', d); n = sm(y, J['neck'][1] - .01, J['neck'][1] + .06) * .7; W *= (1 - n)[:, None]; put(W, 'neck_01', n)
        for q, s in (('_r', 1), ('_l', -1)):
            x = (P - J['sh' + q]) @ np.array([s, .1, 0.]); up = sm(y, J['sh' + q][1] - .15, J['sh' + q][1] - .07); cl = .55 * sm(x, -.13, -.03) * up; ar = sm(x, -.05, .07) * up * arms; W *= (1 - cl)[:, None]; put(W, 'clavicle' + q, cl); W *= (1 - ar)[:, None]; put(W, 'upperarm' + q, ar)
        return W
    def head_w(b, P, low=None):
        J = b.J; W = W0(len(P)); k = sm(P[:, 1] + .35 * (P[:, 2] - J['neck'][2]), J['neck'][1] + .02, J['head'][1] + .03); lo = .5 * (1 - sm(P[:, 1], J['neck'][1] - .02, J['neck'][1] + .035)); put(W, 'head', k); put(W, 'neck_01', (1 - k) * (1 - lo)); put(W, 'spine_03', (1 - k) * lo); return W
    def arm_w(b, q, a, ws, we, wh, P=None):
        """by arc length: shoulder, elbow, wrist"""
        W = W0(a.size); up = sm(a, ws - .05, ws + .07); fo = sm(a, we - .055, we + .055); f = (a - we) / (wh - we); tw = sm(f, .12, .85); hd = .35 * sm(f, .95, 1.15); hd = hd + (1 - .35) * sm(f, 1.06, 1.25) * (P is not None)
        put(W, 'spine_03', (1 - up) * .45); put(W, 'clavicle' + q, (1 - up) * .55); put(W, 'upperarm' + q, up * (1 - fo)); put(W, 'lowerarm' + q, up * fo * (1 - tw)); put(W, 'forearm_twist' + q, up * fo * tw * (1 - hd)); put(W, 'hand' + q, up * fo * tw * hd); return W
    # ---- body of the clothes
    def torso(b, y0, y1, top=.36, thick=.078, rows=190, cols=241, reach=.34, avoid=None, whole=False):
        """radii of the clothed body from y0 up over the shoulders, arms left out"""
        J = b.J; cx, cz = J['neck'][0] * .5 + J['pelvis'][0] * .5, J['pelvis'][2] * .5 + J['neck'][2] * .5; arms = [np.concatenate([np.linspace(J['sh' + q] + (J['el' + q] - J['sh' + q]) * .2, J['el' + q], 12), np.linspace(J['el' + q], J['wr' + q], 12), np.linspace(J['wr' + q], J['mid' + q] * 2 - J['wr' + q], 8)]) for q in ('_r', '_l')]
        def ok(p, k):
            if avoid is not None and avoid[k]: return False
            if whole: return True
            for A, s, q in zip(arms, (1, -1), ('_r', '_l')):
                if np.linalg.norm(A - p, axis=1).min() < thick and s * (p[0] - cx) > .11: return False
                if s * (p[0] - J['sh' + q][0]) > (.02 if p[1] < J['sh' + q][1] - .10 else .045): return False
            return b.bare or not b.SKIN[k] or p[1] > J['neck'][1] - .12
        L = y1 - y0; n1 = int(rows * L / (L + top)); arc = np.r_[np.linspace(0, L, n1)[:-1], L + np.linspace(0, top, rows - n1 + 1)]; ph = np.clip((arc - L) / top, 0, 1) * np.radians(80); yy = y0 + np.minimum(arc, L); b.CC = np.c_[np.full(rows, cx), yy, np.full(rows, cz)]; b.az = az = np.linspace(0, 2 * np.pi, cols); H = np.stack([np.sin(az), 0 * az, np.cos(az)], 1); b.DT = H[None] * np.cos(ph)[:, None, None] + np.array([0, 1., 0]) * np.sin(ph)[:, None, None]; b.arc, b.yy, b.NR, b.NC, b.c = arc, yy, rows, cols, (cx, cz)
        R, _ = cast(b.S, b.CC, b.DT, np.interp(arc, [0, L, L + top], [reach, reach, .42])[:, None], ok); miss = np.isnan(R); print('TORSO missing %.2f' % miss.mean()); m = np.clip(smooth(miss.astype(float), 8) * 2.2, 0, 1); R = fill(R); b.RT = R * (1 - m) + smooth(R, 24) * m; return b.RT
    def shell(b, name, R, kind, f=None, rim=0., step=(2, 2), photo=False, arms=1., **k):
        P = b.CC[:, None] + b.DT * R[..., None]; P[:, -1] = P[:, 0]; P = P.reshape(-1, 3); uv = np.stack(np.broadcast_arrays(b.az[None] / (2 * np.pi) * 1.1, b.arc[:, None]), -1).reshape(-1, 2); p = Piece(name, P, quads(b.NR, b.NC), uv, b.torso_w(P, arms), kind, photo, **k).outward(np.repeat(b.CC, b.NC, 0)); return lower(p, (b.NR, b.NC), step, None if f is None else f(P), rim)
    def ring(b, P, R):
        """radius of the grid R in the direction and at the height of each point"""
        t = (np.arctan2(P[:, 0] - b.c[0], P[:, 2] - b.c[1]) % (2 * np.pi)) / (2 * np.pi) * (b.NC - 1); n = int((np.diff(b.yy) > 1e-9).sum()) + 1; r = np.clip(np.interp(P[:, 1], b.yy[:n], np.arange(n)), 0, n - 1.001); i, j = np.floor(r).astype(int), np.clip(np.floor(t).astype(int), 0, b.NC - 2); u, v = r - i, t - j; return (R[i, j] * (1 - u) + R[i + 1, j] * u) * (1 - v) + (R[i, j + 1] * (1 - u) + R[i + 1, j + 1] * u) * v
    # ---- arms
    def arm(b, q, s, rows=170, cols=97, far=(.10, .098, .088, .075), soft=20):
        """centre line and radii of one arm, clothed or bare"""
        J = b.J; sh, el, wr, hand = J['sh' + q], J['el' + q], J['wr' + q], J['mid' + q]; e = wr + unit(wr - el) * .015 + unit(hand - wr) * .045; C, T, w = curve([sh + [-s * .075, .012, 0], sh, el, wr, e], rows, .028); D = dirs(T, np.array([-s, -.2, 0.]), cols); L = np.linalg.norm; ws, we, wh = (w[np.argmin(L(C - p, axis=1))] for p in (sh, el, wr))
        R, K = cast(b.S, C, D, np.interp(w, [0, ws, ws + .08, we, wh], [far[0], *far])[:, None]); med = np.array([np.median(r[~np.isnan(r)]) if (~np.isnan(r)).any() else np.nan for r in R]); med = np.interp(np.arange(rows), np.nonzero(~np.isnan(med))[0], med[~np.isnan(med)])[:, None]; inner = np.cos(np.linspace(0, 2 * np.pi, cols))[None] > .2; R[(R > med * 1.45) & inner & (np.arange(rows)[:, None] > rows * .2)] = np.nan; R = calm(R); miss = np.isnan(R); R = fill(R, most=med * 1.12 + (~miss) * 1.); m = np.maximum(unseen(miss, 40, 3.), unseen(miss, 8, 2.2)); R = R * (1 - m) + smooth(R, 60) * m; print('ARM', q, 'missing %.2f' % miss.mean(), 'twist %.0f' % b.pose.twist[q]); return dict(C=C, D=D, w=w, R=smooth(R, soft), ws=ws, we=we, wh=wh, miss=miss, q=q, s=s)
    def sleeve(b, A, end, ease, folds, roll=0., name='sleeve', kind='cotton', rim=.003, sag=0.):
        """a loose sleeve round the arm to arc length `end`. ease(a): how much wider; folds(a, th): relief; roll: width of the turned-up cuff"""
        q = A['q']; rows, cols = 220, 121; a = np.linspace(0, end, rows); i = np.interp(a, A['w'], np.arange(len(A['w']))); i0 = np.clip(i.astype(int), 0, len(A['w']) - 2); t = (i - i0)[:, None]; th = np.linspace(0, 2 * np.pi, cols); jj = np.linspace(0, A['R'].shape[1] - 1, cols); j0 = np.clip(jj.astype(int), 0, A['R'].shape[1] - 2); u = (jj - j0)[None]; g = lambda M: (M[i0] * (1 - t) + M[i0 + 1] * t); R = g(A['R']); R = R[:, j0] * (1 - u) + R[:, j0 + 1] * u; C = g(A['C']); D = A['D'][i0] * (1 - t)[..., None] + A['D'][i0 + 1] * t[..., None]; D = unit(D[:, j0] * (1 - u)[..., None] + D[:, j0 + 1] * u[..., None])
        e = a[:, None]; R = smooth(R, 30) + ease(e) + folds(e, th[None]) * sm(e, 0, .06)
        if roll: k = np.clip((e - (end - roll)) / roll, 0, 1); R = R + np.where(k > 0, .0085 * np.sin(np.pi * np.clip(k * .93 + .07, 0, 1)) ** .35 + .002 * np.sin(k * 9 + 2.5 * np.sin(th[None])), 0)
        P = C[:, None] + D * R[..., None] + np.array([0, -1., 0]) * (sag * sm(e, A['ws'], A['we']) * (1 - sm(e, end - .06, end)))[..., None]; P[:, -1] = P[:, 0]; W = b.arm_w(q, np.repeat(a, cols), A['ws'], A['we'], A['wh']); p = Piece(name + q, P.reshape(-1, 3), quads(rows, cols), np.stack(np.broadcast_arrays(th[None] / (2 * np.pi) * .42, e), -1).reshape(-1, 2), W, kind, False).outward(np.repeat(C, cols, 0)); f = np.full(rows * cols, 1.); return lower(p, (rows, cols), (2, 2), f, rim)
    def set_in(b, p, body, s, q, inside=.005, over=.055):
        """a sleeve set into the garment `body`: inboard of the shoulder joint it stays under it, outboard it comes out of it, so that there is one seam and no pad on top"""
        S = Surf(body.V, body.F); sh = b.J['sh' + q]; el = b.J['el' + q]; ax = unit(el - sh); out = (p.V - sh) @ ax; i = np.nonzero(out < .10)[0]; c = np.array([b.c[0], 0, b.c[1]])
        for k in i:
            P = p.V[k]; o = c + [0, min(P[1], sh[1] - .06), 0]; d = P - o; r = np.linalg.norm(d); h = [t for t, f in S.hits(o, d / r, .45)]
            if h: w = np.clip((out[k] + .015) / over, 0, 1) * np.clip((s * (P[0] - sh[0]) + .012) / .035, 0, 1); lim = max(h) - inside + .10 * w * w; p.V[k] = o + d / r * min(r, lim)
        return p
    def forearm(b, A, start, faces=5200, scale=1.5, junk=None, name='hand'):
        """bare arm and hand of the fine scan, from arc length `start` on. junk(colours): things to take off (a watch, a ring)"""
        q = A['q']; J = b.J; C, w = A['C'], A['w']; tip = J['mid' + q] + unit(J['mid' + q] - J['wr' + q]) * .05; line = np.r_[C[w > start - .02], np.linspace(C[-1], tip, 12)]; ax = np.r_[w[w > start - .02], w[-1] + np.linspace(0, np.linalg.norm(tip - C[-1]), 12)]; i = np.nonzero(np.linalg.norm(b.c0 - J['wr' + q], axis=1) < .36)[0]; d = np.linalg.norm(b.c0[i][:, None] - line[None], axis=2); n = d.argmin(1); near = d.min(1) < np.where(ax[n] > A['wh'] - .02, .085, .062); i = i[near & (ax[n] > start - .015)]; k = np.array([b.S.near(p)[1] for p in b.c0[i]]); c = b.FC[k]; keep = b.SKIN[k] | (junk(c) if junk else False); keep = spread(b.F0[i], keep, len(b.V0), 3); v, f, _ = biggest(b.V0, b.F0[i[keep]]); v, f = plug(v, f, .12)
        if junk:
            kk = np.array([b.S.near(p)[1] for p in v]); bad = junk(b.FC[kk]).astype(float); E = np.r_[f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]; E = np.r_[E, E[:, ::-1]]; d = np.bincount(E[:, 0], minlength=len(v)) + 1e-9
            for _ in range(14): bad = np.maximum(bad, np.bincount(E[:, 0], bad[E[:, 1]], len(v)) / d)
            bad = sm(bad, .1, .5) * ((v - J['wr' + q]) @ unit(J['el' + q] - J['wr' + q]) > -.035)
            for _ in range(1500): v = v + .7 * bad[:, None] * (np.stack([np.bincount(E[:, 0], v[E[:, 1], j], len(v)) for j in range(3)], 1) / d[:, None] - v)
        pn = unit(np.cross(J['ind' + q] - J['pin' + q], J['mid' + q] - J['wr' + q])); hv, hf, hu = thin(v, f, faces, islands=lambda c, n: (n @ pn > 0).astype(int)); n = np.linalg.norm(hv[:, None] - line[None], axis=2).argmin(1); a = ax[n]; f_ = unit(J['wr' + q] - J['el' + q]); a = np.where(a < A['wh'] + .02, A['wh'] + (hv - J['wr' + q]) @ f_, np.maximum(a, A['wh'])); return Piece(name + q, hv, hf, hu, b.arm_w(q, a, A['ws'], A['we'], A['wh'], hv), 'skin', True, scale)
    def leg(b, q, s, top=.80, end=.10, rows=170, cols=97, low=.135, name='leg', kind='trousers', far=(.20, .15, .13), soft=8, ease=.002, folds=None, photo=True):
        """one trouser leg, from under the coat to the boot; the scan's folds are kept"""
        J = b.J; o = '_l' if q == '_r' else '_r'; hip, kn, an = J['hip' + q], J['kn' + q], J['an' + q]; C, T, w = curve([hip, kn, an, an + unit(an - kn) * end], rows, .04); T = -T; D = dirs(T, np.array([-s, 0, .15]), cols); wk, wa = (w[np.argmin(np.linalg.norm(C - p, axis=1))] for p in (kn, an)); O = curve([J['hip' + o], J['kn' + o], J['an' + o]], 60, .04)[0]
        ok = lambda p, k: p[1] > low and p[1] < J['pelvis'][1] - .02 and np.linalg.norm(C - p, axis=1).min() < np.linalg.norm(O - p, axis=1).min() + .01 and not (p[1] < .20 and b.SKIN[k])
        R, _ = cast(b.S, C, D, np.interp(w, [0, wk, wa], far)[:, None], ok); R = calm(R, 2, .012); miss = np.isnan(R); print('LEG', q, 'missing %.2f' % miss.mean()); R = fill(R); m = unseen(miss, 8, 2.2); R = R * (1 - m) + smooth(R, 40) * m; R = smooth(R, soft) + ease; R = R if folds is None else R + folds(w[:, None], np.linspace(0, 2 * np.pi, cols)[None], wk, wa); P = C[:, None] + D * R[..., None]; P[:, -1] = P[:, 0]; P = P.reshape(-1, 3); a = np.repeat(w, cols); W = W0(len(P)); ca = sm(a, wk - .075, wk + .075); th = 1 - .5 * (1 - sm(a, 0, .12)); put(W, 'pelvis', 1 - th); put(W, 'thigh' + q, th * (1 - ca)); put(W, 'calf' + q, th * ca)
        return lower(Piece(name + q, P, quads(rows, cols), np.stack(np.broadcast_arrays(np.linspace(0, 1, cols)[None] * .56, w[:, None]), -1).reshape(-1, 2), W, kind, photo).outward(np.repeat(C, cols, 0)), (rows, cols), (2, 2), np.minimum(top - P[:, 1], P[:, 1] - .025), .003)
    def hem_w(b, P, W, top, low):
        """a skirt of a coat goes with the thighs"""
        k = .8 * (1 - sm(P[:, 1], low, top)); r = sm(P[:, 0] - b.mid[0], -.07, .07); W = W * (1 - k)[:, None]; put(W, 'thigh_r', k * r); put(W, 'thigh_l', k * (1 - r)); return W
    def cap(b, c, semi, tilt, high=.074, over=.020, peak=.050, arc=66, seed=2, kind='wool'):
        """a workman's peaked cap round an ellipse: c centre at the band's lower edge, semi half width and half depth, tilt: how much higher in front. Crown and peak"""
        rg = np.random.default_rng(seed).uniform(0, 6, 6); n, m = 61, 145; t = np.linspace(0, 1, n)[:, None]; az = np.linspace(0, 2 * np.pi, m)[None]; H = np.stack([np.sin(az), 0 * az, np.cos(az)], -1); front = np.clip(-np.cos(az), 0, 1); e = 1 / np.sqrt((np.sin(az) / semi[0]) ** 2 + (np.cos(az) / semi[1]) ** 2)
        r = np.interp(t, [0, .22, .30, .42, .55, .66, .8, 1], [0, 0, .004, .8, 1, .6, -1, -1]); h = np.interp(t, [0, .22, .30, .42, .55, .66, .8, 1], [0, .25, .30, .47, .70, .90, .99, 1.]); body = sm(t, .24, .36); inn = np.interp(t, [0, .66, 1], [1, 1, 0]); ov = over * (1 + .30 * np.sin(2 * az + rg[0]) + .18 * np.sin(3 * az + rg[1]))
        rad = e * inn + ov * np.clip(r, 0, 1) * inn; rad = smooth(np.broadcast_to(rad, (n, m)).copy(), 6); wr = .0030 * fold(7 * az + 2.2 * np.sin(2 * az + rg[2]) + 3 * t, .8) * body * (1 - sm(t, .62, .85)); y = high * h * (1 - .22 * front * body) - .010 * body * np.sin(az + rg[3]) * .6 - .004 * (1 - np.exp(-((np.sin(4 * az)) / .10) ** 2) * 0) * body * np.sin(5 * az + rg[4]) * .5
        P = np.array(c) + H * (rad + wr)[..., None]; yy = y + 0 * rad; yy = smooth(yy.copy(), 4); P[..., 1] = c[1] + yy; P[..., 1] += tilt * -(P[..., 2] - c[2]) / semi[1] * (1 - .35 * body); P[:, -1] = P[:, 0]; Q = P.reshape(-1, 3); W = W0(len(Q)); put(W, 'head', 1.); cr = lower(Piece('hat', Q, quads(n, m), np.stack(np.broadcast_arrays(az / (2 * np.pi) * .58, t * .20), -1).reshape(-1, 2), W, kind, False, 1.1).outward(np.repeat((np.array(c) + [0, .02, 0])[None], len(Q), 0)), (n, m), (2, 2), None, .002)
        a = np.radians(np.linspace(-arc, arc, 61))[None]; u = np.linspace(0, 1, 17)[:, None]; k = np.clip(np.cos(a / np.radians(arc) * np.pi / 2), 0, 1) ** .55; e = 1 / np.sqrt((np.sin(a) / semi[0]) ** 2 + (np.cos(a) / semi[1]) ** 2) - .002; rr = e + u * peak * k; z = -np.cos(a) * rr; x = np.sin(a) * rr; dn = -.020 * u * (1 - .25 * u) * k - .010 * np.abs(np.sin(a)) ** 2 * u; G = np.stack([c[0] + x, c[1] + .004 + dn + tilt * -z / semi[1], c[2] + z], -1); top = G + [0, .0022, 0]; bot = G - [0, .0022, 0]; g = np.r_[top, bot[::-1]]; Q = g.reshape(-1, 3); W = W0(len(Q)); put(W, 'head', 1.); p = Piece('peak', Q, quads(34, 61), np.stack(np.broadcast_arrays(np.linspace(0, .24, 61)[None], np.linspace(0, .11, 34)[:, None]), -1).reshape(-1, 2), W, 'leather', False, 1.1); f = p.F; nn = np.cross(Q[f[:, 1]] - Q[f[:, 0]], Q[f[:, 2]] - Q[f[:, 0]]); up = nn[: len(f) // 3, 1].mean() > 0
        if not up: p.F = f[:, ::-1]
        p.hi = (p.V, p.F); return cr, p
    # ---- head
    def head(b, box, colour, faces=17000, scale=2.3, face=None, seam=None, hair=None, dark=None):
        i = np.nonzero(box(b.c0))[0]; k = np.array([b.S.near(p)[1] for p in b.c0[i]]); k = spread(b.F0[i], colour(b.FC[k]), len(b.V0), 3); v, f, _ = biggest(b.V0, b.F0[i[k]]); v, f = plug(v, f, .10); print('HEAD fine', len(f)); x0 = b.J['head'][0]; HV, HF, HU = thin(v, f, faces, face, seam=seam or (lambda a, c: abs((a[0] + c[0]) / 2 - x0) < .003 and (a[2] + c[2]) / 2 > b.J['head'][2] + .02 and abs(a[1] - c[1]) > abs(a[0] - c[0])))
        if hair: HV = comb(HV, HF, np.array([b.S.near(p)[1] for p in HV]), b.FC, hair, n=30 if dark else 10, dark=dark)
        return Piece('head', HV, HF, HU, b.head_w(HV), 'skin', True, scale)
    def globe(b, c, ok=None, rows=120, cols=181, lo=-78, hi=88, far=.22):
        """radii round the head from a point inside it: rows from below upwards, columns round from behind"""
        el = np.radians(np.linspace(lo, hi, rows)); az = np.linspace(0, 2 * np.pi, cols); D = np.stack([np.sin(az)[None] * np.cos(el)[:, None], np.broadcast_to(np.sin(el)[:, None], (rows, cols)), np.cos(az)[None] * np.cos(el)[:, None]], -1); R, _ = cast(b.S, np.repeat(np.array(c, float)[None], rows, 0), D, far, ok); return el, az, D, R
    # ---- our own clothes, simulated for the rig
    def ours(b, who, mat, tag, move, name, kind, grow=None, weights=None, scale=1.):
        """a garment of one of our own people, taken into the scan's pose and fitted by move(P)"""
        g, bn = rig.glb(os.path.join(scan.ROOT, 'artifacts/people/raw', who + '.glb'))
        for p in g['meshes'][0]['primitives']:
            if g['materials'][p['material']]['name'].split('@')[0] != mat: continue
            a = p['attributes']; get = lambda n: rig.acc(g, bn, a[n]); V, F, U = get('POSITION').astype(float), rig.acc(g, bn, p['indices']).reshape(-1, 3).astype(int), get('TEXCOORD_0').astype(float) * .256; lk = np.round(get('_LOOK')[:, 0] * (255 if get('_LOOK').max() <= 1 else 1)).astype(int); f = (lk[F] == tag).all(1); u, F = np.unique(F[f], return_inverse=True); F = F.reshape(-1, 3); W = np.zeros((len(u), nb)); np.add.at(W, (np.arange(len(u))[:, None], get('JOINTS_0').astype(int)[u]), get('WEIGHTS_0').astype(float)[u]); W /= W.sum(1, keepdims=True); V = rig.skinned(b.pose.A, V[u], W); V = move(V)
            return Piece(name, V, F, islands(F, U[u]), W, kind, False, scale)
    def finish(b, out, extra=None):
        for p in b.pieces: p.W = p.W / p.W.sum(1, keepdims=True)
        print({p.name: len(p.F) for p in b.pieces}); from bake import finish; near = np.zeros(len(b.F0), bool)
        for p in b.pieces:
            if p.photo and p.src == 'scan': near |= ((b.c0 > p.V.min(0) - .025) & (b.c0 < p.V.max(0) + .025)).all(1)                # the fine scan only where it is looked at: a tenth of the memory
        u, f0 = np.unique(b.F0[near], return_inverse=True); V0, F0 = b.V0[u], f0.reshape(-1, 3); print('FINE', len(b.F0), '->', len(F0)); b.V0 = b.F0 = b.c0 = None; finish(out, b.pieces, b.pose, {'scan': (b.name, b.V, b.F, b.UV, Surf(V0, F0)), **(extra or {})}, int(os.environ.get('SIZE', 2048)))


def unseen(miss, reach, gain): return np.clip(smooth(miss.astype(float), reach) * gain, 0, 1)
def islands(F, U, gap=.012):
    """charts that overlap or lie apart, side by side: shelves about as wide as the whole is high"""
    n = len(U); lab = np.arange(n); E = np.r_[F[:, [0, 1]], F[:, [1, 2]]]
    while True:
        m = lab.copy(); np.minimum.at(m, E[:, 0], lab[E[:, 1]]); np.minimum.at(m, E[:, 1], lab[E[:, 0]]); m = m[m]
        if (m == lab).all(): break
        lab = m
    ids = np.unique(lab); B = [(U[lab == i].min(0), U[lab == i].max(0)) for i in ids]; o = sorted(range(len(ids)), key=lambda k: -(B[k][1][1] - B[k][0][1])); wide = max(np.sqrt(sum(np.prod(c - a) for a, c in B)) * 1.3, max((c - a)[0] for a, c in B)); Q = U.copy(); x = y = h = 0.
    for k in o:
        a, c = B[k]; w, t = c - a
        if x > 0 and x + w > wide: x = 0.; y += h + gap; h = 0.
        Q[lab == ids[k]] += np.array([x, y]) - a; x += w + gap; h = max(h, t)
    return Q
