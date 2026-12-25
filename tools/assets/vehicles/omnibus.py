"""The 40-seat, three-horse omnibus of 1878, line E, Madeleine - Bastille. Measured by eye from the 1932 press photograph
of the preserved car (Gallica btv1b532634524) and Atget's 1910 rear view. Origin: ground under the rear axle; front -Z; right = kerb side.
bl.sh tools/assets/vehicles/omnibus.py [tram] [line=R|T|TC|TK] [--noglb] [--shots names]
tram: the company's two-horse tram car with the same kind of body, after PH78524 and PH76314 (reference/traffic): level sill, small iron wheels under
the floor, pale waist panels with TRAMWAYS. Line TI, Bastille - Cimetiere de Saint-Ouen (docs/BASTILLE.md 6). Hue and horse traction in May 1896: inferred.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from coach import *
argv = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
TRAM = 'tram' in argv; NAME = 'tram' if TRAM else 'omnibus'
# the lines: letters, route on the waist board, name on the roof board, sign at the tail. Termini and places passed: Baedeker 1896, appendix p. 26-28 (docs/SOURCES.md); the wording and size of the boards is inferred.
# line=R and so on writes raw/m3/<omnibus|tram>-<line>.glb for the bigger map; without it the car of the demo in public/models
LINE = next((a[5:] for a in argv if a.startswith('line=')), 'TI' if TRAM else 'E')
WAY, ENDS, TAIL = dict(E=('OP/ERA . B^d MONTMARTRE . P^t^e S^t MARTIN . P^c^e DE LA R/EPUBLIQUE', 'MADELEINE - BASTILLE', 'BASTILLE'), TI=('P^c^e DE LA BASTILLE . CIMETIERE DE S^t OUEN', 'BASTILLE - S^t OUEN', 'S^t OUEN'),
    R=('BASTILLE . HOTEL DE VILLE . CHATELET . LOUVRE . PALAIS ROYAL', 'GARE DE LYON - S^t PHILIPPE DU ROULE', 'GARE DE LYON'), T=('HALLE AUX VINS . HOTEL DE VILLE . R^u^e RAMBUTEAU . P^t^e S^t DENIS', 'GARE D ORLEANS - SQUARE MONTHOLON', 'MONTHOLON'),
    TC=('CHATELET . HOTEL DE VILLE . BASTILLE . P^c^e DE LA NATION', 'LOUVRE - VINCENNES', 'VINCENNES'), TK=('CHATELET . HOTEL DE VILLE . BASTILLE . PONT DE BERCY', 'LOUVRE - CHARENTON', 'CHARENTON'))[LINE]
FIT = lambda t, h, w, gap: min(h, w/max(.1, (len(t.replace('^', '').replace('/', '')))*(.62+gap)))   # long names in smaller letters
V_ = 'varnish'; GRN = srgb('#27432f'); DK = srgb('#1a211c'); YEL = srgb('#e2b545'); STRAW = srgb('#d9b65a'); CRM = srgb('#cfc4a4'); RED = srgb('#6e2320'); WOOD = srgb('#8a5a34'); ROOF = srgb('#4c4a45'); GLS = (.93, .96, .94)
if TRAM: GRN = srgb('#1f3a3c'); DK = srgb('#152022'); YEL = srgb('#d8c48a'); CREAM = srgb('#b9a878')
RF, RR, TW = .52, .75, .90; ZF = -2.55; ZW = (-.32, -2.12); Z0, Z1 = -3.15, .75; FL = 1.08; WY = 1.74; HY = 2.38; TOPY = 2.70; PY = .60; PZ = 1.86
LT = Geo(); write_ = text; text = lambda g, *a, **k: write_(LT, *a, **k)      # lettering is its own mesh, so that the signs stay whole at a distance
S = Scene(); S.node(NAME, None, extras=dict(line=LINE, wheelRadius=.36, gauge=1.44, wheelbase=1.8, middle=-1.22) if TRAM else dict(line=LINE, wheelRadiusFront=RF, wheelRadiusRear=RR, wheelbase=-ZF)); g = Geo()
hx = lambda y: .81-.13*np.clip((WY-np.asarray(y, float))/1.05, 0, 1)**1.7-.02*np.clip((np.asarray(y, float)-WY)/.7, 0, 1)
bot = (lambda z: .86+0*np.asarray(z, float)) if TRAM else lambda z: .70+.37*smooth(-1.62, -1.98, z)

# ---- body sides: curved lower panels, waist mouldings, pillars, drop sashes
zs = np.linspace(Z0, Z1, 9) if TRAM else np.concatenate([np.linspace(Z0, -2.02, 7), np.linspace(-1.98, -1.62, 9), np.linspace(-1.5, Z1, 11)]); WIN = [(-2.62+.555*i, -2.62+.555*(i+1)) for i in range(6)]; PIL = [Z0+.03, -2.62]+[w[1] for w in WIN]
for s in (-1, 1):
    R_ = lambda *a: np.array(a)
    q = np.linspace(0, 1, 12); P = np.array([[A(s*hx(bot(z)+(WY-bot(z))*t), bot(z)+(WY-bot(z))*t, z) for z in zs] for t in q]); C = np.where((P[..., 1] < 1.335)[..., None], DK*1.1, GRN)
    # split at the belt so the colour edge is crisp under its moulding
    for lo, hi, col in ((None, 1.33, DK*1.15), (1.33, WY, GRN)):
        P = np.array([[(lambda y: A(s*hx(y), y, z))((bot(z) if lo is None else lo)+((hi)-(bot(z) if lo is None else lo))*t) for z in zs] for t in np.linspace(0, 1, 8)]); g.shell(P, .022, V_, col, flip=s > 0, inner=(WD, CRM*.95)); last(g, 6, 1.7, .22, 3)
    def bead(y, z0, z1, w=.022, d=.012, col=DK, mat=V_): g.sweep(rrect(d, w, .004, 2), np.array([[s*(hx(y)+d*.3), y, z] for z in np.linspace(z0, z1, 2)]), mat, col, normal=X*s, cap=.003)
    bead(1.33, Z0, Z1, .026); bead(WY-.01, Z0, Z1, .040, .020); bead(1.655, Z0, Z1, .014, .008)
    e = np.array([[s*(hx(bot(z)+.012)+.004), bot(z)+.012, z] for z in np.linspace(Z0, Z1, 60)]); g.sweep(rrect(.012, .024, .004, 2), e, V_, DK, normal=X*s)
    n3 = lambda y: unit(A(s, (hx(y-.02)-hx(y+.02))*-1/.04*-1*-1 if False else (hx(y-.02)-hx(y+.02))/.04, 0))
    pan = [(Z0+.05, -2.66)]+[(-2.58+1.11*i, -2.58+1.11*(i+1)-.08) for i in range(3)]
    if TRAM: pan = [pan[0], (-2.58, Z1-.05)]
    for z0, z1 in pan:                                          # yellow lines on the waist panels, and faint ones below
        for i_, (y0, y1, col) in enumerate(((1.375, 1.615, YEL),)):
            if TRAM: g.shell(np.array([[A(s*(hx(y)+.004), y, z) for z in np.linspace(z0+.012, z1-.012, 4)] for y in np.linspace(y0+.012, y1-.012, 5)]), .003, V_, CREAM, flip=s > 0); last(g, 6, 2.2, .3, 5); col = srgb('#7a2f22')
            c = rect((0, (y0+y1)/2, (z0+z1)/2), Z, Y, z1-z0, y1-y0, .03, 3); c[:, 0] = s*(hx(c[:, 1])+.0006); lining(g, c[::-1] if s < 0 else c, .0055, col, X*s) if s < 0 else lining(g, c[::-1], .0055, col, X*s)
    for z in PIL+[Z1-.02]: g.box((s*(hx(2.06)-.012), (WY+HY)/2+.03, z), (.050, HY-WY+.10, .058), V_, DK, .007)
    for i, (z0, z1) in enumerate([(Z0+.03, -2.62)]+WIN):
        dn = {2: .10, 4: .19}.get(i+(s > 0), 0.); w = z1-z0-.054; c = A(s*(hx(2.06)-.018), (WY+HY)/2+.012-dn, (z0+z1)/2); framed(g, c, Z*(-s), Y, w, HY-WY-.01, .020, .038, 'oak', (1, .92, .8), GLS); mottle(g.parts[-1], 6, .2)
        g.box(c+A(-s*.016, -.235, 0), (.004, .05, .022), 'leather', LEA)
        g.box((s*(hx(2.38)+.004), HY+.012, (z0+z1)/2), (.012, .018, w), V_, DK, .003)
    g.box((s*(hx(2.42)-.012), HY+.045, (Z0+Z1)/2), (.050, .09, Z1-Z0+.03), V_, DK, .006)
    if TRAM: hy = 1.495; text(g, 'TRAMWAYS', (s*(hx(hy)+.012), hy, (pan[1][0]+pan[1][1])/2), np.stack([Z*(-s), Y, X*s], 1), .135, DK*.5, V_, .20, 1.25, lift=.005)
    # route board
    by = 2.555; bx = s*(hx(2.5)+.030); g.box((bx, by, -1.02), (.022, .205, 3.40), V_, DK, .005); u = Z*(-s); RB = np.stack([u, Y, X*s], 1); pb = lambda a: A(bx+s*.0112, by, -1.02)+u*a
    for y in (-.098, .098): g.sweep(rrect(.012, .012, .004, 2), np.array([pb(-1.70)+Y*y, pb(1.70)+Y*y]), 'gilt', srgb('#caa64e'), normal=X*s)
    text(g, WAY, pb(0), RB, .088, YEL, V_, .15, .235, wx=.74)
    for a in (-1.57, 1.57): g.box(pb(a)+X*s*.002, (.006, .15, .165), V_, srgb('#d8d0b8'), .002); text(g, LINE, pb(a)+X*s*.005, RB, .105 if len(LINE) < 2 or LINE == 'TI' else .078, DK, V_, .2)
# front and rear bulkheads
for zz, sg in ((Z0, -1), (Z1, 1)):
    fr = sg < 0; yb = bot(zz); ys = np.linspace(yb, WY, 9); cols = np.linspace(-1, 1, 9)
    if fr: g.shell(np.array([[A(a*hx(y), y, zz-.05*(1-a*a)) for a in cols] for y in ys]), .022, V_, GRN, flip=True, inner=(WD, CRM*.95)); last(g, 6, 1.7, .22)
    else:
        for s in (-1, 1): g.shell(np.array([[A(s*(.34+(hx(y)-.34)*a), y, zz) for a in np.linspace(0, 1, 5)] for y in ys]), .022, V_, GRN, flip=s < 0, inner=(WD, CRM*.95)); last(g, 6, 1.7, .22)
    u = X*(-sg)*-1; u = -X if fr else X; N = np.cross(u, Y)
    if fr:
        for x in (-.40, .40): framed(g, (x, (WY+HY)/2+.01, zz-.03), u, Y, .72, HY-WY, .022, .045, 'oak', (1, .92, .8), GLS)
        for x in (-.79, 0, .79): g.box((x, (WY+HY)/2+.03, zz-.026), (.075, HY-WY+.1, .055), V_, DK, .007)
        for y, w in ((WY, .05), (1.33, .026)): g.sweep(rrect(.018, w, .004, 2), np.array([[a*(hx(y)+.004), y, zz-.05*(1-a*a)-.006] for a in np.linspace(-1, 1, 9)]), V_, DK, normal=-Z)
        g.box((0, HY+.13, zz-.02), (1.62, .26, .06), V_, DK, .008)
    else:
        for s in (-1, 1): framed(g, (s*.56, (WY+HY)/2+.01, zz), u, Y, .40, HY-WY, .022, .04, 'oak', (1, .92, .8), GLS); g.box((s*.345, (FL+HY)/2+.03, zz), (.06, HY-FL+.12, .06), V_, DK, .008); g.box((s*.785, (WY+HY)/2, zz), (.05, HY-WY+.1, .06), V_, DK, .007); g.rod((s*.375, 1.15, zz+.055), (s*.375, 1.95, zz+.055), .011, 'brass', BRS, 12); [g.rod((s*.375, y, zz+.055), (s*.36, y, zz+.02), .008, 'brass', BRS, 8) for y in (1.18, 1.92)]
        g.box((0, HY+.13, zz), (1.62, .26, .06), V_, DK, .008); text(g, 'COMPLET', (0, HY+.13, zz+.031), np.stack([X, Y, Z], 1), .085, srgb('#d8d0b8'), V_, .17)
# ---- inside: floor, benches with cushions, ceiling, pole and lamp
g.box((0, FL-.02, (Z0+Z1)/2), (1.40, .035, Z1-Z0-.06), WD, DK*1.2, .003); slats(g, (-.36, FL+.008, -1.2), (.36, FL+.008, -1.2), 14, Z1-Z0-.1, .014, Z, 'oak', A(1, .95, .85), .3)
for s in (-1, 1):
    g.box((s*.52, FL+.20, -1.20), (.40, .035, 3.80), 'oak', (.9, .8, .7), .004); g.box((s*.345, FL+.10, -1.20), (.02, .20, 3.80), WD, CRM*.35, .003); cushion(g, (s*.52, FL+.218, -1.20), Z*s, X*s*1., 3.76, .40, .10, 'cloth_wool', RED, 20, 2, .012, 2); cushion(g, (s*.735, FL+.455, -1.20), Z*s, unit(A(s*.12, 1, 0)), 3.76, .34, .055, 'cloth_wool', RED*.9, 20, 2, .012, 2)
    g.rod((s*.42, HY+.02, Z0+.1), (s*.42, HY+.02, Z1-.06), .012, 'brass', BRS, 10); [g.rod((s*.42, HY+.02, z), (s*.42, HY+.20, z), .008, 'brass', BRS, 8) for z in (-2.9, -1.8, -.7, .4)]
P = np.array([[A(a*.80, 2.60+.07*(1-a*a), z) for a in np.linspace(-1, 1, 11)] for z in np.linspace(Z0, Z1, 4)]); g.shell(P, .018, WD, ROOF, flip=False, inner=(WD, CRM)); 
for z in np.arange(Z0+.3, Z1, .55): g.sweep(rrect(.03, .035, .006), P[0]*A(1, 1, 0)+A(0, -.034, z), WD, CRM*.85, normal=Y)
# ---- roof deck, cornice, the knifeboard seat
P = np.array([[A(a*.99, TOPY+.035*(1-a*a), z) for a in np.linspace(-1, 1, 9)] for z in np.linspace(Z0-.10, Z1+.06, 6)]); g.shell(P, .040, 'canvas', ROOF, flip=False, inner=(WD, DK*1.5)); 
for s in (-1, 1):
    g.sweep([(-.030, -.022), (.012, -.022), (.020, -.006), (.020, .012), (.006, .024), (-.030, .024)], np.array([[s*.985, TOPY-.012, z] for z in (Z0-.12, Z1+.06)]), V_, DK, normal=X*s, cap=.004)
    slats(g, (s*.52, TOPY+.045, -1.15), (s*.93, TOPY+.030, -1.15), 7, 3.6, .016, Z, 'oak', A(1, .95, .85), .25)
    slats(g, (s*.05, 3.115, -1.15), (s*.44, 3.135, -1.15), 7, 3.5, .020, Z, 'oak', A(1, .85, .65), .22); slats(g, (s*.045, 3.17, -1.15), (s*.018, 3.56, -1.15), 6, 3.5, .018, Z, 'oak', A(1, .85, .65), .28)
    for z in np.linspace(-2.8, .5, 7): g.sweep(rrect(.012, .032, .003), spline([(s*.02, 3.56, z), (s*.05, 3.13, z), (s*.05, 3.09, z)], 8), 'iron', IRON, normal=X*s); g.sweep(rrect(.012, .032, .003), np.array([(s*.03, 3.092, z), (s*.43, 3.110, z)]), 'iron', IRON, normal=Y); g.sweep(rrect(.024, .024, .004), spline([(s*.40, 3.10, z), (s*.36, 2.92, z), (s*.42, TOPY+.05, z)], 9), 'iron', IRON, normal=X*s)
    # rails: stanchions, brass top rail, the long name board
    rx = s*.945
    for z in np.linspace(-2.93, .62, 6): g.rod((rx, TOPY-.01, z), (rx, 3.52, z), .0095, 'iron', IRON, 10); g.lathe([(.024, 0), (.024, .008), (.012, .018)], 'iron', IRON, (rx, TOPY+.012, z), n=12); g.lathe([(.010, -.012), (.017, 0), (.010, .012)], 'brass', BRS, (rx, 3.52, z), n=12)
    g.tube(spline([(s*.55, 3.52, -3.10), (s*.88, 3.52, -3.06), (rx, 3.52, -2.93), (rx, 3.52, -1), (rx, 3.52, .62)], 24), .0115, 'brass', BRS, n=12); g.rod((rx, 2.86, -2.93), (rx, 2.86, .62), .008, 'iron', IRON, 8)
    bx = rx+s*.022; u = Z*(-s); RB = np.stack([u, Y, X*s], 1); g.box((bx, 3.135, -1.15), (.020, .295, 3.18), V_, srgb('#1d2a3a')*.8, .006); lining(g, rect((bx+s*.010, 3.135, -1.15), u, Y, 3.12, .24, .05, 3), .007, YEL, X*s, mat=V_); text(g, ENDS, (bx+s*.0105, 3.130, -1.15), RB, .165 if LINE in ('E', 'TI') else FIT(ENDS, .165, 2.95, .30), YEL, V_, .17, .30, wx=.96, shade=DK*.35)
    for z in np.linspace(-2.93, .62, 6)[1:-1]: g.rivet((bx+s*.010, 3.26, z), X*s, .008, 'brass', BRS); g.rivet((bx+s*.010, 3.01, z), X*s, .008, 'brass', BRS)
# ---- the driver's perch: seat across the front of the roof, leather apron, raking footboard and brake
g.box((0, 3.00, -3.02), (1.12, .05, .46), V_, DK, .012); cushion(g, (0, 3.022, -3.02), X, -Z, 1.08, .43, .10, 'leather', LEA*1.3, 4, 2, .012, 5); g.box((0, 2.86, -2.86), (1.06, .30, .04), V_, DK, .006); g.box((0, 3.22, -2.78), (1.06, .42, .025), V_, DK, .008); cushion(g, (0, 3.24, -2.795), -X, Y, 1.0, .30, .05, 'leather', LEA*1.3, 5, 2, .010, 5)
P = np.array([[A(a*.56, y, z) for a in np.linspace(-1, 1, 5)] for y, z in ((2.72, -3.18), (2.66, -3.30), (2.60, -3.50), (2.62, -3.66), (2.74, -3.80), (2.90, -3.88))]); g.shell(P, .028, V_, DK, flip=False); last(g, 6, 3, .3); slats(g, (0, 2.675, -3.36), (0, 2.640, -3.66), 6, .98, .012, X, 'oak', A(.8, .75, .7), .4)
for s in (-1, 1): g.tube(spline([(s*.565, 2.90, -3.88), (s*.57, 2.76, -3.80), (s*.57, 2.62, -3.50), (s*.57, 2.72, -3.18), (s*.57, 3.02, -3.10), (s*.57, 3.40, -2.80)], 24), .011, 'iron', IRON, n=8); g.sweep(rrect(.022, .034, .005), spline([(s*.50, 2.60, -3.52), (s*.50, 2.42, -3.40), (s*.50, 2.10, -3.215)], 12), 'iron', IRON, normal=Z); g.tube(spline([(s*.90, 2.02, -2.98), (s*.96, 2.02, -3.10), (s*.96, 2.40, -3.20), (s*.72, 2.62, -3.36)], 18), .012, 'iron', IRON, n=8)
P = np.array([[A(a*.60*(1+.03*math.sin(i)), y+.008*math.sin(a*5+i), z-.02*a*a) for a in np.linspace(-1, 1, 13)] for i, (y, z) in enumerate(((3.14, -3.18), (3.17, -3.34), (3.12, -3.52), (3.06, -3.72), (3.02, -3.86), (2.90, -3.93)))]); g.shell(P, .008, 'leather', LEA*1.2, flip=False, ang=80)
g.rod((.66, 2.62, -3.30), (.70, 3.36, -3.42), .015, 'iron', IRON, 12); g.lathe([(0, -.02), (.02, -.012), (.022, .06), (.012, .09), (0, .095)], WD, BLACK, (.70, 3.36, -3.42), n=14); g.tube(spline([(.68, 2.62, -3.30), (.80, 2.35, -3.24), (.845, 1.9, -3.20), (.835, 1.25, -3.20), (.80, 1.115, -3.12)]+([(.74, .86, -3.10), (.66, .80, -3.0)] if TRAM else [(.79, 1.10, -2.6), (.79, 1.08, -1.9), (.80, .92, -1.2), (.82, .87, -.92)]), 44), .010, 'iron', IRON, n=8)
g.rod((.60, 3.02, -3.12), (.62, 3.36, -3.16), .018, 'brass', BRS, 12); g.lathe([(0, .0), (.007, 0), (.004, 1.35), (.0015, 2.0), (0, 2.0)], 'oak', (1, .8, .6), (.62, 3.08, -3.13), unit(A(.25, 1, -.35)), n=8)
FLM = [lamp(g, (s*.97, 2.07, -3.02), 1.25, s, case=DK, glass=(.75, .08, .05) if s < 0 else (.9, .92, .9)) for s in (-1, 1)]
for s in (-1, 1): g.box((s*.885, 2.11, -3.02), (.12, .03, .03), 'iron', IRON, .005)
# ---- rear platform, canopy, rail, curved staircase
g.box((0, PY-.025, (Z1+PZ)/2), (1.62, .05, PZ-Z1), WD, DK, .006); slats(g, (-.79, PY+.012, (Z1+PZ)/2), (.79, PY+.012, (Z1+PZ)/2), 22, PZ-Z1-.02, .022, Z, 'oak', A(1, .95, .9), .28)
g.sweep([(-.035, -.05), (.012, -.05), (.016, 0), (.012, .05), (-.035, .05)], np.array([(.80, PY-.02, Z1), (.80, PY-.02, PZ-.06), (.74, PY-.02, PZ), (-.80, PY-.02, PZ)]), V_, DK, normal=np.array([X, X, unit(A(1, 0, 1)), Z])); g.box((0, FL-.25, Z1+.02), (.62, .50, .03), V_, DK, .004); g.box((0, .84, Z1+.13), (.62, .025, .24), 'oak', (.8, .75, .7), .004)
for s in (-1, 1): g.sweep(rrect(.05, .09, .01), spline([(s*.42, .80, .2), (s*.42, .74, .55), (s*.42, .54, .95), (s*.42, .53, PZ-.05)], 16), 'iron', IRON, normal=Y)
slats(g, (.40, .30, PZ-.36), (.68, .30, PZ-.36), 4, .56, .022, Z, 'oak', A(.9, .85, .8), .25); [g.sweep(rrect(.012, .034, .003), np.array([(.66, PY-.05, z), (.68, .29, z), (.40, .286, z)]), 'iron', IRON, normal=Z) for z in (PZ-.58, PZ-.14)]
P = np.array([[A(a, TOPY-.01+.02*(1-(a/.99)**2)-.10*smooth(Z1+.4, PZ-.12, z), z) for a in np.linspace(-.18, .985, 8)] for z in np.linspace(Z1+.05, PZ-.12, 7)]); g.shell(P, .032, 'canvas', ROOF, flip=False, inner=(WD, CRM*.8))
for z in (Z1+.35, Z1+.75): g.box((.40, TOPY-.075-.04*(z > 1.3), z), (1.12, .035, .03), WD, CRM*.6, .004)
top_ = lambda z: TOPY-.03-.10*smooth(Z1+.4, PZ-.12, z)
for x, z in ((.78, PZ-.14), (.02, PZ-.14)): g.rod((x, PY, z), (x, top_(z), z), .013, 'iron', IRON, 12)
g.tube(spline([(.785, PY, Z1+.12), (.80, PY+.70, Z1+.12), (.80, PY+.93, Z1+.18), (.80, PY+.95, Z1+.32), (.80, PY+.93, Z1+.42), (.79, PY+.7, Z1+.46), (.785, PY, Z1+.46)], 40), .014, 'brass', BRS, n=12); [g.rod((.79, PY, Z1+.12+.085*k), (.79, PY+.90, Z1+.12+.085*k), .006, 'iron', IRON, 8) for k in range(1, 4)]
# stairs: a quarter turn from the kerb end of the tail up to the back of the roof on the off side
pth = spline([(.30, PZ+.20), (-.10, PZ+.21), (-.44, PZ+.10), (-.62, PZ-.22), (-.64, PZ-.62), (-.64, Z1+.10)], 60); NT = 9; dy = (TOPY-PY)/(NT+1); sw = .27
tq = np.linspace(0, 1, 60); T2 = unit(np.gradient(pth, axis=0)); N2 = np.stack([T2[:, 1], -T2[:, 0]], 1)              # N2: towards the outside of the turn
hgt = lambda t: PY+dy*(1+(NT)*t)
at = lambda t, o: A(np.interp(t, tq, pth[:, 0]+N2[:, 0]*o), 0, np.interp(t, tq, pth[:, 1]+N2[:, 1]*o)); ou = -1 if np.linalg.norm(at(.45, .3)*A(1, 0, 1)-A(0, 0, 1)) < np.linalg.norm(at(.45, -.3)*A(1, 0, 1)-A(0, 0, 1)) else 1
for k in range(NT):
    t0, t1 = k/NT, (k+1)/NT+.03; t1 = min(t1, 1); y = PY+dy*(k+1); q = [at(t, sw*o) for o in (1,) for t in np.linspace(t0, t1, 4)]+[at(t, -sw) for t in np.linspace(t1, t0, 4)]; o2 = np.array([(p[0], -p[2]) for p in q]); g.prism(o2, .028, 'oak', A(1, .93, .85)*(.85+.05*(k % 4)), np.stack([X, -Z, Y], 1), (0, y, 0), .005)
    a, b = at(t0, sw-.01), at(t0, -sw+.01); d = unit(b-a); g.box((a+b)/2+Y*(y-dy/2), (np.linalg.norm(b-a), dy-.02, .012), V_, DK, .002, np.stack([d, Y, np.cross(d, Y)], 1)); n_ = at(t0-.0 if k else 0, 0); g.box((a+b)/2+Y*(y+.016)+unit(np.cross(Y, d))*0, (np.linalg.norm(b-a)*.96, .006, .03), 'brass', BRS*.8, .002, np.stack([d, Y, np.cross(d, Y)], 1))
for o, h0, h1 in ((ou*sw, -.26, .16), (-ou*sw, -.10, .05)):
    P = np.array([[at(t, o)+Y*max(hgt(t)-dy+h0+(h1-h0)*v, PY-.10) for t in np.linspace(0, 1, 32)] for v in np.linspace(0, 1, 4)]); g.shell(P, .020, V_, GRN if o*ou > 0 else DK, flip=False); last(g, 6, 2, .3); P2 = P[-1]+Y*.006; g.sweep(rrect(.016, .028, .004), P2, V_, DK, normal=Y)
q = [at(t, ou*sw)+Y*(hgt(t)-dy+.95) for t in np.linspace(0, 1, 20)]; q = [at(0, ou*sw)+Y*(PY+.2)]+[at(.0, ou*sw)+Y*(PY+.75)]+q[1:]+[A(-.945, 3.52, .62)]; g.tube(spline(q, 50), .013, 'brass', BRS, n=12)
for t in (.22, .45, .68, .90): p = at(t, ou*sw); g.rod(p+Y*(hgt(t)-dy+.10), p+Y*(hgt(t)-dy+.95), .008, 'iron', IRON, 8)
q = [at(t, -ou*sw)+Y*(hgt(t)-dy+.90) for t in np.linspace(.12, .95, 16)]; g.tube(spline(q, 40), .011, 'brass', BRS, n=10); [g.rod(at(t, -ou*sw)+Y*(hgt(t)-dy), at(t, -ou*sw)+Y*(hgt(t)-dy+.90), .008, 'iron', IRON, 8) for t in (.12, .5, .95)]
g.box((.56, 3.20, Z1-.02), (.80, .19, .02), V_, YEL, .005); text(g, TAIL, (.56, 3.20, Z1-.0095), np.stack([X, Y, Z], 1), .115 if LINE in ('E', 'TI') else FIT(TAIL, .115, .74, .2), DK, V_, .17); g.tube(np.array([(.10, 3.52, Z1-.04), (.94, 3.52, Z1-.04)]), .011, 'brass', BRS, n=10); [g.rod((x, TOPY, Z1-.04), (x, 3.52, Z1-.04), .009, 'iron', IRON, 8) for x in (.10, .94)]; lamp(g, (.86, 2.10, Z1+.10), 1.0, 1, (.75, .08, .05), DK)
g.lathe([(.012, 0), (.014, .02), (.028, .05), (.012, .07), (0, .075)], 'brass', BRS, (.34, HY-.08, Z1+.05), n=14)
NR = dict(TI='147', E='218', R='362', T='405', TC='91', TK='126')[LINE]; text(g, NR, (.70, 1.03, Z1+.0005), np.stack([X, Y, Z], 1), .10, YEL, V_, .16); [text(g, NR, (s*(hx(1.03)+.004), 1.03, -.98), np.stack([Z*(-s), unit(A(s*.17, 1, 0)), unit(A(s, -.17, 0))], 1), .10, YEL, V_, .16, lift=.004) for s in (-1, 1)]
# ---- chassis: rear axle, springs, brake blocks
if TRAM:
    for s in (-1, 1):
        g.box((s*.60, .80, -1.22), (.07, .13, 3.75), 'iron', IRON, .008); g.box((s*.60, .30, -1.22), (.035, .05, 1.30), 'iron', IRON, .005)
        for z in ZW:                                            # axle guards, boxes, springs
            for e in (-1, 1): g.sweep(rrect(.03, .07, .006), np.array([(s*.60, .80, z+e*.30), (s*.60, .48, z+e*.13), (s*.60, .30, z+e*.12)]), 'iron', IRON, normal=X)
            g.box((s*.60, .37, z), (.13, .17, .18), 'iron', IRON*1.2, .015); leafspring(g, (s*.60, .52, z), .62, .10, 5, .060, .010, True)
        for z, e in ((ZW[0], -1), (ZW[1], 1)): g.box((s*.72, .43, z+e*.42), (.075, .26, .08), WD, srgb('#6a5238'), .008); g.box((s*.66, .62, z+e*.435), (.03, .36, .04), 'iron', IRON, .004)
        g.box((s*.72, .16, -2.12-.60), (.12, .10, .03), WD, srgb('#6a5238'), .005); g.rod((s*.66, .80, -2.70), (s*.72, .18, -2.72), .014, 'iron', IRON, 8)
    for z in ZW: axle(g, .36, z, .66, .030)
    for z in (ZW[0]-.51, ZW[1]+.51): g.rod((-.70, .45, z), (.70, .45, z), .018, 'iron', IRON, 10)
    g.box((0, .72, -1.22), (1.15, .06, .10), 'iron', IRON, .005); g.rod((0, .74, -3.2), (0, .74, 1.6), .035, 'iron', IRON, 10)
else:
    axle(g, RR, 0, TW-.02, .030); pr = [leafspring(g, (s*.60, RR-.055, 0), 1.10, .13, 8, .070, .010, True) for s in (-1, 1)]
    for s in (-1, 1):
        g.sweep(rrect(.05, .06, .008), np.array([(s*.58, .90, -1.5), (s*.58, .90, .72)]), 'iron', IRON, normal=Y, cap=.004)
        for z in (-.55, .55): g.sweep(rrect(.020, .04, .005), spline([(s*.60, .87, z), (s*.60, .84, z*1.02), (s*.60, .82, z)], 6), 'iron', IRON, normal=X)
        g.box((s*TW, RR+.10, -RR-.055), (.075, .24, .085), WD, srgb('#6a5238'), .008, rot(X, -.12)); g.sweep(rrect(.02, .04, .004), np.array([(s*TW, RR+.10, -RR-.10), (s*.62, .90, -RR-.14)]), 'iron', IRON, normal=Y)
    g.rod((-.88, RR+.12, -RR-.12), (.88, RR+.12, -RR-.12), .018, 'iron', IRON, 10)
S.node('body', g, NAME); S.node('letters', LT, NAME)
em = lambda n, p, par=NAME: S.node(n, None, par, p)
for i, n in enumerate(('lampL', 'lampR')): em(n, FLM[i])
em('driverSeat', (0, 3.115, -3.02)); em('driverFeet', (0, 2.66, -3.56)); em('reinHands', (0, 3.40, -3.42)); em('conductor', (.35, PY+.024, 1.32))
for i in range(8):
    for s, k in ((-1, 'L'), (1, 'R')): em(f'seatIn{k}{i}', (s*.50, FL+.31, .45-.47*i)); i < 7 and em(f'seatTop{k}{i}', (s*.24, 3.145, .30-.485*i))
# ---- fore-carriage, turning about the king pin
f = Geo(); o = A(0, 0, ZF); WC = DK*1.6 if TRAM else STRAW*.9
if TRAM: f.sweep(rrect(.06, .12, .01), np.array([(0, .80, .2), (0, .84, -.95)]), 'iron', IRON, normal=Y, cap=.004); f.sweep(circle(14, .036), np.array([(-1.0, .86, -.92), (1.0, .86, -.92)]), WD, WC, normal=Y, cap=.010)
else:
  f.lathe([(.36, 1.045), (.42, 1.045), (.42, 1.065), (.36, 1.065), (.36, 1.045)], 'iron', IRON, n=48, ang=30); f.rod((0, .60, 0), (0, 1.10, 0), .025, 'iron', IRON, 12); axle(f, RF, 0, TW-.02, .027)
if not TRAM:
  for s in (-1, 1): leafspring(f, (s*.52, RF+.05, 0), .92, .12, 7, .065, .010, True); leafspring(f, (s*.52, RF+.40, 0), .92, .12, 6, .065, .010, False); f.sweep(rrect(.07, .06, .010), spline([(s*.50, .985, .52), (s*.50, .985, -.30), (s*.46, .90, -.62), (s*.44, .86, -.92)], 18), WD, STRAW*.9, normal=Y, cap=.004)
  f.box((0, 1.005, 0), (1.12, .06, .13), WD, STRAW*.9, .008); f.box((0, .985, .48), (1.10, .05, .07), WD, STRAW*.9, .006)
  f.sweep(circle(14, .040), np.array([(-1.36, .86, -.92), (1.36, .86, -.92)]), WD, STRAW*.9, normal=Y, cap=.010)
HZ = -1.99; hx3 = (-.60, .60) if TRAM else (-.95, 0., .95); PX = 0. if TRAM else .475
for i, x in enumerate(hx3):                                     # swingletrees, one behind each horse
    P = np.array([(x+a*.40, .955-.0*abs(a), -1.05-.03*(1-a*a)) for a in np.linspace(-1, 1, 11)]); f.tube(P, [.015, .024, .015], WD, WC*.95, n=12); [f.lathe([(.020, -.012), (.022, 0), (.020, .012)], 'iron', IRON, P[k], X, n=12) for k in (0, 5, 10)]; f.sweep(rrect(.010, .03, .003), np.array([(x, .955, -1.05), (x, .875, -.95)]), 'iron', IRON, normal=X)
    [f.tube(np.array([P[k]+A(0, 0, -.03)*0+A(0, .022*math.cos(t), -.022*math.sin(t)-.008) for t in np.linspace(0, PI2, 12, endpoint=False)]), .004, 'iron', IRON, n=6, closed=True) for k in (0, 10)]
f.sweep(circle(14, .040), np.array([(PX, .90, -.2), (PX, .87, -.92), (PX, .90, -2.0), (PX, 1.00, -3.22)]), WD, WC, normal=Y, scale=[1.1, 1.1, .9, .62], cap=.01); f.lathe([(.027, -.05), (.031, 0), (.028, .02), (.012, .045), (0, .048)], 'iron', IRON, (PX, 1.00, -3.22), -Z, n=14)
for s in (-1, 1): f.tube(np.array([A(PX+s*.03*(1+math.cos(t)), .985, -3.17+.03*math.sin(t)) for t in np.linspace(0, PI2, 14, endpoint=False)]), .005, 'iron', IRON, n=6, closed=True)
for s in (() if TRAM else (-1, 1)): f.sweep(rrect(.014, .04, .004), spline([(s*.44, .85, -.90), (s*.80, .72, -.55), (s*.86, .56, -.06)], 10), 'iron', IRON, normal=Y)
S.node('foreCarriage', f, NAME, o)
for i, x in enumerate(hx3): em('horse'+('LR' if TRAM else 'LCR')[i], (x, 0, HZ), 'foreCarriage')
em('poleEnd', (PX, 1.0, -3.24), 'foreCarriage')
if TRAM:                                            # chilled iron wheels, six spokes, flange inside the rail
    w = Geo(); w.lathe([(.297, -.045), (.36, -.045), (.387, -.052), (.387, -.075), (.365, -.080), (.297, -.070), (.297, -.045)], 'iron', TYRE, axis=X, n=48, ang=30); w.lathe([(.297, .045), (.358, .045), (.362, -.045), (.297, -.045), (.297, .045)], 'iron', TYRE*1.3, axis=X, n=48, ang=30); w.lathe([(0, -.08), (.085, -.075), (.085, .05), (.06, .075), (0, .078)], 'iron', IRON, axis=X, n=20)
    for i in range(6): a = i*PI2/6; d = A(0, math.cos(a), math.sin(a)); w.sweep(rrect(.07, .035, .01), np.array([d*.06, d*.2, d*.305]), 'iron', IRON*1.1, normal=X, scale=[1.1, .85, 1.1])
    for n_, x, z in (('wheelFL', -1, ZW[1]), ('wheelFR', 1, ZW[1]), ('wheelRL', -1, ZW[0]), ('wheelRR', 1, ZW[0])): q = Geo(); q.merge(w, np.diag([-1., 1, 1]) if x < 0 else None); S.node(n_, q, NAME, (x*.735, .36, z), ao=True)
else:
    WF, WR = wheel(RF, 12, STRAW, DK, .070, .080, .085, .24), wheel(RR, 14, STRAW, DK, .075, .090, .095, .25); FLP = np.diag([-1., 1, 1])
    for n_, geo, par, x, y, z in (('wheelFL', WF, 'foreCarriage', -TW, RF, 0), ('wheelFR', WF, 'foreCarriage', TW, RF, 0), ('wheelRL', WR, NAME, -TW, RR, 0), ('wheelRR', WR, NAME, TW, RR, 0)):
        q = Geo(); q.merge(geo, FLP if x < 0 else None); S.node(n_, q, par, (x, y, z), ao=True)
S.finish(.40, street_dirt(1.25, .8)); S.far(NAME+'_far')
from coach import grubby
print({n: [round(float(v), 2) for v in S.world(S.names[n])[1]] for n in ('horseL', 'horseR', 'driverSeat', 'poleEnd', 'reinHands')})
if '--noglb' not in argv: S.pack(f'public/models/{NAME}.glb' if LINE in ('E', 'TI') else f'raw/m3/{NAME}-{LINE.lower()}.glb', '--lods', '.2', '--lod-skip', '_far', '--lod-min', '^wheel=.6;^letters=1;^body/varnish=.41;^body/paintedWood=.28' if TRAM else '^wheel=.34;^letters=1;^body/(varnish|paintedWood)=.28', '--simplify', '_far=.09;^body=.5', '--pos', '12', '--nrm', '8', '--uv', '10')
if '--shots' in argv:
    want = argv[argv.index('--shots')+1:]; studio(size=(1500, 1000)); show(S)
    CAM = dict(side=((-13, 1.75, -.9), (0, 1.75, -.9), 75), frontq=((-5.2, 1.7, -8.0), (0, 1.75, -1.1), 45), rearq=((4.6, 1.75, 6.2), (0, 1.75, -.4), 42), close=((2.7, 1.65, -.4), (.8, 1.6, -1.2), 32), stairs=((2.6, 1.7, 4.2), (0, 1.75, 1.2), 42), inside=((-.1, 2.05, .9), (.1, 1.55, -3), 20), top=((-3.6, 5.2, -5.6), (0, 2.9, -1.6), 45), wheel=((-2.6, .9, -3.6), (-.8, .75, -2.2), 45))
    for n_, a in CAM.items():
        if n_ in want: shoot(f'artifacts/vehicles/{NAME}{"" if LINE in ("E", "TI") else LINE}_{n_}.jpg', *a)
