"""Temple du Marais, inside: carved stone, woodwork and fixed furniture. Their light goes into the corners of the mesh, so everything here is finely cut."""
from shape import *
rs = random.Random(1634); GILT = (.72, .52, .2); WINE = '#5e0f16'
def pilaster():
    w = .86; out = [block(0, 0, w + .34, .62, .30), block(0, .62, w + .26, .10, .26), block(0, .72, w + .20, .06, .235), block(0, .78, w + .12, .10, .21), block(0, .88, w + .04, .05, .18)]
    out.append(cuts(block(0, .93, w, 6.95, .15, t=(.60, .55, .46), b=.01), .3, .5)); out.append(bar([(-w / 2 - .02, 7.86), (w / 2 + .02, 7.86)], .06, .19)); out.append(capital(w)); return out
def leaf(h, w, curl, x, y, z, lean=.0, tilt=0.):
    """acanthus: broad, lobed, its tip rolled over"""
    V, F = [], []; n, m = 11, 8
    for i in range(n + 1):
        s = i / n; a = max(0, s - .62) / .38 * curl; zz = h * (min(s, .62) + (.38 * math.sin(a) / max(a, .001) * .55 if a > 0 else 0)); yy = -(.03 + .05 * s) - (h * .38 * (1 - math.cos(a)) / max(a, .001) * .75 if a > 0 else 0); W = w * (.62 + .5 * math.sin(pi * min(1, s * 1.05)) - .35 * s ** 3) * (1 + .13 * math.sin(s * 28))
        for j in range(m + 1): t = j / m * 2 - 1; rib = .018 * math.cos(t * pi * 3); V.append((t * W / 2 + lean * s * h, yy + .06 * t * t * w * 2 - rib, zz))
    for i in range(n):
        for j in range(m): a = i * (m + 1) + j; F.append((a, a + 1, a + m + 2, a + m + 1))
    return move(mesh(V, F, 'stone', ST2), (x, y, z), (0, tilt, 0))
def scroll(r, turns, wid, at, flip=1, mat='stone', t=ST2, th=.22):
    P = [(flip * r * (1 - i / 40 * .86) * math.cos(i / 40 * turns * tau), 0, r * (1 - i / 40 * .86) * math.sin(i / 40 * turns * tau)) for i in range(41)]; return move(tube(P, [r * th * (1 - i / 40 * .6) for i in range(41)], 6, mat, t, squash=(1, wid / (r * th * 2)), up=None), at)
def capital(w=.86):
    z = 7.92; H = .96; out = [cuts(box(w * .92, .16, H - .1, (0, -.08, z), 'stone', (.45, .41, .33), .01), .3, .3)]
    for i in (-1, 0, 1): out.append(leaf(.44, .30, 2.6, i * .3, -.13, z))
    for i in (-1.5, -.5, .5, 1.5): out.append(leaf(.68, .27, 2.4, i * .27, -.10, z + .06))
    for s in (-1, 1): out += [scroll(.115, 1.6, .12, (s * w * .47, -.22, z + .74), s), scroll(.075, 1.4, .08, (s * .1, -.19, z + .74), -s), leaf(.5, .12, 1.5, s * .27, -.13, z + .3, s * .28)]
    out += [block(0, z + H - .1, w + .16, .05, .28), block(0, z + H - .05, w + .22, .05, .32), sphere(.085, (0, -.32, z + H - .06), 10, 'stone', ST2, (1, .5, 1))]; return out
def garland(a, b, sag, r=.075, n=70, drop=0):
    """fruit and leaves on a hanging line, thickest in the middle"""
    out = []; A, B = Vector((a[0], 0, a[1])), Vector((b[0], 0, b[1]))
    for i in range(n):
        s = (i + .5) / n; p = A.lerp(B, s); p.z -= sag * 4 * s * (1 - s); k = r * (.55 + .8 * math.sin(pi * s)); q = rs.random() * tau; e = rs.random() * k; o = sphere(k * rs.uniform(.34, .62), segs=6, mat='stone', tint=ST2, scale=(1, 1, rs.uniform(.7, 1.6))); out.append(move(o, (p.x + math.cos(q) * e, -.05 - abs(math.sin(q)) * k * .8, p.z + math.sin(q * 1.7) * e), (rs.random() * 3, rs.random() * 3, 0)))
    if drop:
        for i in range(int(drop * 60)): s = i / (drop * 60); k = r * (1.1 - .75 * s); q = rs.random() * tau; o = sphere(k * rs.uniform(.4, .65), segs=6, mat='stone', tint=ST2, scale=(.8, .7, 1.5)); out.append(move(o, (b[0] + math.cos(q) * k * .7, -.05 - rs.random() * k * .7, b[1] - s * drop), (rs.uniform(-.6, .6), rs.uniform(-.6, .6), 0)))
    return out
def swag(x0, x1, z, sag, h, d=.05, mat='stone', t=ST2, tail=0):
    """a cloth hung between two knots, in folds"""
    V, F = [], []; n, m = 24, 12; out = []
    for j in range(m + 1):
        v = j / m
        for i in range(n + 1): u = i / n; e = 4 * u * (1 - u); V.append((x0 + (x1 - x0) * u, -.012 - d * (.35 + .65 * e) * (.45 + .55 * math.sin(v * pi * 7) ** 2) * (.4 + .6 * math.sin(pi * min(1, v * 1.02))), z - sag * e * (.25 + .75 * v) - h * v * (.22 + .78 * e)))
    for j in range(m):
        for i in range(n): a = j * (n + 1) + i; F.append((a + n + 1, a + n + 2, a + 1, a))
    out.append(mesh(V, F, mat, t)); 
    for x in (x0, x1): out.append(sphere(h * .14, (x, -.03, z), 8, mat, t))
    if tail:
        for x in (x0, x1):
            V, F = [], []
            for j in range(9):
                for i in range(7): u = i / 6 * 2 - 1; v = j / 8; V.append((x + u * h * (.12 + .16 * v), -.015 - d * .8 * abs(math.cos(u * pi * 1.5)), z - tail * v * (1 - .22 * abs(u))))
            for j in range(8):
                for i in range(6): a = j * 7 + i; F.append((a + 7, a + 8, a + 1, a))
            out.append(mesh(V, F, mat, t))
    return out
def console(x, z, w, h, d):
    """scrolled keystone with a bead of leaves down its face"""
    P = [(-d * (.55 + .45 * math.cos(s * pi * 1.15)) - .03, z + h * (1 - s)) for s in np.linspace(0, 1, 13)]; V, F = [], []
    for y, zz in P:
        k = .72 + .28 * (zz - z) / h
        for q, dy in ((-.5, .5), (-.5, 1), (-.34, 1), (-.3, .86), (-.14, .86), (-.1, 1.04), (.1, 1.04), (.14, .86), (.3, .86), (.34, 1), (.5, 1), (.5, .5)): V.append((x + q * w * k, y * dy if dy != .5 else 0, zz))
    for i in range(12):
        for j in range(11): a = i * 12 + j; F.append((a + 12, a + 13, a + 1, a))
    o = [sharp(mesh(V, F, 'stone', ST2), 40), block(x, z + h - .02, w * 1.12, .07, d * 1.1 + .05)] + [sphere(w * .085, (x, P[i][0] * 1.04 - .01, P[i][1]), 8, 'stone', ST2, (1.2, .8, 1)) for i in range(1, 12)]; o += [scroll(w * .3, 1.3, w * .6, (x, P[1][0] + .02, z + h * .9), 1)] if False else []; return o
def great_arch():
    W = HA; path = [(-W, 0)] and [(-W, SPR + .01)] + arc(0, SPR, W, pi, 0, 36)[1:-1] + [(W, SPR + .01)]; out = [bar(path[::-1], .36, .10)]
    for s in (-1, 1): out += [block(s * (W + .24), SPR - .42, .5, .10, .12), block(s * (W + .24), SPR - .32, .56, .16, .15), block(s * (W + .24), SPR - .16, .66, .09, .21), block(s * (W + .24), SPR - .07, .60, .07, .17)] + [cuts(block(s * (W + .22), .55, .40, 4.8, .05), .3, .6), block(s * (W + .22), 0, .5, .55, .12)]
    out += console(0, 7.98, .42, .92, .34)
    for s in (-1, 1): out += garland((s * .28, 8.78), (s * 1.75, 8.55), .20, .085, 60, .62) + [sphere(.075, (s * 1.75, -.1, 8.6), 10, 'stone', ST2, (1, .5, 1)), leaf(.4, .2, .8, s * 1.95, -.02, 8.2, s * .3)]
    return out
def diagonal():
    """small door, cloth swags over it, panel, window"""
    out = [bar((arched(0, 1.5, .16, 2.65)[1:] + [(-.75, .16)])[:-1] and [(.75, .16)] + arc(0, 2.65, .75, 0, pi, 20) + [(-.75, .16)], .2, .07)]
    out += [block(s * .87, 2.52, .36, .16, .13) for s in (-1, 1)] + console(0, 3.22, .26, .62, .2)
    for s in (-1, 1): out += swag(s * .14, s * 1.02, 3.8, .16, .30, .06, tail=.42)
    out += [cuts(block(0, 3.95, 2.35, .07, .1), .3, 0), bar([(1.05, 4.5), (1.05, 5.25), (-1.05, 5.25), (-1.05, 4.5), (-.5, 4.5), (-.5, 4.28), (.5, 4.28), (.5, 4.5)], .05, .03, closed=True)]
    w = arched(0, 1.4, 5.55, 7.75, .22, 8); out += [bar(w[1:] + w[:1], .16, .06, closed=True), cuts(block(0, 5.36, 1.95, .14, .15), .3, 0)]
    # the oak door, set back
    d = .42; D = [cuts(prism(arched(0, 1.5, .16, 2.65), .05, 'oakwork', DK, 0, (0, d, 0)), .25, .3), move(bar(arc(0, 2.98, .24, 0, tau, 20)[:-1], .06, .03, 'oakwork', OAK, True), (0, d - .025, 0))]
    for s in (-1, 1):
        for z, h in ((.3, 1.0), (1.42, .22), (1.76, .72)): D.append(move(bar([(s * .37 + .27, z), (s * .37 + .27, z + h), (s * .37 - .27, z + h), (s * .37 - .27, z)], .05, .03, 'oakwork', OAK, True), (0, d - .025, 0)))
    D += [box(.05, .06, 2.45, (0, d - .03, .16), 'oakwork', OAK), box(1.5, .07, .08, (0, d - .03, 2.6), 'oakwork', OAK), sphere(.028, (.09, d - .06, 1.32), 8, 'brass', GILT)]; return out + D
def cornice():
    out = []; n = 72; m = 216
    for i in range(m): out.append(move(box(.09, .07, .13, (0, -(-.34 + .02) * 0 - .0, 0), 'stone', ST2, 0), (0, 0, 0)))
    for i, o in enumerate(out): a = i / m * tau; r = R - .37; move(o, (r * math.sin(a), r * math.cos(a), 10.18), (0, 0, -a))
    for i in range(n):
        a = (i + .5) / n * tau; q = [box(.17, .40, .13, (0, .20, 10.2), 'stone', ST2, .02), sphere(.075, (0, .02, 10.22), 8, 'stone', ST2, (1.1, 1, 1)), box(.2, .43, .035, (0, .21, 10.32), 'stone', ST2, 0)]
        q += [move(bar(arc(.275, .2, .07, 0, tau, 10)[:-1], .035, .02, closed=True), (0, .27, 10.32), (pi / 2, 0, 0))]
        for o in q: move(o, ((R - .8) * math.sin(a), (R - .8) * math.cos(a), 0), (0, 0, -a)); out.append(o)
    return out
WORDS = ['GLORIA', 'IN EXCEL|SIS', 'DEO', 'ET IN|TERRA', 'PAX', 'HOMINI|BUS', 'BONÆ', 'VOLUN|TATIS']
def words(t, size, x, z, d, mat='stone', tint=(.2, .17, .12)):
    out = []
    for i, l in enumerate(t.split('|')):
        c = bpy.data.curves.new('t', 'FONT'); c.body = l; c.size = size; c.align_x = 'CENTER'; c.align_y = 'CENTER'; c.extrude = .006; c.resolution_u = 2; o = bpy.data.objects.new('t', c); bpy.context.scene.collection.objects.link(o); dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); bpy.data.objects.remove(o); q = bpy.data.objects.new('t', me); bpy.context.scene.collection.objects.link(q); me.materials.clear(); me.materials.append(material(mat)); paint(q, tint); out.append(move(q, (x, -d, z - (i - (len(t.split('|')) - 1) / 2) * size * 1.05), (pi / 2, 0, 0)))
    return out
def cartouche(t, k=1.):
    out = [move(prism(arc(0, 0, .42, 0, tau, 24)[:-1], .09, 'stone', ST2, .02), (0, -.05, 0), None, (1.1, 1, .82)), bar([(x * 1.1, z * .84) for x, z in arc(0, 0, .42, 0, tau, 24)[:-1]], .09, .15, closed=True)]
    for sx in (-1, 1): out += [scroll(.17, 1.5, .14, (sx * .50, -.1, .30), sx), scroll(.13, 1.5, .12, (sx * .47, -.1, -.32), sx), leaf(.36, .16, 1.6, sx * .3, -.04, .32, sx * .4)]
    out += [leaf(.34, .24, 1.8, 0, -.05, .36), sphere(.09, (0, -.12, -.46), 10, 'stone', ST2, (1, .8, 1.6)), leaf(.3, .16, 1.2, 0, -.06, -.62)] + words(t, .19, 0, 0, .1); return out
def cherub():
    out = [sphere(.17, (0, -.16, 0), 14, 'stone', ST2, (.92, 1, 1.05)), sphere(.045, (0, -.33, -.02), 6, 'stone', ST2)] + [sphere(.055, (s * .08, -.29, -.05), 8, 'stone', ST2) for s in (-1, 1)] + [sphere(rs.uniform(.05, .08), (math.cos(q) * .16, -.16 - rs.random() * .08, math.sin(q) * .16), 6, 'stone', ST2) for q in np.linspace(-.2, pi + .2, 13)]
    for s in (-1, 1): out += [move(leaf(.42 - i * .07, .15, .7, 0, 0, 0), (s * .14, -.05 - i * .02, -.08 + i * .03), (0, s * (1.25 - i * .3), 0)) for i in range(3)]
    return out
def dome_work():
    out = []
    for i in range(8):
        a = i * 45; g = cartouche(WORDS[(i + 6) % 8]); g = [move(o, (0, 0, SMAX - .95), None, 1.08) for o in g]
        for s in (-1, 1): g += swag(s * .72, s * 1.62, SMAX - .75, .12, .2, .05, tail=.3) if s > 0 else []
        # broad ribs and sunk panels, narrowing upwards by themselves
        if i % 2: g += [cuts(bar([(1.05, .55), (1.05, SMAX - 1.9), (-1.05, SMAX - 1.9), (-1.05, .55)], .12, .05, closed=True), .3, .3)]
        else:
            g += [cuts(bar([(-.8, .22)] and [(.8, .22), (.8, 2.1)] + [(x, 2.1 + (z - 2.1) * .62 / .8) for x, z in arc(0, 2.1, .8, 0, pi, 16)][1:-1] + [(-.8, 2.1), (-.8, .22)], .14, .07), .3, .3)]; g += [move(o, (0, 0, 2.95)) for o in cherub()]
        for s in (-1, 1): g.append(cuts(block(s * 2.0 if i % 2 else s * 1.42, .02, .28, SMAX - 1.5, .05), .3, .3))
        out += [turn(wrap(o, cap), a) for o in lib._flat(g)]
    r = lathe([(1.95, 0), (1.95, -.10), (1.86, -.16), (1.76, -.12), (1.74, .1)], 64, 'stone', ST2); r.data.flip_normals(); out.append(move(r, (0, 0, ZD + HD * math.sin(math.acos(1.8 / RD)) - .02))); out.append(lathe([(6.0, ZD + .02), (5.98, ZD + .16), (6.1, ZD + .2)], 96, 'stone', ST2)); out[-1].data.flip_normals(); return out
def mould_ring(ov, z, d, h, u=None, mat='stone', t=ST2):
    U = u or ov.u(pi - math.asin(min(1, 2.46 / ov.a))); return cuts(bar([(-U, z), (U, z)][::-1], h, d, mat, t), .2, 0)
def oval_work(ov, z0, z1, H, a, big):
    """cornices, panels and cloth of the chancel and the chapels"""
    U = ov.u(pi - math.asin(2.46 / ov.a)); g = [mould_ring(ov, z1 + .04, .22, .26), mould_ring(ov, z0 + 2.06, .12, .16), mould_ring(ov, z0 + .16, .07, .16)]
    if big:
        g += [mould_ring(ov, z1 - .75, .10, .12)]; k = ov.u(.98); w = lambda c: arched(c, 1.25, z0 + 2.35, z0 + 4.3, .16, 8)
        for c in (-k, k): g += [bar(w(c)[1:] + w(c)[:1], .13, .05, closed=True)] + swag(c - .85, c - .02, z0 + 1.86, .16, .3, .05) + swag(c + .02, c + .85, z0 + 1.86, .16, .3, .05)
        g += swag(-.62, 0, z0 + 1.86, .16, .3, .05) + swag(0, .62, z0 + 1.86, .16, .3, .05) + [bar([(.62, z0 + 2.3), (.62, z0 + 4.55), (-.62, z0 + 4.55), (-.62, z0 + 2.3)], .16, .08, closed=True), block(0, z0 + 4.72, 1.75, .12, .2), block(0, z0 + 2.18, 1.6, .1, .16), cuts(block(0, z0 + 2.3, 1.24, 2.25, .02, 'tablet', (.13, .085, .05)), .2, .2)]; g += [w_ for i, (t_, z_) in enumerate((('GLOIRE À DIEU', 3.95), ('DANS L\u2019ÉGLISE', 3.6), ('PAR', 3.28), ('JÉSUS-CHRIST', 2.95))) for w_ in words(t_, .115, 0, z0 + z_ - .0, .035, 'brass', GILT)]
        for s in (-1, 1): c = s * 1.55; g += [bar([(c + .52, z0), (c + .52, z0 + 2.02), (c - .52, z0 + 2.02), (c - .52, z0)], .1, .05), cuts(block(c, z0, 1.04, 2.02, .012, 'painted', (.50, .46, .36)), .3, .3)] + [bar([(c + q + .2, z), (c + q + .2, z + h), (c + q - .2, z + h), (c + q - .2, z)], .035, .03, 'painted', (.52, .48, .38), True) for q in (-.25, .25) for z, h in ((z0 + .12, .5), (z0 + .74, 1.12))]
    else:
        w = arched(0, 1.15, 4.0, 5.2, .2, 8); g += [bar(w[1:] + w[:1], .13, .06, closed=True), bar([(1.0, z0 + 2.3), (1.0, 3.85), (-1.0, 3.85), (-1.0, z0 + 2.3)], .06, .03, closed=True)]
        for s in (-1, 1): g += [bar([(s * 2.2 + .5, z0 + 2.35), (s * 2.2 + .5, 5.0), (s * 2.2 - .5, 5.0), (s * 2.2 - .5, z0 + 2.35)], .1, .05, closed=True)] + swag(s * 2.2 - .5, s * 2.2 + .5, z0 + 1.86, .2, .34, .05)
    out = [turn(wrap(o, ov), a) for o in lib._flat(g)]
    # heads and cloths in the hollow of the small dome
    def on(t, e): return Vector((ov.a * math.sin(t) * math.cos(e), ov.cy + ov.b * math.cos(t) * math.cos(e), z1 + H * math.sin(e)))
    e = .72 if big else .5
    for t in ((-1.25, -.62, 0, .62, 1.25) if big else (-.75, .75)):
        p = on(t, e); n = (Vector((0, ov.cy, z1 + 1.2)) - p).normalized(); M = Matrix((Vector((0, 0, 1)).cross(-n).normalized() * 1, -n, Vector((0, 0, 1)))).transposed(); x = (-n).cross(Vector((0, 0, 1))).normalized() * 1; up = x.cross(-n).normalized(); M = Matrix((x, -n, up)).transposed()
        q = [move(o, (0, 0, 0), None, 1.5) for o in cherub()] + garland((-.55, .1), (-.95, -.1), .1, .08, 20, .75) + garland((.55, .1), (.95, -.1), .1, .08, 20, .75) + [move(o, (0, 0, -.75), None, .9) for o in cartouche('')[:8]]; out += [turn(move(o, p + n * .04, M), a) for o in lib._flat(q)]
    if big:
        z = z1 + H * math.sin(math.acos(.52)); r = lathe([(1.12, 0), (1.12, -.12), (1.04, -.16), (.99, -.1), (.98, .12)], 72, 'stone', ST2); r.data.flip_normals(); bend(r, lambda v: Vector((v.x * .52 * ov.a, ov.cy + v.y * .52 * ov.b, z + v.z))); out.append(r)
    return out
# ---------------------------------------------------------------- woodwork
def pulpit():
    """on the pier right of the chancel; built facing -Y, back at y = 0, floor of the desk at 1.75"""
    z = 1.85; r = .62; oct_ = [(r * 1.0 * math.sin(a), -.62 - r * math.cos(a) * -1 * -1) for a in [math.radians(q) for q in (-112.5, -67.5, -22.5, 22.5, 67.5, 112.5)]]; O = lambda k: [(x * k, -.55 + (y + .55) * k) for x, y in oct_]; path = O(1); out = [moulding([(0, z), (.07, z + .02), (.08, z + .08), (.02, z + .14), (0, z + .16), (0, z + .95), (.03, z + .97), (.05, z + 1.02), (.05, z + 1.05), (-.06, z + 1.05), (-.06, z)], path, 'oakwork', OAK, False), moulding([(.0, z + 1.04), (.09, z + 1.05), (.1, z + 1.1), (.0, z + 1.13), (-.1, z + 1.11), (-.1, z + 1.05)], path, 'velvet', WINE, False), slab(path, z - .02, z + .03, 'oakwork', DK, .0)]
    for a, b in zip(path, path[1:]):
        A, B = Vector((*a, 0)), Vector((*b, 0)); L = (B - A).length; w = L / 2 - .07; o = bar([(w, z + .26), (w, z + .84), (-w, z + .84), (-w, z + .26)], .05, .03, 'oakwork', '#7c5230', True); d = (B - A) / L; out.append(move(o, (A + B) / 2, (0, 0, math.atan2(d.y, d.x))))
    prof = [(.05, z - .62), (.13, z - .58), (.16, z - .5), (.12, z - .44), (.2, z - .36), (.36, z - .2), (.42, z - .08), (.55, z), (.3, z + .0)]; out.append(move(lathe(prof, 24, 'oakwork', DK), (0, -.5, 0))); out += [move(turn(leaf(.34, .26, 2.2, 0, 0, 0), 0), (.17 * math.sin(a), -.5 - .17 * math.cos(a), z - .42), (.55, 0, a)) for a in np.linspace(-1.9, 1.9, 8)]
    for o in out[-8:]: o.data.materials[0] = material('oakwork'); paint(o, DK)
    out += [box(1.05, .06, 1.75, (0, -.05, z + .95), 'oakwork', DK, .01), box(.62, .03, .72, (0, -.09, z + 1.15), 'velvet', WINE, .01), move(bar([(.33, z + 1.13), (.33, z + 1.89), (-.33, z + 1.89), (-.33, z + 1.13)], .06, .04, 'oakwork', OAK, True), (0, -.08, 0)), box(.62, .36, .03, (0, -1.0, z + 1.14), 'oakwork', DK, .005, rot=(.3, 0, 0))]
    P = O(1.42); T = z + 2.72; out += [slab(P, T, T + .03, 'oakwork', DK, 0), moulding([(-.02, T - .16), (.02, T - .16), (.05, T - .04), (.09, T + .02), (.1, T + .08), (0, T + .12)], P, 'oakwork', OAK, False), move(lathe([(.86, T + .1), (.7, T + .18), (.4, T + .26), (.2, T + .34), (.1, T + .42), (.16, T + .55), (.13, T + .7), (.02, T + .82)], 24, 'oakwork', DK), (0, -.55, 0))]
    # stair winding down on the right, solid side
    n = 11; C = Vector((.0, -.55, 0))
    for i in range(n): f = i / n; a = math.radians(112 - 8) + 0; x = .62 + f * 1.15; y = -.42 - .55 * math.sin(f * pi * .5); zt = z * (1 - (i + .0) / n); out.append(box(.16, .62, .04, (x, y + .2, max(.02, zt - .12)), 'oakwork', OAK, .004))
    V, F = [], []; m = 24
    for i in range(m + 1): f = i / m; x = .60 + f * 1.3; y = -.50 - .42 * math.sin(f * pi * .5) - .28; b = max(.03, z * (1 - f) - .12); t = z * (1 - f) + .92 - .25 * f; V += [(x, y + .32 * f, b), (x, y + .32 * f, b + .09), (x, y + .32 * f - .0, t)]
    for i in range(m): F += [(i * 3 + k, i * 3 + 3 + k, i * 3 + 4 + k, i * 3 + 1 + k) for k in (0, 1)]
    o = mesh(V, F, 'oakwork', '#7c5230'); s = o.modifiers.new('s', 'SOLIDIFY'); s.thickness = .035; apply_mods(o); out.append(o); out.append(tube([V[i * 3 + 2] for i in range(m + 1)], .032, 8, 'oakwork', OAK)); return out
def loft():
    """front of the organ loft on two oak columns, balusters, the instrument"""
    X = HA - .02; f = lambda x: -5.75 - .55 * (x / 2.5) ** 2; path = [(x, f(x)) for x in np.linspace(X, -X, 25)]; out = [moulding([(-.12, 3.86), (0, 3.86), (0, 4.0), (.03, 4.02), (.03, 4.10), (0, 4.12), (0, 4.34), (.05, 4.38), (.1, 4.44), (.1, 4.5), (-.12, 4.5)], path, 'oakwork', OAK, False), moulding([(-.07, 5.32), (.0, 5.32), (.035, 5.36), (.0, 5.42), (-.07, 5.42)], path, 'oakwork', '#7c5230', False)]
    for i in range(34): x = -X + .07 + (2 * X - .14) * i / 33; out.append(lathe([(.03, 4.5), (.03, 4.58), (.018, 4.62), (.034, 4.78), (.02, 5.05), (.018, 5.2), (.03, 5.26), (.03, 5.33)], 8, 'oakwork', OAK, at=(x, f(x) - .035, 0)))
    for s in (-1, 1): out += [lathe([(.21, 0), (.21, .1), (.185, .12), (.2, .18), (.165, .24), (.165, 1.4), (.14, 3.5), (.16, 3.54), (.14, 3.58), (.18, 3.72), (.21, 3.74), (.21, 3.86)], 28, 'oakwork', OAK, at=(s * 1.15, f(1.15) - .18, 0)), box(.46, .46, .1, (s * 1.15, f(1.15) - .18, 0), 'oakwork', OAK, .01)]
    # organ: two towers, two fields, an oval in the middle
    y = -9.9; z = 4.36; W = 1.95; T = '#80562f'; out += [cuts(box(2 * W, 1.2, 1.1, (0, y - .6, z), 'oakwork', T, .01), .3, .3), box(2 * W + .1, .1, .1, (0, y - .02, z + 1.05), 'oakwork', T, .02)]
    for s in (-1, 1): out += [box(.1, .3, 2.7 if q > 1.1 else 1.9, (s * q, y - .1, z + 1.1), 'oakwork', T, .01) for q in (W - .05, 1.22, .2)] + [box(.84, .4, .26, (s * 1.57, y - .1, z + 3.75), 'oakwork', T, .03), box(.95, .46, .07, (s * 1.57, y - .1, z + 4.0), 'oakwork', T, .02)]
    for s in (-1, 1):
        P = [(s * (.2 + 1.02 * t), z + 2.85 - .35 * math.sin(pi * t) + .55 * t) for t in np.linspace(0, 1, 13)]; out.append(move(bar(P if s < 0 else P[::-1], .2, .12, 'oakwork', T), (0, y - .02, 0)))
        out += [move(leaf(.3, .16, 1.4, 0, 0, 0), (s * (.35 + .8 * t), y - .08, z + 2.95 - .35 * math.sin(pi * t) + .55 * t), (0, 0, 0)) for t in np.linspace(.1, .95, 5)]
        for o in out[-5:]: o.data.materials[0] = material('oakwork'); paint(o, T)
        for k in range(7): x = s * (1.30 + k * .09); out.append(pipe(x, y - .02, z + 1.15, 2.45 - abs(k - 3) * .07, .04))
        for k in range(11): t = (k + .5) / 11; out.append(pipe(s * (.24 + .94 * t), y - .02, z + 1.15, 1.75 - .35 * math.sin(pi * t) + .5 * t, .037))
    for k in range(5): out.append(pipe((k - 2) * .066, y - .03, z + 1.15, 1.15 - abs(k - 2) * .06, .028))
    out += [move(o, (0, y - .1, z + 2.72), None, (.55, 1, .7)) for o in cartouche('')[:2]]
    for o in out[-2:]: o.data.materials[0] = material('oakwork'); paint(o, T)
    # keys and bench
    out += [box(1.3, .5, .12, (0, y + .28, z + .72), 'oakwork', DK, .01), box(1.0, .16, .02, (0, y + .42, z + .85), 'ivory', (.75, .7, .58), .004), box(1.0, .16, .02, (0, y + .3, z + .92), 'ivory', (.75, .7, .58), .004), box(.62, .03, .36, (0, y + .08, z + 1.14), 'oakwork', T, .005, rot=(-.2, 0, 0)), box(1.2, .3, .05, (0, y + .86, z + .52), 'oakwork', T, .01)] + [box(.05, .28, .52, (s * .54, y + .86, z), 'oakwork', T, .005) for s in (-1, 1)]; return out
def pipe(x, y, z, h, r): return lathe([(.008, z), (r * .75, z + .22), (r, z + .24), (r, z + .245), (r * .6, z + .25), (r * .6, z + .27), (r, z + .28), (r, z + h), (r * .8, z + h)], 10, 'tin', (.62, .62, .60), at=(x, y, 0))
def entrance():
    """glazed inner doors to the porch"""
    y = -11.7; out = [box(.1, .12, 3.6, (s * .92, y, 0), 'oakwork', DK, .01) for s in (-1, 1)] + [box(1.9, .12, .14, (0, y, z), 'oakwork', DK, .01) for z in (2.45, 3.5)]
    for s in (-1, 1): out += [box(.86, .06, .95, (s * .435, y, .02), 'oakwork', OAK, .01), box(.09, .06, 1.5, (s * .05, y, .95), 'oakwork', OAK, .005), box(.09, .06, 1.5, (s * .82, y, .95), 'oakwork', OAK, .005), box(.86, .06, .1, (s * .435, y, 2.35), 'oakwork', OAK, .005), box(.68, .04, .035, (s * .435, y, 1.62), 'oakwork', OAK, 0), box(.035, .04, 1.4, (s * .435, y, .95), 'oakwork', OAK, 0), move(bar([(s * .435 + .3, .2), (s * .435 + .3, .8), (s * .435 - .3, .8), (s * .435 - .3, .2)], .05, .03, 'oakwork', DK, True), (0, y + .035, 0), (0, 0, pi)) if False else box(.6, .08, .6, (s * .435, y, .2), 'oakwork', DK, .02), box(.02, .1, .22, (s * .1, y + .02, 1.1), 'brass', GILT, .005)]
    out += [box(.012, .012, 1.4, (x, y, 0), 'iron', (.05, .05, .05), 0, rot=(0, q, 0)) for x in () for q in (.5, -.5)]; return out
def table():
    M = (.62, .60, .55); y = 9.7; out = [box(2.3, .85, .07, (0, y, CZ + .84), 'marblework', M, .015), box(2.15, .7, .06, (0, y, CZ + .78), 'marblework', M, .02), box(1.7, .12, .1, (0, y, CZ + .18), 'marblework', M, .01)]
    for s in (-1, 1): out += [box(.2, .62, .12, (s * .85, y, CZ), 'marblework', M, .02), box(.15, .44, .60, (s * .85, y, CZ + .12), 'marblework', M, .02, taper=(1.15, 1.2)), scroll(.1, 1.4, .18, (s * .85, y - .27, CZ + .66), s, 'marblework', M), scroll(.1, 1.4, .18, (s * .85, y - .29, CZ + .2), s, 'marblework', M)]
    # open Bible on a low desk, plain wooden cross
    b = y - .02; out += [box(.62, .34, .03, (0, b, CZ + .93), 'oakwork', DK, .005, rot=(.5, 0, 0))]
    for s in (-1, 1):
        V, F = [], []
        for j in range(5):
            for i in range(9): u = i / 8; h = .045 * math.sin(min(1, u * 2.4) * pi / 2) * (1 - .55 * u); V.append((s * u * .27, (j / 4 - .5) * .40, h + .012))
        for j in range(4):
            for i in range(8): a = j * 9 + i; F.append((a, a + 1, a + 10, a + 9) if s > 0 else (a, a + 9, a + 10, a + 1))
        o = mesh(V, F, 'page', (.72, .64, .46)); o.data.uv_layers.new(name='UV0').data.foreach_set('uv', np.array([((V[v][0] / .27 * .5 + .5), V[v][1] / .40 + .5) for f in F for v in f], 'f').ravel()); out.append(move(o, (0, b - .02, CZ + 1.02), (.5, 0, 0)))
        out.append(box(.29, .42, .035, (s * .14, b - .0, CZ + .965), 'leather', '#3a1c10', .008, rot=(.5, 0, 0)))
    out += [box(.055, .04, .62, (0, y + .26, CZ + .91), 'oakwork', '#3a2110', .005), box(.34, .04, .055, (0, y + .26, CZ + 1.3), 'oakwork', '#3a2110', .005), box(.2, .14, .05, (0, y + .26, CZ + .9), 'oakwork', '#3a2110', .005)]; return out
def panes():
    """glass: what lights the room by day. name -> (parts, strength)"""
    G = (1, 1, 1); g = {}
    def add(k, make, s): g[k] = (make, s)
    pl = lambda o, d: cuts(prism(o, .01, 'pane', G, 0, (0, d, 0)), .24, .5)
    D = [turn(wrap(pl(arched(0, 1.6, .22, 2.1, .62, 12), .55), cap), a) for a in (0, 90, 270)]; add('dome', D, 1.0); add('north', [turn(wrap(pl(arched(0, 1.6, .22, 2.1, .62, 12), .55), cap), 180)], .02)
    add('diag', [turn(wrap(pl(arched(0, 1.4, 5.55, 7.75, .22, 8), .62), ring), a) for a in (45, 135, 225, 315)], .55); k = CH.u(.98); add('choir', [wrap(pl(arched(c, 1.25, CZ + 2.35, CZ + 4.3, .16, 8), .4), CH) for c in (-k, k)], .7)
    add('west', [turn(wrap(pl(arched(0, 1.15, 4.0, 5.2, .2, 8), .4), CP), 90)], .6); add('east', [turn(wrap(pl(arched(0, 1.15, 4.0, 5.2, .2, 8), .4), CP), 270)], .12); add('door', [box(1.7, .01, 2.5, (0, -11.72, .97), 'pane', G, 0)], .25)
    top = ZD + HD * math.sin(math.acos(1.8 / RD)); L = lathe([(.90, top + 2.3), (.90, top + 3.75)], 32, 'pane', G); L.data.flip_normals(); add('lantern', [L], 1.0); z = 5.9 + CH_H * math.sin(math.acos(.52)); q = []
    for i in range(12):
        a = (i + .5) / 12 * tau; o = box(.62, .01, .75, (0, 0, 0), 'pane', G, 0); q.append(move(o, (.705 * CH.a * math.sin(a), CH.cy + .705 * CH.b * math.cos(a), z + .35), (0, 0, -math.atan2(math.sin(a) * CH.b, math.cos(a) * CH.a))))
    add('oval', q, .9); return g
def lead():
    """iron and lead across the windows"""
    out = []; I = (.03, .03, .035); bars = lambda x0, x1, z0, z1, nx, nz, d: [cuts(box(.022, .02, z1 - z0, (x0 + (x1 - x0) * i / nx, d, z0), 'iron', I, 0), 0, .4) for i in range(1, nx)] + [cuts(box(x1 - x0, .02, .022, ((x0 + x1) / 2, d, z0 + (z1 - z0) * i / nz), 'iron', I, 0), .24, 0) for i in range(1, nz)]
    for a in (0, 90, 180, 270): out += [turn(wrap(o, cap), a) for o in bars(-.8, .8, .22, 2.65, 4, 5, .5)]
    for a in (45, 135, 225, 315): out += [turn(wrap(o, ring), a) for o in bars(-.7, .7, 5.55, 7.9, 4, 6, .57)]
    k = CH.u(.98)
    for c in (-k, k): out += [wrap(o, CH) for o in bars(c - .62, c + .62, CZ + 2.35, CZ + 4.42, 4, 5, .36)]
    for a in (90, 270): out += [turn(wrap(o, CP), a) for o in bars(-.57, .57, 4.0, 5.35, 4, 4, .36)]
    return out
