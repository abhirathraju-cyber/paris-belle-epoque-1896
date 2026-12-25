"""A walk built from the measures of normal gait, not shaped by hand from a capture. The sole decides: heel strike, rolling over heel and ball, push off, each at exactly the walking speed, so nothing slides.
Hips, height and the way of the foot through the air are then fitted so that hip, knee and ankle pass through the published values: hip about 30 degrees forward and 10 back, knee near straight at heel strike, 18 to 20 in loading, some 5 before push off, 60 to 65 in swing,
ankle about 10 either way and 20 at push off; heels 2 to 12 cm apart, toes about 7 degrees out, some 110 steps a minute for men (summaries of D. A. Winter, The Biomechanics and Motor Control of Human Gait, 1991: the checkpoints, not his full table).
Phase 0: the left heel meets the ground. Pelvis and chest turn against each other, the head stays calm."""
import numpy as np
import mh
from mh import BI, rotm
from clips import Anim, H, FPS, X, Y, Z, leg_ik, feet_floor, settle, rad
TAU = 2 * np.pi
table = lambda *a: (lambda p, k=[]: (k or k.append(__import__('scipy.interpolate', fromlist=['x']).PchipInterpolator(*a)) or k)[0](p))          # scipy only when a walk is made: Blender has none
KNEE = table(np.r_[0, .06, .14, .24, .38, .50, .60, .72, .84, .94, 1], [5, 12, 19, 13, 5, 12, 38, 63, 40, 7, 5])
THIGH = table(np.r_[0, .12, .30, .52, .62, .75, .86, .94, 1], [24, 19, 2, -14, -7, 13, 25, 26, 24])          # the thigh against the plumb line
FOOT = table(np.r_[0, .08, .34, .42, .50, .55, .60, .65, .74, .84, .92, .97, 1], [19, 0, 0, -6, -22, -40, -62, -64, -40, -8, 11, 19, 19])          # the sole against the ground, toe up above nought
STANCE = .60
TIP = lambda p: rad(48) * np.clip((p - .49) / .11, 0, 1) ** 1.6          # at the last the ball leaves the ground too and the foot turns over the tip of the toes
MID = np.array([.70, .78, .86, .93])


def gait(speed, secs, width=.10, toe=7., hip=5., chest=5., roll=4., side=.022, lean=2., heel=1.):
    """an Anim of one stride. width: metres between the heels; toe: degrees out"""
    from scipy.optimize import least_squares; from scipy.interpolate import CubicSpline
    n = int(round(secs * FPS)); t = np.arange(n) / n; stride = speed * secs; h = H[BI['foot_r']]; b = H[BI['ball_r']]; ho = np.array([-h[1], .055]); bo = np.array([-h[1], b[2] - h[2]])          # heel and ball from the ankle: height, back
    pit = lambda p: rad(FOOT(p % 1)) * heel
    def rot(o, a):          # toe up by a: a point in front (z < 0) rises
        return o[0] * np.cos(a) - o[1] * np.sin(a), o[1] * np.cos(a) + o[0] * np.sin(a)
    l1, l2 = np.linalg.norm(H[BI['calf_r']] - H[BI['thigh_r']]), np.linalg.norm(h - H[BI['calf_r']]); hx = H[BI['thigh_r']][0]; dhip = H[BI['thigh_r']] - H[0]
    big = min(1., stride / 1.45) ** .8; want_t = lambda p: THIGH(p % 1) * big + 2 * (1 - big); want_k = lambda p: KNEE(p % 1) * (.88 + .12 * big)
    def pelvis(q):
        a = TAU * t; low, ph, _, bob = q[:4]; P = np.zeros((n, 3)); P[:, 1] = H[0][1] - low - bob * np.cos(2 * (a - ph)); P[:, 0] = -side * np.sin(a - .10); R = np.stack([rotm(Y, -rad(hip) * np.cos(x)) @ rotm(Z, -rad(roll) * np.sin(x + .25)) for x in a]); return P, R
    def foot(q, s):
        """ankle (x, y, z) and pitch for one side"""
        ahead = q[2]; sg = 1 if s == '_r' else -1; p = (t + (.5 if sg > 0 else 0)) % 1; a = pit(p); an = np.zeros((n, 3)); yaw = rad(toe)
        def stance(p, a):
            hy, hz = rot(ho, a); by, bz = rot(bo, a); z0 = -ahead + p * stride; zb = z0 + (bo[1] - ho[1]); up = a >= 0; r = np.where(up, 0, TIP(p)); return np.where(up, -hy, .072 * np.sin(r) - by), np.where(up, z0 - hz, zb - .072 * (1 - np.cos(r)) - bz) + ho[1]
        y, z = stance(p, a); P, R = pelvis(q); hp = P + R @ (H[BI['thigh' + s]] - H[0])
        # swing: a smooth path from where the foot leaves the ground, at the speed it leaves with, to where it comes down; its four points between are fitted to the angles of the leg
        e = [.05, .025, 0.]; pa = np.array([STANCE - x for x in e]); pb = np.array([0., .025, .05]); ya, za = stance(pa, pit(pa)); yb, zb = stance(pb, pit(pb)); m = np.array(q[4:12]); k = np.r_[pa, MID, 1 + pb]; dz = zb[0] - za[2]
        sy, sz = CubicSpline(k, np.r_[ya, m[:4], yb]), CubicSpline(k, np.r_[za, za[2] + m[4:] * dz, zb]); u = np.clip((p - STANCE) / (1 - STANCE), 0, 1); sw = p > STANCE
        tip = rot(np.array([-h[1], b[2] - h[2] - .075]), a)[0]; low_ = np.minimum(np.minimum(rot(ho, a)[0], rot(bo, a)[0]), np.where(p > .76, tip, 9.)); y = np.where(sw, sy(p), y); z = np.where(sw, sz(p), z); over = np.where(sw, np.maximum(0, .012 * np.clip(np.minimum(u / .15, (1 - u) / .12), 0, 1) - low_ - y), 0)
        an[:, 0] = sg * (width / 2 + .012 * np.sin(np.pi * u)); an[:, 1] = y; an[:, 2] = z; return an, a, yaw * -sg, P, R, over
    def angles(q):
        out = []
        for s in ('_l', '_r'):
            an, a, yw, P, R, over = foot(q, s); d0 = H[BI['thigh' + s]] - H[0]; hp = P + R @ d0; v = an - hp; L = np.linalg.norm(v, axis=1); c = (l1 * l1 + l2 * l2 - np.minimum(L, l1 + l2 - 1e-4) ** 2) / (2 * l1 * l2); kn = np.pi - np.arccos(np.clip(c, -1, 1)); th = np.arctan2(-v[:, 2], -v[:, 1]) + np.arcsin(np.clip(l2 * np.sin(kn) / L, -1, 1)); out.append((np.degrees(kn), np.degrees(th), np.maximum(0, L - (l1 + l2) * .9985), over))
        return out
    p = [(t) % 1, (t + .5) % 1]
    def miss(q): return np.concatenate([np.r_[(o[0] - want_k(p[i])) * 1., (o[1] - want_t(p[i])) * .7, o[2] * 4000, o[3] * 3000, .8 * np.diff(np.r_[o[0], o[0][:2]], 2), .8 * np.diff(np.r_[o[1], o[1][:2]], 2)] for i, o in enumerate(angles(q))])
    m0 = [.24, .19, .12, .11, .27, .55, .82, .97]; q = least_squares(miss, [.025, .3, stride * .25, .015] + m0, bounds=([-.02, -1.2, .1, .004] + [.09] * 4 + [0.] * 4, [.09, 1.6, .6, .03] + [.4] * 4 + [1.2] * 4)).x
    A = Anim(n); P, R = pelvis(q); A.P[:] = P; a = TAU * t
    A.carry('pelvis', R); one = np.cos(a)
    # back: from the turn of the hips to that of the shoulders, over three joints; the head looks straight on
    for b_, k in (('spine_01', 1 / 3), ('spine_02', 1 / 3), ('spine_03', 1 / 3)): A.carry(b_, np.stack([rotm(Y, rad((hip + chest) * np.cos(x - .12)) * k) @ rotm(Z, rad(roll * 1.25 * np.sin(x + .25)) * k) @ rotm(X, -rad(lean) * k) for x in a]))
    A.carry('neck_01', np.stack([rotm(Y, -rad(chest * .5) * np.cos(x - .12)) for x in a])); A.carry('head', np.stack([rotm(Y, -rad(chest * .5) * np.cos(x - .12)) for x in a]))
    for s in ('_l', '_r'):
        an, pi_, yw = foot(q, s)[:3]; F = np.stack([rotm(Y, yw) @ rotm(X, x) for x in pi_]); leg_ik(A, s, an, F, rotm(Y, yw * .6) @ np.array([0, 0, -1.])); pp = (t + (.5 if s == '_r' else 0)) % 1
        flat = np.clip(-pi_ - np.where(pp < STANCE, TIP(pp), rad(48)), 0, rad(38)) * np.clip((.70 - pp) / .06, 0, 1); A.G[:, BI['ball' + s]] = np.stack([F[i] @ rotm(X, flat[i]) for i in range(n)])          # the toes stay on the ground while the heel rises
    settle(A); return A, q
