"""French roadster bicycle, about 1895-96. Original geometry.
Blender -b --factory-startup --python-exit-code 1 --python tools/assets/bike/bike.py [-- --shots [names]] [--noglb]
Axes: glTF (+X right, +Y up, front -Z), metres. Origin: rear wheel's ground contact.
"""
import math, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'vehicles'))
from kit import *

argv = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
WR, WB, TR = .356, 1.12, .0205                     # wheel radius, wheelbase, tyre radius
BB = A(0, .285, -.452); HEAD = math.radians(68)
AX = A(0, math.sin(HEAD), math.cos(HEAD))          # steering axis, upwards (leans back)
SO = A(0, .711, -.9173)                            # origin of the steer node, on the axis
at = lambda y: SO+AX*((y-SO[1])/AX[1])
SEAT = A(0, .800, -.262); ST = unit(SEAT-BB)
BLACK = srgb('#0d0e10'); GOLD = srgb('#c9973a'); NI = srgb('#c9c6bd')*.55; STEEL = srgb('#8f8d88'); DARK = srgb('#3a3835'); BRASS = srgb('#c59a4a'); TYRE = srgb('#a39a8b'); LEA = srgb('#5a361f'); WICK = srgb('#b98a4e')
BAR = NI*.75                                       # rubbed plating: a clean mirror this thin only glitters
S = Scene()

def lug(g, a, d, r, L, mat='enamel', col=BLACK, n=20):
    """tapered sleeve on a tube with a gilt line at its edge; a: joint, d: direction"""
    d = unit(d); g.lathe([(r+.0028, 0), (r+.0028, L*.72), (r+.0016, L*.93), (r+.0004, L)], mat, col, a, d, n, 60)
    g.lathe([(r+.0004, L*1.03), (r+.00065, L*1.035), (r+.00065, L*1.07), (r+.0004, L*1.075)], 'gilt', GOLD, a, d, n)

# ================================================================ frame
f = Geo(); E = dict(mat='enamel', col=BLACK, n=20)
H0, H1 = at(.700), at(.838)
f.rod(H0, H1, .0172, **E, cap=.001)
for o, d in ((H0, AX), (H1, -AX)):                 # head cups
    f.lathe([(.0176, .020), (.0196, .0185), (.0200, .012), (.0215, .010), (.0215, -.001), (.0195, -.002)], 'nickel', NI, o, d, 28)
TT0, TT1 = SEAT+A(0, .006, 0), at(.812); DT1 = at(.730)
f.rod(TT0, TT1, .0136, **E); f.rod(BB, DT1, .0145, **E); f.rod(BB, SEAT+ST*.012, .0140, **E)
lug(f, TT0, TT1-TT0, .0136, .056); lug(f, TT1, TT0-TT1, .0136, .052); lug(f, DT1, BB-DT1, .0145, .058); lug(f, BB, DT1-BB, .0145, .066); lug(f, BB, ST, .0140, .064); lug(f, SEAT+ST*.014, -ST, .0140, .050)
for y, s in ((.812, .020), (.730, .024)): f.lathe([(.0178, -s), (.0196, -s+.004), (.0196, s-.004), (.0178, s)], 'enamel', BLACK, at(y), AX, 24, 60)
f.rod(BB-X*.036, BB+X*.036, .0205, 'enamel', BLACK, 28, cap=.0015)
for s in (-1, 1):
    f.lathe([(.0195, 0), (.0195, .002), (.0165, .004), (.0165, .006), (.0095, .0065), (.0095, .004)], 'steel', STEEL, BB+X*s*.036, X*s, 28)
    for k in range(6): q = k*PI2/6; f.lathe([(.0018, 0), (.0016, -.001), (0, -.001)], 'iron', DARK, BB+X*s*.0405+A(0, math.cos(q)*.0132, math.sin(q)*.0132), X*s, 6)
AXR = A(0, WR, 0)
for s in (-1, 1):                                  # stays, dropouts
    p = spline([BB+A(s*.020, .003, .022), BB+A(s*.036, .012, .07), A(s*.052, .335, -.12), A(s*.0585, WR-.004, -.030)], 18); f.tube(p, np.interp(np.linspace(0, 1, 18), [0, .5, 1], [.0095, .0105, .0075]), 'enamel', BLACK, 14)
    p = spline([SEAT+A(s*.017, -.006, .012), SEAT+A(s*.034, -.07, .042), A(s*.052, .56, -.107), A(s*.0585, WR+.032, -.010)], 18); f.tube(p, np.interp(np.linspace(0, 1, 18), [0, .3, 1], [.0085, .0085, .0068]), 'enamel', BLACK, 14)
    out = [(-.047, -.012), (-.012, -.017), (.012, -.017), (.018, -.006), (.018, .010), (.006, .018), (.014, .046), (.001, .050), (-.012, .018), (-.047, .006)]
    M = np.stack([Z, Y, -X], 1); hole = circle(12, .0052)
    f.prism([(a, b) for a, b in out], .006, 'enamel', BLACK, M, A(s*.0585, WR, 0), .0012, holes=[hole])
    lug(f, SEAT+A(s*.017, -.006, .012), A(s*.017, -.064, .030), .0085, .026, n=14)
    f.nut(A(s*.0615, WR, 0), X*s, .0165, .0085, 'nickel', NI, .006, turn=.3*s); f.lathe([(.0115, 0), (.0115, .0014), (.0055, .0014)], 'steel', STEEL, A(s*.0615, WR, 0), X*s, 20)
    f.rod(A(s*.0585, WR, .010), A(s*.0585, WR-.001, .034), .0025, 'steel', STEEL, 8); f.nut(A(s*.0585, WR, .019), Z, .008, .005, 'nickel', NI)   # chain adjuster
f.rod(A(-.033, .312, -.375), A(.033, .312, -.375), .006, **{**E, 'n': 12}); f.rod(A(-.034, .705, -.200), A(.034, .705, -.200), .0055, **{**E, 'n': 12})
f.rod(A(-.0615, WR, 0), A(-.110, WR, 0), .0085, 'steel', STEEL, 14, cap=.0015)      # mounting step
for i in range(5): f.lathe([(.0086, -.0012), (.0096, 0), (.0086, .0012)], 'steel', STEEL, A(-.082-i*.006, WR, 0), X, 14)
C = SEAT+ST*.018                                   # seat cluster: collar, bolt, pillar
f.lathe([(.0142, -.018), (.0172, -.015), (.0172, .012), (.0152, .015), (.0128, .015)], 'enamel', BLACK, C, ST, 24)
f.box(C+A(0, -.001, .0185), (.019, .018, .011), 'enamel', BLACK, .002); f.rod(C+A(-.0095, 0, .0195), C+A(.0125, 0, .0195), .003, 'steel', STEEL, 10); f.nut(C+A(.0095, 0, .0195), X, .010, .005, 'nickel', NI, .002); f.lathe([(.0055, 0), (.0055, .003), (.004, .0045), (0, .005)], 'nickel', NI, C+A(-.0095, 0, .0195), -X, 14)
PT = SEAT+ST*.074; f.rod(C, PT, .0127, 'nickel', NI, 24, cap=.001)
# pinstripes: gilt lines let into the enamel, both sides of the main tubes
def pin(a, b, r, side, t0, t1):
    d = unit(b-a); L = np.linalg.norm(b-a); n = unit(side-d*(side @ d)); w = np.cross(d, n)
    for k in (-.0021, .0021): q = np.array([a+d*(t0+(L-t0-t1)*t)+n*math.sqrt(r*r-k*k)+w*k for t in np.linspace(0, 1, 9)]); f.sweep(rrect(.0003, .0007, .0001), q, 'gilt', GOLD, normal=n)
for s in (-1, 1): pin(TT0, TT1, .0136, X*s, .068, .066); pin(BB, DT1, .0145, X*s, .080, .070); pin(BB, SEAT, .0140, X*s, .078, .064)
# head badge: oval, engraved ring, no maker's name
bz = np.cross(X, AX); bz = bz if bz[2] < 0 else -bz; M = np.stack([X, AX, np.cross(X, AX)], 1); M = np.stack([-X, AX, np.cross(-X, AX)], 1); bo = at(.7705)+M[:, 2]*.0172
gr = [[bo+M @ A(math.sin(q)*r*.0125, math.cos(q)*r*.0155, (math.sqrt(max(.0185**2-(math.sin(q)*r*.0125)**2, 0))-.0185)+h) for q in np.linspace(0, PI2, 28, endpoint=False)] for r, h in ((1, -.0006), (1, .0006), (.93, .0012), (.84, .0012), (.80, .0005), (.70, .0005), (.45, .0008), (.42, .0014), (.02, .0016))]
f.grid(gr, 'brass', BRASS, True, 30, flip=True)
S.node('bike'); S.node('frame', f, 'bike')

# ================================================================ saddle
sd = Geo(); so = PT+A(0, .026, 0)
prof_t = [0, .012, .035, .08, .2, .38, .55, .7, .84, .94, 1]; prof_w = [.0015, .0125, .0195, .0235, .0262, .031, .046, .071, .094, .100, .094]; prof_y = [.0125, .0235, .0285, .0305, .029, .0225, .0205, .0245, .034, .041, .041]; prof_d = [.0005, .017, .029, .034, .040, .043, .044, .044, .043, .040, .030]
def saddle(t, s):
    """t nose to tail, s -1..1 across"""
    w, y, d = (float(np.interp(t, prof_t, k)) for k in (prof_w, prof_y, prof_d)); a = abs(s); z = -.152+.275*t
    zz = z-(.030*(1-(a/.62)**2) if a < .62 else 0)*0 - .014*smooth(.8, 1, t)*float(smooth(0, .45, a))
    if a < .62: k = a/.62; x = w*math.sin(k*math.pi/2*.92)/math.sin(math.pi/2*.92); yy = y-.012*(1-math.cos(k*math.pi/2))*(1+.8*t)
    else: k = (a-.62)/.38; r = .012; x = w+r*.33*math.sin(k*math.pi)-.005*k*(1+2*(1-t)); yy = y-.012*(1+.8*t)-d*k**1.15
    return A(math.copysign(x, s), yy, zz)
from_t = np.concatenate([np.linspace(0, .316, 11)[:-1]**2, np.linspace(.1, .9, 30)[:-1], np.linspace(.9, 1, 7)]); ss = np.sign(np.linspace(-1, 1, 41))*np.abs(np.linspace(-1, 1, 41))**.9
SG = np.array([[saddle(t, s) for s in ss] for t in from_t]); SG[0, :, 2] -= .004*(1-np.abs(ss)); SG[-1, :, 2] += .004*(1-ss**2)
V_ = SG.reshape(-1, 3); wear = np.exp(-((V_[:, 2]-.055)/.045)**2-((np.abs(V_[:, 0])-.045)/.03)**2)+.6*np.exp(-((V_[:, 2]+.13)/.03)**2)
lc = LEA[None]*(.62+.9*fbm(V_, 60, 5)[:, None])*(1+.7*wear[:, None]*A(1, .9, .75)[None]); lc *= (1-.45*smooth(.0, -.028, V_[:, 1]-.01))[:, None]
sd.shell(SG, .0042, 'leather', lc, 60, inner=('leather', LEA*.45))
def srivet(t, s, r):
    e = 1e-3; n_ = unit(np.cross(saddle(t, s+e)-saddle(t, s-e), saddle(min(t+e, 1), s)-saddle(t-e, s)))*1.; n_ = n_ if n_[1] > 0 else -n_; sd.rivet(saddle(t, s)+n_*.0001, n_, r, 'copper', srgb('#b87345'), 14, .5)
for q in (-.50, -.27, 0, .27, .50): srivet(.915, q, .0046)
for q in (-.42, .42): srivet(.075, q, .0040)
W = dict(mat='nickel', col=NI*.8, n=10)
sd.tube(spline([A(-.062, .008, .098), A(-.030, .012, .112), A(.030, .012, .112), A(.062, .008, .098)], 20), .0045, **W)      # cantle plate wire
for s in (-1, 1):
    sd.helix(A(s*.058, -.052, .092), A(s*.058, .006, .098), .0165, .0030, 4.5, 'nickel', NI*.8, 8, 18)
    sd.tube(spline([A(s*.058, -.052, .092), A(s*.050, -.055, .055), A(s*.022, -.040, .012), A(s*.0155, -.032, -.035), A(s*.0125, -.012, -.095), A(s*.010, .012, -.138)], 32), .0036, **W)
sd.tube(arc(A(0, .012, -.138), .010, 0, math.pi, 10, X, -Z), .0036, **W); sd.box(A(0, .012, -.142), (.026, .010, .018), 'nickel', NI*.7, .002)
sd.rod(A(0, .013, -.150), A(0, .010, -.118), .0035, 'steel', STEEL, 10); sd.nut(A(0, .0125, -.128), Z, .010, .006, 'nickel', NI)
sd.box(A(0, -.034, -.012), (.050, .014, .030), 'nickel', NI*.75, .003); sd.rod(A(-.032, -.034, -.012), A(.032, -.034, -.012), .005, 'steel', STEEL, 12); [sd.nut(A(s*.0255, -.034, -.012), X*s, .014, .007, 'nickel', NI, .002) for s in (-1, 1)]
sd.lathe([(.0150, -.056), (.0165, -.054), (.0165, -.036), (.012, -.026)], 'nickel', NI*.8, (0, 0, -.004), Y, 20)
# tool bag, strapped under the tail
sd.push(rot(X, .12), (0, -.040, .118)); tb = Geo(); sec = rrect(.050, .062, .018, 4)
q = np.array([A(-.078, 0, 0), A(-.074, 0, 0), A(-.04, 0, 0), A(0, 0, 0), A(.04, 0, 0), A(.074, 0, 0), A(.078, 0, 0)]); sd.sweep(sec, q, 'leather', LEA*.55, normal=Y, scale=[.80, .97, 1.02, 1.04, 1.02, .97, .80])
fl = np.array([[A(x, .0265*math.cos(a)+.001, .034*math.sin(a)+.0015) if a < 1.9 else A(x, .0265*math.cos(a)-.002, .034) for a in np.linspace(-.6, 2.2, 14)] for x in np.linspace(-.066, .066, 9)]); sd.shell(fl, .0022, 'leather', LEA*.62, flip=True)
for x in (-.036, .036):
    p = np.array([A(x, .031*math.cos(a), .0385*math.sin(a)) for a in np.linspace(-2.2, 2.35, 26)]); nn = np.array([A(0, math.cos(a), math.sin(a)) for a in np.linspace(-2.2, 2.35, 26)]); sd.sweep(rrect(.0022, .013, .0007), p, 'leather', LEA*.5, normal=nn)
    bz_ = A(x, -.006, .0395); sd.tube(np.array([bz_+A(a, b, .001) for a, b in rrect(.017, .015, .002, 2)]), .0011, 'nickel', NI, n=8, closed=True); sd.rod(bz_+A(0, .007, .002), bz_+A(0, -.007, .003), .0009, 'nickel', NI, 6)
sd.pop()
S.node('saddle', sd, 'bike', so, extras=dict(top='hips sit at saddle + (0, .034, .04)')); S.node('saddleSeat', None, 'saddle', (0, .034, .040))

# ================================================================ steer: node tilted to the head angle; fork turns about its local Y
RS = np.stack([X, AX, np.cross(X, AX)], 1); inv = lambda p: (np.asarray(p, float)-SO) @ RS
S.node('steer', None, 'bike', SO, RS)
k = Geo(); k.push(RS.T, -RS.T @ SO)                # author the fork in bike space
FA = A(0, WR, -WB); CR = at(.679)
k.rod(CR-AX*.006, at(1.020), .0110, 'nickel', NI, 22)
k.lathe([(.021, -.013), (.0215, -.011), (.0215, .008), (.019, .011), (.013, .012)], 'nickel', NI, CR, AX, 28)
k.box(CR-AX*.004, (.092, .021, .026), 'enamel', BLACK, .006, RS)
for s in (-1, 1):
    p = spline([CR+A(s*.0385, .002, 0), CR+A(s*.0390, -.09, -.034), A(s*.0415, .490, -1.022), A(s*.0430, .405, -1.077), A(s*.0440, WR+.004, -WB)], 28)
    t = np.linspace(0, 1, 28); k.sweep(circle(16), p, 'enamel', BLACK, normal=Z, scale=np.stack([np.interp(t, [0, .5, 1], [.0135, .0115, .0070]), np.interp(t, [0, .5, 1], [.0095, .0085, .0060])], 1), cap=.001)
    d = unit(p[3]-p[0]); k.sweep(circle(16), np.array([p[0]+A(0, .008, 0), p[2], p[4]]), 'enamel', BLACK, normal=Z, scale=np.array([[.0165, .0125], [.0162, .0122], [.0138, .0102]]))
    k.lathe([(.0165, 0), (.0160, .003), (.0125, .0062), (.0065, .0082), (0, .0086)], 'enamel', BLACK, p[0]+A(0, .008, 0)-A(0, .0006, 0), -d, 18, 70)
    k.sweep(circle(16), np.stack([p[4]+d*.002, p[4]+d*.0035]), 'gilt', GOLD, normal=Z, scale=np.array([[.0138, .0099]]*2))
    k.prism([(math.cos(a)*.0135, math.sin(a)*.0135) for a in np.linspace(0, PI2, 20, endpoint=False)], .005, 'enamel', BLACK, frame(X), A(s*.0445, WR, -WB), .001, holes=[circle(10, .0046)])
    k.nut(A(s*.0480, WR, -WB), X*s, .0155, .008, 'nickel', NI, .005, turn=.2); k.lathe([(.0105, 0), (.0105, .0013), (.005, .0013)], 'steel', STEEL, A(s*.0470, WR, -WB), X*s, 20)
    fr = CR+(A(s*.041, .490, -1.022)-CR)*A(1, .46, .46); k.lathe([(.0125, -.008), (.0145, -.006), (.0145, .006), (.0125, .008)], 'nickel', NI, fr, d, 18); k.rod(fr+X*s*.012, fr+X*s*.052, .0052, 'steel', STEEL, 12); k.rod(fr+X*s*.018, fr+X*s*.054, .0098, 'rubber', srgb('#4a4641'), 16, cap=.002); [k.lathe([(.0099, -.001), (.0112, 0), (.0099, .001)], 'rubber', srgb('#4a4641'), fr+X*s*(.023+i*.005), X, 16) for i in range(6)]
# locknut, lamp-less head clip, stem
k.nut(at(.8575), AX, .034, .009, 'nickel', NI, sides=8); k.lathe([(.0205, .0), (.0215, .002), (.0215, .007), (.0195, .009), (.0125, .010)], 'nickel', NI, at(.847), AX, 32)
for i in range(32): q = i*PI2/32; k.box(at(.8511)+RS @ A(math.cos(q)*.0213, 0, math.sin(q)*.0213), (.0011, .0065, .0014), 'nickel', NI, .0004, RS @ rot(Y, -q))
T0 = at(1.035); k.lathe([(.0110, -.030), (.0132, -.028), (.0135, -.010), (.0150, .0), (.0150, .010), (.0135, .0135), (.0075, .0145), (.0075, .0125), (0, .0125)], 'nickel', NI, T0, AX, 28); k.nut(T0+AX*.0125, AX, .0125, .006, 'nickel', NI, .0)
fwd = unit(np.cross(AX, X)); fwd = fwd if fwd[2] < 0 else -fwd; BC = T0+fwd*.030+A(0, .001, 0)                       # bar clamp ahead of the stem
k.rod(T0, BC, .0112, 'nickel', NI, 20, r2=.0100); k.rod(BC-X*.021, BC+X*.021, .0158, 'nickel', NI, 28, cap=.002)
[k.lathe([(.0160, -.001), (.0167, 0), (.0160, .001)], 'nickel', NI, BC+X*x, X, 28) for x in (-.015, .015)]
k.rod(BC+A(0, -.0145, -.004), BC+A(0, -.027, -.007), .0062, 'nickel', NI, 14); k.nut(BC+A(0, -.0255, -.0068), A(0, -1, -.25), .0105, .006, 'nickel', NI, .003)
# raised, swept back 35 degrees: the fists come 30 cm ahead of the hips and close across the grip
bar = [BC+A(0, 0, 0), BC+A(.030, 0, 0), BC+A(.080, .014, -.010), BC+A(.122, .044, -.004), BC+A(.148, .066, .034), BC+A(.170, .073, .085), BC+A(.205, .071, .122), BC+A(.250, .066, .153), BC+A(.288, .060, .178)]
full = np.array([p*A(-1, 1, 1) for p in bar[:0:-1]]+bar); BP = spline(full, 73); V_ = BP
tar = lambda P, c, a=.5, fq=70, sd_=3: c[None]*(1-a*smooth(.45, .75, fbm(P, fq, 4, sd_)))[:, None]
g_ = k.tube(BP, .0115, 'steel', BAR, n=16); g_['C'] = tar(g_['V'], BAR, .45); half = resample(BP[36:], 200); L_ = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(half, axis=0), axis=1))])
G_LEN = .118; G0 = L_[-1]-G_LEN+.004
def along(d): return np.array([np.interp(d, L_, half[:, c]) for c in range(3)])
grip_c = along(G0+G_LEN*.5); gd = unit(along(L_[-1])-along(G0))
for s in (-1, 1):
    F_ = A(s, 1, 1); ts = np.linspace(0, 1, 64); P = np.array([along(min(G0+t*G_LEN, L_[-1])) for t in ts]); P += np.maximum(0, G0+ts*G_LEN-L_[-1])[:, None]*gd; P = P*F_
    r = np.interp(ts, [0, .03, .08, .3, .55, .75, .87, .94, .97, 1], [.0135, .0146, .0152, .0163, .0170, .0165, .0157, .0146, .0138, .0125])
    c = k.tube(P, r, 'cork', (1, 1, 1), n=44, cap=.001); V = c['V']; sp = fbm(V, 330, 3, 11); lp = noise(V, 160, 5); sheet = np.abs((np.linalg.norm(V-P[0], axis=1)*1000/11.7) % 1-.5)
    pit = smooth(.60, .74, sp); base = srgb('#b98a56')[None]*(.72+.5*fbm(V, 75, 4, 2))[:, None]; c['C'] = base*(1-.72*pit)[:, None]*(1-.30*smooth(.62, .8, lp))[:, None]*(1-.35*smooth(.06, .0, sheet))[:, None]*A(1, .97, .92); hand = smooth(.3, .8, ts)*smooth(1.0, .8, ts)
    ctr = P[np.clip(np.argmin(np.linalg.norm(V[:, None]-P[None], axis=2), 1), 0, 63)]; V -= unit(V-ctr)*(pit*.00045+.0002*smooth(.03, 0, sheet))[:, None]
    for q, rr in ((P[0], .0139), (P[-1], .0139)):
        d = gd*F_*(1 if q is P[0] else -1) if False else unit((P[1]-P[0]) if q is P[0] else (P[-2]-P[-1])); k.lathe([(.0112, -.004), (.0136, -.0035), (.0146, -.001), (.0146, .004), (.0138, .0052)] if q is P[0] else [(0, -.0065), (.006, -.0060), (.0115, -.0035), (.0142, .000), (.0146, .0025), (.0146, .0065), (.0138, .0075)], 'nickel', NI, q, d, 30, 50)
# bell on the left of the clamp
bp = along(.082)*A(-1, 1, 1); bt = unit(along(.090)-along(.074))*A(-1, 1, 1); bu = unit(Y-bt*(Y @ bt)); k.lathe([(.0113, -.0065), (.0132, -.0055), (.0132, .0055), (.0113, .0065)], 'nickel', NI, bp, bt, 22); k.rod(bp+bu*.012, bp+bu*.026, .0055, 'nickel', NI, 14)
bo_ = bp+bu*.0245; BF = frame(bu, -Z)
k.lathe([(.0060, 0), (.0235, .0005), (.0250, .0015), (.0250, .0060), (.0235, .0072), (.006, .0072)], 'nickel', NI*.85, bo_, bu, 40)
k.lathe([(.0245, .0085), (.0262, .0080), (.0268, .0092), (.0263, .0125), (.0247, .0175), (.0215, .0225), (.0165, .0262), (.0105, .0282), (.0055, .0288), (.0052, .0300), (.0036, .0315), (0, .0318)], 'nickel', NI, bo_, bu, 48, 50)
k.lathe([(.0245, .0085), (.0235, .0125), (.021, .018), (.012, .024)][::-1], 'nickel', NI*.5, bo_, bu, 40, 50)
lv = np.array([bo_+BF @ A(*p) for p in ((.018, .010, .0035), (.024, .016, .0035), (.030, .021, .0045), (.036, .024, .008))]); k.sweep(rrect(.0018, .007, .0006), spline(lv, 10), 'nickel', NI, normal=bu, scale=np.linspace(1, 1.35, 10)); k.rivet(lv[0]+bu*.001, bu, .003, 'steel', STEEL)
# lamp bracket and oil lamp on the right fork blade
LB = CR+A(.041, -.062, -.026); k.lathe([(.0125, -.011), (.0150, -.009), (.0150, .009), (.0125, .011)], 'nickel', NI, LB, unit(A(0, 1, .4)), 20); k.sweep(rrect(.004, .018, .001), spline([LB+A(.012, 0, -.004), LB+A(.034, .000, -.010), LB+A(.044, .012, -.012), LB+A(.044, .052, -.012)], 14), 'nickel', NI*.8, normal=[A(0, 1, 0)]*5+[A(.7, .7, 0)]*3+[A(1, 0, 0)]*6)
LO = LB+A(.062, -.010, -.056)
def lamp(g, O, k_=1.):
    """small bicycle oil lamp, 14 cm high, lens to -Z"""
    g.push(np.eye(3)*k_, O); N_ = NI*.9
    g.lathe([(0, -.050), (.027, -.050), (.0295, -.048), (.0295, -.022), (.0270, -.0195), (.0255, -.0185), (.0255, -.0165), (.0300, -.0155), (.0315, -.0135), (.0315, -.0085), (.0300, -.0065)], 'nickel', N_, n=36)
    dk = [(.0300, -.0065), (.0310, .0), (.0310, .040), (.0290, .0455), (.0285, .049), (.0210, .056), (.0200, .058), (.0200, .0675), (.0240, .069), (.0245, .0715), (.0190, .076), (.0110, .0800), (.0045, .0815), (.0040, .0860), (0, .0865)]
    g.lathe(dk, 'nickel', N_, n=36)
    for q in np.linspace(0, PI2, 14, endpoint=False): g.rod(A(math.cos(q)*.0202, .0605, math.sin(q)*.0202), A(math.cos(q)*.0202, .0655, math.sin(q)*.0202), .0016, 'iron', DARK*.3, 6, cap=.0004)
    g.lathe([(.0245, .020), (.0245, .034), (.0262, .036), (.0300, .0405), (.0335, .0480), (.0350, .0490), (.0350, .0510), (.0330, .0505), (.0270, .0430), (.0255, .0400)], 'nickel', N_, (0, .018, 0), -Z, 40, 40)
    g.lathe([(.0255, .0405), (.0262, .0400), (.0225, .0450), (.0150, .0490), (.0070, .0507), (0, .0510)][::1], 'glass', srgb('#dfe6df'), (0, .018, 0), -Z, 36, 60); g.lathe([(.0245, .030), (.018, .022), (0, .016)], 'nickel', N_*.9, (0, .018, 0), -Z, 28, 60)
    g.tube(spline([A(0, .006, -.026), A(.0035, .012, -.026), A(.0022, .020, -.026), A(0, .031, -.026)], 8), [.0018, .0038, .0030, .0004], 'flame', srgb('#ffca70'), n=8)
    for s, c in ((1, '#1f8a56'), (-1, '#b8262a')): g.lathe([(.0100, .028), (.0100, .0325), (.0088, .0335), (.0078, .0325)], 'nickel', N_, (0, .020, 0), X*s, 20); g.lathe([(.0080, .0322), (.0055, .0348), (0, .0358)], 'glass', srgb(c), (0, .020, 0), X*s, 16, 70)
    g.box(A(0, .005, .034), (.022, .046, .006), 'nickel', N_*.8, .0015); g.tube(arc(A(0, .078, 0), .021, .1, math.pi-.1, 14, X, Y), .0014, 'nickel', N_, n=8); g.lathe([(.0058, 0), (.0062, .001), (.0062, .005), (.0058, .006), (0, .006)], 'brass', BRASS, (.0285, -.035, 0), X, 14)
    g.pop()
lamp(k, LO)
k.box(LO+A(-.016, .005, .036), (.018, .040, .004), 'nickel', NI*.8, .001)
k.pop(); S.node('fork', k, 'steer')

# ================================================================ brake: lever on the right bar, rod, spoon on the tyre
def bspace(): g = Geo(); g.push(RS.T, -RS.T @ SO); return g
b = bspace(); PV = along(.112)+A(0, -.020, -.004); RT = A(.020, 1.025, at(1.025)[2]-.036); RB = A(0, .748, -1.008)
k2 = S.names['fork']['geo']; k2.push(RS.T, -RS.T @ SO)
for y in (.945, .80): c_ = at(y); z_ = RT+(RB+A(.020, 0, 0)-RT)*((RT[1]-y)/(RT[1]-RB[1])); k2.lathe([(.0112 if y > .9 else .0174, -.004), (.0140 if y > .9 else .0205, -.003), (.0140 if y > .9 else .0205, .003), (.0112 if y > .9 else .0174, .004)], 'nickel', NI, c_, AX, 20); k2.rod(c_+A(.010, 0, -.010), z_, .0032, 'nickel', NI, 8); k2.lathe([(.0036, -.005), (.0058, -.0045), (.0058, .0045), (.0036, .005)], 'nickel', NI, z_, unit(RT-RB-A(.02, 0, 0)), 14)
bq = along(.112); k2.lathe([(.0113, -.007), (.0130, -.006), (.0130, .006), (.0113, .007)], 'nickel', NI, bq, unit(along(.12)-along(.104)), 20); [k2.box(PV+unit(along(.12)-along(.104))*w+A(0, .006, 0), (.0025, .020, .013), 'nickel', NI, .0008) for w in (-.0055, .0055)]; k2.pop()
end = along(L_[-1]-.030); lv = spline([RT+A(0, .002, 0), RT*.45+PV*.55+A(0, .001, -.004), PV, along(.20)+A(-.004, -.036, .004), along(G0-.012)+A(-.006, -.046, 0), along(G0+.045)+A(-.005, -.049, 0), end+A(-.004, -.050, 0), end+A(-.003, -.054, .010)], 44)
t = np.linspace(0, 1, 44); lever = bspace(); q = lever.sweep(circle(9), lv, 'steel', BAR, normal=Y, scale=np.stack([np.interp(t, [0, .2, .4, .95, 1], [.0034, .0040, .0036, .0028, .0022]), np.interp(t, [0, .3, .5, 1], [.0034, .0050, .0060, .0062])], 1), cap=.001); q['C'] = tar(q['V'], NI, .4)
lever.lathe([(0, -.0065), (.0058, -.006), (.0058, .006), (0, .0065)], 'nickel', NI, PV, unit(along(.12)-along(.104)), 14); lever.lathe([(0, -.004), (.0052, -.0035), (.0052, .0035), (0, .004)], 'nickel', NI, lv[0], X, 14)
S.node('brakeLever', Geo(), 'fork', inv(PV)); lg = S.names['brakeLever']['geo']; lg.merge(lever, t=-inv(PV))
b.rod(RT, RB+A(.020, 0, 0)*1., .0034, 'steel', BAR, 10); b.lathe([(.0033, .0), (.0050, .001), (.0050, .014), (.0033, .015)], 'nickel', NI, RT+(RB-RT)*.42, unit(RT-RB), 12)
b.tube(spline([RB+A(.020, .001, 0), RB+A(.012, -.010, -.004), RB+A(.0, -.017, -.010)], 10), .0036, 'nickel', NI, n=10)
FA_ = A(0, WR, -WB); r0 = WR+.0035; a0 = math.atan2(RB[1]-.017-WR, RB[2]-.010+WB); th = np.linspace(a0-.115, a0+.115, 10)
sp_ = np.array([[FA_+A(x*.018, math.sin(q)*(r0+.006*(abs(x)**2)*0+.004*(1-x*x)*0-.0085*x*x*.7), math.cos(q)*(r0-.0085*x*x*.7)) for x in np.linspace(-1, 1, 9)] for q in th]); b.shell(sp_+unit(sp_-FA_)*.0045, .0022, 'nickel', NI, flip=True); b.shell(sp_+unit(sp_-FA_)*.0024, .0030, 'rubber', srgb('#2a2624'), flip=True)
b.rod(RB+A(0, -.012, -.008), FA_+A(0, math.sin(a0), math.cos(a0))*(r0+.004), .0055, 'nickel', NI, 12)
S.node('brakeRod', b, 'fork', extras=dict(slide='position.y 0 .. -0.002 presses the spoon on the tyre; lever turns about local Z with it'))

# ================================================================ basket: woven willow, hung on two straps from the bar
bk = bspace(); O = A(0, .822, -1.090); HT = .200; ns, nr = 30, 21
def hoop(q, v):                                    # stadium-like oval, wider at the top
    a, c = .150+.036*v, .098+.026*v; e = 2/3.0; cs, sn = math.cos(q), math.sin(q)
    return O+A(a*math.copysign(abs(cs)**e, cs), HT*v, c*math.copysign(abs(sn)**e, sn)-.016*v+.0*v)
qs = (np.arange(ns)+.5)*PI2/ns
_u = np.linspace(0, PI2, 721); _L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(np.array([hoop(q, .5) for q in _u]), axis=0), axis=1))]); par = lambda fr: np.interp(np.mod(fr, 1)*_L[-1], _L, _u)
def nrm(q, v): d = hoop(q+.01, v)-hoop(q-.01, v); return unit(np.cross(A(0, 1, 0), d))*1.
rng = np.random.default_rng(4)
for i in range(ns): bk.tube(np.array([hoop(par((i+.5)/ns), v) for v in np.linspace(-.01, 1.0, 5)]), .0024, 'willow', WICK*(.75+.3*rng.random()), n=5)
nq = ns*3
for r in range(nr):
    v = .02+.93*r/(nr-1); P = []; pair = 2 if r in (0, 1, 10, 11, 19, 20) else 1
    for j in range(nq): q = par((j+.5)/nq); w = (1 if (j+1)//3 % 2 == r % 2 else -1)*(.0034 if j % 3 == 1 else 0); P.append(hoop(q, v)+nrm(q, v)*(w)+A(0, .0005*math.sin(j*.7+r*2.1), 0))
    P = np.array(P); c = bk.tube(P, .0041*(.93+.14*rng.random()), 'willow', (1, 1, 1), n=5, closed=True); V = c['V']; c['C'] = WICK[None]*(.62+.62*fbm(V, 38, 3, r)+.10*(rng.random()-.5))[:, None]*A(1, .96, .9)*(1-.45*smooth(.66, .82, noise(V, 55, 40+r)))[:, None]
for h, rr, amp, turns in ((1.0, .0046, .0052, 45), (0.0, .0040, .0036, 39)):      # plaited border and foot
    for ph in (0, PI2/3, 2*PI2/3):
        j = np.arange(turns*4); q = np.array([par(x/(turns*4)) for x in j]); a = j/4*PI2+ph; P = np.array([hoop(x, h)+nrm(x, h)*math.cos(y)*amp+A(0, math.sin(y)*amp*.75+.002, 0) for x, y in zip(q, (a-ph)/3+ph)])
        c = bk.tube(P, rr*.86, 'willow', (1, 1, 1), n=5, closed=True); c['C'] = WICK[None]*(.7+.55*fbm(c['V'], 45, 3, int(ph*9)))[:, None]
for i in range(15):                                # woven floor
    z = -.082+.164*i/14; hw = .150*(max(0, 1-abs(z/.098)**3))**(1/3); xs = np.linspace(-hw, hw, 13); bk.tube(np.array([O+A(x, .004+.0030*math.cos(x/.03*math.pi/2+i*math.pi), z) for x in xs]), .0052, 'willow', WICK*(.55+.25*rng.random()), n=6, ry=.0032)
for x in np.arange(-3.5, 4)*.04: hw = .098*(max(0, 1-abs(x/.150)**3))**(1/3); bk.rod(O+A(x, .004, -hw), O+A(x, .004, hw), .0028, 'willow', WICK*.55, 6)
for s in (-1, 1):                                  # straps round the bar and through the weave
    x = s*.052; bc = along(.052)*A(s, 1, 1); q_ = min((abs(hoop(q, .82)[0]-x)+(9 if hoop(q, .82)[2] < O[2] else 0), q) for q in np.linspace(0, PI2, 400))[1]; w1 = hoop(q_, .90); w0 = hoop(q_, .66); x = bc[0]
    loop = spline([bc+A(0, .0135, .002), bc+A(0, .006, .0125), bc+A(0, -.008, .0115), A(x, w0[1]+.01, w0[2]+.0085), A(x, w0[1]-.004, w0[2]-.001), A(x, w0[1]+.006, w0[2]-.0085), A(x, w1[1]-.01, w1[2]-.0085), A(x, w1[1]+.020, w1[2]-.006), bc+A(0, .010, -.010)], 84, True)
    T_, _ = frames(loop, None, True); nn = np.cross(T_, X); nn *= np.sign(((loop-loop.mean(0))*nn).sum()); c = bk.sweep(rrect(.0026, .016, .0008), loop, 'leather', LEA*.8, normal=nn, closed=True)
    m = loop[20]; tz = unit(T_[20]); nz = nn[20]; bk.tube(np.array([m+X*a+tz*e+nz*.0022 for a, e in rrect(.021, .017, .002, 2)]), .0013, 'brass', BRASS, n=8, closed=True); bk.rod(m-tz*.008+nz*.003, m+tz*.008+nz*.003, .0010, 'brass', BRASS, 6)
sx = CR+A(0, .10, 0)                               # stay from the head to the basket's foot
for s in (-1, 1): bk.tube(spline([at(.86)+A(s*.016, .012, -.012), A(s*.030, .872, -.955), A(s*.045, .818, -1.00), A(s*.050, .8145, -1.15)], 18), .0030, 'nickel', NI*.7, n=8)
bk.rod(A(-.055, .8145, -1.135), A(.055, .8145, -1.135), .0030, 'nickel', NI*.7, 8); bk.rod(A(-.055, .8145, -1.04), A(.055, .8145, -1.04), .0030, 'nickel', NI*.7, 8)
bk.pop(); S.node('basket', bk, 'fork')

# ================================================================ wheels
def sprocket(g, nt, th, mat, col, x, arms):
    """toothed ring with separate convex teeth, so nothing depends on filling one big star"""
    pr = .0254/2/math.sin(math.pi/nt); rt = pr-.0052; ri = pr-.0135 if arms else .0125; o = A(x, 0, 0); Fx = frame(X)
    g.lathe([(ri, -th/2+.0006), (ri+.0006, -th/2), (rt-.0006, -th/2), (rt, -th/2+.0006), (rt, th/2-.0006), (rt-.0006, th/2), (ri+.0006, th/2), (ri, th/2-.0006), (ri, -th/2+.0006)], mat, col, o, X, nt*4)
    for i in range(nt):
        q = (i+.5)*PI2/nt; w = PI2/nt; T = [(rt-.0012, -.335*w), (rt+.0016, -.255*w), (pr+.0020, -.17*w), (pr+.0046, -.09*w), (pr+.0050, 0), (pr+.0046, .09*w), (pr+.0020, .17*w), (rt+.0016, .255*w), (rt-.0012, .335*w)]
        g.prism([(math.cos(q+a)*r, math.sin(q+a)*r) for r, a in T], th-.0004, mat, col, Fx, o, .0008)
    for i in range(arms):
        q = i*PI2/arms; e = [(.022, -.0085), (.034, -.0062), (.048, -.0062), (ri+.0008, -.0110), (ri+.0015, 0), (ri+.0008, .0110), (.048, .0062), (.034, .0062), (.022, .0085)]; c_, s_ = math.cos(q), math.sin(q)
        g.prism([(a*c_-b*s_, a*s_+b*c_) for a, b in e], th-.0008, mat, col, Fx, o, .0008)
def wheel(name, parent, t, nsp, fl, fr_, hub, rear=False):
    w = Geo(); RC = WR-TR; n = 120
    # tyre: smooth crown worn flat a little, moulded ribs, seam to the rim
    a = np.linspace(-2.35, 2.35, 25); sec = [(TR*math.cos(q), TR*math.sin(q)) for q in a]; sec = np.array([(x*(1 if abs(y) > .008 else .985)+(.0005 if abs(abs(y)-.0095) < .0011 else 0), y) for x, y in sec])
    path = arc((0, 0, 0), RC, 0, PI2, n+1)[:-1] @ np.array([[0, 0, 1], [0, 1, 0], [1, 0, 0]]); nm = unit(path)
    R = path[:, None]+nm[:, None]*sec[None, :, :1]+X*sec[None, :, 1:]; R = np.concatenate([R, R[:1]]); V = R.reshape(-1, 3); wear = (1-smooth(.006, .013, np.abs(V[:, 0])))*(np.linalg.norm(V, axis=1) > RC)
    col = TYRE[None]*(.86+.25*fbm(V, 70, 4, 6))[:, None]*(1-(wear*.42)[:, None]*(1-A(.15, .08, 0)))*(1-.2*smooth(.6, .8, noise(V, 160, 8)))[:, None]; w.grid(R, 'rubber', col, ang=60, flip=False)
    sec = np.array([(-.0055, .0150), (-.0140, .0118), (-.0168, .0050), (-.0168, -.0050), (-.0140, -.0118), (-.0055, -.0150), (-.0045, -.0170), (-.0068, -.0176), (-.0160, -.0140), (-.0195, -.0060), (-.0195, .0060), (-.0160, .0140), (-.0068, .0176), (-.0045, .0170)])
    w.sweep(sec, path, 'enamel', BLACK, normal=nm, closed=True, ang=45); RI = RC-.0195
    for s in (-1, 1): rr = RC-.0122; pp = unit(path)*rr+X*s*.01585; w.sweep(rrect(.0012, .0005, .0001), pp, 'gilt', GOLD, normal=nm, closed=True)
    # hub
    hw, rb, rf = hub; pr = [(.0060, -hw-.003), (.0105, -hw-.002), (.0125, -hw), (rf[0], -fl[0]-.0030), (rf[0]+.0012, -fl[0]-.0018), (rf[0]+.0012, -fl[0]+.0018), (rf[0], -fl[0]+.003), (rb+.002, -fl[0]+.007), (rb, -fl[0]+.014), (rb, fl[1]-.014), (rb+.002, fl[1]-.007), (rf[1], fl[1]-.003), (rf[1]+.0012, fl[1]-.0018), (rf[1]+.0012, fl[1]+.0018), (rf[1], fl[1]+.003), (.0125, hw), (.0105, hw+.002), (.006, hw+.003)]
    w.lathe(pr, 'nickel', NI, axis=X, n=36); w.rod(A(-hw-.012, 0, 0), A(hw+.012, 0, 0), .0046, 'steel', STEEL, 12); w.lathe([(rb+.0002, -.005), (rb+.0016, -.0045), (rb+.0016, .0045), (rb+.0002, .005)], 'nickel', NI, axis=X, n=28); w.lathe([(.003, 0), (.003, .004), (.0018, .005), (0, .005)], 'brass', BRASS, (0, rb+.001, 0), Y, 10)
    half = nsp//2
    for i in range(nsp):                           # tangent spokes, crossed three, heads alternately in and out
        s = 1 if i % 2 else -1; j = i//2; tr = 1 if j % 2 else -1; qr = (i+.5)*PI2/nsp; f_ = fl[1] if s > 0 else fl[0]; rh = rf[1] if s > 0 else rf[0]; qh = qr+tr*math.radians(68)*(1-.2*(nsp > 36)); io = (1 if j % 2 else -1)*.0024
        hp = A(s*f_+io, math.cos(qh)*(rh-.003), math.sin(qh)*(rh-.003)); d = A(0, math.cos(qr), math.sin(qr)); e = d*(RI-.001)+X*s*.0030; u = unit(e-hp)
        w.rod(hp, e, .00100, 'steel', srgb('#a9a7a0'), 6, cap=.0001); w.rod(e-u*.0125, e+u*.002, .00190, 'brass', srgb('#c9b98a'), 7, cap=.0004); w.rivet(hp+X*io*.1, X*np.sign(io), .0021, 'steel', STEEL, 6)
    q = .13; d = A(0, math.cos(q), math.sin(q)); w.rod(d*(RI+.001), d*(RI-.030), .0030, 'brass', BRASS, 10); w.rod(d*(RI-.022), d*(RI-.034), .0042, 'nickel', NI, 12); w.nut(d*(RI-.0005), -d, .009, .003, 'brass', BRASS)
    if rear:
        sprocket(w, 8, .0060, 'steel', STEEL*.8, CX, 0); w.lathe([(.0205, -.006), (.0225, -.005), (.0225, .003), (.015, .005)], 'nickel', NI, (CX-.001, 0, 0), X, 28)
    S.node(name, w, parent, t)
CX = .0415                                          # chain line
wheel('wheelF', 'fork', inv(FA), 32, (.0290, .0290), None, (.0345, .0125, (.0195, .0195)))
wheel('wheelR', 'bike', AXR, 40, (.0310, .0270), None, (.0450, .0150, (.0225, .0225)), True)

# ================================================================ cranks, pedals, chain
c = Geo(); NT = 18; PR = .0254/2/math.sin(math.pi/NT); sprocket(c, NT, .0055, 'nickel', NI*.85, CX, 5)
c.lathe([(.0125, -.004), (.0255, -.003), (.0262, 0), (.0255, .0045), (.0165, .007)], 'nickel', NI, (CX, 0, 0), X, 32); c.rod(A(-.062, 0, 0), A(.068, 0, 0), .0080, 'steel', STEEL, 16)
CL = .165
for s in (-1, 1):
    x0, x1 = s*.0585, s*.0700; d = -Z if s > 0 else Z
    c.lathe([(.0080, -.0095), (.0148, -.0085), (.0155, -.006), (.0155, .006), (.0148, .0085), (.0085, .0095), (.0085, .0115), (0, .012)], 'nickel', NI, (x0, 0, 0), X*s, 28)
    P = np.array([A(x0, 0, 0)+d*.010, A(x0+(x1-x0)*.05, 0, 0)+d*.03, A(x0+(x1-x0)*.6, 0, 0)+d*.10, A(x1, 0, 0)+d*(CL-.008)]); P = spline(P, 14); t = np.linspace(0, 1, 14); q = c.sweep(rrect(2, 2, .75, 3), P, 'nickel', NI, normal=Y, scale=np.stack([np.interp(t, [0, 1], [.0112, .0082]), np.interp(t, [0, 1], [.0062, .0050])], 1), ang=60); q['C'] = tar(q['V'], NI, .5)
    c.lathe([(.0095, -.0062), (.0112, -.005), (.0112, .005), (.0095, .0062), (.0, .0062)], 'nickel', NI, A(x1, 0, 0)+d*CL, X*s, 24); c.lathe([(.0095, -.0062), (0, -.0062)][::-1], 'nickel', NI, A(x1, 0, 0)+d*CL, X*s, 24)
    c.rod(A(x0, -.019, 0)+d*.0055, A(x0, .019, 0)+d*.0055, .0040, 'steel', STEEL, 10); c.nut(A(x0, .0145, 0)+d*.0055, Y, .0095, .005, 'nickel', NI, .002)
S.node('crank', c, 'bike', BB)
for s, nm in ((1, 'pedalR'), (-1, 'pedalL')):      # rubber-block pedals
    p = Geo(); w0, w1 = s*.004, s*.096; p.rod(A(w0, 0, 0), A(w1, 0, 0), .0052, 'steel', STEEL, 12); p.lathe([(.0095, .012), (.0100, .014), (.0085, .022), (.0085, .076), (.0100, .084), (.0095, .086)], 'nickel', NI*.8, axis=X*s, n=20)
    for x in (.016, .083):
        o_ = [(math.copysign(1, a)*x_, y_) for a, x_, y_ in ((1, .040, -.008), (1, .040, .008), (1, .020, .0105), (-1, .020, .0105), (-1, .040, .008), (-1, .040, -.008), (-1, .020, -.0105), (1, .020, -.0105))]; p.prism(o_, .0022, 'nickel', NI*.8, frame(X), A(s*x, 0, 0), .0006, holes=[circle(12, .006)])
    p.lathe([(.0125, 0), (.0130, .001), (.0130, .006), (.010, .009), (0, .010)], 'nickel', NI, A(s*.0845, 0, 0), X*s, 20)
    for z in (-.0275, .0275):
        p.rod(A(s*.012, 0, z), A(s*.089, 0, z), .0026, 'steel', STEEL, 8); [p.nut(A(s*(.0845 if e > 0 else .0145), 0, z), X*s*e, .0085, .004, 'steel', STEEL) for e in (-1, 1)]
        xs = np.linspace(.0185, .0805, 26); r = np.where(np.arange(26) % 3 == 0, .90, 1.0); q = p.sweep(rrect(.0215, .0205, .005, 3), np.array([A(s*x, 0, z) for x in xs]), 'rubber', srgb('#3b3733'), normal=Y, scale=r, cap=.0015, ang=30); q['C'] = srgb('#3b3733')[None]*(.7+.6*fbm(q['V'], 80, 3))[:, None]
    S.node(nm, p, 'crank', A(s*.0700, 0, -s*CL)); S.node('sole'+nm[-1], None, nm, A(s*.050, .0105, 0))
# block chain: 1 inch pitch, alternate solid blocks and pairs of side plates
RR = .0254/2/math.sin(math.pi/8); C0, C1 = A(CX, WR, 0), A(CX, BB[1], BB[2]); D = np.linalg.norm(C1-C0); al = math.atan2(C1[1]-C0[1], -(C1[2]-C0[2])); be = math.asin((PR-RR)/D)
def loop_pts(n=2400):
    out = []; ax_, ay_ = -Z, Y; q = np.linspace(al+math.pi/2+be, al+1.5*math.pi-be, 300); out.append(C0+RR*(np.cos(q)[:, None]*ax_+np.sin(q)[:, None]*ay_)); q = np.linspace(al-math.pi/2-be, al+math.pi/2+be, 300); out.append(C1+PR*(np.cos(q)[:, None]*ax_+np.sin(q)[:, None]*ay_)); a, b_ = out; sag = lambda p0, p1, h: p0+(p1-p0)*np.linspace(0, 1, 80)[1:-1, None]-Y*(h*4*np.linspace(0, 1, 80)*(1-np.linspace(0, 1, 80)))[1:-1, None]
    return np.concatenate([a, sag(a[-1], b_[0], .007), b_, sag(b_[-1], a[0], .003)])
LP = loop_pts(); Lc = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(np.concatenate([LP, LP[:1]]), axis=0), axis=1))]); NL = round(Lc[-1]/.0254); NL += NL % 2*0; pitch = Lc[-1]/NL
def on(s_): s_ = np.mod(s_, Lc[-1]); q = np.concatenate([LP, LP[:1]]); return np.array([np.interp(s_, Lc, q[:, i]) for i in range(3)])
def chain_at(phase):
    g = Geo()
    for i in range(NL):
        a, m, b_ = on((i+phase)*pitch), on((i+phase+.6)*pitch), on((i+phase+1)*pitch); d = unit(m-a); n = np.cross(d, X); Mx = np.stack([d, np.cross(X, d), X], 1); e8 = [(-.0040, -.0034), (0, -.0046), (.0040, -.0040), (.0076, -.0030), (.0112, -.0040), (.0152, -.0046), (.0192, -.0034), (.0205, 0), (.0192, .0034), (.0152, .0046), (.0112, .0040), (.0076, .0030), (.0040, .0040), (0, .0046), (-.0040, .0034), (-.0053, 0)]
        g.prism(e8, .0074, 'chain', srgb('#4b4640'), Mx, a, .0007); d2 = unit(b_-m); M2 = np.stack([d2, np.cross(X, d2), X], 1); L2 = np.linalg.norm(b_-m); pl = [(-.0032, -.0026), (0, -.0038), (L2, -.0038), (L2+.0032, -.0026), (L2+.0032, .0026), (L2, .0038), (0, .0038), (-.0032, .0026)]
        for s in (-1, 1): g.prism(pl, .0014, 'chain', srgb('#6d675e'), M2, m+X*s*.0048, .0003); [g.lathe([(.0019, 0), (.0015, .0008), (0, .0008)], 'chain', srgb('#8d867a'), p_+X*s*.0055, X*s, 6) for p_ in (m, b_)]
    return g
g0 = chain_at(0); g1 = chain_at(1.0); V0 = np.concatenate([p['V'] for p in g0.parts]); V1 = np.concatenate([p['V'] for p in g1.parts]); from mathutils.kdtree import KDTree
kd = KDTree(len(V0)); [kd.insert(v, i) for i, v in enumerate(V0)]; kd.balance()
S.node('chain', g0, 'bike', morph=lambda c: (V1[[kd.find(p)[1] for p in c['P']]]-c['P'], None))

# ================================================================ empties
gc = {s: inv(grip_c*A(s, 1, 1)) for s in (-1, 1)}
for s, nm in ((1, 'gripR'), (-1, 'gripL')):        # local +Z along the grip towards its free end, +Y up
    d = RS.T @ (gd*A(s, 1, 1)); S.node(nm, None, 'fork', gc[s], frame(d, RS.T @ Y))
for s, nm in ((1, 'restR'), (-1, 'restL')): S.node(nm, None, 'fork', inv(CR+(A(s*.041, .490, -1.022)-CR)*A(1, .46, .46)+A(s*.036, .012, 0)))
S.node('lampFlame', None, 'fork', inv(LO+A(0, .018, -.026))); S.node('basketFloor', None, 'fork', inv(O+A(0, .012, 0)), RS.T)

def dirt(P, N, m):
    d = fbm(P, 26, 4, 21); a = 1-.35*smooth(.5, .8, d); road = smooth(.75, .12, P[:, 1])*smooth(.35, .7, fbm(P, 45, 4, 9)); a = a*(1-.5*road)
    if m in ('nickel', 'steel', 'brass'): a = a*(1-.25*smooth(.55, .8, fbm(P, 140, 3, 4)))
    if m == 'rubber': a = 1-.35*smooth(.45, .8, fbm(P, 60, 4, 9))
    if m == 'cork': a = 1-.25*smooth(.5, .8, d)
    return a
S.finish(.10, dirt)
print({d['name']: d['geo'].tris() for d in S.nodes if d['geo']}); print('links', NL, 'grip', grip_c, 'axis', gd, 'saddle top', so+A(0, .034, .04))
S.far('bike_far')
if '--noglb' not in argv: S.pack('public/models/bike.glb', '--pos', '12', '--lods', '.07', '--lod-min', '^wheel=.12', '--lod-skip', '_far$', '--simplify', '_far$=.03;^(fork|saddle|chain)=.36;^(wheel|crank|pedal|frame)=.46')
if '--shots' in argv:
    want = argv[argv.index('--shots')+1:]; want = [w for w in want if not w.startswith('--')]
    studio(); show(S)
    CAM = dict(side=((2.6, .75, -.55), (0, .50, -.56), 55), crown=((.32, .95, -1.35), (0, .66, -.95), 50), quarter=((1.35, 1.25, -2.2), (0, .55, -.62), 50), rider=((0, 1.62, -.28), (0, .86, -1.02), 26), bars=((-.05, 1.42, -.50), (0, 1.0, -1.0), 32), gripR=((.05, 1.34, -.42), (.24, 1.05, -.66), 50), saddle=((.55, 1.25, .35), (0, .86, -.2), 50), drive=((.75, .50, -.75), (0, .30, -.30), 50), hub=((.40, .62, -1.45), (0, .38, -1.10), 50), front=((.35, 1.05, -2.6), (0, .72, -.9), 60), rear=((-.9, .9, 1.1), (0, .5, -.3), 50))
    for n_, (e, l, f_) in CAM.items():
        if not want or n_ in want: shoot(f'artifacts/vehicles/bike_{n_}.jpg', e, l, f_)
