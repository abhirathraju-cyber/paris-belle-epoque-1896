"""Façades and roofs. v is up."""
from lib import *
def stoneface(b, n):
    """Lutetian limestone surface, one window per block: (tone about 1, height m, pits)"""
    p, ph = src('white_plaster_02', 1100, True); q, qh = src('grey_plaster', 1300, True); w, wh = src('beige_wall_002', 1500); c, ch = src('Concrete034', 1200); s, sh = src('sandstone_cracks', 1500)
    cr = b.crop if b else (lambda a: take(a, n)); 
    if not b: p, ph = src('white_plaster_02', n, True); q, qh = src('grey_plaster', n, True); w, wh = src('beige_wall_002', n); c, ch = src('Concrete034', n); s, sh = src('sandstone_cracks', n)
    t = cr(flat(lum(p), 90)) ** 1.0 * cr(flat(lum(q), 60)) ** .55 * cr(flat(lum(c), 90)) ** .8; h = (cr(norm(flat(wh + .4, 25))) - .5) * .0011 + (cr(norm(flat(sh + .4, 30))) - .5) * .0012 + (cr(norm(flat(ph + .4, 30))) - .5) * .0008; return t, h
def soot(col, n, seed, T, k=1.):
    """coal soot: mottled grey-black film with rain-washed paler areas, no single feature strong enough to repeat"""
    a = fbm(n, seed, 1.0, 3, 90, ax=.6, ay=1.); st = fbm(n, seed + 1, 1.0, 5, 120, ax=.18, ay=1.); fine = fbm(n, seed + 2, .7, 40, 400); f = np.clip(.42 + .075 * a + .065 * st + .05 * fine, 0, .95) * k; return mix(col, rgb(74, 72, 69) * E(.75 + .25 * lum(col) / lum(col).mean()), E(f)), f
def ashlar():
    """pierre de taille: 35 cm courses, blocks 55 to 105 cm, joints 3 to 4 mm in lime mortar, sooted"""
    n, T = 2048, 4.2; g = np.random.default_rng(5); cuts = []
    for i in range(12):
        for _ in range(400):
            w = g.uniform(.55, 1.05, 5); w *= T / w.sum(); c = np.sort((np.cumsum(w) + g.uniform(0, T)) % T)
            ok = all(np.abs((c[:, None] - o[None] + T / 2) % T - T / 2).min() > .11 for o in (cuts[-1:] + (cuts[:1] if i == 11 else [])))
            if ok: break
        cuts.append(c)
    b = Bond(n, T, [.35] * 12, lambda i: cuts[i], 11, .0007, 60); t, fh = stoneface(b, n); pal = [rgb(196, 189, 174), rgb(190, 183, 168), rgb(200, 193, 177), rgb(184, 177, 162), rgb(193, 185, 169)]
    col = b.pick(pal, [.3, .25, .2, .13, .12]) * E(t * (1 + b.gauss(.045))); bed = fbm(n, 12, 1.1, 6, 200, ax=1, ay=.12); col *= E(1 + bed * .022); shell = spots(n, 13, 3600, 1.2, 5, 2.6, .5, 1.2) * (b.per() < .55); col *= 1 - E(shell * .32); col, f = soot(col, n, 14, T); col *= E(1 + b.gauss(.045))
    dd = b.d + fbm(n, 17, 1., 30, 400) * .0005; nick = spots(n, 18, 700, 2, 9, 2.4, .4, .6) * (b.d < .012); j = np.maximum(1 - smooth(.0011, .0030, dd), nick * (b.d < .006)); mort = smooth(-.6, .7, fbm(n, 19, 1.3, 3, 60)); jc = mix(rgb(70, 66, 60), rgb(158, 151, 138), E(mort)); col *= 1 - E(np.exp(-np.maximum(dd, 0) / .012)) * .13; col = mix(col, jc * E(.8 + .2 * t), E(j * .9)); col *= 1 - E(np.exp(-b.dt / .05) * .07)
    h = fh + b.gauss(.0007) + (b.dl - .4) * b.gauss(.0012) + (b.dt - .17) * b.gauss(.0025) - shell * .0016 - .0022 * np.exp(-np.maximum(dd, 0) / .0035) - nick * .003 + bed * .00012; h = mix(h, -.0055 + mort * .0035, j); save('ashlar', level(calm(col, .62), .27), h, .84 + .06 * j + .05 * f, T, (76, 82, 62), rows=12)
def limestone():
    """the same stone without joints, for carved and moulded parts"""
    n, T = 1024, 2.; t, fh = stoneface(None, n); bed = fbm(n, 12, 1.1, 4, 160, ax=1, ay=.12); shell = spots(n, 23, 1500, 1.2, 5, 2.6, .5, 1.2); col = rgb(193, 186, 172) * E(t * (1 + bed * .025) * (1 - shell * .3)); col, f = soot(col, n, 24, T)
    h = fh - shell * .0016 + bed * .00015; save('limestone', level(calm(col, .6), .29), h, .84 + .06 * f, T, (76, 84, 66))
def plaster():
    """lime and gypsum render of the old houses: dirty off-white, trowel waves, stains, hairline cracks, small losses"""
    n, T = 1024, 3.; a, ah = src('Plaster006', n); p, ph = src('grey_plaster', n, True); q, qh = src('PaintedPlaster017', n); w, wh = src('white_plaster_02', n, True); t = flat(lum(a), 110) ** .8 * flat(lum(p), 70) ** .6 * flat(lum(w), 70) ** .8
    st = fbm(n, 31, 1.1, 4, 140, ax=.13, ay=1.); mo = fbm(n, 32, 1.2, 3, 80); ck = np.maximum(cracks(n, 33, 7, 420, 1.2, .22, .3, .6), .6 * cracks(n, 34, 16, 110, 1.2, .35, .4)); ckw = blur(ck, 2.2)
    col = rgb(206, 199, 184) * E(t * (1 + .05 * mo)); damp = smooth(-.5, 2.4, fbm(n, 35, 1.2, 3, 90)); col = mix(col, col * np.array([.80, .75, .66]), E(damp * .55)); col *= 1 - E(np.clip(st * .10 + .10, 0, .4)); col *= 1 - E(np.clip(ck * .55 + ckw * .5, 0, .8))
    patch = smooth(3.15, 3.23, fbm(n, 36, 1.6, 3, 90) + .12 * fbm(n, 37, .8, 40, 200)); g_, gh = src('sandy_gravel', n); col = mix(col, rgb(160, 145, 120) * E(flat(lum(g_), 12) ** 1.6), E(patch * .85)); rim = np.clip(blur(patch, 2) - patch, 0, 1); col *= 1 - E(rim * .25)
    h = .0016 * fbm(n, 38, 1.7, 3, 40) + (norm(flat(ah + .4, 50)) - .5) * .0022 + (norm(flat(ph + .4, 25)) - .5) * .0013 + (qh - .5) * .0009 - ck * .0032 - patch * (.0045 - (gh - .5) * .004); save('plaster', level(calm(col, .55), .42), h, .90 - .04 * damp + patch * .05, T, (76, 84, 68))
def zinc_(name, seams):
    """rolled zinc on wood battens (tasseaux) 65 cm apart, 2 m sheets lapped across; dull carbonate grey"""
    n, T = 1024, 1.95; m = T / n; yy, xx = np.mgrid[0:n, 0:n].astype(f32) * f32(m); g = np.random.default_rng(3); w, wh = src('white_plaster_02', n, True); r, rh = src('green_metal_rust', n, True); M, Mh = src('Metal015', n)
    pa = fbm(n, 51, 1.3, 2, 90); st = fbm(n, 52, 1.0, 5, 160, ax=.10, ay=1.); sp = fbm(n, 53, .8, 20, 200); t = flat(lum(M), 60) ** .22 * flat(lum(w), 60) ** .12; col = rgb(146, 150, 153) * E(t * (1 + pa * .045 + st * .05 + sp * .02)); wh_ = smooth(.7, 2.6, fbm(n, 54, 1.1, 5, 120, ax=.35, ay=1.) + sp * .3); col = mix(col, rgb(190, 192, 189) * np.ones(3), E(wh_ * .3)); dk = smooth(.8, 2.4, -pa + st * .6); col = mix(col, rgb(92, 92, 90) * np.ones(3), E(dk * .22))
    h = .0016 * fbm(n, 55, 2., 2, 14) + .00008 * sp + (rh - .5) * .0004; rough = .50 + .12 * wh_ + .1 * dk + .04 * pa
    if seams:
        u = np.abs((xx + .325) % .65 - .325); bat = 1 - smooth(.0185, .0245, u); edge = np.exp(-np.abs(u - .026) / .003); bay = (((xx + .325) // .65) % 3).astype(int); off = np.array([.35, 1.0, 1.62])[bay]; dy = (yy - off) % T; lap = np.exp(-dy / .006) * (1 - bat); tone = np.array([.03, -.045, .015])[bay]; col *= E(1 + tone * (1 - bat)) * (1 - E(edge * .42 * (1 - bat))) * (1 - E(lap * .35)); col *= 1 - E(np.exp(-dy / .10) * .06)
        cd = np.abs((yy - .6 + T / 2) % T - T / 2); cap = np.exp(-cd / .003) * bat; h = h + bat * .036 + (1 - bat) * (.0035 * np.exp(-((T - dy) % T) / .9) - .0008 * np.exp(-u / .06)) - cap * .003; col *= 1 - E(cap * .4); drip = np.exp(-dy / .35) * np.clip(st, 0, 3); col *= 1 - E(drip * .05)
    save(name, level(col, .30), h, rough, T, (76, 84, 74), metal=0)
def zinc(): zinc_('zinc', True)
def zincPlain(): zinc_('zincPlain', False)
def brick_(name, course, length, seed, pal, p, mean, mortar, jw):
    n = 1024; k = 8; T = k * length; R = int(round(T / course / 2) * 2); ch = T / R; g = np.random.default_rng(seed); hw = (length - jw) / 2
    def J(i): o = (length / 2 - hw / 2 - jw / 2 if i % 2 else 0) + g.normal(0, .002); return np.concatenate([np.arange(k) * length + o, np.arange(k) * length + o + length * .665]) + g.normal(0, .0016, 2 * k)
    b = Bond(n, T, [ch] * R, J, seed, .0014, 130, .006); s, sh = src('sandstone_cracks', 1400); a, ah = src('sandy_gravel', 1100); r, rh = src('large_red_bricks', 2048); q = src('white_plaster_02', 900, True)[0]
    f = b.crop(flat(lum(s), 16)) ** 1.0 * b.crop(flat(lum(a), 10)) ** 1.2 * b.crop(flat(lum(q), 40)) ** 1.; col = b.pick([rgb(*c) for c in pal], p) * E(f * (1 + b.gauss(.09))); fire = smooth(.5, 1.9, fbm(n, seed + 7, 1.1, 6, 60) + b.gauss(.8)); col *= 1 - E(fire) * np.array([.35, .28, .2]); col, so = soot(col, n, seed + 20, T, .62)
    dm = b.d + fbm(n, seed + 5, .8, 30, 250) * .0010; e = jw / 2; j = 1 - smooth(e * .55, e * 1.15, dm); mc = rgb(*mortar) * E(flat(lum(take(src('sandy_gravel', n)[0], n)), 8) ** 1.4 * (1 + .1 * fbm(n, seed + 3, 1.3, 3, 40))); col = mix(col, mc, E(j)); col *= 1 - E(np.exp(-b.dt / .005) * (1 - j)) * .2
    h = b.gauss(.0011) + (b.crop(norm(flat(sh + .3, 14))) - .5) * .0022 + (b.crop(ah) - .5) * .0014 - .003 * np.exp(-np.maximum(dm - e, 0) / .004) + b.gauss(.01) * (b.dl - .1); h = mix(h, -.0052 + .0007 * fbm(n, seed + 4, .7, 40, 250), j); save(name, level(col, mean), h, .88 + .05 * j, T, (74, 82, 62))
def brickRed(): brick_('brickRed', .066, .345, 41, [(150, 84, 66), (138, 76, 60), (162, 96, 76), (120, 68, 58), (98, 66, 60)], [.36, .27, .18, .13, .06], .13, (150, 140, 124), .011)
def brickSlim(): brick_('brickSlim', .049, .33, 61, [(146, 78, 64), (156, 88, 70), (132, 70, 60), (116, 64, 58), (166, 104, 84)], [.34, .24, .22, .12, .08], .125, (166, 157, 140), .010)
def roof_(name, w, e, seed, jitter, thick, colour, mean, rough, joint, lich, round_=0.):
    """overlapping flat units: width w, exposed height e. The lower edge stands proud and shades the row below"""
    n = 1024; k = int(round(1.76 / w)); T = k * w; R = int(round(T / e / 2) * 2); e = T / R; b = Bond(n, T, [e] * R, lambda i, g=np.random.default_rng(seed): np.arange(k) * w + (w / 2 if i % 2 else 0) + g.normal(0, jitter * .5, k), seed, .0012, 70)
    lo = b.per(-jitter, jitter); db = b.db + lo + (fbm(n, seed + 3, 1., 20, 250) * .0009); below = 1 - smooth(-.0004, .0010, db)      # a short unit shows the one under it
    side = 1 - smooth(joint * .5, joint * 1.3, np.minimum(b.dl, b.dr)); col, fh, t = colour(b, n); slope = (1 - np.clip(b.db, 0, e) / e); h = slope * thick * 1.25 + b.gauss(thick * .12) + (b.dl - w / 2) * b.gauss(.012) + fh - side * thick * .9 - below * thick
    sh = np.exp(-b.dt / (thick * 1.3)); col *= (1 - E(side * .6)) * (1 - E(sh * .5)) * (1 - E(below * .55)); col *= 1 + E(np.exp(-np.maximum(db, 0) / .03) * .05); L = smooth(1.3, 2.6, fbm(n, seed + 8, .9, 10, 120) + b.gauss(.4)); col = mix(col, rgb(136, 134, 112) * E(t), E(L * lich)); moss = smooth(1.6, 2.6, fbm(n, seed + 9, 1.1, 5, 90)) * np.clip(sh + side + .15, 0, 1); col = mix(col, rgb(66, 68, 44) * np.ones(3), E(moss * lich)); col, _ = soot(col, n, seed + 20, T, .5)
    save(name, level(col, mean), h + moss * .001, rough + .1 * L * lich, T, (76, 82, 66))
def slate():
    def c(b, n): s, sh = src('stone_pavers', 1500); r, rh = src('roof_slates_03', 2048); f = b.crop(np.clip(flat(lum(s), 60), .6, 1.5)) ** .45 * b.crop(np.clip(flat(lum(r[300:1500, 200:1800]), 14), .7, 1.4)) ** .8; pal = [rgb(96, 101, 109), rgb(86, 91, 99), rgb(105, 108, 113), rgb(92, 91, 99), rgb(76, 81, 87)]; return b.pick(pal, [.32, .28, .2, .12, .08]) * E(f * (1 + b.gauss(.08))), (b.crop(norm(flat(sh + .3, 25))) - .5) * .0011, f
    roof_('slate', .22, .11, 81, .0025, .0045, c, .11, .58, .002, .25)
def tile():
    def c(b, n): s, sh = src('clay_roof_tiles_03', 2048); a, ah = src('sandy_gravel', 1100); q = src('sandstone_cracks', 1500); f = b.crop(np.clip(flat(lum(q[0]), 20), .6, 1.5)) ** 1. * b.crop(flat(lum(a), 10)) ** 1.3; pal = [rgb(138, 84, 62), rgb(122, 76, 60), rgb(150, 98, 72), rgb(104, 72, 60), rgb(92, 76, 66), rgb(128, 96, 72)]; return b.pick(pal, [.3, .24, .16, .14, .08, .08]) * E(f * (1 + b.gauss(.1))), (b.crop(norm(flat(q[1] + .3, 20))) - .5) * .0022 + (b.crop(ah) - .5) * .001 + .0018 * np.cos((b.dl / .17 - .5) * np.pi), f
    roof_('tile', .176, .088, 91, .0045, .012, c, .11, .87, .0032, .6)
SETS = dict(ashlar=ashlar, limestone=limestone, plaster=plaster, zinc=zinc, zincPlain=zincPlain, brickRed=brickRed, brickSlim=brickSlim, slate=slate, tile=tile)
