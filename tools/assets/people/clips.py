"""Animation: 100STYLE mocap (Ian Mason, CC BY 4.0) retargeted to the shared rig, and hand-made clips by inverse kinematics.
Bones have identity rest rotations, so a bone's global rotation is simply how far it has turned from the rest pose."""
import os, sys, json
import numpy as np
import mh
from mh import BI, BONES, PARENT, rotm, align
RAW = mh.RAW + '/100style/'; FPS = 30
S = mh.standard(); H = S['H']; T = S['T']; NB = len(BONES)
I3 = np.eye(3); X, Y, Z = I3
OFF = np.array([H[i] - (H[PARENT[i]] if PARENT[i] >= 0 else 0) for i in range(NB)])
rad = np.radians
sm = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1))


# ------------------------------------------------------------------ rotations
def quat(R):
    """(...,3,3) -> xyzw"""
    R = np.asarray(R); m = R.reshape(-1, 3, 3); K = np.zeros((len(m), 4, 4)); a, b, c = m[:, 0, 0], m[:, 1, 1], m[:, 2, 2]
    K[:, 0, 0] = a - b - c; K[:, 1, 1] = b - a - c; K[:, 2, 2] = c - a - b; K[:, 3, 3] = a + b + c
    for i, j, v in ((0, 1, m[:, 0, 1] + m[:, 1, 0]), (0, 2, m[:, 0, 2] + m[:, 2, 0]), (1, 2, m[:, 1, 2] + m[:, 2, 1]), (0, 3, m[:, 2, 1] - m[:, 1, 2]), (1, 3, m[:, 0, 2] - m[:, 2, 0]), (2, 3, m[:, 1, 0] - m[:, 0, 1])): K[:, i, j] = K[:, j, i] = v
    q = np.linalg.eigh(K / 3)[1][:, :, -1]; return q.reshape(R.shape[:-2] + (4,))


def mat(q):
    q = q / np.linalg.norm(q, axis=-1, keepdims=True); x, y, z, w = np.moveaxis(q, -1, 0)
    return np.stack([np.stack([1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], -1), np.stack([2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], -1), np.stack([2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)], -1)], -2)


def cont(q):
    for i in range(1, len(q)): q[i] *= np.where((q[i] * q[i - 1]).sum(-1, keepdims=True) < 0, -1, 1)
    return q


def blend(A, B, t):
    """matrix blend, t broadcast"""
    a, b = quat(A), quat(B); b = b * np.where((a * b).sum(-1, keepdims=True) < 0, -1, 1); t = np.asarray(t)[..., None]; return mat(a * (1 - t) + b * t)


# ------------------------------------------------------------------ poses: G (frames, bones, 3, 3) global, P (frames, 3) pelvis
class Anim:
    def __init__(s, n): s.G = np.tile(I3, (n, NB, 1, 1)); s.P = np.tile(H[0], (n, 1)); s.n = n
    def fk(s):
        J = np.zeros((s.n, NB, 3)); J[:, 0] = s.P
        for i in range(1, NB): p = PARENT[i]; J[:, i] = J[:, p] + np.einsum('fij,j->fi', s.G[:, p], OFF[i])
        return J
    def local(s):
        L = s.G.copy()
        for i in range(1, NB): L[:, i] = np.einsum('fji,fjk->fik', s.G[:, PARENT[i]], s.G[:, i])
        return L
    def carry(s, bone, R):
        """turn a bone and everything after it by world rotations R (frames,3,3)"""
        b = BI[bone]; kids = [b]
        for i in range(b + 1, NB):
            if PARENT[i] in kids: kids.append(i)
        for k in kids: s.G[:, k] = R @ s.G[:, k]
    def copy(s): c = Anim(s.n); c.G, c.P = s.G.copy(), s.P.copy(); return c


def spin(axis, a):
    a = np.atleast_1d(np.asarray(a, float)); return np.stack([rotm(axis, v) for v in a])


def aim(d, up, d0, up0):
    """rotation that takes rest direction d0 to d, keeping up0 near up"""
    def fr(d, u): d = d / np.linalg.norm(d); x = np.cross(u, d); x /= np.linalg.norm(x); return np.stack([x, np.cross(d, x), d], 1)
    return fr(d, up) @ fr(d0, up0).T


def two_bone(a, l1, l2, target, pole):
    """joint positions of a two-bone chain"""
    d = target - a; L = np.linalg.norm(d); L = np.clip(L, abs(l1 - l2) + .01, (l1 + l2) * .9985); d = d / np.linalg.norm(d); t = a + d * L; x = (l1 * l1 - l2 * l2 + L * L) / (2 * L); h = np.sqrt(max(l1 * l1 - x * x, 0)); p = pole - d * (pole @ d); p /= np.linalg.norm(p); return a + d * x + p * h, t


def leg_ik(A, side, target, foot=None, pole=None, toe=0.):
    """target ankle positions (frames,3); foot: (frames,3,3) rotations; the knee keeps its present direction unless pole is given"""
    th, ca, ft, bl = (BI[b + side] for b in ('thigh', 'calf', 'foot', 'ball')); J = A.fk(); l1, l2 = np.linalg.norm(H[ca] - H[th]), np.linalg.norm(H[ft] - H[ca])
    for f in range(A.n):
        a = J[f, th]; p = pole if pole is not None else (J[f, ca] - (J[f, th] + J[f, ft]) / 2) * 1. + np.array([0, 0, -.05]) ; p = p[f] if np.ndim(p) == 2 else p; k, t = two_bone(a, l1, l2, target[f], p); hinge = np.cross(k - a, t - k); x0 = X
        ref = np.array([0, 0, -1.]); fw = p; A.G[f, th] = aim(k - a, fw, H[ca] - H[th], ref); A.G[f, ca] = aim(t - k, fw, H[ft] - H[ca], ref)
        if foot is not None: A.G[f, ft] = foot[f]
        A.G[f, bl] = A.G[f, ft] @ rotm(X, toe[f] if np.ndim(toe) else toe)


PALM = {}
for _s, _x in (('_r', 1), ('_l', -1)):
    h_, i_, p_ = H[BI['hand' + _s]], H[BI['index_01' + _s]], H[BI['pinky_01' + _s]]; d_ = H[BI['middle_01' + _s]] - h_; n_ = np.cross(i_ - h_, p_ - h_); n_ /= np.linalg.norm(n_)
    n_ = n_ * (-_x * np.sign(n_[0]) if abs(n_[0]) > .1 else 1); PALM[_s] = (d_ / np.linalg.norm(d_), n_)        # finger direction, palm normal (out of the palm, towards the thigh)


def arm_ik(A, side, target, d=None, palm=None, pole=(0, -1, .35), clav=.0, twist=.55, w=None):
    """hand to target; d: where the fingers point; palm: where the palm faces. All (frames,3) or (3,)"""
    cl, ua, la, tw, hd = (BI[b + side] for b in ('clavicle', 'upperarm', 'lowerarm', 'forearm_twist', 'hand')); J = A.fk(); l1, l2 = np.linalg.norm(H[la] - H[ua]), np.linalg.norm(H[hd] - H[la]); d0, n0 = PALM[side]; sg = 1 if side == '_r' else -1; last = None
    at = lambda v, f: np.asarray(v[f] if np.ndim(v) == 2 else v, float); old = A.G.copy()
    for f in range(A.n):
        W = 1 if w is None else w[f]
        if W <= 0: continue
        a = J[f, ua]; t = at(target, f); po = at(pole, f) * [sg if np.ndim(pole) == 1 else 1, 1, 1]
        if clav: v = t - J[f, cl]; up = np.clip((t[1] - a[1]) * clav, -.05, .5); R = rotm(Z, sg * up) @ rotm(Y, sg * np.clip((-(t[2] - a[2]) - .25) * clav * .8, -.1, .35)); A.G[f, cl] = A.G[f, PARENT[cl]] @ R; a = J[f, cl] + A.G[f, cl] @ OFF[ua]
        e, t2 = two_bone(a, l1, l2, t, po); r1, r2 = H[la] - H[ua], H[hd] - H[la]; ax0, ax1 = np.cross(r1, r2), np.cross(e - a, t2 - e)
        A.G[f, ua] = aim(e - a, ax1, r1, ax0); base = aim(t2 - e, ax1, r2, ax0); 
        if d is not None:
            dd, nn = at(d, f), at(palm, f); A.G[f, hd] = aim(dd, nn, d0, n0)
            ax = (t2 - e) / np.linalg.norm(t2 - e); u = base @ n0; v = A.G[f, hd] @ n0; u = u - ax * (u @ ax); v = v - ax * (v @ ax); an = np.arctan2(np.cross(u, v) @ ax, u @ v) if np.linalg.norm(v) > .15 and np.linalg.norm(u) > .15 else 0
            if last is not None: an = last + (an - last + np.pi) % (2 * np.pi) - np.pi
            last = an
            A.G[f, la] = rotm(ax, an * .22) @ base; A.G[f, tw] = rotm(ax, an * .80) @ base
        else: A.G[f, la] = A.G[f, tw] = A.G[f, hd] = base
        hand_children(A, f, side)
        if W < 1:
            ch = [ua, la, tw, hd, cl] + [i for i in range(NB) if BONES[i].endswith(side) and BONES[i][:4] in ('inde', 'midd', 'ring', 'pink', 'thum')]; A.G[f, ch] = blend(old[f, ch], A.G[f, ch], np.full(len(ch), W))


def hand_children(A, f, side):
    h = BI['hand' + side]
    for i in range(NB):
        if BONES[i].endswith(side) and BONES[i][:4] in ('inde', 'midd', 'ring', 'pink', 'thum'): A.G[f, i] = A.G[f, h]


def fingers(A, side, curl, thumb=(0., 0., 0.), spread=0., frames=None):
    """curl: (index, middle, ring, pinky) each (knuckle, middle, tip) degrees beyond the relaxed rest pose; thumb: (across, bend1, bend2)"""
    hd = BI['hand' + side]; d0, n0 = PALM[side]; sg = 1 if side == '_r' else -1; fr = range(A.n) if frames is None else frames
    if np.ndim(curl) == 1: curl = [curl] * 4
    for f in fr:
        cv = curl[f] if np.ndim(curl) == 3 else curl; G0 = A.G[f, hd]
        for k, fn in enumerate(('index', 'middle', 'ring', 'pinky')):
            G = G0
            for j in range(3):
                b = BI[f'{fn}_0{j+1}{side}']; d = T[b] - H[b]; ax = np.cross(d, n0); G = G @ rotm(ax, rad(cv[k][j])) @ (rotm(n0, rad(spread * (1.5 - k)) * sg) if j == 0 else I3); A.G[f, b] = G
        G = G0; tb = np.asarray(thumb[f] if np.ndim(thumb) == 2 else thumb); d = T[BI['thumb_01' + side]] - H[BI['thumb_01' + side]]
        for j in range(3):
            b = BI[f'thumb_0{j+1}{side}']; dd = T[b] - H[b]; ax = d0 if j == 0 else np.cross(dd, n0 * .55 + np.cross(d0, n0) * 0 + d0 * 0 + (H[BI['pinky_01' + side]] - H[BI['index_01' + side]]) / .06 * .6)
            G = G @ rotm(ax, rad(tb[j]) * (sg * -1 if j == 0 else 1)); A.G[f, b] = G


RELAX_L = [(-25, 2, 2), (-26, -1, 2), (-20, 5, 4), (-13, 4, 3)]; RELAX = [(-31, -2, 1), (-26, 2, 3), (-22, 7, 5), (-22, 10, 6)]          # a hanging hand, a little more closed towards the little finger. Below nought: the hand of the rest pose is half closed by itself, and more on top of it hid the fingers behind the back of the hand
FIST = [(58, 62, 36), (62, 66, 38), (66, 66, 38), (68, 64, 38)]
GRIP = [(46, 52, 28), (50, 56, 30), (54, 56, 30), (56, 54, 30)]


def skirts(A, lag=0.):
    """hang the eight skirt bones from the legs: front follows the leading thigh, back the trailing one, sides their own leg"""
    J = A.fk(); inv = np.einsum('fji->fij', A.G[:, 0]); pitch = {}
    for s in ('_l', '_r'):
        for b, c in (('thigh', 'calf'), ('calf', 'foot')):
            v = np.einsum('fij,fj->fi', inv * 0 + I3, J[:, BI[c + s]] - J[:, BI[b + s]]); r = H[BI[c + s]] - H[BI[b + s]]; pitch[b + s] = np.arctan2(-v[:, 2], -v[:, 1]) - np.arctan2(-r[2], -r[1]); pitch[b + s + 'x'] = np.arctan2(v[:, 0], np.hypot(v[:, 1], v[:, 2])) - np.arctan2(r[0], -r[1])
    for k in ('thigh_l', 'thigh_r', 'calf_l', 'calf_r'): pitch[k] = np.where(pitch[k] < -np.pi * .6, pitch[k] + 2 * np.pi, pitch[k])
    soft = lambda a, b, k: np.log(np.exp(k * a) + np.exp(k * b)) / k - np.log(2) / k * np.exp(-np.abs(a - b) * k)
    f1, b1 = soft(pitch['thigh_l'], pitch['thigh_r'], 14), -soft(-pitch['thigh_l'], -pitch['thigh_r'], 14); f2, b2 = soft(pitch['calf_l'], pitch['calf_r'], 14), -soft(-pitch['calf_l'], -pitch['calf_r'], 14)
    # the hem is held by the cloth itself: it opens less than the legs do
    f1 = np.where(f1 < 1, f1 * 1.02, f1); f2 = np.minimum(np.maximum(f2, f1 - 1.45), f1 + .1); b1 = np.where(b1 < 0, b1 * .9, b1); b2 = np.where(np.abs(b1) < .8, b1 * .4 + b2 * getattr(A, 'trail', .55), b2)         # trail: how far the back of a long skirt gives way to the lifted heel
    roll = np.arctan2(A.G[:, 0, 1, 0], A.G[:, 0, 0, 0])                 # the hip that is pushed out carries the coat with it, whatever the leg below does
    for s, sg in (('_r', 1), ('_l', -1)): pitch['thigh' + s + 'x'] = sg * soft(sg * pitch['thigh' + s + 'x'], sg * roll * 1.15, 60) + sg * rad(5.5) * np.clip(np.abs(roll) / rad(3.5), 0, 1)
    for i in range(A.n):
        A.G[i, BI['skirt_f_01']] = rotm(X, f1[i]); A.G[i, BI['skirt_f_02']] = rotm(X, f2[i]); A.G[i, BI['skirt_b_01']] = rotm(X, b1[i]); A.G[i, BI['skirt_b_02']] = rotm(X, b2[i])
        for s in 'lr': t = '_' + s; A.G[i, BI[f'skirt_{s}_01']] = rotm(Z, pitch['thigh' + t + 'x'][i]) @ rotm(X, pitch['thigh' + t][i] * .9 + (f1 + b1)[i] * .05); A.G[i, BI[f'skirt_{s}_02']] = rotm(Z, pitch['calf' + t + 'x'][i] * .6) @ rotm(X, (pitch['calf' + t] * .6 + (f2 + b2) * .2)[i])
    return A


# ------------------------------------------------------------------ mocap
def bvh(path):
    """names, parents, offsets, frames of global rotations and root positions (cm -> m)"""
    L = open(path).read().split('\n'); nm, pa, of, st, ch = [], [], [], [], []; i = 0; end = False
    while not L[i].startswith('MOTION'):
        a = L[i].split()
        if a and a[0] in ('ROOT', 'JOINT'): nm.append(a[1]); pa.append(st[-1] if st else -1); st.append(len(nm) - 1)
        elif a and a[0] == 'End': st.append(-9)
        elif a and a[0] == 'OFFSET' and st[-1] != -9: of.append([float(x) for x in a[1:]])
        elif a and a[0] == 'OFFSET': ch.append((st[-2], [float(x) for x in a[1:]]))
        elif a and a[0] == '}': st.pop()
        i += 1
    D = np.array([[float(x) for x in l.split()] for l in L[i + 3:] if l.strip()]); n = len(D); R = np.zeros((n, len(nm), 3, 3)); E = np.radians(D[:, 3:]).reshape(n, len(nm), 3)
    c, s = np.cos(E), np.sin(E); o, z = np.ones(n), np.zeros(n); m = lambda *r: np.stack([np.stack(q, -1) for q in r], -2)
    for j in range(len(nm)):
        Ry = m((c[:, j, 0], z, s[:, j, 0]), (z, o, z), (-s[:, j, 0], z, c[:, j, 0])); Rx = m((o, z, z), (z, c[:, j, 1], -s[:, j, 1]), (z, s[:, j, 1], c[:, j, 1])); Rz = m((c[:, j, 2], -s[:, j, 2], z), (s[:, j, 2], c[:, j, 2], z), (z, z, o)); l = Ry @ Rx @ Rz; R[:, j] = l if pa[j] < 0 else R[:, pa[j]] @ l
    of = np.array(of); ends = dict(ch); return nm, pa, of / 100, ends, R, D[:, :3] / 100


MAP = dict(pelvis='Hips', spine_01='Chest', spine_02='Chest2', spine_03='Chest4', neck_01='Neck', head='Head', clavicle='Collar', upperarm='Shoulder', lowerarm='Elbow', forearm_twist='Elbow', hand='Wrist', thigh='Hip', calf='Knee', foot='Ankle', ball='Toe')


def mocap(name, a, b, step=2, arms=1.):
    """retarget frames a..b of a 100STYLE file; returns Anim (at 60/step fps) and the raw hip path"""
    nm, pa, of, ends, R, P = bvh(RAW + name + '.bvh'); ix = {n: i for i, n in enumerate(nm)}; R, P = R[a:b:step], P[a:b:step]; F180 = np.diag([-1., 1, -1]); A = Anim(len(R)); leg = lambda s: abs(of[ix['LeftKnee']][1]) + abs(of[ix['LeftAnkle']][1]); k = ((H[BI['thigh_l']] - H[BI['foot_l']])[1]) / leg(0)
    # heading: the way the hips face on average, turned to -Z
    fwd = R[:, 0] @ np.array([0, 0, 1.]); h = np.arctan2(fwd[:, 0].mean(), fwd[:, 2].mean()); U = F180 @ rotm(Y, -h)
    kid = {'Collar': 'Shoulder', 'Shoulder': 'Elbow', 'Elbow': 'Wrist', 'Hip': 'Knee', 'Knee': 'Ankle'}
    for i, bn in enumerate(BONES):
        if bn in mh.LOOKING or bn.startswith('skirt') or bn[:4] in ('inde', 'midd', 'ring', 'pink', 'thum'): continue
        base = bn[:-2] if bn[-2:] in ('_l', '_r') else bn; src = MAP[base]; side = {'_l': 'Left', '_r': 'Right'}.get(bn[-2:], ''); j = ix[side + src]; C = I3
        if src in kid and src != 'Collar':
            ds = F180 @ of[ix[side + kid[src]]]; dt = (H[BI['hand' + bn[-2:]]] - H[BI['lowerarm' + bn[-2:]]]) if base in ('lowerarm', 'forearm_twist') else T[i] - H[i]; C = align(dt, ds)
            if src == 'Elbow': C = C
        if src == 'Wrist': C = align(H[i] - H[BI['lowerarm' + bn[-2:]]], F180 @ of[ix[side + 'Wrist']])
        A.G[:, i] = (U @ R[:, j] @ F180.T) @ C                 # their rest frame seen in ours, after our rest pose is lifted to theirs
    for f in range(A.n):
        for s in ('_l', '_r'): hand_children(A, f, s)
    path = (P - P[0]) @ U.T * k; A.P = np.c_[path[:, 0], P[:, 1] * k, path[:, 2]]; rest = P[:, 1].mean() * k; return A, k


def feet_floor(A):
    """lowest point of each sole per frame, and the ankles"""
    J = A.fk(); out = {}
    for s in ('_l', '_r'):
        a, b = BI['foot' + s], BI['ball' + s]; heel = np.array([0, -H[a][1], .055]); ball = np.array([H[b][0] - H[a][0], -H[a][1], H[b][2] - H[a][2]]); toe = np.array([0, -H[b][1], -.075])
        ph = J[:, a] + A.G[:, a] @ heel; pb = J[:, a] + A.G[:, a] @ ball; pt = J[:, b] + A.G[:, b] @ toe; out[s] = (ph, pb, pt, J[:, a])
    return out


def smooth_loop(x, k, loop=True):
    w = np.hanning(2 * k + 3)[1:-1]; w /= w.sum(); p = np.pad(x, [(k, k)] + [(0, 0)] * (x.ndim - 1), 'wrap' if loop else 'edge'); return np.stack([np.tensordot(w, p[i:i + 2 * k + 1], 1) for i in range(len(x))])


def loopit(A, m):
    """cross-fade the last m frames into the frames before the start; expects A to hold n+m frames; path drift handled by the caller"""
    n = A.n - m; t = sm(np.arange(m), -.5, m - .5); B = Anim(n); B.G, B.P = A.G[:n].copy(), A.P[:n].copy()
    B.G[:m] = blend(A.G[n:n + m], A.G[:m], np.repeat(t[:, None], NB, 1)); B.P[:m] = A.P[n:n + m] * (1 - t[:, None]) + A.P[:m] * t[:, None]; return B


def resample(A, n):
    """closed loop of A.n frames -> n frames"""
    q = quat(A.G); q = cont(q); x = np.arange(n) * A.n / n; i = np.floor(x).astype(int); t = (x - i)[:, None]; j = (i + 1) % A.n; B = Anim(n); B.G = blend(A.G[i], A.G[j], np.repeat(t, NB, 1)); B.P = A.P[i] * (1 - t) + A.P[j] * t; return B


def walk(name, lo, hi, stride=1., arms=1., pick=None, hipsway=1., lean=0., wide=1., secs=None):
    """best single cycle between frames lo..hi (60 fps), in place, feet locked to a constant speed. returns Anim at 30 fps and speed"""
    A, k = mocap(name, lo, hi, 1); ff = feet_floor(A); J = A.fk(); ank = J[:, BI['foot_l']]; vel = np.gradient(smooth_loop(ank, 3, False), axis=0) * 60; rel = ank[:, 2] - J[:, 0, 2]        # left foot furthest forward
    hits = [i for i in range(5, A.n - 5) if rel[i] == rel[i - 5:i + 6].min() and rel[i] < np.percentile(rel, 12)]; best = None
    for a, b in zip(hits, hits[1:]):
        if not 45 < b - a < 100 or a < 8 or b + 10 > A.n: continue
        d = A.P[b] - A.P[a]; head = abs(np.arctan2(d[0], -d[2])); err = np.abs(quat(A.G[b, :22]) * np.sign((quat(A.G[b, :22]) * quat(A.G[a, :22])).sum(-1, keepdims=True)) - quat(A.G[a, :22])).sum(); sp = np.linalg.norm(d[[0, 2]]) / (b - a) * 60; c = err + (abs(sp - pick) * 3 if pick else 0)
        if best is None or c < best[0]: best = (c, a, b, sp, head)
    c, a, b, sp, hd = best; n = b - a; m = 8; B = Anim(n + m); B.G, B.P = A.G[a:b + m].copy(), A.P[a:b + m].copy(); d = B.P[n] - B.P[0]; yaw = np.arctan2(-d[0], -d[2]); U = rotm(Y, -yaw); B.G = U @ B.G; B.P = (B.P - B.P[0] * [1, 0, 1]) @ U.T; d = B.P[n] - B.P[0]; B.P -= np.arange(n + m)[:, None] / n * d * [1, 0, 1]; B.P -= B.P.mean(0) * [1, 0, 1]; L = loopit(B, m); nf = int(round((secs or n / 60) * FPS)); L = resample(L, nf); dur = nf / FPS; sp = np.linalg.norm(d[[0, 2]]) / dur * stride
    if hipsway != 1: L.P[:, 0] *= hipsway
    mean = L.G.mean(0); u, _, v = np.linalg.svd(mean); mean = u @ v
    if arms != 1:
        for i in range(NB):
            if BONES[i][:-2] in ('clavicle', 'upperarm', 'lowerarm', 'forearm_twist', 'hand') or BONES[i][:4] in ('inde', 'midd', 'ring', 'pink', 'thum'): L.G[:, i] = blend(np.repeat(mean[i][None], nf, 0), L.G[:, i], np.full(nf, arms))
    level(L, 3., keep=10 if 'Old' in name else 0); lock(L, sp, stride, wide); print(f'{name}: frames {a+lo}-{b+lo}, {dur:.2f} s, loop error {c:.2f}, speed {sp:.3f} m/s'); return L, sp


def lock(L, speed, stride=1., wide=1.):
    """put the soles on the ground and make every planted foot travel back at exactly the walking speed"""
    n = L.n; t = np.arange(n) / FPS; dur = n / FPS; J = L.fk(); hips0 = L.P.copy(); tg = {}
    f = feet_floor(L); low = min(np.minimum.reduce([f[s][0][:, 1], f[s][1][:, 1], f[s][2][:, 1]]).min() for s in ('_l', '_r'))
    for s in ('_l', '_r'):
        ph, pb, pt, an = f[s]; h = np.minimum(ph[:, 1], np.minimum(pb[:, 1], pt[:, 1])); an = an.copy(); an[:, 2] = (an[:, 2] - L.P[:, 2]) * stride + L.P[:, 2]; an[:, 0] *= wide
        # ground-contact height: subtract the slowly varying floor error, keep swing clearance
        an[:, 1] -= h; swing = np.clip(h - np.percentile(h, 35), 0, 1); an[:, 1] += smooth_loop(swing, 1) * (.6 + .4 * stride)
        # the sole point that carries the weight: heel until the ball is lower, then the ball
        off_h, off_b = (ph - f[s][3])[:, 2], (pb - f[s][3])[:, 2]; ball = sm(ph[:, 1] - pb[:, 1], -.006, .006); z = an[:, 2]; dt = 1 / FPS; nx = (np.arange(n) + 1) % n
        step = speed * dt - (1 - ball) * (off_h[nx] - off_h) - ball * (off_b[nx] - off_b); cz = (z[nx] - z + (speed * dt - step)) / dt; st = (smooth_loop(cz, 1) > speed * .45) & (swing < .035)
        c = smooth_loop(st.astype(float), 1); st = c > .5; i0 = max((i for i in range(n) if st[i] and not st[i - 1]), key=lambda i: next(k for k in range(n + 1) if k == n or not st[(i + k) % n])); run = 0
        while run < n and st[(i0 + run) % n]: run += 1
        ids = (i0 + np.arange(run)) % n; zz = z[ids]; want = np.r_[0, np.cumsum(step[ids[:-1]])]; want += np.median(zz - want); xoff = np.median(an[ids, 0]); dz, dx = np.zeros(n), np.zeros(n); dz[ids] = want - zz; dx[ids] = xoff - an[ids, 0]
        rest = [(i0 + run + i) % n for i in range(n - run)]; q = len(rest); a_, b_ = ids[-1], ids[0]
        for i, r in enumerate(rest): u = sm((i + 1) / (q + 1), 0, 1); dz[r] = dz[a_] * (1 - u) + dz[b_] * u; dx[r] = dx[a_] * (1 - u) + dx[b_] * u
        an[:, 2] += dz; an[:, 0] += dx; tg[s] = (an, L.G[:, BI['foot' + s]].copy(), L.G[:, BI['ball' + s]].copy(), ids)
    # hips low enough for both legs to reach
    l = np.linalg.norm(H[BI['calf_l']] - H[BI['thigh_l']]) + np.linalg.norm(H[BI['foot_l']] - H[BI['calf_l']]); drop = np.zeros(n)
    for s in ('_l', '_r'):
        hp = L.P + np.einsum('fij,j->fi', L.G[:, 0], OFF[BI['thigh' + s]]); d = tg[s][0] - hp; r = np.sqrt(np.maximum((l * .993) ** 2 - d[:, 0] ** 2 - d[:, 2] ** 2, .01)); drop = np.maximum(drop, (hp[:, 1] - tg[s][0][:, 1]) - r)
    L.P[:, 1] -= smooth_loop(np.maximum.reduce([np.roll(drop, k) for k in (-1, 0, 1)]), 1) if drop.max() > 0 else 0
    pl = J[:, [BI['calf_l'], BI['calf_r']]]
    for s in ('_l', '_r'):
        an, fr, bl, ids = tg[s]; a, b, c = BI['thigh' + s], BI['calf' + s], BI['foot' + s]; pole = smooth_loop(np.einsum('fij,j->fi', (L.G[:, a] + L.G[:, b]) / 2, np.array([0, 0, -1.])), 1); leg_ik(L, s, an, fr, pole); L.G[:, BI['ball' + s]] = bl
    settle(L); return L


def settle(L):
    """toes never go below the ground: bend them"""
    f = feet_floor(L)
    for s in ('_l', '_r'):
        b = BI['ball' + s]; pt = f[s][2]
        for i in np.nonzero(pt[:, 1] < -.002)[0]: L.G[i, b] = rotm(X, np.arcsin(np.clip(-pt[i, 1] / .08, 0, .6))) @ L.G[i, b]


def level(A, pitch=2., keep=0.):
    """the capture suit's head sensor sits forward of true: bring the mean gaze to a natural level"""
    for b, k in (('neck_01', .5), ('head', 1.)):
        d = (A.G[:, BI['head']] @ np.array([0, 0, -1.])).mean(0); now = np.degrees(np.arctan2(-d[1], -d[2])); A.carry(b, np.repeat(rotm(X, rad((now - pitch - keep) * k))[None], A.n, 0))
    return A


def slip(L, speed):
    """furthest a sole point drifts over the ground while it is within 3 mm of it, metres, from the finished clip"""
    f = feet_floor(L); worst = 0
    for s in ('_l', '_r'):
        for p in f[s][:2]:
            lowest = np.minimum(f[s][0][:, 1], f[s][1][:, 1]); on = (p[:, 1] < lowest + .003) & (lowest < .006); i0 = next((i for i in range(L.n) if not on[i]), 0); acc = 0
            for k in range(L.n):
                i, j = (i0 + k) % L.n, (i0 + k + 1) % L.n
                acc = acc + p[j, 2] - p[i, 2] - speed / FPS if on[i] and on[j] else 0; worst = max(worst, abs(acc))
    return worst


def idle(name, lo, seconds, feet=True, still=1.):
    """a loop from a standing take, feet planted where they stand on average"""
    n = int(seconds * FPS); m = 24; A, k = mocap(name, lo, lo + 2 * (n + m), 2); A.P -= A.P.mean(0) * [1, 0, 1]; L = loopit(A, m); f = feet_floor(L)
    for s in ('_l', '_r'):
        ph, pb, pt, an = f[s]; R = L.G[:, BI['foot' + s]]; u, _, v = np.linalg.svd(R.mean(0)); R0 = u @ v; fw = R0 @ np.array([0, 0, -1.]); R0 = rotm(Y, np.arctan2(-fw[0], -fw[2])); a = np.median(an, 0); a[1] = H[BI['foot_l']][1]; pole = R0 @ np.array([0, 0, -1.]); L.__dict__.setdefault('tg', {})[s] = (np.repeat(a[None], n, 0), np.repeat(R0[None], n, 0), pole)
    l = np.linalg.norm(H[BI['calf_l']] - H[BI['thigh_l']]) + np.linalg.norm(H[BI['foot_l']] - H[BI['calf_l']]); drop = np.zeros(n) - 9
    for s in ('_l', '_r'): hp = L.P + np.einsum('fij,j->fi', L.G[:, 0], OFF[BI['thigh' + s]]); d = L.tg[s][0] - hp; r = np.sqrt((l * .994) ** 2 - d[:, 0] ** 2 - d[:, 2] ** 2); drop = np.maximum(drop, hp[:, 1] - d[:, 1] * 0 - L.tg[s][0][:, 1] - r)
    L.P[:, 1] -= smooth_loop(drop, 3)
    for s in ('_l', '_r'): leg_ik(L, s, *L.tg[s])
    return level(L)
