"""What the street trades push, carry and drop. tools/assets/life/run.sh props.py  ->  public/models/life_props.glb
One node per thing, plain vertex colours; src/life/things.ts draws them all in one go. Shapes after reference/street-trades; sizes and colours inferred."""
import sys, os, random; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../street')); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
R = random.Random(7); U = lambda a, b: R.uniform(a, b)
OAK, ASH = '#6d4a2c', '#a98455'
F = lambda n, P, **k: finish(n, P, **{'rays': 8, **k})
H = dict(ground=False, low=0)
T = lambda pts, r, m, c, s=6, **k: tube(pts, r, s, m, c, **k)
def bread_long(n):      # a long loaf lying along +Y, held at the middle
    p = [T([(0, y, 0) for y in np.linspace(-.36, .36, 11)], lambda t: .046 * max(.12, math.sin(math.pi * (t * .94 + .03)) ** .33), 'crust', '#93693a', 10)]
    return F(n, p + [T([(-.026, -.27 + i * .1, .037), (0, -.235 + i * .1, .047), (.026, -.20 + i * .1, .037)], .007, 'crust', '#c9a873', 4) for i in range(6)], **H)
def wick(r0, r1, h, tint='#8a6236', rows=7, sq=1.):
    P = [lathe([(r0 * .98, 0), (r0, .01), (r1, h), (r1 - .012, h), (r0 - .012, .015), (0, .012)], 26, 'wicker', tint, rfn=lambda a, r, z: r * (1 + .012 * math.sin(a * 26 + z * 260)))]
    for i in range(rows): z = h * (i + .5) / rows; r = r0 + (r1 - r0) * z / h; P.append(lathe([(r + .001, z - .008), (r + .006, z), (r + .001, z + .008)], 22, 'wicker', tuple(c * (.8 if i % 2 else 1.1) for c in lin(tint))))
    P.append(T([(math.cos(a) * r1, math.sin(a) * r1, h) for a in np.linspace(0, tau, 22)[:-1]], .012, 'wicker', tint, closed=True)); return [move(p, scale=(1, sq, 1)) for p in P]
def bread_basket(n):    # worn on the back, loaves standing; origin at its foot, wearer at +Y
    P = wick(.17, .23, .55)
    for i in range(13): a, r = i * 2.4, .055 * math.sqrt(i) * .92; h = U(.60, .74); c, s = math.cos(a) * r, math.sin(a) * r; P.append(T([(c, s, .2), (c * 1.1, s * 1.1, .2 + h * .6), (c * 1.35, s * 1.35, .2 + h)], .042, 'crust', R.choice(['#8f6638', '#9c7444', '#7d552c']), 8))
    for s in (-1, 1): P.append(T(spline([(s * .13, .17, .50), (s * .15, .27, .52), (s * .16, .33, .35), (s * .15, .27, .12), (s * .12, .16, .08)], 4), .011, 'leather', '#3a2416'))
    return F(n, P)
def broom(n):           # birch besom: origin at the top of the shaft, twigs down -Z
    P = [T([(0, 0, 0), (0, 0, -1.30)], .0135, 'wood', ASH)]
    for i in range(40): a, r = i * 2.4, .006 * math.sqrt(i); c, s = math.cos(a) * r, math.sin(a) * r; P.append(T([(c, s, -1.18), (c * 1.7, s * 1.7, -1.42), (c * 2.9 + U(-.02, .02), s * 2.6, -U(1.62, 1.74))], .004, 'wood', R.choice(['#3d2716', '#4c321c', '#2e1c10']), 4, caps=False))
    return F(n, P + [lathe([(.046, z - .012), (.052, z), (.046, z + .012)], 12, 'wood', '#a88a50') for z in (-1.22, -1.30)], **H)
def lamp_pole(n):       # 2.3 m, brass head; origin at the foot
    return F(n, [T([(0, 0, 0), (0, 0, 2.05)], .013, 'wood', '#7a5a34'), lathe([(.013, 2.02), (.024, 2.05), (.024, 2.12), (.034, 2.16), (.034, 2.24), (.02, 2.30), (0, 2.31)], 12, 'brass', '#a07c42'), T(spline([(.02, 0, 2.2), (.06, 0, 2.24), (.07, 0, 2.31), (.04, 0, 2.33)], 4), .005, 'iron', '#222222', 5)], **H)
def wheel(r, w, at, spokes, tint, hub=.05):
    P = [lathe([(r - .035, -w / 2), (r - .008, -w / 2), (r - .008, w / 2), (r - .035, w / 2)], 30, 'paint', tint, close=True), lathe([(r - .009, -w / 2), (r, -w / 2), (r, w / 2), (r - .009, w / 2)], 30, 'iron', '#2a2a2a', close=True), lathe([(0, -w * 1.6), (hub * .6, -w * 1.6), (hub, 0), (hub * .6, w * 1.6), (0, w * 1.6)], 12, 'paint', tint)]
    P += [T([(math.cos(a) * hub * .8, math.sin(a) * hub * .8, 0), (math.cos(a) * (r - .02), math.sin(a) * (r - .02), 0)], w * .27, 'paint', tint, 5) for a in (tau * i / spokes for i in range(spokes))]; return [move(p, at, (0, pi / 2, 0)) for p in P]
def grinder(n):         # barrow standing: stone at 1.0 m over the origin, he works on the -Y side
    W = '#5b4630'; P = [box(.52, .06, .05, (0, -.12, .94), 'wood', W), box(.52, .30, .03, (0, .50, .93), 'wood', '#6e5334'), box(.16, .42, .025, (0, -.24, .10), 'wood', W, rot=(.16, 0, 0)), box(.3, .2, .12, (0, .50, .96), 'wood', '#4b3522')] + wheel(.36, .035, (0, .22, .42), 8, '#6e2c1c')
    for x in (-.24, .24): P += [box(.05, 1.25, .06, (x, .22, .62), 'wood', W), box(.055, .055, .98, (x, -.12, 0), 'wood', W), box(.05, .05, .90, (x, .66, 0), 'wood', W), T([(x, .72, .63), (x * 1.1, 1.15, .72)], .02, 'wood', W)]
    P += [lathe([(0, -.03), (.09, -.03), (.092, .03), (0, .03)], 22, 'china', '#8c867a', rot=(0, pi / 2, 0), at=(0, 0, 1.0)), T([(-.25, 0, 1.0), (.25, 0, 1.0)], .012, 'iron', '#444444'), lathe([(0, 1.24), (.05, 1.24), (.055, 1.36), (0, 1.41)], 12, 'tin', '#77736a'), T([(0, .06, .9), (0, .05, 1.3)], .008, 'iron', '#444444')]
    for y0, y1 in ((.36, .02), (-.13, -.09)): P.append(T([(.02, y0 + .2, .42), (.03, y1, 1.05)], .004, 'leather', '#20140c', 4))
    return F(n, P)
def glazier(n):         # frame of panes on the back; origin at the shoulders, wearer at +Y
    P = [T([(s * .26, 0, -.62), (s * .26, 0, .42)], .016, 'wood', OAK) for s in (-1, 1)] + [T([(-.28, 0, z), (.28, 0, z)], .014, 'wood', OAK) for z in (-.42, 0, .36)] + [box(.56, .22, .03, (0, -.10, -.60), 'wood', OAK)]
    P += [box(.50 - i * .04, .004, .86 - i * .07, (0, -.035 - i * .035, -.565), 'glass', ['#6f8a84', '#7d958d', '#86a097', '#7a938b'][i], 0) for i in range(4)]
    return F(n, P + [T(spline([(s * .15, .01, .1), (s * .15, .15, .17), (s * .16, .26, .02), (s * .16, .22, -.2), (s * .15, .03, -.30)], 4), .012, 'leather', '#3a2416') for s in (-1, 1)], **H)
import flowers   # how cut flowers and the milk can are made; its own dice, so that nothing after them changes
DICE = lambda k: random.Random(k)
def flower_tray(n):     # shallow basket held before the waist; origin: middle of the bottom
    P = wick(.22, .29, .13, rows=4, sq=.72)
    return F(n, P + flowers.tray(DICE(3)), **H)
def bouquet(n): return F(n, flowers.hand_bunch(DICE(4)), **H)
def flower_stand(n): return F(n, flowers.stand(DICE(7), OAK))    # stepped stand with zinc pails of flowers
def papers(n): return F(n, [box(.31, .23, .007, (U(-.006, .006), U(-.006, .006), i * .0078 - .05), 'paper', R.choice(['#cfc8b4', '#c5bda8', '#d6cfbd']), .002) for i in range(13)], **H)
def paper_one(n): return F(n, [box(.23, .008, .32, (0, 0, .03), 'paper', '#d2cbb8', .002), box(.19, .002, .05, (0, .006, .27), 'paper', '#26231f', 0), box(.10, .0025, .09, (.04, .0055, .10), 'paper', '#6d685e', 0)] + [box(.19, .0015, .006, (0, .0055, .05 + i * .012), 'paper', '#8f8a7e', 0) for i in range(16)], **H)
def milk_can(n):        # the grip is the origin
    return F(n, flowers.can(DICE(5)), **H)
def sack(n, tint='#5c4a34'):   # over the shoulders, long axis X
    return paintfn(F(n, [T([(x, -abs(x) * .12, .10 - x * x * .9) for x in np.linspace(-.42, .42, 9)], lambda t: .17 * max(.35, math.sin(math.pi * (t * .86 + .07)) ** .45), 'cloth', tint, 12, squash=(1, .85))], **H), lambda c, r: tuple(k * (.75 + .5 * fbm(c, 9)) for k in r))
def laundry(n):         # bundle of linen, tied
    return F(n, [sphere(.24, (0, 0, .20), 16, 'cloth', '#b8b4aa', (1.1, .9, .82)), sphere(.05, (0, 0, .41), 8, 'cloth', '#c4c0b5')] + [T(spline([(0, 0, .39), (math.cos(a) * .09, math.sin(a) * .09, .46), (math.cos(a) * .17, math.sin(a) * .17, .42)], 3), lambda t: .02 + .02 * t, 'cloth', '#c0bcb1', squash=(1, .35)) for a in (.4, 1.9, 3.5, 5.0)], **H)
def organ(n):           # barrel organ on one leg; he stands behind it (-Y), crank on his right
    B = '#3d2015'; P = [box(.58, .36, .46, (0, 0, .82), 'paint', B, .012), box(.62, .40, .03, (0, 0, 1.28), 'paint', '#54301e', .008), box(.62, .40, .03, (0, 0, .80), 'paint', '#54301e', .008), T([(0, 0, .8), (0, 0, 0)], .022, 'wood', OAK), box(.48, .012, .30, (0, .183, .90), 'paint', '#7c1f1c', 0)]
    for i in range(11): h = .12 + .13 * abs(math.sin(i * .62 + .3)); P.append(lathe([(0, 0), (.015, 0), (.015, h), (0, h + .01)], 8, 'brass', '#b08a45', at=(-.205 + i * .041, .197, .93)))
    return F(n, P)
def organ_crank(n): return F(n, [T([(-.05, 0, 0), (.02, 0, 0)], .009, 'iron', '#444444'), box(.012, .022, .12, (.02, 0, -.01), 'iron', '#333333', .003), T([(.02, 0, .10), (.09, 0, .10)], .013, 'wood', ASH)], **H)
def song_sheet(n): return F(n, [box(.19, .002, .27, (0, 0, 0), 'paper', '#d5cdb6', 0), box(.14, .001, .045, (0, -.0015, .20), 'paper', '#2a2420', 0)] + [box(.14, .001, .003, (0, -.0015, .02 + i * .0125), 'paper', '#6b655a', 0) for i in range(13)], **H)
def map_sheet(n):       # open plan .40 x .30
    P = [mesh([(-.20 + i * .10, (i % 2) * .008, -.15 + j * .15), (-.10 + i * .10, ((i + 1) % 2) * .008, -.15 + j * .15), (-.10 + i * .10, ((i + 1) % 2) * .008, j * .15), (-.20 + i * .10, (i % 2) * .008, j * .15)], [(0, 1, 2, 3)], 'paper', ['#d9cfae', '#d1c6a4', '#ddd4b6', '#cfc39f'][(i + j) % 4], smooth=False) for i in range(4) for j in range(2)]
    return F(n, P + [T([(-.19, -.004, U(-.12, .12)), (0, -.004, U(-.1, .1)), (.19, -.004, U(-.12, .12))], .0022, 'paper', c, 4) for c in ('#7a8f98', '#a05a4a', '#6a6a60', '#a05a4a')], **H)
def camera(n):          # plate camera on three legs with its dark cloth; lens to +Y; origin on the ground
    P = [box(.24, .05, .24, (0, .15, 1.24), 'wood', '#6b3a1f', .006), box(.27, .05, .27, (0, -.13, 1.22), 'wood', '#6b3a1f', .006), box(.20, .34, .02, (0, .02, 1.20), 'wood', OAK, .004), lathe([(0, 0), (.045, 0), (.045, .06), (.036, .06), (.034, .03), (0, .03)], 18, 'brass', '#b2904e', at=(0, .17, 1.36), rot=(-pi / 2, 0, 0))]
    for i in range(8): s = .115 - i * .002; P.append(box(s * 2, .012, s * 2, (0, .115 - i * .029, 1.36 - s), 'leather', '#241a16' if i % 2 else '#3a2a22', 0))
    for a in (pi / 2, pi / 2 + 2.1, pi / 2 - 2.1): P.append(T([(math.cos(a) * .05, math.sin(a) * .05, 1.20), (math.cos(a) * .42, math.sin(a) * .42, 0)], .017, 'wood', ASH))
    V, Q, k = [], [], 14
    for i in range(6):
        for j in range(k + 1): t = j / k * pi; e = i / 5; r = .20 + .06 * e + .02 * math.sin(j * 2.3 + i); V.append((math.cos(t) * r * 1.15, -.12 - e * .42, 1.36 + math.sin(t) * (.18 + .04 * e) - e * .02 - .30 * (1 - math.sin(t)) ** 1.5))
    Q = [(a, a + 1, a + k + 2, a + k + 1) for i in range(5) for a in range(i * (k + 1), i * (k + 1) + k)]
    return F(n, P + [mesh(V, Q, 'cloth', '#16151a')])
def pram(n):            # high-wheeled, hood towards the pusher (-Y); origin on the ground under the handle at 1.0 m
    y0 = .72; P = [move(lathe([(0, 0), (.16, .02), (.26, .12), (.30, .30), (.31, .31), (.29, .30), (.24, .12), (0, .06)], 24, 'paint', '#1d2b3a', smooth=2), (0, y0, .52), scale=(.78, 1.35, 1))]
    V = []
    for i in range(9):
        t = i / 8 * 1.575
        for j in range(13): a = j / 12 * pi; V.append((math.cos(a) * .245, y0 - .12 - math.sin(a) * math.sin(t) * .40 + (.02 if i % 2 else 0), .83 + math.sin(a) * math.cos(t) * .40 + (.012 if i % 2 else 0)))
    P.append(mesh(V, [(b, b + 1, b + 14, b + 13) for i in range(8) for b in range(i * 13, i * 13 + 12)], 'leather', '#15171c'))
    P += [move(sphere(.10, (0, 0, 0), 12, 'cloth', '#d7d2c6', (1, .8, .7)), (0, y0 - .13, .86)), sphere(.062, (0, y0 - .15, .93), 12, 'cloth', '#dcb59c'), box(.36, .52, .05, (0, y0 + .12, .80), 'cloth', '#cfc9ba', .02)]
    for s in (-1, 1): P += wheel(.30, .02, (s * .27, y0 - .24, .30), 12, '#5c1f1a', .025) + wheel(.23, .02, (s * .27, y0 + .30, .23), 12, '#5c1f1a', .022) + [T(spline([(s * .2, y0 - .40, .76), (s * .19, y0 - .60, .92), (s * .19, .02, 1.0)], 5), .010, 'iron', '#2a2a2a'), T(spline([(s * .25, y0 - .3, .34), (s * .22, y0, .50), (s * .25, y0 + .34, .30)], 5), .011, 'iron', '#2a2a2a')]
    return F(n, P + [T([(-.20, .02, 1.0), (.20, .02, 1.0)], .014, 'china', '#d9d3c4')])
def hoop(n): return F(n, [T([(0, math.cos(a) * .36, .372 + math.sin(a) * .36) for a in np.linspace(0, tau, 40)[:-1]], .012, 'wood', '#b48a4e', closed=True)], **H)
def hoop_stick(n): return F(n, [T([(0, 0, -.08), (0, 0, .34)], .009, 'wood', '#8a6638')], **H)
# from the underside of the brim outwards and up: lathe() faces outwards only for a profile that goes up
def hat_top(n): return F(n, [lathe([(.082, .004), (.13, .0), (.137, .008), (.128, .009), (.082, .012), (.079, .07), (.084, .14), (.078, .145), (0, .145)], 28, 'cloth', '#141416')], **H)
def hat_boater(n):      # sewn straw plait: the basket's weave, eight times finer
    o = F(n, [lathe([(.088, .002), (.15, .002), (.15, .007), (.088, .008), (.088, .074), (.082, .078), (0, .078)], 28, 'wicker', '#dccba0'), lathe([(.0895, .008), (.0905, .02), (.0895, .042)], 28, 'cloth', '#1f2433')], **H)
    uv = o.data.uv_layers['UV0'].data; w = [k for k, m in enumerate(o.data.materials) if m.name == 'wicker']
    for f in o.data.polygons:
        if f.material_index in w:
            for l in f.loop_indices: uv[l].uv *= 8
    return o
def hat_bowler(n): return F(n, [lathe([(.087, .004), (.12, .002), (.139, .015), (.136, .02), (.118, .01), (.088, .012), (.086, .04), (.08, .085), (.05, .117), (0, .125)], 28, 'cloth', '#1b1917', smooth=2)], **H)
def sausages(n):        # a string along -Y behind a running dog
    return F(n, [T(spline([(0, -.12 * i, 0), (.018 * (-1) ** i, -.12 * i - .055, -.02), (0, -.12 * i - .11, 0)], 4), lambda t: .019 * max(.25, math.sin(math.pi * min(1, max(0, t))) ** .4), 'meat', '#9a4632', 7) for i in range(7)], **H)
def satchel(n): return F(n, [box(.27, .09, .20, (0, 0, -.1), 'leather', '#5a3a22', .012), box(.275, .02, .13, (0, .045, -.03), 'leather', '#4a2e1a', .008)], **H)
def parcel(n): return F(n, [box(.30, .22, .16, (0, 0, 0), 'paper', '#9a7c50', .008), box(.304, .008, .164, (0, 0, -.002), 'cloth', '#d3c49c', 0), box(.008, .224, .164, (0, 0, -.002), 'cloth', '#d3c49c', 0)], **H)
def hatbox(n): return F(n, [lathe([(0, -.24), (.15, -.24), (.15, -.07), (.158, -.07), (.158, -.02), (0, -.02)], 24, 'paper', '#8c5f73'), T(spline([(-.13, 0, -.03), (0, 0, 0), (.13, 0, -.03)], 4), .005, 'cloth', '#c9b88c')], **H)
def stool_low(n): return F(n, [box(.32, .26, .03, (0, 0, .30), 'wood', OAK)] + [T([(sx * .12, sy * .09, .3), (sx * .15, sy * .12, 0)], .014, 'wood', OAK) for sx in (-1, 1) for sy in (-1, 1)])
def chair_mend(n):      # straw chair, the seat half done
    P = [T([(x, .19 * s, 0), (x, .19 * s, .44 if x > 0 else .92)], .016, 'wood', ASH) for x in (.18, -.18) for s in (-1, 1)] + [T([(-.18, -.19, z), (-.18, .19, z)], .011, 'wood', ASH) for z in (.62, .76, .88)] + [T([(-.18, s * .19, z), (.18, s * .19, z)], .010, 'wood', ASH) for z in (.18, .43) for s in (-1, 1)]
    return F(n, P + [T([(-.18, y, .435), (0, y, .425), (.18, y, .435)], .017, 'wicker', '#b79a5a' if i < 6 else '#7f8a4c', 5) for i, y in enumerate(np.linspace(-.17, .17, 9))])
def balloons(n):        # toy balloons on strings; origin: the hand
    P = []
    for i in range(11): a, h = i * 2.4, i / 10; r = .25 * math.sqrt(max(0, 1 - (h * 2 - .95) ** 2)) + .05; p = (math.cos(a) * r, math.sin(a) * r, 1.02 + h * .52); P += [sphere(.098 + (i * 7 % 4) * .006, p, 14, 'rubber', ['#55261f', '#5e2f25', '#4c2320', '#353c49', '#75634f'][i % 5], (1, 1, 1.1)), T([(0, 0, 0), (p[0], p[1], p[2] - .13)], .0016, 'cloth', '#cfc8b8', 3, caps=False)]
    return F(n, P, **H)
def stick(n): return F(n, [T([(0, 0, 0), (0, 0, .86)], .010, 'wood', '#4a2d1a')], **H)
def coco(n):            # marchand de coco: tall tin fountain on the back. reference/street-trades/1899-marchand-de-coco; wearer at +Y
    P = [lathe([(0, -.55), (.17, -.55), (.18, -.52), (.18, .22), (.19, .24), (.17, .30), (.09, .40), (.03, .46), (.025, .52), (.05, .55), (.03, .60), (0, .66)], 22, 'tin', '#8f8a7c'), box(.30, .02, .40, (0, -.178, -.22), 'cloth', '#7c1f1c', .01)] + [lathe([(.182, z), (.19, z + .02), (.182, z + .04)], 22, 'brass', '#a8823e') for z in (-.46, .16)]
    return F(n, P + [T(spline([(s * .10, .10, -.45), (s * .22, .20, -.42), (s * .24, .34, -.38)], 4), .012, 'brass', '#a8823e') for s in (-1, 1)] + [T(spline([(s * .13, .12, .1), (s * .14, .30, .14), (s * .15, .38, -.05), (s * .14, .16, -.3)], 4), .013, 'leather', '#33201a') for s in (-1, 1)], **H)
def statuettes(n):      # plaster seller's board, on the head. 1895-le-petit-marchand-de-statuettes
    P = [box(.86, .48, .025, (0, 0, .02), 'wood', ASH), lathe([(.10, 0), (.12, .015), (.10, .03)], 14, 'cloth', '#6a5a48')]
    for i in range(11): h = U(.20, .34); P.append(lathe([(0, 0), (.036, 0), (.036, .03), (.026, .04), (.032, h * .35), (.022, h * .5), (.034, h * .66), (.012, h * .82), (.022, h * .90), (0, h)], 12, 'china', R.choice(['#cfcabd', '#c4beb0', '#a8694a']), smooth=2, at=(-.36 + (i % 6) * .145, -.12 if i < 6 else .12, .045)))
    return F(n, P, **H)
def dog(kind):
    c, c2 = {'a': ('#8a6a45', '#d8cdb8'), 'b': ('#1f1b18', '#6a4a30'), 'c': ('#c9c2b2', '#5a4030')}[kind]
    body = lambda n: F(n, [T(spline([(0, .27, .02), (0, .18, 0), (0, 0, .005), (0, -.16, .015), (0, -.25, .03)], 4), lambda t: [.055, .088, .092, .080, .072, .04][min(5, int(t * 5.99))], 'fur', c, 12, squash=(.86, 1)), T(spline([(0, .22, .03), (0, .31, .10), (0, .34, .15)], 4), .058, 'fur', c, 10), sphere(.07, (0, .20, -.035), 10, 'fur', c2, (.8, 1, .9))], **H)
    head = lambda n: F(n, [sphere(.062, (0, .02, .02), 12, 'fur', c, (.95, 1.1, .95)), T([(0, .05, .008), (0, .115, -.005), (0, .15, -.008)], lambda t: .036 - .014 * t, 'fur', c2, 9), sphere(.013, (0, .158, .002), 7, 'leather', '#0d0b0a')] + [sphere(.0085, (s * .032, .066, .034), 7, 'china', '#120c08') for s in (-1, 1)] + [mesh([(s * .03, .012, .07), (s * .062, -.005, .06), (s * .078, .02, .012), (s * .055, .035, .03)], [(0, 1, 2, 3)], 'fur', tuple(x * .7 for x in lin(c))) for s in (-1, 1)], **H)
    leg = lambda n: F(n, [T(spline([(0, 0, .03), (0, -.012, -.09), (0, .01, -.19), (0, .006, -.265)], 4), lambda t: .036 - .020 * min(1, t * 1.6), 'fur', c, 8), sphere(.021, (0, .018, -.268), 8, 'fur', c2, (1, 1.4, .7))], **H)
    tail = lambda n: F(n, [T(spline([(0, 0, 0), (0, -.09, .05), (0, -.13, .14), (0, -.10, .20)], 4), lambda t: .018 - .010 * t, 'fur', c, 7)], **H)
    return [(f'dog_{kind}_{k}', f) for k, f in (('body', body), ('head', head), ('leg', leg), ('tail', tail))]
B = '#1a1816'
def cat_body(n): return F(n, [T(spline([(0, .16, .02), (0, .08, 0), (0, -.06, .005), (0, -.17, 0)], 4), lambda t: [.045, .056, .056, .054, .035][min(4, int(t * 4.99))], 'fur', B, 10, squash=(.85, 1))], **H)
def cat_head(n): return F(n, [sphere(.043, (0, .02, .01), 12, 'fur', B, (1.05, 1, .9)), sphere(.018, (0, .058, -.004), 8, 'fur', '#28231f')] + [mesh([(s * .012, .015, .045), (s * .042, .01, .038), (s * .036, .008, .078)], [(0, 1, 2)], 'fur', B) for s in (-1, 1)] + [sphere(.008, (s * .018, .054, .016), 7, 'china', '#9aa82a') for s in (-1, 1)], **H)
def cat_leg(n): return F(n, [T([(0, 0, .02), (0, -.006, -.08), (0, .008, -.155)], lambda t: .021 - .009 * t, 'fur', B, 7)], **H)
def cat_tail(n): return F(n, [T(spline([(0, 0, 0), (0, -.10, .03), (0, -.17, .12), (0, -.16, .22)], 4), .011, 'fur', B)], **H)
def pigeon(k):
    c = {'a': '#5d646e', 'b': '#8c8f94', 'c': '#4a3a34'}[k]
    return lambda n: F(n, [T(spline([(0, -.17, 0), (0, -.09, .012), (0, 0, .02), (0, .06, .04), (0, .085, .075), (0, .092, .098)], 3), lambda t: [.012, .036, .048, .046, .030, .019, .018][min(6, int(t * 6.99))], 'feather', c, 8), sphere(.019, (0, .096, .104), 7, 'feather', '#3a4650'), T([(0, .11, .102), (0, .134, .096)], .004, 'china', '#4a4038', 4), box(.05, .10, .006, (0, -.19, -.004), 'feather', '#2c3036', 0)] + [T([(s * .018, 0, -.02), (s * .02, .006, -.062)], .0035, 'rubber', '#a04a3a', 4) for s in (-1, 1)] + [sphere(.05, (s * .036, -.03, .02), 8, 'feather', '#777c85', (.28, 1.9, .72)) for s in (-1, 1)], **H)
def pigeon_fly(n): return F(n, [T([(0, -.20, 0), (0, -.09, .005), (0, .03, .01), (0, .10, .02), (0, .14, .025)], lambda t: [.012, .036, .044, .028, .017][min(4, int(t * 4.99))], 'feather', '#5d646e', 8)], **H)
def wing(n): return F(n, [mesh([(0, .05, 0), (.10, .055, .008), (.24, 0, .004), (.27, -.05, 0), (.15, -.07, 0), (0, -.075, 0)], [(0, 1, 2, 3, 4, 5)], 'feather', '#7a7f87'), mesh([(.10, -.066, .003), (.15, -.07, .003), (.27, -.05, .003), (.24, 0, .006)], [(0, 1, 2, 3)], 'feather', '#2f3338')], **H)
def sparrow(n): return F(n, [T([(0, -.07, .015), (0, -.03, .02), (0, .01, .03), (0, .03, .045)], lambda t: [.006, .021, .025, .018][min(3, int(t * 3.99))], 'feather', '#6a5038', 7), sphere(.015, (0, .034, .053), 7, 'feather', '#5a4634')], **H)
def coin_hat(n): return F(n, [lathe([(0, .02), (.08, .02), (.085, .09), (.14, .10), (.14, .105), (.08, .10), (.075, .03), (0, .028)], 20, 'cloth', '#2a2420')] + [lathe([(0, .03), (.012, .03), (.012, .033), (0, .033)], 8, 'brass', '#a06a3a', at=(U(-.05, .05), U(-.05, .05), .002)) for _ in range(6)])
def ladder(n): return F(n, [T([(s * .17, -1.3, 0), (s * .14, 1.3, 0)], .021, 'wood', ASH) for s in (-1, 1)] + [T([(-.16, y, 0), (.16, y, 0)], .014, 'wood', ASH) for y in np.linspace(-1.1, 1.1, 9)], **H)
def shovel(n): return F(n, [T([(0, 0, 0), (0, 0, -1.0)], .015, 'wood', ASH), box(.24, .02, .30, (0, 0, -1.28), 'iron', '#4a4844', .006)], **H)
ALL = [(f.__name__, f) for f in (bread_long, bread_basket, broom, lamp_pole, grinder, glazier, flower_tray, bouquet, flower_stand, papers, paper_one, milk_can, sack, laundry, organ, organ_crank, song_sheet, map_sheet, camera, pram, hoop, hoop_stick, hat_top, hat_boater, hat_bowler, sausages, satchel, parcel, hatbox, stool_low, chair_mend, balloons, stick, coco, statuettes, cat_body, cat_head, cat_leg, cat_tail, pigeon_fly, wing, sparrow, coin_hat, ladder, shovel)]
for k in 'abc': ALL += dog(k); ALL.append((f'pigeon_{k}', pigeon(k)))
ALL += [('sack_coal', lambda n: sack(n, '#1b1917')), ('sack_flour', lambda n: sack(n, '#b8b1a0'))]
if __name__ == '__main__':
    only = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []; reset(); out = []; setq(.7); total = 0
    for name, fn in ALL:
        if only and name not in only: continue
        o = fn(name); o.name = name; out.append(o); total += tris(o); print('NODE', name, tris(o))
    print('EXPORT total', total); export('artifacts/life/props.glb', out); pack('artifacts/life/props.glb', 'public/models/life_props.glb')
