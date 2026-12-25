"""Metal finishes, wood, marble, cane, cloth, leather, bark, grass, litter, and the data textures."""
from lib import *
from scipy.spatial import cKDTree
def cloth_(name, asset, px, T, mean, amp, rough, k=1., stain=0., rep=1, tint=(1, 1, 1), hn=None, detail=None):
    """photographed weave in neutral grey so that the vertex colour sets the dye"""
    q = px // rep; c, h = src(asset, q, True); L = np.clip(flat(lum(c), q / 12), .5, 1.6) ** k; L = np.tile(L, (rep, rep)); h = np.tile(norm(flat(h + .3, q / 8)), (rep, rep)); m = fbm(px, 7, 1.5, 2, 60); col = np.array(tint, f32) * E(L * (1 + m * .03)); H = (h - .5) * amp + m * amp * .3
    if stain: s = smooth(.2, 2.4, fbm(px, 8, 1.2, 3, 120, ax=.5)); st = np.clip(fbm(px, 9, 1., 5, 140, ax=.12), -1, 3); col *= 1 - E(s) * np.array([.16, .19, .25]) * stain; col *= 1 - E(np.clip(st, 0, 3) * .05 * stain)
    save(name, level(col, mean), H, rough + .04 * m, T, (74, 82, 66), hn=hn or px // 2)
def wool(): cloth_('wool', 'caban', 512, .25, .5, .0007, .93)
def cotton(): cloth_('cotton', 'rough_linen', 512, .27, .6, .00035, .86, .8)
def canvas(): cloth_('canvas', 'rough_linen', 1024, 1.08, .58, .0005, .88, .8, 1., 4, (1, .985, .95))
def leather():
    n = 512; c, h = src('brown_leather', n, True); g = fbm(n, 5, 1.6, 2, 30); L = np.clip(flat(lum(c), 60), .4, 1.6); crease = smooth(1.2, 2.2, fbm(n, 6, 1.1, 5, 90)); rub = smooth(.3, 2., g); col = np.ones(3, f32) * E(L * (1 + .06 * g) * (1 - crease * .2)); save('leather', level(col, .5), norm(flat(h + .4, 30)) * .0005 + .0006 * g, .52 - rub * .14 + crease * .15, .4, (74, 84, 70), hn=256)
def bronze():
    """dark brown bronze under eighty years of weather: black-brown, with verdigris streaks washed down from ledges"""
    n = 1024; a, ah = src('Metal015', n); b, bh = src('Metal017', n); st = fbm(n, 11, 1., 4, 160, ax=.12); m = fbm(n, 12, 1.2, 3, 200); v = smooth(.1, 1.9, st * .75 + m * .6); L = flat(lum(a), 80) ** .8 * flat(lum(b), 80) ** .5; col = rgb(78, 68, 54) * E(L); ver = mix(rgb(92, 118, 102), rgb(122, 146, 130), E(smooth(0, 2, fbm(n, 13, .9, 12, 300)))) * E(L ** .5); col = mix(col, ver, E(v * .72)); blk = smooth(.6, 2.2, -m + .4 * st); col *= 1 - E(blk * .45)
    save('bronze', level(col, .085), (ah - .5) * .0006 + (bh - .5) * .0004 + m * .0003 + v * .0002, .50 + v * .32 + blk * .06, 1.5, (76, 84, 70), metal=.35)
def gilt():
    """gold leaf: leaf laps, slight tarnish, red bole showing at the worn spots"""
    n = 512; m = fbm(n, 21, 1.3, 3, 120); y, x = np.mgrid[0:n, 0:n]; lap = np.exp(-((x + 2 * fbm(n, 22, 1.2, 2, 40)) % (n / 6)) / 2.) + np.exp(-((y + 2 * fbm(n, 23, 1.2, 2, 40)) % (n / 6)) / 2.); w = smooth(1.9, 2.5, fbm(n, 24, 1., 6, 160)); t = smooth(.2, 2.3, fbm(n, 25, 1.3, 3, 90)); col = np.array([.95, .63, .22], f32) * E(1 + m * .04); col = mix(col, col * np.array([.62, .55, .42]), E(t * .4)); col = mix(col, rgb(120, 52, 36) * np.ones(3), E(w * .7)); col *= 1 - E(np.clip(lap, 0, 1) * .12)
    save('gilt', col, .00025 * m + .00006 * lap - w * .0001 + .00003 * fbm(n, 26, .6, 40, 240), .30 + t * .16 + w * .3 + .03 * m, .5, (80, 86, 74), metal=1, hn=256)
def oak():
    n, T = 1024, 1.; c, h = src('oak_veneer_01', n, True); g = flat(lum(c), 70); f = fbm(n, 31, .7, 10, 400, ax=.02 * 5); L = np.clip(g, .3, 1.8) ** 1.7; d = smooth(-.8, 2.4, fbm(n, 32, 1.4, 3, 40, ax=.35)); pore = smooth(1.1, 2.4, fbm(n, 33, .5, 6, 500, ax=.03) + .3 * f); col = rgb(134, 98, 62) * E(L * (1 + f * .03) * (1 - pore * .22)); col = mix(col, col * np.array([.7, .63, .56]), E(d * .4)); save('oak', level(col, .135), -pore * .00025 + (g - 1) * .0004 + .0003 * fbm(n, 34, 1.7, 2, 20), .46 + pore * .15 + d * .1, T, (76, 84, 70))
def marble():
    """white-grey café table marble, worn matt, wine and coffee rings kept very faint"""
    n, T = 1024, 1.2; c, h = src('Marble012', n, True); L = lum(c); L = L / L.mean(); w = np.exp(-np.abs(fbm(n, 41, 1.5, 2, 60)) / .05) * smooth(-.5, 1.2, fbm(n, 42, 1.5, 2, 12)); cl = fbm(n, 43, 1.7, 1, 40); v = np.clip(L ** 1.5 * (1 + cl * .035) * (1 - w * .30), .25, 1.35); col = np.array([1, .985, .955], f32) * E(v) + E(1 - v) * np.array([-.015, 0, .02]); y, x = np.mgrid[0:n, 0:n]; g = np.random.default_rng(4); ring = np.zeros((n, n), f32)
    for _ in range(7): r = g.uniform(26, 34); d = np.hypot((x - g.uniform(60, n - 60)), (y - g.uniform(60, n - 60))); ring = np.maximum(ring, np.exp(-((d - r) / 1.6) ** 2) * g.uniform(.3, 1))
    ring *= smooth(-.5, .8, fbm(n, 44, 1., 6, 60)); col *= 1 - E(ring) * np.array([.05, .09, .14]); sc = cracks(n, 45, 60, 130, 1, .04, 0) * .3; save('marble', level(col, .60), -sc * .00005 + .00002 * fbm(n, 46, .8, 30, 300), .24 + .05 * cl.clip(-1, 1) + .15 * ring + sc * .2, T, (78, 84, 74))
def wicker():
    n = 1024; c, h = src('Wicker010A', n); L = lum(c); L = L / L.mean(); m = fbm(n, 51, 1.4, 2, 60); d = smooth(.35, 0, norm(h)) if False else 1 - smooth(0, .4, norm(h)); y = fbm(n, 52, .8, 8, 200, ay=.08); col = rgb(158, 122, 78) * E(np.clip(L, .3, 1.7) * (1 + .06 * m + .06 * y)); col = mix(col, rgb(48, 36, 24) * np.ones(3), E(d * .7)); save('wicker', level(col, .19), norm(h) * .006, .55 + .2 * d, .5, (74, 82, 68))
def cane():
    """cannage: six-way woven chair cane, alpha = strand"""
    n, T, k = 1024, .12, 8; y, x = np.mgrid[0:n, 0:n].astype(f32) * f32(k / n); col = np.zeros((n, n, 3), f32); H = np.full((n, n), -.0012, f32); A = np.zeros((n, n), f32); g = np.random.default_rng(3); u1, u2 = (x + y), (x - y)
    def st(c, off, w, along, base, ph):
        global_ = (c - off + .5) % 1 - .5; e = 1 - smooth(w - .012, w + .012, np.abs(global_)); idx = np.floor(c - off + .5).astype(int) % (k); tone = g.uniform(.85, 1.12, k)[idx]; z = base + .00035 * np.cos(np.pi * (2 * along + idx + ph)) + .0003 * (1 - (global_ / w) ** 2).clip(0, 1); return e, z, tone
    for c, off, w, al, ba, ph in [(x, .14, .062, y, .0, 0), (x, -.14, .062, y, .0, 1), (y, .14, .062, x, .0001, 1), (y, -.14, .062, x, .0001, 0), (u1, .5, .075, u2 / 2, .0004, 0), (u2, .5, .075, u1 / 2, .0004, 1)]:
        e, z, t = st(c, off, w, al, ba, ph); up = e * (z > H); H = np.where(up > .3, z, H); col = mix(col, rgb(196, 160, 104) * E(t * (1 + .05 * fbm(n, 60, .8, 20, 300))), E(up)); A = np.maximum(A, e)
    col = np.where(E(A) > .02, col, rgb(180, 146, 96)); save('cane', level(col, .3), H, .42, T, (76, 84, 70), alpha=A, hn=512)
def bark():
    """London plane trunk, 1.1 m round by 2.2 m, squeezed into a square: size is the width, height twice that"""
    n = 1024; c, h = src('japanese_sycamore', n, True); f = c / np.maximum(blur(c, 160), .01) * c.reshape(-1, 3).mean(0); p, ph = src('bark_platanus', n, True); save('bark', level(f, .20, .9), norm(flat(h + .3, 60)) * .006 + ph * .002, .86, 1.1, (74, 80, 66), sizeV=2.2)
def grass():
    n = 1024; a, ah = src('Grass004', n); b, bh = src('leafy_grass', n, True); w = smooth(.2, 1.9, fbm(n, 71, 1.4, 3, 60)); col = mix(level(a, .075, .72), level(b, .085, .7), E(w)) * E(1 + .08 * fbm(n, 72, 1.5, 2, 30)); save('grass', level(calm(col, .85), .078), blur(mix(ah, bh, w), 1.2) * .012, .85, 1.6, (66, 70, 60))
def strands(n, seed, count, lmin, lmax, wid, region=None, wrap=True):
    """z-buffered straws: tone, height, coverage at 2x"""
    N = n * 2; g = np.random.default_rng(seed); tone = np.zeros((N, N), f32); H = np.zeros((N, N), f32); hue = np.zeros((N, N), f32)
    for i in range(count):
        x, y = region(g) if region else g.uniform(0, 1, 2); a = g.uniform(0, 2 * np.pi); l = g.uniform(lmin, lmax) * N; b = g.normal(0, .3); w = max(1, int(round(g.uniform(*wid) * N))); t = np.linspace(-.5, .5, 7); P = np.stack([x * N + np.cos(a + b * t) * t * l, y * N + np.sin(a + b * t) * t * l], 1); z = .3 + .7 * i / count; v = g.uniform(.55, 1.25); q = g.random()
        for dx in ((-N, 0, N) if wrap else (0,)):
            for dy in ((-N, 0, N) if wrap else (0,)):
                Q = P + (dx, dy)
                if Q.max(0).min() < -20 or Q.min(0).max() > N + 20: continue
                Q = (Q * 16).astype(np.int32)[None]
                for im, val, ww in ((tone, v * .6, w + 1), (tone, v, max(w - 1, 1)), (H, z, w), (hue, q, w)): cv2.polylines(im, Q, False, float(val), ww, cv2.LINE_8, 4)
    f = lambda z: cv2.resize(z, (n, n), interpolation=cv2.INTER_AREA); return f(tone), f(H), f((tone > 0).astype(f32)), f(hue)
def straw():
    """trodden straw and hay lying on the road, alpha = cover"""
    n, T = 1024, 1.6; cl = fbm(n, 81, 1.5, 2, 20); t, H, A, q = strands(n, 82, 5200, .03, .16, (.0012, .0030)); keep = smooth(-.55, .35, cl + .5 * fbm(n, 83, .9, 10, 150)); A = A * keep; col = mix(rgb(150, 126, 80), rgb(182, 164, 116), E(q)) * E(np.clip(t / np.maximum(A.clip(.05) if False else 1, 1), .25, 1.4)); bg = rgb(140, 120, 80); col = np.where(E(A) > .05, col, bg); save('straw', level(col, .26), H * .010 * keep, .82, T, (56, 62, 50), alpha=np.clip(A * 1.15, 0, 1))
def litter():
    """4 x 4 decal atlas, 0.5 m cells: row 0 fresh dung, 1 trodden dung, 2 mud, smears and a wheel-spread streak, 3 straw wisps, plane leaves, bark, grit. alpha = cover"""
    n, c = 1024, 256; T = 2.; g = np.random.default_rng(91); col = np.zeros((n, n, 3), f32) + rgb(80, 68, 48); A = np.zeros((n, n), f32); H = np.zeros((n, n), f32); R = np.full((n, n), .85, f32); m = T / n; d, dh = src('dirt', n); yy, xx = np.mgrid[0:c, 0:c].astype(f32); edge = np.minimum(np.minimum(xx, yy), np.minimum(c - 1 - xx, c - 1 - yy)); guard = smooth(4, 18, edge); W = fbm(n, 92, 1.3, 6, 200); fib = strands(n, 93, 9000, .004, .018, (.0008, .0014))
    names = []
    for r in range(4):
        for k in range(4):
            sl = np.s_[r * c:(r + 1) * c, k * c:(k + 1) * c]; w = W[sl]; f = fib[0][sl]; h = np.zeros((c, c), f32); a = np.zeros((c, c), f32); C = np.zeros((c, c, 3), f32) + rgb(84, 71, 48); th = np.arctan2(yy - c / 2, xx - c / 2); rad = np.hypot(xx - c / 2, yy - c / 2)
            if r == 0:      # apples of dung, 4 to 6 cm
                names.append('dung'); N = [7, 11, 15, 9][k]; tone = np.zeros((c, c), f32)
                for i in range(N):
                    s = g.uniform(11, 16); px, py = c / 2 + g.normal(0, 13 + 3 * k), c / 2 + g.normal(0, 11 + 3 * k); an = g.uniform(0, np.pi); u = (xx - px) * np.cos(an) + (yy - py) * np.sin(an); v = -(xx - px) * np.sin(an) + (yy - py) * np.cos(an); q = 1 - (u / s) ** 2 - (v / (s * .8)) ** 2 + w * .07; z = np.sqrt(np.clip(q, 0, 1)) * s * m * 1.0 + (i / N) * .034 * np.exp(-(np.hypot(px - c / 2, py - c / 2) / 28) ** 2); up = (q > 0) & (z > h); h = np.where(up, z, h); tone = np.where(up, g.uniform(.75, 1.2), tone); a = np.maximum(a, smooth(0, .12, q))
                crumbs = spots(c, 100 + k, 90, 1.2, 4, 2, .3) * np.exp(-(rad / 75) ** 2) ; a = np.maximum(a, smooth(.25, .5, crumbs)); h = np.maximum(h, crumbs * .004); C = mix(rgb(70, 62, 38), rgb(112, 96, 58), E(np.clip(f * .7, 0, 1))) * E(np.where(tone > 0, tone, .9))
            elif r == 1:    # flattened and fibrous
                names.append('trodden dung'); rr = 62 + 16 * k * .6; q = 1 - rad / (rr * (1 + .16 * np.sin(2 * th + k) + .12 * np.sin(3 * th + 2 * k))) + w * .22; a = smooth(0, .22, q) * (.72 + .28 * smooth(-1, .3, w)); h = a * (.004 + .002 * w) + f * .001; C = mix(rgb(78, 68, 44), rgb(126, 110, 72), E(np.clip(f * .8 + .1 * w, 0, 1)))
            elif r == 2:
                names.append(['mud', 'damp stain', 'wheel smear', 'dust'][k])
                if k < 2 or k == 3: q = 1 - rad / (92 * (1 + .2 * np.sin(2 * th + k) + .1 * np.sin(5 * th))) + w * .24; a = smooth(0, .5, q) * [.85, .5, 0, .55][k]; h = a * .002 * (k == 0) + .001 * w * a; C = [rgb(72, 62, 50), rgb(46, 42, 38), 0, rgb(150, 138, 116)][k] * np.ones((c, c, 3), f32) * E(1 + .08 * w); R[sl] = [.7, .45, 0, .95][k]
                else: q = np.exp(-((yy - c / 2 + 5 * np.sin(xx / 60)) / 15) ** 2) * (1 - xx / c) ** .5 + w * .16 - .2; a = smooth(0, .45, q) * .85 * np.clip(.6 + .4 * np.sin(xx / 3.2), .5, 1); h = a * .002; C = C * E(1 + .1 * w)
            else:
                names.append(['straw', 'leaves', 'bark flakes', 'grit'][k])
                if k == 0: t, z, a, q = strands(c, 95, 90, .12, .5, (.0045, .008), lambda g: .5 + g.normal(0, .13, 2), False); C = mix(rgb(150, 126, 80), rgb(184, 166, 118), E(q)) * E(np.clip(t, .3, 1.3)); h = z * .006
                elif k == 3: s = spots(c, 96, 260, 1., 5, 1.8, .25) * (rad < 100 + 12 * w); a = smooth(.3, .6, s); h = s * .004; C = rgb(130, 122, 108) * np.ones((c, c, 3), f32) * E(1 + .3 * W[:c, :c])
                else:
                    for i in range(7 if k == 1 else 12):
                        s = g.uniform(24, 36) if k == 1 else g.uniform(7, 16); px, py = g.uniform(45, c - 45, 2); an = g.uniform(0, 2 * np.pi); t = np.arctan2(yy - py, xx - px) - an; q = np.hypot(xx - px, yy - py); rr = s * (.42 + .62 * (1 - np.abs(np.sin(t * 2.5))) ** .75 + .05 * np.cos(t * 17)) * (1 - .25 * np.exp(-((np.abs((t % (2 * np.pi)) - np.pi)) / .4) ** 2)) if k == 1 else s * (1 + .2 * np.sin(2 * t) + .14 * np.sin(5 * t)); e = 1 - smooth(-1, 1, q - rr); vein = np.exp(-np.abs(np.sin(t * 2.5)) * q / 1.3) * .25 * (k == 1); cc = ([rgb(112, 98, 58), rgb(98, 80, 54), rgb(84, 90, 52)] if k == 1 else [rgb(146, 136, 108), rgb(120, 110, 86), rgb(104, 88, 66)])[g.integers(3)] * E(1 - vein + .06 * w); C = mix(C, cc, E(e)); h = mix(h, .002 + .003 * (q / s) + i * .0003, e); a = np.maximum(a, e)
            A[sl] = a * guard; H[sl] = h * guard; col[sl] = C
    col = mix(E(0 * A) + rgb(78, 67, 46), col, E(smooth(0, .15, A))); save('litter', col, H, R, T, (76, 82, 70), alpha=A, atlas=[4, 4], cells=names, cell=.5)
def worley(w, h, cells, seed):
    g = np.random.default_rng(seed); cy = max(1, cells // 2) ; i, j = np.meshgrid(np.arange(cells), np.arange(cy)); P = np.stack([(i + g.random(i.shape)) / cells * w, (j + g.random(i.shape)) / cy * h], -1).reshape(-1, 2); Q = np.concatenate([P + (a * w, b * h) for a in (-1, 0, 1) for b in (-1, 0, 1)]); y, x = np.mgrid[0:h, 0:w]; d, _ = cKDTree(Q).query(np.stack([x.ravel() + .5, y.ravel() + .5], 1), workers=4); return (1 - np.clip(d.reshape(h, w) / (w / cells), 0, 1)).astype(f32)
def warp(a, dx, dy): h, w = a.shape; y, x = np.mgrid[0:h, 0:w].astype(f32); p = 64; b = np.pad(a, p, mode='wrap'); return cv2.remap(b, np.mod(x + dx, w) + p, np.mod(y + dy, h) + p, cv2.INTER_LINEAR)
def clouds():
    """R Perlin-Worley shape, G eroding detail, B cirrus. Tiles both ways, twice as wide as high, square pixels, linear"""
    w, h = 2048, 1024; F_ = lambda s, b, lo, hi, **k: fbm(h, s, b, lo, hi, m=w, **k); W = lambda c, s: worley(w, h, c, s); w1 = W(12, 1) * .56 + W(26, 2) * .28 + W(54, 3) * .16; p = norm(F_(4, 1.8, 1.5, 130), .3); r = norm(np.clip((p - (1 - w1) * .75) / (1 - (1 - w1) * .75 + 1e-3), 0, 1) * .7 + p * .3, .2); r = warp(r, 14 * F_(5, 1.6, 4, 40), 14 * F_(6, 1.6, 4, 40))
    g = norm(W(48, 7) * .5 + W(100, 8) * .3 + W(210, 9) * .2 + .05 * F_(10, 1., 20, 400), .2); g = warp(g, 5 * F_(11, 1.4, 10, 80), 5 * F_(12, 1.4, 10, 80)); fi = norm(F_(13, 1.55, 1.5, 200, ax=1., ay=.16) + .5 * F_(17, 1.5, 2, 90), 1); fi = warp(fi, 50 * F_(14, 2.2, 1, 6), 60 * F_(15, 2.2, 1, 6)); env = smooth(-.7, 1.5, F_(16, 1.7, 1, 30)); b = np.clip(fi ** 1.5 * 1.5 * env, 0, 1)
    a = np.dstack([r, g, b]); k = [wp(a, OUT + '/clouds.webp', 84)]; k2 = [wp(cv2.resize(a, (1024, 512), interpolation=cv2.INTER_AREA), OUT + '/clouds.half.webp', 84)]; json.dump({'size': 1., 'px': [w, h], 'kb': k, 'halfKb': k2, 'file': 'clouds.webp'}, open(RAW + '/meta/clouds.json', 'w')); print('clouds', k, a.mean((0, 1)), 'seam', [round(float(seam(a[..., i])), 2) for i in range(3)])
def water():
    """wind ripples: a sum of wave trains around one wind direction (blowing to +u), normal map plus height in alpha-free form"""
    n, T = 512, 4.; g = np.random.default_rng(6); y, x = np.mgrid[0:n, 0:n] / n * 2 * np.pi; h = np.zeros((n, n)); 
    for _ in range(150): lam = np.exp(g.uniform(np.log(.05), np.log(1.4))); a = g.normal(0, .75); kx, ky = round(np.cos(a) * T / lam), round(np.sin(a) * T / lam); k = np.hypot(kx, ky); h += 0 if k < 1 else (T / k) ** 1.25 * .0042 * g.uniform(.4, 1) * (np.exp(np.sin(kx * x + ky * y + g.uniform(0, 6.3)) - 1) - .4)
    N = normal_of(h.astype(f32), T / n); k = [wp(N * .5 + .5, OUT + '/water_n.webp', 88)]; json.dump({'size': T, 'px': n, 'kb': k, 'halfKb': k, 'file': 'water_n.webp', 'height': round(float(np.ptp(h)), 4)}, open(RAW + '/meta/water.json', 'w')); print('water', k, 'tilt', np.degrees(np.arccos(N[..., 2])).mean(), 'seam', seam(h.astype(f32)))
def bluenoise():
    """void-and-cluster, 128 x 128, three independent channels, lossless"""
    n = 128; f = np.fft.fftfreq(n) * n; K = np.exp(-(f[:, None] ** 2 + f[None] ** 2) / (2 * 1.9 ** 2)); out = []
    for s in range(3):
        g = np.random.default_rng(s); bp = np.zeros((n, n), bool); bp.ravel()[g.choice(n * n, n * n // 10, False)] = True; e = np.fft.ifft2(np.fft.fft2(bp) * np.fft.fft2(K)).real; R = lambda p: np.roll(np.roll(K, p // n, 0), p % n, 1)
        while True:
            c = int(np.argmax(np.where(bp, e, -9))); bp.ravel()[c] = False; e -= R(c); v = int(np.argmin(np.where(bp, 9e9, e))); bp.ravel()[v] = True; e += R(v)
            if v == c: break
        rank = np.zeros(n * n, int); b2, e2 = bp.copy(), e.copy(); k0 = bp.sum()
        for r in range(k0 - 1, -1, -1): c = int(np.argmax(np.where(b2, e2, -9e9))); b2.ravel()[c] = False; e2 -= R(c); rank[c] = r
        for r in range(k0, n * n): v = int(np.argmin(np.where(bp, 9e9, e))); bp.ravel()[v] = True; e += R(v); rank[v] = r
        out.append((rank.reshape(n, n) * 256 // (n * n)).astype(np.uint8))
    a = np.dstack(out); Image.fromarray(a).save(OUT + '/bluenoise.png', optimize=True); k = [os.path.getsize(OUT + '/bluenoise.png') // 1024]; json.dump({'size': 1, 'px': n, 'kb': k, 'halfKb': k, 'file': 'bluenoise.png'}, open(RAW + '/meta/bluenoise.json', 'w')); sp = np.abs(np.fft.fft2(a[..., 0] - a[..., 0].mean())) ** 2; q = np.hypot(f[:, None], f[None]); print('bluenoise', k, 'low/high power', round(float(sp[(q > 0) & (q < 16)].mean() / sp[q > 40].mean()), 4))
SETS = dict(wool=wool, cotton=cotton, canvas=canvas, leather=leather, bronze=bronze, gilt=gilt, oak=oak, marble=marble, wicker=wicker, cane=cane, bark=bark, grass=grass, straw=straw, litter=litter, clouds=clouds, water=water, bluenoise=bluenoise)
