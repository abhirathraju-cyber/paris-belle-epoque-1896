"""Skeleton, gaits and skin weights of the horse, taken from our own earlier script (Westminster 1895 tools/assets/horse.py)
and generalised for two builds. Space: x right, y forward, z up, metres. See docs/VEHICLES.md."""
import math
import numpy as np
from mathutils import Matrix
V = lambda *a: np.array(a, float)
NK = 48
def smooth(a, b, x):
    t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)

def pchip(xs, ys, x):
    """Monotone cubic through (xs, ys); ys may have columns."""
    xs = np.asarray(xs, float); ys = np.asarray(ys, float)
    if ys.ndim == 1:
        return pchip(xs, ys[:, None], x)[..., 0]
    h = np.diff(xs)[:, None]; dl = np.diff(ys, axis=0) / h
    m = np.zeros_like(ys); m[0] = dl[0]; m[-1] = dl[-1]
    a, b = dl[:-1], dl[1:]
    w1 = 2 * h[1:] + h[:-1]; w2 = h[1:] + 2 * h[:-1]
    ok = a * b > 0
    sa = np.where(ok, a, 1); sb = np.where(ok, b, 1)
    m[1:-1] = np.where(ok, (w1 + w2) / (w1 / sa + w2 / sb), 0)
    x = np.asarray(x, float)
    i = np.clip(np.searchsorted(xs, x, 'right') - 1, 0, len(xs) - 2)
    hh = h[i, 0]; t = np.clip((x - xs[i]) / hh, 0, 1)[..., None]; hh = hh[..., None]
    return ((1 + 2*t)*(1-t)**2)*ys[i] + t*(1-t)**2*hh*m[i] + t*t*(3-2*t)*ys[i+1] + t*t*(t-1)*hh*m[i+1]

XF, XH = .15, .145
J = {}; PARENT = {}; ORDER = []
def bone(n, p, x, y, z):
    ORDER.append(n); PARENT[n] = p; J[n] = V(x, y, z)
bone('body', None, 0, 0, 1.22)
bone('pelvis', 'body', 0, -.26, 1.36)
bone('neck1', 'body', 0, .52, 1.30)
bone('neck2', 'neck1', 0, .77, 1.60)
bone('head', 'neck2', 0, 1.03, 1.90)
for s, k in ((-1, 'L'), (1, 'R')):
    bone('ear'+k, 'head', s*.05, 1.045, 1.975)
bone('tail1', 'pelvis', 0, -.77, 1.41)
bone('tail2', 'tail1', 0, -.875, 1.25)
bone('tail3', 'tail2', 0, -.905, .97)
for s, k in ((-1, 'L'), (1, 'R')):
    bone('scapula'+k, 'body', s*XF, .37, 1.43)
    bone('humerus'+k, 'scapula'+k, s*XF, .67, 1.07)
    bone('forearm'+k, 'humerus'+k, s*XF, .475, .90)
    bone('cannonF'+k, 'forearm'+k, s*XF, .502, .505)
    bone('footF'+k, 'cannonF'+k, s*XF, .497, .225)
for s, k in ((-1, 'L'), (1, 'R')):
    bone('thigh'+k, 'pelvis', s*XH, -.54, 1.22)
    bone('gaskin'+k, 'thigh'+k, s*XH, -.385, .89)
    bone('cannonH'+k, 'gaskin'+k, s*XH, -.655, .575)
    bone('footH'+k, 'cannonH'+k, s*XH, -.663, .24)
TOE = {'F': .628, 'H': -.534}             # y of the toe contact at rest
TIPS = {'head': V(0, 1.45, 1.47), 'tail3': V(0, -.92, .55)}
def setup(xf, xh):
    """put the limbs further apart for the heavy horse"""
    global XF, XH
    for b in ORDER:
        if b[-1] in 'LR' and not b.startswith('ear'): J[b][0] = math.copysign(xf if b[:-1] in ('scapula', 'humerus', 'forearm', 'cannonF', 'footF') else xh, J[b][0])
    XF, XH = xf, xh
ex, ey, ez = V(1, 0, 0), V(0, 1, 0), V(0, 0, 1)
HO = V(0, 1.06, 1.965); HD = V(0, .64, -.768); HN = V(0, .768, .64)
def seg_dist(p, a, b):
    ab = b - a; t = np.clip(((p-a) @ ab)/(ab @ ab), 0, 1)
    return np.linalg.norm(p - (a + t[:, None]*ab), axis=1)

def weights(p):
    p = np.atleast_2d(np.asarray(p, float)); n = len(p); W = {b: np.zeros(n) for b in ORDER}
    x, y, z = p.T
    q = p.copy(); q[:, 0] = 0
    # trunk
    pel = smooth(-.10, -.42, y)
    # neck chain
    nd = J['neck2']-J['neck1']; nd /= np.linalg.norm(nd)
    u = (q-J['neck1']) @ nd
    n1 = smooth(-.02, .30, u) * smooth(.40, .60, y); n2 = smooth(.22, .56, u) * smooth(.5, .7, y)
    dn = seg_dist(q, J['neck1'], J['head']+V(0, -.03, -.02)); dh = seg_dist(q, HO+HD*.05, HO+HD*.6)
    hd = smooth(-.05, .07, dn-dh) * smooth(.88, .98, y)
    rest = np.ones(n)
    W['head'] = hd; rest = rest - hd
    W['neck2'] = rest*n2; rest = rest*(1-n2)
    W['neck1'] = rest*n1; rest = rest*(1-n1)
    leg = {}
    for sg, k in ((-1, 'L'), (1, 'R')):
        side = (x*sg) > 0
        off = V(sg*.17, 0, 0) - V(sg*XF, 0, 0)
        S, P, E = J['scapula'+k]+off, J['humerus'+k]+off, J['forearm'+k]+off
        ds, dp = seg_dist(p, S, P), seg_dist(p, P, E)
        top = .50*smooth(.27, .06, np.minimum(ds, dp))
        cy = pchip([0, .23, .5, .9, 1.1], [.56, .50, .50, .49, .52], np.clip(z, 0, 1.1))
        r = np.hypot(y-cy, .8*(np.abs(x)-XF))
        low = smooth(1.02, .80, z)*smooth(.24, .12, r)
        M = np.where(side, np.maximum(top, low), 0) * smooth(-.05, .12, y) * smooth(.0, .125, np.abs(x)+.06*smooth(.8, .7, z))
        fa = smooth(1.00, .84, z); kn = smooth(.555, .455, z); ft = smooth(.262, .195, z)
        sc = dp**2/(ds**2+dp**2+1e-9)
        for b, w in (('scapula', (1-fa)*sc), ('humerus', (1-fa)*(1-sc)), ('forearm', fa*(1-kn)), ('cannonF', kn*(1-ft)), ('footF', ft)):
            leg[b+k] = M*w
        M = np.where(side, 1, 0)*smooth(1.40, 1.02, z)*np.maximum(smooth(-.17, -.40, y), 0)*np.maximum(smooth(.0, .08, np.abs(x)), smooth(.95, .8, z))
        st = smooth(.99, .77, z); hd_ = J['cannonH'+k]
        uh = (y-hd_[1])*-.39 + (z-hd_[2])*-.92
        hk = smooth(-.055, .055, uh); ft = smooth(.275, .205, z)
        for b, w in (('thigh', 1-st), ('gaskin', st*(1-hk)), ('cannonH', st*hk*(1-ft)), ('footH', st*hk*ft)):
            leg[b+k] = M*w
    tot = np.clip(sum(leg.values()), 0, 1)
    for b, w in leg.items():
        W[b] = W[b] + w*rest
    rest = rest*(1-tot)
    W['pelvis'] = W['pelvis'] + rest*pel; W['body'] = W['body'] + rest*(1-pel)
    return np.stack([W[b] for b in ORDER], 1)

def Rx(a): c, s = math.cos(a), math.sin(a); return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])
def Ry(a): c, s = math.cos(a), math.sin(a); return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
def Rz(a): c, s = math.cos(a), math.sin(a); return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])
D2R = math.pi/180
psi = lambda v: math.atan2(v[1], -v[2])                  # 0 = straight down, + = forward
dirv = lambda a: V(0, math.sin(a), -math.cos(a))
wrap = lambda a: (a+math.pi) % (2*math.pi)-math.pi

class Pose:
    def __init__(s): s.R = {}; s.p = {}
    def root(s, off, R): s.R['body'] = R; s.p['body'] = J['body']+off
    def joint(s, b): q = PARENT[b]; s.p[b] = s.p[q]+s.R[q] @ (J[b]-J[q]); return s.p[b]
    def set(s, b, R): s.joint(b); s.R[b] = R
    def local(s, b, L): s.set(b, s.R[PARENT[b]] @ L)

def rest_seg(a, b): d = J[b]-J[a]; return math.hypot(d[1], d[2]), psi(d)
WARN = []

def fore(P, k, toe, pitch, scap, knee):
    fr, cr, hr, sr, er = 'footF'+k, 'cannonF'+k, 'humerus'+k, 'scapula'+k, 'forearm'+k
    Rf = Rx(pitch); F = toe-Rf @ (V(J[fr][0], TOE['F'], 0)-J[fr]); S = P.joint(sr); Rb = P.R['body']
    t = Rb.T @ (F-S); be = -math.atan2(t[0], -t[2]); t = Ry(-be) @ t; Q = Rb @ Ry(be)
    ls, as_ = rest_seg(sr, hr); a, ah = rest_seg(hr, er); l1, a1 = rest_seg(er, cr); l2, a2 = rest_seg(cr, fr)
    p = dirv(as_+scap)*ls; d = t-p; dist = np.linalg.norm(d[1:])
    b = math.sqrt(l1*l1+l2*l2+2*l1*l2*math.cos(knee))
    if dist > (a+b)*.9995: WARN.append(('fore', k, round(float(toe[1]), 2), dist/(a+b))); dist = (a+b)*.9995
    ph = psi(d)-math.acos(np.clip((a*a+dist*dist-b*b)/(2*a*dist), -1, 1)); e = p+dirv(ph)*a
    g = t-e; bb = np.linalg.norm(g[1:]); p1 = psi(g)+math.acos(np.clip((l1*l1+bb*bb-l2*l2)/(2*l1*bb), -1, 1)); kn = e+dirv(p1)*l1
    p2 = psi(t-kn)
    for bn, r in ((sr, scap), (hr, wrap(ph-ah)), (er, wrap(p1-a1)), (cr, wrap(p2-a2))): P.set(bn, Q @ Rx(r))
    P.set(fr, Rf)

def hind(P, k, toe, pitch, coup=1.0):
    fr, cr, gr, tr = 'footH'+k, 'cannonH'+k, 'gaskin'+k, 'thigh'+k
    Rf = Rx(pitch); F = toe-Rf @ (V(J[fr][0], TOE['H'], 0)-J[fr]); O = P.joint(tr); Rb = P.R['pelvis']
    t = Rb.T @ (F-O); be = -math.atan2(t[0], -t[2]); t = Ry(-be) @ t; Q = Rb @ Ry(be)
    a, aa = rest_seg(tr, gr); b, ab = rest_seg(gr, cr); c, ac = rest_seg(cr, fr); f0 = aa-ab; h0 = ac-ab    # flexions at rest
    dist = np.linalg.norm(t[1:])
    def chain(f): h = max(.10, h0+coup*(f-f0)); return dirv(0)*a+dirv(-f)*b+dirv(-f+h)*c, h
    lo, hi_ = .20, 2.6
    if np.linalg.norm(chain(lo)[0]) < dist: WARN.append(('hind', k, dist/(a+b+c)))
    for _ in range(50):
        m = (lo+hi_)/2
        if np.linalg.norm(chain(m)[0]) > dist: lo = m
        else: hi_ = m
    q, h = chain(lo); r = psi(t)-psi(q)
    for bn, x in ((tr, r-aa), (gr, r-lo-ab), (cr, r-lo+h-ac)): P.set(bn, Q @ Rx(wrap(x)))
    P.set(fr, Rf)

GAIT = dict(
  walk=dict(stride=1.70, duty=15/24, td=dict(HL=0, FL=6/24, HR=12/24, FR=18/24),
    f=dict(mid=.60, lift=.085, off=48, peak=82, knee=62, scap=9, sc0=0, k=.45), h=dict(mid=-.515, lift=.075, off=44, peak=62, k=.45)),
  trot=dict(stride=2.80, duty=10/24, td=dict(HL=0, FR=0, HR=12/24, FL=12/24),
    f=dict(mid=.555, lift=.17, off=57, peak=92, knee=88, scap=9.5, sc0=-4.5, k=.40), h=dict(mid=-.51, lift=.13, off=48, peak=72, k=.40)))

def foot_path(u, g, q):
    """toe y, toe z, pitch, knee flexion; u = phase since touchdown"""
    D, S = g['duty'], g['stride']; y0 = q['mid']+S*D/2; y1 = y0-S*D
    if u <= D+1e-9:
        s = u/D; return y0-S*u, 0., -q['off']*D2R*max(0, (s-.62)/.38)**1.6, 3+7*max(0, (s-.85)/.15)**2
    w = (u-D)/(1-D); m = -S*(1-D)*q['k']; h = lambda a, b, ma, mb, t: (1+2*t)*(1-t)**2*a+t*(1-t)**2*ma+t*t*(3-2*t)*b+t*t*(t-1)*mb
    y = h(y1, y0, m, m, w)
    z = q['lift']*pchip([0, .12, .38, .65, .88, 1], [0, .55, 1, .62, .24, 0], w)
    pit = pchip([0, .28, .55, .80, .92, 1], [-q['off'], -q['peak'], -q['peak']*.55, -6, 4, 0], w)*D2R
    kn = pchip([0, .18, .42, .66, .90, 1], [10, .62*q.get('knee', 0), q.get('knee', 0), .55*q.get('knee', 0), 4, 3], w)
    return y, z, pit, kn

def lowpass(f, n=2, N=96):
    x = np.array([f(i/N) for i in range(N)]); c = np.fft.rfft(x)/N; c[n+1:] = 0
    return lambda p: float(c[0].real+2*sum((c[k]*np.exp(2j*math.pi*k*p)).real for k in range(1, n+1)))

def gait_pose(name, ph):
    g = GAIT[name]; P = Pose(); c = lambda k, o: math.cos(2*math.pi*(k*ph-o)); D = g['duty']
    if name == 'walk':
        # fore end highest at mid-stance of a forelimb, hind end at mid-stance of a hind limb: they alternate, so the trunk rocks
        zf = .010*c(2, 2*(.25+D/2)); zh = .012*c(2, 2*(D/2)); off = V(.012*c(1, D/2+.05)*-1, 0, (zf+zh)/2-.022); pit = (zf-zh)/1.0
        P.root(off, Rx(pit) @ Ry(.012*c(1, D/2)))
        P.local('pelvis', Rz(-2.8*D2R*c(1, 0)) @ Ry(2.2*D2R*c(1, D/2)))
        nod = 3.6*D2R*c(2, 2*(.25+D/2)+.10)
        P.local('neck1', Rx(nod-2*D2R) @ Rz(1.0*D2R*c(1, .3))); P.local('neck2', Rx(.5*nod-2*D2R)); P.local('head', Rx(-.9*nod+2*D2R))
        sw = 7
    else:
        P.root(V(0, 0, -.012-.028*c(2, 2*(D/2))), Rx(.6*D2R*c(2, 2*(D/2)+.2)))
        P.local('pelvis', Rz(-2.0*D2R*c(1, 0)))
        nod = 1.3*D2R*c(2, 2*(D/2)+.15)
        P.local('neck1', Rx(nod+3*D2R)); P.local('neck2', Rx(.5*nod+1*D2R)); P.local('head', Rx(-1.3*nod-3*D2R)); sw = 5
    for k, s in (('L', 0), ('R', .5)): P.local('ear'+k, Rx(4*D2R*c(2, s+.1)) @ Rz((1 if k == 'L' else -1)*4*D2R*c(1, s)))
    lift = -6 if name == 'walk' else -16
    P.local('tail1', Rx(lift*D2R) @ Ry(.6*sw*D2R*c(1, .1))); P.local('tail2', Ry(.8*sw*D2R*c(1, .2)) @ Rx(-lift*.35*D2R+(2*D2R*c(2, .3)))); P.local('tail3', Ry(sw*D2R*c(1, .32)) @ Rx((3*D2R*c(2, .45))))
    for k, sg in (('L', -1), ('R', 1)):
        q = g['f']; td = g['td']['F'+k]; u = (ph-td) % 1; u = 0 if u > 1-1e-9 else u
        y, z, pt, kn = foot_path(u, g, q); half = g['stride']*D/2
        sc = lowpass(lambda x: (foot_path(x, g, q)[0]-q['mid'])/half)(u)
        fore(P, k, V(sg*XF, y, z), pt, (q['sc0']+q['scap']*sc)*D2R, kn*D2R)
        q = g['h']; td = g['td']['H'+k]; u = (ph-td) % 1; u = 0 if u > 1-1e-9 else u
        y, z, pt, _ = foot_path(u, g, q); hind(P, k, V(sg*XH, y, z), pt)
    return P

def curve(ph, pts):
    x, y = zip(*pts); return float(pchip(x, y, ph))

def stand_pose(ph):
    """sixteen seconds: no two legs side by side, each hind leg rested in turn, now and then a forefoot put elsewhere"""
    P = Pose(); c = lambda k, o: math.cos(2*math.pi*(k*ph-o))
    rR = curve(ph, [(0, 0), (.05, 0), (.10, 1), (.46, 1), (.51, 0), (1, 0)]); rL = curve(ph, [(0, 0), (.55, 0), (.60, 1), (.93, 1), (.98, 0), (1, 0)]); rest = rR - rL               # off hind rested, then the near one
    toss = curve(ph, [(0, 0), (.79, 0), (.84, 1), (.88, -.55), (.92, .5), (.96, -.1), (1, 0)])
    look = curve(ph, [(0, 0), (.10, 1), (.25, 1), (.38, -.3), (.6, -.3), (.75, 0), (1, 0)])
    drop = curve(ph, [(0, 0), (.3, .2), (.5, 1), (.75, .8), (.84, 0), (1, 0)])
    breathe = c(3, 0)
    P.root(V(-.022*rest+.006*c(1, .1), -.006*abs(rest), -.004-.006*abs(rest)+.0015*breathe), Rx(-.003*abs(rest)))
    P.local('pelvis', Ry(3.6*D2R*rest))
    P.local('neck1', Rz(-3*D2R*look) @ Rx((-7*drop+6*toss+.4*breathe)*D2R)); P.local('neck2', Rz(-5*D2R*look) @ Rx((-6*drop+6*toss)*D2R))
    P.local('head', Rz(-5*D2R*look) @ Rx((6*drop+11*toss)*D2R))
    fl = lambda a, t: curve(ph, [(0, 0), (t-1/24, 0), (t, a), (t+1/24, a*.2), (t+2/24, a*.7), (t+3/24, 0), (1, 0)])
    P.local('earL', Rz(fl(34, 4/24)*D2R) @ Rx(fl(-22, 13/24)*D2R)); P.local('earR', Rz(fl(-34, 9/24)*D2R) @ Rx(fl(-20, 14/24)*D2R))
    tw = curve(ph, [(0, 0), (5/24, 0), (6/24, -.35), (7/24, 1), (8/24, -.8), (9/24, .35), (10/24, 0), (16/24, 0), (17/24, -1), (18/24, .5), (19/24, 0), (1, 0)])
    tl = curve(ph, [(0, 0), (5/24, 0), (6/24, .35), (7/24, 1), (8/24, -.2), (9/24, -.9), (10/24, .1), (16/24, .2), (17/24, -.7), (18/24, .9), (19/24, .2), (20/24, 0), (1, 0)])
    P.local('tail1', Ry(9*tw*D2R) @ Rx(-3*abs(tw)*D2R)); P.local('tail2', Ry(16*tw*D2R)); P.local('tail3', Ry(24*tl*D2R))
    for k, sg in (('L', -1), ('R', 1)):
        a0, a1, t0, t1 = (.10, -.07, .47, .955) if k == 'L' else (-.08, .09, .52, .985)
        w = curve(ph, [(0, 0), (t0, 0), (t0+.03, 1), (t1-.03, 1), (t1, 0), (1, 0)]); mv = 4*w*(1-w); y = a0+(a1-a0)*w; fore(P, k, V(sg*XF, TOE['F']+y, .05*mv), -20*D2R*mv, -30*y*D2R, (3+38*mv)*D2R)
        a = rR if k == 'R' else rL; mv = 4*a*(1-a); hind(P, k, V(sg*XH, TOE['H']+(-.09 if k == 'L' else -.03)+(.19 if k == 'L' else .14)*a, .035*mv), -38*D2R*a**.8)
    return P

CLIPS = dict(walk=(lambda p: gait_pose('walk', p), 1.0), trot=(lambda p: gait_pose('trot', p), 1.0), stand=(stand_pose, 16.0))
C = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], float)              # blender -> glTF

def quat(R):
    q = Matrix(R.tolist()).to_quaternion(); return np.array([q.x, q.y, q.z, q.w])

def bake():
    out = {}
    for name, (fn, dur) in CLIPS.items():
        nk = NK*(1 if name in GAIT else 4); q = np.zeros((nk+1, len(ORDER), 4)); t = np.zeros((nk+1, 3)); poses = []
        for i in range(nk+1):
            P = fn((i % nk)/nk); poses.append(P); t[i] = P.p['body']
            for j, b in enumerate(ORDER):
                L = P.R[b] if PARENT[b] is None else P.R[PARENT[b]].T @ P.R[b]; q[i, j] = quat(C @ L @ C.T)
                if i and q[i, j] @ q[i-1, j] < 0: q[i, j] *= -1
        out[name] = dict(q=q, t=t @ C.T, dur=dur, poses=poses, nk=nk)
    return out
