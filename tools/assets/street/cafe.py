"""Café kit: terrace, tableware, awnings, interior.   run.sh cafe.py [group ...]  groups: terrace ware awning inside -> public/models/cafe_<group>.glb
Seen in reference/cafe-terraces (1895 PH155, PH154; Mollard 1896): bentwood chairs with cane seats, thin round marble tables on three iron feet, plain wooden tables with straw stools."""
import sys, os; sys.path.insert(0, os.path.dirname(__file__)); from lib import *; import lib; from lib import _flat
IRON, BENT, CHINA = '#1c2420', '#54301a', '#f4f1e8'
def marbletop(shape, z=.703, t=.02):
    if shape == 'round': return [lathe([(.0, z), (.15, z), (.286, z), (.296, z + .004), (.3, z + t * .5), (.296, z + t - .004), (.288, z + t), (.2, z + t), (.1, z + t), (0, z + t)], 56, 'marble', deg=50)]
    return [box(1.0, .58, t, (0, 0, z), 'marble', b=.005, segs=3)]
def splitdisc(o): o.data.uv_layers.remove(o.data.uv_layers['UV0']); return o
def table_round(n):
    P = marbletop('round'); splitdisc(P[0])
    P += [lathe([(.125, .703), (.125, .697), (.03, .69), (.022, .68), (.016, .66), (.0135, .62), (.0135, .42), (.02, .405), (.024, .395), (.02, .385), (.015, .37), (.017, .31), (.026, .29), (.032, .275), (.032, .235), (.02, .222), (.012, .205), (0, .2)][::-1], 20, 'iron', IRON, smooth=None, deg=50)]
    leg = tube(spline([(.022, 0, .262), (.07, 0, .285), (.14, 0, .235), (.2, 0, .12), (.255, 0, .03), (.29, 0, .013), (.302, 0, .022)], 6), lambda t: .0125 - .003 * t, 8, 'iron', IRON, squash=(1.25, .75), up=(0, 0, 1))
    foot = sphere(.014, (.292, 0, .0125), 10, 'iron', IRON, (1.3, 1, .85)); curl = tube(spline([(.03, 0, .245), (.075, 0, .2), (.12, 0, .195), (.13, 0, .225), (.108, 0, .235)], 5), .006, 6, 'iron', IRON)
    P += radial([leg, foot] + ([curl] if lib.Q > .4 else []), 3, start=.5); return finish(n, P, wear=.05, grime=.3)
def table_square(n):
    P = marbletop('square')
    for s in (-1, 1):   # two cast-iron trestles, as in the interiors
        x = .33 * s; P += [tube(spline([(x, -.245, .012), (x, -.2, .035), (x, -.09, .2), (x, -.035, .36), (x, -.1, .55), (x, -.2, .688)], 7), .0125, 8, 'iron', IRON, squash=(.75, 1.3), up=(1, 0, 0)), tube(spline([(x, .245, .012), (x, .2, .035), (x, .09, .2), (x, .035, .36), (x, .1, .55), (x, .2, .688)], 7), .0125, 8, 'iron', IRON, squash=(.75, 1.3), up=(1, 0, 0)), box(.03, .46, .012, (x, 0, .688), 'iron', IRON, .003), sphere(.03, (x, 0, .36), 14, 'iron', IRON, (.5, 1, 1.1)), sphere(.015, (x, -.25, .013), 8, 'iron', IRON), sphere(.015, (x, .25, .013), 8, 'iron', IRON)]
        if lib.Q > .4: P += [tube([Vector((x, c * .036 * math.cos(a) + c * .085, .2 + .036 * math.sin(a))) for a in np.linspace(-2.2, 2.6, 14)], .0055, 6, 'iron', IRON) for c in (-1, 1)]
    P += [tube([(-.33, 0, .36), (.33, 0, .36)], .008, 8, 'iron', IRON)]; return finish(n, P, grime=.3)
def table_wood(n):      # Place Maubert 1895 (PH154)
    P = [box(1.0, .62, .026, (0, 0, .714), 'oak', '#b89a78', .006), box(.88, .02, .1, (0, .25, .612), 'oak', '#a58a6a', .003), box(.88, .02, .1, (0, -.25, .612), 'oak', '#a58a6a', .003), box(.02, .5, .1, (.44, 0, .612), 'oak', '#a58a6a', .003), box(.02, .5, .1, (-.44, 0, .612), 'oak', '#a58a6a', .003)]
    P += [box(.034, .034, .714, (x * .44, y * .25, 0), 'oak', '#a58a6a', .004, taper=(1.5, 1.5)) for x in (-1, 1) for y in (-1, 1)]; return finish(n, P, grime=.45, wear=.1)
def bent(p, r, segs=10, closed=False, n=8, tint=BENT, caps=True): return tube(spline(p, n, closed), r, segs, 'varnish', tint, closed, caps)
def chair_bent(n):      # Thonet type 14: 0.92 m high, seat 0.46 m, 0.41 m across
    P = []; zs = .455
    ring = [(.206 * math.cos(a), .203 * math.sin(a), zs) for a in np.linspace(0, tau, seg(36, 10) + 1)[:-1]]
    P += [tube(ring, .0165, 10, 'varnish', BENT, closed=True, squash=(1.15, .95), up=(0, 0, 1)), move(splitdisc(lathe([(0, zs + .004), (.07, zs + .0035), (.13, zs + .005), (.196, zs + .012)], 36, 'cane', '#e8c890', deg=180)), scale=(1, .985, 1))]
    # back legs run up into the outer bow in one bent rod
    side = [(.17, -.275, .008), (.166, -.225, .2), (.164, -.185, .42), (.172, -.195, .52), (.185, -.232, .7), (.172, -.262, .82), (.12, -.283, .895), (0, -.292, .922)]
    P.append(bent(side + [(-x, y, z) for x, y, z in side[-2::-1]], lambda t: .0125 + .0035 * math.sin(pi * min(1, 2 * abs(t - .5) * 1.0)) , n=7))
    inn = [(.088, -.182, .462), (.094, -.2, .56), (.1, -.23, .69), (.085, -.252, .775), (.045, -.267, .818), (0, -.27, .83)]
    P.append(bent(inn + [(-x, y, z) for x, y, z in inn[-2::-1]], .0095, 8, n=6))
    for s in (-1, 1): P.append(bent([(s * .158, .135, zs + .002), (s * .163, .15, .3), (s * .178, .185, .12), (s * .188, .215, .008)], lambda t: .0165 - .005 * t, n=5))
    P.append(tube([(.168 * math.cos(a), -.012 + .176 * math.sin(a), .262) for a in np.linspace(0, tau, seg(32, 8) + 1)[:-1]], .0085, 8, 'varnish', BENT, closed=True))
    if lib.Q > .7: P += [sphere(.006, (s * .175, y, z), 8, 'brass', '#a08060') for s in (-1, 1) for y, z in ((-.2, .455), (.14, .455))]
    return finish(n, P, ao=.2, grime=.3, wear=.06, var=.12)
def chair_iron(n):      # folding garden chair: flat iron frame, wooden slats
    P = []; G = '#2f4a36'; W = '#8d8f6c'
    f = lambda p: tube(p, .0085, 8, 'iron', G, squash=(1.35, .55), up=(0, 0, 1))
    for s in (-1, 1):
        x = .2 * s; P += [tube(spline([(x, .215, .006), (x, .1, .23), (x, -.03, .45), (x, -.12, .62), (x * .98, -.205, .84), (x * .86, -.222, .872)], 5), .009, 8, 'iron', G, squash=(.55, 1.35), up=(1, 0, 0)), tube(spline([(x * .9, -.24, .006), (x * .9, -.06, .22), (x * .9, .12, .43), (x * .9, .185, .447)], 5), .009, 8, 'iron', G, squash=(.55, 1.35), up=(1, 0, 0)), tube([(x * .9, -.17, .45), (x * .9, .19, .45)], .008, 6, 'iron', G, squash=(.6, 1.2), up=(1, 0, 0)), sphere(.011, (x * 1.0, .035, .335), 8, 'iron', G)]
    P += [tube([(-.2, -.13 , .09), (.2, -.13 , .09)], .006, 6, 'iron', G), tube([(-.2, .17, .09), (.2, .17, .09)], .006, 6, 'iron', G)]
    P += [box(.4, .038, .013, (0, y, .456), 'paintedWood', W, .004) for y in np.linspace(-.15, .185, 7)]
    P += [box(.41, .012, h, (0, y, z), 'paintedWood', W, .004, rot=(.3, 0, 0)) for y, z, h in ((-.178, .74, .055), (-.148, .665, .035))]
    return finish(n, P, ao=.2, grime=.35, wear=.1)
def stool_straw(n):
    P = [tube([(x * .165, y * .15, 0), (x * .155, y * .14, .45)], .0165, 8, 'oak', '#c0a47c') for x in (-1, 1) for y in (-1, 1)]
    P += [tube([(-.16, y * .145, z), (.16, y * .145, z)], .009, 6, 'oak', '#c0a47c') for y in (-1, 1) for z in (.14, .27)] + [tube([(x * .16, -.145, z), (x * .16, .145, z)], .009, 6, 'oak', '#c0a47c') for x in (-1, 1) for z in (.18, .31)]
    k = max(4, seg(26, 4)); V = []; F = []      # straw seat: four triangles sinking to the middle
    for j in range(k + 1):
        for i in range(k + 1): u, v = i / k * 2 - 1, j / k * 2 - 1; m = max(abs(u), abs(v)); V.append((u * .163, v * .149, .452 - .03 * (max(0, m - .82) / .18) ** 2 - .012 * (1 - m) + .0022 * math.cos(m * 62) * (lib.Q > .7)))
    F = [(j * (k+1) + i, j * (k+1) + i + 1, (j+1) * (k+1) + i + 1, (j+1) * (k+1) + i) for j in range(k) for i in range(k)]; q = mesh(V, F, 'wicker', '#ffeab0', [[(V[c][1] * 2.3, V[c][0] * 2.3) for c in f] for f in F]); P.append(q); P.append(box(.325, .295, .012, (0, 0, .419), 'wicker', '#c8a870', .004)); return finish(n, P, ao=.15, grime=.4)

# ---- tableware (origin on the table top)
def vessel(outer, inner, segs=28, mat='glass', tint=(1, 1, 1), deg=55, **k):
    if lib.Q > .7: outer, inner = [[(a, b) for a, b, _ in smooth_profile([(*q, 1) if i < 3 or i == len(e) - 1 else q for i, q in enumerate(e)], 2)] for e in (outer, inner)]
    return lathe(outer + inner[::-1], segs, mat, tint, deg=deg, **k)
def full(prof, mat='liquid', tint='#4a0612', segs=28):
    if lib.Q > .7: prof = [(a, b) for a, b, _ in smooth_profile(prof, 2)]
    return lathe([(0, prof[0][1])] + prof + [(prof[-1][0] * .5, prof[-1][1]), (0, prof[-1][1])], segs, mat, tint, deg=60)
ware = dict(ao=.05, grime=0, low=0, var=.02, rays=32)
def band(r, z, tint, w=.0012): return tube([(r * math.cos(a), r * math.sin(a), z) for a in np.linspace(0, tau, seg(40, 12) + 1)[:-1]], w, 4, 'china', tint, closed=True, squash=(1, .35), up=(1, 0, 0))
def saucer_parts(r=.062, col='#1f3f86', price='price_40'):
    p = lathe([(0, .004), (r * .5, .004), (r * .54, 0), (r * .6, 0), (r * .64, .0055), (r * .97, .0165), (r, .019), (r * .985, .0215), (r * .9505, .0205), (r * .95, .02048), (r * .87, .01777), (r * .8695, .01775), (r * .62, .0098), (r * .55, .0085), (r * .3, .0085), (0, .0085)], 44, 'china', CHINA, deg=60)
    if col: paintfn(p, lambda c, t: lin(col) if r * .8698 < math.hypot(c.x, c.y) < r * .9502 and c.z > .0174 else t)
    P = [p]
    if price and lib.Q > .7:
        c = card('signs', price, w=.021, nx=4); rr = lambda v: r * .755 + .0045 - v.z * .93; P.append(bend(c, lambda v: Vector((rr(v) * math.sin(v.x / (r * .76)), rr(v) * math.cos(v.x / (r * .76)), .0098 + (rr(v) - .62 * r) * .514 + .00035))))
    return P
def saucer(n, price='price_40', col='#1f3f86'): return finish(n, saucer_parts(price=price, col=col), **ware)
def saucers(n): return finish(n, [[dup(q, (.001 * math.sin(i * 5), .001 * math.cos(i * 3), i * .0088), (0, 0, i * 1.3)) for q in saucer_parts(price=None if i < 3 else 'price_30', col=('#1f3f86', '#9c2f24', '#1f3f86', '#9c2f24')[i])] for i in range(4)] , **ware)
def spoon(L=.125, tint=(1, 1, 1), at=(0, 0, 0), rot=None):
    k = L / .125; h = tube([(0, y * k, z * k) for y, z in ((-.0625, .0035), (-.03, .003), (0, .0045), (.02, .005), (.034, .0035))], [.0032 * k, .0022 * k, .0016 * k, .0016 * k, .002 * k], 8, 'nickel', tint, squash=(1.3, .5), up=(1, 0, 0))
    b = move(lathe([(0, 0), (.006, .0004), (.0115, .0028), (.0135, .0055), (.0128, .0055), (.0108, .0035), (.0055, .0013), (0, .0009)], 18, 'nickel', tint, deg=80), (0, .0485 * k, .0002), None, (.82 * k, 1.3 * k, k)); return [move(o, at, rot) for o in (h, b)]
def wine_glass(n):
    o = [(0, 0), (.031, 0), (.0325, .0012), (.031, .0028), (.012, .0055), (.0055, .011), (.0045, .02), (.0062, .027), (.0045, .034), (.0055, .042), (.014, .047), (.026, .056), (.0325, .072), (.0335, .088), (.031, .112), (.0305, .122)]; i = [(0, .0495), (.012, .0505), (.0235, .058), (.0305, .073), (.0316, .088), (.0293, .112), (.0291, .1225)]
    return finish(n, [vessel(o, i, 32), full([(.0115, .0508), (.023, .0586), (.0298, .0735), (.0307, .088), (.0305, .0915)], tint='#3d0410', segs=32)], **ware)
def bock(n):
    f = lambda a, r, z: r * (1 - (.035 * abs(math.sin(a * 5)) if .012 < z < .082 and r > .03 else 0)); o = [(0, 0), (.036, 0), (.039, .003), (.039, .011), (.036, .015), (.034, .03), (.0335, .08), (.034, .088), (.0345, .125)]; i = [(0, .014), (.026, .015), (.029, .022), (.0292, .08), (.031, .09), (.0318, .125)]
    h = tube(spline([(.032, 0, .098), (.052, 0, .102), (.066, 0, .085), (.063, 0, .05), (.048, 0, .03), (.032, 0, .034)], 6), .0055, 10, 'glass', squash=(1, 1.25))
    return finish(n, [vessel(o, i, 40, rfn=f, lo=10), h, full([(.0255, .0152), (.0285, .0222), (.0287, .08), (.0303, .09), (.0305, .108)], tint='#c06a10'), full([(.0304, .1082), (.0311, .118), (.029, .1225)], 'cream', '#f3e6c8')], **ware)
def absinthe(n):
    o = [(0, 0), (.034, 0), (.0355, .0015), (.034, .0035), (.013, .007), (.0065, .013), (.0075, .02), (.006, .028), (.0095, .034), (.0165, .041), (.0185, .05), (.0175, .058), (.016, .063), (.0225, .075), (.03, .1), (.0345, .13), (.037, .158)]; i = [(0, .038), (.008, .0385), (.0145, .043), (.0165, .05), (.0155, .058), (.014, .063), (.0205, .076), (.028, .1), (.0325, .13), (.0355, .1585)]
    z = .1592; sp = prism([(-.066, -.005), (-.03, -.004), (-.012, -.013), (.012, -.017), (.034, -.012), (.046, 0), (.034, .012), (.012, .017), (-.012, .013), (-.03, .004), (-.066, .005)], .0012, 'nickel', b=.0003, holes=[[(x - .0022, s * y0), (x + .0022, s * y0), (x + .0022, s * y1), (x - .0022, s * y1)][::s] for x in (-.004, .006, .016, .026) for s in (1, -1) for y0, y1 in ((.0025, .0105),)] if lib.Q > .7 else (), rot=(pi / 2, 0, .4), at=(0, 0, z + .0008))
    return finish(n, [vessel(o, i, 32), full([(.0078, .0388), (.0141, .0433), (.016, .05), (.015, .058), (.0136, .063), (.02, .0762), (.0274, .1), (.0302, .117)], tint='#a8bd72', segs=32), sp, box(.026, .017, .0105, (.008, .003, z + .0014), 'cream', '#fbfaf4', .0015, rot=(0, 0, .7))], **ware)
def coffee_cup(n):
    P = saucer_parts(.066, None, None); z = .0085
    P.append(vessel([(0, z), (.02, z), (.0215, z + .004), (.024, z + .008), (.034, z + .022), (.0385, z + .042), (.0395, z + .06), (.0385, z + .0625)], [(0, z + .009), (.018, z + .011), (.028, z + .023), (.0335, z + .042), (.0355, z + .06)], 40, 'china', CHINA, 60)); P.append(tube(spline([(.0375, 0, z + .052), (.052, 0, z + .056), (.0605, 0, z + .045), (.055, 0, z + .028), (.036, 0, z + .022)], 6), .0036, 10, 'china', CHINA, squash=(.9, 1.35)))
    P += [lathe([(0, z + .05), (.018, z + .05), (.0343, z + .05), (.0349, z + .0512)], 32, 'liquid', '#1c0b04', deg=180)]; P += spoon(.105, at=(-.045, .008, .0145), rot=(0, 0, .35)); P += [box(.021, .014, .009, (.042, .032, .0135), 'cream', '#fbfaf4', .0014, rot=(.25, 0, .5))]
    return finish(n, P, **ware)
def coffee_glass(n):     # mazagran: black coffee in a stemmed glass
    o = [(0, 0), (.029, 0), (.031, .0015), (.03, .004), (.014, .0085), (.0095, .015), (.0125, .024), (.0215, .031), (.0265, .045), (.0325, .1), (.0345, .128)]; i = [(0, .031), (.012, .0325), (.0215, .041), (.0245, .052), (.0302, .1), (.0325, .1285)]
    f = lambda a, r, z: r * (1 - (.03 * abs(math.sin(a * 4)) if .03 < z < .075 and r > .02 else 0)); return finish(n, [vessel(o, i, 32, rfn=f, lo=8), full([(.0115, .0328), (.021, .0413), (.024, .052), (.029, .1), (.029, .1)], tint='#1c0b04')] + [move(q, (.004, 0, .078), (1.33, 0, 1.2)) for q in spoon(.15)], **ware)
def carafe(n):
    o = [(0, 0), (.042, 0), (.045, .003), (.0465, .012), (.052, .045), (.05, .078), (.036, .112), (.0195, .14), (.0162, .165), (.0165, .2), (.0215, .216), (.0232, .2205)]; i = [(0, .009), (.036, .01), (.043, .02), (.0486, .045), (.0466, .077), (.0328, .111), (.0165, .139), (.0132, .165), (.0135, .2), (.0195, .2175), (.0215, .2215)]
    return finish(n, [vessel(o, i, 36), full([(.0355, .0104), (.0425, .0202), (.048, .045), (.046, .077), (.0322, .111), (.0205, .131)], 'glass', '#eef4f2', segs=36)], **ware)
def siphon(n):
    T = '#8fc0b8'; o = [(0, .006), (.03, .002), (.041, 0), (.0455, .004), (.0465, .012), (.0465, .19), (.043, .212), (.029, .232), (.0185, .243), (.0175, .258)]; i = [(0, .013), (.036, .011), (.0415, .018), (.0415, .188), (.038, .208), (.025, .228), (.014, .242), (.0135, .258)]; f = lambda a, r, z: r * (1 + .02 * (abs(math.cos(a * 6)) - .6)) if .015 < z < .185 and r > .043 else r
    P = [vessel(o, i, 48, tint=T, rfn=f, lo=12), full([(.035, .0115), (.041, .0184), (.041, .16)], 'glass', '#e4f0ee', segs=32), tube([(0, 0, .02), (0, 0, .255)], .003, 8, 'glass')]
    N = '#c8c4b8'; P += [lathe([(.021, .245), (.0215, .262), (.0195, .264), (.0195, .268), (.0165, .272), (.0145, .284), (.0165, .288), (.0165, .304), (.012, .311), (.005, .315), (0, .316)], 24, 'nickel', N, deg=45)]
    P += [tube(spline([(0, .008, .295), (0, .03, .298), (0, .048, .288), (0, .054, .266), (0, .0545, .25)], 6), lambda t: .0072 - .0022 * t, 12, 'nickel', N), tube(spline([(0, .004, .314), (0, -.012, .3225), (0, -.034, .319), (0, -.046, .3), (0, -.048, .27)], 6), .0042, 8, 'nickel', N, squash=(1.9, .6), up=(1, 0, 0)), sphere(.0065, (0, .004, .315), 10, 'nickel', N)]
    return finish(n, P, **ware)
def ashtray(n):
    f = lambda a, r, z: r; P = [lathe([(0, .004), (.045, .003), (.05, 0), (.054, .002), (.058, .02), (.0605, .026), (.059, .0285), (.0545, .0275), (.051, .02), (.046, .0095), (.03, .008), (0, .008)], 40, 'china', '#e9e2cf', deg=60)]; paintfn(P[0], lambda c, t: lin('#7f2a1c') if .0205 < c.z < .0265 and math.hypot(c.x, c.y) > .0565 else t)
    P += [lathe([(0, .0095), (.012, .0102), (.024, .0092), (.033, .0083)], 18, 'ash', '#6a665f', deg=180)]
    for i, (x, y, r, L) in enumerate(((.01, .008, .4, .022), (-.014, .004, 2.1, .018), (.002, -.016, 4, .026))): d = Vector((math.cos(r), math.sin(r), .08)); a = Vector((x, y, .0125)); P += [tube([a - d * L / 2, a + d * L / 2], .0037, 8, 'paper', '#efe6d0'), tube([a + d * L / 2, a + d * (L / 2 + .003)], .0034, 8, 'ash', '#2a2724')]
    return finish(n, P, **ware)
def matches(n):         # pyrogène: ribbed china striker full of matches
    f = lambda a, r, z: r * (1 + (.012 * math.cos(a * 36) if lib.Q > .7 and .012 < z < .05 and r > .025 else 0)); P = [lathe([(0, 0), (.036, 0), (.038, .003), (.037, .009), (.033, .013), (.0265, .05), (.025, .06), (.0265, .0665), (.024, .068), (.0215, .062), (.0205, .02), (0, .018)], 72 if lib.Q > .7 else 40, 'china', '#ece5d2', rfn=f, deg=50)]
    for i in range(int(26 * max(.3, lib.Q))): a, r = i * 2.4, .0175 * math.sqrt((i + .5) / 26); d = Vector((math.cos(a) * r * 1.25, math.sin(a) * r * 1.25, .0)); h = .078 + .006 * math.sin(i * 7.7); b = Vector((math.cos(a) * r * .8, math.sin(a) * r * .8, .02)); t = Vector((d.x, d.y, h)); P += [tube([b, t], .0011, 4, 'oak', '#ffe2b0'), sphere(.0019, t, 6, 'paper', '#8f2115', (1, 1, 1.4))]
    return finish(n, P, **ware)
def tray(n):
    return finish(n, [splitdisc(lathe([(0, .002), (.08, .002), (.165, .002), (.172, 0), (.178, .003), (.184, .016), (.1865, .0185), (.1845, .0205), (.1815, .018), (.1755, .006), (.17, .0032), (.08, .0032), (0, .0032)], 56, 'nickel', '#b8b0a0', deg=60))], ao=.05, grime=.12, low=0)
def menu(n):
    c = card('signs', 'menu_card', nx=6, nz=1); b = dup(c); b.data.flip_normals(); paint(b, '#cfc2a4'); b.data.uv_layers['UV0'].data.foreach_set('uv', np.full(len(b.data.loops) * 2, 0, 'f')); b.data.materials[0] = material('paper'); b.data.uv_layers.remove(b.data.uv_layers['UV0']); move(b, (0, -.0006, 0)); return finish(n, [bend(o, lambda v: Vector((v.x, v.y - 2.2 * v.x * v.x - .22 * v.z, v.z * .976))) for o in (c, b)], **ware)
def newspaper_stick(n):  # hangs from its rod on a hook; hold it flat to read
    P = [tube([(0, 0, .02), (0, 0, .16), (0, 0, .2), (0, 0, .86)], [.013, .014, .009, .0085], 10, 'varnish', '#7a4a22'), sphere(.016, (0, 0, .012), 12, 'varnish', '#7a4a22'), sphere(.0125, (0, 0, .865), 10, 'brass')]
    uv, W, H = atlas('signs', 'newspaper'); k = .62 / H; top = 3 if lib.Q > .4 else 1
    for i in range(top + 1):
        for s in (1, -1):
            o = rect(W * k, .62, uv, (0, 0, .2), None, 'signs' if (i == top and s == 1) else 'paper', (1, 1, 1) if (i == top and s == 1) else '#d9d0b8', nx=10 if lib.Q > .4 else 4, nz=4 if lib.Q > .7 else 1); w = W * k; a = (.05 + .07 * i) * s
            def f(v, i=i, s=s): u = w / 2 - v.x; y = u * math.sin(.1 + .06 * i) * s + s * .012 + .012 * math.sin(u * 11 + v.z * 4) * u / w * (.4 + .2 * i) + s * .02 * (u / w) ** 2; return Vector((-u * math.cos(.1 + .06 * i) - .004, y, v.z - .035 * i * u / w - .05 * (u / w) ** 2))
            bend(o, f); 
            if s == -1: o.data.flip_normals()
            P.append(o)
            if i == top and s == 1: d = dup(o, (0, -.0012, 0)); d.data.flip_normals(); d.data.materials[0] = material('paper'); paint(d, '#d9d0b8'); P.append(d)
    return finish(n, P, ao=.012, grime=.05, low=0, ground=False)
def newspaper_flat(n):   # folded in half on the table
    uv, W, H = atlas('signs', 'newspaper'); m = (uv[1] + uv[3]) / 2; P = [bend(rect(W, H / 2, (uv[0], uv[1], uv[2], m), mat='signs', nx=8, nz=6), lambda v: Vector((v.x, H / 4 - v.z, .0075 + .0012 * math.sin(v.x * 9 + v.z * 6) + .004 * abs(v.z / H * 2 - 1) ** 2)))]
    P[0].data.flip_normals() if P[0].data.polygons[0].normal.z < 0 else None; P[0] = move(P[0], rot=(0, 0, pi)) if False else P[0]
    P += [bend(box(W - .004 * i, H / 2 - .002, .0011, (0, 0, 0), 'paper', '#d9d0b8', 0), lambda v, i=i: Vector((v.x + .003 * i, v.y + .002 * math.sin(i * 3), v.z + .0004 + .0014 * i))) for i in range(4)]; return finish(n, P, ao=.03, grime=.04, low=0)
def label(R, ink):
    st = lambda z, h, a, c=ink: lathe([(R + .0009, z), (R + .0009, z + h)], 24, 'paper', c, arc=a, rot=(0, 0, pi / 2 - a / 2)); P = [st(.0705, .0125, 1.5)]
    if lib.Q > .7: P += [st(.0375, .0006, 2.45), st(.1015, .0006, 2.45), st(.0395, .0003, 2.4), st(.0995, .0003, 2.4), st(.0905, .0035, .5), st(.0865, .0008, 1.1), st(.0635, .0022, 1.05, '#3a332a'), st(.0585, .0014, 1.3, '#3a332a'), st(.0555, .0014, .9, '#3a332a'), st(.0455, .004, .42)]
    return P
def bottle(n, kind='wine'):
    K = dict(wine=(.0375, .175, .015, .3, '#1d2a12', '#e8dcb8', '#5a1a1a'), liqueur=(.043, .14, .0145, .27, '#5a3208', '#e9e0c4', '#1f3a5a'), absinthe=(.041, .19, .0145, .31, '#27381c', '#dfe0b8', '#274a2a'), clear=(.04, .16, .014, .28, '#cfd8d0', '#efe8d6', '#7a1f1a'))[kind]; R, h, r, H, g, lab, cap = K
    P = [lathe([(0, .012), (R * .6, .004), (R * .9, 0), (R, .005), (R, h), (R * .93, h + .018), (r * 1.5, h + .05), (r, h + .075), (r, H - .022), (r * 1.18, H - .02), (r * 1.18, H - .008), (r * .95, H - .004)], 28, 'enamel' if kind != 'clear' else 'glass', g, deg=60), lathe([(r * .9, H - .012), (r * .85, H + .004), (0, H + .006)], 12, 'oak', '#c8a878')]
    P += [lathe([(R + .0004, .035), (R + .0006, .105)], 28, 'paper', lab, arc=2.6, rot=(0, 0, pi / 2 - 1.3)), *label(R, cap), lathe([(r * 1.04, H - .07), (r * 1.22, H - .021), (r * 1.23, H - .006), (r, H + .001)], 20, 'enamel', cap, deg=80)]; return finish(n, P, ao=.08, grime=.1, low=0)

# ---- awnings (origin at the wall, on the ground; roller 3.05 m up)
def awning(n, W=4.0, cols=('#c9bfa6', '#9a3524'), stripe=.125, letters='awning_cafe_2', out=1.75, z0=3.05, z1=2.32):
    P = []; ns = int(round(W / stripe)); sub = 3 if lib.Q > .7 else 1; rows = 14 if lib.Q > .7 else 5 if lib.Q > .4 else 2; h = .24
    def top(x, t): e = 1 - (abs(x) / (W / 2)) ** 4; sag = -.055 * math.sin(pi * t) * (.6 + .4 * e); fl = .008 * math.sin(x * 7.3 + t * 3) * math.sin(pi * t) + .004 * math.sin(x * 19 + t * 6) * t; return Vector((x, .1 + (out - .1) * t, z0 + (z1 - z0) * t + sag + fl))
    lx = (.013 if letters else 0)
    for i in range(ns):
        c = cols[i % 2]; x0 = -W / 2 + i * stripe; V = []; U = []
        for r in range(rows + 1):
            for k in range(sub + 1): x = x0 + stripe * k / sub; V.append(top(x, r / rows)); U.append((x, r / rows * 1.9))
        F = [(r * (sub+1) + k, r * (sub+1) + k + 1, (r+1) * (sub+1) + k + 1, (r+1) * (sub+1) + k) for r in range(rows) for k in range(sub)]; P.append(mesh(V, F, 'canvas', c, [[U[q] for q in f] for f in F]))
        # valance: one scallop to a stripe pair, hung from the front bar
        N = 6 if lib.Q > .7 else 3; M = 5 if lib.Q > .7 else 2; V = []; U = []
        for r in range(M + 1):
            for k in range(N + 1):
                x = x0 + stripe * k / N; w = abs(math.sin(pi * (x + W / 2) / (stripe * 2))) ; d = (h - .05 + .05 * w ** .6) * r / M; y = out + .021 + .016 * math.sin(x * 13) * (r / M) ** 1.5 + .006 * math.sin(x * 31 + 1) * r / M; V.append((x, y, z1 + .012 - d)); U.append((x, d))
        F = [(r * (N+1) + k, r * (N+1) + k + 1, (r+1) * (N+1) + k + 1, (r+1) * (N+1) + k) for r in range(M) for k in range(N)]; v = mesh(V, F, 'canvas', cols[0] if letters else c, [[U[q] for q in f] for f in F]); v.data.flip_normals() if v.data.polygons[0].normal.y < 0 else None; P.append(v)
        P.append(tube([(x0 + stripe * k / N, V[M * (N+1) + k][1] + .001, V[M * (N+1) + k][2]) for k in range(N + 1)], .0035, 4, 'canvas', '#7a2a1c' if cols[1] != '#b9ae94' else '#8d8570', caps=False))
    for s in (-1, 1):       # side wings
        V = []; m = 6 if lib.Q > .4 else 2
        for r in range(m + 1): t = r / m; p = top(s * W / 2, t); q = .24 * (1 - .15 * t); V += [p, Vector((p.x + .004 * s, p.y, p.z - q * (.35 + .65 * t)))]
        P.append(mesh(V, [(2*r, 2*r+1, 2*r+3, 2*r+2) for r in range(m)], 'canvas', cols[0]))
    I = '#23282a'; P += [tube([(-W / 2 - .02, out, z1 - .008), (W / 2 + .02, out, z1 - .008)], .014, 10, 'iron', I), tube([(-W / 2 + .03, .1, z0 + .012), (W / 2 - .03, .1, z0 + .012)], .042, 14, 'canvas', cols[0]), box(W + .1, .2, .03, (0, .1, z0 + .075), 'paintedWood', '#2c3a30', .006), box(W + .1, .02, .11, (0, .195, z0 - .03), 'paintedWood', '#2c3a30', .005)]
    P += [mesh([(-W/2, .001, z0 - .05), (W/2, .001, z0 - .05), (W/2, .001, z0 + .1), (-W/2, .001, z0 + .1)], [(3, 2, 1, 0)], 'paintedWood', '#2c3a30')]
    for x in ([-W / 2 + .06, W / 2 - .06] + ([0] if W > 3.5 else [])):   # folding arms: wall slide, elbow, forearm
        a, e, f = Vector((x, .05, 2.02)), Vector((x + (.0 if x == 0 else -math.copysign(.0, x)), .95, 1.98 + .1)), Vector((x, out, z1 - .008)); b = lambda p, q, w=.016: tube([p, q], w, 8, 'iron', I, squash=(.45, 1.15), up=(1, 0, 0))
        P += [b(a, e), b(e + Vector((.014, 0, 0)), f), sphere(.026, e, 12, 'iron', I, (.9, 1, 1)), sphere(.022, f, 10, 'iron', I), tube([(x, .035, 1.75), (x, .035, 2.6)], .011, 8, 'iron', I), box(.05, .035, .07, (x, .02, 1.72), 'iron', I, .004), box(.05, .035, .07, (x, .02, 2.56), 'iron', I, .004), sphere(.024, a, 10, 'iron', I)]
        if lib.Q > .4: P += [tube([(x, .05, 2.03), (x, .3, 2.045)], .004, 6, 'iron', I)]
    if letters:
        L = card('signs', letters, (0, out + .036, z1 - .205), nx=40 if lib.Q > .7 else 12, nz=2); bend(L, lambda v: Vector((v.x, v.y - .008 + .016 * math.sin(v.x * 13) * max(0, (z1 + .012 - v.z) / h) ** 1.5 + .006 * math.sin(v.x * 31 + 1) * (z1 + .012 - v.z) / h, v.z))); P.append(L)
    return finish(n, P, ao=.25, grime=.28, low=0, ground=False, nscale=1.2, var=.07)
def awning_plain(n): return awning(n, 3.0, ('#b9ae94', '#b9ae94'), .125, None, 1.4)
def awning_grey(n): return awning(n, 4.0, ('#bfb8a4', '#5f6f74'), .125, 'awning_bieres')

# ---- interior
WOOD, DARK = '#6b4226', '#4a2c18'
def panel(w, h, at, mat='varnish', t=DARK, d=.03, stile=.07):
    """framed panel facing +Y, bottom centre at `at`, back face at at.y"""
    x, y, z = at; P = [box(w, d, stile, (x, y + d / 2, z), mat, t, .003), box(w, d, stile, (x, y + d / 2, z + h - stile), mat, t, .003), box(stile, d, h - 2 * stile, (x - w / 2 + stile / 2, y + d / 2, z + stile), mat, t, .003), box(stile, d, h - 2 * stile, (x + w / 2 - stile / 2, y + d / 2, z + stile), mat, t, .003)]
    iw, ih = w - 2 * stile, h - 2 * stile; P.append(box(iw, d * .35, ih, (x, y + d * .18, z + stile), mat, t, 0)); P.append(box(iw - .07, d * .3, ih - .07, (x, y + d * .5, z + stile + .035), mat, t, .012, segs=2)); return P
def counter(n, L=3.0):      # le zinc
    D = .62; H = 1.05; P = [box(L - .06, D - .1, .1, (0, -.02, 0), 'varnish', '#2e1b10', .004), box(L - .05, .03, H - .15, (0, -.26, .1), 'varnish', DARK, .003), box(.03, D - .1, H - .15, (L / 2 - .05, -.02, .1), 'varnish', DARK, .003), box(.03, D - .1, H - .15, (-L / 2 + .05, -.02, .1), 'varnish', DARK, .003), box(L - .06, D - .1, .02, (0, -.02, .55), 'oak', '#a08a6a', .002)]
    k = 5; w = (L - .06) / k
    for i in range(k): x = -L / 2 + .03 + w * (i + .5); P += panel(w - .06, H - .27, (x, .225, .14))
    for i in range(k + 1): x = -L / 2 + .03 + w * i; P += [box(.07, .05, H - .15, (x, .25, .1), 'varnish', DARK, .006), prism([(0, 0), (.05, .02), (.085, .08), (.09, .14), (0, .14)], .055, 'varnish', DARK, .006, (x, .27, H - .2), (0, 0, pi / 2))]
    r = .022; z = H - .03; prof = [(-.05, z - .012), (0, z - .012), (.012, z - .01), (r, z), (r + .003, z + .012), (r - .004, z + .026), (.006, z + .03), (-.004, z + .024), (-.012, z + .016), (-.03, z + .014)]; a, b = L / 2 + .02, D / 2 + .04; P.append(moulding(prof, [(-a, -b + .06), (a, -b + .06), (a, b), (-a, b)], 'zinc', '#d8dcdc'))
    top = box(L + .0, D + .06, .004, (0, .03, z + .0135), 'zinc', '#d8dcdc', 0); P.append(top); P += [box(L - .02, D - .02, .03, (0, 0, z - .032), 'varnish', DARK, .004)]
    P += [tube([(-L / 2 + .1, .42, .2), (L / 2 - .1, .42, .2)], .019, 12, 'brass', '#d8c8a8')] + [tube(spline([(x, .28, .24), (x, .36, .25), (x, .42, .22)], 4), .009, 8, 'brass', '#d8c8a8') for x in np.linspace(-L / 2 + .25, L / 2 - .25, 4)] + [sphere(.026, (s * (L / 2 - .1), .42, .2), 12, 'brass', '#d8c8a8') for s in (-1, 1)]
    P += [lathe([(.013, z + .015), (.02, z + .02), (.012, z + .035), (.011, z + .22), (.014, z + .23), (.011, z + .24)], 14, 'brass', at=(-.9, -.15, 0)), tube(spline([(-.9, -.15, z + .235), (-.9, -.14, z + .29), (-.9, -.08, z + .31), (-.9, -.02, z + .28), (-.9, -.015, z + .25)], 6), .0085, 10, 'brass'), tube([(-.93, -.15, z + .2), (-.87, -.15, z + .2)], .005, 6, 'brass')]
    return finish(n, P, ao=.3, grime=.25)
def backbar(n, L=3.0):
    P = [box(L, .5, .06, (0, .25, 0), 'varnish', '#2e1b10', .004), box(L, .02, .8, (0, .01, .06), 'varnish', DARK, 0), box(L + .04, .54, .035, (0, .27, .87), 'marble', (1, 1, 1), .006)]
    k = 4; w = L / k
    for i in range(k): P += panel(w - .03, .78, (-L / 2 + w * (i + .5), .45, .08))
    for s in (-1, 1): P.append(box(.03, .46, .81, (s * (L / 2 - .015), .24, .06), 'varnish', DARK, .003))
    for i in range(k + 1): x = min(max(-L / 2 + w * i, -L / 2 + .035), L / 2 - .035); P += [box(.05, .1, 1.32, (x, .06, .905), 'varnish', DARK, .006), lathe([(.022, 0), (.028, .02), (.018, .04), (.017, .3), (.022, .33), (.027, .35), (.027, .36)], 12, 'varnish', DARK, at=(x, .26, .905))]
    P += [box(L - .06, .008, 1.25, (0, .014, .95), 'mirror', '#d8dcd8', 0), box(L, .25, .022, (0, .15, 1.265), 'varnish', DARK, .004), box(L, .22, .022, (0, .135, 1.62), 'varnish', DARK, .004), box(L, .19, .022, (0, .12, 1.96), 'varnish', DARK, .004)]
    P.append(moulding([(0, 0), (.02, 0), (.02, .05), (.035, .06), (.05, .09), (.085, .12), (.1, .13), (.1, .16), (0, .165), (-.2, .165)], [(-L / 2, 0), (L / 2, 0), (L / 2, .17), (-L / 2, .17)], 'varnish', DARK)); move(P[-1], (0, 0, 2.2)); P += [prism([(-.5, 0), (.5, 0), (.42, .06), (.2, .1), (0, .19), (-.2, .1), (-.42, .06)], .05, 'varnish', DARK, .008, (0, .2, 2.36)), sphere(.035, (0, .23, 2.42), 14, 'gilt', scale=(1.6, .4, 1))]
    return finish(n, P, ao=.3, grime=.2)
def bottles_row(n, L=.68, seed=1):    # a shelf's worth of bottles, merged: 9 across
    R = random.Random(seed); P = []; x = -L / 2 + .045
    while x < L / 2 - .03:
        k = R.choice(['wine', 'liqueur', 'absinthe', 'clear', 'wine']); q = lib.Q; b = bottle('b', k); s = R.uniform(.93, 1.02) * .9; move(b, (x, R.uniform(-.012, .012), 0), (0, 0, R.uniform(-.5, .5)), s); P.append(b); x += .083 * s + R.uniform(0, .008)
    o = join(P, n); return o
def mirror(n):
    w, h = 1.1, 1.5; P = [box(w, .006, h, (0, .02, 0), 'mirror', '#e0e4e0', 0)]
    prof = [(0, .012), (.004, .03), (.02, .044), (.035, .04), (.045, .05), (.065, .052), (.08, .035), (.085, .0)]; path = [(-w / 2, 0), (w / 2, 0), (w / 2, h), (-w / 2, h)]; f = moulding(prof, path, 'gilt', '#e8d8b0'); move(f, rot=(pi / 2, 0, 0)); bend(f, lambda v: Vector((v.x, -v.y, v.z))); f.data.flip_normals(); P += [f, box(w + .16, .012, h + .16, (0, .006, -.08), 'varnish', DARK, 0)]
    if lib.Q > .4:
        lf = lambda x, z, a, s: move(sphere(.05, segs=10, mat='gilt', tint='#e8d8b0', scale=(.35, .28, 1)), (x, .05, z), (0, a, 0), s)
        P += [lf(s * .055 * i, h + .1 + .045 * math.cos(i * .5), s * (.35 + i * .33), 1.15 - .1 * i) for s in (-1, 1) for i in range(5)] + [sphere(.045, (0, .06, h + .1), 14, 'gilt', '#e8d8b0', (1, .6, 1.2))]
    [move(q, (0, 0, .09)) for q in _flat(P)]; return finish(n, P, ao=.15, grime=.18, low=0, ground=False)
def banquette(n, L=1.8):
    M = '#4a1410'; P = [box(L, .42, .1, (0, .25, .0), 'varnish', '#2e1b10', .004), box(L, .44, .2, (0, .24, .1), 'varnish', DARK, .005)]
    def pad(w, d, h, at, rot=None, nx=24, ny=8):     # stuffed pad, sagging where people sit
        nx = max(6, seg(nx)); ny = max(3, seg(ny)); V = []; F = []
        for j in range(ny + 1):
            for i in range(nx + 1): u, v = [math.copysign(abs(math.sin(pi / 2 * q)) ** .55, q) for q in (i / nx * 2 - 1, j / ny * 2 - 1)]; e = (1 - abs(u) ** 26) * (1 - abs(v) ** 5); ex = max(0, e) ** .45; V.append((u * w / 2, v * d / 2, h * ex - .012 * max(0, math.cos(u * pi * 1.5)) * ex + .004 * noise.noise(Vector((u * 6, v * 4, at[2])))))
        F = [(j * (nx+1) + i, j * (nx+1) + i + 1, (j+1) * (nx+1) + i + 1, (j+1) * (nx+1) + i) for j in range(ny) for i in range(nx)]; return move(mesh(V, F, 'leather', M), at, rot)
    P += [pad(L, .47, .15, (0, .255, .3)), pad(L, .5, .09, (0, .055, .72), (-pi / 2, 0, 0)), box(L, .05, .56, (0, .025, .44), 'varnish', DARK, .005), box(L, .1, .03, (0, .05, .985), 'varnish', DARK, .008), box(L, .05, .05, (0, .035, .945), 'varnish', DARK, .006)]
    P += [tube([(-L / 2 + .02, .487, .305), (L / 2 - .02, .487, .305)], .006, 6, 'brass', '#b89a68')]; return finish(n, P, ao=.3, grime=.25, wear=.03)
def rack(n):      # brass luggage and hat rack above the banquette
    L = 1.8; P = [tube([(-L / 2, y, z), (L / 2, y, z)], .009, 8, 'brass') for y, z in ((.08, 1.86), (.16, 1.85), (.24, 1.85), (.31, 1.88))]
    for x in (-L / 2 + .1, 0, L / 2 - .1): P += [tube(spline([(x, .005, 1.72), (x, .05, 1.76), (x, .1, 1.82), (x, .2, 1.84), (x, .31, 1.88), (x, .335, 1.92)], 5), .007, 8, 'brass'), lathe([(0, 0), (.03, 0), (.028, .006), (.01, .01), (0, .01)], 14, 'brass', at=(x, 0, 1.72), rot=(-pi / 2, 0, 0))]
    return finish(n, P, ground=False, low=0, grime=.15)
def gas_pendant(n):   # two-light café pendant, origin at the ceiling; globes hang below 0
    P = [lathe([(0, 0), (.07, 0), (.075, -.01), (.05, -.03), (.02, -.045), (.012, -.06)][::-1], 24, 'brass'), tube([(0, 0, -.05), (0, 0, -.8)], .009, 10, 'brass'), lathe([(0, -.93), (.012, -.92), (.02, -.9), (.012, -.885), (.03, -.86), (.034, -.84), (.02, -.815), (.012, -.79)], 20, 'brass')]
    for s in (-1, 1):
        P += [tube(spline([(0, 0, -.845), (s * .1, 0, -.9), (s * .22, 0, -.9), (s * .3, 0, -.85), (s * .32, 0, -.8)], 6), .0075, 8, 'brass'), lathe([(.01, -.8), (.02, -.79), (.045, -.775), (.05, -.765), (.012, -.77), (.008, -.75), (.007, -.715), (0, -.713)], 18, 'brass', at=(s * .32, 0, 0)), lathe([(.045, -.77), (.075, -.74), (.098, -.69), (.1, -.65), (.085, -.605), (.06, -.575)], 28, 'lampglass', at=(s * .32, 0, 0), deg=180)]
        P.append(flame(.045, (s * .32, 0, -.71)))
    return finish(n, P, ground=False, low=0, grime=.1)
def flame(h, at):   # fishtail gas flame: flat, broad at the top
    V = [(0, 0, 0)]; w = [.12, .42, .62, .6, .3]; F = []
    for i, k in enumerate(w): z = h * (i + 1) / 5; V += [(-k * h * .7, 0, z), (0, .0, z + (h * .06 if i == 4 else 0)), (k * h * .7, 0, z)]
    F = [(0, 2, 1), (0, 3, 2)]
    for i in range(4): a = 1 + i * 3; F += [(a, a+1, a+4, a+3), (a+1, a+2, a+5, a+4)]
    return move(mesh(V, F, 'flame'), at)

G = dict(
 terrace=[('table_round', table_round), ('table_square', table_square), ('table_wood', table_wood), ('chair_bent', chair_bent), ('chair_iron', chair_iron), ('stool_straw', stool_straw)],
 ware=[('saucer', saucer), ('saucer_25', lambda n: saucer(n, 'price_25', '#9c2f24')), ('saucers', saucers), ('wine_glass', wine_glass), ('bock', bock), ('absinthe', absinthe), ('coffee_cup', coffee_cup), ('coffee_glass', coffee_glass), ('carafe', carafe), ('siphon', siphon), ('ashtray', ashtray), ('matches', matches), ('tray', tray), ('menu', menu), ('newspaper_stick', newspaper_stick), ('newspaper_flat', newspaper_flat)] + [('bottle_' + k, lambda n, k=k: bottle(n, k)) for k in ('wine', 'liqueur', 'absinthe', 'clear')],
 awning=[('awning_cafe', awning), ('awning_grey', awning_grey), ('awning_plain', awning_plain)],
 inside=[('counter', counter), ('backbar', backbar), ('bottles_a', bottles_row), ('bottles_b', lambda n: bottles_row(n, seed=5)), ('mirror', mirror), ('banquette', banquette), ('rack', rack), ('gas_pendant', gas_pendant)])
if __name__ == '__main__':
    arg = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    for g in (arg or G):
        reset(); out = []
        for name, fn in G[g]: out += lods(name, fn, (1, .5, .2) if g in ('terrace', 'awning') else (.8, .35))
        export(f'artifacts/street/cafe_{g}.glb', out); pack(f'artifacts/street/cafe_{g}.glb', f'public/models/cafe_{g}.glb')
