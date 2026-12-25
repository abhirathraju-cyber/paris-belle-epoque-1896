"""`cart`: two-wheeled charrette with ladder sides, one heavy horse in the shafts (after PH76314, rue Baltar, about 1890); `loads`: barrels, sacks, crates and
furniture to stand on the node `bed` of the cart or of the wagon with its tilt hidden (casks after PH78630). reference/traffic. Household goods: inferred.
Street carts: `handcart` (charrette a bras, with a load that can be hidden) and `wagon` (a laundry's covered delivery van, one horse).
Generic types, inferred from the market and street photographs in reference/; no firm's name. Origin: ground under the (rear) axle; front -Z.
bl.sh tools/assets/vehicles/carts.py handcart|wagon|cart|loads [--noglb] [--shots names]
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from coach import *
argv = sys.argv[sys.argv.index('--')+1:]; KIND = argv[0]; S = Scene(); g = Geo(); rng = np.random.default_rng(3)
def em(n, p, par=KIND): S.node(n, None, par, p)
def sack(g, c, w, h, d, col, seed, lean=0.):
    r = np.random.default_rng(seed); n = 22; ph = r.uniform(0, 6, 4); rows = []; R = rot(X, lean)
    for t in np.linspace(0, 1, 15):
        k = float(np.interp(t, [0, .04, .15, .5, .78, .88, .93, 1], [.55, .85, 1, 1.04, .82, .42, .34, .50])); a = np.arange(n)*PI2/n; w_ = 1+.05*np.sin(3*a+ph[0]+t*4)+.035*np.sin(7*a+ph[1])*(1+3*smooth(.7, .9, t))+.03*np.sin(5*a+ph[2]-t*9)
        rows.append(np.stack([np.sign(np.cos(a))*np.abs(np.cos(a))**.8*w/2*k*w_, np.full(n, t*h)+.008*np.sin(a*2+ph[3]), np.sign(np.sin(a))*np.abs(np.sin(a))**.8*d/2*k*w_], 1))
    rows.insert(0, np.array([[0, .012, 0] for p in rows[0]])); m_ = rows[-3].mean(0); rows.append(m_+(rows[-3]-m_)*A(.72, 1, .72)); rows.append(np.tile(m_+A(0, .012, 0), (n, 1)))  # the open mouth goes down to what is in it: nobody looks through the sack
    g.grid(np.array(rows)[::-1] @ R.T+np.asarray(c, float), 'canvas', col, True, 80); mottle(g.parts[-1], 9, .35, seed); q = np.array(rows[13]) @ R.T+np.asarray(c, float); g.tube(q[::2]*1., .006, 'straw', srgb('#8a7448'), n=6, closed=True)
def crate(g, c, w, h, d, col, turn=0., n=3):
    g.push(rot(Y, turn), c)
    for x in (-1, 1):
        for z in (-1, 1): g.box((x*(w/2-.022), h/2, z*(d/2-.022)), (.026, h-.005, .026), 'oak', col, .002)
        for k in range(n): y = (k+.5)*h/n; g.box((x*(w/2-.004), y, 0), (.009, h/n*.80, d), 'oak', col*rng.uniform(.75, 1.1), .0015); g.box((0, y, x*(d/2-.004)), (w, h/n*.80, .009), 'oak', col*rng.uniform(.75, 1.1), .0015)
    slats(g, (-w/2+.01, .008, 0), (w/2-.01, .008, 0), 5, d-.02, .008, Z, 'oak', col, .15); g.pop()
if KIND == 'handcart':
    R, TW = .56, .60; OAK = A(1, .92, .8); BL = srgb('#3b5560'); H = .80; L0, L1 = -.95, .85
    S.node(KIND, None, extras=dict(wheelRadius=R, track=2*TW, handles='hold gripL and gripR; tip about the axle'))
    for s in (-1, 1):                                          # two long shafts that are also the handles
        P = spline([(s*.42, H, L1), (s*.42, H, -.9), (s*.40, H+.07, -1.35), (s*.36, H+.185, -1.80)], 26); g.sweep(rrect(.060, .045, .010, 2), P, WD, BL, normal=Y, scale=np.interp(np.linspace(0, 1, 26), [0, .6, 1], [1, 1, .66]), cap=.006); mottle(g.parts[-1], 9, .45); g.sweep(circle(12, .0195), P[-6:]+A(0, .001, 0), 'oak', OAK, normal=Y, cap=.006)
        for z in np.linspace(L0+.08, L1-.06, 5): g.box((s*.465, H+.17, z), (.028, .30, .036), WD, BL, .004); g.rivet((s*.480, H+.05, z), X*s, .008, 'iron', IRON)
        for y in (.13, .24, .325): g.box((s*.447, H+y, (L0+L1)/2), (.016, .070 if y < .3 else .035, L1-L0), WD, BL*(.9+.2*rng.random()), .004); mottle(g.parts[-1], 7, .5, int(y*100))
        g.sweep(rrect(.045, .045, .008), spline([(s*.36, H-.02, -.82), (s*.37, .4, -.86), (s*.38, .02, -.88)], 8), 'oak', OAK, normal=X, cap=.004); g.box((s*.38, .012, -.88), (.055, .02, .055), 'iron', IRON, .003); leafspring(g, (s*.40, R+.035, 0), .80, .10, 5, .045, .008, True)
        for z in (-.40, .40): g.box((s*.40, R+.165, z), (.05, .09, .03), 'iron', IRON, .004)
        for z in np.linspace(L0+.2, L1-.2, 3): g.sweep(rrect(.006, .032, .002), np.array([(s*.448, H-.032, z), (s*.448, H+.03, z)]), 'iron', IRON, normal=X)
    slats(g, (0, H+.036, L0), (0, H+.036, L1), 13, .86, .020, X, 'oak', OAK, .10, .003); g.box((0, H, L0+.03), (.86, .055, .05), WD, BL, .006); g.box((0, H, L1-.03), (.86, .055, .05), WD, BL, .006); g.box((0, H, 0), (.86, .055, .06), WD, BL, .006); g.rod((-.355, 1.0, -1.72), (.355, 1.0, -1.72), .016, 'oak', OAK, 12); axle(g, R, 0, TW-.02, .020)
    g.box((0, H+.14, L1-.012), (.86, .20, .018), WD, BL, .004); text(g, '143', (0, H+.14, L1-.002), np.eye(3), .11, srgb('#d8d2c0'), WD, .15); g.tube(spline([(.485, H+.05, -.5), (.51, H-.12, -.44), (.50, H-.18, -.3), (.49, H-.06, -.18), (.485, H+.05, -.1)], 26), .008, 'straw', srgb('#9a8658'), n=7)
    S.node('body', g, KIND); l = Geo(); crate(l, (-.19, H+.048, .52), .42, .26, .52, OAK, .04); crate(l, (.22, H+.048, .50), .38, .24, .50, OAK*.85, -.05); crate(l, (-.17, H+.31, .50), .42, .24, .50, OAK*.95, .10)
    for i, (x, z, hh, c, le) in enumerate(((-.20, -.12, .52, '#a08a64', -.08), (.20, -.14, .56, '#8f7a58', .05), (.02, -.56, .48, '#a89470', .10))): sack(l, (x, H+.046, z), .38, hh, .32, srgb(c), i+4, le)
    S.node('load', l, KIND); em('gripL', (-.26, 1.0, -1.72)); em('gripR', (.26, 1.0, -1.72)); em('pusher', (0, 0, -2.22)); COLW = srgb('#6b5236'); W_ = [('wheelL', R, 12, KIND, -TW), ('wheelR', R, 12, KIND, TW)]
    for n_, r, ns, par, x in W_: q = Geo(); q.merge(wheel(r, ns, BL, None, .045, .062, .070, .19, .022, 'iron'), np.diag([-1., 1, 1]) if x < 0 else None); S.node(n_, q, par, (x, r, 0))
elif KIND == 'cart':
    R, TW, FY = .80, .82, 1.10; L0, L1 = -1.35, 1.40; W = .54; COL = srgb('#5a4632')*.9; WC = srgb('#7a3a26'); OAK = A(1, .9, .78); HZ_ = -2.50
    S.node(KIND, None, extras=dict(wheelRadius=R, follow=2.5)); slats(g, (-W, FY, (L0+L1)/2), (W, FY, (L0+L1)/2), 8, L1-L0, .030, Z, 'oak', OAK, .05)
    for s in (-1, 1):
        P = spline([(s*.41, FY-.07, L1-.02), (s*.41, FY-.07, L0), (s*.42, FY-.05, -1.9), (s*.42, FY+.01, -2.7), (s*.40, FY+.08, -3.42)], 40); g.sweep(rrect(.085, .060, .014, 2), P, WD, COL, normal=Y, scale=np.interp(np.linspace(0, 1, 40), [0, .5, .9, 1], [1.05, 1., .72, .60]), cap=.008); mottle(g.parts[-1], 6, .5, s+2); g.sweep(rrect(.092, .067, .015, 2), P[30:35], 'iron', IRON, normal=Y, scale=np.interp(np.linspace(0, 1, 5), [0, 1], [.66, .63]))
        k = int(np.argmin(np.abs(P[:, 2]+2.45))); g.sweep(rrect(.008, .05, .002), np.array([P[k]+A(0, .040, .10), P[k]+A(0, .062, 0), P[k]+A(0, .036, -.10)]), 'iron', IRON, normal=Y)
        # ladder sides leaning out over the wheels, held by four stakes
        q = lambda y, z: A(s*(W+.02+.10*max(0, y-.1)), FY+y, z)
        for y, t in ((.05, .060), (.30, .034), (.52, .034), (.72, .055)): g.sweep(rrect(t, .034, .008, 2), np.array([q(y, L0+.03), q(y, 0), q(y, L1+.10*(y > .6))]), WD, COL*(.85+.25*rng.random()), normal=Y, cap=.005); mottle(g.parts[-1], 5, .5, int(y*90))
        for z in np.linspace(L0+.08, L1-.06, 13): g.rod(q(.05, z), q(.72, z), .0115, 'oak', OAK*.8, 7)
        for z in (L0+.05, -.45, .50, L1-.03): g.box((q(.0, z)+q(.74, z))/2+X*s*.026, (.03, .86, .055), WD, COL, .005, rot(Z, -s*.085)); g.rivet(q(.05, z)+X*s*.042, X*s, .010, 'iron', IRON)
        for z in (-.20, .20): g.box((s*.41, (R+FY)/2-.05, z*0), (.09, FY-R-.05, .16), WD, COL*.8, .010)
        g.rod((s*.36, FY-.10, L0+.10), (s*.34, .34, L0+.30), .022, 'oak', OAK*.7, 9)                      # prop, tied up
        g.tube(spline([(s*.41, FY-.12, L0+.02), (s*.44, .975, -1.50), (s*.40, .955, -1.60)], 8), .008, 'iron', IRON, n=6)
    for z in (L0+.04, -.60, 0, .60, L1-.05): g.box((0, FY-.06, z), (.90, .07, .075), WD, COL*.85, .008)
    P = np.array([(a*.40, .955, -1.60-.02*(1-a*a)) for a in np.linspace(-1, 1, 11)]); g.tube(P, [.016, .026, .016], WD, COL, n=12); axle(g, R, 0, TW-.02, .032)
    g.box((0, FY+.32, L0+.02), (1.10, .56, .026), WD, COL, .005); mottle(g.parts[-1], 4, .5, 3); g.box((0, FY+.44, L0+.24), (1.22, .035, .30), 'oak', OAK, .006); sack(g, (0, FY+.455, L0+.24), .52, .09, .28, srgb('#8f7f5e'), 9)
    text(g, '62', (0, FY+.40, L0+.006), np.stack([-X, Y, -Z], 1), .10, srgb('#c9bf9f'), WD, .16); g.box((s*0+.60, FY-.13, L1-.12), (.02, .17, .02), 'iron', IRON, .003); lamp(g, (-W-.17, FY+.02, L0+.02), .95, -1, case=BLACK)
    g.box((0, .47, .62), (.60, .025, .50), 'oak', OAK*.6, .004); [g.tube(np.array([(x, FY-.08, z), (x, .47, z)]), .007, 'iron', IRON, n=6) for x in (-.28, .28) for z in (.40, .84)]; g.tube(np.array([[A(.0+.17*math.cos(a), .50+.03*k, .62+.14*math.sin(a)) for a in np.linspace(0, PI2, 18, endpoint=False)] for k in range(1)])[0], .022, 'straw', srgb('#9a8658'), n=7, closed=True)
    S.node('body', g, KIND); em('bed', (0, FY+.016, .24)); em('horse', (0, 0, HZ_)); em('driverSeat', (0, FY+.56, L0+.24)); em('driverFeet', (0, FY+.05, L0-.15)); em('reinHands', (0, FY+.86, L0-.16)); em('walker', (-1.05, 0, HZ_-.5))
    for n_, x in (('wheelRL', -TW), ('wheelRR', TW)): q = Geo(); q.merge(wheel(R, 14, WC, None, .070, .090, .110, .30, .050, 'iron'), np.diag([-1., 1, 1]) if x < 0 else None); S.node(n_, q, KIND, (x, R, 0))
elif KIND == 'loads':                                          # each stands on y = 0 inside 1.04 x 2.1 m, long side along Z
    OAK = A(1, .88, .72); S.node(KIND, None)
    def cask(g, c, L=.92, r=.335, turn=0., seed=0):
        t = np.linspace(-1, 1, 9); pr = [(r*.80, -L/2+.04), (r*.80, -L/2)]+[(r*(.86+.14*(1-a*a)), a*L/2) for a in t]+[(r*.80, L/2), (r*.80, L/2-.04)]; [g.prism([(math.cos(q)*r*.81, math.sin(q)*r*.81) for q in np.linspace(0, PI2, 20, endpoint=False)], .024, 'oak', OAK*(.42+.2*np.random.default_rng(seed+e+3).random()), frame(X*e, unit(A(0, math.cos(turn), math.sin(turn)))), np.asarray(c, float)+X*e*(L/2-.055), .001) for e in (-1, 1)]
        g.lathe(pr, 'oak', OAK*(.55+.25*np.random.default_rng(seed).random()), axis=X, o=c, n=20, ang=12, up=A(0, math.cos(turn), math.sin(turn))); mottle(g.parts[-1], 14, .5, seed)
        for a, w in ((-.93, .045), (-.70, .035), (-.40, .035), (.40, .035), (.70, .035), (.93, .045)): b0, b1 = a*L/2-w/2, a*L/2+w/2; f = lambda x: r*(.86+.14*(1-(2*x/L)**2))+.004; g.lathe([(f(b0)-.006, b0), (f(b0), b0), (f(b1), b1), (f(b1)-.006, b1)], 'iron', srgb('#54423a'), axis=X, o=c, n=24)
        g.lathe([(0, 0), (.030, 0), (.024, .014), (0, .014)], 'oak', OAK*.5, np.asarray(c, float)+A(0, math.cos(turn), math.sin(turn))*(r-.004), A(0, math.cos(turn), math.sin(turn)), 10)
    b = Geo(); [cask(b, (rng.uniform(-.02, .02), .335, z), turn=t, seed=i) for i, (z, t) in enumerate(((-.70, .3), (0, -.4), (.70, .1)))]; [cask(b, (rng.uniform(-.03, .03), .335+.572, z), turn=t, seed=i+5) for i, (z, t) in enumerate(((-.35, -.2), (.35, .5)))]
    for z in (-1.045, 1.045): b.box((0, .05, z), (1.0, .10, .09), 'oak', OAK*.6, .010)
    for x in (-.30, .30): b.tube(spline([(x, .02, -1.09), (x, .42, -1.04), (x, 1.00, -.69), (x, 1.262, -.35), (x, 1.225, 0), (x, 1.262, .35), (x, 1.00, .69), (x, .42, 1.04), (x, .02, 1.09)], 40), .011, 'straw', srgb('#9a8658'), n=7)
    k = Geo()
    for i, z in enumerate((-.82, -.42, 0, .42, .82)):
        for x in (-.27, .27): sack(k, (x+rng.uniform(-.02, .02), 0, z), .46, rng.uniform(.66, .76), .38, srgb(('#b3a58a', '#a08f70', '#bdb096')[(i+(x > 0)) % 3]), i*2+(x > 0)+20, rng.uniform(-.06, .06))
    for i, (x, z) in enumerate(((-.05, -.55), (.06, .30))):                                                       # two thrown on top, on their sides
        q = Geo(); sack(q, (0, 0, 0), .48, .78, .30, srgb('#a99a7c'), 40+i); k.merge(q, rot(Y, .25-.6*i) @ rot(X, math.pi/2), (x, .80, z-.35))
    c = Geo()
    for i, (x, y, z, w, h, d, t) in enumerate(((-.26, 0, -.75, .48, .42, .56, .02), (.27, 0, -.72, .46, .46, .60, -.03), (-.25, 0, -.10, .50, .44, .60, -.02), (.26, 0, -.05, .48, .40, .62, .03), (0, 0, .66, .96, .50, .62, 0), (-.22, .43, -.45, .52, .38, .62, .10), (.25, .47, -.70, .44, .30, .50, -.12), (.05, .51, .62, .62, .34, .46, .15))): crate(c, (x, y, z), w, h, d, OAK*rng.uniform(.6, 1.05), t)
    P = np.array([[A(x*(.575+.02*math.sin(z*9)), .990+.05*math.cos(x*2.4)+.012*math.sin(x*11+z*7)-.55*smooth(.85, 1.12, abs(x)), z*.62-.42) for x in np.linspace(-1.12, 1.12, 19)] for z in np.linspace(-1, 1, 9)]); c.shell(P, .010, 'canvas', srgb('#6f7a5e'), flip=True, ang=80)
    m = Geo(); WAL = A(.62, .36, .22)                                                                          # a household on the move: wardrobe, table, chairs, bedding
    m.push(None, (-.24, 0, -.40)); m.box((0, .84, 0), (.50, 1.60, 1.02), 'varnish', WAL*.32, .006); m.box((0, 1.66, 0), (.58, .07, 1.12), 'varnish', WAL*.38, .02); m.box((0, .06, 0), (.56, .12, 1.08), 'varnish', WAL*.28, .012)
    for z in (-.245, .245): lining(m, rect((-.251, .86, z), Z, Y, .40, 1.32), .03, WAL*.18, -X, mat='varnish'); m.box((-.258, .86, z), (.016, 1.16, .30), 'varnish', WAL*.42, .008)
    m.rivet((-.262, .86, .02), -X, .014, 'brass', BRS); m.pop()
    m.push(rot(Y, .06), (.0, 0, .66)); m.box((0, .56, 0), (.92, .035, .66), 'oak', OAK*.55, .006); [m.box((x*.40, .28, z*.27), (.06, .54, .06), 'oak', OAK*.5, .008) for x in (-1, 1) for z in (-1, 1)]; m.pop()
    def chair(g, c, R):
        g.push(R, c); [g.rod((x*.18, 0, z*.17), (x*.17, .45 if z < 0 else .92, z*.16+.05*(z > 0)), .016, 'oak', OAK*.5, 8) for x in (-1, 1) for z in (-1, 1)]; g.box((0, .45, 0), (.40, .03, .38), 'straw', srgb('#b09a62'), .010)
        for y in (.18, .28): g.rod((-.17, y, -.17), (.17, y, -.17), .010, 'oak', OAK*.5, 6); g.rod((-.17, y, .17), (.17, y, .17), .010, 'oak', OAK*.5, 6)
        for y in (.62, .74, .87): g.box((0, y, .20), (.34, .05, .014), 'oak', OAK*.5, .004)
        g.pop()
    chair(m, (-.18, .60, .62), rot(Y, .5)); chair(m, (.22, 1.52, .74), rot(Z, math.pi) @ rot(Y, -.4))
    a = np.linspace(0, 5.6*math.pi, 70); rr = .055+.0105*a; sp = np.stack([a*0, .26+rr*np.cos(a), rr*np.sin(a)], 1); m.shell(np.array([sp+X*x for x in np.linspace(-.42, .42, 7)])+A(.0, 1.70, -.38), .045, 'canvas', srgb('#b8ad94'), ang=80); mottle(m.parts[-1], 6, .3)
    for x in (-.25, .25): m.tube(np.array([(x, 1.96+.262*math.cos(t), -.38+.262*math.sin(t)) for t in np.linspace(0, PI2, 24, endpoint=False)]), .008, 'straw', srgb('#8a7448'), n=6, closed=True)
    P = [(.27, .0, -.75), (.27, 0, -.20)]; [m.lathe([(0, 0), (.17, 0), (.19, .30), (.20, .34), (.17, .34), (.15, .30), (0, .28)], 'iron' if i else 'wicker', IRON*1.2 if i else A(1, 1, 1), p, n=20) for i, p in enumerate(P)]; m.box((.27, .52, -.74), (.34, .30, .46), 'oak', OAK*.45, .006); m.tube(spline([(.27, .34, -.20), (.27, .9, -.20), (.26, 1.25, -.16), (.10, 1.32, -.1)], 14), .055, 'iron', IRON, n=12)
    for z in (-.72, -.02): m.tube(spline([(-.53, .02, z), (-.535, .9, z), (-.54, 1.66, z), (-.24, 1.72, z), (.06, 1.66, z), (.30, .95, z), (.50, .02, z)], 30), .010, 'straw', srgb('#9a8658'), n=6)
    for n_, q in (('barrels', b), ('sacks', k), ('crates', c), ('furniture', m)): em(n_, (0, 0, 0)); S.node(n_+'Body', q, n_)
else:
    ZF, RF, RR, TW = -1.85, .46, .60, .74; COL = srgb('#3e5a62'); DKC = srgb('#22343a'); WC = srgb('#a8803a'); LN = srgb('#e0cf9a'); FY = .98; L0, L1 = -2.05, .85; TILT = srgb('#a79d84'); W = .62
    S.node(KIND, None, extras=dict(wheelRadiusFront=RF, wheelRadiusRear=RR, wheelbase=-ZF)); tl = Geo(); lt = Geo(); slats(g, (-W, FY, (L0+L1)/2), (W, FY, (L0+L1)/2), 9, L1-L0, .028, Z, 'oak', A(1, .9, .8), .04)
    for s in (-1, 1):
        g.box((s*.44, FY-.05, (L0+L1)/2), (.06, .08, L1-L0), WD, DKC, .008)
        for k, (y0, h) in enumerate(((FY+.02, .16), (FY+.185, .16), (FY+.35, .16))): g.box((s*W, y0+h/2, (L0+L1)/2), (.024, h, L1-L0), 'varnish', COL*(.94+.1*rng.random()), .004); mottle(g.parts[-1], 4, .4, k)
        u = Z*(-s); B_ = np.stack([u, Y, X*s], 1); lining(g, rect((s*(W+.012), FY+.265, (L0+L1)/2), u, Y, L1-L0-.14, .40, .06, 3), .007, LN, X*s, mat='varnish'); text(lt, 'BLANCHISSERIE', (s*(W+.012), FY+.265, (L0+L1)/2), B_, .19, LN, 'varnish', .16, .30, shade=DKC*.4)
        for z in (L0+.03, L1-.03): g.box((s*(W+.020), FY+.25, z), (.022, .56, .045), 'varnish', DKC, .005); [g.rivet((s*(W+.031), FY+.02+.16*k, z), X*s, .008, 'iron', IRON) for k in range(4)]
        g.box((s*W, FY+.525, (L0+L1)/2), (.05, .035, L1-L0+.02), 'varnish', DKC, .007)
        for y in (.62, .95): tl.tube(spline([(s*(W+.035), FY+y-.05, L0+.1), (s*(W+.045), FY+y-.06, -.6), (s*(W+.035), FY+y-.05, L1-.1)], 10), .004, 'straw', srgb('#8a7448'), n=6) if y < .7 else None
    # canvas tilt on ash hoops; the two faces stand 7 mm apart: with 4 mm the thinning in pack-glb.mjs let the inner one through in light patches
    prof = [(-W-.02, FY+.50), (-W-.03, FY+.80), (-W-.01, FY+1.12), (-W*.82, FY+1.34), (-W*.42, FY+1.45), (0, FY+1.48), (W*.42, FY+1.45), (W*.82, FY+1.34), (W+.01, FY+1.12), (W+.03, FY+.80), (W+.02, FY+.50)]; pr = spline([(a, b, 0) for a, b in prof], 41); hoops = np.linspace(L0+.10, L1-.04, 6); zz = np.linspace(L0-.02, L1+.02, 31); rows = []
    for z in zz: d = np.min(np.abs(z-hoops))/.27; sag = .030*min(d, 1)**1.3; q = pr.copy(); c = A(0, FY+.75, 0); q = q+(c-q)*sag+np.stack([.006*np.sin(q[:, 1]*21+z*13), .008*np.sin(q[:, 0]*9+z*7), q[:, 0]*0], 1); q[:, 2] = z; rows.append(q)
    tl.shell(np.array(rows), .007, 'canvas', TILT, flip=False, ang=80, inner=('canvas', TILT*.7)); last(tl, 6, 2.2, .45, 4)
    for z in hoops: q = pr+unit(A(0, FY+.75, 0)-pr)*.034+A(0, 0, z); tl.sweep(rrect(.012, .040, .003), q, 'oak', A(1, .95, .85), normal=unit((q-A(0, FY+.75, z))*A(1, 1, 0)))
    g.box((0, FY+.27, L1), (2*W, .52, .024), 'varnish', COL, .004); lining(g, rect((0, FY+.265, L1+.012), X, Y, 1.10, .40, .06, 3), .007, LN, Z, mat='varnish'); text(lt, 'LINGE FIN', (0, FY+.265, L1+.012), np.eye(3), .15, LN, 'varnish', .16, .26, shade=DKC*.4); g.box((0, FY+.30, L0+.62), (2*W-.03, .60, .02), 'oak', A(1, .9, .8), .003)
    for s in (-1, 1): g.tube(np.concatenate([[(s*.50, FY+.52, L1+.018)], [(s*.50, FY+.52-.045*k, L1+.022+.006*(k % 2)) for k in range(1, 8)]]), .0055, 'iron', IRON, n=6); g.box((s*.40, FY+.01, L1+.016), (.05, .10, .014), 'iron', IRON, .003)
    # wicker hampers of linen
    for x, z, c in ((-.29, .42, 1), (.29, .40, .9), (-.28, -.25, .85), (.30, -.28, 1.05)):
        P = np.array([[A(x, FY+.02+h*.46, z)+A(np.sign(np.cos(a))*abs(np.cos(a))**.5*.25*(1+.10*h), 0, np.sign(np.sin(a))*abs(np.sin(a))**.5*.29*(1+.10*h)) for a in np.arange(28)*PI2/28] for h in np.linspace(1, 0, 6)]); tl.grid(P, 'wicker', A(1, 1, 1)*c, True, 70); tl.tube(P[0], .014, 'wicker', A(.8, .8, .8), n=8, closed=True); Q = np.array([[A(x, FY+.44+.10*(1-r*r)+.015*math.sin(a*3+r*5+x*9), z)+A(np.sign(np.cos(a))*abs(np.cos(a))**.5*.26*r, 0, np.sign(np.sin(a))*abs(np.sin(a))**.5*.30*r) for a in np.arange(28)*PI2/28] for r in np.linspace(.02, 1, 7)]); tl.grid(Q, 'cloth_cotton' if 'cloth_cotton' in MATS else 'canvas', srgb('#d9d6cc'), True, 80)
    # driver's bench under the front of the tilt, footboard
    g.box((0, FY+.44, L0+.36), (1.10, .035, .38), 'oak', A(1, .9, .8), .006); cushion(g, (0, FY+.46, L0+.36), X, -Z, 1.04, .34, .07, 'leather', LEA*1.6, 5, 1, .008, 5, False); g.box((0, FY+.20, L0+.02), (1.18, .38, .022), 'varnish', COL, .004); P = np.array([[A(x*.56, y, z) for x in np.linspace(-1, 1, 5)] for z, y in ((L0+.02, FY+.0), (L0-.22, FY+.02), (L0-.36, FY+.10), (L0-.42, FY+.22))]); g.shell(P, .024, 'varnish', DKC, flip=False)
    FL = [lamp(g, (s*(W+.10), FY+.62, L0+.06), 1.05, s, case=BLACK) for s in (-1, 1)]; [g.box((s*(W+.05), FY+.64, L0+.06), (.08, .025, .025), 'iron', IRON, .003) for s in (-1, 1)]
    undercarriage(S, KIND, g, ZF, RF, RR, TW, WC, None, 12, 14, .050, True, .44, .070); S.node('body', g, KIND); em('tilt', (0, 0, 0)); S.node('tiltBody', tl, 'tilt'); S.node('letters', lt, 'tilt'); em('bed', (0, FY+.016, -.28)); em('driverSeat', (0, FY+.54, L0+.36)); em('driverFeet', (0, FY+.05, L0-.20)); em('reinHands', (0, FY+.82, L0-.02)); em('lampL', FL[0]); em('lampR', FL[1])
S.finish(.30, street_dirt(1.05, .95)); parts_ = {'loads': ('barrels', 'sacks', 'crates', 'furniture'), 'wagon': ('tilt',)}.get(KIND, ())
for n_ in parts_: S.far(n_+'_far', only=[n_+'Body'])['parent'] = n_
if KIND != 'loads': S.far(KIND+'_far', skip=['letters']+[n_+'Body' for n_ in parts_])
if '--noglb' not in argv: S.pack(f'public/models/{KIND}.glb', '--lods', '.2', '--lod-skip', '_far', '--lod-min', '^wheel=.34;^letters=1;^body=.41;^load/canvas=.41', '--simplify', '_far=.05;^(body|tiltBody|load)$=.52' if KIND != 'loads' else '_far=.07;Body=.6', '--pos', '12', '--nrm', '8', '--uv', '10')
if '--shots' in argv:
    want = argv[argv.index('--shots')+1:]; studio(size=(1500, 1000)); [show(S, only=lambda q, n_=n_: q == n_+'Body', off=(-3+2*i, 0, 0)) for i, n_ in enumerate(parts_)] if KIND == 'loads' else show(S); k = .62 if KIND == 'handcart' else 1.; m = {'handcart': -.4, 'loads': 0, 'cart': -.6}.get(KIND, -1.1)
    CAM = dict(side=((-9*k, 1.3, m), (0, 1.15*k**.5, m), 70), frontq=((-3.4*k, 1.7, -5.8*k), (0, 1.05*k, m), 45), rearq=((3.3*k, 1.75, 3.6*k), (0, 1.1*k**.5, m+.2), 45), close=((1.9, 1.5, -.9), (.2, .95, .1), 40))
    for n_, a in CAM.items():
        if n_ in want: shoot(f'artifacts/vehicles/{KIND}_{n_}.jpg', *a)
