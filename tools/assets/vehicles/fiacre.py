"""Paris cabs of the 1890s: `victoria` (open, hood folded) and `coupe` (closed). Proportions from the Carnavalet photograph
of a four-seat fiacre (PH1060, about 1900) and coachbuilders' drawings in the Met (CC0). Origin: ground under the rear axle; front -Z.
bl.sh tools/assets/vehicles/fiacre.py victoria|coupe [--noglb] [--shots names]
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from coach import *
argv = sys.argv[sys.argv.index('--')+1:]; KIND = argv[0]; V_ = 'varnish'; S = Scene(); g = Geo(); GLS = (.93, .96, .94); GOLD = srgb('#d9ac4a')
def em(n, p, par=KIND): S.node(n, None, par, p)
def sidepoly(pts, x, t, mat, col, b=.004, n=0):
    q = np.array(pts, float); q = spline(q, n, True) if n else q; g.prism(np.stack([-q[:, 0], q[:, 1]], 1), t, mat, col, np.stack([-Z, Y, X], 1), (x, 0, 0), b); last(g, 1, 3, .22)
if KIND == 'victoria':
    COL = srgb('#1f2f2a'); WC = srgb('#64241c'); LN = srgb('#d8b862'); ZF, RF, RR, TW = -1.90, .46, .57, .665; UP = srgb('#2b2622'); W = .53
    S.node(KIND, None, extras=dict(wheelRadiusFront=RF, wheelRadiusRear=RR, wheelbase=-ZF)); q = [(.27, 1.22), (.31, 1.02), (.24, .84), (.02, .74), (-.36, .70), (-.62, .60), (-.70, .60), (-.72, .72), (-.66, .92), (-.52, 1.06), (-.30, 1.10), (-.06, 1.17), (.12, 1.24)]
    for s in (-1, 1):
        sidepoly(q, s*W, .026, V_, COL, .005, 56); o = spline(np.array(q), 70, True); e = np.stack([np.full(70, s*(W+.013)), o[:, 1], o[:, 0]], 1); g.sweep(rrect(.010, .018, .003), e, V_, srgb('#141716'), normal=X*s, closed=True); i = offset2(np.stack([-o[:, 0], o[:, 1]], 1)[::1], .045) if np.sum(np.cross(np.stack([-o[:, 0], o[:, 1]], 1), np.roll(np.stack([-o[:, 0], o[:, 1]], 1), -1, 0))) > 0 else offset2(np.stack([-o[:, 0], o[:, 1]], 1)[::-1], .045)
        L = np.stack([np.full(len(i), s*(W+.0130)), i[:, 1], -i[:, 0]], 1); lining(g, L if s > 0 else L[::-1], .004, LN, X*s, mat=V_); text(g, '7402', (s*(W+.013), .93, -.12), np.stack([Z*(-s), Y, X*s], 1), .085, srgb('#d8d2c0'), V_, .15)
        P = spline([(s*.50, .60, -.50), (s*.49, .555, -.75), (s*.47, .555, -1.10), (s*.44, .66, -1.34), (s*.40, .88, -1.52), (s*.36, 1.02, -1.80), (s*.36, 1.03, -2.10)], 30); g.sweep(rrect(.085, .040, .010, 2), P, V_, COL, normal=Y, cap=.006); g.sweep(rrect(.006, .040, .002), P-Y*.045, 'iron', IRON, normal=Y); N = np.array([X*s]*24); g.sweep([(-.0006, -.002), (.0006, -.002), (.0006, .002), (-.0006, .002)], P[3:27]+X*s*.0208, V_, LN, normal=X*s, ends=False)
        cushion(g, (s*(W-.035), 1.115, -.20), Z*s, X*s*1., .56, .075, .045, 'leather', LEA*1.4, 6, 1, .004, 4, False)
        g.sweep(rrect(.012, .030, .003), spline([(s*.46, .56, -.80), (s*.52, .44, -.80), (s*.56, .34, -.80)], 8), 'iron', IRON, normal=Z); g.sweep(rrect(.012, .030, .003), spline([(s*.46, .56, -1.04), (s*.52, .44, -1.04), (s*.56, .34, -1.04)], 8), 'iron', IRON, normal=Z); g.box((s*.60, .335, -.92), (.17, .016, .30), 'iron', IRON, .004); g.box((s*.60, .345, -.92), (.145, .008, .27), 'rubber', srgb('#33302d'), .002)
        mudguard(g, (s*TW, RR, 0), RR+.085, .10, 2.62, .19, LEA*1.3, s); P = spline([(s*TW, RR+.57, -.33), (s*TW, .86, -.66), (s*.62, .52, -.86), (s*.60, .36, -.96)], 14)
    P = np.array([[A(x*W, y, z) for x in np.linspace(-1, 1, 7)] for z, y in ((-.66, .60), (-.36, .69), (.02, .73), (.24, .84), (.31, 1.02), (.27, 1.22))]); P = np.array([spline(P[:, j], 14) for j in range(7)]).transpose(1, 0, 2); g.shell(P, .018, V_, COL, flip=False); last(g, 6, 2.5, .2)
    g.box((0, .565, -.92), (.90, .03, .62), WD, UP, .004); g.box((0, .587, -.92), (.86, .014, .56), 'cloth_wool', srgb('#4a2d22'), .003); g.box((0, .72, -.64), (1.02, .27, .02), V_, COL, .004); g.box((0, .84, -.34), (1.02, .02, .62), 'oak', (1, 1, 1), .003)
    CU = srgb('#2a3350'); cushion(g, (0, .85, -.36), X, -Z, 1.00, .58, .15, 'cloth_wool', CU, 5, 3, .025, 7); cushion(g, (0, 1.115, .15), -X, unit(A(0, 1, .22)), 1.00, .40, .13, 'cloth_wool', CU, 6, 3, .028, 7)
    P = np.array([[A(x*.38, y, z) for x in np.linspace(-1, 1, 5)] for z, y in ((-1.18, .57), (-1.34, .66), (-1.49, .86), (-1.58, 1.02))]); g.shell(P, .018, V_, COL, flip=True, inner=('cloth_wool', srgb('#4a2d22')))
    # hood folded down: pleated leather laid round the back on its bows
    U = spline([(-.56, 1.20, -.08), (-.58, 1.25, .12), (-.53, 1.29, .40), (-.30, 1.31, .53), (0, 1.315, .56), (.30, 1.31, .53), (.53, 1.29, .40), (.58, 1.25, .12), (.56, 1.20, -.08)], 44); h = [( .02, -.085), (.085, -.075), (.10, -.055), (.07, -.042), (.115, -.025), (.12, -.010), (.08, .004), (.12, .022), (.115, .042), (.07, .050), (.095, .070), (.07, .088), (0, .098), (-.07, .085), (-.10, .055), (-.075, .035), (-.105, .010), (-.08, -.010), (-.10, -.04), (-.06, -.075)]
    n = np.stack([U[:, 0]*1.0, U[:, 0]*0, np.maximum(U[:, 2]-.05, 0)*1.6], 1); n[:, 0] = np.where(np.abs(U[:, 0]) > .05, n[:, 0], 0); sag = 1+.06*np.sin(np.arange(44)*1.9); sc = np.stack([np.interp(np.linspace(0, 1, 44), [0, .15, .5, .85, 1], [.32, .75, 1.15, .75, .32])*sag]*2, 1); g.sweep(np.array(h)[::1], U, 'leather', LEA*1.5, normal=n, scale=sc, ang=65); mottle(g.parts[-1], 9, .5)
    for s in (-1, 1):
        for k in range(3): g.sweep(rrect(.010, .024, .003), spline([(s*(W+.030), 1.09, -.12), (s*(W+.038), 1.20+.03*k, .02+.05*k), (s*(W+.03), 1.27+.02*k, .20+.05*k)], 8), 'oak' if k else 'iron', (1, 1, 1) if k else IRON, normal=X*s)
        g.lathe([(0, .012), (.018, .010), (.022, 0), (.022, -.008)][::-1], 'brass', BRS, (s*(W+.032), 1.09, -.12), X*s, n=16)
    B_ = coachbox(g, -1.80, 1.04, 1.40, COL); em('seatL', (-.25, 1.0, -.36)); em('seatR', (.25, 1.0, -.36)); em('footL', (-.2, .60, -.95)); em('footR', (.2, .60, -.95)); SPR = .40
else:
    COL = srgb('#141518'); PAN = srgb('#3b1719'); WC = srgb('#2a1718'); LN = srgb('#b8843c'); ZF, RF, RR, TW = -2.20, .48, .61, .69; ZB = .06; YT = 2.03; YW = 1.24; CU = srgb('#2c3142')
    S.node(KIND, None, extras=dict(wheelRadiusFront=RF, wheelRadiusRear=RR, wheelbase=-ZF)); hx = lambda y: .545-.055*np.clip((YW-np.asarray(y, float))/.6, 0, 1)**1.8-.025*np.clip((np.asarray(y, float)-YW)/.8, 0, 1)
    ys = np.linspace(.60, YW, 12); zf = np.interp(ys, [.60, .66, .80, 1.0, YW], [-1.24, -1.33, -1.41, -1.47, -1.50]); zb = np.interp(ys, [.60, .64, .74, .88, 1.0, YW], [-.62, -.55, -.42, -.20, -.04, ZB])
    P0 = lambda s, y0, y1, za, zb_, n=6, m=7: np.array([[A(s*hx(y), y, z) for z in np.linspace(za(y), zb_(y), n)] for y in np.linspace(y0, y1, m)]); fz = lambda y: np.interp(y, ys, zf); bz = lambda y: np.interp(y, ys, zb); k_ = lambda v: (lambda y: v)
    for s in (-1, 1):
        g.shell(P0(s, .60, YW, fz, bz, 14, 12), .022, V_, PAN, flip=s > 0, inner=('cloth_wool', CU*.8)); last(g, 6, 2.5, .2)
        g.shell(P0(s, YW, YT, k_(-.60), k_(ZB), 8, 10), .022, V_, COL, flip=s > 0, inner=('cloth_wool', CU*.8)); last(g, 6, 2.5, .2)
        for z, w in ((-1.485, .040), (-1.245, .050), (-.635, .070)): g.box((s*(hx(1.63)-.012), (YW+YT)/2, z), (.045, YT-YW, w), V_, COL, .006)
        g.box((s*(hx(YT)-.012), YT-.035, -1.05), (.045, .07, .92), V_, COL, .006); u = Z*(-s)
        framed(g, (s*(hx(1.6)-.016), 1.60, -.945), u, Y, .555, .70, .018, .030, V_, COL, GLS); framed(g, (s*(hx(1.6)-.016), 1.60, -1.365), u, Y, .195, .70, .018, .020, V_, COL, GLS)
        bd = lambda pts, w=.018, d=.010, col=COL: g.sweep(rrect(d, w, .003, 2), np.array([(s*(hx(y)+.004), y, z) for z, y in pts]), V_, col, normal=X*s, cap=.002)
        bd([(-1.505, YW), (ZB, YW)], .030, .016); bd([(z, y) for y, z in zip(ys, zf)], .024); bd([(z, y) for y, z in zip(ys, zb)], .024); bd([(-1.24, .605), (-.62, .605)], .026)
        gr = lambda pts: g.sweep([(-.001, -.003), (.0012, -.003), (.0012, .003), (-.001, .003)], np.array([(s*(hx(y)+.0008), y, z) for z, y in pts]), V_, srgb('#050505'), normal=X*s, ends=False)
        gr([(-1.235, y) for y in np.linspace(.62, YW, 9)]); gr([(-.645, y) for y in np.linspace(.62, YW, 9)])
        c = [(-1.19, 1.19), (-1.19, .67), (-.69, .67), (-.69, 1.19)]; c = np.array([(s*(hx(y)+.001), y, z) for a, b in zip(c, c[1:]+c[:1]) for z, y in zip(np.linspace(a[0], b[0], 6)[:-1], np.linspace(a[1], b[1], 6)[:-1])]); lining(g, c if s < 0 else c[::-1], .0045, LN, X*s, mat=V_, lift=.0015)
        g.sweep(circle(10, .007), spline([(s*(hx(1.16)+.012), 1.165, -.70), (s*(hx(1.16)+.030), 1.165, -.72), (s*(hx(1.16)+.030), 1.165, -.80)], 8), 'brass', BRS); g.lathe([(.016, 0), (.016, .004), (.009, .008), (.009, .014)], 'brass', BRS, (s*(hx(1.16)+.001), 1.165, -.70), X*s, n=14)
        for y in (.72, 1.05, 1.35, 1.85): g.rod((s*(hx(y)+.007), y-.03, -1.243), (s*(hx(y)+.007), y+.03, -1.243), .007, 'iron', BLACK, 8)
        text(g, '9156', (s*(hx(1.62)+.0005), 1.70, -.28), np.stack([u, unit(A(-s*.031, 1, 0)), X*s], 1), .10, srgb('#d8d2c0'), V_, .15, lift=.006)
        for z in (-1.08, -.82): g.sweep(rrect(.012, .030, .003), spline([(s*.46, .60, z), (s*.53, .46, z), (s*.57, .35, z)], 8), 'iron', IRON, normal=Z)
        g.box((s*.61, .345, -.95), (.17, .016, .33), 'iron', IRON, .004); g.box((s*.61, .355, -.95), (.145, .008, .30), 'rubber', srgb('#33302d'), .002)
        cushion(g, (s*.495, 1.42, -.26), Z*s, Y, .60, .42, .035, 'cloth_wool', CU, 5, 3, .010, 4); g.box((s*(hx(1.6)-.055), 1.33, -.945), (.006, .16, .05), 'cloth_wool', srgb('#7a6a48'), .002)
        g.sweep(rrect(.045, .035, .007), spline([(s*.42, .97, -.05), (s*.42, .92, -.30), (s*.42, .70, -.52), (s*.42, .62, -.70)], 12), 'iron', IRON, normal=Y)
    for y0, y1, za, col in ((.60, YW, bz, PAN), (YW, YT, k_(ZB), COL)): P = np.array([[A(x*hx(y), y, za(y)+.035*(1-x*x)) for x in np.linspace(-1, 1, 11)] for y in np.linspace(y0, y1, 12)]); g.shell(P, .022, V_, col, flip=False, inner=('cloth_wool', CU*.8)); last(g, 6, 2.5, .2)
    framed(g, (0, 1.72, ZB+.045), X, Y, .34, .22, .022, .020, V_, COL, (.35, .38, .36)); text(g, '9156', (0, 1.44, ZB+.0355), np.eye(3), .10, srgb('#d8d2c0'), V_, .15)
    g.sweep(rrect(.016, .030, .004, 2), np.array([A(x*(hx(YW)+.004), YW, ZB+.040*(1-x*x)+.004) for x in np.linspace(-1, 1, 11)]), V_, COL, normal=Z)
    P = np.array([[A(x*hx(y), y, fz(y)-.02*(1-x*x)) for x in np.linspace(-1, 1, 9)] for y in np.linspace(.60, YW, 12)]); g.shell(P, .022, V_, PAN, flip=True, inner=('cloth_wool', CU*.8)); last(g, 6, 2.5, .2)
    framed(g, (0, 1.62, -1.505), -X, Y, 1.00, .74, .024, .045, V_, COL, GLS, mull=(0,)); g.box((0, YW, -1.515), (1.08, .035, .05), V_, COL, .006); g.box((0, YT-.03, -1.505), (1.05, .06, .05), V_, COL, .006)
    zr = np.linspace(-1.58, ZB+.10, 9); P = np.array([[A(x*.575, YT+.012+.055*(1-x*x)-.02*abs((z+.74)/.84)**3, z) for x in np.linspace(-1, 1, 11)] for z in zr]); g.shell(P, .030, 'leather', LEA*1.25, flip=False, inner=('cloth_wool', srgb('#5b5344')))
    e = np.array([(-.572, YT+.0, -1.575), (-.572, YT+.0, ZB+.09), (.572, YT+.0, ZB+.09), (.572, YT+.0, -1.575)]); [g.sweep(rrect(.018, .026, .005, 2), np.array([a, b]), V_, COL, normal=Y, cap=.003) for a, b in zip(e, np.roll(e, -1, 0))]
    r = spline([(-.50, YT+.22, -1.45), (-.50, YT+.22, -.06), (-.44, YT+.22, 0), (.44, YT+.22, 0), (.50, YT+.22, -.06), (.50, YT+.22, -1.45), (.44, YT+.22, -1.50), (-.44, YT+.22, -1.50)], 90, True); g.tube(r, .009, 'iron', IRON, n=8, closed=True)
    for x, z in [(s*.50, z) for s in (-1, 1) for z in (-1.40, -.96, -.52, -.08)]+[(x, z) for x in (-.2, .2) for z in (0, -1.50)]: g.rod((x, YT+.02, z), (x, YT+.22, z), .007, 'iron', IRON, 8)
    for x in np.linspace(-.40, .40, 5): g.box((x, YT+.085, -.74), (.05, .020, 1.36), 'oak', (1, .9, .8), .004)
    g.box((0, .625, -.92), (.94, .03, .64), WD, COL, .004); g.box((0, .648, -.95), (.90, .014, .58), 'cloth_wool', srgb('#4a2d22'), .003); g.box((0, .80, -.56), (.96, .30, .02), WD, COL, .004); g.box((0, .95, -.30), (.96, .02, .54), 'oak', (1, 1, 1), .003)
    cushion(g, (0, .96, -.32), X, -Z, .95, .52, .15, 'cloth_wool', CU, 5, 3, .025, 6); cushion(g, (0, 1.42, .00), -X, unit(A(0, 1, .05)), .95, .74, .11, 'cloth_wool', CU, 6, 4, .026, 6)
    # the neck from the body to the boot
    for s in (-1, 1): sidepoly([(-1.44, 1.16), (-1.42, .82), (-1.52, .86), (-1.66, .97), (-1.90, 1.02), (-2.02, 1.02), (-2.02, 1.12), (-1.72, 1.14)], s*.36, .03, V_, COL, .005); g.sweep(rrect(.05, .04, .008), spline([(s*.36, .60, -1.20), (s*.36, .78, -1.44), (s*.36, .93, -1.64), (s*.36, .985, -1.95), (s*.36, .985, -2.45)], 18), 'iron', IRON, normal=Y)
    P = np.array([[A(x*.36, y, z) for x in np.linspace(-1, 1, 3)] for z, y in ((-1.44, 1.15), (-1.72, 1.13), (-2.0, 1.11))]); g.shell(P, .02, V_, COL, flip=True)
    B_ = coachbox(g, -2.08, 1.06, 1.42, COL); em('seatL', (-.24, 1.11, -.30)); em('seatR', (.24, 1.11, -.30)); em('footL', (-.18, .66, -.85)); em('footR', (.18, .66, -.85)); SPR = .43
FL = [lamp(g, p, 1.12, i*2-1, case=BLACK, glass=(.9, .92, .9)) for i, p in enumerate(B_['lamps'])]
for i, p in enumerate(B_['lamps']): g.sweep(rrect(.012, .024, .003), np.array([(p[0]*.80, p[1]+.03, p[2]), (p[0]*.99, p[1]+.03, p[2])]), 'iron', IRON, normal=Y)
undercarriage(S, KIND, g, ZF, RF, RR, TW, WC, LN, 12, 14, .040, True, SPR); S.node('body', g, KIND)
em('driverSeat', B_['seat']); em('driverFeet', B_['feet']); em('reinHands', B_['hands']); em('lampL', FL[0]); em('lampR', FL[1])
S.finish(.30, street_dirt(.95, .7)); S.far(KIND+'_far'); print({n: [round(float(v), 2) for v in S.world(S.names[n])[1]] for n in ('horse', 'driverSeat', 'reinHands', 'shaftEndR')})
if '--noglb' not in argv: S.pack(f'public/models/fiacre_{KIND}.glb', '--lods', '.22', '--lod-skip', '_far', '--lod-min', '^wheel=.34', '--simplify', '_far=.03;^body=.58', '--pos', '12', '--nrm', '8', '--uv', '10')
if '--shots' in argv:
    want = argv[argv.index('--shots')+1:]; studio(size=(1500, 1000)); show(S); m = ZF/2-.3
    CAM = dict(side=((-9, 1.3, m), (0, 1.0, m), 72), frontq=((-3.0, 1.6, -5.6), (0, .95, -1.2), 45), rearq=((3.0, 1.65, 3.2), (0, .95, -.8), 45), close=((1.9, 1.5, -2.2), (.2, .95, -.6), 38), box=((-1.9, 1.75, -3.3), (0, 1.3, ZF+.1), 45))
    for n_, a in CAM.items():
        if n_ in want: shoot(f'artifacts/vehicles/{KIND}_{n_}.jpg', *a)
