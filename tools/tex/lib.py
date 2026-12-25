"""Shared tools for build.py. Image space: row 0 is the top (v = 1). Heights in metres, albedo linear."""
import os, json, numpy as np, cv2
from PIL import Image
from scipy import fft as F, ndimage as nd
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../..')); RAW = ROOT + '/raw/tex'; OUT = ROOT + '/public/tex'
f32 = np.float32
lin = lambda s: np.where(s <= .04045, s / 12.92, ((s + .055) / 1.055) ** 2.4).astype(f32)
srgb = lambda l: np.where(l <= .0031308, l * 12.92, 1.055 * np.clip(l, 1e-6, None) ** (1 / 2.4) - .055).astype(f32)
rgb = lambda *c: lin(np.array(c, float) / 255)
lum = lambda c: c @ np.array([.2126, .7152, .0722], f32)
E = lambda a: a[..., None]
def smooth(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return (t * t * (3 - 2 * t)).astype(f32)
mix = lambda a, b, t: a * (1 - t) + b * t
def blur(a, s):
    """periodic gaussian"""
    if a.ndim == 3: return np.dstack([blur(a[..., i], s) for i in range(a.shape[2])])
    h, w = a.shape; ky = np.fft.fftfreq(h)[:, None]; kx = np.fft.rfftfreq(w)[None]
    sy, sx = s if isinstance(s, tuple) else (s, s)
    return F.irfft2(F.rfft2(a, workers=4) * np.exp(-2 * np.pi ** 2 * ((ky * sy) ** 2 + (kx * sx) ** 2)), (h, w), workers=4).astype(f32)
def flat(a, s): b = blur(a, s); return np.clip(a / np.maximum(b, .02 * a.mean() + 1e-6), .04, 6)   # detail with mean about 1
def norm(h, p=.5): lo, hi = np.percentile(h[::3, ::3], [p, 100 - p]); return np.clip((h - lo) / (hi - lo + 1e-9), 0, 1).astype(f32)
def fbm(n, seed, beta=1.8, lo=1, hi=None, ax=1, ay=1, m=None):
    """tileable noise, unit variance. lo, hi in cycles per tile. ax < 1 makes features narrow along x (streaks along y), ay < 1 the reverse"""
    m = m or n; r = np.random.default_rng(seed); f = F.rfft2(r.normal(size=(n, m)).astype(f32), workers=4); kx = np.fft.rfftfreq(m) * n; ky = np.fft.fftfreq(n) * n
    q = np.hypot(kx[None] * ax, ky[:, None] * ay); q = np.maximum(q, 1e-3)
    a = q ** -beta * smooth(lo * .5, lo, q); a[0, 0] = 0
    if hi: a = a * np.exp(-(q / hi) ** 2)
    o = F.irfft2(f * a, (n, m), workers=4); return ((o - o.mean()) / o.std()).astype(f32)
def tilefix(a, w=.08):
    """makes a photo wrap: cross-fades a border strip with the shifted image"""
    n, m = a.shape[:2]; k = int(n * w)
    for ax in (0, 1):
        L = a.shape[ax]; r = np.arange(L) ; t = np.clip(r / k, 0, 1); t = t * t * (3 - 2 * t); sh = [1] * a.ndim; sh[ax] = L; t = t.reshape(sh).astype(f32)
        b = np.roll(a, k, ax)       # b[0:k] = a[-k:]
        head = np.take(a, range(k), ax); tail = np.take(a, range(L - k, L), ax); tt = np.take(t, range(k), ax)
        new = tail * (1 - tt) + head * tt
        a = np.concatenate([new, np.take(a, range(k, L - k), ax)], ax); 
    return np.clip(cv2.resize(a, (m, n), interpolation=cv2.INTER_CUBIC), 0, 1)
_c = {}
def src(name, px, fix=False):
    """photo at px pixels per tile: (linear rgb, height 0..1)"""
    k = (name, px, fix)
    if k not in _c:
        p = f'{RAW}/{name}/d.jpg'; p = p if os.path.exists(p) else p[:-3] + 'png'
        d = cv2.imread(p)[..., ::-1] / f32(255); h = cv2.imread(f'{RAW}/{name}/h.png', -1); h = (h[..., 0] if h.ndim == 3 else h).astype(f32); h = norm(h, .2)
        g = lambda a: cv2.resize(a.astype(f32), (px, px), interpolation=cv2.INTER_AREA if px < a.shape[0] else cv2.INTER_CUBIC)
        d = np.clip(g(lin(d)), 0, 1); h = g(h)
        if fix: d = tilefix(d); h = tilefix(h)
        _c[k] = (d, h)
    return _c[k]
def dims(name): return json.load(open(f'{RAW}/{name}/meta.json')).get('dim')
def take(a, n, seed=None):
    """an n x n window of a tiling image, repeated as needed. Only seamless if the image tiles n exactly"""
    r = np.random.default_rng(seed); oy, ox = r.integers(0, a.shape[0], 2) if seed is not None else (0, 0); i = np.arange(n)
    return a[np.ix_((i + oy) % a.shape[0], (i + ox) % a.shape[1])]
def level(c, mean, sat=None, tint=None):
    """sets the mean linear luminance, scales the saturation, moves the mean hue to tint"""
    L = E(lum(c)); 
    if sat is not None: c = L + (c - L) * sat
    if tint is not None:
        t = np.array(tint, f32); t = t / lum(t); m = c.reshape(-1, 3).mean(0); c = c * (t / (m / lum(m)))
    c = np.maximum(c, 0); return (c * (mean / lum(c).mean())).astype(f32)
def calm(c, k):
    """compresses the contrast about the mean, k < 1: period photographs show far more even walls than texture photos"""
    L = np.maximum(lum(c), 1e-4); return c * E((L / L.mean()) ** (k - 1))
class Bond:
    """rows: heights in m (sum = tile), joints(i) -> cut positions in m. Top row first."""
    def __init__(s, n, tile, rows, joints, seed, warp=.0015, wfreq=40, corner=0.):
        s.n, s.tile = n, tile; m = tile / n; y, x = np.mgrid[0:n, 0:n].astype(f32) * f32(m) + f32(m / 2); g = s.g = np.random.default_rng(seed)
        x = x + fbm(n, seed + 1, 1.2, 1, wfreq) * f32(warp); y = y + fbm(n, seed + 2, 1.2, 1, wfreq) * f32(warp)
        e = np.concatenate([[0], np.cumsum(rows)]); yy = y % tile; r = np.clip(np.searchsorted(e, yy.ravel(), 'right').reshape(n, n) - 1, 0, len(rows) - 1)
        L = np.zeros((n, n), np.int32); dl = np.zeros((n, n), f32); dr = np.zeros((n, n), f32); base = 0; s.cells = []
        for i in range(len(rows)):
            q = r == i; j = np.sort(np.array(joints(i)) % tile); X = x[q] % tile; k = np.searchsorted(j, X, 'right') - 1
            left = np.where(k < 0, j[-1] - tile, j[k]); nx = np.where(k + 1 >= len(j), j[0] + tile, j[(k + 1) % len(j)])
            L[q] = base + np.where(k < 0, len(j) - 1, k); dl[q] = X - left; dr[q] = nx - X
            for a in range(len(j)): s.cells.append((j[a], e[i], (j[(a + 1) % len(j)] - j[a]) % tile or tile, rows[i]))
            base += len(j)
        s.L, s.N, s.row = L, base, r; s.dl, s.dr = dl, dr; s.dt = (yy - e[r]).astype(f32); s.db = (e[r + 1] - yy).astype(f32)
        dx = np.minimum(dl, dr); dy = np.minimum(s.db, s.dt)
        s.d = np.minimum(dx, dy) if corner <= 0 else np.where((dx < corner) & (dy < corner), corner - np.hypot(corner - dx, corner - dy), np.minimum(dx, dy))
    def per(s, lo=0, hi=1): return s.g.uniform(lo, hi, s.N).astype(f32)[s.L]
    def gauss(s, sd=1): return s.g.normal(0, sd, s.N).astype(f32)[s.L]
    def pick(s, cols, p): p = np.array(p, float); return np.array(cols, f32)[s.g.choice(len(cols), s.N, p=p / p.sum())][s.L]
    def crop(s, a, flip=True, idx=None):
        """every block gets its own window of the photograph"""
        h, w = a.shape[:2]; n = s.n; g = np.random.default_rng(idx) if idx is not None else s.g; yy, xx = np.mgrid[0:n, 0:n]; ox = g.integers(0, w, s.N)[s.L]; oy = g.integers(0, h, s.N)[s.L]
        if flip: fx = g.choice([-1, 1], s.N)[s.L]; xx = xx * fx
        # blocks that cross the tile edge must stay whole
        cx = np.array([c[0] for c in s.cells])[s.L] / s.tile * n; xx = np.where((np.mgrid[0:n, 0:n][1] + .5) < cx - 2 - .01 * n, xx + (fx if flip else 1) * n, xx)
        return a[(yy + oy) % h, (xx + ox) % w]
def cracks(n, seed, count, length, width=1.2, wander=.25, branch=.15, down=0.):
    """hairline cracks as an antialiased 0..1 mask, wrapping. length in pixels"""
    g = np.random.default_rng(seed); im = np.zeros((n, n), f32); todo = [(g.uniform(0, n), g.uniform(0, n), g.uniform(0, 2 * np.pi) if g.random() > down else np.pi / 2 + g.normal(0, .3), length * g.uniform(.4, 1.3), 1.) for _ in range(count)]
    while todo:
        x, y, a, l, s = todo.pop(); a0 = a; p = [(x, y)]; st = 6
        for _ in range(int(l / st)):
            a = a0 + (a - a0) * .9 + g.normal(0, wander); x += np.cos(a) * st * g.uniform(.5, 1.5); y += np.sin(a) * st * g.uniform(.5, 1.5); p.append((x, y))
            if g.random() < branch * .15 and s > .4: todo.append((x, y, a + g.choice([-1, 1]) * g.uniform(.5, 1.3), l * .4, s * .6))
        P = np.array(p); lay = np.zeros((n, n), f32)
        for dx in (-n, 0, n):
            for dy in (-n, 0, n):
                Q = P + (dx, dy)
                if Q[:, 0].max() < -9 or Q[:, 1].max() < -9 or Q[:, 0].min() > n + 9 or Q[:, 1].min() > n + 9: continue
                K = len(Q)
                for i in range(K - 1):
                    v = s * (1 - i / K) ** .6 * (.65 + .35 * np.sin(i * .7 + a0 * 9)); cv2.line(lay, tuple(int(v_ * 16) for v_ in Q[i]), tuple(int(v_ * 16) for v_ in Q[i + 1]), float(max(v, .1)), 1 if width < 2 else int(width), cv2.LINE_AA, 4)
        im = np.maximum(im, lay)
    return im
def spots(n, seed, count, rlo, rhi, pw=2.5, soft=.35, asp=.4):
    """random round-ish stains or pits, wrapping: 0..1"""
    g = np.random.default_rng(seed); im = np.zeros((n, n), f32)
    for _ in range(count):
        r = rlo * (1 - g.random() * (1 - (rlo / rhi) ** pw)) ** (-1 / pw); x, y = g.uniform(0, n, 2); R = int(r * 2 + 3); yy, xx = np.mgrid[-R:R + 1, -R:R + 1]; a = g.uniform(0, np.pi); u = xx * np.cos(a) + yy * np.sin(a); v = (-xx * np.sin(a) + yy * np.cos(a)) * (1 + g.uniform(0, asp) * 2)
        t = np.arctan2(v, u); rr = np.hypot(u, v) / (r * (1 + .18 * np.sin(2 * t + g.uniform(0, 6)) + .12 * np.sin(3 * t + g.uniform(0, 6)) + .08 * np.sin(5 * t + g.uniform(0, 6)))); k = 1 - smooth(1 - soft, 1 + soft, rr); I = np.ix_((yy[:, 0] + int(y)) % n, (xx[0] + int(x)) % n); im[I] = np.maximum(im[I], k)
    return im
def ao_of(h, m, strength=1.):
    """cavity occlusion from height in metres, m metres per pixel"""
    a = np.ones_like(h)
    for r in (2, 5, 12, 28): a *= 1 - np.clip((blur(h, r) - h) / (r * m) * 1.1 * strength, 0, .55)
    return np.clip(a, .12, 1)
def normal_of(h, m, k=1.):
    dx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) / (2 * m) * k; dy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) / (2 * m) * k
    N = np.dstack([-dx, dy, np.ones_like(h)]); return N / np.linalg.norm(N, axis=2, keepdims=True)
def wp(a, p, q, **k): os.makedirs(os.path.dirname(p), exist_ok=True); Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)).save(p, quality=q, method=6, use_sharp_yuv=True, exact=True, **k); return os.path.getsize(p) // 1024
def half(a, n): return cv2.resize(a.astype(f32), (n, n), interpolation=cv2.INTER_AREA)
def seam(a):
    """step across the wrap edge over the typical step inside: about 1 is seamless"""
    a = a if a.ndim == 2 else a.mean(2); r = []
    for ax in (0, 1): d = np.abs(np.diff(a, axis=ax)); e = np.abs(np.take(a, 0, ax) - np.take(a, -1, ax)).mean(); r.append(e / (np.percentile(d.mean(1 - ax), 90) + 1e-6))
    return max(r)
def save(name, col, h, rough, size, q=(78, 88, 72), ao=1., nk=1., alpha=None, hn=512, aomul=None, **extra):
    n = col.shape[0]; m = size / n; A = ao_of(h, m, ao); A = A * aomul if aomul is not None else A; N = normal_of(h, m, nk); H = norm(h, .05); rough = np.broadcast_to(rough, h.shape); C = np.clip(col, 0, 1)
    R = np.dstack([A, np.clip(rough, .03, 1), H]); c8 = srgb(C); c8 = np.dstack([c8, alpha]) if alpha is not None else c8
    d = f'{OUT}/{name}'; k = [wp(c8, d + '/c.webp', q[0]), wp(N * .5 + .5, d + '/n.webp', q[1]), wp(R, d + '/r.webp', q[2])]
    hc = srgb(half(C, hn)); hc = np.dstack([hc, half(alpha, hn)]) if alpha is not None else hc; hN = half(N, hn); hN /= np.linalg.norm(hN, axis=2, keepdims=True)
    k2 = [wp(hc, d + '/half/c.webp', q[0]), wp(hN * .5 + .5, d + '/half/n.webp', q[1]), wp(half(R, hn), d + '/half/r.webp', q[2])]
    dec = np.asarray(Image.open(d + '/n.webp').convert('RGB')) / 127.5 - 1; dec /= np.linalg.norm(dec, axis=2, keepdims=True); err = np.degrees(np.arccos(np.clip((dec * N).sum(2), -1, 1))).mean()
    L = lum(C); meta = {'size': round(size, 4), 'px': n, 'height': round(float(np.ptp(np.percentile(h, [.05, 99.95]))), 4), 'albedo': round(float(L.mean()), 3), 'rough': round(float(rough.mean()), 2), 'kb': k, 'halfKb': k2, **extra}
    os.makedirs(RAW + '/meta', exist_ok=True); json.dump(meta, open(f'{RAW}/meta/{name}.json', 'w'))
    p5, p95 = np.percentile(L, [2, 98]); print(f"{name:14s} {n}px {size:.2f}m kb {k} half {k2} albedo {L.mean():.3f} [{p5:.3f} {p95:.3f}] rgb {(srgb(C.reshape(-1,3).mean(0))*255).astype(int)} h {meta['height']*1000:.1f}mm nerr {err:.1f}deg tilt {np.degrees(np.arccos(N[...,2])).mean():.0f} seam c {seam(C):.2f} h {seam(h):.2f}", flush=True)
