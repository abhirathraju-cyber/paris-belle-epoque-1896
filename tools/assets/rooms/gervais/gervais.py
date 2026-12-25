"""Saint-Gervais-Saint-Protais, inside. Known (docs/SOURCES.md): late Gothic, begun 1494; nave and choir of four bays each, transepts that do not stand out, two storeys only (great pointed arches, tall windows with tracery), rib vaults, a star over the crossing; a passage round the choir with chapels, at its end the Lady chapel of 1517 with a hanging crown of stone, 2.5 m across; painted glass of the 16th century; the Couperins' organ on its gallery over the door; carved stalls. Sizes, tracery, three choir bays instead of four, where the small things stand: inferred.
Blender frame: origin on the floor in the middle of the crossing, +Y to the high altar, +X right, z up, metres. Borrows the tools of Saint-Paul (church.py)."""
import church as C, fit as F_
from church import *
A = 4.9; TH = 1.1; BAY_ = 6.0; NB = 4; TR = 3.6; CB = 3; Y0 = -TR - NB * BAY_; Y1 = TR + CB * BAY_; AI = A + TH; AO = AI + 4.0; CH_X = AO + 2.8; CEIL = 8.0; SPR = 12.6; H = 6.3; CROWN = SPR + H
C.A = F_.A = A; C.BAY_ = BAY_; C.NB = NB; C.Y0 = Y0; C.CH_X = CH_X; W1 = (.55, .515, .445); S2 = C.S2 = (.60, .56, .48); C.S1 = W1; OAK_ = '#4a2c18'; rr = random.Random(1494); LC = Y1 + AO + .7
NAVE = [Y0 + BAY_ * (i + .5) for i in range(NB)]; CHOIR = [TR + BAY_ * (i + .5) for i in range(CB)]; YS = NAVE + CHOIR
c_ = .5
def p_(t): t = min(1, abs(t)); return math.sqrt(max(0, (1 + c_) ** 2 - (t + c_) ** 2)) / math.sqrt(1 + 2 * c_)
def ogive(cx, w, z0, spring, n=9, k=1.):
    """a pointed opening, from the bottom left round to the right and over"""
    h = w / 2; m = math.acos(c_ / (1 + c_)); R_ = [(-c_ + (1 + c_) * math.cos(a), (1 + c_) * math.sin(a)) for a in np.linspace(0, m, n)]; return [(cx - h, z0), (cx + h, z0)] + [(cx + h * x, spring + h * z * k) for x, z in R_] + [(cx - h * x, spring + h * z * k) for x, z in R_[::-1][1:]]
def head(cx, w, spring, n=9): return ogive(cx, w, 0, spring, n)[2:]
def gvault(cx, cy, a, b, spr, h, stars=False, r=.10, wallribs=True):
    """a rib vault over 2a x 2b: four pointed cells that meet in the diagonals; the ribs apart"""
    n = 12; V = []; fz = lambda u, v: spr + h * max(p_(u), p_(v))
    for j in range(2 * n + 1):
        for i in range(2 * n + 1): u, v = i / n - 1, j / n - 1; V.append((cx + a * u, cy + b * v, fz(u, v)))
    k = 2 * n + 1; FC = []
    for j in range(2 * n):
        for i in range(2 * n):
            q = [j * k + i, j * k + i + 1, (j + 1) * k + i + 1, (j + 1) * k + i]; same = (i < n) == (j < n)
            FC += [(q[0], q[2], q[1]), (q[0], q[3], q[2])] if same else [(q[0], q[3], q[1]), (q[1], q[3], q[2])]
    o = mesh(V, FC, 'stone', W1); lib._boxuv(o.data); o = sharp(o, 24); R_ = []; L = lambda f, m=18: [f(t) for t in np.linspace(-1, 1, m)]; rib = lambda P, q=r: R_.append(tube(P, q, 6, 'stone', S2, squash=(1, 1.5) if False else None))
    for s in (1, -1): rib(L(lambda t: (cx + a * t, cy + b * t * s, fz(t, t) - r * .4)))
    if wallribs:
        for s in (-1, 1): rib(L(lambda t: (cx + a * s * .985, cy + b * t, fz(1, t) - r * .3)), r * .8)
    R_.append(lathe([(0, -.34), (.10, -.30), (.20, -.16), (.30, -.08), (.30, 0), (0, .02)], 16, 'stone', S2, at=(cx, cy, spr + h)))
    if stars:      # liernes and tiercerons: a star
        for s in (-1, 1): rib(L(lambda t: (cx + a * .5 * (t + 1) * s, cy, fz((t + 1) / 2, 0) - r * .4), 10), r * .8); rib(L(lambda t: (cx, cy + b * .5 * (t + 1) * s, fz(0, (t + 1) / 2) - r * .4), 10), r * .8)
        for sx in (-1, 1):
            for sy in (-1, 1): rib(L(lambda t: (cx + a * sx * (1 - .5 * (t + 1)), cy + b * sy * (1 - .25 * (t + 1)), fz(1 - .5 * (t + 1), 1 - .25 * (t + 1)) - r * .4), 12), r * .7); rib(L(lambda t: (cx + a * sx * (1 - .25 * (t + 1)), cy + b * sy * (1 - .5 * (t + 1)), fz(1 - .25 * (t + 1), 1 - .5 * (t + 1)) - r * .4), 12), r * .7)
    return o, R_
def cross(y, a, spr, h, r, cx=0): return tube([(cx + a * t, y, spr + h * p_(t) - r * .4) for t in np.linspace(-1, 1, 25)], r, 8, 'stone', S2)
RIBS = []; bent = lambda R_: (lambda p: Vector(((R_ + p.y) * math.sin(p.x / R_), (R_ + p.y) * math.cos(p.x / R_), p.z)))
def facets(R_, th, z1, hole, z0=0, sx=.35):
    w = R_ * pi / 5; out = []
    for i in range(5):
        o = wall([(-w / 2, z0), (w / 2, z0), (w / 2, z1), (-w / 2, z1)], th, hole(i), sx, .7, t=W1, hide=lambda P: min(p.x for p in P) > w / 2 - .002 or max(p.x for p in P) < -w / 2 + .002); lib._boxuv(o.data); bend(o, bent(R_)); out.append(move(turn(o, -72 + 36 * i), (0, Y1, 0)))
    return out
def great():
    out = []
    def side(yc, n, xs):
        L = n * BAY_
        for s in ('e', 'w'):
            holes = [ogive(x, 3.9, .002, 4.1) for x in xs] + [ogive(x, 3.5, 9.7, 13.2) for x in xs]; out.extend(put(wall([(-L / 2, 0), (L / 2, 0), (L / 2, CROWN), (-L / 2, CROWN)], TH, holes, t=W1), s, yc))
            out.extend(put(wall([(-L / 2, 0), (L / 2, 0), (L / 2, CEIL + .1), (-L / 2, CEIL + .1)], .6, [ogive(x, 2.5, 3.0, 5.0) for x in xs], .7, .8, t=W1), s, yc, CH_X - A))
    X4 = [-L_ + BAY_ * (i + .5) for L_, n in ((NB * BAY_ / 2, NB),) for i in range(n)]; X3 = [-CB * BAY_ / 2 + BAY_ * (i + .5) for i in range(CB)]
    side((Y0 - TR) / 2, NB, X4); side((Y1 + TR) / 2, CB, X3)
    # transepts: walls towards the aisles with an arch, a great window at each end
    wd = CH_X - A
    for sg in (-1, 1):
        xc = sg * (A + CH_X) / 2; al = -wd / 2 + TH + 2.0
        for y, d in ((TR, 0), (-TR, 180)):
            m = al * sg * (1 if d == 0 else -1); o = wall([(-wd / 2, 0), (wd / 2, 0), (wd / 2, CROWN), (-wd / 2, CROWN)], .8, [ogive(m, 3.0, .002, 4.6)], t=W1); out.append(move(turn(o, d), (xc, y, 0)))
        out += put(wall([(-TR, 0), (TR, 0), (TR, CROWN), (-TR, CROWN)], .8, [ogive(0, 4.6, 6.2, 12.6)], t=W1), 'e' if sg > 0 else 'w', 0, wd)
        o, r = gvault(xc, 0, wd / 2, TR, SPR, H, r=.12); out.append(o); RIBS.extend(r)
    o, r = gvault(0, 0, A, TR, SPR, H, True, .13); out.append(o); RIBS.extend(r)
    for y in YS: o, r = gvault(0, y, A, BAY_ / 2, SPR, H, y > 0, .11); out.append(o); RIBS.extend(r)
    # aisles and chapels: low rib vaults, a cross wall between two chapels
    for sg in (-1, 1):
        for y in YS:
            for x, a in ((sg * (AI + 2.0), 2.0), (sg * (AO + 1.4), 1.4)): o, r = gvault(x, y, a, BAY_ / 2, 4.5, 3.3, r=.07); out.append(o); RIBS.extend(r)
        for y in sorted({y + q * BAY_ / 2 for y in YS for q in (-1, 1)}):
            if abs(abs(y) - TR) > .1: out.append(cuts(box(2.8, .55, CEIL, (sg * (AO + 1.4), y, 0), 'stone', W1, 0), .5, .6)); RIBS.append(cross(y, 2.0, 4.5, 3.3, .13, sg * (AI + 2.0)))
        out.append(cuts(box(wd, .4, CEIL, (sg * (A + CH_X) / 2, Y0 - .2, 0), 'stone', W1, 0), .6, .6)); out.append(cuts(box(CH_X - AO + .1, .5, CEIL, (sg * (CH_X + AO) / 2, Y1 + .1, 0), 'stone', W1, 0), .6, .6))
    out.append(move(turn(wall([(-A, 0), (A, 0), (A, CROWN), (-A, CROWN)], .9, [ogive(0, 2.4, .002, 2.6), ogive(0, 5.2, 9.2, 12.9)], t=W1), 180), (0, Y0, 0)))
    # the round end: five arches on piers, five windows, a vault in five lobes; the passage round it, the way into the Lady chapel
    out.extend(facets(A, TH, CROWN, lambda i: [ogive(0, 1.75, .002, 5.6), ogive(0, 1.7, 9.7, 13.6)], sx=.25)); out.extend(facets(AO, .7, CEIL + .1, lambda i: [ogive(0, 3.4, .002, 3.9)] if i == 2 else [ogive(0, 2.4, 3.0, 5.0)]))
    # both vaults in lobes: the creases run through corners of the net, so that they stay sharp
    def lobes(r0, r1, m, f, flip):
        n = 100; V = []
        for i in range(n + 1):
            a = pi * i / n; loc = (i % 20) / 10 - 1
            for j in range(m + 1): r = r0 + (r1 - r0) * j / m; V.append((r * math.cos(a), Y1 + r * math.sin(a), f(loc, j / m)))
        F = []
        for i in range(n):
            for j in range(m):
                q = [i * (m + 1) + j, (i + 1) * (m + 1) + j, (i + 1) * (m + 1) + j + 1, i * (m + 1) + j + 1]; F += [(q[0], q[1], q[2]), (q[0], q[2], q[3])] if flip((i % 20) >= 10, j / m >= .5) else [(q[0], q[1], q[3]), (q[1], q[2], q[3])]
        o = mesh(V, F, 'stone', W1); lib._boxuv(o.data); o = sharp(o, 24)
        if sum(p.normal.z for p in o.data.polygons) > 0: o.data.flip_normals()
        out.append(o)
    lobes(0, A, 10, lambda l, t: SPR + H * max(p_(t), p_(l)), lambda right, _: right); lobes(AI, AO, 20, lambda l, t: 4.5 + 3.3 * max(p_(2 * t - 1), p_(l)), lambda right, outer: right == outer)
    for i in range(6): a = pi * i / 5; RIBS.append(tube([(A * r * math.cos(a), Y1 + A * r * math.sin(a), SPR + H * p_(r) - .05) for r in np.linspace(0, 1, 16)], .11, 6, 'stone', S2)); RIBS.append(tube([((AI + 2 + 2 * t) * math.cos(a), Y1 + (AI + 2 + 2 * t) * math.sin(a), 4.5 + 3.3 * p_(t) - .04) for t in np.linspace(-1, 1, 19)], .10, 6, 'stone', S2))
    # Lady chapel
    for s, x in ((90, 2.8), (-90, -2.8)): out.append(move(turn(wall([(-3, 0), (3, 0), (3, CEIL + 1), (-3, CEIL + 1)], .5, [ogive(q, 1.7, 2.6, 5.2) for q in (-1.4, 1.4)], t=W1), s), (x, LC + 3, 0)))
    out.append(move(wall([(-2.8, 0), (2.8, 0), (2.8, CEIL + 1), (-2.8, CEIL + 1)], .5, [ogive(0, 2.6, 3.4, 5.4)], t=W1), (0, LC + 6, 0))); o, r = gvault(0, LC + 3, 2.8, 3.0, 5.6, 3.1, True, .08); out.append(o); RIBS.extend(r)
    out.append(move(turn(wall([(-2.8, 0), (2.8, 0), (2.8, CEIL + 1), (-2.8, CEIL + 1)], .3, [ogive(0, 3.4, .002, 3.9)], t=W1), 180), (0, LC, 0)))
    def flat(x0, x1, y0, y1, z, t=FL): return cuts(box(x1 - x0, y1 - y0, .17, ((x0 + x1) / 2, (y0 + y1) / 2, z - .17), 'flag', t, 0), .8, 0)
    ch = prism([(A - .02, Y1)] + [((A - .02) * math.cos(t), Y1 + (A - .02) * math.sin(t)) for t in np.linspace(0, pi, 30)[1:-1]] + [(-A + .02, Y1)], .17, 'flag', (.40, .37, .31), 0, (0, 0, 0)); ch = move(ch, (0, 0, 0), (-pi / 2, 0, 0)); z_ = max(v.co.z for v in ch.data.vertices); ch = move(move(ch, (0, 0, 0), None, (1, -1, 1)) if max(v.co.y for v in ch.data.vertices) < 1 else ch, (0, 0, .34 - z_)); bm = bmesh.new(); bm.from_mesh(ch.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(ch.data); bm.free(); out.append(ch)
    return out + [flat(-CH_X, CH_X, Y0 - 1, Y1 + .02, .006), flat(-AO - .8, AO + .8, Y1, LC + 6.2, .004), flat(-A, A, TR + .9, Y1, .34, (.40, .37, .31)), flat(-A, A, TR + .55, TR + .92, .17)]
def tracery(w, z0, spring, lights, d=.12, t=S2):
    """mullions, pointed heads of the lights, flame shapes in the top"""
    h = w / 2; out = []; lw = w / lights; top = spring + h * math.sqrt(1 + 2 * c_); m = .10; b = lambda P, q=m, cl=False: out.append(bar(P, q, d, 'stone', t, cl, [(0, 0), (0, .6), (.3, 1), (.7, 1), (1, .6), (1, 0)]))
    for i in range(1, lights): x = -h + lw * i; b([(x + m / 2, z0), (x + m / 2, spring - .1)][::-1] if False else [(x - m / 2, z0), (x - m / 2, spring - .1)])
    for i in range(lights): b([(x, z) for x, z in head(-h + lw * (i + .5), lw - .04, spring - .55 if lights > 2 else spring - .35, 6)], .09)
    def flame(cx, cz, s, a):
        P = [(0, -1), (.42, -.45), (.46, .1), (.12, .55), (.05, 1), (-.22, .6), (-.48, .1), (-.40, -.45)]; ca, sa = math.cos(a), math.sin(a); return [(cx + s * (x * ca - z * sa), cz + s * (x * sa + z * ca)) for x, z in P]
    k = h * .42
    for sx in (-1, 1): b(flame(sx * h * .38, spring + h * .32, k, -sx * .55), .08, True)
    b(flame(0, spring + h * .92, k * .72, 0), .08, True); return out
def frame(w, z0, spring, d=.14, q=.24):
    P = ogive(0, w, z0, spring, 10); P = P[1:] + P[:1]; return [bar(P, q, d, 'stone', S2, False, [(0, 0), (0, .3), (.2, .35), (.35, 1), (.6, 1), (.75, .5), (1, .4), (1, 0)])]
def shafts(z1, w=1.5):
    """a pier's front towards the nave: slim shafts that run from the floor into the ribs"""
    o = [block(0, 0, w + .2, .55, .30, t=S2, b=.03), block(0, .55, w + .05, .18, .22, t=S2, b=.05)]
    for x, r in ((0, .15), (-.27, .09), (.27, .09), (-.50, .07), (.50, .07)): o.append(lathe([(r * 1.5, .73), (r * 1.6, .85), (r * 1.1, 1.0), (r, 1.15)] + [(r, z) for z in np.linspace(1.8, z1, 14)], 12, 'stone', S2, at=(x, -r * .7, 0)))
    return o
def organ_():
    """a gallery of stone on a flat arch over the door; on it the old brown case in five towers, and a small one before it at the player's back"""
    z = 6.2; y = Y0; T = '#5e3a20'; D2 = '#472a17'; out = [cuts(box(2 * A, 4.2, .4, (0, y + 2.1, z), 'stone', S2, .02), .5, .5)]; P = [(-A, z), (-A, 4.0)] + [(A * math.cos(t), 4.0 + 1.75 * math.sin(t)) for t in np.linspace(pi, 0, 25)[1:-1]] + [(A, 4.0), (A, z)]; out.append(cuts(prism(P, .5, 'stone', S2, .01, (0, y + 3.95, 0)), .5, 0))
    for i in range(14): out.append(lathe([(.09, 0), (.09, .08), (.05, .14), (.10, .36), (.05, .66), (.08, .74), (.08, .82)], 10, 'stone', S2, at=(-A + .35 + (2 * A - .7) * i / 13, y + 4.05, z + .4)))
    out.append(box(2 * A, .30, .14, (0, y + 4.05, z + 1.22), 'stone', S2, .03)); z += .4; b = y + 1.5
    out += [cuts(box(7.4, 1.2, 2.3, (0, b, z), 'oakwork', T, .01), .4, .4), cuts(box(7.2, .10, 4.4, (0, b - .1, z + 2.3), 'oakwork', D2, .01), .4, .4)]
    for i in range(9): x = -3.2 + .8 * i; out.append(move(bar([(.32, .2), (.32, 1.9), (-.32, 1.9), (-.32, .2)], .07, .05, 'oakwork', '#6b4424', True), (x, b + .60, z), (0, 0, pi)))
    def tower(x, w, h, y_, z_, n=7, f=.075):
        o = [lathe([(0, -.55), (w * .15, -.5), (w * .35, -.25), (w * .56, 0), (w * .62, .1), (w * .62, .22), (w * .56, .3)], 20, 'oakwork', T, at=(x, y_, z_)), lathe([(w * .54, 0), (w * .70, .16), (w * .72, .34), (w * .5, .44), (w * .30, .62), (w * .34, .80), (w * .1, 1.1), (0, 1.35)], 20, 'oakwork', T, at=(x, y_, z_ + .28 + h))]
        return o + [pipe(x + w * .5 * math.cos(a), y_ + w * .5 * math.sin(a), z_ + .28, h - .06, f) for a in [pi * (k + .5) / n for k in range(n)]]
    for x, w, h in ((-3.2, .95, 4.4), (0, 1.15, 3.4), (3.2, .95, 4.4)): out += tower(x, w, h, b + .55, z + 2.3)
    for x in (-1.65, 1.65):
        out += [box(1.9, .5, .22, (x, b + .3, z + 2.3), 'oakwork', T, .02)] + [box(.14, .6, 3.6, (x + q, b + .32, z + 2.3), 'oakwork', T, .02) for q in (-.96, .96)] + [prism([(x - .96, z + 6.0), (x - .96, z + 5.2)] + [(x + .96 * u, z + 5.2 + .34 * (1 - u * u)) for u in np.linspace(-1, 1, 13)][1:-1] + [(x + .96, z + 5.2), (x + .96, z + 6.0)], .18, 'oakwork', T, 0, (0, b + .5, 0)), sphere(.26, (x, b + .55, z + 6.05), 12, 'oakwork', '#6b4424', (2.6, .5, .8))] + [pipe(x - .84 + k * .14, b + .42, z + 2.5, 2.9 - abs(k - 6) * .16, .058) for k in range(13)]
    yb = y + 4.15; out += [cuts(box(2.9, .7, .9, (0, yb, z + .1), 'oakwork', T, .01), .4, .4)]
    for x, w, h in ((-1.15, .55, 1.75), (0, .42, 1.2), (1.15, .55, 1.75)): out += tower(x, w, h, yb + .28, z + .95, 5, .05)
    for x in (-.58, .58): out += [pipe(x - .27 + k * .09, yb + .24, z + 1.0, 1.25 - abs(k - 3) * .10, .038) for k in range(7)] + [box(.72, .4, .16, (x, yb + .15, z + 2.45), 'oakwork', T, .02)]
    out += [cuts(box(3.2, .12, 3.4, (0, Y0 + 1.55, 0), 'oakwork', T, .01), .4, .5)] + [cuts(box(.12, 1.5, 3.4, (s * 1.56, Y0 + .8, 0), 'oakwork', T, .01), 0, .5) for s in (-1, 1)] + [box(3.5, 1.75, .16, (0, Y0 + .85, 3.4), 'oakwork', T, .03)] + [box(.86, .06, 2.3, (s * .45, Y0 + 1.64, .02), 'velvet', '#2c1a10', .02) for s in (-1, 1)] + [move(bar([(.90, .02), (.90, 2.36), (-.90, 2.36), (-.90, .02)][::-1], .12, .06, 'oakwork', '#6b4424'), (0, Y0 + 1.62, 0), (0, 0, pi))]
    return out
def carved():
    great_done = RIBS; out = list(great_done)
    piers = sorted({round(y + q * BAY_ / 2, 3) for y in YS for q in (-1, 1)})
    for s in ('e', 'w'):
        for y in piers:
            k = .30 if abs(y - Y0) < .1 else -.30 if abs(y - Y1) < .1 else (-.45 if y < 0 else .45) if abs(abs(y) - TR) < .1 else 0; out += put(shafts(SPR + .3), s, y + k)
            if abs(y - Y0) > .1: out.append(cross(y, A, SPR, H, .17))
            # shafts at the corners between two chapels
            if abs(abs(y) - TR) > .1 and Y0 + 1 < y < Y1 - 1: X = (1 if s == 'e' else -1) * (AO - .02); out += [lathe([(.17, 0), (.17, .4), (.10, .5), (.09, 4.6)], 10, 'stone', S2, at=(X, y + q, 0)) for q in (-.2, .2)]
        for y in YS:
            out += put(frame(3.9, .02, 4.1, .16, .30) + frame(3.5, 9.7, 13.2, .12, .20) + [move(o, (0, .5, 0)) for o in tracery(3.5, 9.7, 13.2, 4)] + [block(0, 8.7, BAY_ - .8, .16, .20, t=S2), block(0, 9.5, 3.9, .14, .18, t=S2)], s, y)
            out += put([move(o, (0, .28, 0)) for o in tracery(2.5, 3.0, 5.0, 3, .10)] + frame(2.5, 3.0, 5.0, .10, .16) + [block(0, 2.86, 2.9, .14, .16, t=S2)], s, y, CH_X - A)
        out += put([move(o, (0, .4, 0)) for o in tracery(4.6, 6.2, 12.6, 4)] + frame(4.6, 6.2, 12.6), s, 0, CH_X - A)
    out += [move(turn(o, 180), (0, Y0, 0)) for o in [move(o, (0, .45, 0)) for o in tracery(5.2, 9.2, 12.9, 4)] + frame(5.2, 9.2, 12.9)]
    for i in range(5):
        q = -72 + 36 * i; a = math.radians(q); at = (A * math.sin(a) * .985, Y1 + A * math.cos(a) * .985, 0); out += [move(turn(o, q), at) for o in frame(1.75, .02, 5.6, .14, .22) + [move(o, (0, .55, 0)) for o in tracery(1.7, 9.7, 13.6, 2)] + [block(0, 9.5, 2.2, .14, .16, t=S2)]]
        if i != 2: out += [move(turn(o, q), ((AO - .02) * math.sin(a), Y1 + (AO - .02) * math.cos(a), 0)) for o in [move(o, (0, .3, 0)) for o in tracery(2.4, 3.0, 5.0, 3, .10)]]
    for q in (-90, -54, -18, 18, 54, 90): a = math.radians(q); out += [move(turn(o, q), (A * math.sin(a), Y1 + A * math.cos(a), 0)) for o in [lathe([(.24, 0), (.24, .5), (.13, .7)] + [(.12, z) for z in np.linspace(1.4, SPR + .2, 14)], 12, 'stone', S2, at=(0, -.06, 0))]]
    # Lady chapel: tracery, and the crown of stone that hangs from its vault
    y = LC + 3
    for s, x in ((90, 2.8), (-90, -2.8)): out += [move(turn(move(o, (q, .22, 0)), s), (x, y, 0)) for q in (-1.4, 1.4) for o in tracery(1.7, 2.6, 5.2, 2, .09)]
    out += [move(o, (0, LC + 6.25, 0)) for o in tracery(2.6, 3.4, 5.4, 3, .1)]; z = 6.35; K = 1.25
    out.append(move(lathe([(K - .10, -.12), (K, -.10), (K + .03, 0), (K, .12), (K - .08, .14), (K - .10, -.12)], 48, 'stone', S2), (0, y, z)))
    for i in range(12):
        a = tau * i / 12; c, s = math.cos(a), math.sin(a); out += [tube(spline([(c * K, y + s * K, z), (c * K * .72, y + s * K * .72, z + .55), (c * .42, y + s * .42, z + 1.0), (c * .12, y + s * .12, 8.55)], 5), .045, 6, 'stone', S2), lathe([(0, -.34), (.03, -.30), (.07, -.2), (.04, -.12), (.05, 0)], 8, 'stone', S2, at=(c * K, y + s * K, z - .08))]
        b = a + tau / 24; P = [(math.cos(a + (b - a) * 2 * u) * K, y + math.sin(a + (b - a) * 2 * u) * K, z - .10 - .20 * math.sin(pi * u)) for u in np.linspace(0, 1, 9)]; out.append(tube(P, .028, 6, 'stone', S2))
    out.append(lathe([(0, -.75), (.05, -.70), (.12, -.52), (.08, -.40), (.20, -.22), (.24, 0), (.10, .12), (.08, 1.6)], 16, 'stone', S2, at=(0, y, z + .35))); return out
def saint(h, t): o = C.statue(h, t); paint(o[2], tuple(q * .93 for q in t)); return o[:3] + o[5:]
def furnish():
    out = []; z = .34; ya = Y1 + 1.6; G2 = (.50, .36, .13)
    hi = altar(2.9, (.60, .57, .50)) + [box(4.2, 2.6, .17, (0, -1.2, 0), 'flag', FL, .01)]
    for o in hi[:-1]: move(o, (0, 0, .17))
    out += [move(o, (0, ya, z)) for o in hi]; zz = z + .17 + 1.39
    # six tall gilt candlesticks and a cross; the two patrons in painted oak on either side
    for x in (-1.45, -1.0, -.55, .55, 1.0, 1.45): out += [lathe([(.13, 0), (.13, .04), (.05, .12), (.07, .2), (.03, .28), (.045, .55), (.025, .62), (.03, .95), (.07, 1.0), (.02, 1.02)], 12, 'brass', G2, at=(x, ya - .16, zz))] + candle(x, ya - .16, zz + 1.02, .42, .016)
    out += [lathe([(.18, 0), (.18, .05), (.06, .16), (.09, .28), (.03, .4), (.03, 1.0)], 12, 'brass', G2, at=(0, ya - .14, zz)), box(.06, .05, 1.0, (0, ya - .14, zz + .9), 'brass', G2, .01), box(.62, .05, .06, (0, ya - .14, zz + 1.5), 'brass', G2, .01)]
    for sg in (-1, 1): X = sg * 3.05; out += [cuts(box(.7, .7, 1.25, (X, ya + .2, z), 'stone', S2, .03), .4, .4)] + [move(o, (X, ya + .2, z + 1.25)) for o in saint(1.9, (.42, .27, .15))]
    for s in (-1, 1): out += [move(o, (s * 2.75, TR + .85, .17)) for o in C.balusters(3.6, 0)]
    # the stalls: two rows down both sides of the first two bays, high backs, the seats turned up
    for s in ('e', 'w'):
        L = 2 * BAY_ - 1.0; n = 16; y = TR + BAY_ + .3; T = '#5a371e'
        p = [cuts(box(L, .07, 2.5, (0, -.1, .34 + .25), 'oakwork', OAK_, .01), .5, .4), box(L, .70, .12, (0, -.42, 3.05), 'oakwork', T, .03), cuts(box(L, 1.1, .25, (0, -.60, .34), 'oakwork', OAK_, .01), .5, 0), cuts(box(L, .06, .85, (0, -1.65, .34), 'oakwork', T, .01), .5, .4), box(L, .36, .05, (0, -1.60, 1.19), 'oakwork', T, .01)]
        for i in range(n + 1): x = -L / 2 + .03 + (L - .06) * i / n; p += [box(.06, .62, .95, (x, -.42, .59), 'oakwork', T, .02), sphere(.06, (x, -.72, 1.56), 8, 'oakwork', T, (.8, 1, 1.1)), lathe([(.05, 0), (.05, .05), (.028, .1), (.028, 1.35), (.05, 1.45)], 8, 'oakwork', T, at=(x, -.70, 1.6))]
        for i in range(n): x = -L / 2 + L * (i + .5) / n; up = rr.random() < .75; p += [move(box(L / n - .10, .40, .045, (0, 0, 0), 'oakwork', T, .01), (x, -.18 if up else -.38, 1.02 if up else .80), (1.45 if up else 0, 0, 0))] + ([sphere(.085, (x, -.26, 1.0), 8, 'oakwork', OAK_, (1.3, .7, .9))] if up else []) + [bar([(x + .24, .95), (x + .24, 2.2)] + arc(x, 2.2, .24, 0, pi, 8)[1:-1] + [(x - .24, 2.2), (x - .24, .95)], .04, .13, 'oakwork', T)]
        out += put([move(o, (0, -.52, 0)) for o in p], s, y)
        # iron screens in the third bay and round the end
        out += put([tube([(-1.95 + .13 * i, .3, .02), (-1.95 + .13 * i, .3, 2.3 + .12 * (i % 2))], .011, 4, 'iron', IRON) for i in range(31)] + [box(3.95, .05, .05, (0, .3, q), 'iron', IRON, 0) for q in (.15, 1.2, 2.1)], s, CHOIR[2])
    for q in (-72, -36, 36, 72, 0): a = math.radians(q); out += [move(turn(o, q), ((A + .5) * math.sin(a), Y1 + (A + .5) * math.cos(a), 0)) for o in [tube([(-.90 + .120 * i, 0, .02), (-.90 + .120 * i, 0, 2.3 + .12 * (i % 2))], .011, 4, 'iron', IRON) for i in range(16)] + [box(1.84, .05, .05, (0, 0, u), 'iron', IRON, 0) for u in (.15, 1.2, 2.1)]]
    # chapels: altars with a saint, confessionals, dark pictures; on the right in the choir's third bay the chancellor's tomb
    LINE = lambda x, y, z: stick(x, y, z, .30)
    for i, y in enumerate(YS):
        for s in ('e', 'w'):
            sg = 1 if s == 'e' else -1; k = (i + (0 if sg > 0 else 2)) % 3; off = CH_X - A - .01
            if i == 6 and sg > 0:
                out += put([box(2.6, 1.1, .75, (0, -.6, 0), 'marblework', (.05, .05, .055), .03), box(2.8, 1.25, .12, (0, -.62, .75), 'marblework', (.10, .10, .11), .03)] + [move(o, (-.2, -.6, 1.15), (0, -1.25, 0)) for o in saint(1.6, (.60, .58, .53))] + [move(o, (q, -.5, .1)) for q in (-1.75, 1.75) for o in saint(1.45, (.60, .58, .53))], s, y, off); continue
            if k == 0: out += put(altar(1.6), s, y, off) + put([move(o, (0, -.28, 1.91)) for o in saint(1.0 if i % 2 else 1.1, rr.choice([(.60, .57, .50), (.40, .26, .14)]))], s, y, off); [out.extend(LINE(sg * (CH_X - .17), y + q, 1.40)) for q in (-.5, .5)]; [out.extend(stand(sg * (CH_X - 1.75), y + q, 0, 1.15, 5)) for q in (-1.15, 1.15)]
            elif k == 1: out += put(C.confessional(), s, y, off)
            else: out += put([move(o, (0, 0, .62)) for o in C.painting(2.0, 2.0, 90 + i + 7 * (sg > 0))] + [move(o, (0, -.55, 0)) for o in bench(-1.1, 1.1, 0, pi)], s, y, off)
    # transepts: a great dark canvas over each arch towards the choir, a moulding under it; on the other side plain
    for sg in (-1, 1):
        xc = sg * (A + 1.6 + (CH_X - A) / 2 * .5); out += [move(o, (xc, TR - .02, 0)) for o in [move(q, (0, 0, 8.7)) for q in C.painting(3.4, 4.4, 300 + sg)] + [block(0, 8.2, 4.4, .16, .20, t=S2)]]
    # Lady chapel: altar, the Virgin, many candles in her month
    ye = LC + 5.98; out += [move(o, (0, ye, 0)) for o in altar(2.0, (.42, .30, .25)) + [move(q, (0, -.28, 1.91)) for q in C.statue(1.55)]]
    for x in (-.8, -.5, .5, .8): out += LINE(x, ye - .17, 1.40)
    for x in (-1.9, 1.9): out += stand(x, LC + 3.9, 0, 1.15, 5) + stand(x * .93, LC + 4.6, 0, 1.35, 5)
    # pulpit on the third pier on the left, rows of straw chairs, stoves, stands
    py = Y0 + BAY_ * 3; out += [move(turn(o, 270), (-A + .22, py, 0)) for o in pulpit()]; y = Y0 + 7.6
    while y < -TR + .4:
        for s in (-1, 1):
            for i in range(6):
                x = s * (1.0 + i * .56)
                if abs(y - py) < 1.4 and x < -2.6: continue
                if rr.random() < .93: out += C.seat(x + rr.uniform(-.03, .03), y + rr.uniform(-.05, .05), rr.uniform(-.09, .09))
        y += .92
    for s, d in ((1, 90), (-1, 270)): out += [move(turn(o, d), (s * (A - .10), Y0 + 6.0, 0)) for o in [lathe([(.05, .95), (.24, 1.02), (.30, 1.12), (.24, 1.12), (0, 1.08)], 24, 'marblework', (.30, .29, .26), at=(0, -.30, 0)), box(.16, .3, .3, (0, -.14, .72), 'stone', S2, .03)]]
    out += stand(-3.6, 1.6, 0, 1.2, 5) + stand(3.6, 1.6, 0, 1.2, 5) + [move(o, (3.9, Y0 + 4.9, 0)) for o in stove(0, 0, pi * 1.5)[:4]]
    F_.DR1 = CROWN - A * 1.05 - .5
    for y in (NAVE[1], NAVE[3]):
        n0 = len(things.FLAMES); o = F_.big_lustre(5.0); out += [move(q, (0, y, 0)) for q in o]
        for j in range(n0, len(things.FLAMES)): f = things.FLAMES[j]; things.FLAMES[j] = (f[0], f[1] + y, *f[2:])
    y = CHOIR[2]; out += [tube([(0, y, 4.2), (0, y, CROWN - .2)], .008, 5, 'iron', IRON), lathe([(0, 3.3), (.05, 3.34), (.16, 3.55), (.17, 3.72), (.12, 3.8), (.13, 3.84)], 20, 'brass', BR, at=(0, y, 0))] + [tube([(.13 * math.cos(q), y + .13 * math.sin(q), 3.83), (0, y, 4.25)], .005, 4, 'brass', BR) for q in (0, 2.1, 4.2)]; things.FLAMES.append((0, y, 3.87, 1)); return out
def glass():
    g = {}; count = [0]
    def pane(w, h, z, d=.75, light=.875):
        """coordinates count the lights: a picture of 4 by 2 panels lies over them (glass.py); each window begins elsewhere in it"""
        o = box(w, .02, h, (0, d, z), 'pane', (1, 1, 1), 0); u = (o.data.uv_layers.active or o.data.uv_layers.new(name='UVMap')).data; count[0] += 1; k = count[0] * 1
        for l in o.data.loops: v = o.data.vertices[l.vertex_index].co; u[l.index].uv = ((v.x / light + (k * 3) % 4) / 4 + 4, (v.z - z) / light / 4 + (k % 2) * .5)
        return o
    for s in ('e', 'w'):
        for y in YS: g.setdefault('high_' + s, []).extend(put(pane(3.6, 7.0, 9.6), s, y)); g.setdefault('low_' + s, []).extend(put(pane(2.6, 4.6, 2.95, .45, .8334), s, y, CH_X - A))
        g['trans_' + s] = put(pane(4.7, 10.2, 6.1, .6, 1.15), s, 0, CH_X - A)
    g['west'] = [move(turn(pane(5.3, 7.7, 9.1, .65, 1.3), 180), (0, Y0, 0))]; at = lambda q, r: (r * math.sin(math.radians(q)), Y1 + r * math.cos(math.radians(q)), 0)
    g['apse'] = [move(turn(pane(2.2, 6.2, 9.6, .8, .85), q), at(q, A)) for q in (-72, -36, 0, 36, 72)]; g['round'] = [move(turn(pane(2.6, 4.6, 2.95, .55, .8334), q), at(q, AO)) for q in (-72, -36, 36, 72)]
    g['lady'] = [move(turn(pane(5.0, 4.6, 2.5, .36, .85), s), (x, LC + 3, 0)) for s, x in ((90, 2.8), (-90, -2.8))] + [move(pane(2.8, 4.2, 3.3, .36, .8667), (0, LC + 6, 0))]; return g
def leading():
    """iron bars across the lights"""
    out = []; T = (.03, .03, .03); net = lambda w, h, z, d, nz: [box(w, .03, .03, (0, d, z + h * (i + 1) / (nz + 1)), 'iron', T, 0) for i in range(nz)]
    for s in ('e', 'w'):
        for y in YS: out += put(net(3.5, 6.0, 9.6, .70, 6), s, y) + put(net(2.5, 3.8, 3.0, .40, 4), s, y, CH_X - A)
        out += put(net(4.6, 9, 6.2, .55, 9), s, 0, CH_X - A)
    return out + [move(turn(o, 180), (0, Y0, 0)) for o in net(5.2, 7, 9.2, .6, 7)]
VIEWS = {'rwin': ((-4.2, Y1 + 5.6, 1.65), (-6.2, Y1 + 8.6, 4.6), 80), 'stall2': ((-1.0, TR + 6, 1.8), (-4.6, TR + 9.5, 2.2), 75), 'nave': ((0, Y0 + 5.2, 1.65), (0, 4, 6.4), 85), 'cross': ((1.2, -9, 1.65), (-.8, 12, 6.5), 80), 'back': ((0, -2, 1.7), (0, Y0, 7.0), 80), 'aisle': ((8.1, Y0 + 2.0, 1.65), (7.8, 0, 3.0), 80), 'altar': ((0, TR + .2, 1.8), (0, Y1, 4.4), 80), 'round': ((-8.0, Y1 - 2, 1.65), (-3, Y1 + 9, 3.2), 80), 'lady': ((0, LC - 2.4, 1.65), (0, LC + 5, 4.0), 80), 'up': ((0, -9, 1.6), (0, 1, 19), 95), 'stalls': ((1.6, TR + 2.0, 1.95), (-4.4, TR + 7, 1.6), 75)}
GRID = (-13.0, Y0 - 1, 27, int(LC + 6 - Y0) + 3); STEP_Y = TR + .9; SUNNY = ('_e',)
