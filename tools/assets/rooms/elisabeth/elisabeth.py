"""Sainte-Élisabeth, inside. Known (docs/SOURCES.md): nave of four bays of 1646 with aisles, plain and classical; round choir and the passage round it added under the Restoration (Godde); four round columns in the choir; a painting in its half dome (Alaux); high altar of the 19th century with a bronze relief; round the passage carved oak panels of the 17th century from Arras, put here about 1845; organ of 1853 over the door; font of 1654; glass from Sèvres in the aisles. The Doric order in the nave, sizes and where the small things stand: inferred.
Blender frame: origin on the floor where the choir begins, +Y to the high altar, +X right, z up, metres. Borrows the tools of Saint-Paul and of the Blancs-Manteaux."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../manteaux'))
import manteaux as M, church as C, fit as F_
from church import *
A = 4.7; BAY_ = 5.0; NB = 4; TOP = 9.4; DEEP = 1.6; TH = .85; Y0 = -NB * BAY_ - 3.2; CEIL = 6.8; CH_X = 9.2; AO = 9.2; h_ = TOP - 1.55
for m_ in (C, F_, M): m_.A = A; m_.BAY_ = BAY_; m_.NB = NB; m_.TOP = TOP; m_.DEEP = DEEP; m_.Y0 = Y0; m_.CH_X = CH_X
W1 = (.60, .565, .49); S2 = C.S2 = M.S2 = (.65, .615, .54); C.S1 = M.W1 = W1; OAK_ = '#5a3820'; rr = random.Random(1646); YS = [-BAY_ * (NB - i - .5) for i in range(NB)]; L = NB * BAY_; YC = -L / 2; XS = [y - YC for y in YS]; half = [(-A, 0), (A, 0), (A, TOP)] + arc(0, TOP, A, 0, pi, 32)[1:]
bent = lambda R_: (lambda p: Vector(((R_ + p.y) * math.sin(p.x / R_), (R_ + p.y) * math.cos(p.x / R_), p.z)))
COLS = [-54, -18, 18, 54]
def down(o, up=False):
    """a face of a vault looks into the room"""
    if (sum(p.normal.z for p in o.data.polygons) > 0) != up: o.data.flip_normals()
    return o
def great():
    out = []
    for s in ('e', 'w'):
        sg = 1 if s == 'e' else -1; out += put(wall([(-L / 2, 0), (L / 2, 0), (L / 2, TOP), (-L / 2, TOP)], TH, [arched(x, 3.0, .002, 4.0, None, 20) for x in XS], t=W1), s, YC)
        out += put(wall([(-1.6, 0), (1.6, 0), (1.6, TOP), (-1.6, TOP)], TH, t=W1), s, Y0 + 1.6)
        out += put(wall([(-DEEP / 2, 6.2), (DEEP / 2, 6.2), (DEEP / 2, TOP), (-DEEP / 2, TOP)], .7, t=W1), s, DEEP / 2)
        L2 = L + DEEP; out += put(wall([(-L2 / 2, 0), (L2 / 2, 0), (L2 / 2, CEIL + .1), (-L2 / 2, CEIL + .1)], .6, [arched(y - (DEEP - L) / 2, 1.8, 2.6, 4.0, None, 12) for y in YS], .7, .8, t=W1), s, (DEEP - L) / 2, CH_X - A)
        W = CH_X - A - TH; X = sg * (A + TH + W / 2); P = [(W / 2 * math.cos(t), 5.0 + 1.7 * math.sin(t)) for t in np.linspace(0, pi, 21)]; P[0], P[-1] = (W / 2 + .12, 4.96), (-W / 2 - .12, 4.96); up = lambda y, x, z: max(z, 6.2) if y > .01 and x * sg < W * .28 else z; YV = sorted([*np.linspace(-L - .1, 0, 22), .02, DEEP / 2, DEEP + .1]); K_ = len(YV)      # barrel over the aisle
        o = mesh([(X + x, y, up(y, x, z)) for y in YV for x, z in P], [(j * 21 + i, j * 21 + i + 1, j * 21 + i + 22, j * 21 + i + 21) for j in range(K_ - 1) for i in range(20)], 'stone', W1); lib._boxuv(o.data)
        out.append(sharp(down(o), 30)); out.append(cuts(box(W + .1, .5, CEIL, (X, -L - .25, 0), 'stone', W1, 0), .5, .6))
    out += barrel(YC, L, [arched(x, 1.9, .55, 1.8, None, 14) for x in XS]) + barrel(Y0 + 1.6, 3.2) + barrel(DEEP / 2, DEEP)
    out.append(move(turn(wall(half, .9, [arched(0, 2.1, .002, 3.5, .3, 10), arched(0, 2.6, 8.9, 11.0, None, 16)], t=W1), 180), (0, Y0, 0)))
    # the choir stands open on columns; over them a plain drum, a half dome with a painting; the wall of the passage behind
    w = A * pi; o = wall([(-w / 2, 6.2), (w / 2, 6.2), (w / 2, TOP), (-w / 2, TOP)], .7, [], .3, .7, t=W1); lib._boxuv(o.data); bend(o, bent(A)); out.append(move(o, (0, DEEP, 0)))
    c = lathe([(A * math.cos(t), A * math.sin(t)) for t in np.linspace(0, pi / 2, 64)], 288, 'stone', W1, deg=180); c.data.flip_normals(); q = random.Random(1840)
    # people of the painting: [turn, foot, half width, height, robe]; the saint in the middle on her steps, the poor kneeling before her and standing round
    ROBE = [(.36, .15, .10), (.13, .18, .28), (.40, .31, .15), (.19, .23, .14), (.42, .37, .29), (.26, .17, .12), (.33, .27, .24)]; fig = []
    for i in range(30): a = -1.42 + 2.84 * (i + .5) / 30 + q.uniform(-.03, .03); k = q.random() < .38; fig.append((a, .17 + q.uniform(0, .10) + .05 * (i % 2), q.uniform(.055, .075) * (1.25 if k else 1), q.uniform(.17, .20) if k else q.uniform(.27, .33), q.choice(ROBE))) if abs(a) > .17 else None
    fig.sort(key=lambda f: -f[1]); fig.append((0, .27, .085, .40, (.50, .47, .42))); ANG = [(-.55, .92, -1), (.55, .92, 1), (-.95, .80, -1), (.95, .80, 1)]
    def fresco(c_, k):      # warm and faded: earth, a town far off, sky, a light above
        r = math.hypot(c_.x, c_.y); a = math.atan2(c_.x, max(c_.y, 1e-4)); e = math.atan2(c_.z, r); n1 = fbm(c_, .8, 3); n2 = fbm(c_, 3.0, 2); sky = np.array((.37, .40, .41)) * (.80 + .36 * n1) + np.array((.40, .30, .11)) * math.exp(-((a / .55) ** 2 + ((e - 1.05) / .33) ** 2)); b = sky
        roof = .47 + .05 * math.sin(a * 9) + .06 * (math.sin(a * 23) > .4) + (.13 if abs(abs(a) - .82) < .05 else 0)
        if e < roof: b = np.array((.33, .31, .27)) * (.85 + .3 * n2)
        if e < .34: b = np.array((.27, .22, .14)) * (.75 + .5 * n2)
        if abs(a) < .30 and e < .30: b = np.array((.44, .41, .34)) * (.8 + .2 * (int(e / .05) % 2))
        for fa, fe, sd in ANG:
            u = (a - fa) * sd; v = e - fe; d = math.hypot(u / .15, (v - .5 * u) / .05); g = max(0, min(1, (1.1 - d) * 3)); b = b * (1 - g) + np.array((.50, .44, .36)) * g
            g = max(0, min(1, (1.1 - math.hypot(u / .028, (v - .02) / .032)) * 4)); b = b * (1 - g) + np.array((.46, .33, .24)) * g
        for fa, fe, rw, rh, t in fig:
            y = (e - fe) / rh; x = (a - fa) / rw
            if -.06 < y < .92 and abs(x) < 1.5:
                w = 1.0 - .52 * max(0, y); g = max(0, min(1, (w - abs(x)) * 6)) * max(0, min(1, (.88 - y) * 9)) * max(0, min(1, (y + .04) * 14)); lit = .72 + .30 * (.5 - .5 * x) + .22 * math.sin(x * 9 + y * 2) * (1 - y); b = b * (1 - g) + np.array(t) * lit * g
            g = max(0, min(1, (1.1 - math.hypot((a - fa) / .030, (e - fe - rh * .97) / .040)) * 4)); b = b * (1 - g) + np.array((.42, .29, .20)) * (.8 + .3 * (.5 - .5 * x)) * g
        h_o = math.hypot(a / .062, (e - .665) / .075); g = max(0, 1 - abs(h_o - 1) * 7); b = b * (1 - g) + np.array((.55, .42, .14)) * g
        return tuple(float(max(.02, v)) for v in b * .95)
    c = C.keep_y(c, 0); paintfn(c, fresco); out.append(move(c, (0, DEEP, TOP)))
    w = AO * pi; o = wall([(-w / 2, 0), (w / 2, 0), (w / 2, CEIL + .1), (-w / 2, CEIL + .1)], .6, [arched(AO * math.radians(a), 1.6, 3.4, 4.1, None, 10) for a in (-60, -30, 30, 60)], .35, .7, t=W1); lib._boxuv(o.data); bend(o, bent(AO)); out.append(move(o, (0, DEEP, 0)))
    n = 60; ri = A + .7; V = [((ri + (AO - ri) * (1 + math.cos(t)) / 2) * math.cos(pi * i / n), DEEP + (ri + (AO - ri) * (1 + math.cos(t)) / 2) * math.sin(pi * i / n), 5.0 + 1.7 * math.sin(t)) for i in range(n + 1) for t in np.linspace(0, pi, 15)]
    V = [(x, y, z) if j_ % 15 else (x * (AO + .2) / AO, DEEP + (y - DEEP) * (AO + .2) / AO, z - .04) for j_, (x, y, z) in enumerate(V)]
    V = [(x, y, max(z, 6.2) if math.hypot(x, y - DEEP) < ri + .9 else z) for x, y, z in V]; o = mesh(V, [(i * 15 + j, (i + 1) * 15 + j, (i + 1) * 15 + j + 1, i * 15 + j + 1) for i in range(n) for j in range(14)], 'stone', W1); lib._boxuv(o.data); out.append(sharp(down(o), 30))
    # the ring over the columns shows its underside
    V = [(r * math.cos(pi * i / n), DEEP + r * math.sin(pi * i / n), 6.2) for i in range(n + 1) for r in (A - .02, ri + .02)]; o = mesh(V, [(i * 2, i * 2 + 1, i * 2 + 3, i * 2 + 2) for i in range(n)], 'stone', S2); lib._boxuv(o.data); out.append(down(o))
    def flat(x0, x1, y0, y1, z, t=FL): return cuts(box(x1 - x0, y1 - y0, .17, ((x0 + x1) / 2, (y0 + y1) / 2, z - .17), 'flag', t, 0), .8, 0)
    ch = lathe([(A - .5, .0), (A - .5, .34), (0, .34)], 96, 'flag', (.46, .43, .36), deg=60); ch = C.keep_y(ch, 0); lib._boxuv(ch.data); out.append(move(ch, (0, DEEP, 0)))
    return out + [flat(-CH_X, CH_X, Y0 - 1, DEEP, .004), flat(-AO - .2, AO + .2, DEEP, DEEP + AO + .5, .002), flat(-A + .5, A - .5, .35, DEEP + .02, .34, (.46, .43, .36)), flat(-A + .3, A - .3, 0, .37, .17)]
def doric(h, r, x, y, t=None):
    t = t or S2; return [lathe([(r * 1.42, 0), (r * 1.42, .14), (r * 1.3, .16), (r * 1.36, .26), (r * 1.15, .34), (r, .42), (r * 1.0, h * .33), (r * .86, h - .55), (r * .95, h - .53), (r * .95, h - .48), (r * .86, h - .45), (r * .86, h - .30), (r * 1.2, h - .16)], 32, 'stone', t, at=(x, y, 0)), box(r * 2.6, r * 2.6, .16, (x, y, h - .16), 'stone', t, .015)]
def dpil(h, w=.8):
    return [block(0, 0, w + .22, .5, .26, t=S2), block(0, .5, w + .12, .10, .21, t=S2), cuts(block(0, .6, w, h - 1.06, .15, t=S2, b=.012), .4, .7), block(0, h - .46, w + .08, .06, .20, t=S2), block(0, h - .40, w, .22, .15, t=S2), block(0, h - .18, w + .22, .18, .27, t=S2)]
ENT = [(.0, 0), (.16, 0), (.16, .30), (.21, .33), (.21, .42), (.15, .44), (.15, .92), (.22, .96), (.30, 1.06), (.52, 1.10), (.52, 1.24), (.62, 1.36), (.62, 1.42), (.3, 1.5), (.0, 1.55)]
def carved():
    out = []; z = h_
    for s in ('e', 'w'):
        sgn = 1 if s == 'e' else -1
        for y in [Y0 + .5] + [-BAY_ * i for i in range(NB, 0, -1)] + [-.45]: out += put(dpil(z), s, y)
        for y in YS:
            a = [(1.5, .02), (1.5, 4.0)] + arc(0, 4.0, 1.5, 0, pi, 22)[1:-1] + [(-1.5, 4.0), (-1.5, .02)]; out += put([bar(a, .24, .07)] + [block(q * 1.62, 3.8, .40, .20, .13, t=S2) for q in (-1, 1)] + console(0, 5.42, .30, .50, .20), s, y)
            out += put([bar([(.9, 2.6), (.9, 4.0)] + arc(0, 4.0, .9, 0, pi, 14)[1:-1] + [(-.9, 4.0), (-.9, 2.6)], .15, .05), block(0, 2.42, 2.2, .18, .14, t=S2)], s, y, CH_X - A)
        for i in range(0, NB): out += put([cuts(block(0, 0, .6, 4.5, .10, t=S2), 0, .7), block(0, 4.45, .76, .16, .18, t=S2)], s, -BAY_ * i if i else -.3, CH_X - A)
        out += [move(turn(o, -90 * sgn), (sgn * (A + TH), -BAY_ * i, 0)) for i in range(1, NB) for o in [cuts(block(0, 0, .6, 4.5, .08, t=S2), 0, .7), block(0, 4.45, .76, .16, .16, t=S2)]]
    c = [(A, Y0), (A, DEEP)] + [(A * math.cos(t), DEEP + A * math.sin(t)) for t in np.linspace(0, pi, 49)[1:-1]] + [(-A, DEEP), (-A, Y0)]
    o = moulding([(-p, z + q) for p, q in ENT], c, 'stone', S2, False); o.data.flip_normals(); bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.subdivide_edges(bm, edges=[e for e in bm.edges if e.calc_length() > 1.2], cuts=24); bm.to_mesh(o.data); bm.free(); out.append(sharp(o, 35))
    for j, (a, b) in enumerate(zip(c, c[1:])):          # triglyphs along the frieze
        a, b = Vector((*a, 0)), Vector((*b, 0)); l = (b - a).length; d = (b - a) / l; n = Vector((-d.y, d.x, 0)); k = max(1, int(l))
        if l < .5 and j % 3: continue
        for i in range(k): p = a + d * ((i + .5) * l / k) + n * .17; out += [box(.07, .05, .46, (p.x + d.x * u, p.y + d.y * u, z + .45), 'stone', S2, .008, rot=(0, 0, math.atan2(d.y, d.x))) for u in (-.10, 0, .10)]
    out += C.ribs([Y0 + .5] + [-BAY_ * i for i in range(NB, 0, -1)] + [-.1])
    for q in COLS: a = math.radians(q); out += doric(6.2, .40, (A + .35) * math.sin(a), DEEP + (A + .35) * math.cos(a))
    for s in (-1, 1): out += doric(6.2, .40, s * (A + .35), DEEP + .30)
    for q in (-60, -30, 30, 60): a = math.radians(q); out += [move(turn(o, q), ((AO - .02) * math.sin(a), DEEP + (AO - .02) * math.cos(a), 0)) for o in [bar([(.8, 3.4), (.8, 4.1)] + arc(0, 4.1, .8, 0, pi, 14)[1:-1] + [(-.8, 4.1), (-.8, 3.4)], .13, .05), block(0, 3.24, 2.0, .16, .14, t=S2)]]
    return out
def organ_(): return M.organ_()
def recast(l, mat, t):
    for u in l: u.data.materials.clear(); u.data.materials.append(material(mat)); paint(u, t)
    return l
def panels():
    """the carved oak of Arras: a tall wainscot round the passage, two rows of small scenes between little pillars"""
    out = []; k = 0; T = '#80582f'; n = 26; da = 156 / n; w = AO * math.radians(da) - .02
    for i in range(n):
        q = -78 + da * (i + .5); a = math.radians(q); at = ((AO - .06) * math.sin(a), DEEP + (AO - .06) * math.cos(a), 0); o = [box(w, .06, 2.72, (0, -.03, .02), 'oakwork', '#644426', .0), box(w, .14, .12, (0, -.07, 2.72), 'oakwork', T, .02), box(w, .12, .10, (0, -.06, .02), 'oakwork', T, .02), box(w, .10, .05, (0, -.05, .62), 'oakwork', T, .01), box(w, .10, .05, (0, -.05, 1.66), 'oakwork', T, .01), lathe([(.045, .1), (.045, .16), (.03, .2), (.034, 1.4), (.03, 2.5), (.05, 2.6), (.05, 2.72)], 8, 'oakwork', T, at=(w / 2, -.08, 0))]
        for z in (.70, 1.74): k += 1; o += [move(u, (0, -.05, z)) for u in recast(M.relief(500 + k, w - .16, .88), 'oakwork', T)]
        out += [move(turn(u, q), at) for u in o]
    return out
def furnish():
    out = []; z = .34; ya = DEEP + 2.3; LINE = lambda x, y, z=0: stick(x, y, z, .34); G2 = (.42, .28, .10)
    hi = altar(2.8, (.68, .66, .61)) + [box(3.9, 2.3, .17, (0, -1.15, 0), 'flag', FL, .01)]
    for o in hi[:-1]: move(o, (0, 0, .17))
    out += [move(o, (0, ya, z)) for o in hi + [move(u, (0, -.90, .30)) for u in recast(M.relief(1853, 1.9, .62), 'brass', G2)]]; zz = z + .17 + 1.39
    out += [box(1.0, .5, .9, (0, ya - .25, zz - .1), 'marblework', (.62, .60, .55), .02), lathe([(.42, 0), (.42, .06), (.36, .1), (.34, .35), (.22, .52), (.05, .62), (0, .64)], 24, 'brass', GOLD, at=(0, ya - .25, zz + .8)), box(.05, .04, .7, (0, ya - .25, zz + 1.42), 'brass', GOLD, .01), box(.4, .04, .05, (0, ya - .25, zz + 1.85), 'brass', GOLD, .01)]
    for x in (-1.25, -.9, .9, 1.25): out += LINE(x, ya - .16, zz)
    for x in (-1, 1): out += [move(o, (x * 2.55, ya - .1, z)) for o in [cuts(box(.6, .6, 1.1, (0, 0, 0), 'marblework', (.55, .52, .46), .02), .4, .4)] + [move(u, (0, 0, 1.1)) for u in recast(C.statue(1.5), 'stone', (.70, .68, .62))]]
    for s in (-1, 1): out += [move(o, (s * 2.6, .02, .17)) for o in C.balusters(3.4, 0)]
    out += panels()
    # aisles: on the right the Virgin's altar in the bay by the choir; confessionals, dark pictures, benches; the font of 1654 by the door on the left
    for i, y in enumerate(YS):
        for s in ('e', 'w'):
            sg = 1 if s == 'e' else -1; off = CH_X - A - .01; k = (i * 2 + (sg < 0)) % 4
            if i == NB - 1 and sg > 0: out += put(altar(1.8, (.46, .44, .40)), s, y, off) + put([move(o, (0, -.28, 1.91)) for o in C.statue(1.5)], s, y, off); [out.extend(LINE(sg * (CH_X - .17), y + q, 1.40)) for q in (-.6, .6)]; [out.extend(stand(sg * (CH_X - 1.8), y + q, 0, 1.15, 5)) for q in (-1.3, 1.3)]
            elif i == 0 and sg < 0: X = -(CH_X - 1.5); out += [lathe([(.46, 0), (.46, .12), (.24, .2), (.17, .55), (.25, .72), (.56, .90), (.60, 1.04), (.50, 1.04), (0, 1.0)], 32, 'marblework', (.40, .38, .34), at=(X, y, 0)), lathe([(.54, 1.04), (.48, 1.22), (.24, 1.46), (.05, 1.56), (0, 1.70)], 24, 'brass', (.30, .20, .08), at=(X, y, 0))]
            elif k == 0: out += put(C.confessional(), s, y, off)
            elif k in (1, 2): out += put([move(o, (0, 0, .62)) for o in C.painting(1.9, 1.75, 700 + i + 9 * (sg > 0))], s, y, off)
            else: out += put([move(o, (0, -.45, 0)) for o in bench(-1.1, 1.1, 0, pi)], s, y, off)
    py = -BAY_ * 2; out += [move(turn(o, 270), (-A + .14, py, 0)) for o in pulpit()]; y = Y0 + 6.4
    while y < -1.3:
        for s in (-1, 1):
            for i in range(5):
                x = s * (1.0 + i * .58)
                if abs(y - py) < 1.4 and x < -2.5: continue
                if rr.random() < .93: out += C.seat(x + rr.uniform(-.03, .03), y + rr.uniform(-.05, .05), rr.uniform(-.09, .09))
        y += .92
    for s, d in ((1, 90), (-1, 270)): out += [move(turn(o, d), (s * (A - .02), -L - .75, 0)) for o in [lathe([(.05, .95), (.24, 1.02), (.30, 1.12), (.24, 1.12), (0, 1.08)], 24, 'marblework', (.32, .30, .27), at=(0, -.22, 0)), box(.16, .22, .3, (0, -.10, .72), 'marblework', (.32, .30, .27), .03)]]
    out += stand(-3.3, -.85, 0, 1.2, 5) + stand(3.3, -.85, 0, 1.2, 5) + [move(o, (3.85, -L + .4, 0)) for o in stove(0, 0, pi * 1.5)[:4]]
    F_.DR1 = TOP - A * .05 - .5; n0 = len(things.FLAMES); o = F_.big_lustre(4.3); y = -BAY_ * 1.5; out += [move(q_, (0, y, 0)) for q_ in o]
    for j in range(n0, len(things.FLAMES)): f = things.FLAMES[j]; things.FLAMES[j] = (f[0], f[1] + y, *f[2:])
    y = .9; out += [tube([(0, y, 4.2), (0, y, TOP + A - .05)], .008, 5, 'iron', IRON), lathe([(0, 3.3), (.05, 3.34), (.16, 3.55), (.17, 3.72), (.12, 3.8), (.13, 3.84)], 20, 'brass', BR, at=(0, y, 0))] + [tube([(.13 * math.cos(q_), y + .13 * math.sin(q_), 3.83), (0, y, 4.25)], .005, 4, 'brass', BR) for q_ in (0, 2.1, 4.2)]; things.FLAMES.append((0, y, 3.87, 1)); return out
SIDE = lambda l, s, y: [move(q if s == 'e' else move(q, (0, 0, 0), (0, 0, pi)), (0, y, 0)) for q in l]
def glass():
    g = {}; pane = lambda w, h, z: box(w, .02, h, (0, .42, z), 'pane', (1, 1, 1), 0)
    for s in ('e', 'w'):
        for y in YS: g.setdefault('low_' + s, []).extend(put(pane(1.8, 2.6, 2.5), s, y, CH_X - A)); g.setdefault('clere_' + s, []).extend(SIDE(M.lunette(False), s, y))
    g['west'] = [move(turn(pane(2.7, 3.6, 8.8), 180), (0, Y0, 0))]
    for q in (-60, -30, 30, 60): a = math.radians(q); g.setdefault('round', []).append(move(turn(pane(1.7, 1.9, 3.3), q), (AO * math.sin(a), DEEP + AO * math.cos(a), 0)))
    return g
def leading():
    out = []; T = (.03, .03, .03); net = lambda w, h, z, nx, nz: [box(.025, .03, h, (-w / 2 + w * (i + 1) / (nx + 1), .39, z), 'iron', T, 0) for i in range(nx)] + [box(w, .03, .025, (0, .39, z + h * (i + 1) / (nz + 1)), 'iron', T, 0) for i in range(nz)]
    for s in ('e', 'w'):
        for y in YS: out += put(net(1.8, 2.4, 2.6, 3, 5), s, y, CH_X - A) + SIDE(M.lunette(True), s, y)
    out += [move(turn(o, 180), (0, Y0, 0)) for o in net(2.6, 3.4, 8.9, 5, 7)]
    for d in (-60, -30, 30, 60): a = math.radians(d); out += [move(turn(o, d), (AO * math.sin(a), DEEP + AO * math.cos(a), 0)) for o in net(1.6, 1.6, 3.4, 3, 3)]
    return out
VIEWS = {'nave': ((0, Y0 + 3.4, 1.65), (0, 0, 4.4), 82), 'mid': ((1.2, -9, 1.65), (-.6, 5, 4.6), 78), 'back': ((0, -2.5, 1.7), (0, Y0, 4.8), 80), 'aisle': ((7.4, -L + 1.0, 1.65), (7.0, 0, 2.6), 78), 'round': ((-7.3, DEEP - 1, 1.65), (-4.5, DEEP + 7.6, 2.0), 80), 'panel': ((-5.6, DEEP + 3.4, 1.6), (-8, DEEP + 4.8, 1.5), 60), 'dome': ((0, -3, 1.7), (0, 5, 9.6), 80)}
GRID = (-10.0, Y0 - 1, 21, int(DEEP + AO - Y0) + 4); STEP_Y = .4; SUN_SIDE = '_w'
