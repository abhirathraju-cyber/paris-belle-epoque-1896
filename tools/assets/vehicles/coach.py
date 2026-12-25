"""Coachbuilder's parts shared by the omnibus, the cabs and the carts: wheels, springs, lamps, lettering, benches, panels."""
from kit import *

for k, v in dict(wicker=(1, 0, .8, 0, .012, .6), cloth_cotton=(1, 0, .95, 0, .002, .3), oak=(1, 0, .6, 0, .006, .2), cloth_wool=(1, 0, .95, 0, .002, .35)).items(): MATS.setdefault(k, v)
WD = 'paintedWood'; IRON = srgb('#3a3835'); TYRE = srgb('#6f6a64'); BLACK = srgb('#1b1a19'); BRS = srgb('#c9a25a'); LEA = srgb('#1c1917')
def mottle(p, f=5., amt=.25, seed=0):
    """uneven, faded paint: vary the tint of the part just added"""
    V = p['V']; p['C'] = p['C']*(1-amt/2+amt*fbm(V, f, 3, seed))[:, None]; return p
def last(g, n, f=5., amt=.25, seed=0):
    for p in g.parts[-n:]: mottle(p, f, amt, seed)

# ------------------------------------------------------------------ wheel, axis along X, outside face to +X
def wheel(r, spokes, col, line=None, w=.060, felloe=.075, hub=.085, hubl=.20, dish=.035, cap='brass', name=''):
    """wooden wheel: segmented felloes, tapered spokes, turned nave with iron hoops, shrunk iron tyre. Returns Geo"""
    g = Geo(); n = max(48, int(r*96)); th = .016; ri = r-th; rf = ri-felloe; sh = np.random.default_rng(int(r*1000)+spokes)
    # tyre: slightly rounded, worn bright in the middle
    c = np.concatenate([[TYRE*.6, TYRE*.8, TYRE, TYRE, TYRE*.8, TYRE*.6]]); 
    g.lathe([(ri, -w/2), (r-.004, -w/2), (r, -w/2+.006), (r, w/2-.006), (r-.004, w/2), (ri, w/2)], 'iron', TYRE, axis=X, n=n, ang=30)
    m = spokes//2; seg = 10 if r > .6 else 8
    for i in range(m):                                          # felloes, with a hair of a gap at each joint
        a0 = PI2*i/m+.0035/r; a1 = PI2*(i+1)/m-.0035/r; a = np.linspace(a0, a1, seg); P = np.stack([np.zeros(seg), np.cos(a)*(rf+ri)/2, np.sin(a)*(rf+ri)/2], 1); N = np.stack([a*0, np.cos(a), np.sin(a)], 1)
        s = rrect(felloe, w*.96, .011, 2); s = s[:]; g.sweep(s, P, WD, col*sh.uniform(.90, 1.06), normal=N); mottle(g.parts[-1], 9, .25, i)
        if line is not None:
            for x in (w*.48+.0012,):
                q = np.stack([a*0+x, np.cos(a)*(rf+felloe*.42), np.sin(a)*(rf+felloe*.42)], 1); g.sweep([(-.0025, -.0006), (.0025, -.0006), (.0025, .0006), (-.0025, .0006)], q, WD, line, normal=N, ends=False)
        g.rivet((w*.48, math.cos((a0+a1)/2)*(rf+felloe*.55), math.sin((a0+a1)/2)*(rf+felloe*.55)), X, .007, 'iron', IRON, 6)
    for i in range(spokes):
        a = PI2*(i+.5)/spokes; d = A(0, math.cos(a), math.sin(a)); off = .010*(1 if i % 2 else -1); rr = np.array([hub*.86, hub*1.35, hub*1.8, (hub+rf)/2, rf-.03, rf+.012]); P = np.array([d*q+X*(-dish*(1-q/rf)*-1*0-dish*(1-(q-hub)/(rf-hub))+off*(1-(q-hub)/(rf-hub))) for q in rr]); sc = np.stack([np.interp(rr, rr, [1.15, 1.1, 1.0, .82, .86, .80]), np.interp(rr, rr, [.95, .92, .85, .80, .92, .85])], 1)
        g.sweep(circle(10, w*.40, w*.27), P, WD, col*sh.uniform(.90, 1.06), normal=X, scale=sc, ends=False); mottle(g.parts[-1], 7, .25, i)
        if line is not None: q = np.array([P[2], P[3], P[4]])+X*np.array([sc[2, 0], sc[3, 0], sc[4, 0]])[:, None]*w*.40+X*.0008; g.sweep([(-.0006, -.002), (.0006, -.002), (.0006, .002), (-.0006, .002)], q, WD, line, normal=X, ends=False)
    x0 = -hubl*.5-dish*.6; h = hub
    g.lathe([(h*.55, x0), (h*.74, x0+.006), (h*.80, x0+hubl*.20), (h*.98, x0+hubl*.34), (h*1.02, x0+hubl*.5), (h*.98, x0+hubl*.64), (h*.80, x0+hubl*.76), (h*.72, x0+hubl), (h*.62, x0+hubl+.012), (h*.52, x0+hubl+.014)], WD, col*.9, axis=X, n=28, ang=30)
    for f0, f1, rr in ((.02, .10, .80), (.26, .32, .97), (.70, .76, .95), (.90, .985, .79)): g.lathe([(h*rr*.9, x0+hubl*f0), (h*rr+.006, x0+hubl*f0+.001), (h*rr+.006, x0+hubl*f1-.001), (h*rr*.9, x0+hubl*f1)], 'iron', IRON, axis=X, n=28)
    e = x0+hubl+.010; k = h*.56; g.lathe([(k, e), (k, e+.020), (k*.92, e+.034), (k*.80, e+.038), (k*.76, e+.046), (k*.42, e+.052), (0, e+.053)], cap, BRS if cap == 'brass' else IRON, axis=X, n=24, ang=30); g.nut((e+.050, 0, 0), X, k*.62, .010, cap, BRS*.9 if cap == 'brass' else IRON)
    return g
def grubby(r):
    """dirt for wheels: mud on the rim, grease at the nave (local radius)"""
    return lambda q: 1-.45*smooth(r*.80, r, q)-.25*smooth(.16, .05, q)

# ------------------------------------------------------------------ springs, axles
def leafspring(g, c, L, drop, leaves=6, w=.055, t=.008, up=True, d=Z, col=IRON):
    """half-elliptic spring: centre c, length L along d, ends `drop` higher (up) or lower"""
    s = 1 if up else -1; c = np.asarray(c, float); d = unit(d); n = 13
    for i in range(leaves):
        l = L*(1-i*.86/leaves); u = np.linspace(-1, 1, n)*l/L; P = c+d*(u*L/2)[:, None]+Y*(s*drop*u*u-s*i*t*1.05)[:, None]; g.sweep(rrect(t, w*(1-.0*i), t*.25), P, 'iron', col*(1-.05*(i % 2)), normal=Y)
    g.box(c-Y*s*(leaves*t*.5), (w*1.5, leaves*t+.022, .075) if abs(d[2]) > .5 else (.075, leaves*t+.022, w*1.5), 'iron', col*.9, .004)
    side = np.cross(Y, d)
    for e in (-1, 1):
        q = c+d*e*L/2+Y*s*drop; g.rod(q-side*w*.62, q+side*w*.62, t*1.5, 'iron', col, 12)
        for k in (-1, 1): g.nut(q+side*k*w*.60, side*k, .022, .008, 'iron', col*.8)
    return [c+d*e*L/2+Y*s*drop for e in (-1, 1)]
def axle(g, y, z, half, r=.026, drop=0.):
    P = [A(-half, y, z), A(-half+.10, y, z), A(-half+.17, y-drop, z), A(half-.17, y-drop, z), A(half-.10, y, z), A(half, y, z)]
    g.sweep(rrect(r*2, r*2, r*.35, 1), spline(P, 22) if drop else np.array([P[0], P[-1]]), 'iron', IRON, normal=Y, cap=.004)

# ------------------------------------------------------------------ lamp: square, bevelled panes, chimney; faces -Z
def lamp(g, o, s=1., side=1, glass=(1, 1, 1), case=BLACK, trim=BRS, back=None):
    """o: bottom of the body. Returns the place of the flame"""
    o = np.asarray(o, float); w, h, d = .115*s, .165*s, .105*s; b = .010*s
    g.box(o+Y*.012*s, (w+.016*s, .024*s, d+.016*s), 'brass', trim, .004*s); g.box(o+Y*(h+.012*s), (w+.020*s, .022*s, d+.020*s), 'brass', trim, .004*s)
    for x in (-1, 1):
        for z in (-1, 1): g.box(o+A(x*(w/2-b/2), h/2+.012*s, z*(d/2-b/2)), (b, h, b), 'brass', trim, .002*s)
    back = -side*0 if back is None else back
    g.box(o+A(0, h/2+.012*s, d/2-.004*s), (w-.016*s, h-.01*s, .006*s), 'nickel' if False else 'iron', srgb('#b9b4a8'), .001)
    for ax, sg in (('z', -1), ('x', -1), ('x', 1)):
        if ax == 'z': q = (w-2*b, h-.02*s, .004*s); c = A(0, h/2+.012*s, sg*(d/2-.004*s))
        else: q = (.004*s, h-.02*s, d-2*b); c = A(sg*(w/2-.004*s), h/2+.012*s, 0)
        g.box(o+c, q, 'glass', glass, .0015*s)
    g.lathe([(w*.62, 0), (w*.50, .030*s), (w*.32, .050*s), (w*.30, .085*s), (w*.40, .090*s), (w*.40, .100*s), (w*.16, .122*s), (0, .124*s)], WD, case, o+Y*(h+.022*s), n=20)
    g.lathe([(0, -.13*s), (.014*s, -.125*s), (.018*s, -.10*s), (.013*s, -.09*s), (.022*s, -.02*s), (.034*s, -.008*s), (.034*s, .002*s)], WD, case, o, n=14)
    g.lathe([(.010*s, .024*s), (.010*s, .075*s), (.004*s, .078*s), (0, .078*s)], 'canvas', srgb('#e8dfc8'), o, n=10)
    return o+Y*.095*s

# ------------------------------------------------------------------ our own signwriter's capitals: strokes on a 1-high grid
def _a(cx, cy, rx, ry, a0, a1, n=12): t = np.radians(np.linspace(a0, a1, n)); return np.stack([cx+rx*np.cos(t), cy+ry*np.sin(t)], 1).tolist()
_ = lambda *p: [list(q) for q in p]
GL = {'A': (.62, [_((0, 0), (.31, 1), (.62, 0)), _((.11, .30), (.51, .30))]), 'B': (.56, [_((.28, 0), (0, 0), (0, 1), (.28, 1))+_a(.30, .76, .22, .24, 90, -90), _((0, .52), (.30, .52))+_a(.30, .26, .26, .26, 90, -90)+_((0, 0))]), 'C': (.58, [_a(.32, .5, .32, .5, 50, 310, 20)]), 'D': (.60, [_((0, 0), (0, 1), (.22, 1))+_a(.22, .5, .38, .5, 90, -90, 18)+_((0, 0))]), 'E': (.48, [_((.48, 1), (0, 1), (0, 0), (.48, 0)), _((0, .52), (.40, .52))]),
      'F': (.46, [_((.46, 1), (0, 1), (0, 0)), _((0, .52), (.38, .52))]), 'G': (.62, [_a(.32, .5, .32, .5, 50, 340, 20)+_((.62, .44), (.36, .44))]), 'I': (.0, [_((0, 0), (0, 1))]), 'L': (.44, [_((0, 1), (0, 0), (.44, 0))]), 'M': (.70, [_((0, 0), (0, 1), (.35, .30), (.70, 1), (.70, 0))]), 'N': (.58, [_((0, 0), (0, 1), (.58, 0), (.58, 1))]), 'O': (.64, [_a(.32, .5, .32, .5, 0, 360, 28)]), 'P': (.54, [_((0, 0), (0, 1), (.28, 1))+_a(.28, .74, .26, .26, 90, -90)+_((0, .48))]),
      'Q': (.64, [_a(.32, .5, .32, .5, 0, 360, 28), _((.38, .22), (.64, -.04))]), 'R': (.58, [_((0, 0), (0, 1), (.28, 1))+_a(.28, .75, .25, .25, 90, -90)+_((0, .50)), _((.26, .50), (.58, 0))]), 'S': (.54, [_a(.27, .74, .26, .26, 35, 265, 14)+_a(.27, .25, .27, .25, 85, -145, 14)]), 'T': (.58, [_((0, 1), (.58, 1)), _((.29, 1), (.29, 0))]), 'U': (.58, [_((0, 1), (0, .29))+_a(.29, .29, .29, .29, 180, 360)+_((.58, 1))]), 'V': (.60, [_((0, 1), (.30, 0), (.60, 1))]), 'H': (.58, [_((0, 0), (0, 1)), _((.58, 0), (.58, 1)), _((0, .52), (.58, .52))]), 'X': (.58, [_((0, 0), (.58, 1)), _((0, 1), (.58, 0))]), 'J': (.40, [_((.40, 1), (.40, .22))+_a(.20, .22, .20, .22, 0, -180)]), 'K': (.56, [_((0, 0), (0, 1)), _((.54, 1), (0, .42)), _((.17, .60), (.56, 0))]), 'Y': (.58, [_((0, 1), (.29, .48), (.58, 1)), _((.29, .48), (.29, 0))]), 'Z': (.52, [_((0, 1), (.52, 1), (0, 0), (.52, 0))]),
      '-': (.30, [_((0, .5), (.30, .5))]), '.': (.0, [_((0, .46), (0, .56))]), ' ': (.12, []), '0': (.52, [_a(.26, .5, .26, .5, 0, 360, 24)]), '1': (.20, [_((0, .80), (.20, 1), (.20, 0))]), '2': (.52, [_a(.26, .72, .26, .28, 170, -30, 12)+_((0, 0), (.52, 0))]), '3': (.52, [_a(.25, .75, .24, .25, 150, -80, 10), _a(.25, .27, .27, .27, 85, -150, 12)]), '4': (.56, [_((.42, 0), (.42, 1), (0, .28), (.56, .28))]), '6': (.52, [_a(.26, .31, .26, .31, 0, 360, 20), _((.42, .98), (.10, .56), (0, .31))]), '7': (.50, [_((0, 1), (.50, 1), (.16, 0))]), '8': (.52, [_a(.26, .74, .23, .26, 0, 360, 18), _a(.26, .26, .26, .26, 0, 360, 18)]), '9': (.52, [_a(.26, .69, .26, .31, 0, 360, 20), _((.10, .02), (.42, .44), (.52, .69))]), '5': (.52, [_((.48, 1), (.06, 1), (.02, .56))+_a(.25, .32, .27, .32, 120, -150, 14)])}
GL['W'] = (.80, [_((0, 1), (.20, 0), (.40, .85), (.60, 0), (.80, 1))])
def text(g, s, o, R, h, col, mat=WD, weight=.15, gap=.20, align='c', wx=1., shade=None, lift=.002):
    """write s on the x-y plane of R (columns right, up, out). '^x' raises the next letter small with a dot under it; e with acute as '/E'"""
    q = []; x = 0; i = 0; nq = 0
    while i < len(s):
        ch = s[i]; k, dy, acc = 1., 0., False
        if ch == '^': i += 1; ch = s[i]; k, dy = .56, .44
        elif ch == '/': i += 1; ch = s[i]; acc = True
        w, st = GL[ch.upper()]; k2 = k
        for p in st: q.append((np.array([(x+a*k*wx, dy+b*k) for a, b in p]), k))
        if acc: q.append((np.array([(x+.18, 1.12), (x+.34, 1.30)]), .8))
        if k < 1 and (i+1 >= len(s) or s[i+1] != '^'): q.append((np.array([(x+w*k*wx*.3, .20), (x+w*k*wx*.7, .20)]), .7))
        x += (w*k*wx+gap*(.75 if k < 1 else 1)+(weight*.5 if w == 0 else 0)); i += 1
    x -= gap; x0 = dict(c=-x/2, l=0., r=-x)[align]; R = np.asarray(R, float); o = np.asarray(o, float)
    for sh in ((1, 0) if shade is not None else (0,)):
        for P, k in q:
            P = (P+(x0, -.5))*h+(np.array([.05, -.05])*h if sh else 0); hw = weight*h*k**.6/2; cl = np.linalg.norm(P[0]-P[-1]) < 1e-6
            P = P[np.concatenate([[True], np.linalg.norm(np.diff(P, axis=0), axis=1) > 1e-6])]; e = unit(np.diff(P, axis=0)); a = np.concatenate([e[-1:] if cl else e[:1], e]); b = np.concatenate([e, e[:1] if cl else e[-1:]]); na = np.stack([-a[:, 1], a[:, 0]], 1); nb = np.stack([-b[:, 1], b[:, 0]], 1)
            M = unit(na+nb); M = M/np.clip((M*na).sum(1), .42, 1)[:, None]; z = lift*(.6 if sh else 1)
            for j in range(len(P)-1):                           # one quad per piece, mitred to its neighbours
                nq += 1; V = np.array([P[j]-M[j]*hw, P[j+1]-M[j+1]*hw, P[j+1]+M[j+1]*hw, P[j]+M[j]*hw]); V3 = o+V[:, :1]*R[:, 0]+V[:, 1:]*R[:, 1]+(z+(nq % 5)*.00012)*R[:, 2]; g.add(V3, [(0, 1, 2, 3)], [V.tolist()], mat, shade if sh else col)
    return x*h
def lining(g, pts, w, col, n, closed=True, lift=.0012, mat=WD):
    """painted line, mitred, on a flat panel"""
    P = np.asarray(pts, float); m = len(P); n = unit(n); a = unit(P-np.roll(P, 1, 0)); b = unit(np.roll(P, -1, 0)-P)
    if not closed: a[0] = b[0]; b[-1] = a[-1]
    na, nb = np.cross(n, a), np.cross(n, b); q = unit(na+nb); q = q/np.maximum((q*na).sum(1), .3)[:, None]; I = P+q*w/2+n*lift; O = P-q*w/2+n*lift; V = np.concatenate([O, I]); F = [(i, (i+1) % m, (i+1) % m+m, i+m) for i in range(m if closed else m-1)]; g.add(V, F, [[(0, 0), (.1, 0), (.1, w), (0, w)]]*len(F), mat, col)
def rect(c, u, v, w, h, r=0., k=3):
    """rectangle points round c, axes u, v; r: round corners"""
    c, u, v = (np.asarray(x, float) for x in (c, u, v)); q = [(-w/2, -h/2), (w/2, -h/2), (w/2, h/2), (-w/2, h/2)] if r <= 0 else rrect(w, h, r, k); return np.array([c+u*a+v*b for a, b in q])

# ------------------------------------------------------------------ panels, cushions
def framed(g, c, u, v, w, h, t, bar, mat, col, glass=None, pane=.004, mull=None):
    """a sash: four bars with thickness t along u x v, glass in the middle"""
    c, u, v = (np.asarray(x, float) for x in (c, u, v)); n = np.cross(u, v); R = np.stack([u, v, n], 1); B_ = lambda q, s: g.box(c+R @ np.asarray(q, float), s, mat, col, min(.004, bar*.2), R)
    B_((0, h/2-bar/2, 0), (w, bar, t)); B_((0, -h/2+bar/2, 0), (w, bar, t)); B_((-w/2+bar/2, 0, 0), (bar, h-2*bar, t)); B_((w/2-bar/2, 0, 0), (bar, h-2*bar, t))
    if mull: [B_((x*w, 0, 0), (bar*.7, h-2*bar, t*.8)) for x in mull]
    if glass is not None: q = w-2*bar+.004, h-2*bar+.004; V = [c+R @ A(a*q[0]/2, b*q[1]/2, z) for z in (pane/2, -pane/2) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; g.add(np.array(V), [(0, 1, 2, 3), (7, 6, 5, 4)], [[(0, 0), (q[0], 0), (q[0], q[1]), (0, q[1])]]*2, 'glass', glass)
def cushion(g, c, u, v, w, d, t, mat, col, nu=4, nv=2, puff=.018, res=5, button=True, bc=None):
    """buttoned upholstery: centre of the underside c, across u, along v, thickness t along u x v"""
    c, u, v = (np.asarray(x, float) for x in (c, u, v)); n = np.cross(u, v); mu, mv = nu*res+1, nv*res+1; a = np.linspace(-1, 1, mu); b = np.linspace(-1, 1, mv); AA, BB = np.meshgrid(a, b); cu = np.abs(np.sin((AA+1)/2*nu*math.pi)); cv = np.abs(np.sin((BB+1)/2*nv*math.pi)); q = (cu*cv)**.45; edge = np.minimum((1-np.abs(AA))*w/2, (1-np.abs(BB))*d/2); rnd = np.sqrt(np.clip(1-(1-np.clip(edge/(t*.6), 0, 1))**2, 0, 1)); H = t*(.35+.65*rnd)-puff+puff*q*rnd
    P = c+AA[..., None]*u*w/2+BB[..., None]*v*d/2+H[..., None]*n; p = g.grid(P, mat, np.repeat((np.asarray(col)*(.72+.42*q.ravel()[:, None])), 1, 0), ang=70)
    rim = np.concatenate([P[0], P[1:, -1], P[-1, -2::-1], P[-2:0:-1, 0]]); base = rim-n*((rim-c) @ n)[:, None]; g.grid(np.stack([base, rim]), mat, np.asarray(col)*.8, True, 70)
    if button:
        for i in range(1, nu):
            for j in range(1, nv): k = c+u*w*(i/nu-.5)+v*d*(j/nv-.5)+n*(t-puff*.95); g.rivet(k, n, .008, mat, col if bc is None else bc, 8)
def slats(g, a, b, n, w, t, u, mat, col, gap=.35, b_=.002):
    """n boards from line a to line b, each running along u with length w"""
    a, b, u = (np.asarray(x, float) for x in (a, b, u)); d = (b-a)/n; L = np.linalg.norm(d); e = unit(d); N = unit(np.cross(e, u)); N = N if N[1] >= 0 else -N
    for i in range(n): g.box(a+d*(i+.5), (w, t, L*(1-gap)), mat, np.asarray(col)*(.82+.3*((i*7919) % 13)/13), b_, np.stack([u, N, np.cross(u, N)], 1))

def street_dirt(top=.9, base=.5):
    """mud thrown up low down, dust on ledges"""
    def f(P, N, m):
        if m == 'glass': return 1-.25*fbm(P, 6, 3, 5)-.25*smooth(1.6, 1.0, P[:, 1])
        low = smooth(top, .1, P[:, 1]); s = fbm(P, 9, 4, 3); d = 1-base*low*(.45+.9*s)-.16*smooth(.5, .95, N[:, 1])*fbm(P, 4, 3, 8)-.14*smooth(.55, .8, fbm(P, 2.3, 4, 11)); mud = (low*np.clip(s*1.6-.35, 0, 1)*.40)[:, None]; return np.clip(d, .1, 1), 1-mud*A(.0, .10, .22)
    return f

# ------------------------------------------------------------------ parts the light carriages share
HORSE_Z = -1.80                                                  # horse origin, from the front axle: puts its trace ends on the swingletree
def undercarriage(S, root, g, zf, rf, rr, tw, col, line, nf=12, nr=14, ww=.042, shafts=True, spring=.42, hub=.062):
    """rear axle and springs go into g; the fore-carriage (turning) and four wheels become nodes"""
    axle(g, rr, 0, tw-.02, .021); f = Geo()
    for s in (-1, 1):
        for geo, r in ((g, rr), (f, rf)): leafspring(geo, (s*spring, r+.030, 0), .86, .085, 5, .045, .007, True); leafspring(geo, (s*spring, r+.235, 0), .86, .085, 5, .045, .007, False)
    y = rf+.33; axle(f, rf, 0, tw-.02, .020); f.lathe([(.25, y-.02), (.295, y-.02), (.295, y), (.25, y), (.25, y-.02)], 'iron', IRON, n=40, ang=30); f.rod((0, y-.10, 0), (0, y+.03, 0), .02, 'iron', IRON, 12); f.box((0, y-.045, 0), (spring*2+.10, .045, .09), WD, col, .006); f.box((0, y-.045, .24), (.6, .035, .05), WD, col, .005)
    sy = y-.055
    for s in (-1, 1): f.sweep(rrect(.040, .042, .008), spline([(s*.26, sy, .26), (s*.26, sy, -.20), (s*.30, sy-.03, -.45), (s*.34, sy-.03, -.62)], 14), WD, col, normal=Y, cap=.003); f.sweep(rrect(.012, .03, .003), spline([(s*.34, sy-.03, -.60), (s*spring, rf+.12, -.35), (s*spring, rf+.02, -.02)], 10), 'iron', IRON, normal=Y)
    f.sweep(circle(12, .026), np.array([(-.56, sy-.02, -.62), (.56, sy-.02, -.62)]), WD, col, normal=Y, cap=.008)
    P = np.array([(a*.335, .955-.02*0, -.90-.02*(1-a*a)) for a in np.linspace(-1, 1, 11)]); f.tube(P, [.013, .021, .013], WD, col, n=12); [f.lathe([(.018, -.010), (.020, 0), (.018, .010)], 'iron', IRON, P[k], X, n=12) for k in (0, 5, 10)]; f.sweep(rrect(.010, .028, .003), spline([(0, .955, -.90), (0, .90, -.78), (0, sy-.02, -.62)], 8), 'iron', IRON, normal=X)
    if shafts:
        for s in (-1, 1):
            P = spline([(s*.50, sy-.02, -.60), (s*.50, sy+.02, -.78), (s*.47, 1.02, -1.05), (s*.40, 1.10, -1.45), (s*.325, 1.133, -1.96), (s*.30, 1.17, -2.40), (s*.27, 1.235, -2.78)], 40); f.sweep(circle(12, .024, .021), P, WD, col, normal=Y, scale=np.interp(np.linspace(0, 1, 40), [0, .5, .9, 1], [1.05, 1., .82, .70]), cap=.006); f.tube(P[31:]+0, .0212, 'leather', LEA, n=12)
            k = int(np.argmin(np.abs(P[:, 2]+1.83))); f.sweep(rrect(.006, .018, .002), np.array([P[k]+A(0, .024, .05), P[k]+A(0, .050, 0), P[k]+A(0, .024, -.05)]), 'brass', BRS, normal=Y); f.sweep(rrect(.010, .03, .003), P[:6]+Y*.026, 'iron', IRON, normal=Y)
            if line is not None: f.sweep([(-.0006, -.002), (.0006, -.002), (.0006, .002), (-.0006, .002)], P[3:30]+X*s*.0215, WD, line, normal=X*s, ends=False)
    S.node('foreCarriage', f, root, (0, 0, zf)); S.node('horse', None, 'foreCarriage', (0, 0, HORSE_Z))
    for s, k in ((-1, 'L'), (1, 'R')): S.node('shaftEnd'+k, None, 'foreCarriage', (s*.27, 1.235, -2.78))
    for n_, r, ns, par, x in (('wheelFL', rf, nf, 'foreCarriage', -tw), ('wheelFR', rf, nf, 'foreCarriage', tw), ('wheelRL', rr, nr, root, -tw), ('wheelRR', rr, nr, root, tw)):
        q = Geo(); q.merge(wheel(r, ns, col, line, ww, ww*1.15, hub, .165, .022), np.diag([-1., 1, 1]) if x < 0 else None); S.node(n_, q, par, (x, r, 0))
def coachbox(g, z, y0, y1, col, w=.80, dash=.52, foot=.52, skirt=True, trim=BRS):
    """boot, driver's cushion, footboard, dashboard and rail. z: middle of the seat; y0 underside of the boot, y1 seat board"""
    prof = [(z+.20, y0+.03), (z-.18, y0), (z-.24, y0+.05), (z-.14, y1-.10), (z-.22, y1), (z+.23, y1), (z+.23, y1-.10)]; g.prism([(-a, b) for a, b in prof], w*.88, 'varnish', col, np.stack([-Z, Y, X], 1), (0, 0, 0), .006); last(g, 1, 3, .2)
    g.box((0, y1+.015, z), (w+.05, .03, .47), 'varnish', col, .008); cushion(g, (0, y1+.03, z), X, -Z, w+.02, .44, .11, 'leather', LEA*1.4, 4, 2, .012, 5)
    if skirt:
        a = np.linspace(-1, 1, 41); P = np.array([[A(x*(w/2+.03+.012*k/3*math.sin(x*40)), y1+.01-.055*k, z-.245-.012*k/3*math.cos(x*47)) for x in a] for k in range(4)]); g.shell(P[::-1], .004, 'cloth_wool', srgb('#23262e'), flip=True, ang=80)
    fy = y0+.02; q = [(z-.20, fy), (z-.20-foot*.6, fy+.01), (z-.20-foot, fy+.05), (z-.24-foot, fy+.12)]; P = np.array([[A(x*w*.46, b, a) for x in np.linspace(-1, 1, 5)] for a, b in q]); g.shell(P, .022, 'varnish', col, flip=False); slats(g, (0, fy+.018, z-.24), (0, fy+.050, z-.20-foot*.9), 6, w*.82, .010, X, 'rubber', srgb('#2a2826')/.1*.1, .3)
    d0 = A(0, fy+.10, z-.235-foot); d1 = d0+A(0, dash, -.10); P = np.array([[d0+(d1-d0)*t+X*x*(w*.47+.02*t) for x in np.linspace(-1, 1, 5)] for t in np.linspace(0, 1, 5)]); g.shell(P, .012, 'leather', LEA*1.25, flip=False); u = unit(d1-d0); c = P[:, :, :]; edge = np.concatenate([c[:, 0], c[-1, 1:], c[-2::-1, -1]])
    g.tube(edge-u*0, .008, 'iron', IRON, n=8); g.rod(d1+X*-w*.42+Y*.03, d1+X*w*.42+Y*.03, .008, 'brass', trim, 10); [g.rod(d1+X*s*w*.42-Y*.02, d1+X*s*w*.42+Y*.03, .007, 'brass', trim, 8) for s in (-1, 1)]
    for s in (-1, 1): g.tube(spline([(s*(w/2+.02), y1+.05, z-.12), (s*(w/2+.03), y1+.17, z-.02), (s*(w/2+.03), y1+.20, z+.14), (s*(w/2+.01), y1+.19, z+.24)], 14), .008, 'iron', IRON, n=8); g.box((s*w*.34, y0-.10, z-.42), (.10, .012, .12), 'iron', IRON, .003); g.rod((s*w*.34, y0-.10, z-.36), (s*w*.38, y0+.03, z-.20), .010, 'iron', IRON, 8)
    g.tube(spline([(-w/2-.01, y1+.19, z+.24), (0, y1+.20, z+.27), (w/2+.01, y1+.19, z+.24)], 12), .008, 'iron', IRON, n=8)
    g.rod((w/2-.02, y1-.02, z-.20), (w/2+.01, y1+.26, z-.23), .014, 'leather', LEA, 12); g.lathe([(.006, 0), (.004, 1.0), (.0014, 1.7), (0, 1.7)], 'oak', (1, .9, .7), (w/2+.005, y1+.02, z-.21), unit(A(.18, 1, -.25)), n=7)
    return dict(seat=A(0, y1+.13, z), feet=A(0, fy+.05, z-.20-foot*.75), hands=A(0, y1+.40, z-.38), lamps=[(s*(w/2+.10), y1-.17, z-.02) for s in (-1, 1)])
def mudguard(g, c, r, a0, a1, w, col, s):
    """arched wing over a wheel; angles from +Z (rear) over the top"""
    a = np.linspace(a0, a1, 18); P = np.array([[A(c[0]+s*w*b, c[1]+(r-.03*b*b)*math.sin(t), c[2]+(r-.03*b*b)*math.cos(t)) for b in np.linspace(-.5, .5, 5)] for t in a]); g.shell(P, .007, 'leather', col, flip=s < 0); e = P[:, -1 if True else 0]; g.tube(e, .005, 'iron', IRON, n=6)
