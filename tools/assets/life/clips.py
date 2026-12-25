"""Extra clips for the streets: trades, small scenes, reactions. Same rig and tools as tools/assets/people (motion.py), which stays as it is.
python tools/assets/life/clips.py && node tools/assets/people/pack.mjs artifacts/life/clips.glb public/models/life_clips.glb --clips
All by inverse kinematics on our own standing poses and on two walks of 100STYLE (Ian Mason, CC BY 4.0), credited in docs/credits.d/people.json."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../people'))
import motion as m
from motion import *
C = m.C
N = lambda *v: nrm(v)
def frames(n, *keys): return path(n, dict(keys))
def one(n, k): return path(n, k)[:, 0]
def shoulders(A): J = A.fk(); return J[:, BI['upperarm_r']], J[:, BI['upperarm_l']]
def once(x):  # track for a clip played once: no wrap from end to start
    return x
def looped(name, A, **k): return put(name, A, **k)


def run(secs=.70, speed=2.7, lean=9, arms=1., hands=True, wide=1., knee=1.):
    """a run built from foot paths: down for 38 % of the cycle, both feet off the ground in between"""
    n = int(round(secs * 30)); A = Anim(n); ph = np.arange(n) / n; on = .38; L = speed * secs * on
    A.P[:, 1] += -.050 + .030 * np.cos(2 * TAU * (ph - .44)); a = TAU * ph
    for f in range(n): A.G[f] = rotm(Y, -rad(9 * np.cos(a[f]))) @ rotm(X, -rad(lean * .5)) @ A.G[f]
    bend(A, (lean * .6, -17 * np.cos(a), 0), (-lean * .5, 0, 0), (-lean * .2, 6 * np.cos(a), 0)); ank = H[BI['foot_r']]
    for s, sg, o in (('_l', -1, 0.), ('_r', 1, .5)):
        q = (ph - o + .02) % 1; u = np.clip((q - on) / (1 - on), 0, 1); z0 = -L * .42; z = np.where(q < on, z0 + speed * secs * q, z0 + L * (1 - sm(u, 0, 1))); y = np.where(q < on, .045 * sm(q, on * .55, on) , .045 + (.36 * knee * np.sin(np.pi * np.clip(u * 1.25, 0, 1)) ** 1.2) * (u < .8) + 0); y = np.where((q >= on) & (u >= .55), .045 * (1 - sm(u, .7, 1)) + .30 * knee * np.sin(np.pi * np.clip(u, 0, 1)) ** 2, y); y = smooth_loop(y, 1)
        pit = np.where(q < on, 8 * (1 - sm(q, 0, .08)) - 38 * sm(q, on * .5, on), -38 - 34 * np.sin(np.pi * u) + 46 * sm(u, .35, 1)); pit = smooth_loop(pit, 1)
        leg_ik(A, s, np.c_[np.full(n, sg * .075 * wide), ank[1] + y, ank[2] + z], np.stack([rotm(X, rad(p)) for p in pit]), np.array([0, .1, -1.]))
    r, l = shoulders(A)
    for s, sg, base in (('_r', 1, r), ('_l', -1, l)):
        k = np.cos(a) * sg * arms; arm_ik(A, s, base + np.c_[np.full(n, -sg * (.02)) - sg * .05 * np.clip(k, 0, 1), -.27 + .07 * k, -.21 - .19 * k], N(-sg * .25, .35, -.9), N(-sg * 1., 0, .1), (.35, -.35, 1.)); fingers(A, s, [(34, 40, 22)] * 4, (14, 16, 14))
    return A, speed


def main():
    walkbase, v = walk('Neutral_FW', 327, 3000, stride=1.02, secs=1.10); bend(walkbase, (.5, 0, 0), neck=(-7, 0, 0), head=(3, 0, 0)); gait(walkbase, 5, 4, 3.6, right=.72, left=.45, bend_l=9, bend_r=5, low=.020, bob=.012, sway=.014, lift=.036)
    A, s = run(); put('run', A, speed=s)
    A, s = run(.62, 2.3, 6, .8, knee=.8); put('run_skirt', A, speed=s, note='women and children')
    A, s = run(.58, 2.4, 8, .5); r, l = shoulders(A); arm_ik(A, '_r', r + [.02, -.36, -.40], N(-.1, -.5, -.85), N(-1, 0, .1), (.6, -.6, .5)); fingers(A, '_r', GRIP, (20, 20, 16)); put('run_hoop', A, speed=s, note='a boy beating his hoop along with a stick in the right hand')
    A, s = run(); r, l = shoulders(A); n = A.n; arm_ik(A, '_r', r + np.c_[.12 + .03 * osc(n), .30 + .05 * osc(n, 2), -.20 + 0 * osc(n)], N(-.1, .95, -.2), N(-.2, 0, -1), (1., .1, .3), .3); fingers(A, '_r', FIST, (24, 24, 18)); put('run_fist', A, speed=s, note='running after somebody, right fist in the air')
    # ---- walks with something
    n = walkbase.n
    A = walkbase.copy(); J = A.fk(); sh = smooth_loop(J[:, BI['upperarm_r']], 3); arm_ik(A, '_r', sh + [-.02, -.10, -.27], N(-.35, .75, -.5), N(-.3, .3, .9), (.7, -1, .1), .1); fingers(A, '_r', GRIP, (20, 20, 16)); relaxl(A); put('walk_pole', A, speed=round(v, 3), prop='a pole over the right shoulder')
    A = walkbase.copy(); bend(A, (20, 0, 0), (-4, 0, 0), (-10, 0, 0)); r, l = shoulders(A); r, l = smooth_loop(r, 3), smooth_loop(l, 3); arm_ik(A, '_r', r + [-.04, .10, -.17], N(-.3, .8, .5), N(-.2, -.4, .9), (.8, -.6, -.4), .3); arm_ik(A, '_l', l + [.02, .05, -.20], N(.3, .8, .4), N(.2, -.4, .9), (.8, -.6, -.4), .3); fingers(A, '_r', GRIP, (18, 18, 14)); fingers(A, '_l', GRIP, (18, 18, 14)); put('walk_load', A, speed=round(v, 3), prop='a sack over both shoulders')
    A = walkbase.copy(); J = A.fk()
    for sd, sg in (('_r', 1), ('_l', -1)): t = smooth_loop(J[:, BI['upperarm' + sd]], 3) + [sg * .115, -.53, -.01]; arm_ik(A, sd, t, N(-sg * .02, -1, -.05), N(-sg * 1, 0, .0), (.5, -.2, 1.)); fingers(A, sd, GRIP, (20, 20, 16))
    put('walk_cans', A, speed=round(v, 3), prop='a can or pail in each hand')
    A = walkbase.copy(); J = A.fk(); c0 = smooth_loop(J[:, BI['spine_02']], 3)
    for sd, sg in (('_r', 1), ('_l', -1)): arm_ik(A, sd, c0 + [sg * .17, -.02, -.33], N(-sg * .55, -.1, -.82), N(-sg * .2, 1, 0), (.8, -1, .3), .05); fingers(A, sd, [(20, 24, 12)] * 4, (0, 8, 8))
    put('walk_carry', A, speed=round(v, 3), prop='something held in front in both arms, at the waist')
    # a drunk: slow, wide, the body rolling over the feet
    A = resample(walkbase, 45); n = A.n; w = osc(n, 1, .1); 
    J = A.fk(); keep = {s: (J[:, BI['foot' + s]] + [(-.07 if s == '_l' else .07), 0, 0], A.G[:, BI['foot' + s]].copy()) for s in ('_l', '_r')}; A.P[:, 0] += .075 * w; A.P[:, 1] -= .035; A.carry('pelvis', np.stack([rotm(Z, -rad(6 * x)) for x in w])); bend(A, (6 + 3 * osc(n, 2), 8 * osc(n, 1, .3), 9 * osc(n, 1, .45)), (5, 0, 4 * osc(n, 1, .6)), (4, 8 * osc(n, 1, .2), 8 * osc(n, 1, .7)))
    for s in keep: leg_ik(A, s, *keep[s])
    r, l = shoulders(A); arm_ik(A, '_l', l + np.c_[-.20 + .04 * w, -.42 + .03 * w, -.10 + .05 * osc(n, 1, .3)], N(-.5, -.7, -.4), N(.4, -.8, 0), (.8, -.2, .8)); arm_ik(A, '_r', r + np.c_[.16 + .05 * w, -.38 - .03 * w, -.16 + .06 * osc(n, 1, .6)], N(.4, -.6, -.6), N(-.4, -.8, 0), (.8, -.3, .8)); fingers(A, '_r', RELAX, (8, 10, 10)); fingers(A, '_l', RELAX, (8, 10, 10)); put('walk_drunk', A, speed=round(v * 1.1 / 1.5, 3))
    for nm, k, hh in (('stand_umbrella', 61, .185), ('stand_umbrella_woman', 63, .175)):
        A = contra(150, k, '_l', shift=.036, drop=4); nk, hd_ = looking(150, {0: -8, .3: 14, .7: -16}, k); bend(A, neck=nk, head=hd_); arm_ik(A, '_r', smooth_loop(A.fk()[:, BI['spine_03']], 4) + np.array([.185, -.035, -hh - .045]), *UMBRELLA, (.55, -1, .3), .08); fingers(A, '_r', FIST, (24, 24, 18)); hang(A, '_l', 5); put(nm, A, prop='people-umbrella in hand_r')
    # ---- lamplighter: both hands on a 2.3 m pole, reaching up to the tap
    n = 90; A = stand(n, 5, .006, {'_r': (.12, .06, 14), '_l': (.11, -.14, 4)}); bend(A, (-5, 0, 0), (-14, 0, 0), (-16, 0, 0)); J = A.fk(); c0 = J[:, BI['spine_03']]; p = np.c_[wob(n, .012, 3), .02 * osc(n, 2), wob(n, .01, 4)]
    arm_ik(A, '_r', c0 + [.07, .16, -.30] + p, N(-.75, .55, -.35), N(-.25, .3, .92), (.9, -.7, .1), .15); arm_ik(A, '_l', c0 + [.02, .46, -.36] + p * 1.4, N(.65, .70, -.3), N(.3, .2, .93), (.9, -.6, .1), .3); fingers(A, '_r', GRIP, (20, 20, 16)); fingers(A, '_l', GRIP, (20, 20, 16)); put('pole_up', A, prop='lamplighter\'s pole through both fists')
    # ---- knife grinder: bent over the wheel, blade to the stone, right foot on the treadle
    n = 60; A = stand(n, 7, .004, {'_r': (.10, -.22, 4), '_l': (.12, .06, 14)}, .03); ph = np.arange(n) / n; bend(A, (24 + 1.5 * osc(n, 2), 0, 0), (6, 0, 0), (10, 4 * osc(n), 0)); tread = .035 * (1 + osc(n, 3)); ank = H[BI['foot_r']]; leg_ik(A, '_r', np.c_[np.full(n, .10), ank[1] + .05 + tread, np.full(n, ank[2] - .22)], np.stack([rotm(X, -rad(16 * x)) for x in osc(n, 3)]), np.array([.1, 0, -1.]))
    x = .045 * osc(n, 1); 
    for sd, sg in (('_r', 1), ('_l', -1)): arm_ik(A, sd, np.c_[sg * .11 + x, np.full(n, 1.05), np.full(n, -.47)], N(-sg * .75, -.25, -.6), N(0, -1, .1), (.9, -.7, .4), .05); fingers(A, sd, [(26, 30, 14)] * 4, (8, 10, 8))
    put('grind', A, prop='knife held to a stone at 1.0 m, .5 m ahead')
    # ---- barrel organ: right hand turns a crank at the side of the box in front
    n = 48; A = stand(n, 9, .008, None); a = TAU * np.arange(n) / n; bend(A, (6, -7, 0), (0, 0, 0), (0, one(n, {0: 14, .4: 10, .7: -16}), 0)); arm_ik(A, '_r', np.c_[.30 + 0 * a, 1.02 + .10 * np.cos(a), -.44 + .10 * np.sin(a)], N(-.55, -.1, -.8), N(-.4, -.8, .2), (.8, -.7, .5), .06); fingers(A, '_r', GRIP, (20, 20, 16)); arm_ik(A, '_l', [-.22, 1.22, -.42], N(.3, -.1, -.95), N(.1, -1, 0), (.8, -.7, .4), .06); fingers(A, '_l', [(10, 14, 8)] * 4, (0, 6, 6)); put('crank', A, prop='barrel organ in front, axle of the handle at (.30, 1.02, -.44)')
    # ---- broom: long strokes from right to left
    n = 54; A = stand(n, 11, .006, {'_r': (.15, .10, 22), '_l': (.13, -.15, 6)}, .025); s_ = -np.cos(TAU * np.arange(n) / n); A.P[:, 0] += .035 * -s_; plant(A, {'_r': (.15, .10, 22), '_l': (.13, -.15, 6)}); bend(A, (17, 14 * -s_ , 0), (4, 0, 0), (8, -8 * s_, 0)); c0 = A.fk()[:, BI['spine_02']]
    arm_ik(A, '_r', np.c_[.13 - .16 * s_, 1.22 + 0 * s_, -.24 - .02 * s_], N(-.7, -.2, -.65), N(-.2, -.9, .3), (.9, -.5, .4), .06); arm_ik(A, '_l', np.c_[.06 - .28 * s_, .93 + 0 * s_, -.42 + 0 * s_], N(.6, -.3, -.7), N(.2, -.3, .9), (.8, -.7, .3), .06); fingers(A, '_r', GRIP, (20, 20, 16)); fingers(A, '_l', GRIP, (20, 20, 16)); put('sweep', A, prop='broom from the right fist through the left to the ground')
    # ---- voices and tempers
    n = 45; A = contra(n, 21, '_l', drop=3, shift=.03); q = osc(n, 3); bend(A, (7 + 2 * q, 0, 0), (0, 0, 0), (-3 + 3 * q, 0, 0)); r, l = shoulders(A); arm_ik(A, '_r', r + np.c_[.10 + 0 * q, .20 + .05 * q, -.30 - .06 * q], N(-.1, .9, -.4), N(-.6, 0, -.8), (1., -.2, .2), .25); fingers(A, '_r', FIST, (24, 24, 18)); akimbo(A, '_l'); put('shake_fist', A)
    n = 90; A = contra(n, 23, '_r', drop=3, shift=.03); bend(A, (one(n, {0: 4, .3: 10, .6: 5, .8: 9}), one(n, {0: 0, .5: 10}), 0), head=(one(n, {0: 0, .2: 8, .4: -4, .6: 7, .8: -2}), one(n, {0: 0, .3: 9, .7: -9}), 0)); r, l = shoulders(A)
    arm_ik(A, '_r', r + frames(n, (0, (.14, -.24, -.30)), (.15, (.22, .02, -.40)), (.3, (.10, -.28, -.32)), (.5, (.26, -.06, -.38)), (.65, (.05, -.20, -.40)), (.85, (.2, -.02, -.36))), frames(n, (0, (.1, .1, -1)), (.15, (.2, .8, -.6)), (.5, (.3, .6, -.7)), (.85, (.2, .8, -.6))), frames(n, (0, (-.5, .8, 0)), (.15, (-.6, .5, .5)), (.5, (-.4, .8, .3)), (.85, (-.6, .5, .5))), (.8, -.8, .3), .15)
    arm_ik(A, '_l', l + frames(n, (0, (-.12, -.30, -.26)), (.25, (-.22, -.05, -.38)), (.45, (-.10, -.32, -.25)), (.7, (-.24, -.10, -.36))), frames(n, (0, (-.1, .1, -1)), (.25, (-.2, .7, -.7)), (.7, (-.2, .7, -.7))), frames(n, (0, (.5, .8, 0)), (.25, (.6, .5, .4)), (.7, (.5, .7, .3))), (.8, -.8, .3), .15)
    for sd in ('_r', '_l'): fingers(A, sd, [(8, 12, 6)] * 4, (0, 6, 6), spread=6)
    put('argue', A, note='both hands, large')
    n = 90; A = contra(n, 25, '_l', drop=4, shift=.035); bend(A, (2, 8, 0), head=(-1, one(n, {0: 4, .4: 14, .7: 0}), 0)); r, l = shoulders(A); arm_ik(A, '_r', r + np.c_[.13 + wob(n, .01, 2), -.02 + wob(n, .015, 3), np.full(n, -.47)], N(.14, .02, -1), N(-.6, -.8, 0), (.8, -.8, .3), .2); fingers(A, '_r', [(0, 2, 2), (52, 60, 34), (58, 62, 36), (60, 62, 36)], (16, 20, 16)); hang(A, '_l', 5); put('point', A)
    n = 75; A = contra(n, 27, '_r', drop=4, shift=.035); up = one(n, {0: 0, .2: 1, .55: 1, .85: 0}); bow = one(n, {0: 0, .3: 1, .5: 1, .8: 0}); bend(A, (bow * 9, 0, 0), (bow * 3, 0, 0), (bow * 7, 0, 0)); J = A.fk(); hd = J[:, BI['head']]; r, l = shoulders(A); low = r + [.065, -.50, -.06]; hi = hd + np.einsum('fij,j->fi', A.G[:, BI['head']], np.array([.055, .115, -.165])); u = up[:, None]
    arm_ik(A, '_r', low * (1 - u) + hi * u + np.c_[0 * up, 0 * up, -.10 * np.sin(np.pi * up)], np.array(N(-.05, -.95, -.28)) * (1 - u) + np.array(N(-.55, .55, .35)) * u, np.array(N(-.95, 0, .25)) * (1 - u) + np.array(N(-.35, -.75, .55)) * u, (.9, -.5, .3), .15); fingers(A, '_r', RELAX, (12, 14, 14)); hang(A, '_l', 5); put('tip_hat', A, note='hand to the brim and a small bow')
    n = 60; A = contra(n, 29, '_r', drop=4, shift=.035); q = osc(n, 2); bend(A, (-3, 0, 0), (-3, 0, 0), (-7 + 3 * osc(n, 4), one(n, {0: -16, .5: 18}), 0)); r, l = shoulders(A); arm_ik(A, '_r', r + np.c_[.13 + .07 * q, .44 + 0 * q, -.12 + 0 * q], N(-.1, .95, -.25), N(0, .2, -1), (1., .2, .3), .5); fingers(A, '_r', GRIP, (18, 18, 14)); arm_ik(A, '_l', l + [.06, -.30, -.20], N(.8, -.1, -.55), N(.2, .9, .2), (.7, -.8, .3)); fingers(A, '_l', [(18, 24, 12)] * 4, (0, 6, 6)); put('wave_paper', A, prop='a newspaper held up in the right hand, a bundle under the left arm')
    n = 90; A = contra(n, 31, '_l', drop=4, shift=.03); bend(A, (one(n, {0: 0, .3: -6, .6: -6, .85: 2}), one(n, {0: -10, .5: 14}), 0), (-2, 0, 0), (one(n, {0: 0, .3: -12, .6: -12, .85: 2}), one(n, {0: -10, .5: 14}), 0)); hd = A.fk()[:, BI['head']]; R_ = A.G[:, BI['head']]; arm_ik(A, '_r', hd + np.einsum('fij,j->fi', R_, np.array([.085, -.06, -.145])), np.einsum('fij,j->fi', R_, N(-.15, .95, .1)), np.einsum('fij,j->fi', R_, N(-.8, 0, -.5)), (.9, -.7, .1), .2); fingers(A, '_r', [(6, 10, 6)] * 4, (0, 6, 6)); akimbo(A, '_l'); put('cry', A, note='crying wares, a hand beside the mouth')
    n = 60; A = stand(n, 33, .006); bend(A, (2, 0, 0)); hd = A.fk()[:, BI['head']]; R_ = A.G[:, BI['head']]; arm_ik(A, '_r', hd + np.einsum('fij,j->fi', R_, np.array([.035, -.075, -.185])), np.einsum('fij,j->fi', R_, N(-.75, .55, .1)), np.einsum('fij,j->fi', R_, N(-.1, .1, 1)), (.9, -.7, .1), .15); fingers(A, '_r', [(40, 46, 26)] * 4, (10, 14, 12)); hang(A, '_l', 3); put('whistle', A)
    # singer: sheet in the left hand, right hand beats
    n = 120; A = contra(n, 35, '_r', drop=4, shift=.035); bend(A, (-2, one(n, {0: -8, .5: 8}), 0), (0, 0, 0), (one(n, {0: 4, .2: -8, .5: 2, .7: -10}), one(n, {0: -6, .5: 8}), 0)); r, l = shoulders(A); arm_ik(A, '_l', l + [.10, -.18, -.33], N(.45, .45, -.75), N(.2, .75, .6), (.8, -.9, .2), .06); fingers(A, '_l', [(26, 30, 16)] * 4, (10, 14, 12)); arm_ik(A, '_r', r + frames(n, (0, (.10, -.28, -.30)), (.2, (.24, .02, -.36)), (.5, (.08, -.24, -.32)), (.7, (.26, .10, -.34))), N(.2, .4, -.9), N(-.4, .85, .2), (.8, -.8, .3), .12); fingers(A, '_r', [(6, 10, 6)] * 4, (0, 6, 6), spread=5); put('sing', A, prop='song sheet in the left hand')
    # ---- falling about
    n = 48; A = stand(n, 37, .004); k = one(n, {0: 0, .14: 1, .34: .7, .6: .3, .95: 0}); t = np.arange(n) / n; A.P[:, 2] -= .10 * k; A.P[:, 1] -= .07 * k; A.P[:, 0] += .05 * np.sin(t * 14) * k; plant(A, {'_r': (.13, -.20, 12), '_l': (.15, .16, 16)}); bend(A, (30 * k, 14 * np.sin(t * 9) * k, 10 * np.sin(t * 13) * k), (0, 0, 0), (-14 * k, 0, 0)); r, l = shoulders(A); z = k[:, None]
    for sd, sg, b in (('_r', 1, r), ('_l', -1, l)): lo = b + [sg * .065, -.50, -.05]; hi = b + np.c_[sg * (.40 + .05 * np.sin(t * 15)), .08 * np.sin(t * 17 + sg), -.24 + 0 * t]; arm_ik(A, sd, lo * (1 - z) + hi * z, np.array(N(-sg * .05, -.95, -.28)) * (1 - z) + np.array(N(sg * .6, .1, -.7)) * z, np.array(N(-sg * .95, 0, .25)) * (1 - z) + np.array(N(0, -1, 0)) * z, (.8, -.4, .6), .1); fingers(A, sd, [(4, 8, 4)] * 4, (0, 4, 4), spread=8)
    put('stumble', A, note='one lurch, arms out, and upright again: 1.6 s')
    n = 90; A = Anim(n); A.P[:] = [0, .105, .10]; A.P[:, 0] += wob(n, .004, 3)
    for f in range(n): A.G[f] = rotm(X, rad(14)) @ A.G[f]
    bend(A, (22 + wob(n, 2, 5), 0, wob(n, 3, 6)), (4, 0, 0), (one(n, {0: 8, .5: 14}), one(n, {0: -14, .3: 14, .6: 18, .8: -10}), 0)); R = rotm(X, rad(38))
    leg_ik(A, '_r', np.repeat([[.16, .10, -.62]], n, 0), np.repeat((rotm(Y, -rad(18)) @ R)[None], n, 0), np.array([.3, 1, -.2])); leg_ik(A, '_l', np.repeat([[-.14, .09, -.44]], n, 0), np.repeat((rotm(Y, rad(14)) @ rotm(X, rad(10)))[None], n, 0), np.array([-.3, 1, -.2]))
    hd = A.fk()[:, BI['head']]; arm_ik(A, '_r', hd + np.einsum('fij,j->fi', A.G[:, BI['head']], np.array([.10, .07, -.05])), N(-.5, .8, .1), N(-.8, -.3, .2), (1., -.4, 0), .1); arm_ik(A, '_l', [-.30, .085, .20], N(-.4, -.25, .85), N(0, -1, 0), (.6, .2, .8)); fingers(A, '_l', [(4, 6, 4)] * 4, (0, 4, 4), spread=6); fingers(A, '_r', [(12, 16, 8)] * 4, (0, 6, 6)); put('sit_ground', A, note='sitting on the paving, a hand to the head')
    # ---- one knee: a proposal; or a boy at his marbles
    n = 120; A = Anim(n); A.P[:] = [0, .50, .08]; A.P[:, 0] += wob(n, .004, 3); bend(A, (4, 0, 0), (-6, 0, 0), (-10, one(n, {0: 0, .5: 6}), 0)); leg_ik(A, '_l', np.repeat([[-.13, H[BI['foot_l']][1], -.30]], n, 0), np.repeat(rotm(Y, rad(6))[None], n, 0), np.array([-.1, .5, -1.])); leg_ik(A, '_r', np.repeat([[.12, .11, .50]], n, 0), np.repeat(rotm(X, -rad(62))[None], n, 0), np.array([.05, -.75, -1.]))
    r, l = shoulders(A); arm_ik(A, '_r', r + np.c_[-.08 + wob(n, .008, 4), -.10 + wob(n, .012, 5), np.full(n, -.40)], N(-.15, .15, -.97), N(-.5, .85, .1), (.8, -.8, .3), .1); fingers(A, '_r', [(14, 18, 10)] * 4, (0, 8, 8)); arm_ik(A, '_l', A.fk()[:, BI['spine_03']] + [-.03, -.04, -.18], N(.85, .3, .2), N(0, .1, 1), (.8, -.8, .1)); fingers(A, '_l', RELAX, (0, 8, 8)); put('kneel', A)
    # ---- bending down to something on the ground and up again
    n = 66; A = stand(n, 41, .003); d = one(n, {0: 0, .35: 1, .55: 1, .92: 0}); A.P[:, 1] -= .30 * d; A.P[:, 2] += .10 * d; bend(A, (52 * d, 0, 0), (-8 * d, 0, 0), (-8 * d, 0, 0)); plant(A, {'_r': (.12, .08, 12), '_l': (.11, -.08, 8)}); r, l = shoulders(A); u = d[:, None]
    for sd, sg, b in (('_r', 1, r), ('_l', -1, l)): lo = b + [sg * .065, -.50, -.05]; hi = np.repeat([[sg * .11, .20, -.42]], n, 0); arm_ik(A, sd, lo * (1 - u) + hi * u, N(-sg * .05, -.95, -.28), N(-sg * .95, 0, .1), (.6, -.1, 1.)); fingers(A, sd, [(18, 24, 12)] * 4, (6, 10, 10))
    put('bend_down', A)
    # ---- working seated on a low stool, hands busy in front: chair mender, shoe black
    n = 90; A = seated(n, 43, seat=.33, knees=(.17, .17), feet=((.17, -.40), (.16, -.36)), lean=20); bend(A, (one(n, {0: 0, .5: 4}), 0, 0), (10, 0, 0), (10, one(n, {0: 0, .4: 8, .7: -6}), 0)); q = np.arange(n) / n
    arm_ik(A, '_r', np.c_[.09 + .07 * osc(n, 3), .52 + .05 * osc(n, 3, .25), -.46 + 0 * q], N(-.5, -.3, -.8), N(-.4, -.9, .1), (.9, -.6, .3)); arm_ik(A, '_l', np.c_[-.10 + .02 * osc(n, 3), .50 + 0 * q, -.47 + 0 * q], N(.6, -.2, -.75), N(.3, -.9, .2), (.9, -.6, .3)); fingers(A, '_r', [(28, 34, 18)] * 4, (12, 16, 12)); fingers(A, '_l', [(20, 26, 14)] * 4, (6, 10, 10)); put('sit_work', A, seat=.33)
    # ---- photographer bent to his camera, and a sitter who must not move
    n = 90; A = stand(n, 45, .004, {'_r': (.13, .12, 10), '_l': (.12, -.12, 8)}, .05); bend(A, (38, 0, 0), (-10, 0, 0), (-22, one(n, {0: 0, .5: 5}), 0)); r, l = shoulders(A); arm_ik(A, '_r', [.16, 1.30, -.55], N(-.5, .2, -.8), N(-.9, 0, 0), (.9, -.7, .2)); arm_ik(A, '_l', [-.16, 1.32, -.52], N(.5, .2, -.8), N(.9, 0, 0), (.9, -.7, .2)); fingers(A, '_r', [(20, 26, 14)] * 4, (0, 8, 8)); fingers(A, '_l', [(20, 26, 14)] * 4, (0, 8, 8)); put('camera', A, prop='plate camera on legs, .62 m ahead, 1.35 m up')
    # ---- arms up: a cheer, or a man at the reins shouting; clapping
    n = 60; A = stand(n, 47, .008); q = osc(n, 3); bend(A, (-4, 0, 0), (0, 0, 0), (-4, 0, 0)); r, l = shoulders(A)
    for sd, sg, b in (('_r', 1, r), ('_l', -1, l)): x = np.abs(osc(n, 2)); arm_ik(A, sd, b + np.c_[-sg * (.17 - .13 * x), -.12 + 0 * x, -.36 + 0 * x], N(-sg * .15, .55, -.8), N(-sg * 1, 0, 0), (.8, -.8, .3), .06); fingers(A, sd, [(4, 8, 4)] * 4, (0, 6, 6))
    put('clap', A)
    # ---- two hands on a paper: a map
    n = 120; A = contra(n, 49, '_l', drop=4, shift=.03); bend(A, (6, 0, 0), (6, 0, 0), (12, one(n, {0: -9, .4: 9, .7: 4}), 0)); c0 = smooth_loop(A.fk()[:, BI['spine_03']], 4)
    for sd, sg in (('_r', 1), ('_l', -1)): arm_ik(A, sd, c0 + [sg * .19, -.16, -.30], N(-sg * .45, .35, -.8), N(-sg * .5, .8, .3), (.75, -1, .25), .06); fingers(A, sd, [(30, 38, 20)] * 4, (8, 12, 12))
    put('read_map', A, prop='open sheet .38 m wide between the hands')
    # ---- a couple arm in arm: he bends his left arm, she lays her right hand on it
    A = walkbase.copy(); J = A.fk(); t = smooth_loop(J[:, BI['spine_02']], 4) + [-.14, -.02, -.20]; arm_ik(A, '_l', t, N(.85, .1, -.5), N(0, -.2, 1), (.9, -.7, .5), .02); fingers(A, '_l', FIST, (20, 20, 16)); put('walk_arm', A, speed=round(v, 3), note='a man whose left arm is held')


def relaxl(A): fingers(A, '_l', [tuple(1.25 * x for x in q) for q in RELAX_L], (10, 18, 16))


main(); os.makedirs(mh.ROOT + '/artifacts/life', exist_ok=True)
for k, d in C.items():
    A = d.pop('A'); f = feet_floor(A); low = min(f[s][i][:, 1].min() for s in f for i in range(3)); step = np.abs(np.diff(np.r_[d['R'], d['R'][:1]], axis=0)).max(); print(f'{k:12s} {A.n:4d} lowest sole {low*1000:5.0f} mm  biggest step {step:.2f}', d['extras'].get('speed', ''))
glb.write(mh.ROOT + '/artifacts/life/clips.glb', [], H, clips=C)
