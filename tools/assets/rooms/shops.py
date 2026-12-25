"""Fittings of the bakery and the tobacconist.   run.sh shops.py [names]  -> public/models/shop_fit.glb
Blender axes: +Y is the front, back against the wall at y = 0, origin on the floor. Layouts inferred from ordinary shops of the 1890s (docs/SOURCES.md, Rooms)."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(__file__), '../street')); from lib import *; import lib; from lib import _flat
CREAM, PALE, OAKD, BLK = '#cfc4a4', '#b9ad8c', '#7a5230', '#1b120c'; BR = '#d8c8a8'
def panel(w, h, at, mat='paintedWood', t=CREAM, d=.03, st=.07, field=None):
    x, y, z = at; P = [box(w, d, st, (x, y + d / 2, z), mat, t, .003), box(w, d, st, (x, y + d / 2, z + h - st), mat, t, .003), box(st, d, h - 2 * st, (x - w / 2 + st / 2, y + d / 2, z + st), mat, t, .003), box(st, d, h - 2 * st, (x + w / 2 - st / 2, y + d / 2, z + st), mat, t, .003)]
    P += [box(w - 2 * st, d * .35, h - 2 * st, (x, y + d * .18, z + st), mat, field or t, 0), box(w - 2 * st - .07, d * .3, h - 2 * st - .07, (x, y + d * .5, z + st + .035), mat, field or t, .012)]; return P
def cornice(L, at, mat, t, k=1., D=.0):
    p = [(0, 0), (.02, 0), (.02, .05), (.035, .06), (.05, .09), (.085, .12), (.1, .13), (.1, .16), (0, .165), (-.2, .165)]; m = moulding([(a * k, b * k) for a, b in p], [(-L / 2, 0), (L / 2, 0), (L / 2, .17 + D), (-L / 2, .17 + D)], mat, t); return move(m, at)
fin = lambda n, P, **k: finish(n, P, **{**dict(ao=.3, grime=.22, wear=.06), **k})
# ---- door leaf: hinge on the left (x = 0), opens inwards; seen from both sides. Glass above, panel below
def door(n, w=.95, h=2.40):
    t = '#3a2412'; D = .042; s = .1; P = [box(s, D, h, (s / 2, 0, 0), 'paintedWood', t, .004), box(s, D, h, (w - s / 2, 0, 0), 'paintedWood', t, .004)] + [box(w - 2 * s, D, q, (w / 2, 0, z), 'paintedWood', t, .004) for z, q in ((0, .2), (.78, .12), (h - .11, .11))]
    P += [box(w - 2 * s, .014, .6, (w / 2, 0, .19), 'paintedWood', t, 0), box(w - 2 * s - .1, .032, .48, (w / 2, 0, .25), 'paintedWood', t, .012), box(w - 2 * s, .005, h - 1.0, (w / 2, 0, .895), 'glass', (1, 1, 1), 0)]
    for y in (-1, 1): P += [moulding([(0, 0), (-.012, 0), (-.004, .012)], [(s, 0), (w - s, 0), (w - s, h - 1.01), (s, h - 1.01)], 'paintedWood', t) and None]
    for y in (-1, 1): P += [box(.05, .003, .2, (w - .05, y * .0225, .93), 'brass', BR, .001), tube(spline([(w - .05, y * .024, 1.02), (w - .05, y * .06, 1.02), (w - .07, y * .066, 1.02), (w - .16, y * .064, 1.01)], 5), .0085, 10, 'brass', BR), lathe([(0, 0), (.017, 0), (.015, .006), (0, .008)], 16, 'brass', BR, at=(w - .05, y * .023, 1.02), rot=(-pi / 2 * y, 0, 0)), box(w - .08, .002, .14, (w / 2, y * .022, .03), 'brass', '#a89468', 0)]
    P += [lathe([(.008, 0), (.009, .1), (.004, .108)], 10, 'iron', '#2a2622', at=(-.004, -.02, z)) for z in (.25, 1.2, 2.1)]
    return fin(n, P, ground=False)
def bell(n):  # on a coiled spring; origin at the wall plate, hangs forward
    P = [box(.05, .006, .09, (0, .003, -.045), 'iron', b=.002)]; co = [(0, .012 + .0003 * i, 0) for i in range(3)] + [((.004 + .021 * i / 60) * math.sin(i * .5), .03 + .05 * i / 60, (.004 + .021 * i / 60) * math.cos(i * .5)) for i in range(60)] + [(0, .13, .02), (0, .17, 0), (0, .175, -.03)]; P.append(tube(co, .0018, 6, 'steel'))
    P.append(lathe([(.006, -.028), (.012, -.03), (.018, -.04), (.021, -.06), (.03, -.078), (.034, -.082), (.031, -.081), (.019, -.062), (.015, -.042), (0, -.034)], 24, 'brass', BR, at=(0, .175, 0))); P.append(sphere(.0055, (0, .175, -.079), 8, 'iron')); return fin(n, P, ground=False, low=0, ao=.05)
def wall_panel(n, h=.92):  # one metre of dado
    P = panel(.985, h - .2, (0, 0, .13), d=.024, st=.09) + [box(1, .03, .13, (0, .015, 0), 'paintedWood', PALE, .004), box(1, .026, .07, (0, .013, h - .07), 'paintedWood', CREAM, 0), moulding([(0, 0), (.02, .004), (.03, .016), (.034, .03), (.028, .042), (0, .046)], [(-.5, 0), (.5, 0), (.5, .02), (-.5, .02)], 'paintedWood', CREAM)]; move(P[-1], (0, .006, h)); return fin(n, P, ao=.2)
def crown(n):  # one metre of cornice, top at z = 0
    return fin(n, [cornice(1.0, (0, -.17, -.21), 'paintedWood', CREAM, 1.25)], ground=False, low=0, ao=.15)
# ---- the bakery
def bake_counter(n, L=3.1):
    D = .58; H = .93; P = [box(L - .04, D - .08, .1, (0, 0, 0), 'paintedWood', '#4a3c2c', .004), box(L, D, H - .1, (0, 0, .1), 'paintedWood', CREAM, .004)]; k = 5; w = (L - .1) / k
    for i in range(k): P += panel(w - .05, H - .24, (-L / 2 + .05 + w * (i + .5), D / 2, .15), field='#d9d0b4')
    for i in range(k + 1): x = -L / 2 + .05 + w * i; P += [box(.05, .04, H - .12, (x, D / 2 + .015, .1), 'paintedWood', PALE, .006)]
    P += [tube([(-L / 2 + .02, D / 2 + .037, z), (L / 2 - .02, D / 2 + .037, z)], .003, 6, 'gilt') for z in (.16, H - .1)]; P.append(box(L + .1, D + .12, .032, (0, .02, H), 'marble', '#f4f1ea', .008, segs=3))
    P += [tube([(-L / 2 + .1, D / 2 + .03, H + .15), (L / 2 - 1.1, D / 2 + .03, H + .15)], .007, 8, 'brass', BR)] + [lathe([(.012, H + .03), (.007, H + .045), (.006, H + .145), (.01, H + .15), (0, H + .165)], 12, 'brass', BR, at=(x, D / 2 + .03, 0)) for x in np.linspace(-L / 2 + .1, L / 2 - 1.1, 4)]
    return fin(n, P)
def bread_rack(n, L=4.4):  # long loaves stand upright between brass rails; round ones on the shelf above
    P = [box(L, .03, 2.45, (0, .015, 0), 'varnish', '#8a5f38', 0), box(L, .42, .34, (0, .21, 0), 'varnish', '#6a4526', .006), box(L, .36, .03, (0, .18, 1.52), 'varnish', '#7a5230', .005), box(L, .30, .03, (0, .15, 1.98), 'varnish', '#7a5230', .005)]
    k = 5; w = L / k
    for i in range(k): P += panel(w - .04, .27, (-L / 2 + w * (i + .5), .42, .04), 'varnish', '#7a5230', d=.02, st=.045)
    for i in range(k + 1): x = min(max(-L / 2 + w * i, -L / 2 + .025), L / 2 - .025); P += [box(.04, .36, 2.1, (x, .18, .34), 'varnish', '#6a4526', .005), lathe([(.02, 0), (.026, .02), (.016, .05), (.016, 1.08), (.024, 1.13), (.024, 1.16)], 12, 'varnish', '#7a5230', at=(x, .385, .34))]
    for z in (.62, 1.12): P += [tube([(-L / 2, .37, z), (L / 2, .37, z)], .009, 8, 'brass', BR)]
    P += [cornice(L + .02, (0, .22, 2.38), 'varnish', '#6a4526', 1.2, .05)]; return fin(n, P)
def trough(n):  # wicker tray for rolls
    V = []; w, d, h = .52, .34, .11; P = []
    def ring(z, k): return [(math.copysign(abs(math.cos(a)) ** .35, math.cos(a)) * w / 2 * k, math.copysign(abs(math.sin(a)) ** .35, math.sin(a)) * d / 2 * k, z + .003 * math.sin(a * 24)) for a in np.linspace(0, tau, seg(72, 20) + 1)[:-1]]
    for i in range(8): P.append(tube(ring(.008 + i * .013, .9 + .012 * i), .0072, 6, 'wicker', ('#c79a5c', '#b5884c')[i % 2], closed=True))
    P += [box(w * .9, d * .9, .008, (0, 0, .002), 'wicker', '#b5884c', 0), tube(ring(h + .004, 1.0), .011, 8, 'wicker', '#a87a40', closed=True)]; return fin(n, P, ao=.08)
def balance(n):  # Roberval scales with two brass pans and weights
    P = [box(.42, .17, .05, (0, 0, .015), 'marble', '#e8e4dc', .006), box(.36, .13, .075, (0, 0, .065), 'iron', '#5a1a14', .012), box(.03, .02, .06, (0, .0, .14), 'brass', BR, .003)] + [sphere(.012, (x, y, .008), 8, 'iron') for x in (-.18, .18) for y in (-.06, .06)]
    for s in (-1, 1): P += [tube([(s * .14, 0, .14), (s * .14, 0, .19)], .006, 8, 'brass', BR), tube([(s * .14 + a * .06, b * .06, .19) for a, b in ((-1, 0), (1, 0))], .005, 6, 'brass', BR), tube([(s * .14, -.06, .19), (s * .14, .06, .19)], .005, 6, 'brass', BR), lathe([(0, .2), (.07, .197), (.102, .21), (.108, .218), (.104, .219), (.07, .2), (0, .203)], 36, 'brass', BR, at=(s * .14, 0, 0))]
    P += [lathe([(0, 0), (r, 0), (r, r * 1.6), (r * .4, r * 1.8), (r * .35, r * 2.2), (r * .55, r * 2.5), (0, r * 2.8)], 18, 'brass', BR, at=(x, -.01, .204)) for x, r in ((.1, .02), (.155, .016), (.185, .011))]; return fin(n, P, ao=.08)
def stand(n):  # window stand: two glass shelves on brass
    L = 1.6; P = []
    for z, d in ((.16, .3), (.42, .2)): P += [box(L, d, .008, (0, 0, z), 'glass', b=0), tube([(-L / 2, d / 2, z + .02), (L / 2, d / 2, z + .02)], .004, 6, 'brass', BR)]
    for x in (-L / 2 + .06, L / 2 - .06): P += [tube([(x, 0, 0), (x, 0, .5)], .008, 10, 'brass', BR), lathe([(0, 0), (.05, 0), (.045, .01), (.012, .02), (0, .03)], 20, 'brass', BR, at=(x, 0, 0)), sphere(.014, (x, 0, .505), 12, 'brass', BR)] + [tube([(x, -d / 2, z - .005), (x, d / 2, z - .005)], .005, 6, 'brass', BR) for z, d in ((.16, .3), (.42, .2))]
    return fin(n, P, ao=.08)
def sack(n):  # flour
    def r(a, R, z): return R * (1 + .07 * noise.noise(Vector((math.cos(a) * 1.6, math.sin(a) * 1.6, z * 3))) + .02 * math.sin(a * 9 + z * 8) * (z > .55))
    o = lathe([(0, 0), (.2, .0), (.255, .04), (.27, .2), (.262, .42), (.235, .6), (.16, .7), (.09, .735), (.085, .76), (.13, .81), (.12, .83), (.06, .8), (0, .79)], 40, 'canvas', '#d8d0bc', smooth=4, rfn=r, deg=180); return fin(n, [o, tube([(.092 * math.cos(a), .092 * math.sin(a), .745 + .003 * math.sin(a * 3)) for a in np.linspace(0, tau, 24)[:-1]], .006, 6, 'loose', '#8a7448', closed=True)], ao=.15, var=.12)
# ---- the tobacconist
def tab_counter(n, L=2.9):
    D = .62; H = .98; t = '#5a3318'; P = [box(L - .04, D - .08, .1, (0, 0, 0), 'varnish', BLK, .004), box(L, D, H - .1, (0, 0, .1), 'varnish', t, .004)]; k = 4; w = (L - .1) / k
    for i in range(k): P += panel(w - .06, H - .25, (-L / 2 + .05 + w * (i + .5), D / 2, .15), 'varnish', t)
    for i in range(k + 1): x = -L / 2 + .05 + w * i; P.append(lathe([(.02, .1), (.03, .13), (.018, .17), (.024, .4), (.018, .7), (.03, .76), (.03, H)], 14, 'varnish', t, at=(x, D / 2 + .018, 0)))
    P += [box(L + .1, D + .12, .034, (0, .02, H), 'varnish', '#6b3f1e', .01, segs=3), box(L - 1.2, .3, .004, (-.55, .1, H + .035), 'leather', '#2f3a24', 0)]
    x0 = L / 2 - .55; P += [box(.9, .36, .012, (x0, .08, H + .034), 'varnish', t, .003), box(.9, .36, .006, (x0, .08, H + .19), 'glass', b=0), box(.9, .004, .15, (x0, .258, H + .042), 'glass', b=0)] + [tube([(x0 + a, .08 + b, H + .04), (x0 + a, .08 + b, H + .195)], .006, 6, 'brass', BR) for a in (-.445, .445) for b in (-.175, .175)] + [tube([(x0 - .45, .258, H + .196), (x0 + .45, .258, H + .196)], .006, 6, 'brass', BR)]
    return fin(n, P)
def tab_wall(n, L=4.4):  # drawers below, pigeonholes, shelves for boxes above
    t = '#5a3318'; P = [box(L, .02, 2.5, (0, .01, 0), 'varnish', '#4a2a14', 0), box(L, .4, .08, (0, .2, 0), 'varnish', BLK, .004), box(L + .03, .44, .03, (0, .22, .86), 'varnish', '#6b3f1e', .006)]; k = 9; w = L / k
    for i in range(k):
        for j in range(4): z = .09 + j * .19; x = -L / 2 + w * (i + .5); P += [box(w - .012, .39, .178, (x, .2, z), 'varnish', t, .004), box(w - .07, .006, .13, (x, .397, z + .024), 'varnish', '#6b3f1e', .003), lathe([(0, 0), (.011, 0), (.006, .008), (.013, .02), (.011, .027), (0, .03)], 12, 'brass', BR, at=(x, .4, z + .05), rot=(-pi / 2, 0, 0)), box(.07, .003, .03, (x, .4, z + .1), 'enamel', '#ece6d4', 0)]
    for z in (1.2, 1.5, 1.8, 2.1): P.append(box(L, .27, .018, (0, .135, z), 'varnish', t, .003))
    for i in range(6): x = min(max(-L / 2 + L / 5 * i, -L / 2 + .015), L / 2 - .015); P.append(box(.026, .28, 1.55, (x, .14, .89), 'varnish', t, .003))
    P += [cornice(L + .02, (0, .13, 2.42), 'varnish', t, 1.2, .02)]; return fin(n, P)
def lighter(n):  # the little gas flame kept burning for smokers
    P = [lathe([(0, 0), (.05, 0), (.052, .008), (.036, .02), (.014, .035), (.011, .08), (.018, .1), (.022, .13), (.012, .16), (.008, .2), (.005, .235), (0, .236)], 28, 'brass', BR), tube(spline([(0, -.03, .01), (0, -.12, .008), (.03, -.24, .006), (.02, -.4, .006)], 6), .006, 8, 'rubber'), box(.02, .003, .012, (0, .018, .115), 'brass', BR, .001)]
    f = lathe([(0, .238), (.0035, .244), (.0045, .254), (.0028, .27), (0, .284)], 12, 'flame', deg=180); return fin(n, [*P, f], ao=.05)
def jar(n):  # stoneware tobacco jar
    P = [lathe([(0, 0), (.062, 0), (.068, .01), (.072, .05), (.07, .13), (.06, .165), (.057, .172), (.063, .18), (.062, .188), (0, .19)], 36, 'china', '#8a5a34'), lathe([(.06, .188), (.05, .2), (.02, .212), (.01, .218), (.017, .232), (.012, .242), (0, .245)], 30, 'china', '#6a4024')]
    paintfn(P[0], lambda c, k: (.72, .66, .5) if .055 < c.z < .125 and c.y > .02 else k); return fin(n, P, ao=.06)
def pipe(n, clay=False):  # lies on its side, bowl up
    m, t = ('china', '#efe9dc') if clay else ('varnish', '#5a2a12'); k = .8 if clay else 1; P = [lathe([(0, 0), (.012 * k, .002), (.0175 * k, .012), (.0185 * k, .028), (.0165 * k, .044), (.0125 * k, .044), (.0125 * k, .02), (0, .014)], 24, m, t), tube(spline([(0, .008, .009), (0, .04, .016), (0, .08, .026)] + ([(0, .2, .032)] if clay else [(0, .1, .03)]), 6), (lambda i: .0062 - .003 * i) if clay else .0068, 10, m, t)]
    if not clay: P += [tube([(0, .095, .029), (0, .104, .031)], .0074, 10, 'nickel'), tube(spline([(0, .1, .03), (0, .135, .035), (0, .165, .032)], 5), .0048, 10, 'enamel', '#100c0a')]
    return fin(n, P, ao=.02, low=0)
def news_rack(n):  # slanting shelves with a rail, for papers
    t = '#5a3318'; L = 1.3; P = [box(.03, .34, 1.45, (s * L / 2, .17, 0), 'varnish', t, .004) for s in (-1, 1)] + [box(L, .02, 1.45, (0, .01, 0), 'varnish', '#4a2a14', 0)]
    for z in (.35, .72, 1.09): P += [box(L, .3, .014, (0, .18, z), 'varnish', t, .002, rot=(-.62, 0, 0)), tube([(-L / 2, .31, z - .055), (L / 2, .31, z - .055)], .006, 8, 'brass', BR)]
    return fin(n, P)
G = dict(door=door, bell=bell, wall_panel=wall_panel, crown=crown, bake_counter=bake_counter, bread_rack=bread_rack, trough=trough, balance=balance, stand=stand, sack=sack, tab_counter=tab_counter, tab_wall=tab_wall, lighter=lighter, jar=jar, pipe=pipe, pipe_clay=lambda n: pipe(n, True), news_rack=news_rack)
if __name__ == '__main__':
    arg = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []; reset(); out = []
    for k in (arg or G): o = G[k](k); out.append(o); print('NODE', k, len(o.data.polygons))
    export('artifacts/rooms/shop_fit.glb', out); pack('artifacts/rooms/shop_fit.glb', 'public/models/shop_fit.glb')
