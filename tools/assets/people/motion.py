"""Every clip in people-clips.glb. python motion.py -> artifacts/people/raw/clips.glb. Speeds are for scale 1."""
import numpy as np, sys
import clips as c, glb, mh
import gait as gait_
from clips import *
C = {}
TAU = 2 * np.pi


def gaze(A, name):
    """eyes jump from place to place and rest there, lids follow them and blink every few seconds. Short loops only keep the lids at rest"""
    import zlib
    r = np.random.default_rng(zlib.crc32(name.encode())); n = A.n; yaw, pit, shut = np.zeros(n), np.zeros(n), np.zeros(n); wide = 4. if name.startswith(('read', 'waiter_s', 'sit_sip')) else 13.
    if n >= 100:
        i = 0; y = p = 0.
        while i < n - 8:
            k = int(r.integers(14, 52)); yaw[i:i + k] = y; pit[i:i + k] = p; i += k; y, p = r.uniform(-wide, wide), r.uniform(-5, 3)
        yaw[-8:] = 0; pit[-8:] = 0; i = int(r.integers(12, 40))
        while i < n - 10: shut[i:i + 6] = [.45, 1, 1, .7, .35, .12]; i += int(r.integers(55, 125)) if r.random() > .15 else 9
    h = BI['head']
    for f in range(n):
        for s in ('_l', '_r'): A.G[f, BI['eye' + s]] = A.G[f, h] @ rotm(Y, -rad(yaw[f])) @ rotm(X, rad(pit[f])); A.G[f, BI['lid' + s]] = A.G[f, h] @ rotm(X, -rad(0 - pit[f] * .55 + (36 + pit[f] * .5) * shut[f]))
    return A


def put(name, A, **ex):
    gaze(A, name); skirts(A); q = cont(quat(A.local())); C[name] = dict(R=q, P=A.P.copy(), fps=FPS, extras={'seconds': round(A.n / FPS, 3), **ex}); C[name]['A'] = A; return A


def relax(A, r=RELAX, l=RELAX_L):
    fingers(A, '_r', r, (22, 16, 14), 16.); fingers(A, '_l', [tuple(1.1 * x for x in q) for q in l], (20, 18, 16), 16.)          # spread above nought closes the fan of the scanned hand (8 below nought had opened it); return A


ARM = lambda s: [i for i, b in enumerate(BONES) if b.endswith(s) and b[:4] in ('clav', 'uppe', 'lowe', 'fore', 'hand', 'inde', 'midd', 'ring', 'pink', 'thum')]
def gait(A, hip=4., sh=5., drop=2.2, steady=.6, right=1., left=1., bend_l=0., bend_r=0., low=.003, bob=0., sway=0., lift=0.):
    """weight for a walk (phase 0 = left foot furthest forward): hips turn with the leading leg, shoulders against them, the free side of the
    hips drops, the head stays level, and the two arms do not mirror each other. The feet stay exactly where they were.
    low: the hips sit lower, so the knees give; bob: they sink as the weight comes on to the heel and rise over the standing leg; sway: they move over that leg; lift: the foot that leaves the ground is picked up by a bent knee, toe down"""
    a = TAU * np.arange(A.n) / A.n; J = A.fk(); keep = {s: (J[:, BI['foot' + s]].copy(), A.G[:, BI['foot' + s]].copy(), A.G[:, BI['ball' + s]].copy()) for s in ('_l', '_r')}; one = lambda M: (lambda u, _, v: u @ v)(*np.linalg.svd(M.mean(0)))
    c, d = np.cos(a), np.sin(a - .35)
    A.carry('pelvis', np.stack([rotm(Y, -rad(hip * c[f])) @ rotm(Z, -rad(drop * d[f])) for f in range(A.n)])); A.P[:, 1] -= low + bob * np.cos(2 * (a - .32)); A.P[:, 0] -= sway * np.sin(a - .15)
    bend(A, (0, -(hip + sh) * c, -drop * 1.3 * d), (0, sh * c, drop * .3 * d)); h = BI['head']; A.G[:, h] = blend(A.G[:, h], np.repeat(one(A.G[:, h])[None], A.n, 0), np.full(A.n, steady))
    for s, k, b in (('_r', right, bend_r), ('_l', left, bend_l)):
        for i in ARM(s): A.G[:, i] = blend(np.repeat(one(A.G[:, i])[None], A.n, 0), A.G[:, i], np.full(A.n, k)) if k <= 1 else A.G[:, i]
        if b: A.carry('lowerarm' + s, np.repeat(rotm(X, rad(b))[None], A.n, 0))
    for s, at in (('_l', .735), ('_r', .235)):
        ank, ft, bl = keep[s]
        if lift: u = np.exp(-((((np.arange(A.n) / A.n - at + .5) % 1) - .5) / .05) ** 2); ank = ank + np.c_[0 * u, lift * u, lift * .35 * u]; R = np.stack([rotm(X, -rad(lift * 230 * x)) for x in u]); ft = R @ ft; bl = R @ bl
        leg_ik(A, s, ank, ft); A.G[:, BI['ball' + s]] = bl
    return A


def leaning(A, a, b):
    J = A.fk(); v = J[:, BI[b]] - J[:, BI[a]]; return float(np.degrees(np.arctan2(-v[:, 2], v[:, 1])).mean())


def upright(A, chest=5., neck=17., gaze_=2.):
    """back and neck stand as straight as on a person who holds himself well; the captured walks stooped (chest 6 degrees, neck 8 to 16 further forward than the body at rest), and everybody looked tired. Degrees forward, measured from hip to nape and from nape to skull; before the arms are placed"""
    for _ in range(2):
        A.carry('spine_02', np.repeat(rotm(X, rad((leaning(A, 'spine_03', 'neck_01') - chest) * .5))[None], A.n, 0)); A.carry('spine_03', np.repeat(rotm(X, rad(leaning(A, 'spine_03', 'neck_01') - chest))[None], A.n, 0)); A.carry('neck_01', np.repeat(rotm(X, rad(leaning(A, 'neck_01', 'head') - neck))[None], A.n, 0))
        d = (A.G[:, BI['head']] @ np.array([0, 0, -1.])).mean(0); A.carry('head', np.repeat(rotm(X, rad(np.degrees(np.arctan2(-d[1], -d[2])) - gaze_))[None], A.n, 0))
    return A


def swing(A, amp=15., mid=3., elbow=(9., 11.), out=6., r=1., l=.88, sides=('_l', '_r'), lag=.03):
    """free arms of a walk: from the shoulder, against the legs, past the body and as far behind it as a relaxed man lets them go; the elbow gives on the way forward and points back, the hand trails. The captured arms moved ten degrees and hung before the body all the time.
    amp, mid: degrees either way and where the middle lies; elbow: least bend and how much more in front; out: away from the body"""
    ph = np.arange(A.n) / A.n
    for s in sides:
        sg = 1 if s == '_r' else -1; k = r if s == '_r' else l; c = np.cos(TAU * (ph - lag)) * sg; f = np.cos(TAU * (ph - lag - .06)) * sg; J = A.fk(); th = rad(mid + amp * k * c); ou = rad(out); sh = J[:, BI['upperarm' + s]]
        L1, L2 = (np.linalg.norm(H[BI[b + s]] - H[BI[a + s]]) for a, b in (('upperarm', 'lowerarm'), ('lowerarm', 'hand'))); el = rad(elbow[0] + elbow[1] * k * (.5 + .5 * f)); D = np.sqrt(L1 * L1 + L2 * L2 + 2 * L1 * L2 * np.cos(el))
        d = np.c_[sg * np.sin(ou) * np.ones(A.n), -np.cos(ou) * np.cos(th), -np.cos(ou) * np.sin(th)]; fore = th + el * .62; w = th + el * .55 - rad(4) * np.sin(TAU * (ph - lag)) * sg
        point = np.c_[-sg * .05 * np.ones(A.n), -np.cos(w), -np.sin(w)]; point /= np.linalg.norm(point, axis=1, keepdims=True); arm_ik(A, s, sh + d * D[:, None], point, nrm([-sg * .95, 0, .28]), (.22, 0, 1.))
    return A


def osc(n, k=1, ph=0.): return np.sin(TAU * (np.arange(n) / n * k + ph))
def wob(n, amp, seed, ks=(1, 2, 3)):
    """a quiet periodic wander"""
    r = np.random.default_rng(seed); return amp * sum(osc(n, k, r.random()) / k for k in ks)


def bend(A, spine=(0, 0, 0), neck=(0, 0, 0), head=(0, 0, 0)):
    """add pitch (forward +), yaw (to the right +), roll (to the right +) in degrees, arrays allowed; the back shares it among three joints"""
    n = A.n; R = lambda p, y, r, f: rotm(Y, -rad(y[f])) @ rotm(X, -rad(p[f])) @ rotm(Z, -rad(r[f])); full = lambda t, k: [np.broadcast_to(np.asarray(v, float) * k, n) for v in t]
    for b, t, k in (('spine_01', spine, .3), ('spine_02', spine, .35), ('spine_03', spine, .35), ('neck_01', neck, 1), ('head', head, 1)):
        a = full(t, k)
        if any(np.any(x) for x in a): A.carry(b, np.stack([R(*a, f) for f in range(n)]))
    return A


def plant(A, feet=None, hips=None):
    """both feet still; feet: {side: (x, z, turn out in degrees)}"""
    for s, sg in (('_r', 1), ('_l', -1)):
        x, z, o = (feet or {}).get(s, (.105, .0, 3)); R = rotm(Y, -rad(o) * sg); t = np.array([sg * x, H[BI['foot_r']][1], H[BI['foot_r']][2] + z]); leg_ik(A, s, np.repeat(t[None], A.n, 0), np.repeat(R[None], A.n, 0), R @ np.array([0, 0, -1.]))
    return A


def stand(n, seed=0, sway=.012, feet=None, drop=.012):
    A = Anim(n); A.P[:, 0] += wob(n, sway, seed); A.P[:, 2] += wob(n, sway * .5, seed + 1); A.P[:, 1] -= drop + np.abs(A.P[:, 0]) * .15; r = wob(n, 1.4, seed)
    for f in range(n): A.G[f] = rotm(Z, rad(-r[f] * .7)) @ A.G[f]
    bend(A, (wob(n, .8, seed + 2) + 1, wob(n, 1.6, seed + 3), r * .8)); upright(A, 4., 15.); plant(A, feet); return A


def seated(n, seed=0, seat=.45, knees=(.13, .13), feet=((.15, -.42), (.13, -.36)), lean=4., back=.05):
    """hips on a seat, thighs level, feet on the floor. feet: (x, z) right and left"""
    A = Anim(n); A.P[:] = [0, seat + .095, back]; A.P[:, 0] += wob(n, .003, seed)
    for f in range(n): A.G[f] = rotm(X, rad(6)) @ A.G[f]
    bend(A, (np.full(n, 6 + lean) + wob(n, 1., seed + 2), wob(n, 2., seed + 3), wob(n, 1., seed + 4)))
    for (s, sg), (x, z), kx in zip((('_r', 1), ('_l', -1)), feet, knees):
        R = rotm(Y, -rad(10) * sg); leg_ik(A, s, np.repeat(np.array([[sg * x, H[BI['foot_r']][1], z]]), n, 0), np.repeat(R[None], n, 0), np.array([sg * (kx - .06) * 3, .75, -1.]))
    return A


def path(n, keys):
    """closed smooth track through {phase: vector}"""
    k = sorted(keys); K = np.array([keys[i] for i in k], float); K = K.reshape(len(k), -1); t = np.arange(n) / n; out = np.zeros((n, K.shape[1])); k2 = k + [k[0] + 1]; K2 = np.vstack([K, K[:1]])
    for i in range(n):
        x = t[i] if t[i] >= k[0] else t[i] + 1; j = max(q for q in range(len(k)) if k2[q] <= x); u = sm((x - k2[j]) / (k2[j + 1] - k2[j]), 0, 1); out[i] = K2[j] * (1 - u) + K2[j + 1] * u
    return smooth_loop(out, 2) if n > 10 else out


def contra(n, seed, leg='_r', shift=.050, drop=5.5, knee=.20, free=(.15, -.085, 15), own=(.050, .012, 3), sway=.006, turn=0.):
    """weight on one leg: that hip pushed out and up, the other hip and knee let go, shoulders tilted the other way"""
    A = Anim(n); sg = 1 if leg == '_r' else -1; w = wob(n, sway, seed); A.P[:, 0] += sg * shift + w; A.P[:, 2] += wob(n, sway * .6, seed + 1); A.P[:, 1] -= .016 + np.abs(w) * .2
    for f in range(n): A.G[f] = rotm(Y, -rad(turn - sg * 5)) @ rotm(Z, sg * rad(drop + w[f] * 60)) @ A.G[f]
    bend(A, (wob(n, .9, seed + 2) + 1.5, wob(n, 1.8, seed + 3) - sg * 7, sg * drop * 1.75 + wob(n, .8, seed + 4)), (0, 0, -sg * 3.5)); upright(A, 4., 15.); return plant(A, {leg: own, '_l' if leg == '_r' else '_r': free})


def mirror(A):
    B = Anim(A.n); M = np.diag([-1., 1, 1]); B.P = A.P * [-1, 1, 1]
    for i, b in enumerate(BONES): j = BI[b[:-2] + {'_l': '_r', '_r': '_l'}[b[-2:]]] if b[-2:] in ('_l', '_r') else BI[{'skirt_l_01': 'skirt_r_01', 'skirt_l_02': 'skirt_r_02', 'skirt_r_01': 'skirt_l_01', 'skirt_r_02': 'skirt_l_02'}.get(b, b)]; B.G[:, i] = M @ A.G[:, j] @ M
    return B


def clasped(A):
    """hands behind the back: the back of the right hand lies in the palm of the left, whose fingers close round it"""
    J = A.fk(); c0 = J[:, BI['pelvis']] + np.array([0, -.010, .185]); L, R_ = nrm([.88, -.42, .06]), nrm([-.84, -.50, .10]); pl, pr = nrm([.02, .15, 1.]), nrm([-.02, .12, 1.])
    arm_ik(A, '_l', c0 - L * .082, L, pl, (.42, -.05, 1.), .05); arm_ik(A, '_r', c0 - R_ * .082 + np.array([0, 0, .034]), R_, pr, (.42, -.05, 1.), .05)
    fingers(A, '_l', [(38, 50, 30), (42, 52, 30), (44, 52, 30), (46, 50, 28)], (14, 18, 14)); fingers(A, '_r', [(16, 24, 14), (20, 28, 16), (24, 30, 18), (28, 32, 18)], (10, 14, 12)); return A


def umbrella(A, k):
    """the open umbrella upright in the right fist: forearm up, elbow at the side, the stick clear of the brim of the hat"""
    J = A.fk(); arm_ik(A, '_r', smooth_loop(J[:, BI['spine_03']], 4) + np.array([.195, .015, -.215]) * k, *UMBRELLA, (.55, -1, .3), .08); fingers(A, '_r', FIST, (24, 24, 18)); return A


def folded(A, ch, low=0.):
    """arms folded: the right hand goes in under the left arm, the left lies on the right upper arm"""
    p = (1., -.9, -.25); arm_ik(A, '_r', ch + [-.075, .000 - low, -.205], nrm([-.74, -.02, .67]), nrm([.67, 0, .74]), p, .05); arm_ik(A, '_l', ch + [.075, .055 - low, -.262], nrm([.88, .10, .46]), nrm([-.46, 0, .88]), p, .05)
    fingers(A, '_r', [(8, 10, 6)] * 4, (0, 6, 6)); fingers(A, '_l', [(8, 16, 10), (10, 18, 10), (12, 20, 10), (14, 22, 12)], (-14, 4, 6)); return A


def pocket(A, s):
    sg = 1 if s == '_r' else -1; J = A.fk(); arm_ik(A, s, J[:, BI['thigh' + s]] + np.array([sg * .080, .060, -.022]), nrm([-sg * .16, -.93, -.32]), nrm([-sg * .95, -.1, .25]), (.75, -.15, 1.), .02); fingers(A, s, [(20, 26, 14)] * 4, (10, 12, 12))


def akimbo(A, s):
    sg = 1 if s == '_r' else -1; J = A.fk(); arm_ik(A, s, J[:, BI['spine_01']] + np.array([sg * .178, -.035, .015]), nrm([-sg * .42, -.35, -.84]), nrm([-sg * .72, -.55, .40]), (1., -.15, .55), .04); fingers(A, s, [(14, 18, 10), (18, 22, 12), (24, 28, 14), (30, 32, 16)], (-14, 6, 8))


def hang(A, s, seed, fwd=0.):
    sg = 1 if s == '_r' else -1; J = A.fk(); arm_ik(A, s, J[:, BI['upperarm' + s]] + np.array([sg * .065, -.515, -.045 - fwd]) + np.c_[wob(A.n, .003, seed), 0 * J[:, 0, 0], wob(A.n, .006, seed + 1)], nrm([-sg * .06, -.95, -.28]), nrm([-sg * .96, 0, .25]), (.3, -.1, 1.)); fingers(A, s, RELAX, (22, 16, 14), 16.)


def looking(n, keys, seed, pitch=0., roll=0.):
    """head: {phase: yaw}. The neck takes a third of the turn"""
    y = path(n, keys)[:, 0]; return (0, y * .35, 0), (pitch + wob(n, 1.6, seed), y * .65, roll + wob(n, 1.6, seed + 1))


nrm = lambda v: np.asarray(v, float) / np.linalg.norm(v)
UMBRELLA = (nrm([-.35, .12, -.92]), nrm([-.92, 0, .35])); CANE = (nrm([.25, -.95, -.15]), nrm([-.95, -.25, 0]))          # where fingers point and palm faces
def main():
    # ---- walks
    def norm(name, v, secs, **k):
        A, _ = gait_.gait(v, secs, **k); upright(A, 4., 15.); swing(A, 20., 5., (9., 16.), out=7., l=.94, lag=.02); relax(A); put(name, A, speed=round(v, 3)); return A.copy(), v
    base = norm('walk_man', 1.081, 1.1); norm('walk_brisk', 1.42, 1.0667)          # built from the measures of normal gait (gait.py): the captured walk set its feet on one line and hardly moved its arms
    A, v = walk('Proud_FW', 497, 3600, stride=.95, secs=1.1667, arms=.6); gait(A, 4, 3.5, 3.2, right=.6, left=.85, bend_r=12, low=.014, bob=.010, sway=.018, lift=.028); upright(A, 3., 16.); swing(A, 12., 2., (12., 9.), l=1.05); relax(A); put('walk_man_b', A, speed=round(v, 3), note='upright, slower, a man with time')
    A, v = walk('Neutral_FW', 327, 3000, stride=1.0, secs=1.0667, arms=.55, wide=.8, pick=.85); bend(A, (1, 0, 0)); gait(A, 5, 4, 3., right=.9, left=.6, bend_l=14); upright(A, 2., 15.); swing(A, 10., 3., (13., 8.), 8.); relax(A); A.trail = .55; put('walk_woman', A, speed=round(v, 3)); lady = (A.copy(), v)
    A, v = walk('Neutral_FW', 3600, 7400, stride=.9, secs=1.1333, arms=.5, wide=.75, pick=.8); gait(A, 4, 3, 2.6, right=.9, left=.5, bend_r=4); upright(A, 2., 15.); swing(A, 9., 3., (12., 8.), 8., sides=('_r',)); relax(A); J = A.fk(); arm_ik(A, '_l', smooth_loop(J[:, BI['spine_01']], 3) + np.array([-.05, .035, -.205]), nrm([.86, -.12, -.46]), nrm([.1, -.1, 1.]), (.9, -.7, .5)); fingers(A, '_l', [(24, 30, 16)] * 4, (12, 14, 12)); A.trail = .55; put('walk_woman_b', A, speed=round(v, 3), note='slower, left hand held at the waist')
    for nm, (W, v), hh in (('walk_umbrella', base, .185), ('walk_umbrella_woman', lady, .175)):                 # open umbrella upright in the right fist
        A = W.copy(); A.trail = .55 if 'woman' in nm else .55; umbrella(A, hh / .185); put(nm, A, speed=round(v, 3), prop='people-umbrella in hand_r')
    n = 210; A = contra(n, 81, '_l', free=(.16, -.07, 14), sway=.005); nk, hd_ = looking(n, {0: -8, .3: -16, .5: 10, .8: 14}, 21, 1, 1); bend(A, neck=nk, head=hd_); hang(A, '_l', 6, .03); umbrella(A, 1.); put('stand_umbrella', A, prop='people-umbrella in hand_r')
    n = 210; A = stand(n, 83, .008, {'_r': (.085, -.03, 8), '_l': (.075, .02, 6)}); nk, hd_ = looking(n, {0: 8, .3: 16, .5: -10, .8: -14}, 23, 1, -1); bend(A, neck=nk, head=hd_); hang(A, '_l', 8, .04); umbrella(A, .95); put('stand_umbrella_woman', A, prop='people-umbrella in hand_r')
    A = base[0].copy(); v = base[1]; n = A.n; ph = np.arange(n) / n; L_ = .87; T_ = n / FPS; on = .56                 # the cane goes down with the left foot, travels back with the ground, swings forward
    q = ph; tz = np.where(q < on, -.30 + v * T_ * q, 0); z1 = -.30 + v * T_ * on; u = sm(q, on, 1.); tz = np.where(q < on, tz, z1 + (-.30 - z1) * u); ty = np.where(q < on, 0, .075 * np.sin(np.pi * np.clip((q - on) / (1 - on), 0, 1))); hz = smooth_loop(-.10 + .34 * (tz + .30 - (z1 + .30) / 2), 1)
    s_ = np.clip((tz - hz) / L_, -.6, .6); th = np.arcsin(s_); top = np.c_[np.full(n, .295), ty + L_ * np.cos(th) + .012, hz]; R = np.stack([rotm(X, -x) for x in th]); G0 = aim(*[np.asarray(x, float) for x in CANE], *PALM['_r']); hand = top - np.einsum('fij,j->fi', R @ G0, PALM['_r'][0] * .075 + PALM['_r'][1] * .030)
    arm_ik(A, '_r', hand, np.einsum('fij,j->fi', R, CANE[0]), np.einsum('fij,j->fi', R, CANE[1]), (.5, -.3, 1.), .05); fingers(A, '_r', GRIP, (20, 20, 16)); put('walk_cane', A, speed=round(v, 3), prop='people-cane in hand_r; the tip stands on the ground from phase 0 to .56')
    A, v = walk('ArmsBehindBack_FW', 433, 3500, stride=.90, secs=1.2667); bend(A, neck=(-6, 0, 0), head=(2, 0, 0)); gait(A, 4.5, 2., 3.8, low=.016, bob=.011, sway=.020, lift=.030); upright(A, 5., 17.); clasped(A); put('stroll', A, speed=round(v, 3), note='hands clasped behind the back')
    A, v = walk('Old_FW', 513, 4000, stride=1.45, secs=1.3); bend(A, (-17, 0, 0), (-3, 0, 0), (12, 0, 0)); relax(A); A.trail = .8; put('walk_old', A, speed=round(v, 3), note='bent, small steps')
    # ---- standing
    n = 300; A = contra(n, 51, '_r'); nk, hd_ = looking(n, {0: -6, .16: -8, .24: 26, .46: 22, .55: -20, .8: -24}, 1, 2); bend(A, neck=nk, head=hd_); hang(A, '_r', 3); hang(A, '_l', 5, .05); put('idle_a', A, note='weight on the right leg, arms loose')
    A = idle('ArmsBehindBack_ID', 460, 9.); relax(A); keep = {s: (A.fk()[:, BI['foot' + s]].copy(), A.G[:, BI['foot' + s]].copy()) for s in ('_l', '_r')}; A.P[:, 0] -= .035; A.P[:, 1] -= .022; A.carry('pelvis', np.repeat(rotm(Z, rad(-4.5))[None], A.n, 0)); bend(A, (0, 4, -8), (0, 0, 3), (0, path(A.n, {0: 0, .3: 20, .55: 14, .7: -16})[:, 0], 0))
    for s in ('_l', '_r'): leg_ik(A, s, *keep[s])
    upright(A, 5., 16.); clasped(A)
    put('idle_b', A, note='hands behind the back, weight on the left leg')
    n = 300; A = contra(n, 53, '_l', free=(.17, -.10, 18)); nk, hd_ = looking(n, {0: 12, .2: 16, .32: -14, .6: -18, .75: 4}, 3, 0, 3); bend(A, neck=nk, head=hd_); pocket(A, '_r'); hang(A, '_l', 7, .02); put('stand_pocket', A, note='men: right hand in the pocket, weight on the left leg')
    n = 300; A = contra(n, 55, '_r', shift=.058, drop=6.5); nk, hd_ = looking(n, {0: -18, .25: -22, .4: 14, .7: 20, .85: -4}, 5, 1, -4); bend(A, neck=nk, head=hd_); akimbo(A, '_r'); hang(A, '_l', 9, .04); put('stand_hip', A, note='hand on the hip: working women and men')
    n = 300; A = contra(n, 57, '_l', free=(.16, -.05, 13), sway=.005); bend(A, (-2, 0, 0)); nk, hd_ = looking(n, {0: 20, .3: 24, .42: -6, .62: -10, .8: 10}, 7, 3, 4); bend(A, neck=nk, head=hd_); J = A.fk(); ch = J[:, BI['spine_03']]; br = .004 * osc(n, 4)[:, None] * np.array([0, .4, -1.])
    folded(A, ch + br); put('stand_folded', A, note='arms folded: workmen, waiters at the door, cabmen, market women')
    n = 300; A = contra(n, 59, '_l', free=(.12, -.10, 11), shift=.040, turn=0.); bend(A, (3, 0, 5)); nk, hd_ = looking(n, {0: 0, .18: -4, .3: -26, .55: -22, .7: 14, .85: 16}, 9, 0, 0); bend(A, neck=nk, head=hd_); R0 = rotm(X, rad(3)) @ rotm(Z, rad(5)); G0 = R0 @ aim(*[np.asarray(x, float) for x in CANE], *PALM['_r']); foot_ = np.array([.330, .012, -.215]); top = foot_ + R0 @ np.array([0, .87, 0]); hand = top - G0 @ (PALM['_r'][0] * .075 + PALM['_r'][1] * .030)
    arm_ik(A, '_r', np.repeat(hand[None], n, 0), R0 @ CANE[0], R0 @ CANE[1], (.8, -.3, .9), .05); fingers(A, '_r', GRIP, (20, 20, 16)); pocket(A, '_l'); put('stand_cane', A, prop='people-cane in hand_r, its tip on the ground', note='gentlemen: leaning a little on the cane, left hand in the pocket')
    n = 270; A = contra(n, 5, '_r', drop=4, shift=.040); bend(A, head=(wob(n, 2, 1), path(n, {0: 0, .2: 18, .38: 16, .5: -4, .7: -22, .85: -18})[:, 0], wob(n, 1.5, 2)))
    J = A.fk(); c0 = J[:, BI['spine_01']] + np.array([0, .035, -.215]) 
    arm_ik(A, '_l', c0 + [-.045, -.005, .012], nrm([.85, -.30, -.42]), nrm([-.05, .25, 1.]), (-.9 * -1, -.6, .45)); arm_ik(A, '_r', c0 + [.05, .012, -.022], nrm([-.85, -.32, -.35]), nrm([.05, .25, 1.]), (.9, -.6, .45)); fingers(A, '_r', [(26, 30, 14)] * 4, (8, 8, 10)); fingers(A, '_l', [(20, 24, 10)] * 4, (8, 6, 8)); put('idle_c', A, note='hands folded in front; women, older people, policeman')
    n = 240; A = contra(n, 9, '_l', drop=4.5, shift=.042); bend(A, (path(n, {0: 1, .25: 5, .5: 2, .7: 6})[:, 0], path(n, {0: 0, .3: 6, .6: -5})[:, 0], 0), head=(path(n, {0: 0, .18: 6, .3: -2, .55: 5, .66: -4, .8: 3})[:, 0], path(n, {0: 4, .4: -8, .7: 7})[:, 0], path(n, {0: 0, .35: 5, .7: -4})[:, 0]))
    J = A.fk(); sh = J[:, BI['upperarm_r']]; p = path(n, {0: (.05, -.44, -.19), .12: (.04, -.37, -.25), .2: (.09, -.385, -.26), .3: (.01, -.36, -.25), .42: (.06, -.43, -.21), .55: (.02, -.35, -.255), .64: (.10, -.38, -.24), .76: (.05, -.44, -.19), .88: (.04, -.45, -.17)})
    pl = path(n, {0: (-.4, .15, .6), .15: (-.5, .75, -.2), .3: (-.75, .3, .3), .45: (-.3, .8, .1), .6: (-.35, .85, -.25), .8: (-.6, .1, .7)}); d = path(n, {0: (-.35, -.15, -.9), .2: (.15, .2, -.95), .3: (-.4, .35, -.85), .6: (.25, .25, -.93), .8: (-.4, -.1, -.9)})
    arm_ik(A, '_r', sh + p, d, pl, (.55, -.9, .3), .1); q = path(n, {0: (18, 22, 10), .15: (6, 10, 4), .3: (34, 40, 18), .55: (4, 8, 4), .8: (24, 26, 12)}); fingers(A, '_r', [[tuple(q[f] * k) for k in (.55, .9, 1.1, 1.2)] for f in range(n)], (4, 6, 8))
    shl = J[:, BI['upperarm_l']]; arm_ik(A, '_l', shl + path(n, {0: (.02, -.50, -.10), .5: (.03, -.44, -.18), .62: (-.02, -.34, -.28), .75: (.02, -.48, -.12)}), nrm([.15, -.8, -.55]), nrm([.9, .2, .1]), (.4, -.6, .8)); fingers(A, '_l', RELAX, (0, 10, 10)); put('talk', A, note='talking, right hand does the arguing')
    # ---- at the cafe. seat .45, table top .72 with its near edge at z -.30
    tab = .72
    def cafe(n, seed): A = seated(n, seed, feet=((.16, -.44), (.11, -.30)), lean=5); return A
    restl = np.array([-.17, tab + .032, -.40]); restr = np.array([.17, tab + .032, -.40]); dl, dr = nrm([.62, -.10, -.75]), nrm([-.62, -.10, -.75]); dn = np.array([0, -1, 0.])
    def lap(A, s, x=0.):                                       # a hand resting on its own thigh
        sg = 1 if s == '_r' else -1; J = A.fk(); a_, b_ = J[:, BI['thigh' + s]], J[:, BI['calf' + s]]; k = b_ - a_; k = k / np.linalg.norm(k, axis=1, keepdims=True); arm_ik(A, s, a_ + (b_ - a_) * .50 + np.array([sg * (.02 + x), .098, 0]), nrm([-sg * .35, -.18, -.92]), nrm([-sg * .12, -1, .12]), (.8, -.4, .8), .03); fingers(A, s, [(14, 18, 8), (16, 20, 10), (18, 22, 10), (22, 24, 12)], (0, 8, 8))
    def table(A, s, at=None, curl=(8, 16, 8)): arm_ik(A, s, (restr if s == '_r' else restl) if at is None else np.asarray(at, float), dr if s == '_r' else dl, dn, (.9, -.8, .5), .1); fingers(A, s, [curl] * 4, (0, 6, 6))
    def over(A, s='_r'):                                       # that leg crossed over the other
        o = '_l' if s == '_r' else '_r'; sg = 1 if s == '_r' else -1; J = A.fk(); hp = J[:, BI['thigh' + s]]; R = rotm(Y, sg * rad(16)) @ rotm(X, -rad(30)); leg_ik(A, s, np.array([-sg * .150, hp[0, 1] - .345, hp[0, 2] - .475])[None].repeat(A.n, 0) + np.c_[0 * hp[:, 0], wob(A.n, .004, 3), wob(A.n, .006, 4)], np.repeat(R[None], A.n, 0), np.array([-sg * .12, 1., -.55]))
    n = 300; A = cafe(n, 21); bend(A, (0, -4, 5)); nk, hd_ = looking(n, {0: 0, .25: 24, .45: 20, .6: -14, .8: -20}, 3, 2, -3); bend(A, neck=nk, head=hd_); table(A, '_l'); lap(A, '_r'); put('sit_idle', A, seat=.45, table=tab, note='one hand on the table, one on the thigh')
    n = 300; A = seated(n, 61, feet=((.13, -.12), (.15, -.34)), lean=21, back=.05); bend(A, (0, 5, -3)); nk, hd_ = looking(n, {0: 10, .2: 14, .34: -16, .6: -22, .8: 4}, 5, -15, 4); bend(A, neck=nk, head=hd_); arm_ik(A, '_r', np.array([.035, tab + .045, -.500]), nrm([-.93, .06, -.30]), nrm([-.1, -.80, .55]), (1., -.7, .25), .1); arm_ik(A, '_l', np.array([-.075, tab + .060, -.525]), nrm([.94, -.10, -.18]), nrm([.05, -.75, .66]), (1., -.7, .25), .1); fingers(A, '_r', [(22, 28, 14)] * 4, (8, 8, 8)); fingers(A, '_l', [(26, 30, 14)] * 4, (8, 8, 8)); put('sit_lean', A, seat=.45, table=tab, note='leaning on both forearms, looking at the street')
    n = 270; A = seated(n, 63, feet=((.17, -.40), (.08, -.26)), lean=8); bend(A, (path(n, {0: 0, .3: 5, .6: 1, .8: 4})[:, 0], 20, 4)); nk, hd_ = looking(n, {0: 34, .3: 40, .5: 30, .62: 4, .74: 6, .88: 36}, 7, 2, 5); bend(A, neck=nk, head=(hd_[0] + path(n, {0: 0, .1: 5, .2: -2, .34: 5, .45: 0, .8: 0, .92: 6})[:, 0], hd_[1], hd_[2])); J = A.fk(); sh = J[:, BI['upperarm_r']]
    p = path(n, {0: (.10, -.26, -.30), .10: (.18, -.17, -.36), .2: (.06, -.14, -.36), .30: (.24, -.20, -.32), .42: (.12, -.27, -.33), .72: (.10, -.27, -.32), .86: (.16, -.16, -.37)}); arm_ik(A, '_r', sh + p, path(n, {0: (-.3, -.1, -.95), .2: (.2, .3, -.9), .45: (-.3, -.1, -.95), .86: (.1, .3, -.9)}), path(n, {0: (-.6, -.5, .5), .2: (-.45, .8, -.1), .45: (-.6, -.5, .5), .86: (-.4, .85, 0)}), (.6, -.9, .3), .1); q = path(n, {0: (22, 26, 12), .12: (8, 12, 6), .45: (24, 28, 12), .72: (24, 28, 12), .86: (6, 10, 4)}); fingers(A, '_r', [[tuple(q[f] * k) for k in (.55, .9, 1.1, 1.2)] for f in range(n)], (4, 6, 8)); table(A, '_l', [-.10, tab + .032, -.43]); T1 = A.copy(); put('sit_talk', A, seat=.45, table=tab, note='turned to the neighbour on the right and talking'); put('sit_talk_l', mirror(T1), seat=.45, table=tab, note='the same to the left')
    n = 300; A = seated(n, 65, feet=((.15, -.42), (.075, -.30)), lean=0, back=.02); bend(A, (0, -8, -4)); over(A, '_r'); nk, hd_ = looking(n, {0: -14, .25: -20, .4: 10, .66: 18, .8: 0}, 9, 1, -4); bend(A, neck=nk, head=hd_); J = A.fk(); kn = J[:, BI['calf_r']]; arm_ik(A, '_l', kn + np.array([-.015, .112, .075]), nrm([.62, -.25, -.74]), nrm([.1, -1, .1]), (.9, -.5, .5), .06); fingers(A, '_l', [(24, 28, 14)] * 4, (4, 8, 8)); arm_ik(A, '_r', kn + np.array([.085, .100, .190]), nrm([-.72, -.20, -.66]), nrm([-.1, -1, .2]), (.9, -.4, .7), .04); fingers(A, '_r', [(16, 22, 10)] * 4, (0, 8, 8)); put('sit_crossed', A, seat=.45, table=tab, note='legs crossed, hands on the upper knee')
    n = 300; A = seated(n, 67, feet=((.17, -.62), (.13, -.50)), knees=(.20, .16), lean=-20, back=-.045); bend(A, (0, 6, 6), (9, 0, 0), (7, 0, 0)); nk, hd_ = looking(n, {0: 16, .3: 22, .45: -8, .7: -14, .85: 6}, 11, 0, 5); bend(A, neck=nk, head=hd_); lap(A, '_r', .02); table(A, '_l', [-.20, tab + .032, -.365]); put('sit_slouch', A, seat=.45, table=tab, note='slouched back, feet stretched out; men')
    n = 300; A = seated(n, 71, feet=((.16, -.30), (.11, -.16)), lean=17, back=.05); bend(A, (0, -7, 6)); nk, hd_ = looking(n, {0: -16, .3: -22, .5: -8, .72: 6, .88: -12}, 13, 3, 9); bend(A, neck=(4, nk[1], 6), head=(hd_[0], hd_[1], 7 + wob(n, .8, 14))); J = A.fk(); hd0 = smooth_loop(J[:, BI['head']], 3); fr = A.G[:, BI['head']]
    arm_ik(A, '_r', hd0 + np.einsum('fij,j->fi', fr, np.array([.062, -.085, -.085])), nrm([-.10, .97, -.18]), nrm([-.86, .20, .38]), (.35, -1, -.45), .06); fingers(A, '_r', [(52, 58, 30), (60, 64, 34), (64, 66, 36), (66, 64, 36)], (10, 14, 12)); table(A, '_l', [-.06, tab + .032, -.42]); put('sit_chin', A, seat=.45, table=tab, note='cheek on the fist, elbow on the table')
    n = 300; A = seated(n, 73, feet=((.10, -.44), (.17, -.38)), lean=-7, back=-.01); bend(A, (0, 5, -3)); nk, hd_ = looking(n, {0: 6, .2: 26, .4: 30, .55: -4, .75: -24}, 15, 2, -2); bend(A, neck=nk, head=hd_); J = A.fk(); ch = J[:, BI['spine_03']]
    folded(A, ch); put('sit_folded', A, seat=.45, table=tab, note='sitting back with folded arms; no elbow on the table')
    # sip: glass stands at (.20, table, -.47); the hand closes round it from the right, lifts, drinks, puts it back
    n = 210; A = cafe(n, 22); ph = np.arange(n) / n; up = sm(ph, .20, .36) * (1 - sm(ph, .62, .78)); tilt = sm(ph, .36, .42) * (1 - sm(ph, .56, .62)); reach = sm(ph, .04, .16) * (1 - sm(ph, .84, .97)); bend(A, (up * -2, 0, 0), head=(8 * (reach - up) - 13 * tilt, 6 * up, 0))
    J = A.fk(); mouth = J[:, BI['head']] + np.einsum('fij,j->fi', A.G[:, BI['head']], np.array([0, -.018, -.150])); grip = np.array([.250, tab + .062, -.445]); low = restr
    hand = low * (1 - reach)[:, None] + grip * reach[:, None]; atm = mouth + np.array([.078, -.055, -.012]); hand = hand * (1 - up)[:, None] + atm * up[:, None]; hand[:, 1] += .02 * np.sin(np.pi * np.clip(up, 0, 1)); hand[:, 2] -= .03 * np.sin(np.pi * up)
    d = nrm([-.62, -.10, -.75]) * (1 - reach)[:, None] + nrm([-.72, .06, -.70]) * reach[:, None]; d = d * (1 - up)[:, None] + (np.array([-.90, .22, -.25]) + np.outer(tilt, [0, .25, .25])) * up[:, None]; pm = dn * (1 - reach)[:, None] + nrm([-.70, 0, .72]) * reach[:, None]; pm = pm * (1 - up)[:, None] + nrm([-.10, .0, 1.]) * up[:, None]
    arm_ik(A, '_r', hand, d, pm, (.8, -.85, .35), .15); arm_ik(A, '_l', restl, dl, dn, (.9, -.8, .5), .1); fingers(A, '_l', [(8, 16, 8)] * 4, (0, 6, 6)); g_ = reach; fingers(A, '_r', [[(12 + 22 * r + 3 * k, 20 + 20 * r, 10 + 12 * r) for k in range(4)] for r in g_], np.c_[14 * g_, 6 + 14 * g_, 6 + 12 * g_]); put('sit_sip', A, seat=.45, table=tab, prop='glass in hand_r from phase .16 to .84; stands at (.20, .72, -.47)')
    # smoke: elbow on the table, cigarette between index and middle finger
    n = 270; A = cafe(n, 23); ph = np.arange(n) / n; up = sm(ph, .10, .24) * (1 - sm(ph, .40, .54)); ex = sm(ph, .44, .54) * (1 - sm(ph, .70, .85)); bend(A, (2 - 3 * ex, 0, 0), head=(3 * up - 9 * ex, 4 + 14 * ex, 0)); J = A.fk(); mouth = J[:, BI['head']] + np.einsum('fij,j->fi', A.G[:, BI['head']], np.array([0, -.018, -.150]))
    lowp = np.array([.24, tab + .19, -.44]) + np.c_[wob(n, .006, 1), wob(n, .006, 2), wob(n, .004, 3)]; hand = lowp * (1 - up)[:, None] + (mouth + np.array([.062, -.135, .015])) * up[:, None]; d = nrm([-.30, .72, -.62]) * (1 - up)[:, None] + nrm([-.22, .97, -.10]) * up[:, None]; pm = nrm([-.75, .1, .5]) * (1 - up)[:, None] + nrm([-.35, .05, .93]) * up[:, None]
    arm_ik(A, '_r', hand, d, pm, (.75, -1, .1), .12); arm_ik(A, '_l', restl, dl, dn, (.9, -.8, .5), .1); fingers(A, '_l', [(8, 16, 8)] * 4, (0, 6, 6)); fingers(A, '_r', [(8, 14, 6), (12, 18, 8), (34, 46, 22), (42, 50, 24)], (10, 14, 16)); put('sit_smoke', A, seat=.45, table=tab, prop='cigarette between index and middle finger of hand_r')
    # ---- waiter
    W, v = base; A = W.copy(); n = A.n; G2 = A.G.copy(); up_ = np.zeros(n)
    for f in range(n):
        for b in ('spine_01', 'spine_02', 'spine_03', 'neck_01', 'head'): pass
    J = A.fk(); shl = J[:, BI['upperarm_l']]; t = smooth_loop(J[:, BI['spine_03']], 4) + np.array([-.33, .165, -.20]); arm_ik(A, '_l', t, nrm([-.45, .10, -.88]), np.array([0, 1, 0.]), (.55, -1, .2), .3); fingers(A, '_l', [(-6, 4, 2), (-4, 2, 2), (-4, 2, 2), (-6, 4, 2)], (-12, 0, 0), spread=7); fingers(A, '_r', RELAX, (0, 10, 10)); put('waiter_walk_tray', A, speed=round(v, 3), prop='tray 360 mm across, centre 95 mm along the fingers of hand_l, 25 mm above the palm')
    n = 210; A = stand(n, 31, .006, {'_r': (.11, -.10, 8), '_l': (.11, .10, 10)}, .03); ph = np.arange(n) / n; dn_ = sm(ph, .22, .42) * (1 - sm(ph, .58, .78)); take = sm(ph, .02, .14) * (1 - sm(ph, .80, .96)); bend(A, (dn_ * 26, dn_ * 4, 0), head=(6 + dn_ * 8, 6 * take, 0)); J = A.fk(); traypos = J[:, BI['spine_03']] * [1, 0, 1] + np.array([-.30, 1.16, -.30]); arm_ik(A, '_l', traypos, nrm([-.15, .05, -1]), np.array([0, 1., 0]), (.8, -1, .3), .1); fingers(A, '_l', [(-4, 4, 2)] * 4, (-10, 0, 0), spread=6)
    side_ = J[:, BI['upperarm_r']] + np.array([.03, -.52, -.08]); tr = traypos + np.array([.10, .085, -.10]); tb = np.array([.10, .84, -.60]); hand = side_ * (1 - take)[:, None] + tr * take[:, None]; put_ = sm(ph, .18, .42) * (1 - sm(ph, .60, .82)); hand = hand * (1 - put_)[:, None] + tb * put_[:, None]; hand[:, 1] += .05 * np.sin(np.pi * put_) + .07 * np.sin(np.pi * take) * (1 - put_)
    d = nrm([-.05, -.9, -.4]) * (1 - take)[:, None] + nrm([-.65, -.35, -.68]) * take[:, None]; d = d * (1 - put_)[:, None] + nrm([-.25, -.45, -.86]) * put_[:, None]; pm = nrm([-1, 0, .1]) * (1 - take)[:, None] + nrm([-.55, -.45, .5]) * take[:, None]; arm_ik(A, '_r', hand, d, pm, (.8, -.8, .5), .1); fingers(A, '_r', [[(8 + 22 * r, 10 + 26 * r, 6 + 14 * r)] * 4 for r in take], np.c_[10 * take, 4 + 14 * take, 6 + 12 * take]); put('waiter_serve', A, prop='cup from the tray on hand_l to a table .72 high at z -.60; in hand_r from phase .16 to .45')
    # ---- newspaper: half-sheet 300 x 440 mm each side, held at chest height
    n = 300; A = stand(n, 41, .012, {'_r': (.12, .02, 12), '_l': (.11, -.03, 10)}); turn = path(n, {0: 0, .72: 0, .80: 1, .88: 0})[:, 0]; bend(A, (3, 0, 0), (7, 0, 0), (15 + wob(n, 1.5, 7), path(n, {0: -9, .3: 9, .34: -9, .64: 9, .7: -6})[:, 0], 0)); J = A.fk(); c0 = J[:, BI['spine_03']] * [1, 0, 1] + np.array([0, 1.185, -.36]) + np.c_[wob(n, .004, 8), wob(n, .005, 9), 0 * turn]
    for s, sg in (('_r', 1), ('_l', -1)): arm_ik(A, s, c0 + np.array([sg * .235, -.03, .045]) + np.outer(turn if sg > 0 else 0 * turn, [-.12, .05, .03]), nrm([-sg * .62, .55, -.55]), nrm([-sg * .45, .1, .9]), (.75, -1, .25), .08); fingers(A, s, [(34, 44, 24), (40, 48, 26), (46, 50, 26), (50, 50, 26)], (18, 20, 18))
    put('read_paper', A, prop='open newspaper between the hands, centre .36 m in front of the chest at 1.24 m')
    # ---- handcart: bar 1.0 m up, .46 m ahead
    A, v = walk('Neutral_FW', 327, 3000, stride=1.05, secs=1.1667); n = A.n; bend(A, (13, 0, 0), head=(-9, 0, 0)); 
    for s, sg in (('_r', 1), ('_l', -1)): arm_ik(A, s, np.array([sg * .27, 1.0, -.43]), nrm([-sg * .25, .10, -.95]), nrm([0, -1, -.25]), (.7, -.8, .5), .1); fingers(A, s, GRIP, (20, 22, 18))
    put('push_cart', A, speed=round(v, 3), prop='bar 1.00 m high, .50 m ahead of the hips, 32 mm thick')
    # ---- bicycle: same measurements as the bicycle in ride.json
    B = dict(bb=(0, .29, .10), crank=.165, pedal=.135, saddle=(0, .930, .36), grip=(.247, 1.113, -.113), wheel=.355, z=.55); n = 32; A = Anim(n); a = TAU * np.arange(n) / n; A.P[:] = [0, .930 + .092, .362]; A.P[:, 0] += .004 * np.sin(a); A.P[:, 1] += .002 * np.sin(2 * a)
    for f in range(n): A.G[f] = rotm(X, rad(-6)) @ rotm(Z, rad(-1.2 * np.sin(a[f]))) @ A.G[f]
    bend(A, (5, 0, 1.2 * np.sin(a)), (0, 0, 0), (0, 0, 0)); upright(A, 20., 22., 3.)          # he sits up as on a roadster of the time: bent a little from the hips, the back straight, the arms nearly long
    for s, sg, q in (('_r', 1, 0), ('_l', -1, np.pi)):
        an = a + q; ped = np.c_[np.full(n, sg * B['pedal']), B['bb'][1] - B['crank'] * np.sin(an), B['bb'][2] - B['crank'] * np.cos(an)]; pt = rad(8 + 14 * np.sin(an - .9)); R = np.stack([rotm(X, -x) for x in pt]); r = np.array([0, H[BI['ball_r']][1] - .030 - H[BI['foot_r']][1] - .012, H[BI['ball_r']][2] - H[BI['foot_r']][2] - .0]); ank = ped - np.einsum('fij,j->fi', R, np.array([0, -H[BI['foot_r']][1] + .0, r[2]])) + [0, .012, 0]; leg_ik(A, s, ank, R, np.array([sg * .06, .5, -1.]))
        g_ = np.array(B['grip']) * [sg, 1, 1]; d_ = nrm([sg * .15, -.25, -.95]); p_ = nrm(np.array([sg * .05, -1, .2]) - d_ * (np.array([sg * .05, -1, .2]) @ d_)); arm_ik(A, s, g_ - .074 * d_ - .028 * p_ - [0, .010, -.007], d_, p_, (.30, -1., .20), .1); fingers(A, s, [(56, 66, 34)] * 4, (34, 40, 40))
    put('ride_bicycle', A, crank_turn=True, bicycle=B, note='one turn of the crank; origin on the ground midway between the axles; phase 0 = right crank forward')
    # ---- cab driver: box seat, reins in both hands
    n = 240; A = seated(n, 51, seat=.45, feet=((.15, -.52), (.15, -.50)), lean=7); bend(A, (wob(n, 1.5, 6, (3, 5, 7)), 0, wob(n, 1.2, 8, (2, 5))), head=(2, path(n, {0: 0, .3: 10, .5: 0, .75: -12})[:, 0], 0)); J = A.fk(); c0 = J[:, BI['spine_01']] + np.array([0, .10, -.33])
    for s, sg in (('_l', -1), ('_r', 1)): arm_ik(A, s, c0 + np.array([sg * .075, (.0 if sg < 0 else .025), 0]) + np.c_[wob(n, .003, 3), wob(n, .006, 4 + sg, (3, 5)), wob(n, .012, 5, (4, 7))], nrm([-sg * .55, .05, -.8]), nrm([-sg * .6, -.55, .35]), (.7, -.9, .4), .08); fingers(A, s, GRIP, (18, 20, 16))
    put('drive_cab', A, seat=.45, prop='reins through hand_l, whip or reins in hand_r')


if __name__ == '__main__':
    main(); 
    for k, d in C.items():
        A = d.pop('A'); v = d['extras'].get('speed')
        if v: d['extras']['slip_mm'] = round(slip(A, v) * 1000, 1)
        J = A.fk(); f = feet_floor(A); low = min(f[s][i][:, 1].min() for s in f for i in range(3)); step = np.abs(np.diff(np.r_[d['R'], d['R'][:1]], axis=0)).max(); print(f"{k:18s} {A.n:4d} frames {d['extras'].get('speed', '')} slip {d['extras'].get('slip_mm', '-')} lowest sole {low*1000:.0f} mm, biggest key step {step:.3f}")
    import os; os.makedirs(mh.ROOT + '/artifacts/people/raw', exist_ok=True); glb.write(os.environ.get('OUT', mh.ROOT + '/artifacts/people/raw/clips.glb'), [], H, clips=C)
