"""Clips for people in the temple: praying, reading, sweeping, playing the organ, lighting candles. A file of its own, so that nobody outside loads it.
python tools/assets/people/temple_clips.py && node tools/assets/people/pack.mjs artifacts/people/raw/temple.glb raw/m3/temple_clips.glb --clips   (not in public/: nothing of the temple goes into the public build yet)
All by inverse kinematics on the shared rig (motion.py). Lengths in metres for a figure of scale 1. What a hand holds has its place in the extras:
hold = {bone, position, quaternion} takes the thing's own frame to the bone's.
  book:  open, lying on its spine: +Y out of the pages, the spine along Z, the foot of the page towards +Z (the reader). Origin in the middle of the spine, on the cover side
  broom: the stick runs along -Y, from the fist at the origin to the brush on the floor at -`length`; the broad side of the brush faces Z
  taper: burns at +Y `length` from the fingers"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import motion as m
from motion import *
C = m.C; N = lambda *v: nrm(v)
def one(n, k): return path(n, k)[:, 0]
def frames(n, *keys): return path(n, dict(keys))
def frame(y, z): y = y / np.linalg.norm(y); z = z - y * (z @ y); z /= np.linalg.norm(z); return np.stack([np.cross(y, z), y, z], 1)
def held(A, bone, at, R, **k):
    """mean place of a thing (points (frames,3), rotations (frames,3,3)) in the frame of a bone, and how far it strays from that"""
    J = A.fk()[:, BI[bone]]; G = A.G[:, BI[bone]]; p = np.einsum('fji,fj->fi', G, at - J); Q = np.einsum('fji,fjk->fik', G, R); U, _, V = np.linalg.svd(Q.sum(0)); M = U @ V; print('   %s: strays %.0f mm, %.0f degrees' % (bone, 1000 * np.linalg.norm(p - p.mean(0), axis=1).max(), np.degrees(np.arccos(np.clip((np.einsum('fij,ij->f', Q, M) - 1) / 2, -1, 1))).max()))
    return dict(bone=bone, position=[round(float(x), 4) for x in p.mean(0)], quaternion=[round(float(x), 4) for x in quat(M[None])[0]], **k)


def pray(name, seed, lean, seat, feet, knees, at):
    n = 300; breath = osc(n, 3); A = seated(n, seed, seat=seat, knees=knees, feet=feet, lean=lean); bend(A, (breath * .9, 0, 0), (13 + breath * .3, 0, 0), (13 + one(n, {0: 0, .35: 3, .7: -1}), wob(n, 1.2, seed), wob(n, 1., seed + 5)))
    c0 = np.array(at) + np.c_[wob(n, .002, seed + 7), .004 * breath, 0 * breath]
    # fingers of both hands laid between one another, the right thumb over the left
    r, l = N(-.52, -.30, -.80), N(.52, -.34, -.78); arm_ik(A, '_r', c0 + [.052, .012, .070], r, N(-.80, -.05, .55), (.9, -.6, .5), .04); arm_ik(A, '_l', c0 + [-.052, .000, .072], l, N(.80, -.10, .55), (.9, -.6, .5), .04)
    for s in ('_r', '_l'): fingers(A, s, [(42, 44, 18), (44, 46, 20), (46, 46, 20), (46, 44, 20)], (12, 12, 10), spread=5)
    put(name, A, seat=seat)


def read():
    n = 300; A = seated(n, 5, seat=.44, lean=9); breath = osc(n, 3); lines = one(n, {0: -4, .10: 4, .13: -4, .24: 4, .27: -4, .38: 4, .41: -3, .50: 0, .60: 2, .68: 4, .72: -4, .84: 4, .87: -4, .97: 3})
    bend(A, (breath * .7, 0, 0), (12, 0, 0), (17 + one(n, {0: 0, .45: 4, .6: 0}), lines * .5, 0)); book = np.array([0, .735, -.315]) + np.c_[0 * breath, .003 * breath, 0 * breath]; tilt = rotm(X, rad(38)); R = np.repeat(tilt[None], n, 0)          # leans towards the reader
    up, foot = tilt @ Y, tilt @ Z; arm_ik(A, '_l', book - up * .030 + foot * .050 + np.array([-.105, 0, 0]), nrm(N(.80, 0, 0) - foot * .50), up, (.85, -.8, .4), .04); fingers(A, '_l', [(14, 18, 10), (12, 16, 10), (12, 16, 10), (16, 20, 12)], (34, 8, 6), spread=5)
    # the right hand holds the other edge. A French book: it lifts the right leaf and lays it over to the left, between 5.0 and 6.4 s
    e = book - up * .016 + foot * .045 + np.array([.135, 0, 0]); k = lambda *q: path(n, dict(q)); off = k((0, (0, 0, 0)), (.46, (0, 0, 0)), (.50, (-.012, .022, .01)), (.555, (-.085, .105, .02)), (.61, (-.185, .045, .02)), (.64, (-.165, .055, .02)), (.70, (0, 0, 0)))
    turn_ = one(n, {0: 0, .46: 0, .52: 1, .62: 1, .70: 0})[:, None]; d = nrm(N(-.72, 0, 0) - foot * .62) * (1 - turn_) + N(-.80, -.25, -.55) * turn_; p = up * (1 - turn_) + N(-.25, -.92, .1) * turn_; mid = np.exp(-((turn_ - .5) / .28) ** 2) * np.array([-.9, 0, .25]); p = p + mid; p /= np.linalg.norm(p, axis=1)[:, None]; d /= np.linalg.norm(d, axis=1)[:, None]
    arm_ik(A, '_r', e + off, d, p, (.85, -.8, .4), .04); fingers(A, '_r', [(18, 20, 10), (18, 20, 12), (20, 22, 12), (24, 24, 14)], (26, 8, 8), spread=3); put('sit_read', A, seat=.44, page=[5.0, 6.1], hold=held(A, 'hand_l', book, R, width=.24, height=.17))


LONG = 1.18          # from the upper fist to the floor along the stick
def broom(A, hand, tip):
    """both hands on a birch broom: the stick is fixed in the right fist, and the left holds it lower down"""
    n = A.n; u = tip - hand; u /= np.linalg.norm(u, axis=1)[:, None]; want = N(-.62, -.10, -.78); d = want - u * (u @ want)[:, None]; d /= np.linalg.norm(d, axis=1)[:, None]; pl = np.cross(u, d); pl *= np.sign(pl @ np.array([-.3, 0, 1.]))[:, None]; d0, n0 = c.PALM['_r']
    grip = hand - d * .078 - pl * .026; arm_ik(A, '_r', grip, d, pl, (1., -.30, .55), .08); fingers(A, '_r', FIST, (24, 22, 16)); low = hand + u * .44; w2 = N(.72, -.15, -.65); e = w2 - u * (u @ w2)[:, None]; e /= np.linalg.norm(e, axis=1)[:, None]; q = np.cross(u, e); q *= np.sign(q @ np.array([.2, -.2, 1.]))[:, None]
    arm_ik(A, '_l', low - e * .078 - q * .026, e, q, (.9, -.7, .4), .05); fingers(A, '_l', GRIP, (22, 20, 16)); J = A.fk(); at = J[:, BI['hand_r']] + d * .078 + pl * .026
    return held(A, 'hand_r', at, np.stack([frame(-u[f], np.array([1., 0, 0])) for f in range(n)]), length=LONG)


def stroke(ph, reach=1.):
    """the brush: along the floor from the right to the left and a little ahead, back through the air"""
    x = path(len(ph), {0: .30 * reach, .56: -.36 * reach})[:, 0]; lift = .055 * np.clip(np.sin(np.pi * np.clip((ph - .60) / .36, 0, 1)), 0, 1); return x, lift


FEET = {'_r': (.15, .10, 22), '_l': (.13, -.15, 6)}
def sweep():
    n = 78; ph = (np.arange(n) / n * 2) % 1; big = 1 - .22 * (np.arange(n) >= n // 2); x = path(n, {0: .28, .27: -.36, .5: .22, .77: -.28})[:, 0]; lift = .06 * np.clip(np.sin(np.pi * np.clip((ph - .60) / .36, 0, 1)), 0, 1)
    A = stand(n, 11, .004, FEET, .030); s_ = -x / .32; A.P[:, 0] += .030 * -s_; plant(A, FEET); bend(A, (15 + 2 * s_, -13 * s_, 0), (6, 0, 0), (9, -4 * s_, 0)); tip = np.c_[x, .012 + lift, -.62 - .05 * np.cos(x * 4)]; hand = np.c_[.10 + .16 * x, 1.17 - .02 * s_, -.30 + 0 * x]; u = tip - hand; hand = tip - u / np.linalg.norm(u, axis=1)[:, None] * LONG
    put('sweep_birch', A, hold=broom(A, hand, tip))


def step():
    n = 36; t = np.arange(n) / (n - 1); go = .34 * sm(t, .12, .88); A = Anim(n); A.P[:, 1] -= .030 + .010 * np.sin(np.pi * t); tip = np.c_[.28 + 0 * t, .012 + .05 * np.sin(np.pi * t), -.62 - .05 * np.cos(1.1) + 0 * t]; hand = np.c_[.145 + 0 * t, 1.18 + 0 * t, -.30 + 0 * t]; u = tip - hand; hand = tip - u / np.linalg.norm(u, axis=1)[:, None] * LONG
    A.P[:, 0] += -.028 * np.sin(TAU * t); bend(A, (13, 11 - 4 * np.sin(np.pi * t), 0), (6, 0, 0), (9, 3, 0))
    for s, sg, a, b in (('_r', 1, .06, .50), ('_l', -1, .46, .94)):
        x, z, o = FEET[s]; R = rotm(Y, -rad(o) * sg); w = sm(t, a, b); up = .055 * np.sin(np.pi * np.clip((t - a) / (b - a), 0, 1)); tg = np.c_[np.full(n, sg * x), H[BI['foot_r']][1] + up, H[BI['foot_r']][2] + z - .34 * w + go]; tilt = 14 * np.sin(TAU * np.clip((t - a) / (b - a), 0, 1)); leg_ik(A, s, tg, np.stack([R @ rotm(X, -rad(v)) for v in tilt]), R @ np.array([0, 0, -1.]))
    put('sweep_step', A, forward=.34, travel=[round(float(v), 3) for v in go[::5]] + [.34], hold=broom(A, hand, tip))          # travel: how far the figure has been moved by the game, every 1/6 s


def organ():
    n = 360; r = np.random.default_rng(8); A = seated(n, 13, seat=.52, lean=7, feet=((.10, -.40), (.10, -.42)), back=0.); lx = smooth_loop(path(n, {0: -.17, .14: -.23, .3: -.14, .46: -.25, .62: -.12, .8: -.20}), 6)[:, 0]; rx = smooth_loop(path(n, {0: .15, .10: .20, .24: .11, .38: .24, .52: .15, .68: .29, .84: .18}), 6)[:, 0]
    bend(A, (2.5 * osc(n, 2), 0, (lx + rx) * 14), (7, 0, 0), (9 + 3 * osc(n, 2, .1), (lx + rx) * 60, 2 * osc(n, 1))); J = A.fk(); z = -.50 + .05
    for s, sg in (('_r', 1), ('_l', -1)):          # feet find the pedals: heel low, one after the other
        q = smooth_loop(path(n, {0: .10, .2: .04, .4: .15, .6: .07, .8: .13} if sg > 0 else {0: .12, .17: .16, .37: .05, .55: .12, .78: .04}), 5)[:, 0]; press = np.clip(osc(n, 5, 0 if sg > 0 else .5), 0, 1); R = np.stack([rotm(X, -rad(4 + 9 * v)) for v in press]); leg_ik(A, s, np.c_[sg * q, H[BI['foot_r']][1] + .055 - .018 * press, np.full(n, -.40)], R, np.array([sg * .15, .75, -1.]))
    for s, sg, x in (('_r', 1, rx), ('_l', -1, lx)):
        beat = np.zeros((n, 4)); i = 0
        while i < n - 12: k = int(r.integers(9, 26)); f = r.choice(4, 2, replace=False); w = np.hanning(k + 6); q = np.arange(i, i + k + 6) % n; beat[q[:, None], f] = np.maximum(beat[q[:, None], f], w[:, None]); i += k
        dip = beat.max(1); arm_ik(A, s, np.c_[x, .74 + .078 - .010 * dip, np.full(n, z + .115)], N(-sg * .10, -.22, -1), N(0, -1, .18), (.75, -1, .2), .03); fingers(A, s, np.stack([np.stack([24 + 15 * beat[:, j], 26 - 4 * beat[:, j], np.full(n, 14.)], 1) for j in range(4)], 1), (-8, 10, 8), spread=5)
    put('play_organ', A, seat=.52, keys=.74, ahead=.50)


def taper():
    n = 180; A = stand(n, 21, .006, {'_r': (.12, -.06, 6), '_l': (.11, .06, 8)}); L = .30; w = one(n, {0: 0, .08: 0, .32: 1, .62: 1, .88: 0, .96: 0})[:, None]; bend(A, (1 + 3 * w[:, 0], -7 * w[:, 0], 0), (0, 2 * w[:, 0], 0), (6 - 15 * w[:, 0], 5 * w[:, 0], 0)); flame = np.array([.06, 1.60, -.56])
    v0, v1 = N(-.10, .93, -.35), N(-.14, .62, -.77); u = v0 * (1 - w) + v1 * w; u /= np.linalg.norm(u, axis=1)[:, None]; rest = np.array([.13, 1.12, -.30]); hand = rest * (1 - w) + (flame - v1 * L) * w; hand[:, 1] += .02 * np.sin(np.pi * w[:, 0])
    want = N(-.86, .12, -.5); d = want - u * (u @ want)[:, None]; d /= np.linalg.norm(d, axis=1)[:, None]; pl = np.cross(u, d); pl *= np.sign(pl @ np.array([-.4, 0, 1.]))[:, None]; arm_ik(A, '_r', hand - d * .105 - pl * .024, d, pl, (.8, -1., .25), .22); fingers(A, '_r', [(44, 48, 22), (48, 52, 24), (56, 56, 30), (60, 58, 32)], (22, 22, 14))
    # the other hand shields the flame on the way, and comes down while the right one reaches
    J = A.fk(); low = J[:, BI['upperarm_l']] + np.array([-.05, -.49, -.09]); g_ = one(n, {0: 1, .06: 1, .22: 0, .74: 0, .92: 1})[:, None]; sh = rest + v0 * L + np.array([-.105, -.055, .02]); dl = N(.35, .85, -.4) * g_ + N(.06, -.95, -.28) * (1 - g_) + np.array([0, 0, -.9]) * np.exp(-((g_ - .5) / .3) ** 2); pl_ = N(.9, -.2, .3) * g_ + N(.96, 0, .25) * (1 - g_)
    arm_ik(A, '_l', sh * g_ + low * (1 - g_) + np.array([-.05, 0, -.10]) * np.exp(-((g_ - .5) / .3) ** 2), dl / np.linalg.norm(dl, axis=1)[:, None], pl_ / np.linalg.norm(pl_, axis=1)[:, None], (.8, -.9, .4), .05); fingers(A, '_l', [(14, 16, 8), (16, 18, 10), (18, 20, 12), (20, 22, 12)], (6, 8, 8))
    J = A.fk(); put('stand_taper', A, lit=2.6, flame=[round(float(v), 3) for v in flame], hold=held(A, 'hand_r', J[:, BI['hand_r']] + d * .105 + pl * .024, np.stack([frame(u[f], np.array([0, 0, 1.])) for f in range(n)]), length=L))


pray('sit_pray', 3, 24, .44, ((.17, -.38), (.16, -.35)), (.19, .18), (0, .665, -.345)); pray('sit_pray_woman', 9, 15, .44, ((.10, -.40), (.09, -.37)), (.11, .11), (0, .685, -.255)); read(); sweep(); step(); organ(); taper()
for k, d in C.items():
    A = d.pop('A'); f = feet_floor(A); low = min(f[s][i][:, 1].min() for s in f for i in range(3)); jump = np.degrees(2 * np.arccos(np.clip(np.abs((d['R'][1:] * d['R'][:-1]).sum(-1)), 0, 1))).max(); seam = np.degrees(2 * np.arccos(np.clip(np.abs((d['R'][0] * d['R'][-1]).sum(-1)), 0, 1))).max(); print(f'{k:15s} {A.n:4d} frames, lowest sole {low * 1000:4.0f} mm, fastest joint {jump:4.1f} degrees a frame, end to start {seam:4.1f}')
glb.write(mh.ROOT + '/artifacts/people/raw/temple.glb', [], H, clips=C)
