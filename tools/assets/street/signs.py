"""Invented 1896 shop signs, enamels, window gilding and café paper, drawn with OFL fonts as one atlas.
python3 tools/assets/street/signs.py [--only a,b] [--sheet]
Writes public/tex/signs.webp (colour + alpha), signs_mr.webp (R 1, G roughness, B metalness; half size), signs.json.
Fonts are read from raw/street/fonts (Google Fonts repository, OFL)."""
import sys, os, json, math, zlib
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage as nd
R = os.path.abspath(os.path.join(os.path.dirname(__file__), '../../..')); FD = R + '/raw/street/fonts/'; SS = 2
F = dict(didot='OldStandard-Bold', fat='AbrilFatface-Regular', wide='Chonburi-Regular', slab='Bevan-Regular', clar='ZillaSlab-Bold', ital='OldStandard-Italic', reg='OldStandard-Regular', sans='Archivo', cond='LeagueGothic', grot='AntonSC-Regular', script='PinyonScript-Regular', script2='PetitFormalScript-Regular', ult='GravitasOne', lat='PlayfairDisplaySC-Black', exp='Diplomata-Regular', narrow='Oranienbaum-Regular', hand='RougeScript-Regular', bio='BioRhyme')
def font(k, px):
    f = ImageFont.truetype(FD + F[k] + '.ttf', max(4, int(round(px))))
    if k == 'sans': f.set_variation_by_axes([700, 100] if [a['name'] for a in f.get_variation_axes()][0] in (b'Weight', 'Weight') else [100, 700])
    if k == 'bio': f.set_variation_by_axes([700, 100] if [a['name'] for a in f.get_variation_axes()][0] in (b'Weight', 'Weight') else [100, 700])
    return f
def col(h): h = h.lstrip('#'); return np.array([int(h[i:i+2], 16) / 255 for i in (0, 2, 4)], 'f')
def cap(k):
    f = font(k, 200); b = f.getbbox('H'); return (b[3] - b[1]) / 200, b[1] / 200
def noise(h, w, s, seed, oct=4, ax=1.0, ay=1.0):
    """smooth noise 0..1, feature size s px"""
    rs = np.random.RandomState(seed); out = np.zeros((h, w), 'f'); a = 1; t = 0
    for o in range(oct):
        sx, sy = max(1, s * ax / 2**o), max(1, s * ay / 2**o); g = rs.rand(int(h / sy) + 4, int(w / sx) + 4).astype('f')
        yy, xx = np.arange(h) / sy + rs.rand(), np.arange(w) / sx + rs.rand(); out += a * nd.map_coordinates(g, np.meshgrid(yy, xx, indexing='ij'), order=1, mode='nearest') if o else a * nd.map_coordinates(g, np.meshgrid(yy, xx, indexing='ij'), order=3, mode='nearest'); t += a; a *= .5
    return np.clip(out / t, 0, 1)
sm = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
class Sign:
    def __init__(s, name, wm, hm, ppm, base=None, rough=.55, seed=None):
        s.name, s.wm, s.hm, s.ppm = name, wm, hm, ppm; s.k = ppm * SS; s.W, s.H = int(round(wm * ppm)) * SS, int(round(hm * ppm)) * SS
        s.seed = zlib.crc32(name.encode()) % 99991 if seed is None else seed
        s.c = np.ones((s.H, s.W, 3), 'f') * (col(base) if base else 0); s.a = np.full((s.H, s.W), 1. if base else 0., 'f'); s.r = np.full((s.H, s.W), rough, 'f'); s.m = np.zeros((s.H, s.W), 'f'); s.gilt = False; s.style = ''
    def put(s, mask, c, rough=None, metal=None):
        """alpha-over; c colour or image"""
        c = col(c) if isinstance(c, str) else c; m = np.clip(mask, 0, 1); A = m + s.a * (1 - m); q = np.where(A > 1e-4, m / np.maximum(A, 1e-4), 0)
        s.c += (c - s.c) * q[..., None]; s.a = A
        if rough is not None: s.r += (rough - s.r) * m
        s.m += ((0 if metal is None else metal) - s.m) * m; return s
    def text(s, t, x, y, h, k='didot', w=None, track=0., anchor='m', arc=None, maxw=None, slant=0):
        """mask of a line. x,y metres from the top left (y = baseline), h cap height in metres, w = stretch to this width, arc = radius in m (+ up)"""
        c, _ = cap(k); px = h * s.k / c; f = font(k, px); f2 = font(k, px * .58); xs = [0]; tr = track * h * s.k; up = []; T_ = ''; it = iter(t)
        for ch in it:
            u = ch == '^'; ch = next(it) if u else ch; kern = f.getlength(T_[-1] + ch) - f.getlength(T_[-1]) if T_ and not u and not up[-1] else (f2 if u else f).getlength(ch); T_ += ch; up.append(u); xs.append(xs[-1] + kern + tr * (.5 if u else 1))
        L = xs[-1] - tr; sc = 1
        if w: sc = w * s.k / L
        if maxw and L * sc > maxw * s.k: sc = maxw * s.k / L
        pad = int(px * .6); im = Image.new('L', (int(L) + 2 * pad, int(px * 2) + 2 * pad)); d = ImageDraw.Draw(im); by = pad + int(px * 1.3)
        for ch, q, u in zip(T_, xs, up): d.text((pad + q, by - (px * c * .46 if u else 0)), ch, font=f2 if u else f, fill=255, anchor='ls')
        a = np.asarray(im, 'f') / 255; x0 = x * s.k - {'l': 0, 'm': L * sc / 2, 'r': L * sc}[anchor]; Y, X = np.mgrid[0:s.H, 0:s.W].astype('f')
        if arc:
            cx, cy = x * s.k, (y + arc) * s.k; rr = np.hypot(X - cx, Y - cy); th = np.arctan2(X - cx, (cy - Y) * np.sign(arc)); u = th * abs(arc) * s.k / sc + L / 2 + pad; v = by - (rr - abs(arc) * s.k) * np.sign(arc)
        else: u = (X - x0 + (Y - y * s.k) * slant) / sc + pad; v = Y - y * s.k + by
        if not arc:      # only the band that holds the line
            y0, y1 = max(0, int(y * s.k - px * 1.4)), min(s.H, int(y * s.k + px * .5)); out = np.zeros((s.H, s.W), 'f'); out[y0:y1] = nd.map_coordinates(a, [v[y0:y1], u[y0:y1]], order=1, cval=0); return out
        return nd.map_coordinates(a, [v, u], order=1, cval=0)
    # ---- ways of painting letters
    def flat(s, m, c, rough=None, brush=.06):
        n = noise(s.H, s.W, .006 * s.k, s.seed + 5, 3, 6, 1); base = col(c); return s.put(m, base * (1 + brush * (n[..., None] - .5) * 2), rough)
    def shade(s, m, depth, c1, c2=None, ang=45, outline=None, ow=.002):
        """extruded block shade under letters; depth in m"""
        n = max(2, int(depth * s.k)); dx, dy = math.cos(math.radians(ang)), math.sin(math.radians(ang)); acc = np.zeros_like(m); D = np.zeros_like(m)
        for i in range(n, 0, -1):
            a, b = int(round(dy * i)), int(round(dx * i)); q = np.zeros_like(m); q[a:, b:] = m[:s.H - a, :s.W - b]; acc = np.maximum(acc, q); D[q > .5] = i / n
        if outline: s.put(np.clip(nd.gaussian_filter(nd.grey_dilation(acc, size=(3, 3)), ow * s.k * .5) * 2.2, 0, 1), outline)
        # side faces: lower faces darker than right faces
        g = nd.gaussian_filter(m, 1.2); gx = nd.sobel(g, 1); c1 = col(c1); c2 = col(c2) if c2 else c1 * .55; s.put(acc, c1 + (c2 - c1) * D[..., None]); return s
    def outline(s, m, w, c, metal=0, rough=None): d = nd.distance_transform_edt(m < .5); s.put(np.clip(w * s.k - d + .5, 0, 1), c, rough, metal); return s
    def gold(s, m, bevel=.35, worn=.25, tone='#cf9c46', rough=.3, prism=True):
        """gold leaf; prism = V-cut or raised prismatic letters lit from upper left"""
        s.gilt = True; d = nd.distance_transform_edt(m > .5); mx = np.percentile(d[m > .5], 96) if (m > .5).any() else 1; h = np.minimum(d, mx * 1.0); h = nd.gaussian_filter(h, .8)
        gy, gx = np.gradient(h); n = noise(s.H, s.W, .05 * s.k, s.seed + 9, 4); leaf = noise(s.H, s.W, .012 * s.k, s.seed + 10, 2); L = np.clip(-(gx * .55 + gy * .8), -1, 1) if prism else 0 * h
        t = col(tone); v = 1 + bevel * L + .10 * (leaf - .5) + .16 * (n - .5); c = t * v[..., None]; c += np.clip(L, 0, 1)[..., None] * bevel * col('#fff0c8') * .28; w = sm(.62, .78, n) * worn; c = c * (1 - w[..., None]) + col('#6b4a1f') * w[..., None]
        s.put(m, np.clip(c, 0, 1), rough + .25 * w, .92 - .6 * w); return s
    # ---- ornament
    def line(s, y0, x0, x1, w, c, **k): m = np.zeros((s.H, s.W), 'f'); a, b = int(y0 * s.k - w * s.k / 2), max(1, int(w * s.k)); m[max(0, a):a + b, int(x0 * s.k):int(x1 * s.k)] = 1; return s.gold(m, prism=False, **k) if c == 'gold' else s.flat(m, c)
    def frame(s, inset, w, c, notch=0, gap=0):
        Y, X = np.mgrid[0:s.H, 0:s.W].astype('f'); x = np.minimum(X, s.W - 1 - X) / s.k; y = np.minimum(Y, s.H - 1 - Y) / s.k; d = np.minimum(x, y)
        if notch: q = notch - np.hypot(x - inset, y - inset); d = np.minimum(d, inset - q)
        def ring(i): return np.clip((w / 2 - np.abs(d - i)) * s.k + .5, 0, 1)
        m = ring(inset); m = np.maximum(m, .8 * ring(inset + gap)) if gap else m; return s.gold(m, prism=False) if c == 'gold' else s.flat(m, c)
    def scroll(s, x, y, w, c, flip=1, th=.004):
        """tapered S scroll, centre x,y"""
        P = []
        for i in range(260):
            t = i / 259
            if t < .5: a = (1 - t * 2) * 2.1 * math.tau * .75; r = .5 * .24 * (1 - (1 - t * 2) * .86); P.append((-.26 * w - r * w * math.cos(a) * .9, r * w * math.sin(a) * 1.0, .35 + .65 * t * 2))
            else: u = (t - .5) * 2; a = u * 2.1 * math.tau * .75; r = .5 * .24 * (1 - u * .86); P.append((.26 * w + r * w * math.cos(a) * .9, -r * w * math.sin(a), 1 - .65 * u))
        A, B = P[129], P[130]; im = Image.new('L', (s.W, s.H)); d = ImageDraw.Draw(im); Q = [((x + p[0] * flip) * s.k, (y + p[1]) * s.k, p[2] * th * s.k) for p in P[:130]]
        for i in range(40): u = i / 39; Q.append(((x + (A[0] + (B[0] - A[0]) * u) * flip) * s.k, (y + A[1] + (B[1] - A[1]) * u + math.sin(u * math.tau) * .03 * w) * s.k, (1 + .8 * math.sin(u * math.pi)) * th * s.k))
        Q += [((x + p[0] * flip) * s.k, (y + p[1]) * s.k, p[2] * th * s.k) for p in P[130:]]
        for a, b, q in Q: d.ellipse((a - q, b - q, a + q, b + q), fill=255)
        m = np.asarray(im, 'f') / 255; return s.gold(m, prism=False) if c == 'gold' else s.flat(m, c)
    def dot(s, x, y, r, c, kind='loz'):
        Y, X = np.mgrid[0:s.H, 0:s.W].astype('f'); X = X / s.k - x; Y = Y / s.k - y; d = np.abs(X) + np.abs(Y) * .8 - r if kind == 'loz' else np.hypot(X, Y) - r
        if kind == 'star': a = np.arctan2(X, -Y); q = np.hypot(X, Y); k = math.pi / 5; b = np.abs((a + k) % (2 * k) - k); d = q * np.cos(b) + q * np.sin(b) * 1.376 - r
        m = np.clip(-d * s.k + .5, 0, 1); return s.gold(m) if c == 'gold' else s.flat(m, c)
    # ---- weather
    def weather(s, dust=.35, fade=.15, craze=.2, chips=.15, grain=.03, kind='wood'):
        H, W, k = s.H, s.W, s.k; S = s.seed; y = np.linspace(0, 1, H, dtype='f')[:, None]; n1 = noise(H, W, .25 * k, S + 1, 5); g = noise(H, W, .004 * k, S + 2, 3, 24, 1)
        if fade: lum = s.c.mean(2, keepdims=True); f = (fade * (.4 + .6 * n1))[..., None]; s.c += (lum * .75 + .25 * np.float32(.62) - s.c) * f * (.35 if kind == 'glass' else .8) * .6
        if grain and kind == 'wood': s.c *= 1 + grain * 2 * (g - .5)[..., None]
        if craze and kind == 'wood':
            # paint cracks along the grain, in patches, plus short checks across
            q = noise(H, W, .02 * k, S + 3, 3, 7, .55); ln = 1 - sm(.0, .012, np.abs(q - .5)); q2 = noise(H, W, .016 * k, S + 13, 2, .8, 1.3); l2 = 1 - sm(0, .01, np.abs(q2 - .5)); p = sm(.52, .72, noise(H, W, .3 * k, S + 4, 3)); m = np.maximum(ln, l2 * .6) * p * craze
            s.c *= 1 - m[..., None] * .75; s.r += m * .2
        if chips:
            e = np.minimum(np.minimum(y * H, (1 - y) * H), np.minimum(np.arange(W)[None], W - 1 - np.arange(W)[None])) / k; e = np.exp(-e / .02)
            q = noise(H, W, .02 * k, S + 6, 4, 1.6, 1); m = sm(.80, .82, q + .20 * e * chips * 4 - .115); hi = np.roll(m, (2, 2), (0, 1))
            s.c *= 1 - .35 * np.clip(hi - m, 0, 1)[..., None]; under = col('#8d7a5f') if kind == 'wood' else col('#3a3530'); s.c += (under * (.85 + .3 * g[..., None]) - s.c) * (m * min(1, chips * 4))[..., None]; s.r += (.85 - s.r) * m; s.m *= 1 - m
        if dust:
            st = noise(H, W, .05 * k, S + 7, 4, .8, 22); low = sm(.45, 1.02, y + .25 * (n1 - .5)) ** 1.6; top = np.exp(-y * H / k / .012); m = dust * (.75 * low + .13 * sm(.55, .95, st) * (1 - y) ** 2 * n1 * 2 + .5 * top + .10); m = np.clip(m * (.75 + .5 * noise(H, W, .01 * k, S + 8, 3)), 0, .8)
            s.c += (col('#6f665a') * (.55 + .45 * (kind != 'glass')) - s.c) * m[..., None]; s.r += (.9 - s.r) * m; s.m *= 1 - m * .8
        return s
    def wear_alpha(s, amt=.5, scale=.05):
        """wall paint washed off: alpha broken by render texture and vertical rain"""
        px = s.k / SS / 150; n = noise(s.H, s.W, .5 * s.k, s.seed + 20, 4); st = noise(s.H, s.W, .07 * s.k, s.seed + 21, 4, 1, 9); g = np.random.RandomState(s.seed).rand(s.H, s.W).astype('f'); g = nd.gaussian_filter(g, 1.3); g = np.clip((g - g.mean()) / g.std() * .18 + .5, 0, 1)
        q = .42 * n + .38 * st + .2 * g; s.a *= np.clip(1 - amt * .35 - amt * sm(.40, .72, q) * .9, 0, 1); return s
    def out(s):
        f = lambda a: a.reshape(s.H // SS, SS, s.W // SS, SS, -1).mean((1, 3)); A = f(s.a); C = f(s.c * s.a[..., None]) / np.maximum(A, 1e-4)
        return np.concatenate([np.clip(C, 0, 1), np.clip(A, 0, 1)], 2), np.concatenate([np.ones_like(A), np.clip(f(s.r), 0, 1), np.clip(f(s.m), 0, 1)], 2)
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'signs_list.py')).read())
if __name__ == '__main__':
    from concurrent.futures import ProcessPoolExecutor
    A = sys.argv[1:]; only = A[A.index('--only') + 1].split(',') if '--only' in A else None; names = [n for n in SIGNS if not only or n in only or n.split('_')[0] in only]
    with ProcessPoolExecutor(8) as ex: res = dict(zip(names, ex.map(make, names)))
    if only:
        os.makedirs(R + '/artifacts/street/signs', exist_ok=True)
        for n, (c, m, meta) in res.items():
            bg = np.array([.62, .6, .55]) if meta['style'] in ('wall', 'awning') else np.array([.12, .13, .13]) if meta['style'] == 'window' else np.array([.8, .8, .78]); im = c[..., :3] * c[..., 3:] + bg * (1 - c[..., 3:]); Image.fromarray((im * 255).astype('u1')).save(f'{R}/artifacts/street/signs/{n}.png')
        sys.exit()
    # max-rects packing, best of several orders
    S = 4096; P = 6
    def pack(key, rule):
        free = [(0, 0, S, S)]; pos = {}; top = 0
        for n in sorted(names, key=key):
            h, w = res[n][0].shape[:2]; w += P; h += P; w += -w % 4; h += -h % 4; c = [(rule(x, y, W, H_, w, h), x, y) for x, y, W, H_ in free if W >= w and H_ >= h]
            if not c: return None, 1e9
            _, x, y = min(c); pos[n] = (x + P // 2, y + P // 2); top = max(top, y + h); new = []
            for X, Y, W, H_ in free:
                if x >= X + W or x + w <= X or y >= Y + H_ or y + h <= Y: new.append((X, Y, W, H_)); continue
                if x > X: new.append((X, Y, x - X, H_))
                if x + w < X + W: new.append((x + w, Y, X + W - x - w, H_))
                if y > Y: new.append((X, Y, W, y - Y))
                if y + h < Y + H_: new.append((X, y + h, W, Y + H_ - y - h))
            free = [r for i, r in enumerate(new) if not any(j != i and q[0] <= r[0] and q[1] <= r[1] and q[0] + q[2] >= r[0] + r[2] and q[1] + q[3] >= r[1] + r[3] and (q != r or j < i) for j, q in enumerate(new))]
        return pos, top
    sh = lambda n: res[n][0].shape; keys = [lambda n: (-sh(n)[0], -sh(n)[1]), lambda n: (-sh(n)[1], -sh(n)[0]), lambda n: -sh(n)[0] * sh(n)[1], lambda n: -max(sh(n)[:2]), lambda n: -sum(sh(n)[:2])]
    rules = [lambda x, y, W, H, w, h: (y + h, x), lambda x, y, W, H, w, h: (min(W - w, H - h), y), lambda x, y, W, H, w, h: (y // 600, W * H - w * h)]
    pos, top = min((pack(k, r) for k in keys for r in rules), key=lambda t: t[1])
    H = int(math.ceil(top / 256) * 256); at = np.zeros((H, S, 4), 'f'); mr = np.zeros((H, S, 3), 'f'); mr[..., 0] = 1; mr[..., 1] = .7; J = {}
    for n, (x, y) in pos.items():
        c, m, meta = res[n]; h, w = c.shape[:2]
        # bleed edges into the gutter so that mips stay clean
        g = P // 2; full = np.pad(c, ((g, g), (g, g), (0, 0)), 'edge'); at[y - g:y + h + g, x - g:x + w + g] = full; mr[y - g:y + h + g, x - g:x + w + g] = np.pad(m, ((g, g), (g, g), (0, 0)), 'edge')
        J[n] = dict(x=round(x / S, 6), y=round(y / H, 6), w=round(w / S, 6), h=round(h / H, 6), **meta)
    # colour under transparent pixels = nearest letter colour
    a = at[..., 3]; idx = nd.distance_transform_edt(a < .02, return_distances=False, return_indices=True); at[..., :3] = at[..., :3][idx[0], idx[1]]
    im = Image.fromarray((at * 255 + .5).astype('u1'), 'RGBA'); im.save(R + '/artifacts/street/signs_atlas.png'); q = int(os.environ.get('Q', 74)); o = R + '/public/tex/'; os.makedirs(o, exist_ok=True)
    im.save(o + 'signs.webp', quality=q, method=6, exact=False, alpha_quality=80); Image.fromarray((mr * 255 + .5).astype('u1')).resize((S // 2, H // 2), Image.BOX).save(o + 'signs_mr.webp', quality=60, method=6)
    json.dump(dict(size=[S, H], signs={k: J[k] for k in names if k in J}), open(o + 'signs.json', 'w'), ensure_ascii=False, indent=0); print('atlas', S, H, 'fill', round(sum(j['w'] * j['h'] for j in J.values()), 3), os.path.getsize(o + 'signs.webp') // 1024, 'kB +', os.path.getsize(o + 'signs_mr.webp') // 1024, 'kB', len(J), 'signs')
