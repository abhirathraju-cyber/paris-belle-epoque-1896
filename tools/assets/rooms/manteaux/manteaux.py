"""Notre-Dame-des-Blancs-Manteaux, inside. Known (docs/SOURCES.md): nave of 1685 to 1690 without transepts, lengthened by a bay in 1863 (seven bays and one); round arches between Corinthian pilasters, reliefs over them, a barrel vault with windows cut into it, aisles, a round choir; organ of 1863 on a gallery with six Ionic columns, its porch of old carved wood; pulpit of 1749 with inlaid pictures, St Michael on its top; altar with the Virgin of 1831 under a glory. Sizes, windows and where the small things stand: inferred.
Blender frame: origin on the floor where the choir begins, +Y to the high altar, +X right, z up, metres. Borrows the tools of Saint-Paul (church.py), given this church's measures."""
import church as C, fit as F_
from church import *
C.A = A = 4.3; C.BAY_ = BAY_ = 4.6; C.NB = NB = 8; C.TOP = TOP = 10.6; C.DEEP = DEEP = 3.4; C.Y0 = Y0 = -NB * BAY_; L = NB * BAY_; C.YC = YC = Y0 / 2; C.CH_X = CH_X = 8.9; CEIL = 7.1; TH = .8; rr = random.Random(1685)
XS = [-L / 2 + BAY_ * (i + .5) for i in range(NB)]; YS = [YC + x for x in XS]; h_ = TOP - 2.2; half = [(-A, 0), (A, 0), (A, TOP)] + arc(0, TOP, A, 0, pi, 32)[1:]; W1 = (.66, .635, .575); OAK_ = '#4a2c18'; S2 = C.S2 = (.70, .67, .60); C.S1 = W1
def great():
    out = []; arches = [arched(x, 3.0, .002, 4.7, None, 20) for x in XS]
    for s in ('e', 'w'):
        sg = 1 if s == 'e' else -1; out += put(wall([(-L / 2, 0), (L / 2, 0), (L / 2, TOP), (-L / 2, TOP)], TH, arches, t=W1), s, YC)
        out += put(wall([(-L / 2, 0), (L / 2, 0), (L / 2, CEIL + .1), (-L / 2, CEIL + .1)], .6, [arched(x, 1.5, 3.1, 5.5, None, 12) for x in XS[:-1]], .7, .8, t=W1), s, YC, CH_X - A)
        W = CH_X - A - TH; X = sg * (A + TH + W / 2); out.append(cuts(box(W + .3, L, .2, (X, YC, CEIL), 'stone', W1, 0), .6, .6))
        for y in (.25, Y0 - .25): out.append(cuts(box(W + .1, .5, CEIL, (X, y, 0), 'stone', W1, 0), .5, .6))
        # a flat arch across the aisle at each pier
        for i in range(1, NB):
            P = [(-W / 2, CEIL), (-W / 2, 5.0)] + [(W / 2 * math.cos(t) * .94, 5.0 + 1.55 * math.sin(t)) for t in np.linspace(pi, 0, 15)] + [(W / 2, 5.0), (W / 2, CEIL)]; out.append(move(prism(P, .5, 'stone', S2, 0, (0, 0, 0)), (X, Y0 + BAY_ * i, 0)))
        out += put(wall([(-DEEP / 2, 0), (DEEP / 2, 0), (DEEP / 2, TOP), (-DEEP / 2, TOP)], .6, t=W1), s, DEEP / 2)
    out += barrel(YC, L, [arched(x, 2.0, .55, 1.9, None, 14) for x in XS]) + barrel(DEEP / 2, DEEP)
    out.append(move(turn(wall(half, .9, [arched(0, 2.2, .002, 3.6, .3, 10), arched(0, 2.8, 9.4, 12.0, None, 16)], t=W1), 180), (0, Y0, 0)))
    w = A * pi / 5
    for i in range(5): o = wall([(-w / 2, 0), (w / 2, 0), (w / 2, TOP), (-w / 2, TOP)], .8, [arched(0, 1.3, 4.6, 7.2, None, 12)] if i in (1, 3) else [], .3, .7, t=W1, hide=lambda P: min(p.x for p in P) > w / 2 - .002 or max(p.x for p in P) < -w / 2 + .002); lib._boxuv(o.data); bend(o, C.drum); out.append(move(turn(o, -72 + 36 * i), (0, DEEP, 0)))
    c = lathe([(A * math.cos(t), A * math.sin(t)) for t in np.linspace(0, pi / 2, 18)], 96, 'stone', W1, deg=180); c.data.flip_normals(); out.append(move(C.keep_y(c, 0), (0, DEEP, TOP)))
    def flat(x0, x1, y0, y1, z, t=FL): return cuts(box(x1 - x0, y1 - y0, .17, ((x0 + x1) / 2, (y0 + y1) / 2, z - .17), 'flag', t, 0), .8, 0)
    return out + [flat(s * (A + TH / 2) - TH / 2 - .02, s * (A + TH / 2) + TH / 2 + .02, y - 1.5, y + 1.5, .006) for s in (-1, 1) for y in YS] + [flat(-CH_X, CH_X, Y0 - 1, .02, 0), flat(-A, A, .0, DEEP + A + .2, .34, (.42, .38, .31)), flat(-A, A, -.35, .02, .17)]
def relief(seed, w=2.0, h=.95):
    """a carved panel over an arch: three or four figures in robes, low, under a plain frame. Nothing copied"""
    q = random.Random(seed); o = [box(w, .05, h, (0, -.025, 0), 'stone', (.60, .57, .50), 0), bar([(w / 2, 0), (w / 2, h), (-w / 2, h), (-w / 2, 0)], .09, .07, 'stone', S2, True)]; n = q.choice((3, 4, 4, 5))
    # figures in robes, pressed flat, turned to one another; between them an altar, a tree or a palm
    for i in range(n):
        x = (i + .5) / n * (w - .36) - (w - .36) / 2 + q.uniform(-.05, .05); k = q.choice((.74, .78, .82, .60)); g = C.statue(k, (.64, .61, .54)); g = g[:3] + g[5:]; paint(g[2], (.62, .59, .52)); av = (.8 if i < n / 2 else -.8) * q.uniform(.3, 1); lean = q.uniform(-.10, .10)
        for u in g: move(u, (0, 0, 0), (0, 0, av)); move(u, (0, 0, 0), None, (1, .45, 1)); move(u, (x, -.10, .05), (0, lean, 0))
        o += g
    for i in range(1, n):
        x = i / n * (w - .36) - (w - .36) / 2; t = q.choice('abt.')
        if t == 'a': o += [box(.16, .08, .24, (x, -.08, .05), 'stone', S2, .01), box(.20, .10, .03, (x, -.08, .29), 'stone', S2, .005)]
        if t == 'b': o += [tube([(x, -.05, .05), (x + .02, -.06, .45), (x - .02, -.05, .72)], [.018, .014, .010], 6, 'stone', S2)] + [sphere(q.uniform(.05, .08), (x + q.uniform(-.09, .09), -.05, q.uniform(.66, .84)), 8, 'stone', S2, (1.2, .5, .8)) for _ in range(5)]
    return o
def medal(k):
    return [move(lathe([(0, .02), (.34, .03), (.40, .07), (.46, .02), (.48, 0)], 28, 'stone', S2), (0, 0, 0), (pi / 2, 0, 0)), sphere(.12, (.02, -.09, .06), 12, 'stone', S2, (.85, .6, 1.2)), sphere(.20, (0, -.04, -.22), 12, 'stone', S2, (1.1, .4, .7))]
def ionic(h, r, x, y, mat='oakwork', t=OAK_):
    o = [lathe([(r * 1.5, 0), (r * 1.5, .10), (r * 1.25, .13), (r * 1.35, .20), (r * 1.08, .25), (r, .32), (r, h * .4), (r * .86, h - .30), (r * .98, h - .28), (r * .88, h - .25), (r * .9, h - .18)], 24, mat, t, at=(x, y, 0)), box(r * 2.7, r * 2.5, .07, (x, y, h - .07), mat, t, .01)]
    for sx in (-1, 1): o.append(move(lathe([(0, -r), (r * .50, -r), (r * .42, 0), (r * .50, r), (0, r)], 16, mat, t), (x + sx * r * .98, y, h - .17), (pi / 2, 0, 0)))
    return o
def carved():
    out = []
    for s in ('e', 'w'):
        sg = 1 if s == 'e' else -1
        for i in range(NB + 1): out += put(C.pil(h_, .72), s, Y0 + BAY_ * i + (.42 if i == 0 else -.42 if i == NB else 0))
        for i, y in enumerate(YS):
            a = [(1.5, .02), (1.5, 4.7)] + arc(0, 4.7, 1.5, 0, pi, 22)[1:-1] + [(-1.5, 4.7), (-1.5, .02)]; out += put([bar(a, .22, .07)] + [block(q * 1.63, 4.48, .40, .22, .13, t=S2) for q in (-1, 1)] + console(0, 6.12, .30, .52, .22), s, y)
            out += put([move(o, (0, 0, 6.80)) for o in relief(i * 7 + (sg > 0) * 3)], s, y) if i else []
            if i < NB - 1: out += put([bar([(.75, 3.1), (.75, 5.5)] + arc(0, 5.5, .75, 0, pi, 14)[1:-1] + [(-.75, 5.5), (-.75, 3.1)], .14, .05), block(0, 2.92, 1.9, .18, .14, t=S2)], s, y, CH_X - A)
            # the backs of the piers, towards the aisle: a plain band, a medal
        for i in range(1, NB):
            y = Y0 + BAY_ * i; out += put([move(o, (0, 0, 3.7)) for o in medal(i)] + [cuts(block(0, 0, .62, 4.9, .10, t=S2), 0, .7), block(0, 4.9, .78, .16, .17, t=S2)], s, y, CH_X - A)
        out += put(C.pil(h_, .60), s, DEEP - .35)
        # frames round the windows in the vault
        for y in YS:
            P = [(1.0, .55), (1.0, 1.9)] + arc(0, 1.9, 1.0, 0, pi, 16)[1:-1] + [(-1.0, 1.9), (-1.0, .55)]; o = bar(P, .18, .06); o.data.transform(Matrix.Translation((0, 0, 0)))
            def f(v): t = v.z / A; r = A + v.y; return Vector((r * math.cos(t), -v.x, TOP + r * math.sin(t)))
            bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.subdivide_edges(bm, edges=[e for e in bm.edges if e.calc_length() > .4], cuts=3); bm.to_mesh(o.data); bm.free(); bend(o, f); o = move(o, (0, 0, 0), (0, 0, 0 if sg > 0 else pi)); out.append(move(o, (0, y, 0)))
    for q in (-54, -18, 18, 54): t = math.radians(q); out += [move(turn(o, q), (A * math.sin(t), DEEP + A * math.cos(t), 0)) for o in C.pil(h_, .56)]
    c = [(A, Y0), (A, DEEP)] + [(A * math.cos(t), DEEP + A * math.sin(t)) for t in np.linspace(0, pi, 41)[1:-1]] + [(-A, DEEP), (-A, Y0)]; z = h_
    o = moulding([(-p, z + q) for p, q in C.ENT], c, 'stone', S2, False); o.data.flip_normals(); bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.subdivide_edges(bm, edges=[e for e in bm.edges if e.calc_length() > 1.2], cuts=30); bm.to_mesh(o.data); bm.free(); out.append(sharp(o, 35))
    for a, b in zip(c, c[1:]):
        a, b = Vector((*a, 0)), Vector((*b, 0)); l = (b - a).length; d = (b - a) / l; n = Vector((-d.y, d.x, 0)); k = max(1, int(l / .34))
        for i in range(k): p = a + d * ((i + .5) * l / k) + n * .40; out.append(box(.16, .20, .16, (p.x, p.y, z + 1.55), 'stone', S2, .006, rot=(0, 0, math.atan2(d.y, d.x))))
    out += C.ribs([Y0 + .48] + [Y0 + BAY_ * i for i in range(1, NB)] + [-.2, DEEP - .2])
    return out
def organ_():
    """the gallery of 1863 on six columns, a carved porch under it, the case in five towers"""
    z = 4.9; y = Y0; T = '#74492a'; DK2 = '#54321b'; out = [box(2 * A, 3.0, .28, (0, y + 1.5, z), 'oakwork', DK2, .01), moulding([(0, z - .16), (.10, z - .06), (.10, z + .28), (.18, z + .36), (.18, z + .46), (0, z + .5)], [(A, y + 3.0), (-A, y + 3.0)], 'oakwork', T, False)]
    for x in (-3.85, -2.75, -1.65, 1.65, 2.75, 3.85): out += ionic(z, .17, x, y + 2.75)
    for i in range(7): x = -A + .65 + (2 * A - 1.3) * i / 6; out += [box(1.05, .06, .80, (x, y + 3.02, z + .5), 'oakwork', T, .01), move(bar([(.40, .10), (.40, .70), (-.40, .70), (-.40, .10)], .06, .04, 'oakwork', '#6b4424', True), (x, y + 3.05, z + .5), (0, 0, pi))] + [move(q, (0, 0, 0)) for q in [sphere(.12, (x, y + 3.08, z + .90), 10, 'oakwork', '#6b4424', (1.4, .4, 1))]]
    out.append(cuts(box(2 * A, .18, .10, (0, y + 3.0, z + 1.30), 'oakwork', T, .02), .5, 0))
    out += [cuts(box(5.9, 1.0, 1.5, (0, y + 1.3, z + .28), 'oakwork', T, .01), .4, .4)]
    for x, w, h in ((-2.6, .62, 4.0), (0, .80, 3.3), (2.6, .62, 4.0)):      # towers, half round
        out += [lathe([(w * .56, 0), (w * .62, .1), (w * .62, .2), (w * .56, .3)], 20, 'oakwork', T, at=(x, y + 1.75, z + 1.75)), lathe([(w * .56, 0), (w * .70, .14), (w * .70, .30), (w * .5, .42), (w * .2, .62), (0, .8)], 20, 'oakwork', T, at=(x, y + 1.75, z + 2.0 + h))]
        for k in range(7): a = pi * (k + .5) / 7; out.append(pipe(x + w * .5 * math.cos(a), y + 1.75 + w * .5 * math.sin(a), z + 2.05, h - .12, .062 if w < .7 else .085))
    out += [cuts(box(5.7, .10, 2.7, (0, y + 1.32, z + 1.75), 'oakwork', DK2, .01), .4, .4)] + [box(.13, .62, 3.35, (x, y + 1.6, z + 1.75), 'oakwork', T, .02) for x in (-2.24, -.66, .66, 2.24)]
    for x in (-1.45, 1.45):        # flat fields between the towers: a curved top with carving hung under it
        out += [prism([(x - .72, z + 4.95), (x - .72, z + 4.35)] + [(x + .72 * u, z + 4.35 + .30 * (1 - u * u)) for u in np.linspace(-1, 1, 13)][1:-1] + [(x + .72, z + 4.35), (x + .72, z + 4.95)], .16, 'oakwork', T, .0, (0, y + 1.86, 0)), sphere(.20, (x, y + 1.98, z + 5.02), 12, 'oakwork', T, (2.4, .5, .8))]
        out += [box(1.55, .5, .22, (x, y + 1.55, z + 1.78), 'oakwork', T, .02), box(1.55, .5, .24, (x, y + 1.55, z + 4.86), 'oakwork', T, .03)]
        for k in range(11): out.append(pipe(x - .70 + k * .14, y + 1.72, z + 2.0, 2.55 - .06 * abs(k - 5) * 3, .055))
    # inner porch, padded doors, panels of the old abbey's wood
    out += [cuts(box(3.0, .12, 3.4, (0, Y0 + 1.55, 0), 'oakwork', T, .01), .4, .5)] + [cuts(box(.12, 1.5, 3.4, (s * 1.46, Y0 + .8, 0), 'oakwork', T, .01), 0, .5) for s in (-1, 1)] + [box(3.3, 1.75, .16, (0, Y0 + .85, 3.4), 'oakwork', T, .03)] + [box(.86, .06, 2.3, (s * .45, Y0 + 1.64, .02), 'velvet', '#3f1410', .02) for s in (-1, 1)] + [move(bar([(.90, .02), (.90, 2.36), (-.90, 2.36), (-.90, .02)][::-1], .12, .06, 'oakwork', '#6b4424'), (0, Y0 + 1.62, 0), (0, 0, pi))] + [sphere(.16, (s * .55, Y0 + 1.64, 2.85), 12, 'oakwork', '#6b4424', (1.9, .35, .9)) for s in (-1, 1)]
    return out
def pulpit_():
    """1749: dark wood, on its panels small pictures inlaid in pale wood, pewter and ivory; the archangel over the sounding board"""
    o = pulpit(); q = random.Random(1749); top = max((x.matrix_world @ Vector(c)).z for x in lib._flat(o) for c in x.bound_box); y = np.mean([(x.matrix_world @ Vector(c)).y for x in lib._flat(o) for c in x.bound_box]); a = C.statue(.95, (.40, .26, .13))
    for u in a: u.data.materials.clear(); u.data.materials.append(material('oakwork'))
    return o + [move(u, (0, float(y) - .1, top - .10)) for u in a[:2]]
def marble_(l): paint(l[2], (.62, .59, .52)); return l      # her veil of the same stone
def furnish():
    out = []; z = .34; yb = DEEP + A - .15; LINE = lambda x, y, z=0: stick(x, y, z, .34)
    hi = altar(2.8, (.66, .64, .59)) + [box(3.9, 2.3, .17, (0, -1.15, 0), 'flag', FL, .01)]
    for o in hi[:-1]: move(o, (0, 0, .17))
    # the Virgin of 1831 on her globe, clouds and gilt rays about her
    hi += [box(1.0, .7, 1.1, (0, -.36, 1.5), 'marblework', (.55, .5, .44), .02), sphere(.42, (0, -.40, 2.85), 20, 'ivory', (.55, .53, .47))] + [move(o, (0, -.40, 3.18)) for o in marble_(C.statue(1.75, (.66, .63, .56)))]
    g = [tube([(math.sin(a) * .5, -.12, 5.6 + math.cos(a) * .5), (math.sin(a) * r, -.14, 5.6 + math.cos(a) * r)], [.045, .006], 5, 'brass', GOLD) for i, a in enumerate(np.linspace(0, tau, 40, False)) for r in [(1.15, 1.7, 1.35, 1.9)[i % 4]]]
    q = random.Random(3); g += [sphere(q.uniform(.12, .24), (math.sin(a) * q.uniform(.62, 1.0), -.18, 5.6 + math.cos(a) * q.uniform(.55, .9)), 10, 'ivory', (.62, .59, .52), (1.3, .6, .8)) for a in np.linspace(0, tau, 18, False)] + [move(prism([(-.34, -.20), (.34, -.20), (0, .40)], .05, 'brass', GOLD, .01), (0, -.16, 5.55))]
    out += [move(o, (0, yb, z)) for o in hi + g]
    for x in (-1.2, -.82, -.44, .44, .82, 1.2): out += LINE(x, yb - .16, z + .17 + 1.39)
    for s in (-1, 1): out += [move(o, (s * 2.45, .0, .17)) for o in C.balusters(3.0, 0)]
    # stalls down both sides of the choir
    for s in ('e', 'w'): out += put([cuts(box(2.7, .06, 2.1, (0, -.03, .34), 'oakwork', OAK_, .01), .5, .4), box(2.7, .5, .08, (0, -.32, .78), 'oakwork', OAK_, .01), box(2.7, .30, .16, (0, -.18, 2.40), 'oakwork', OAK_, .03)] + [box(.06, .58, .62, (-1.35 + .54 * i, -.30, .34), 'oakwork', OAK_, .02) for i in range(6)] + [cuts(box(2.5, .05, .82, (0, -1.15, .34), 'oakwork', OAK_, .01), .5, .4), box(2.5, .34, .05, (0, -1.08, 1.15), 'oakwork', OAK_, .01)], s, DEEP / 2)
    # altars at the ends of the aisles, each with a figure and candles before it
    for sg, k in ((1, 0), (-1, 1)):
        X = sg * (CH_X + A + TH) / 2; out += [move(o, (X, -.02, 0)) for o in altar(1.9, (.42, .30, .25)) + [move(q_, (0, -.28, 1.91)) for q_ in C.statue(1.5)] + [bar([(.75, 1.7), (.75, 3.9)] + arc(0, 3.9, .75, 0, pi, 14)[1:-1] + [(-.75, 3.9), (-.75, 1.7)], .16, .10, 'marblework', (.50, .45, .38))]]
        for q_ in (-.6, .6): out += LINE(X + q_, -.17, 1.40); out += stand(X + q_ * 2.0, -1.9, 0, 1.15, 5)
    # aisles: confessionals, old dark pictures, benches; a font in the first bay on the left
    for i, y in enumerate(YS[:-1]):
        for s in ('e', 'w'):
            off = CH_X - A - .01; k = (i * 2 + (s == 'w')) % 5
            if k == 1: out += put(C.confessional(), s, y, off)
            elif k in (0, 3): out += put([move(o, (0, 0, .95)) for o in C.painting(1.5, 1.8, 60 + i + 9 * (s == 'e'))], s, y, off)
            elif k == 2: out += put([move(o, (0, -.45, 0)) for o in bench(-1.1, 1.1, 0, pi)], s, y, off)
    X = -(CH_X + A + TH) / 2; out += [lathe([(.40, 0), (.40, .12), (.20, .2), (.14, .6), (.22, .76), (.48, .92), (.52, 1.04), (.44, 1.04), (0, 1.0)], 28, 'marblework', (.34, .16, .12), at=(X, YS[0], 0)), lathe([(.47, 1.04), (.42, 1.2), (.20, 1.42), (.04, 1.5), (0, 1.62)], 24, 'brass', (.30, .20, .08), at=(X, YS[0], 0))]
    # pulpit in the middle on the left; rows of straw chairs
    py = Y0 + BAY_ * 5; out += [move(turn(o, 270), (-A + .2, py, 0)) for o in pulpit_()]
    y = Y0 + 7.2
    while y < -1.4:
        for s in (-1, 1):
            for i in range(5):
                x = s * (.95 + i * .56)
                if abs(y - py) < 1.4 and x < -2.3: continue
                if rr.random() < .93: out += C.seat(x + rr.uniform(-.03, .03), y + rr.uniform(-.05, .05), rr.uniform(-.09, .09))
        y += .92
    for s, d in ((1, 90), (-1, 270)): out += [move(turn(o, d), (s * (A - .02), Y0 + 3.6, 0)) for o in [lathe([(.05, .95), (.24, 1.02), (.30, 1.12), (.24, 1.12), (0, 1.08)], 24, 'marblework', (.28, .12, .10), at=(0, -.22, 0)), box(.16, .22, .3, (0, -.10, .72), 'marblework', (.28, .12, .10), .03)]]
    out += stand(-2.9, -.9, 0, 1.2, 5) + stand(2.9, -.9, 0, 1.2, 5) + [move(o, (3.55, Y0 + 4.6, 0)) for o in stove(0, 0, pi * 1.5)[:4]]
    # three glass and brass lights on chains down the nave, the lamp of the sanctuary
    F_.A = A; F_.DR1 = TOP - A * .05 - .5
    for y in (YS[2], YS[5]):
        n0 = len(things.FLAMES); o = F_.big_lustre(4.2); out += [move(q_, (0, y, 0)) for q_ in o]
        for j in range(n0, len(things.FLAMES)): f = things.FLAMES[j]; things.FLAMES[j] = (f[0], f[1] + y, *f[2:])
    y = 1.0; out += [tube([(0, y, 4.2), (0, y, TOP + A - .05)], .008, 5, 'iron', IRON), lathe([(0, 3.3), (.05, 3.34), (.16, 3.55), (.17, 3.72), (.12, 3.8), (.13, 3.84)], 20, 'brass', BR, at=(0, y, 0))] + [tube([(.13 * math.cos(q_), y + .13 * math.sin(q_), 3.83), (0, y, 4.25)], .005, 4, 'brass', BR) for q_ in (0, 2.1, 4.2)]; things.FLAMES.append((0, y, 3.87, 1)); return out
def lunette(net):
    """a pane, or its bars, in the slope of the vault"""
    t = 1.74 / A; r = A + (.62 if not net else .56); out = []; o = [box(2.7, 3.3, .02, (0, 0, 0), 'pane', (1, 1, 1), 0)] if not net else [box(.03, 2.4, .03, (-1 + 2 * (i + 1) / 5, 0, 0), 'iron', (.03, .03, .03), 0) for i in range(4)] + [box(2.0, .03, .03, (0, -1.2 + 2.4 * (i + 1) / 6, 0), 'iron', (.03, .03, .03), 0) for i in range(5)]
    for q in o: q = move(q, (0, 0, 0), (0, 0, pi / 2)); q = move(q, (0, 0, 0), (0, pi / 2 - t, 0)); out.append(move(q, (r * math.cos(t), 0, TOP + r * math.sin(t))))
    return out
SIDE = lambda l, s, y: [move(q if s == 'e' else move(q, (0, 0, 0), (0, 0, pi)), (0, y, 0)) for q in l]
def glass():
    g = {}; pane = lambda w, h, z: box(w, .02, h, (0, .55, z), 'pane', (1, 1, 1), 0)
    for s in ('e', 'w'):
        for y in YS[:-1]: g.setdefault('low_' + s, []).extend(put(pane(1.5, 3.2, 3.1), s, y, CH_X - A - .1))
        for y in YS: g.setdefault('clere_' + s, []).extend(SIDE(lunette(False), s, y))
    g['west'] = [move(turn(pane(2.8, 4.1, 9.4), 180), (0, Y0, 0))]; g['apse'] = [move(turn(pane(1.4, 3.3, 4.6), d), (A * math.sin(math.radians(d)), DEEP + A * math.cos(math.radians(d)), 0)) for d in (-36, 36)]; return g
def leading():
    out = []; T = (.03, .03, .03)
    def net(w, h, z, nx, nz): return [box(.025, .03, h, (-w / 2 + w * (i + 1) / (nx + 1), .52, z), 'iron', T, 0) for i in range(nx)] + [box(w, .03, .025, (0, .52, z + h * (i + 1) / (nz + 1)), 'iron', T, 0) for i in range(nz)]
    for s in ('e', 'w'):
        for y in YS[:-1]: out += put(net(1.5, 3.2, 3.1, 3, 7), s, y, CH_X - A - .1)
        for y in YS: out += SIDE(lunette(True), s, y)
    out += [move(turn(o, 180), (0, Y0, 0)) for o in net(2.8, 4.1, 9.4, 5, 8)]
    for d in (-36, 36): a = math.radians(d); out += [move(turn(o, d), (A * math.sin(a), DEEP + A * math.cos(a), 0)) for o in net(1.3, 3.3, 4.6, 3, 7)]
    return out
VIEWS = {'organ': ((0, Y0 + 11, 5.0), (0, Y0, 6.5), 52), 'nave': ((0, Y0 + 3.2, 1.65), (0, 0, 4.6), 80), 'mid': ((1.2, -14, 1.65), (-1.2, 4, 4.4), 75), 'back': ((0, -6, 1.7), (0, Y0, 5.0), 78), 'aisle': ((6.9, Y0 + 2.0, 1.65), (6.4, 0, 2.6), 78), 'altar': ((0, -2.5, 1.7), (0, 7, 3.6), 75), 'pulpit': ((1.8, -11.5, 1.65), (-4.3, -13.8, 2.8), 70), 'up': ((0, -20, 1.6), (0, -12, 12), 95)}
GRID = (-9.0, Y0 - 1, 19, int(L + DEEP + A + 3)); STEP_Y = 0; SUNNY = ('_e',)
