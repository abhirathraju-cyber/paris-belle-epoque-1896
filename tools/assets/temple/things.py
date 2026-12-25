"""Temple du Marais, inside: what people sit on, read by and leave about. All inferred (docs/TEMPLE.md)."""
from dress import *
IRON = (.035, .033, .032); BR = (.55, .36, .12); WAX = (.78, .70, .50); STRAW = (.42, .30, .13); r2 = random.Random(26)
FLAMES = []      # x, y, z, size
def candle(x, y, z, h=.16, r=.012, up=True):
    FLAMES.append((round(x, 3), round(y, 3), round(z + h + .012, 3), 1)); return [lathe([(0, z), (r, z), (r, z + h - .006), (r * .7, z + h), (0, z + h - .003)], 8, 'wax', WAX, at=(x, y, 0), deg=180), tube([(x, y, z + h - .003), (x + .001, y, z + h + .010)], .0012, 4, 'iron', IRON)] + ([lathe([(r, z + h * .75), (r * 1.35, z + h * .6), (r * 1.1, z + h * .35)], 6, 'wax', WAX, at=(x + .003, y, 0))] if up else [])
def bench(x0, x1, y, turned=0):
    """oak, facing +Y: seat .44, back .90, ledge for books behind"""
    L = x1 - x0; c = (x0 + x1) / 2; T = r2.choice(['#75502e', '#6b4626', '#7d5834']); out = [cuts(box(L, .36, .035, (0, .02, .42), 'oakwork', T, .006), .35, 0), cuts(move(box(L, .03, .26, (0, 0, 0), 'oakwork', T, .006), (0, -.17, .60), (.14, 0, 0)), .35, 0), cuts(box(L, .13, .022, (0, -.27, .80), 'oakwork', T, .004), .35, 0), cuts(box(L, .05, .035, (0, -.215, .88), 'oakwork', T, .01), .35, 0), cuts(box(L, .025, .08, (0, .0, .16), 'oakwork', T, .003), .35, 0)]
    for s in ([-1, 1] if L < 2 else [-1, 0, 1]):
        P = [(.21, 0), (.21, .06), (.15, .12), (.15, .34), (.21, .42), (-.14, .46), (-.2, .92), (-.25, .92), (-.19, .4), (-.19, .1), (-.25, .06), (-.25, 0)]; out.append(prism(P[::-1], .04, 'oakwork', T, .004, (s * (L / 2 - .02), 0, 0), (0, 0, pi / 2)))
    for k in range(int(L * 1.1)):
        if r2.random() < .45: out.append(move(box(.10, .145, .024, (0, 0, 0), 'leather', r2.choice(['#17110e', '#2a120e', '#101418']), .003), (r2.uniform(-L / 2 + .1, L / 2 - .1), -.275, .823), (0, 0, r2.uniform(-.5, .5))))
    for o in out: move(o, (c, y, 0), (0, 0, turned))
    return out
def chair(x, y, a, book=False):
    """church chair with a straw seat"""
    T = r2.choice(['#7a5430', '#694324', '#8a6338']); out = []
    for sx in (-1, 1): out += [tube([(sx * .17, .17, 0), (sx * .17, .165, .43)], .015, 6, 'oakwork', T), tube([(sx * .16, -.19, 0), (sx * .165, -.17, .43), (sx * .175, -.235, .88)], .015, 6, 'oakwork', T), tube([(sx * .17, .165, .17), (sx * .163, -.18, .17)], .009, 5, 'oakwork', T)]
    out += [tube([(-.17, .167, .22), (.17, .167, .22)], .009, 5, 'oakwork', T), tube([(-.162, -.182, .24), (.162, -.182, .24)], .009, 5, 'oakwork', T), box(.34, .10, .018, (0, -.225, .87), 'oakwork', T, .005), box(.32, .014, .06, (0, -.2, .64), 'oakwork', T, .004), box(.32, .014, .05, (0, -.215, .76), 'oakwork', T, .004)]
    V, F = [], []; n = 8
    for i in range(n + 1):
        for j in range(n + 1): u, v = i / n * 2 - 1, j / n * 2 - 1; V.append((u * .19, v * .185, .452 - .022 * (1 - u * u) * (1 - v * v) + .006 * abs(abs(u) - abs(v))))
    out.append(mesh(V, [(i * 9 + j, i * 9 + 9 + j, i * 9 + 10 + j, i * 9 + j + 1) for i in range(n) for j in range(n)], 'strawwork', STRAW)); out.append(moulding([(-.01, .425), (.004, .43), (.006, .445), (-.004, .455)], [(-.19, -.185), (.19, -.185), (.19, .185), (-.19, .185)], 'strawwork', STRAW))
    if book: out.append(move(box(.10, .145, .024, (0, 0, 0), 'leather', '#1c120d', .003), (.02, 0, .44), (0, 0, .6)))
    return [move(o, (x, y, 0), (0, 0, a)) for o in out]
def stand(x, y, z, h=1.45, k=3):
    out = [lathe([(.17, .0), (.17, .02), (.05, .05), (.018, .1), (.014, .5), (.024, .54), (.014, .58), (.012, h - .1), (.03, h - .06), (.012, h)], 12, 'iron', IRON, at=(x, y, z))]
    for i in range(k):
        q = (i - (k - 1) / 2) * .19; zz = z + h + (.09 if abs(q) < .05 else 0); out += [tube([(x, y, z + h - .1), (x + q * .6, y, z + h - .12), (x + q, y, z + h - .05), (x + q, y, zz)], .008, 6, 'iron', IRON), lathe([(0, zz - .005), (.045, zz), (.05, zz + .015), (.044, zz + .006), (.014, zz + .005), (.014, zz + .035)], 12, 'brass', BR, at=(x + q, y, 0))] + candle(x + q, y, zz + .02, r2.uniform(.09, .24), .013)
    return out
def stick(x, y, z, h=.26): return [lathe([(.075, 0), (.075, .012), (.05, .03), (.016, .05), (.022, .08), (.012, .11), (.026, .15), (.012, .18), (.016, h - .04), (.04, h - .02), (.042, h - .01), (.015, h - .005), (.015, h + .02)], 16, 'brass', BR, at=(x, y, z))] + candle(x, y, z + h, .22, .013)
def lustre(z=3.55):
    """hanging brass light under the dome, twelve candles in two tiers"""
    top = ZD + HD * math.sin(math.acos(1.8 / RD)) + 1.9; out = [lathe([(0, 0), (.04, .01), (.055, .05), (.15, .10), (.2, .2), (.2, .24), (.15, .34), (.05, .40), (.035, .46), (.07, .5), (.05, .56), (.035, .62), (.05, .72), (.1, .78), (.05, .84), (.03, .9), (.035, 1.1), (.06, 1.15), (.02, 1.22), (0, 1.24)], 28, 'brass', BR, at=(0, 0, z)), tube([(0, 0, z + 1.2 + (top - z - 1.2) * i / 8) for i in range(9)], .011, 6, 'iron', IRON)]
    for i in range(16): out.append(sphere(.024, (0, 0, z + 1.25 + i * .07), 6, 'iron', IRON, (1, .5, 1.4)))
    for n, R0, z0, a0, zz in ((8, .72, .48, 0, .52), (4, .40, .80, pi / 4, .92)):
        for i in range(n):
            a = tau * i / n + a0; c, s = math.cos(a), math.sin(a); P = spline([(r_ * c, r_ * s, z + h) for r_, h in ((.04, z0), (R0 * .35, z0 - .13), (R0 * .75, z0 - .16), (R0 * .98, z0 - .06), (R0, zz))], 5); out += [tube(P, .011, 6, 'brass', BR), lathe([(0, zz - .01), (.05, zz), (.058, zz + .02), (.05, zz + .008), (.016, zz + .005), (.02, zz + .03), (.016, zz + .05)], 12, 'brass', BR, at=(R0 * c, R0 * s, z))] + candle(R0 * c, R0 * s, z + zz + .03, r2.uniform(.12, .2), .012)
    return out
def bracket(x, y, z):
    """gas bracket: rose on the wall, swan-neck, globe. x, y: the flame"""
    a = math.atan2(x, y); d = Vector((math.sin(a), math.cos(a), 0)); p = Vector((x, y, z)); q = p + d * .42; f = lambda k, dz: p + d * k + Vector((0, 0, dz)); return [tube(spline([f(.44, -.22), f(.28, -.34), f(.08, -.30), f(0, -.14), f(0, -.05)], 6), .010, 8, 'brass', BR), move(lathe([(0, 0), (.06, 0), (.065, .015), (.03, .03), (0, .03)], 16, 'brass', BR), f(.42, -.22), (pi / 2, 0, -a)), lathe([(.015, -.08), (.05, -.06), (.055, -.045), (.012, -.04), (.008, .0)], 14, 'brass', BR, at=p), move(lathe([(.012, 0), (.02, .02), (.012, .03)], 6, 'brass', BR), f(.2, -.33), (pi / 2, 0, 0)), lathe([(.05, -.05), (.085, .0), (.095, .05), (.08, .11), (.055, .14)], 20, 'globe', (1, 1, 1), at=p, deg=180)]
def stove(x, y, a):
    out = [box(.5, .5, .04, (0, 0, 0), 'iron', (.05, .045, .04)), lathe([(.17, .10), (.2, .13), (.18, .17), (.185, .8), (.21, .83), (.2, .87), (.12, .93), (.08, .95)], 24, 'iron', IRON), box(.2, .05, .16, (0, -.18, .3), 'iron', (.02, .02, .02)), box(.16, .05, .08, (0, -.18, .55), 'iron', (.02, .02, .02))] + [tube([(.14 * sx, .14 * sy, .12), (.18 * sx, .18 * sy, .03)], .018, 6, 'iron', IRON) for sx in (-1, 1) for sy in (-1, 1)] + [tube(spline([(0, 0, .92), (0, 0, 1.6), (0, 0, 2.95), (0, .1, 3.1), (0, .62, 3.12)], 4), .06, 12, 'iron', IRON)]
    for z in (1.5, 2.3): out.append(lathe([(.06, z), (.068, z + .01), (.06, z + .025)], 14, 'iron', IRON))
    out += [move(lathe([(.09, 0), (.12, .24), (.125, .25), (.115, .24), (.085, .01)], 16, 'iron', (.06, .06, .06)), (.42, -.1, 0))] + [sphere(r2.uniform(.025, .045), (.42 + r2.uniform(-.06, .06), -.1 + r2.uniform(-.06, .06), .2 + r2.uniform(0, .05)), 5, 'iron', (.015, .015, .015)) for _ in range(14)]
    return [move(o, (x, y, 0), (0, 0, a)) for o in out]
def board(t, x, z, a, r=R - .19):
    """number board for the psalms, on the pier"""
    g = [box(.44, .03, .74, (0, -.015, 0), 'oakwork', DK, .006), box(.38, .012, .52, (0, -.036, .06), 'oakwork', (.012, .011, .01), .0), box(.5, .05, .04, (0, -.02, .74), 'oakwork', OAK, .008)] + words(t, .125, 0, .30, .044, 'paper', (.62, .56, .42)) + words('PSAUMES', .055, 0, .655, .034, 'paper', (.62, .56, .42)); q = math.radians(a); return [move(o, (r * math.sin(q), r * math.cos(q), z), (0, 0, -q)) for o in g]
def furniture():
    out = []
    for i, y in enumerate((2.7, 1.75, .8, -.15, -1.1, -2.05)):
        w = min(3.75, math.sqrt(max(0, 5.15 ** 2 - y * y)))
        for s in (-1, 1): e = .72 + r2.uniform(0, .05); out += bench(min(s * e, s * w), max(s * e, s * w), y + r2.uniform(-.03, .03), r2.uniform(-.012, .012))
    for s in (-1, 1):
        for i, (x, y) in enumerate(((4.55, 1.3), (4.7, .7), (4.65, .05), (4.6, -.65), (4.35, -1.3), (1.2, -3.15), (1.8, -3.1), (2.45, -3.0))):
            if r2.random() < .9: out += chair(s * x, y, (0 if abs(x) < 3 else s * .5) + r2.uniform(-.28, .28), r2.random() < .3)
    for x, y, a in ((-3.3, 9.6, -1.45), (-3.3, 10.4, -1.3), (3.3, 9.6, 1.45)): out += [move(o, (0, 0, CZ)) for o in chair(x, y, a)]
    for a in (90, 270):
        for u in (-1.9, -.65, .65, 1.9): p = CP(Vector((u, -.33, 0))); q = CP(Vector((u, -1, 0))) - p; b = bench(-.58, .58, 0); out += [turn(move(o, (p.x, p.y, PZ), (0, 0, math.atan2(-q.x, q.y))), a) for o in b]
    for x, y, z in ((-2.0, 7.9, CZ), (2.0, 7.9, CZ), (-3.05, 3.75, 0), (3.5, -2.9, 0), (-3.5, -2.9, 0), (-7.6, 1.15, PZ), (7.6, -1.15, PZ)): out += stand(x, y, z, 1.45 if z != CZ else 1.6, 3 if z != CZ else 5)
    out += stick(-.75, 9.75, CZ + .91) + stick(.75, 9.75, CZ + .91) + stick(-.45, -9.45, 5.3, .16) + stick(.45, -9.45, 5.3, .16) + lustre() + stove(-4.55, -3.3, math.radians(-54 + 180) + pi)
    # books, plate and candles by the entrance; alms box; mat
    out += [box(1.1, .5, .035, (-1.85, -7.2, .74), 'oakwork', OAK, .008)] + [box(.05, .05, .74, (-1.85 + sx * .48, -7.2 + sy * .18, 0), 'oakwork', OAK, .004) for sx in (-1, 1) for sy in (-1, 1)]
    for i in range(5):
        for k in range(r2.randint(2, 6)): out.append(move(box(.11, .15, .024, (0, 0, 0), 'leather', r2.choice(['#17110e', '#2a120e', '#101418', '#1c2414']), .003), (-2.2 + i * .15 + r2.uniform(-.01, .01), -7.15 + r2.uniform(-.02, .02), .776 + k * .025), (0, 0, r2.uniform(-.15, .15))))
    out += stick(-1.43, -7.25, .775, .12) + [box(.2, .18, .28, (2.28, -7.0, .95), 'oakwork', DK, .01), box(.07, .19, .012, (2.28, -7.0, 1.24), 'brass', BR, .002), box(.1, .1, .95, (2.28, -7.0, 0), 'oakwork', DK, .01), box(1.6, .9, .018, (0, -10.9, 0), 'strawwork', (.24, .17, .08), .004)]
    out += board('42|100|118', 0, 2.0, -31.8); return out
