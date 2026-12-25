"""July Column, Place de la Bastille (Alavoine and Duc, 1840). Heights scaled off Baldus's photograph (Getty, about 1860) against the published
50.33 m from ground to torch; plan sizes checked against OpenStreetMap (base r 9.05, railing r 14.9, shaft 3.6 to 3.0 m).
run.sh column.py [column|genie|railing|names ...] [q1]     default: all, three LODs, to artifacts/street/column_all.glb; then
node tools/pack-glb.mjs artifacts/street/column_all.glb public/models/column.glb --pos 14 --nrm 8 --uv 8
Front (+Y here, -Z in three.js) = the lion. True bearing: turn the whole thing by rotation.y = +71.5 degrees."""
import sys, os, time; sys.path.insert(0, os.path.dirname(__file__)); import lib; from lib import *
from column_parts import *; import column_figures as CF
from column_parts import mid, near
def box(*a, segs=1, **k): return lib.box(*a, segs=segs, **k)
MA = lin('#e9e4da'); MB = lin('#b9b2a4'); MR = lin('#b39a8d')
def sq(pr, mat, tint, n=5, half0=1.0):
    """moulding round a square; profile (half side, z), going up"""
    n = max(1, int(n * min(1, lib.Q * 1.2))); P = [(-1, -1), (1, -1), (1, 1), (-1, 1)]; path = []
    for i in range(4): a, b = P[i], P[(i+1) % 4]; path += [(a[0] + (b[0]-a[0]) * j / n, a[1] + (b[1]-a[1]) * j / n) for j in range(n)]
    return moulding([(h - 1, z) for h, z in pr], path, mat, tint)
def cap(half, z, mat, tint): return mesh([(-half, -half, z), (half, -half, z), (half, half, z), (-half, half, z)], [(0, 1, 2, 3)], mat, tint, smooth=False)
def softuv(me):
    """one sheared projection for small ornament: no seams, so no split vertices"""
    if me.uv_layers.get('UV0'): me.uv_layers.remove(me.uv_layers['UV0'])
    l = me.uv_layers.new(name='UV0'); c = np.empty(len(me.vertices) * 3, 'f'); me.vertices.foreach_get('co', c); c = c.reshape(-1, 3); k = np.empty(len(me.loops), 'i'); me.loops.foreach_get('vertex_index', k)
    l.data.foreach_set('uv', np.stack([c[:, 0] + .45 * c[:, 1], c[:, 2] + .55 * c[:, 1]], 1)[k].astype('f').ravel())
def J(parts):
    """join by material straight away (many loose objects make Blender crawl)"""
    G = {}
    for p in _flat_(parts):
        if p.get('keep') is None: p['keep'] = int(max(p.dimensions) >= 2.6)
        if p['keep'] or p.data.materials[0].name != 'bronze': lib._boxuv(p.data)
        else: softuv(p.data)
        G.setdefault((p.data.materials[0].name, p['keep']), []).append(p)
    out = []
    for (m, k), v in G.items(): o = join(v, 'j'); o['keep'] = k; out.append(o)
    return out
def K(o): o['keep'] = 1; return o                 # not to be reduced afterwards
def four(fn, *a):
    out = []
    for k in range(4): out += [move(p, rot=(0, 0, k * pi / 2)) for p in J(fn(k, *a))]
    return out
def _flat_(x): return list(lib._flat(x if isinstance(x, (list, tuple)) else [x]))
def rad(parts, a, r, z, tilt=0):
    """put parts facing +Y on a cylinder: a = angle from the front, counter-clockwise from above"""
    for p in _flat_(parts):
        if tilt: move(p, rot=(tilt, 0, 0))
        move(p, (0, r, z)); move(p, rot=(0, 0, a))
    return parts
t0 = time.time()
SH0, SH1 = 16.4, 39.15
def shr(z): t = (z - SH0) / (SH1 - SH0); return 1.86 - .33 * t - .02 * math.sin(pi * t) * -1.5
BANDS = [(18.15, 19.10, '1830'), (24.45, 25.30, '29'), (30.55, 31.40, '28'), (36.30, 37.15, '27')]

def marble():
    P = [lathe([(14.72, .0), (14.72, .16), (9.30, .30)], 96, 'marble', MB, lo=16)]
    P.append(lathe([(9.42, .30), (9.42, .78), (9.34, .84), (9.24, .90), (9.02, .98), (9.0, 1.02), (9.0, 3.02), (9.05, 3.05), (9.05, 3.13), (9.13, 3.16), (9.2, 3.24), (9.22, 3.34), (9.19, 3.44), (9.10, 3.50), (9.10, 3.56), (9.20, 3.60), (9.26, 3.68), (9.38, 3.76), (9.50, 3.80), (9.52, 3.84), (9.52, 3.99), (9.46, 4.02), (9.40, 4.03), (8.98, 4.12), (8.98, 4.26), (8.94, 4.28), (4.3, 4.44)], 96, 'marble', MA, deg=28, lo=24))
    if mid():
        for i in range(24):
            h = lionhead(.44, 'marble', MA, 600 if near() else 160); rad(h, tau * (i + .5) / 24, 9.20, 3.33); P.append(h)
        if near():
            for i in range(48): P += rad([box(.012, .012, 1.98, (0, 0, 0), 'marble', BRD, 0)], tau * i / 48, 8.997, 1.03)          # joints
        # the low door to the vault, in the wall at the left hand of the lion side
        d = [box(1.34, .10, 1.92, (0, 0, 0), 'marble', MA, .02), box(1.06, .12, 1.74, (0, .012, .02), 'bronze', BRD, .01)] + [box(.42, .02, .70, (s * .26, .075, z), 'bronze', BR, .012) for s in (-1, 1) for z in (.12, .92)]
        P += rad(d, math.radians(62), 8.96, 1.0)
    P.append(sq([(4.55, 4.34), (4.55, 5.12), (4.52, 5.16), (4.36, 5.20), (4.30, 5.24), (4.24, 5.36), (4.20, 5.42), (4.20, 5.50), (4.17, 5.52), (4.17, 6.74), (4.21, 6.76), (4.21, 6.84), (4.27, 6.88), (4.36, 6.98), (4.44, 7.02), (4.46, 7.04), (4.46, 7.16), (4.42, 7.18), (3.2, 7.38)], 'marble', MA, 7)); 
    paintfn(P[-1], lambda c, t: tuple(x * (.50 if c.z < 5.14 else 1) for x in t))
    def face(k):
        O = []
        if not mid(): return [move(m, (x, 4.17, 6.12)) for x in np.linspace(-3.42, 3.42, 6) for m in medallion(3, .40)]
        for i in range(7):
            x = -3.99 + 7.98 * i / 6; w = .30
            O += [box(w, .05, 1.20, (x, 4.17, 5.53), 'marble', MA, .008), box(w * .62, .03, .92, (x, 4.19, 5.67), 'marble', MB, .012)]
        for i in range(6): O += [move(m, (-3.325 + 1.33 * i, 4.175, 6.13)) for m in medallion([0, 1, 3, 2, 0, 1][i] if k % 2 == 0 else [1, 2, 0, 3, 1, 2][i], .43)]
        return O
    return P + four(face)

def strigil(half, z0, z1, n, off, flip):
    """field of S-shaped flutes on the front face"""
    c = 3 if near() else 2; rows = 8 if near() else 5; VV, F, U = [], [], []; N = n * c
    for j in range(rows + 1):
        t = j / rows; sh = math.sin(tau * t) * .075 * flip
        for i in range(N + 1):
            x = -half + 2 * half * i / N; ed = min(1, min(half - abs(x), .12) / .12); ph = (i % c) / c; d = -.048 * math.sin(pi * ph) ** .8 * min(1, 9 * min(t, 1 - t)); VV.append((-(x + sh * ed), off + d, z0 + (z1 - z0) * t))
    for j in range(rows):
        for i in range(N): a = j * (N + 1) + i; F.append((a, a + 1, a + N + 2, a + N + 1)); U.append(((i*.05, j*.15), (i*.05+.05, j*.15), (i*.05+.05, j*.15+.15), (i*.05, j*.15+.15)))
    return K(sharp(mesh(VV, F, 'bronze', BR, U), 75))
def pedestal():
    sq_ = sq; P = [K(sq_([(3.32, 7.20), (3.32, 8.02), (3.29, 8.06), (3.24, 8.08), (3.24, 8.56), (3.27, 8.60), (3.27, 8.70), (3.22, 8.74), (3.13, 8.82), (3.02, 8.96), (2.98, 9.02), (2.96, 9.04), (2.96, 9.12), (2.885, 9.16), (2.865, 9.2)], 'bronze', BRD, 5))]
    P.append(K(sq([(2.83, 9.18), (2.83, 12.30), (2.90, 12.32), (2.97, 12.40), (3.0, 12.50), (3.0, 12.56), (3.27, 12.60), (3.28, 12.70), (3.30, 12.72), (3.345, 12.82), (3.38, 12.95), (3.40, 12.97), (3.40, 13.05), (3.36, 13.08)], 'bronze', BRD, 5)))
    P.append(K(sq([(3.36, 13.08), (3.10, 13.14), (2.98, 13.24), (2.93, 13.40), (2.90, 13.60), (2.90, 13.92), (2.86, 13.97), (2.60, 14.0), (2.60, 14.66), (2.63, 14.70), (2.63, 14.86), (2.60, 14.92), (2.3, 14.94)], 'bronze', BR, 5))); P.append(cap(2.62, 14.93, 'bronze', BR))
    def face(k):
        O = []
        if mid(): O += [strigil(2.86, 9.22, 10.82, 40, 2.873, 1), strigil(2.86, 10.90, 12.28, 40, 2.873, -1), box(5.74, .02, .07, (0, 2.87, 10.825), 'bronze', BR, .008)]
        # inscription panel
        z0, z1, w = (10.42, 12.12, 2.05) if k in (0, 2) else (10.72, 12.10, 2.05)
        O.append(box(2 * w, .10, z1 - z0, (0, 2.88, z0), 'bronze', BRD, .02))
        if mid():
            O += [box(2 * w + .12, .06, .07, (0, 2.93, z), 'bronze', BR, .015) for z in (z0 - .03, z1 - .04)] + [box(.07, .06, z1 - z0, (s * w, 2.93, z0), 'bronze', BR, .015) for s in (-1, 1)]
        T = 2.935
        if k in (1, 3):
            for s, x in (('27', -1.36), ('28', 0), ('29', 1.36)): O.append(flat_text(s, .30, -x, 11.68, T))
            O += [flat_text('JUILLET', .36, .80, 10.90, T), flat_text('1830', .36, -1.22, 10.90, T)]
        else:
            tx = ['A LA GLOIRE', 'DES CITOYENS FRANCAIS', "QUI S'ARMERENT ET COMBATTIRENT", 'POUR LA DEFENSE DES LIBERTES PUBLIQUES', 'DANS LES MEMORABLES JOURNEES', 'DES 27 28 29 JUILLET 1830'] if k == 0 else ['LOI DU 13 DECEMBRE 1830', 'ART 15', 'UN MONUMENT SERA CONSACRE', 'A LA MEMOIRE', 'DES EVENEMENTS DE JUILLET', 'LOI DU 9 MARS 1833']
            if near():
                for i, s in enumerate(tx): h = .20 if i == 0 else .135; O.append(flat_text(s, h, 0, 11.80 - .235 * i, T, 0))
        # swags
        lf = 1.0; g = lambda x0, x1, zt, sag, r, y=3.02: spline([(x0, y - .04, zt), (x0 + (x1 - x0) * .22, y + .05, zt - sag * .72), ((x0 + x1) / 2, y + .08, zt - sag), (x0 + (x1 - x0) * .78, y + .05, zt - sag * .72), (x1, y - .04, zt)], 5)
        sw = lambda r: (lambda t: r * (.62 + .38 * math.sin(pi * t)))
        if k in (1, 3):
            for i in range(3): x = -2.05 + 1.3667 * i; O += garland(g(x, x + 1.3667, 12.03, .52, .12), sw(.125))
        for s in (-1, 1):                    # round the corner: each face makes its own half
            O += garland(spline([(s * 2.05, 2.98, 12.03), (s * 2.28, 3.05, 11.66), (s * 2.62, 3.05, 11.44), (s * 2.97, 2.97, 11.40)], 5), lambda t: .085 + .05 * t)
        if mid():
            for x in ([-2.05, -.6833, .6833, 2.05] if k in (1, 3) else [-2.05, 2.05]):     # ties
                O += [ell2((x, 3.03, 12.04), (.075, .07, .07))] + [tube(spline([(x, 3.03, 12.05), (x + s * .13, 3.05, 12.10), (x + s * .20, 3.0, 12.0), (x + s * .27, 3.0, 12.04)], 3), .022, 5, 'bronze', BR, squash=(1.6, .5), up=(0, 0, 1)) for s in (-1, 1)] + [tube(spline([(x + s * .03, 3.03, 12.0), (x + s * .07, 3.0, 11.86), (x + s * .05, 3.0, 11.70)], 3), .02, 5, 'bronze', BR) for s in (-1, 1)]
        if k == 0: O.append(move(lion(), (.05, 2.86, 9.16), scale=1.12))
        elif mid():
            c = (0, 3.0, 9.92); O += garland([(c[0] + .46 * math.cos(a), c[1], c[2] + .46 * math.sin(a)) for a in np.linspace(pi / 2 - .15, pi / 2 - tau + .15, 26)], lambda t: .075 + .03 * math.sin(pi * t))
            if k == 2:           # arms of Paris: the ship on a shield
                O += [prism([(-.27, .30), (-.27, -.05), (-.17, -.24), (0, -.35), (.17, -.24), (.27, -.05), (.27, .30)], .08, 'bronze', BR, .02, (0, 2.98, 9.95)), prism([(-.19, -.02), (-.12, -.12), (.12, -.12), (.19, -.02)], .06, 'bronze', BR, .01, (0, 3.03, 9.93)), box(.018, .03, .24, (0, 3.03, 9.90), 'bronze', BR, 0), prism([(-.12, .02), (.12, .02), (.09, .16), (-.09, .16)], .04, 'bronze', BR, .01, (0, 3.035, 9.93))]
            else:                # palm through the wreath
                st = spline([(1.25, 2.94, 9.92), (.7, 3.0, 9.98), (.0, 3.03, 9.92), (-.7, 3.03, 10.06), (-1.45, 3.0, 10.16)], 6); O.append(tube(st, lambda t: .035 - .02 * t, 6, 'bronze', BR))
                for i in range(26 if near() else 12):
                    t = .42 + .57 * i / (26 if near() else 12); q = t * (len(st) - 1); a = int(q); p = st[min(a, len(st) - 1)].lerp(st[min(a + 1, len(st) - 1)], q - a)
                    for s in (-1, 1): L = .42 * (1 - .55 * abs(2 * (t - .42) / .57 - .8)); O.append(tube([p, p + V((-L * .75, .06, s * L * .34 + .02)), p + V((-L * 1.2, .02, s * L * .72 + .03))], [.016, .021, .003], 4, 'bronze', BR, squash=(1, .6)))
                for s in (-1, 1): O.append(tube(spline([(0, 3.05, 10.40), (s * .22, 3.07, 10.50), (s * .38, 3.03, 10.38), (s * .55, 3.0, 10.46), (s * .72, 2.97, 10.36)], 4), .03, 6, 'bronze', BR, squash=(1.5, .5), up=(0, 0, 1)))
        # cornice: eggs below, palmettes on the crown; leaf-and-dart on the base
        if near():
            n = 30; O += [move(ell2((0, 0, 0), (.062, .055, .085)), (-2.94 + 5.88 * (i + .5) / n, 2.965, 12.44)) for i in range(n)]
            n = 22
            for i in range(n): O += [move(p, (-3.32 + 6.64 * (i + .5) / n, 3.285, 12.735), rot=(-.32, 0, 0)) for p in palmette(.27, .23, 5, thick=.045, fine=False)]
            O += [move(ell2((0, 0, 0), (.085, .05, .10)), (-3.08 + 6.16 * (i + .5) / 24, 3.10, 8.87), (.75, 0, 0)) for i in range(24)]
        # the great swag above the cornice
        if mid():
            O += garland(spline([(-2.86, 2.96, 13.86), (-2.1, 3.02, 13.52), (-1.1, 3.06, 13.27), (0, 3.08, 13.20), (1.1, 3.06, 13.27), (2.1, 3.02, 13.52), (2.86, 2.96, 13.86)], 5), lambda t: .07 + .10 * math.sin(pi * t), leaf=1.0, dens=1.0)
            for s in (-1, 1):
                O.append(tube(spline([(s * 2.0, 2.97, 13.62), (s * 1.75, 2.99, 13.74), (s * 1.5, 2.96, 13.64), (s * 1.25, 2.96, 13.70), (s * 1.0, 2.94, 13.60)], 4), .03, 5, 'bronze', BR, squash=(1.6, .4), up=(0, 0, 1)))
                O += [move(p, (s * 2.80, 3.06, 13.14), (-.35, 0, 0)) for p in palmette(.60, .62, 5, thick=.07, curl=.06)]
        return O
    P += four(face)
    for k in range(4): c = cock(); move(c, scale=1.03); move(c, rot=(0, 0, -pi / 4)); move(c, (2.74, 2.74, 13.93)); move(c, rot=(0, 0, k * pi / 2)); P.append(c)
    return P

def flute_zone(z0, z1, n=20):
    c = 8 if near() else 6 if mid() else 2; h = z1 - z0; w = .5; rl = tau * 1.75 / n * .42                    # rl: radius of the round ends
    zs = [z0, z0 + .10] + [z0 + .10 + rl * f for f in ((.12, .35, .65, 1) if near() else (.5, 1))]; zs = zs + [z0 + h - (z - z0) for z in zs][::-1]
    def rfn(a, r, z):
        ph = ((a / tau * n) % 1 + 1) % 1; x = abs(ph - .5) / .42; e = min(z - z0 - .10, z1 - .10 - z) / rl; half = 1 if e >= 1 else 0 if e <= 0 else math.sqrt(1 - (1 - e) ** 2)
        return r - (.085 * math.sqrt(max(0, 1 - (x / half) ** 2 * .92)) if half > .01 and x < half else 0)
    q = lib.Q; lib.Q = 1; o = lathe([(shr(z), z) for z in zs], n * c, 'bronze', BR, rfn=rfn, deg=38); lib.Q = q; return K(o)
def band(z0, z1, date):
    h = z1 - z0; zc = (z0 + z1) / 2; r = shr(zc); P = [lathe([(r - .02, z0), (r + .07, z0), (r + .085, z0 + .04), (r + .07, z0 + .08), (r + .015, z0 + .09), (r + .015, z1 - .09), (r + .07, z1 - .08), (r + .085, z1 - .04), (r + .07, z1), (r - .02, z1)], 80, 'bronze', BRD, deg=50, lo=20)]
    R = r + .02; W = tau * R / 8; H = (h - .18) / 2
    def on(x, y, d): a = x / R; return V((-math.sin(a) * (R + d), math.cos(a) * (R + d), zc + y))
    for k in range(4):
        l = lionhead(.62, 'bronze', BR, 900) if mid() else sphere(.2, segs=8, mat='bronze', tint=BR); P += rad([l], k * pi / 2, R + .04, zc)
        a0 = (k + .5) * pi / 2 * R                                # cartouche with the date
        if mid():
            out = [(-.40, H * .72), (-.24, H * .60), (0, H * .86), (.24, H * .60), (.40, H * .72), (.44, .10), (.32, -H * .45), (0, -H * .88), (-.32, -H * .45), (-.44, .10)]
            P.append(tube([on(a0 + x, y, .025) for x, y in spline2(out, 3, True)], .030, 5, 'bronze', BR, closed=True)); 
            q, w = strokes(date, .24 if len(date) == 2 else .19, 6, serif=near()); P.append(lettering(q, lambda x, y, d: on(a0 + x - w / 2, y - .10, .02 + d), 'gilt', depth=0))
        if mid():
            for s in (-1, 1):
                L = lambda x, y, d=.02: on(k * pi / 2 * R + s * x, y, d); w0 = .36; w1 = 2 * W - .50; sp = (w1 - w0) / 2
                for i in range(2):
                    c = (w0 + sp * (i + .5), (.06 if i else -.06)); up = 1 if i else -1; rr = H * .78
                    P.append(tube([L(x, y, .03) for x, y in spiral(c, rr, 1.35, -up * pi / 2 if i else pi / 2 * 1, up, 18, .20)], lambda t: .036 - .016 * t, 5, 'bronze', BR)); 
                    if near():
                        for j in range(6): a = tau * j / 6; b = L(c[0] + .055 * math.cos(a), c[1] + .055 * math.sin(a), .035); P.append(ell2(b, (.032, .032, .032)))
                        for j in range(7): a = tau * j / 7 + .3; x, y = c[0] + math.cos(a) * rr * 1.05, c[1] + math.sin(a) * rr * 1.0; y = max(-H * .92, min(H * .92, y)); x2, y2 = x + math.cos(a + .9) * .13, max(-H, min(H, y + math.sin(a + .9) * .13)); P.append(tube([L(x, y), L((x + x2) / 2, (y + y2) / 2, .05), L(x2, y2, .015)], [.022, .040, .006], 4, 'bronze', BR, squash=(1, .7)))
    return P
def spline2(p, n, closed=False): return [(q.x, q.y) for q in spline([(a, b, 0) for a, b in p], n, closed)]
def shaft():
    leafy = lambda n, d: (lambda a, r, z: r + d * abs(math.sin(a * n / 2)) ** .7)
    P = [lathe([(2.58, 14.93), (2.60, 14.97), (2.60, 15.06)], 64, 'bronze', BR), K(lathe([(2.56, 15.06), (2.62, 15.14), (2.64, 15.26), (2.60, 15.40), (2.50, 15.50), (2.42, 15.53)], 144, 'bronze', BR, rfn=leafy(36, -.05) if mid() else None, deg=75)),
         lathe([(2.42, 15.53), (2.42, 15.60), (2.22, 15.64), (2.14, 15.74), (2.13, 15.82), (2.20, 15.90), (2.26, 15.92), (2.26, 15.96)], 64, 'bronze', BR), K(lathe([(2.24, 15.96), (2.29, 16.02), (2.29, 16.12), (2.22, 16.20), (2.10, 16.24)], 144, 'bronze', BR, rfn=leafy(48, -.045) if mid() else None, deg=75)), lathe([(2.10, 16.24), (2.08, 16.28), (1.98, 16.30), (1.92, 16.36), (shr(16.4), 16.45)], 64, 'bronze', BR)]
    P += [flute_zone(16.45, BANDS[0][0]), flute_zone(BANDS[3][1], 39.0)]
    for b in BANDS: P += J(band(*b))
    for a, b in zip(BANDS, BANDS[1:]):
        z0, z1 = a[1], b[0]; P.append(lathe([(shr(z0 + (z1 - z0) * i / 12), z0 + (z1 - z0) * i / 12) for i in range(13)], 64, 'bronze', BR, lo=16))
        if near():
            for i in range(8): r = shr((z0 + z1) / 2); P += rad([mesh([(-.008, 0, 0), (.008, 0, 0), (.008, shr(z1) - shr(z0), z1 - z0), (-.008, shr(z1) - shr(z0), z1 - z0)], [(1, 0, 3, 2)], 'bronze', BRD)], tau * (i + .5) / 8, shr(z0) + .003, z0)
    # bead and reel under the capital
    P.append(lathe([(1.53, 39.0), (1.60, 39.02), (1.60, 39.08), (1.56, 39.10), (1.56, 39.16), (1.62, 39.2), (1.64, 39.26), (1.60, 39.32), (1.5, 39.36)], 60, 'bronze', BR))
    if near(): P += [rad([ell2((0, 0, 0), (.075 if i % 2 else .03, .05, .06))], tau * i / 56, 1.60, 39.26)[0] for i in range(56)]
    return P

def bell(z): return float(np.interp(z, [39.3, 39.6, 40.0, 40.5, 41.0, 41.4], [1.52, 1.54, 1.60, 1.74, 1.98, 2.3]))
def abacus_plan(e=0, n=10):
    """concave-sided square with cut corners, counter-clockwise"""
    n = max(3, int(n * lib.Q + .5)); out = []; c = 2.02 + e; D = 2.62 + e; dip = .74
    for k in range(4):
        for i in range(n + 1): x = 1 - 2 * i / n; p = V((c * x, D - dip * (1 - x * x), 0)); p.rotate(Matrix.Rotation(k * pi / 2, 3, 'Z')); out.append((p.x, p.y))
    return out
def capital():
    P = [lathe([(bell(z), z) for z in np.linspace(39.32, 41.35, 9)], 48, 'bronze', BRD, lo=12)]; ab = abacus_plan()
    P.append(moulding([(-.95, 41.22), (-.30, 41.24), (-.22, 41.27), (-.16, 41.34), (-.13, 41.52), (-.11, 41.55), (-.04, 41.58), (.0, 41.63), (.0, 41.74), (-.03, 41.76)], ab, 'bronze', BR)); 
    P.append(mesh([(x, y, 41.76) for x, y in abacus_plan(-.03)], [tuple(range(len(ab)))], 'bronze', BR, smooth=False)); P.append(mesh([(x * .86, y * .86, 41.23) for x, y in ab], [tuple(range(len(ab)))[::-1]], 'bronze', BRD, smooth=False))
    if near():
        L = sum(math.dist(a, b) for a, b in zip(ab, ab[1:] + ab[:1])); 
        for i, (a, b) in enumerate(zip(ab, ab[1:] + ab[:1])):
            m = max(1, int(math.dist(a, b) / .15))
            for j in range(m): t = (j + .5) / m; x, y = a[0] + (b[0]-a[0]) * t, a[1] + (b[1]-a[1]) * t; k = 1 - .085 / math.hypot(x, y); P.append(ell2((x * k, y * k, 41.545), (.055, .055, .05)))
    n = 20 if mid() else 10                                                          # ring of shell leaves
    for i in range(n):
        big = i % 2; h = .84 if big else .60; P += rad(palmette(.66, h, 7, thick=.12, curl=.38 if big else .30), tau * i / n, 1.56, 39.34)
    def corner(k):
        """bracket and scroll under each corner; built on the +Y axis, turned 45 degrees"""
        O = []; q = lib.Q; w = .56
        path = spline2([(1.60, 39.85), (1.86, 40.35), (2.26, 40.76), (2.74, 40.93), (3.02, 40.92)], 5) + [(3.0 + a, 40.68 + b) for a, b in spiral((0, 0), .25, 1.6, 1.45, -1, 20, .22)]
        th = [.055] * len(path); VV, F = [], []; m = len(path); pr = [(-w/2, 0), (-w/2, .06), (-w/2 + .05, .075), (0, .045), (w/2 - .05, .075), (w/2, .06), (w/2, 0), (0, -.03)]; c = len(pr)
        for i, (r, z) in enumerate(path):
            a, b = path[max(0, i-1)], path[min(m-1, i+1)]; tx, tz = b[0]-a[0], b[1]-a[1]; l = math.hypot(tx, tz) or 1; nx, nz = -tz / l, tx / l
            for x, d in pr: VV.append((x, r + nx * d, z + nz * d))
        for i in range(m - 1):
            for j in range(c): F.append((i*c + j, i*c + (j+1) % c, (i+1)*c + (j+1) % c, (i+1)*c + j))
        F += [tuple(range(c)), tuple((m-1)*c + j for j in range(c))[::-1]]; s = mesh(VV, F, 'bronze', BR); bm = bmesh.new(); bm.from_mesh(s.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); bm.to_mesh(s.data); bm.free(); sharp(s, 45); O.append(K(s))
        O.append(prism([(1.50, 39.80), (1.78, 40.30), (2.24, 40.72), (2.76, 40.90), (2.60, 41.24), (1.50, 41.24)][::-1], w * .62, 'bronze', BRD, .01, rot=(0, 0, pi / 2)))        # web behind the strap
        if mid():
            for sd in (-1, 1): O.append(move(lathe([(0, .03), (.05, .025), (.06, 0)], 10, 'bronze', BR), (sd * w / 2, 3.0, 40.68), (0, sd * pi / 2, 0)))
            O += [move(p, (0, 2.42, 40.60), (-1.95, 0, 0)) for p in palmette(.62, .72, 7, thick=.10, curl=-.10)]      # leaf curled under the scroll
            O += [move(p, (0, 1.70, 39.95), (-.42, 0, 0)) for p in palmette(1.0, 1.0, 9, thick=.12, curl=.14)]
        return [move(o, rot=(0, 0, -pi / 4)) for o in O]
    P += four(corner)
    def side(k):
        O = [move(lionhead(.84, 'bronze', BR, 2600) if mid() else sphere(.3, segs=8, mat='bronze', tint=BR), (0, 2.02, 41.50), (-.16, 0, 0))]
        if not mid(): return O
        for s in (-1, 1):
            O += [move(p, (s * .78, 1.96, 40.98), (-.12, 0, s * -.12)) for p in palmette(.46, .60, 7, thick=.08, curl=.06)]
            O.append(tube([V((s * x, math.sqrt(max(.1, (bell(z) + .10) ** 2 - x * x)) + .02, z)) for i, (x, z) in enumerate(spline2([(1.25, 40.42), (1.0, 40.72), (.72, 40.92), (.42, 40.96)], 4) + [(.32 + a, 40.80 + b) for a, b in spiral((0, 0), .16, 1.4, 1.1, 1, 14, .25)])], lambda t: .075 - .03 * t, 6, 'bronze', BR, squash=(1, 1.5), up=(0, 0, 1)))
        pt, H = CF.putto(.16 if near() else .06)
        for p in pt: CF.dress(p, 'bronze', BR); move(p, scale=.80); move(p, (0, 1.84, 39.74), (-.13, 0, 0)); O.append(p)
        a0 = pi / 4                                             # half swags to either corner line, meeting the neighbour's
        for s in (-1, 1):
            pts = []
            for i in range(9): t = i / 8; a = s * (.17 + (a0 - .17) * t); z = 40.52 - .42 * math.sin(pi / 2 * t) ** 1.2; r = bell(z) + .22 + .12 * math.sin(pi * t); pts.append((-math.sin(a) * r, math.cos(a) * r, z))
            O += garland(pts, lambda t: .10 + .085 * t)
        return O
    return P + four(side)
def gallery():
    P = []; e = -.16
    def side(k):
        O = []; c = 2.02 + e; D = 2.62 + e; dip = .74; r = .021 if near() else .02 if mid() else .028
        def on(x, z): u = x / c; return V((x, D - dip * (1 - u * u), 41.76 + z))
        top = lambda x: .80 + .24 * abs(x / c) ** 2.2 - .035 * math.cos(x / c * 3 * pi)
        n = 24 if mid() else 6; xs = [-c + 2 * c * i / n for i in range(n + 1)]; T = lambda f, rr: tube([on(x, f(x)) for x in xs], rr, 4, 'bronze', BR, squash=(1.5, .8), up=(0, 0, 1), lo=4)
        O += [T(top, r * 1.4), T(lambda x: .05, r * 1.2)]
        if not mid(): return O + [tube([on(x, .05), on(x, top(x))], r, 3, 'bronze', BR, lo=3) for x in xs]
        for s in (-1, 1): O.append(tube([on(s * c, 0), on(s * c, top(c) + .09)], r * 1.6, 4, 'bronze', BR))
        m = 3
        for i in range(m):
            cx = -c + 2 * c * (i + .5) / m; hw = c / m; hz = top(cx) - .02
            O.append(tube([on(cx, .05), on(cx, hz)], r, 4, 'bronze', BR)); O += [move(p, on(cx, .46)) for p in palmette(.16, .26, 5, thick=.02)]
            for s in (-1, 1):
                O.append(tube([on(cx + s * x, z) for x, z in spline2([(.04, .12), (hw * .42, .16), (hw * .62, .42), (hw * .55, .62)], 5) + [(hw * .40 + a, .62 + b) for a, b in spiral((0, 0), .095, 1.2, 0, 1, 12, .25)]], r, 4, 'bronze', BR, squash=(1, 1.3)))
                O.append(tube([on(cx + s * (hw * .74 + a), .27 + b) for a, b in spiral((0, 0), .13, 1.25, pi * .9, -1, 14, .25)], r, 4, 'bronze', BR))
                O.append(tube([on(cx + s * x, z) for x, z in spline2([(hw * .62, .40), (hw * .80, .52), (hw * .93, .74)], 4)], r, 4, 'bronze', BR))
            if i: x = -c + 2 * c * i / m; O.append(tube([on(x, .05), on(x, top(x) + .05)], r * 1.1, 4, 'bronze', BR)); O += [move(p, on(x, top(x) - .06)) for p in palmette(.13, .20, 5, thick=.02)]
        a, b = on(-c, 0), V((-(D + 0), c, 41.76))                  # cut corner, joined to the next side
        for z in (.05, top(c)): O.append(tube([a + V((0, 0, z)), b + V((0, 0, z))], r * 1.4, 4, 'bronze', BR))
        for s in (-1, 1):
            for z, q in ((.27, -1), (.74, 1)): m = a.lerp(b, .5 + s * .22); d = (b - a).normalized(); O.append(tube([m + d * (s * x) + V((0, 0, z + y)) for x, y in spiral((0, 0), .16 if q < 0 else .13, 1.3, q * pi / 2, q, 14, .25)], r, 4, 'bronze', BR))
        O.append(tube([a.lerp(b, .5) + V((0, 0, z)) for z in (.05, top(c) + .05)], r, 4, 'bronze', BR))
        return O
    rl = four(side)
    if near():
        for o in rl: o['keep'] = 2
    P += rl; P.append(lathe([(1.36, 41.76), (1.30, 41.95), (1.22, 42.4), (1.17, 43.0), (1.15, 43.72), (1.19, 43.80), (1.22, 43.84), (1.22, 43.90), (1.28, 43.96), (1.35, 44.06), (1.37, 44.14), (1.35, 44.20), (1.30, 44.24), (1.20, 44.30), (1.02, 44.50), (.80, 44.66), (.62, 44.73), (.58, 44.76), (.56, 44.80), (.56, 44.86), (.60, 44.98), (.63, 45.05), (.63, 45.10), (.40, 45.12)], 48, 'bronze', BR, lo=16))
    if mid():
        for row, (n, h, z, r, tl) in enumerate([(18, .32, 44.46, .98, 1.12), (22, .34, 44.25, 1.24, .85)]):
            for i in range(n):
                a = tau * (i + .5 * row) / n; l = mesh([(-.17, 0, h), (0, .03, h), (.17, 0, h), (-.17, -.0, h * .5), (0, .05, h * .5), (.17, 0, h * .5), (0, .045, 0), (-.10, .01, h * .14), (.10, .01, h * .14)], [(0, 1, 4, 3), (1, 2, 5, 4), (3, 4, 6, 7), (4, 5, 8, 6)], 'bronze', BR); P += rad([l], a, r + .02, z + .015, tl)
        for i in range(36 if near() else 0): P += rad([box(.045, .03, .20, (0, 0, 0), 'bronze', BR, 0)], tau * i / 36, .585, 44.84)
        d = [box(.72, .06, 1.62, (0, 0, 0), 'bronze', BRD, .02), box(.58, .03, 1.46, (0, .035, .06), 'bronze', BR, .015)]; P += rad(d, pi, 1.235, 41.78, .06)
    P.append(sphere(.60, (0, 0, 45.44), 48, 'gilt', GI)); return P

def names(name):
    """504 names in eight columns of 21 on each of the three smooth drums, alphabetical; letters are flat gilt strokes. The names are period surnames, not the real roll"""
    rnd = random.Random(30); ini = 'A B C E F G H J L M N P T V'.split(); al = sorted((NAMES * 4)[:504]); VQ = []; i = 0; parts = []
    order = [2, 1, 0]; mrg = []
    for d in order:
        z0, z1 = BANDS[d][1], BANDS[d + 1][0]; p = (z1 - z0) / 21.6
        for c in range(8):
            for r in range(21):
                s = rnd.choice(ini) + '. ' + al[i]; i += 1; q, w = strokes(s, .125, 3, .17, .09, serif=False, space=.26); a = tau * c / 8; z = z1 - p * (r + 1.05); R = shr(z) + .006; mx = tau * R / 8 * .86; k = min(1, mx / w)
                mrg += [[(-math.sin(a + (x * k - w * k / 2) / R) * R, math.cos(a + (x * k - w * k / 2) / R) * R, z + y) for x, y in f] for f in q]
    parts = [mesh([p for f in mrg for p in f], [tuple(range(4 * i, 4 * i + 4)) for i in range(len(mrg))], 'gilt', GI, smooth=False)]
    return finish(name, parts, ao=0, grime=0, low=0, var=0)
def rail_sector(name, gate=False):
    """one twentieth of the enclosure (18 degrees), centred on the front; repeat about Y"""
    IR = lin('#2b332c'); R = 14.92; A = tau / 20; n = 9 if near() else 4 if mid() else 2; angs = [A * (i / n - .5) for i in range(n + 1)]; P = []
    def arc(pr, mat, t, a0=0, a1=1):
        VV, F, U = [], [], []; m = len(pr); L = [0]
        for a, b in zip(pr, pr[1:]): L.append(L[-1] + math.dist(a, b))
        for i in range(n + 1):
            a = A * (a0 + (a1 - a0) * i / n - .5)
            for d, z in pr: VV.append((-math.sin(a) * (R + d), math.cos(a) * (R + d), z))
        for i in range(n):
            for j in range(m - 1): F.append((i*m + j + 1, i*m + j, (i+1)*m + j, (i+1)*m + j + 1)); u0, u1 = R * A * (a0 + (a1 - a0) * i / n), R * A * (a0 + (a1 - a0) * (i + 1) / n); U.append(((u0, L[j+1]), (u0, L[j]), (u1, L[j]), (u1, L[j+1])))
        return sharp(mesh(VV, F, mat, t, U), 40)
    wall = [(-.24, 0), (-.24, .10), (-.20, .12), (-.20, .52), (-.23, .55), (-.26, .62), (-.23, .70), (-.18, .74), (.18, .74), (.23, .70), (.26, .62), (.23, .55), (.20, .52), (.20, .12), (.24, .10), (.24, 0)]
    br = [(-.13, .74), (-.13, .84), (-.09, .87), (.09, .87), (.13, .84), (.13, .74)]; tr = [(-.045, 2.22), (-.075, 2.26), (-.095, 2.30), (-.095, 2.36), (.095, 2.36), (.095, 2.30), (.075, 2.26), (.045, 2.22), (-.045, 2.22)]
    ga = .16
    if gate: P += [arc(wall, 'marble', MR, 0, .5 - ga), arc(wall, 'marble', MR, .5 + ga, 1), arc(br, 'iron', IR, 0, .5 - ga), arc(br, 'iron', IR, .5 + ga, 1), arc([(-.26, 0), (-.26, .18), (.26, .18), (.26, 0)], 'marble', MR, .5 - ga, .5 + ga)]
    else: P += [arc(wall, 'marble', MR), arc(br, 'iron', IR)]
    P.append(arc(tr, 'iron', IR)); put = lambda parts, t: rad(parts, A * (t - .5), R, 0)
    def post():
        O = [box(.34, .30, .16, (0, 0, .74), 'iron', IR, .012), box(.26, .24, 1.36, (0, 0, .90), 'iron', IR, .008), box(.35, .32, .06, (0, 0, 2.30), 'iron', IR, .015), box(.31, .28, .05, (0, 0, 2.25), 'iron', IR, .012)]
        O += [lathe([(.10, 2.36), (.13, 2.38), (.12, 2.43), (.15, 2.45), (.175, 2.50), (.165, 2.57), (.11, 2.64), (.04, 2.69), (0, 2.73)], 16, 'iron', IR, smooth=2 if near() else None)]
        if mid(): O += [box(.15, .02, 1.08, (0, s * .121, 1.02), 'iron', IR, .008) for s in (-1, 1)]
        return O
    P += put(post(), 0)
    if gate: P += put(post(), .5 - ga - .035) + put(post(), .5 + ga + .035)
    bal = [(.075, .87), (.075, .92), (.055, .95), (.062, 1.0), (.043, 1.16), (.034, 1.27), (.05, 1.30), (.03, 1.33), (.052, 1.40), (.058, 1.46), (.036, 1.58), (.044, 1.60), (.034, 1.64), (.028, 2.10), (.038, 2.12), (.042, 2.18), (.05, 2.22)] if near() else [(.07, .87), (.045, 1.2), (.03, 1.3), (.055, 1.44), (.034, 1.62), (.028, 2.12), (.045, 2.22)] if mid() else [(.05, .87), (.03, 2.22)]
    N = 18
    for i in range(1, N):
        t = i / N
        if gate and abs(t - .5) < ga + .05: continue
        P += put([lathe(bal, 12, 'iron', IR, lo=8 if near() else 5 if mid() else 3)], t)
    M = 36 if mid() else 18                                                               # cresting
    for i in range(1, M):
        big = i % 2 == 0; h = .30 if big else .24; t = i / M
        if gate and (abs(abs(t - .5) - ga - .035) < .02): continue
        O = [lathe([(.026, 2.36), (.018, 2.40), (.026, 2.36 + h * .42), (.034, 2.36 + h * .46), (.020, 2.36 + h * .52), (0, 2.36 + h)], 6, 'iron', IR, lo=4)]
        if near(): 
            for s in (-1, 1): O.append(tube([(s * (.012 + x), 0, 2.40 + z) for x, z in [(0, 0), (.022, .0)] + [(.034 + a, .035 + b) for a, b in spiral((0, 0), .032, 1.1, -pi / 2, 1, 8, .3)]], .008, 4, 'iron', IR, squash=(1, 1.6), up=(0, 1, 0)))
        P += put(O, t)
    if gate:
        O = []; w = (ga + .035) * A * R - .135
        for s in (-1, 1):
            c = s * w / 2; O += [box(w - .02, .05, .62, (c, 0, .20), 'iron', IR, .008), box(w - .02, .05, .16, (c, 0, 2.06), 'iron', IR, .008)] + [box(.12, .05, 1.26, (c + e * (w / 2 - .07), 0, .81), 'iron', IR, .008) for e in (-1, 1)]
            if mid():
                O += [lathe([(.10, -.03), (.17, -.03), (.185, 0), (.17, .03), (.15, .035), (.13, .02), (0, .02)], 20, 'iron', IR, at=(c, 0, 1.44), rot=(-pi / 2, 0, 0)), move(lionhead(.26, 'iron', IR, 900), (c, .035, 1.44))]
                for zc, f in ((1.80, 1), (1.08, -1)): O += [move(p, (c, 0, zc + f * .02), (0, 0 if f > 0 else pi, 0)) for p in palmette(.20, .20, 5, thick=.03, mat='iron', tint=IR)] + [tube([(c + e * (.105 + a), 0, zc - f * .06 + f * b) for a, b in spiral((0, 0), .105, 1.5, pi / 2, 1, 26, .22)], .014, 6, 'iron', IR) for e in (-1, 1)]
                O += [move(sphere(.018, segs=6, mat='iron', tint=IR), (c + x, .027, z)) for x in np.linspace(-w * .4, w * .4, 4) for z in (.28, .42, .56, .70)]
        P += put(O, .5)
    return finish(name, P, ao=.35, grime=.4, rays=28, low=.4, nscale=2)
def column(name): 
    k = dict(ao=.6, grime=.42, rays=24, low=.0, nscale=.9, var=.05); P = []
    for f in (marble, pedestal, shaft, capital, gallery): P += J(f()); print('SAY', f.__name__, sum(tris(p) for p in P), round(time.time() - t0, 1))
    r = {1: .29, .5: .07, .25: .08}[lib.Q]; rk = {1: .8, .5: .3, .25: .5}[lib.Q]
    for p in P:
        if p.data.materials[0].name == 'bronze' and not p.get('keep'): decimate(p, r * (.6 if min(v.co.z for v in p.data.vertices) > 36 else .85)); p.data.polygons.foreach_set('use_smooth', [True] * len(p.data.polygons)); softuv(p.data); sharp(p, 115)
        elif p.data.materials[0].name == 'bronze' and p.get('keep') != 2: decimate(p, rk * (.75 if min(v.co.z for v in p.data.vertices) > 36 else 1)); p.data.polygons.foreach_set('use_smooth', [True] * len(p.data.polygons)); sharp(p, 40)
    for p in P:
        if tris(p) > 800: me = p.data; print('SAY part', me.materials[0].name, p.get('keep'), 'tris', tris(p), 'verts', len(me.vertices), 'sharp', sum(e.use_edge_sharp for e in me.edges), 'islands-ish', len(me.vertices) - len(me.edges) + len(me.polygons))
    o = finish(name, P, **k); print('SAY tris', tris(o))
    # verdigris where rain lies, soot below ledges
    a = o.data.color_attributes['Color'].data; no = [v.normal.z for v in o.data.vertices]; mi = [m.name for m in o.data.materials].index('bronze'); is_b = np.zeros(len(no), bool)
    for p in o.data.polygons:
        if p.material_index == mi: is_b[list(p.vertices)] = True
    for i, z in enumerate(no):
        if is_b[i]:
            f = max(0, z - .15) * .7 + .35 * max(0, fbm(o.data.vertices[i].co * 1.0, .9) - .5); c = a[i].color; a[i].color = (c[0] * (1 - .25 * f), c[1] * (1 + .30 * f), c[2] * (1 + .22 * f), c[3])
    return o
def clamp(o):
    """the exporter wraps colours above 1"""
    a = o.data.color_attributes['Color'].data; c = np.empty(len(a) * 4, 'f'); a.foreach_get('color', c); c = np.clip(c, 0, 1); a.foreach_set('color', np.round(c * 11) / 11)      # coarse steps pack far better
    return o
def target(o, t0, t1, t2):
    t = {1: t0, .5: t1, .25: t2}[lib.Q]
    if t and tris(o) > t: decimate(o, t / tris(o)); o.data.polygons.foreach_set('use_smooth', [True] * len(o.data.polygons)); softuv(o.data); sharp(o, 115)
    return o
def genie(name):
    o = CF.genie(name, {1: .13, .5: .06, .25: .014}[lib.Q]); top = max(v.co.z for v in o.data.vertices); print('SAY genie top', top); k = 4.33 / top
    o.data.transform(Matrix.Scale(k, 4)); o.location = (0, 0, 46.02); return target(o, 22000, 6000, 1600)
if __name__ == '__main__':
    arg = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []; w = [a for a in arg if a != 'q1']; qs = (1,) if 'q1' in arg else (1, .5, .25); reset(); out = []
    if not w or 'column' in w: out += lods('column', column, qs)
    if not w or 'names' in w: out += lods('column_names', names, qs[:1])
    if not w or 'genie' in w: out += lods('column_genie', genie, qs)
    if not w or 'railing' in w: out += lods('column_railing', rail_sector, qs) + lods('column_railing_gate', lambda n: rail_sector(n, True), qs)
    for o in out: clamp(o)
    export('artifacts/street/column_%s.glb' % ('all' if not w else '_'.join(w)), out)
