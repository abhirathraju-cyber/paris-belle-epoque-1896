"""Cut flowers as sold in the street in late May, and the milkman's can; used by props.py. What was on sale on the day is inferred from the season: peonies, roses, stocks, ox-eye daisies, irises, lilac at its end. No flower is a ball: each is a few ruffled rings, paler or darker towards its heart, and there is more leaf than flower."""
import math
from lib import *
T = lambda pts, r, m, c, s=5, **k: tube(pts, r, s, m, c, **k)
GREEN = ['#33472a', '#3f5530', '#2b3d26', '#55663a', '#46583a', '#5d6a48']
KINDS = {  # tint, heart, size
    'peony': (['#a8566b', '#8e2f45', '#c9a7a4'], .040), 'rose': (['#8f2130', '#c2a08e', '#b56a5e', '#b89a62'], .026), 'stock': (['#7b5a86', '#b9a3b0', '#8f4a63'], .017),
    'daisy': (['#b9b5a4'], .024), 'iris': (['#4b4478', '#5e5a8c', '#a79a5e'], .030), 'lilac': (['#7a6a8c', '#a59bab'], .034)}
def tone(c, k): return tuple(v * k for v in (lin(c) if isinstance(c, str) else c))
def leaf(R, a, b, w, tint):      # a blade folded along its middle, seen from both sides
    a, b = Vector(a), Vector(b); d = b - a; s = d.cross(Vector((0, 0, 1))); s = (s if s.length > 1e-5 else Vector((1, 0, 0))).normalized() * w; m = a + d * .45 + Vector((0, 0, d.length * .10)); e = Vector((0, 0, w * .5))
    return mesh([a, m - s + e, b, m + s + e], [(0, 2, 1), (0, 3, 2), (0, 1, 2), (0, 2, 3)], 'leaf', tone(tint, R.uniform(.75, 1.2)), smooth=False)
def bloom(R, kind, at, lean):
    tints, r = KINDS[kind]; c = R.choice(tints); r *= R.uniform(.72, 1.12); ph = R.uniform(0, tau); rot = (lean[1] * -.9 + R.uniform(-.2, .2), lean[0] * .9 + R.uniform(-.2, .2), ph); P = []
    if kind in ('peony', 'rose'):
        n = 5 if kind == 'rose' else 7; ruff = lambda a, q, z: q * (1 + .15 * math.sin(a * n + z / r * 2.2) + .06 * math.sin(a * 3 + 1))
        P.append(lathe([(.30 * r, -.50 * r), (r, .04 * r), (.72 * r, .16 * r)], 9 if kind == 'peony' else 7, 'petal', tone(c, R.uniform(.8, 1.05)), rfn=ruff, lo=7, deg=180))
        P.append(lathe([(.74 * r, .02 * r), (.62 * r, .42 * r), (.40 * r, .24 * r), (0, .40 * r)], 8 if kind == 'peony' else 6, 'petal', tone(c, R.uniform(.5, .75)), rfn=lambda a, q, z: ruff(a + .6, q, z), lo=6, deg=180))
    elif kind == 'daisy':
        P.append(lathe([(.12 * r, -.10 * r), (r, .06 * r), (0, .12 * r)], 14, 'petal', tone(c, R.uniform(.85, 1.05)), rfn=lambda a, q, z: q * (1 if q < .5 * r else .86 + .16 * math.cos(a * 7)), lo=14)); P.append(lathe([(.32 * r, .08 * r), (0, .26 * r)], 6, 'petal', tone('#a5751f', 1), lo=5))
    elif kind == 'iris':
        for i in range(6): a = i * tau / 6; up = i % 2; P.append(move(mesh([(0, 0, 0), (.36 * r, .45 * r, (.75 if up else .10) * r), (0, (.62 if up else 1.15) * r, (1.35 if up else -.42) * r), (-.36 * r, .45 * r, (.75 if up else .10) * r)], [(0, 1, 2, 3), (3, 2, 1, 0)], 'petal', tone(c, .8 if up else 1.1), smooth=False), rot=(0, 0, a)))
    else:           # a spike or a panicle of many small flowers: a rough cone
        h = r * (4.2 if kind == 'stock' else 3.0); m = 6; P.append(lathe([] + [(r * (1 - .72 * (i / m) ** 1.3) * (1 if i % 2 else .74), h * (i / m - .45)) for i in range(m)] + [(0, h * .56)], 6, 'petal', tone(c, R.uniform(.75, 1.05)), rfn=lambda a, q, z: q * (1 + .20 * math.sin(a * 5 + z / r * 7)), lo=6, deg=180))
    return [move(p, at, rot) for p in P]
def pail(R, at, kind, r=.105, h=.215):
    """a zinc pail, dented and wet, with one kind of flower standing in it"""
    x, y, z = at; dent = R.uniform(0, tau); P = [lathe([(0, 0), (r * .80, 0), (r * .95, h * .72), (r * .985, h * .75), (r, h), (r * 1.045, h + .004), (r * .95, h + .004), (r * .92, h * .8), (0, h * .8)], 16, 'tin', tone(R.choice(['#5d6466', '#53595a', '#696d69']), 1), at=at, rfn=lambda a, q, v: q * (1 - .045 * max(0, math.cos(a - dent)) ** 6 * math.sin(math.pi * min(1, v / h))))]
    tall = {'lilac': .13, 'iris': .19, 'stock': .13, 'daisy': .15}.get(kind, .10)
    n = {'rose': 19, 'peony': 13, 'daisy': 20, 'stock': 18, 'lilac': 12, 'iris': 15}[kind]; full = R.uniform(.75, 1.05); n = int(n * full)   # some pails are half sold
    for i in range(n):
        a = i * 2.399 + R.uniform(-.3, .3); q = math.sqrt((i + .5) / n); out = Vector((math.cos(a), math.sin(a), 0)); top = Vector((x, y, z + h)) + out * r * q * 1.38 + Vector((0, 0, tall * (1.10 - .62 * q * q) + R.uniform(-.018, .022))); foot = Vector((x, y, z + h * .8)) + out * r * q * .6
        P.append(T([foot, top - Vector((0, 0, .008))], .0028, 'leaf', tone('#46583a', R.uniform(.8, 1.1)), 3, caps=False, lo=3)); P += bloom(R, kind, top, out * q)
    for i in range(28 if kind != 'iris' else 18):
        a = i * 2.399 + 1; q = R.uniform(.15, 1.0); out = Vector((math.cos(a), math.sin(a), 0)); foot = Vector((x, y, z + h * .86)) + out * r * q * .75; L = R.uniform(.07, .13) * (1.5 if kind == 'iris' else 1); P.append(leaf(R, foot, foot + out * L * (.35 + .75 * q) + Vector((0, 0, L * (1.25 - .75 * q))), .007 if kind == 'iris' else R.uniform(.013, .024), R.choice(GREEN)))
    return P
def stand(R, OAK):
    """stepped stand, weathered; the same steps and places as before"""
    W = tone('#5b4c3c', 1); P = [box(1.5, .11, .025, (0, y + d, z), 'wood', tone('#5b4c3c', R.uniform(.75, 1.15)), .003) for y, z in ((0, .295), (-.32, .575)) for d in (-.113, 0, .113)] + [box(.045, .045, (.575 if y < -.3 else .295), (s * .7, y, 0), 'wood', W) for s in (-1, 1) for y in (.12, -.42)] + [box(.03, .56, .05, (s * .70, -.15, .235), 'wood', W) for s in (-1, 1)]
    order = ['rose', 'daisy', 'stock', 'peony', 'iris', 'peony', 'lilac', 'rose', 'stock', 'rose', 'daisy', 'peony']; k = 0
    for y, z in ((0, .32), (-.32, .60), (.36, 0)):
        for x in (-.56, -.19, .19, .56): P += pail(R, (x + R.uniform(-.02, .02), y + R.uniform(-.015, .015), z), order[k], .105 * R.uniform(.92, 1.07), .215 * R.uniform(.92, 1.08)); k += 1
    for i in range(16): a = R.uniform(0, tau); x, y = R.uniform(-.75, .75), R.uniform(.30, .62); P.append(leaf(R, (x, y, .004), (x + math.cos(a) * .045, y + math.sin(a) * .045, .005), .007, R.choice(GREEN)))
    return P
def can(R):
    """milk can of tinned sheet, carried by its grip, which is the origin: a dented belly with two hoops, a sloping shoulder, a lid over the neck held by a chain"""
    C = tone('#6f706a', 1); dent = lambda a, q, z: q * (1 - .035 * max(0, math.cos(a - 1.1)) ** 8 * math.exp(-((z + .33) / .06) ** 2) - .025 * max(0, math.cos(a - 3.9)) ** 10 * math.exp(-((z + .26) / .05) ** 2))
    P = [lathe([(0, -.452), (.094, -.452), (.096, -.46), (.104, -.46), (.105, -.448), (.1015, -.444), (.1015, -.405), (.1045, -.402), (.1045, -.393), (.1015, -.390), (.1015, -.232), (.1045, -.229), (.1045, -.220), (.1015, -.217), (.099, -.200), (.088, -.178), (.064, -.150), (.052, -.136), (.0495, -.118)], 26, 'tin', C, rfn=dent), lathe([(.0495, -.122), (.058, -.120), (.0585, -.092), (.054, -.086), (.030, -.080), (.012, -.078), (.010, -.066), (.016, -.060), (0, -.056)], 20, 'tin', tone(C, 1.12))]
    P.append(T(spline([(-.103, 0, -.225), (-.108, 0, -.12), (-.075, 0, -.022), (0, 0, 0), (.075, 0, -.022), (.108, 0, -.12), (.103, 0, -.225)], 4), .0048, 'iron', '#3a3a38')); P.append(T([(-.035, 0, 0), (.035, 0, 0)], .0105, 'wood', '#5a4028', 8)); P += [box(.012, .03, .034, (s * .102, 0, -.242), 'tin', tone(C, .8), .002) for s in (-1, 1)]; P.append(T(spline([(.016, .004, -.062), (.050, .035, -.080), (.070, .055, -.125), (.080, .062, -.180)], 4), .0022, 'iron', '#333331', 4)); return P
def posy(R, kind, at, n, w, lean=(0, 0), cuff=False):
    """a tied bunch as it is sold: heads close together, a collar of leaf, stalks below; at = where the string goes round"""
    A = Vector(at); L = Vector((lean[0], lean[1], 1)).normalized(); P = []
    for i in range(n):
        a = i * 2.399 + R.uniform(-.2, .2); q = math.sqrt((i + .5) / n); out = Vector((math.cos(a), math.sin(a), 0)); top = A + L * (.105 - .035 * q * q + R.uniform(-.008, .010)) + out * w * q; P += bloom(R, kind, top, out * q * .8 + Vector((lean[0], lean[1], 0)) * .8)
        P.append(T([A - L * .10 + out * -.012 * q, A, top - L * .006], .0024, 'leaf', tone('#46583a', R.uniform(.7, 1.1)), 3, caps=False, lo=3))
    for i in range(7): a = i * 2.399 + .7; q = R.uniform(.5, 1); out = Vector((math.cos(a), math.sin(a), 0)); P.append(leaf(R, A + L * .02, A + L * R.uniform(.05, .09) + out * w * (.7 + .65 * q), .015, R.choice(GREEN)))
    if cuff: P.append(lathe([(.010, -.095), (.024, -.02), (.046, .035), (.075, .072), (.073, .072), (.044, .036), (.022, -.02), (.008, -.095)], 14, 'paper', '#b9b09a', at=at, rfn=lambda a, q, z: q * (1 + .07 * math.sin(a * 7) * (z > 0))))
    return P
def tray(R):
    P = []; kinds = ['rose', 'stock', 'daisy', 'rose', 'peony', 'stock', 'daisy', 'rose']
    for i, k in enumerate(kinds): a, r = i * 2.4, .082 * math.sqrt(i); x, y = math.cos(a) * r, math.sin(a) * r * .72; P += posy(R, k, (x * .86, y * .86, .115 + R.uniform(-.01, .012)), 6 if k != 'peony' else 4, .042, (x * 1.6, y * 1.6))
    return P
def hand_bunch(R): return posy(R, 'rose', (0, 0, 0), 12, .058, cuff=True)
