"""Road and footway: setts, woodblock, granite, asphalt, slabs, gravel. Courses run along u, so u goes across the road."""
from lib import *
def stones(name, metres, lo=.05, hi=.24, thr=0., sig=.05):
    """cuts single stones out of a photo-scanned pavement: [(rgb, height m, inside mask)], long side along x"""
    c, h = src(name, 2048); P = 2048 / metres; c2 = np.tile(c, (2, 2, 1)); H = h - blur(h, sig * P); H /= H.std(); H2 = np.tile(blur(H, 1.5), (2, 2)); h2 = np.tile(h, (2, 2))
    m = nd.binary_opening(H2 > thr, iterations=int(.008 * P)); lab, k = nd.label(m); out = []
    for i, sl in enumerate(nd.find_objects(lab)):
        if sl is None or sl[0].start < 4 or sl[1].start < 4 or sl[0].start >= 2048 or sl[1].start >= 2048 or sl[0].stop > 4090 or sl[1].stop > 4090: continue
        q = (lab[sl] == i + 1); hh, ww = q.shape
        if not (lo * P < min(hh, ww) and max(hh, ww) < hi * P): continue
        q = nd.binary_fill_holes(q); pts = cv2.findNonZero(q.astype(np.uint8)); (cx, cy), (w, l), a = cv2.minAreaRect(pts)
        if q.sum() / (w * l) < .80: continue
        if w < l: w, l, a = l, w, a + 90
        if w / l > 2.2: continue
        p = 1.12; W, L_ = int(w * p), int(l * p); M = cv2.getRotationMatrix2D((cx + sl[1].start, cy + sl[0].start), a, 1); M[0, 2] += W / 2 - cx - sl[1].start; M[1, 2] += L_ / 2 - cy - sl[0].start
        f = lambda z, b=cv2.BORDER_REFLECT: cv2.warpAffine(z, M, (W, L_), flags=cv2.INTER_CUBIC, borderMode=b)
        full = np.zeros(lab.shape, f32) if False else None
        msk = np.pad(q, 40).astype(f32); M2 = M.copy(); M2[:, 2] += M[:, :2] @ np.array([sl[1].start - 40, sl[0].start - 40]); mm = cv2.warpAffine(msk, M2, (W, L_), flags=cv2.INTER_LINEAR)
        out.append((np.clip(f(c2), 0, 1), f(h2), mm, w / P, l / P))
    return out
def lay(b, pool, n, T, joint, seed, relief):
    """puts one scanned stone in every cell of the bond, whole across the tile edge"""
    g = np.random.default_rng(seed); col = np.zeros((n, n, 3), f32); hgt = np.zeros((n, n), f32); msk = np.zeros((n, n), f32); ids = np.zeros((n, n), np.int32); px = n / T; used = np.zeros(len(pool))
    for k, (x, y, w, d) in enumerate(b.cells):
        j = joint * g.uniform(.6, 1.5); w2, d2 = w - j, d - j * g.uniform(.7, 1.2); asp = np.array([p[3] / p[4] for p in pool]); s = np.abs(np.log(asp / (w2 / d2))) + used * .35 + g.uniform(0, .25, len(pool)); i = int(np.argmin(s)); used[i] += 1; c, h, m, _, _ = pool[i]
        if g.random() < .5: c, h, m = c[::-1], h[::-1], m[::-1]
        if g.random() < .5: c, h, m = c[:, ::-1], h[:, ::-1], m[:, ::-1]
        W, D = int(round(w2 * 1.12 * px)), int(round(d2 * 1.12 * px)); a = g.normal(0, 1.3)
        M = cv2.getRotationMatrix2D((c.shape[1] / 2, c.shape[0] / 2), a, 1); R = lambda z, bd: cv2.resize(cv2.warpAffine(z, M, z.shape[1::-1], borderMode=bd), (W, D), interpolation=cv2.INTER_AREA if W < z.shape[1] else cv2.INTER_CUBIC)
        c, h, m = R(c, cv2.BORDER_REFLECT), R(h, cv2.BORDER_REFLECT), R(m, cv2.BORDER_CONSTANT); q = m > .5; dist = cv2.distanceTransform(q.astype(np.uint8), cv2.DIST_L2, 5) / px
        if q.sum() < 20: continue
        yy, xx = np.mgrid[0:D, 0:W].astype(f32); A = np.dstack([xx[q], yy[q], np.ones(q.sum())])[0]; co, *_ = np.linalg.lstsq(A, h[q], rcond=None); hh = h - (co[0] * xx + co[1] * yy + co[2]); sd = np.std(hh[q]) + 1e-6; hh = np.clip(hh / sd, -3, 2.2)
        r = g.uniform(.022, .038); t = np.clip(dist / r, 0, 1); dome = np.sqrt(np.clip(1 - (1 - t) ** 2, 0, 1)); tilt = (xx / W - .5) * g.normal(0, .0035) + (yy / D - .5) * g.normal(0, .003)
        z = relief[0] * dome + hh * relief[1] * t + tilt + g.normal(0, relief[2])
        I = np.ix_((np.arange(D) + int((y + d / 2) * px - D / 2)) % n, (np.arange(W) + int((x + w / 2) * px - W / 2)) % n)
        e = m * (m > msk[I]); up = e > .02; e = smooth(.25, .75, m) * up; col[I] = mix(col[I], c, E(e)); hgt[I] = mix(hgt[I], z, e); msk[I] = np.maximum(msk[I], m * up); ids[I] = np.where(e > .5, k, ids[I])
    return col, hgt, msk, ids
def setts():
    """grès de Fontainebleau setts, 12 to 13 cm courses, stones 14 to 21 cm long"""
    n, T = 2048, 3.2; g = np.random.default_rng(5); R = 26; rows = g.uniform(.93, 1.07, R); rows *= T / rows.sum()
    off = [0.]
    def J(i): w = g.uniform(.138, .212, 18); w *= T / w.sum(); return np.cumsum(w) + g.uniform(0, T)
    b = Bond(n, T, rows, J, 11); pool = stones('cobblestone_05', 2.1) + stones('cobblestone_floor_08', 2.) + stones('PavingStones070', 2.2) + stones('cobblestone_01', 1.6) + stones('cobblestone_square', 1.9); print('stones', len(pool))
    c, h, m, ids = lay(b, pool, n, T, .009, 3, (.013, .0012, .0028)); N = len(b.cells)
    # each stone is moved to a measured sandstone colour, with its own photographed detail
    L = lum(c); cnt = np.bincount(ids.ravel(), (m > .5).ravel(), N) + 1; mean = np.bincount(ids.ravel(), (L * (m > .5)).ravel(), N) / cnt; det = np.clip(L / np.maximum(mean[ids], .01), .35, 2.); chroma = np.clip(c / np.maximum(E(L), .01), .6, 1.5); chroma = 1 + (chroma - 1) * .22
    pal = np.array([rgb(118, 113, 105), rgb(108, 105, 101), rgb(126, 119, 107), rgb(98, 95, 91), rgb(118, 109, 99), rgb(130, 124, 114), rgb(105, 104, 103)]); base = pal[g.choice(7, N, p=[.27, .2, .17, .12, .1, .07, .07])] * g.normal(1, .10, N)[:, None]
    col = base[ids] * chroma * E(det ** .9); crown = smooth(.004, .013, h); col *= E(.86 + .2 * crown)      # tops polished pale by iron tyres
    # joints: sand, horse dung ground fine, small gravel
    s, sh = src('gravelly_sand', 1024); d, dh = src('dirt', 1024); a, ah = src('sandy_gravel', 1024); w = E(smooth(-.8, 1., fbm(n, 21, 1.4, 3, 120))); J_ = mix(level(take(s, n), .135, .3, rgb(132, 120, 102)), level(take(d, n), .075, .7), w) * E(flat(take(lum(a), n), 12) ** 1.5)
    fill = .0026 + .0030 * fbm(n, 22, 1.6, 2, 90) + (take(sh, n) - .3) * .004 + (take(ah, n) - .5) * .0025
    over = fill + .0008 * fbm(n, 24, .9, 60, 400); stone = np.where(m > .02, h, -.02); t = smooth(-.0009, .0009, stone - over) * smooth(.3, .6, m); H = mix(over, np.maximum(stone, over - .001), t)
    col = mix(J_, col, E(t)); edge = np.exp(-np.maximum(stone - over, 0) / .003) * t; col *= 1 - E(edge) * .22
    dust = smooth(-.2, 2., fbm(n, 23, 1.5, 2, 200)) * .5 * (1 - .4 * crown); col = mix(col, J_ * 1.05, E(dust)); col *= E(1 + .05 * fbm(n, 25, 1.8, 1, 12))
    H += t * .0004 * fbm(n, 26, .8, 80, 700); rough = mix(.94, .74 - .16 * crown + .12 * (1 - np.clip(det, 0, 1)), t) + dust * .12
    save('setts', level(col, .15), H, rough, T, (74, 82, 66), ao=.8)
def woodblock():
    """pavé de bois: pine blocks on end, 8 cm courses across the street, blocks 15 to 22 cm, tarred joints, ground-in dung"""
    n, T = 1024, 1.92; ch = T / 24; g = np.random.default_rng(6)
    def J(i): w = g.uniform(.86, 1.14, 10); w *= T / w.sum(); return np.cumsum(w) + (i % 2) * .096 + g.normal(0, .012)
    b = Bond(n, T, [ch] * 24, J, 131, .0016, 70, .010); ang = g.uniform(0, 2 * np.pi, b.N); R = g.uniform(.03, .30, b.N); X = b.dl - .095 + (np.cos(ang) * R)[b.L]; Y = b.dt - .04 + (np.sin(ang) * R)[b.L]
    rr = np.hypot(X, Y) + fbm(n, 133, 1.4, 3, 40) * .0022; ph = rr / b.per(.0030, .0062); ring = ph % 1; ring = np.where(ring < .75, ring / .75, (1 - ring) / .25).astype(f32); wear = b.per(.25, 1.) * np.clip(.7 + .35 * fbm(n, 134, 1.3, 2, 30), 0, 1.3)
    s, sh = src('sandy_gravel', 1024); d, dh = src('dirt', 1024); st, sth = src('stadium_limestone_gravel_floor', 1024); fl, fh = b.crop(flat(lum(s), 20)), b.crop(norm(flat(sh + .1, 9)))
    pal = [rgb(84, 77, 68), rgb(78, 72, 64), rgb(90, 82, 72), rgb(73, 68, 62), rgb(82, 77, 70)]; col = b.pick(pal, [.3, .25, .15, .15, .15]) * E((1 + b.gauss(.085)) * (1 - ring * .42 * wear) * fl ** 1.6)
    ck = np.zeros((n, n), f32); th = np.arctan2(Y, X); spk = b.per(0, 6.28); ck = smooth(.9975, .9995, np.cos((th - spk) * 1 + fbm(n, 137, 1., 8, 90) * .03)) * (b.per() < .3) * smooth(.004, .02, rr); col *= 1 - E(ck) * .6     # drying shakes
    dd = b.d + fbm(n, 135, 1., 10, 150) * .0011; j = 1 - smooth(.0012, .0044, dd); tar = smooth(-.3, .9, fbm(n, 136, 1.6, 2, 25) + b.gauss(.2)); jc = mix(rgb(58, 52, 45), rgb(26, 24, 23), E(tar)) * E(flat(lum(d), 10))
    dung = smooth(-.4, 1.8, fbm(n, 138, 1.3, 4, 120)); fib = np.clip(fbm(n, 139, .7, 40, 260), 0, 3) * .12; dc = level(d, .085, .7, rgb(102, 90, 70)) * E(1 + fib); col = mix(col, dc, E(dung * .62)); col = mix(col, jc, E(j)); col *= 1 - E(np.exp(-np.maximum(dd - .005, 0) / .007) * (1 - j)) * .3
    grit = smooth(.80, .95, norm(sth)); col = mix(col, rgb(120, 116, 108) * np.ones(3), E(grit * .28 * (1 - j)))
    h = b.gauss(.0007) + (X * b.gauss(.012) + Y * b.gauss(.02)) - ring * .0009 * wear + (fh - .5) * .0012 - .0035 * np.exp(-np.maximum(dd, 0) / .009) - ck * .002 + grit * .0006; h = mix(h, -.0065 + dung * .0025 + .0006 * fbm(n, 140, .8, 30, 200), j) + .0010 * fbm(n, 141, 1.6, 1, 10)
    rough = mix(.80 + .1 * dung - .06 * wear, mix(.8, .34, tar), j); save('woodblock', level(calm(col, .75), .085), h, rough, T, (76, 84, 70))
def clean_granite(px):
    c, h = src('granite_tile_03', px); k = px; q = c[int(.02 * k):int(.30 * k), int(.02 * k):int(.31 * k)]; q = np.hstack([q, q[:, ::-1]]); return np.vstack([q, q[::-1]])
def granite():
    """kerb granite, hammer-dressed, no joints (the kerb stones are geometry)"""
    n, T = 1024, 1.; p = cv2.resize(clean_granite(2600), (n, n), interpolation=cv2.INTER_AREA); L = lum(p); L = flat(L, 30); a = src('beige_wall_002', n)[1]
    col = rgb(142, 139, 134) * E(np.clip(L, .2, 2.4) ** .75) * (1 + E(flat(p[..., 0] / np.maximum(p[..., 2], .01), 40) - 1) * np.array([.18, .02, -.12]))
    pits = spots(n, 4, 2600, 2., 7., 3, .5); wear = fbm(n, 5, 1.7, 1, 30); col *= E((1 - pits * .28) * (1 + wear * .06)); st = smooth(.4, 2.6, fbm(n, 7, 1.1, 5, 90)); col = mix(col, col * np.array([.72, .69, .64]), E(st * .5))
    h = -pits * .0011 + .0006 * fbm(n, 6, 1.4, 6, 60) + .00022 * fbm(n, 8, .4, 80, 400) + (flat(a + .3, 20) - 1) * .0008; save('granite', level(col, .24), h, .72 + pits * .15 + st * .08 - .05 * np.clip(wear, -1, 1), T, (70, 74, 60))
def asphalt():
    """asphalte coulé footway of the 1890s: trowelled Seyssel mastic, patched, cracked, dusty grey"""
    n, T = 1024, 3.; a, ah = src('asphalt_04', n, True); f, fh = src('clean_asphalt', n); s, sh = src('sandy_gravel', n); g = np.random.default_rng(9); L = flat(lum(a), 120) * flat(lum(s), 8) ** 1.2; m = T / n
    y, x = np.mgrid[0:n, 0:n]; wx, wy = fbm(n, 31, 1.5, 2, 60) * 3, fbm(n, 32, 1.5, 2, 60) * 3; patch = np.zeros((n, n), f32); edge = np.zeros((n, n), f32); tone = np.zeros((n, n), f32)
    for cx, cy, w, d, t in [(230, 300, 150, 95, .10), (720, 640, 110, 170, -.08), (560, 130, 70, 60, .12), (90, 840, 80, 60, -.07)]:
        u = np.abs((x + wx - cx + n / 2) % n - n / 2) - w; v = np.abs((y + wy - cy + n / 2) % n - n / 2) - d; r = np.maximum(u, v) + np.clip(np.minimum(u, v) + 14, 0, None) * .5; k = 1 - smooth(-1.5, 1.5, r); patch = np.maximum(patch, k); tone += k * t; edge = np.maximum(edge, np.exp(-np.abs(r) / 1.8))
    seams = np.zeros((n, n), f32); r = np.abs(((y + wy * 1.5) % (n / 2)) - n / 4 - 40); seams = np.exp(-r / 1.6)         # joints between day's work
    ck = cracks(n, 33, 13, 420, 1.2, .32, .35); ckw = blur(ck, 1.); tr = fbm(n, 34, 1.7, 1, 14, ax=1, ay=.6); bloom = fbm(n, 35, 1.6, 2, 160)
    col = rgb(112, 111, 109) * E(np.clip(L, .5, 1.6) * (1 + tr * .055 + bloom * .06 - tone)); spit = spots(n, 36, 260, 2.5, 10, 2., .4); col *= 1 - E(spit * .22); stain = smooth(1.1, 2.3, fbm(n, 37, 1.6, 2, 80)); col *= 1 - E(stain * .18)
    grit = smooth(.86, .97, norm(sh)); col = mix(col, rgb(165, 158, 146) * np.ones(3), E(grit * .3)); dirt = np.clip(ckw * 1.3 + edge * .5 + seams * .45, 0, 1); col = mix(col, rgb(44, 41, 38) * np.ones(3), E(dirt * .8))
    dust = smooth(-.4, 2, fbm(n, 38, 1.5, 1, 50)); col = mix(col, rgb(142, 136, 125) * np.ones(3), E(dust * .3))
    h = .0014 * fbm(n, 39, 1.9, 1, 14) + .00045 * fbm(n, 40, 1.4, 14, 120) + (flat(sh + .3, 10) - 1) * .0009 + patch * .0016 - ck * .0045 - seams * .0018 - edge * .0014; rough = .80 - .06 * smooth(0, 1.5, tr) * (1 - dust) + dirt * .1 + dust * .1 - patch * .05
    save('asphalt', level(col, .15, 1.), h, rough, T, (78, 84, 70))
def slabs():
    """stone-slab footway: granite and lava dalles in courses 50 to 65 cm deep"""
    n, T = 1024, 3.6; g = np.random.default_rng(14); rows = np.array([.62, .55, .66, .58, .62, .57]); rows *= T / rows.sum()
    def J(i): w = g.uniform(.6, 1.2, 4); w *= T / w.sum(); return np.cumsum(w) + g.uniform(0, T)
    b = Bond(n, T, rows, J, 161, .0022, 30, .012); gr = flat(lum(cv2.resize(clean_granite(2048), (900, 900), interpolation=cv2.INTER_AREA)), 25); a, ah = src('asphalt_04', 1000, True); p, ph = src('stone_pavers', 1024); s, sh = src('sandstone_cracks', 1024); sg, sgh = src('sandy_gravel', 1024)
    v = b.crop(np.clip(gr, .5, 1.7)) ** .5 * b.crop(flat(lum(a), 60)) ** 1.2 * b.crop(flat(lum(sg), 12)); pal = [rgb(134, 131, 125), rgb(122, 121, 119), rgb(146, 141, 131), rgb(112, 111, 112), rgb(138, 130, 118)]; col = b.pick(pal, [.3, .25, .18, .15, .12]) * E(v * (1 + b.gauss(.07)))
    dd = b.d + fbm(n, 164, 1.1, 10, 120) * .0022; j = 1 - smooth(.003, .010, dd); d, dh = src('dirt', 1024); col *= 1 - E(np.exp(-np.maximum(dd, 0) / .03) * (1 - j)) * .24; st = smooth(.3, 2.2, fbm(n, 165, 1.6, 1, 80)); col = mix(col, col * np.array([.6, .56, .5]), E(st * .6)); col = mix(col, level(d, .07, .7), E(j)); ck = cracks(n, 166, 5, 260, 1.2, .2, .1); col *= 1 - E(ck * .5)
    sp = spots(n, 167, 260, 2, 7, 2, .4); col *= 1 - E(sp * .2); wear = blur(b.d, 12); h = b.gauss(.0018) + (b.dl - .4) * b.gauss(.0035) + (b.dt - .3) * b.gauss(.004) - .006 * np.exp(-np.maximum(dd, 0) / .014) + (b.crop(norm(flat(sh + .2, 40))) - .5) * .0022 + (b.crop(sgh) - .5) * .0010 - ck * .003 + .0012 * fbm(n, 168, 1.8, 2, 20)
    h = mix(h, -.012 + (dh - .5) * .003 + .001 * fbm(n, 169, 1., 20, 200), j); save('slabs', level(col, .2), h, .76 + .1 * j + .08 * st - b.per(0, .08), T, (78, 84, 70))
def gravel():
    """stabilised sand and fine gravel of squares and boulevard gardens"""
    n, T = 1024, 2.; a, ah = src('stadium_limestone_gravel_floor', n); s, sh = src('gravelly_sand', n); f, fh = src('gravel_floor_02', n); w = smooth(-.3, 1.6, fbm(n, 41, 1.5, 2, 50)); La, Ls, Lf = (flat(lum(x), 60) for x in (a, s, f))
    col = rgb(160, 149, 130) * E(mix(La ** 1.2, mix(Ls ** 1.1, Lf, .4), w)) * (1 + (flat(a[..., 0] / np.maximum(a[..., 2], .01), 50) - 1)[..., None] * np.array([.3, 0, -.3])); st = smooth(.7, .95, norm(ah)); damp = .5 * smooth(-.5, 2, fbm(n, 43, 1.1, 4, 60)); col *= 1 - E(damp) * np.array([.22, .25, .3])
    leaf = spots(n, 44, 90, 2.5, 7, 2, .3, 1.); col = mix(col, rgb(92, 74, 50) * np.ones(3), E(leaf * .6)); h = norm(flat(ah + .3, 40)) * .0045 * (1 - .5 * w) + norm(flat(fh + .3, 30)) * .0035 * w + sh * .002 + .004 * fbm(n, 42, 1.9, 1, 16) + leaf * .0012
    save('gravel', level(col, .27, .85), h, .93 - st * .06 - damp * .05, T, (74, 82, 66))
SETS = dict(setts=setts, woodblock=woodblock, granite=granite, asphalt=asphalt, slabs=slabs, gravel=gravel)
