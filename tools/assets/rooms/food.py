"""Food and small change for the café and the bakery, bite by bite.   run.sh food.py [table|bread]  -> public/models/food_{table,bread}.glb
Shapes from general knowledge of French bread of the 1890s (docs/SOURCES.md, Rooms). Blender axes; origin on the table or shelf."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(__file__), '../street')); from lib import *; import lib; from lib import _flat
CR = dict(gold=(.86, .60, .30), brown=(.62, .33, .12), dark=(.34, .15, .05), pale=(.95, .80, .54), flour=(.98, .94, .84), crumb=(.98, .93, .79), hole=(.80, .69, .50))
mixc = lambda a, b, t: tuple(x + (y - x) * max(0, min(1, t)) for x, y in zip(a, b)); n3 = lambda p, s: noise.noise(Vector(p) * s)
def body(axis, rad, col, u0=0., u1=1., nu=120, nv=48, torn=(False, False), depth=.006, crumb='crumb', mat='bread'):
    """a loaf as a tube: axis(u) -> centre, frame x, y; rad(u, a) -> radius; col(u, a, p). Cut ends show the crumb"""
    nu = max(8, int(nu * (u1 - u0) * lib.Q)); nv = seg(nv, 10); V = []; C = []; F = []
    for i in range(nu + 1):
        u = u0 + (u1 - u0) * i / nu; c, X, Y = axis(u)
        for j in range(nv): a = j / nv * tau; r = rad(u, a); p = c + X * (math.cos(a) * r) + Y * (math.sin(a) * r); V.append(p); C.append(col(u, a, p))
    for i in range(nu):
        for j in range(nv): k = (j + 1) % nv; F.append((i * nv + j, i * nv + k, (i + 1) * nv + k, (i + 1) * nv + j))
    for end, (u, t) in enumerate(((u0, torn[0]), (u1, torn[1]))):
        base = 0 if end == 0 else nu * nv; c, X, Y = axis(u); T = (axis(min(1, u + .01))[0] - axis(max(0, u - .01))[0]).normalized() * (-1 if end == 0 else 1); m = 11 if t else 2; prev = base
        for q in range(1, m + 1):
            f = 1 - q / m; s = len(V)
            for j in range(nv):
                a = j / nv * tau; r = rad(u, a) * f; p = c + X * (math.cos(a) * r) + Y * (math.sin(a) * r)
                if t: h = n3(p, 210) * .5 + n3(p, 95); p = p + T * (-depth * (1 - f * f) * .8 + (n3(p, 160) * .0035 + n3(p, 420) * .0016) * min(1, (1 - f) * 5)); V.append(p); C.append(mixc(CR[crumb], CR['hole'], (h - .05) * 2.4) if q > 1 else mixc(CR['gold'], CR[crumb], .55))
                else: V.append(p); C.append(col(u, a, p))
            for j in range(nv): k = (j + 1) % nv; a, b, d, e = prev + j, prev + k, s + k, s + j; F.append((a, e, d, b) if end == 0 else (a, b, d, e))
            prev = s
    o = mesh(V, F, mat, uvs=[[(V[c][0] * 2.2, V[c][1] * 2.2 + V[c][2] * 2.2) for c in f] for f in F]); a = o.data.color_attributes['Color']; a.data.foreach_set('color', np.array([[*c, 1] for c in C], 'f').ravel()); return o
B = dict(ao=.03, grime=0, low=0, var=.0, rays=24)
def rest(o):  # stand on the ground
    z = min(v.co.z for v in o.data.vertices); [setattr(v.co, 'z', v.co.z - z) for v in o.data.vertices]; return o
# ---- croissant: a triangle of dough rolled up, seven turns, bent; ends darkest
def croissant(n, u1=1., u0=0., R=.047, bow=2.25, big=1.):
    def axis(u): a = (u - .5) * 2 * bow / 2; c = Vector((math.sin(a) * R * 1.05, (math.cos(a) - .55) * R, 0)) * big; X = Vector((math.sin(a), math.cos(a), 0)); return c, X, Vector((0, 0, 1))
    def turn(u): t = abs(u - .5) * 2; k = t * 3.7 + .12; return k - math.floor(k), t
    def rad(u, a):
        f, t = turn(u); w = (1 - t ** 2.1) ** .75; r = (.0195 * w + .0052) * (1 - .10 * f ** 1.6 + .055 * math.exp(-((f - .06) / .07) ** 2)); p = (math.cos(a) * 3, math.sin(a) * 3, u * 22); r *= 1 + .05 * n3(p, .9) + .02 * n3(p, 3); return r * (1 - .22 * max(0, -math.sin(a)) ** 2) * big
    def col(u, a, p):
        f, t = turn(u); c = mixc(CR['gold'], CR['brown'], .25 + .8 * max(0, math.sin(a)) * (1 - f * .8) + .5 * n3(p, 90) + .35 * t); c = mixc(c, CR['pale'], max(0, f - .72) * 2.2); c = mixc(c, CR['dark'], max(0, t - .8) * 2.2 + max(0, n3(p, 160) - .25) * 1.3); return mixc(c, CR['brown'], max(0, -math.sin(a)) * .5)
    return finish(n, [rest(body(axis, rad, col, u0, u1, 220, 56, (u0 > 0, u1 < 1), .005))], **B)
# ---- long loaves: straight, with slanting cuts that opened in the oven
def long_loaf(n, L=.72, r=.036, cuts=7, u0=0., u1=1., seed=0, mat='bread'):
    axis = lambda u: (Vector(((u - .5) * L, .003 * math.sin(u * 5 + seed), 0)), Vector((0, 1, 0)), Vector((0, 0, 1)))
    def cut(u, a): # how open the crust is here
        if not cuts: return 0
        s = u * L; best = 0
        for i in range(cuts): c = L * (i + .62) / (cuts + .24); y = (a - pi / 2) * r; along = (s - c); d = along * .42 + y * .9; e = along * .9 - y * .42; best = max(best, math.exp(-(d / (r * .24)) ** 2) * max(0, 1 - (e / (L / cuts * .56)) ** 4))
        return best if math.sin(a) > -.1 else 0
    def rad(u, a): t = abs(u - .5) * 2; w = (1 - t ** 9) ** .5 if t < 1 else 0; k = cut(u, a); lip = k * (1 - k) * 4; q = (math.cos(a) * 2, math.sin(a) * 2, u * L * 30 + seed); return max(.0006, r * w * (1 - .2 * max(0, -math.sin(a)) ** 2 + .035 * n3(q, .8) + .012 * n3(q, 3) - .035 * k + .05 * lip * (1 if a > pi / 2 else .2)))
    def col(u, a, p): k = cut(u, a); t = abs(u - .5) * 2; c = mixc(CR['gold'], CR['brown'], .55 + .9 * n3(p, 34) + .35 * n3(p, 120)); c = mixc(c, CR['dark'], max(0, t - .86) * 3 + max(0, k * (1 - k) * 4 - .55) * .9); c = mixc(c, CR['pale'], k ** 1.5 * .95); return mixc(c, CR['flour'], max(0, n3(p, 55) - .12) * 1.2 * (1 if math.sin(a) < .3 else .35))
    return rest(body(axis, rad, col, u0, u1, int(L * 420), 48, (u0 > 0, u1 < 1), .012, mat=mat))
def fin(n, o): return finish(n, [o], **B)
# ---- round things: lathe with noise and cuts
def dome(n, R, H, cuts=(), flour=.5, seed=1, head=None, dark=.4):
    nr, nv = seg(60, 10), seg(120, 16); V = []; C = []; F = []
    for i in range(nr + 1):
        t = i / nr * pi
        for j in range(nv):
            a = j / nv * tau; rr = math.sin(t) ** .72 * R; z = H * .5 - math.cos(t) * H * .5 * (1 if t > pi / 2 else .92); d = Vector((math.cos(a), math.sin(a), 0)); w = 1 + .05 * n3((d.x * 2 + seed, d.y * 2, t), .9) + .012 * n3((d.x * 9, d.y * 9, t * 4), 1); p = d * rr * w; k = 0
            for (ca, off) in cuts: q = p.x * math.cos(ca) + p.y * math.sin(ca) - off; k = max(k, math.exp(-(q / (R * .062)) ** 2) * (1 - (p.length / R) ** 4) if t > pi / 2 else 0)
            z += k * (1 - k) * 4 * R * .035 - k * R * .02; p.z = z; V.append(p); q = max(0, n3(p, 24) + .25); c = mixc(CR['gold'], CR['brown'], dark + .9 * n3(p, 26) + .3 * n3(p, 90)); c = mixc(c, CR['dark'], max(0, k * (1 - k) * 4 - .5) * .9 + (max(0, .6 - t) if t < .6 else 0)); c = mixc(c, CR['flour'], flour * q * 1.5 * (1 - k)); C.append(mixc(c, CR['pale'], k ** 1.4))
    for i in range(nr):
        for j in range(nv): k = (j + 1) % nv; F.append((i * nv + j, i * nv + k, (i + 1) * nv + k, (i + 1) * nv + j))
    o = mesh(V, F, 'bread', uvs=[[(V[c][0] * 2.2, V[c][1] * 2.2 + V[c][2] * 2.2) for c in f] for f in F]); o.data.color_attributes['Color'].data.foreach_set('color', np.array([[*c, 1] for c in C], 'f').ravel()); return rest(o)
def roll(n): return finish(n, [dome(n, .037, .043, ((.5, 0),), .35, 3)], **B)
def round_loaf(n): return finish(n, [dome(n, .135, .105, ((0, -.045), (0, .045), (pi / 2, -.045), (pi / 2, .045)), .75, 7, dark=.55)], **B)
def brioche(n):      # fluted foot, its own small head
    p = dome(n, .037, .034, (), 0, 5, dark=.62); bend(p, lambda v: Vector((v.x, v.y, v.z)) * (1) if v.z > .024 else Vector((v.x * (1 + .055 * math.cos(math.atan2(v.y, v.x) * 12)) * (.72 + .28 * min(1, v.z / .024)), v.y * (1 + .055 * math.cos(math.atan2(v.y, v.x) * 12)) * (.72 + .28 * min(1, v.z / .024)), v.z))); h = dome(n, .0175, .026, (), 0, 9, dark=.95); return finish(n, [p, move(h, (.002, 0, .026))], **B)
# ---- buttered bread: half a long loaf, cut side up
def tartine(n, u1=1.):
    L = .15; r = .034; axis = lambda u: (Vector(((u - .5) * L, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1)))
    def rad(u, a): s = math.sin(a); lim = .004 / max(1e-3, s) if s > 0 else 9; return min(lim, r * (1 - .28 * max(0, -s) ** 2 + .03 * n3((math.cos(a) * 2, s * 2, u * 6), 1)))
    def col(u, a, p): return mixc(CR['crumb'], CR['hole'], (n3(p, 190) * .5 + n3(p, 90)) * 2.2) if math.sin(a) > .1 else mixc(CR['gold'], CR['brown'], .55 + .9 * n3(p, 34))
    P = [body(axis, rad, col, 0, u1, 150, 64, (True, u1 < 1), .004)]; w = L * u1; nx, ny = seg(44), seg(20); V = []; F = []
    for j in range(ny + 1):
        for i in range(nx + 1): x, y = i / nx, j / ny * 2 - 1; e = max(0, 1 - abs(y) ** 6) * max(0, 1 - abs(x * 2 - 1) ** 10); q = (x * w * 60, y * 2, 0); V.append((-L / 2 + .004 + x * (w - .007), y * (.029 + .002 * n3(q, .5)), .0034 + e ** .4 * (.0026 + .0011 * n3(q, 1.6) + .0006 * math.sin(x * w * 420 + y * 3))))
    F = [(j * (nx+1) + i, j * (nx+1) + i + 1, (j+1) * (nx+1) + i + 1, (j+1) * (nx+1) + i) for j in range(ny) for i in range(nx)]; P.append(mesh(V, F, 'butter', (.95, .86, .60))); o = finish(n, P, **B); return rest(o)
# ---- egg
def egg_prof(L=.056, R=.0218): return [(R * math.sin(t) * (1 + .12 * math.cos(t)), L / 2 - math.cos(t) * L / 2) for t in np.linspace(0, pi, 24)]
def egg(n, step=0):
    side = lambda o: rest(move(o, rot=(pi / 2 - .18, 0, .5)))
    if step == 0: o = lathe(egg_prof(), 40, 'cream', '#d9b48c', deg=180); paintfn(o, lambda c, t: mixc(t, (.42, .25, .14), max(0, n3(c, 700) - .3) * 1.4)); return finish(n, [side(o)], **B)
    p = [(r * .975, z) for r, z in egg_prof()]
    if step == 1: o = lathe(p, 40, 'china', '#fbf8f0', deg=180); bits = [move(sphere(.0045, segs=6, mat='cream', tint='#d9b48c', scale=(1, .8, .12)), (math.cos(a) * d, math.sin(a) * d, .0006), (0, 0, a)) for a, d in ((.3, .033), (1.1, .037), (2.5, .034), (3.6, .037), (4.4, .031), (5.5, .036), (5.9, .03))]; return finish(n, [side(o)] if n != 'egg_shells' else bits, **B)
    cut = {2: .64, 3: .36}[step] * .056; q = [(r, z) for r, z in p if z < cut]; R = q[-1][0]; o = [lathe(q + [(R * .985, cut + .0006), (R * .8, cut - .0008), (.0146, cut - .0012)], 40, 'china', '#fbf8f0', deg=70), lathe([(.0147, cut - .0013), (.012, cut - .0004), (.006, cut - .0016), (0, cut - .001)], 24, 'butter', (.93, .74, .24), deg=180)]; P = [move(x, rot=(-.35, 0, .4)) for x in o]; z = min(v.co.z for x in P for v in x.data.vertices); return finish(n, [move(x, (0, 0, -z)) for x in P], **B)
# ---- coins: bronze 5 and 10 centimes, silver 50 centimes and 1 franc, Ceres types of the Third Republic
def words(t, size, at, mat, tint, rot=0, depth=.00022):
    c = bpy.data.curves.new('t', 'FONT'); c.body = t; c.size = size; c.extrude = depth; c.align_x = 'CENTER'; c.align_y = 'CENTER'; c.resolution_u = 2; o = bpy.data.objects.new('t', c); bpy.context.scene.collection.objects.link(o); dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); v = [tuple(x.co) for x in me.vertices]; f = [tuple(p.vertices) for p in me.polygons]; bpy.data.objects.remove(o); return move(mesh(v, f, mat, tint, smooth=False), at, (0, 0, rot))
def coin(n, v, R, silver):
    m, t, d = ('nickel', (.80, .77, .70), (.36, .34, .30)) if silver else ('copper', (.42, .22, .11), (.13, .07, .04)); h = .0013 if silver else .0015; k = 16 if not silver else 14
    P = [lathe([(0, 0), (R * .9, 0), (R * .97, .0001), (R, .0003), (R, h - .0003), (R * .97, h), (R * .92, h), (R * .9, h - .00018), (R * .5, h - .00018), (0, h - .00018)], 56, m, t, deg=35)]; paintfn(P[0], lambda c, k: d if c.z > h * .5 and math.hypot(c.x, c.y) < R * .905 else k)
    P += [words({100: '1', 50: '50', 10: '10', 5: '5'}[v], R * (.95 if v in (100, 5) else .8), (0, R * .12, h - .0002), m, t), words('FRANC' if v == 100 else 'CENTIMES', R * .27, (0, -R * .42, h - .0002), m, t), words('1895', R * .2, (0, -R * .68, h - .0002), m, t)]
    P += [move(sphere(R * .025, segs=6, mat=m, tint=t, scale=(1, 1, .4)), (math.cos(a) * R * .84, math.sin(a) * R * .84, h - .0001)) for a in np.linspace(0, tau, 40)[:-1]]; o = finish(n, P, ao=.004, grime=.45, low=0, var=.1, rays=24); return o
def coins(n): return coin(n, int(n.split('_')[1]), {100: .0115, 50: .009, 10: .015, 5: .0125}[int(n.split('_')[1])], int(n.split('_')[1]) >= 50)
G = dict(table=[(f'croissant_{i}', lambda n, u=u: croissant(n, u)) for i, u in enumerate((1, .74, .5, .27))] + [(f'tartine_{i}', lambda n, u=u: tartine(n, u)) for i, u in enumerate((1, .76, .5, .25))] + [(f'egg_{i}', lambda n, i=i: egg(n, i)) for i in range(4)] + [('egg_shells', lambda n: egg(n, 1))] + [(f'coin_{v}', coins) for v in (100, 50, 10, 5)],
 bread=[('long', lambda n: fin(n, long_loaf(n))), ('long_torn_1', lambda n: fin(n, long_loaf(n, u1=.8))), ('long_torn_2', lambda n: fin(n, long_loaf(n, u1=.58))), ('long_torn_3', lambda n: fin(n, long_loaf(n, u1=.34))), ('fendu', lambda n: fin(n, long_loaf(n, .46, .052, 1, seed=4))), ('flute', lambda n: fin(n, long_loaf(n, .55, .025, 6, seed=9))), ('round', round_loaf), ('roll', roll), ('croissant', croissant), ('brioche', brioche)])
if __name__ == '__main__':
    arg = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    for g in (arg or G):
        reset(); out = []
        for name, fn in G[g]: out += lods(name, fn, (1, .3) if g == 'bread' else (1,))
        export(f'artifacts/rooms/food_{g}.glb', out); pack(f'artifacts/rooms/food_{g}.glb', f'public/models/food_{g}.glb')
