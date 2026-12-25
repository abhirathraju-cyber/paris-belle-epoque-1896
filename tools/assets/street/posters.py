"""Poster atlas: real posters of 1893 to spring 1896 (Wikimedia Commons, see docs/credits.d/street-posters.json) and invented typographic notices.
python3 tools/assets/street/posters.py
Reads raw/street/posters/full/*.jpg (960 px; falls back to the 500 px previews in t/) and raw/street/picks.json; writes public/tex/posters.webp and posters.json."""
import sys, os, json, re
import numpy as np
from PIL import Image
from scipy import ndimage as nd
sys.argv = ['x']; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import runpy; g = runpy.run_path(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'signs.py'), run_name='lib'); Sign, noise, col, paper, sm, R = (g[k] for k in ('Sign', 'noise', 'col', 'paper', 'sm', 'R'))
# name: crop (left, top, right, bottom, share of the picture cut away), height in metres, year, artist, title, paper (how far the white point is pulled to clean paper)
P = {}
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'posters_list.py')).read())
def load(n):
    c, hm, year, artist, title, amt = P[n][:6]; t = PK[n]['title']; f = R + '/raw/street/posters/full/' + re.sub(r'[^A-Za-z0-9]+', '-', t.rsplit('.', 1)[0])[:70] + '.jpg'
    if not os.path.exists(f): f = f.replace('/full/', '/t/'); print('preview only', n)
    im = Image.open(f).convert('RGB')
    if len(P[n]) > 6: im = im.rotate(P[n][6], Image.BICUBIC)
    W, H = im.size; im = im.crop((round(c[0] * W), round(c[1] * H), round(W - c[2] * W), round(H - c[3] * H))); a = np.asarray(im, 'f') / 255
    # white balance on the paper: brightest common tone goes to slightly dull 1896 stock; black goes to ink
    q = nd.gaussian_filter(a, (2, 2, 0)); L = q.mean(2); hi = np.percentile(L, 97); sel = (L > hi - .06); wp = np.median(q[sel], 0); lo = np.percentile(L, 1.0); tgt = col('#ece4d0'); w = wp + (tgt - wp) * 0
    full = np.clip((a - lo * .85) / (wp - lo * .85), 0, 1.06) * (tgt - .055) + .055; b = a + (full - a) * amt
    m = b.mean(2, keepdims=True); b = m + (b - m) * (1 + .12 * amt); return np.clip(b, 0, .95)
def fit(a, ppm, hm): h = int(round(hm * ppm)); w = int(round(h * a.shape[1] / a.shape[0])); return np.asarray(Image.fromarray((a * 255).astype('u1')).resize((w, h), Image.LANCZOS), 'f') / 255
def age(a, seed):
    """as pasted a few days ago: faint fold lines and paste cockle, a little dust; torn corners are the wall's business"""
    h, w = a.shape[:2]; ck = noise(h, w, 60, seed, 3, 1, 1.6); gy, gx = np.gradient(nd.gaussian_filter(ck, 3)); a = a * (1 + np.clip((gx + gy) * 3, -.03, .03))[..., None] * (1 - .04 * ck[..., None])
    for y in ((.5,) if h < 500 else (.5,)): d = np.arange(h)[:, None] / h - y; a = a * (1 - .07 * np.exp(-(d * h / 1.2) ** 2) + .03 * np.exp(-((d * h - 2.5) / 1.5) ** 2))[..., None]
    d = np.arange(w)[None] / w - .5; a = a * (1 - .05 * np.exp(-(d * w / 1.2) ** 2))[..., None]; return np.clip(a * .97, 0, 1)
if __name__ == '__main__':
    PK = json.load(open(R + '/raw/street/picks.json')); S, H = 4096, 2048; G = 4; img = {}; meta = {}; PPM = 500
    for i, n in enumerate(P): a = load(n); hm = P[n][1]; img[n] = a; meta[n] = dict(wm=round(hm * a.shape[1] / a.shape[0], 3), hm=hm, title=P[n][4], artist=P[n][3], year=P[n][2])
    for n, f in NOTICES.items(): s = f(n); c, _ = s.out(); img[n] = c[..., :3]; meta[n] = dict(wm=s.wm, hm=s.hm, title='Invented notice', artist='', year=1896)
    def pack(ppm, key):
        rows = []; free = [(0, 0, S, H)]; pos = {}
        size = {n: (round(m['wm'] * ppm * SC.get(n, 1)) + G * 2, round(m['hm'] * ppm * SC.get(n, 1)) + G * 2) for n, m in meta.items()}
        for n in sorted(meta, key=lambda n: key(size[n])):
            w, h = size[n]; c = [(min(W - w, Q - h), y, x) for x, y, W, Q in free if W >= w and Q >= h]
            if not c: return None
            _, y, x = min(c); pos[n] = (x + G, y + G, w - 2 * G, h - 2 * G); new = []
            for X, Y, W, Q in free:
                if x >= X + W or x + w <= X or y >= Y + Q or y + h <= Y: new.append((X, Y, W, Q)); continue
                if x > X: new.append((X, Y, x - X, Q))
                if x + w < X + W: new.append((x + w, Y, X + W - x - w, Q))
                if y > Y: new.append((X, Y, W, y - Y))
                if y + h < Y + Q: new.append((X, y + h, W, Y + Q - y - h))
            free = [r for i, r in enumerate(new) if not any(j != i and q[0] <= r[0] and q[1] <= r[1] and q[0] + q[2] >= r[0] + r[2] and q[1] + q[3] >= r[1] + r[3] and (q != r or j < i) for j, q in enumerate(new))]
        return pos
    best = None; ppm = int(os.environ.get('PPM', 500)) + 5
    while not best:
        ppm -= 5
        for k in (lambda s: -s[1], lambda s: -s[0] * s[1], lambda s: -max(s), lambda s: (-s[0], -s[1])): best = best or pack(ppm, k)
    at = np.zeros((H, S, 3), 'f') + .4; J = {}
    for i, (n, (x, y, w, h)) in enumerate(best.items()):
        a = np.asarray(Image.fromarray((img[n] * 255).astype('u1')).resize((w, h), Image.LANCZOS), 'f') / 255; a = age(a, 100 + i); at[y - G:y + h + G, x - G:x + w + G] = np.pad(a, ((G, G), (G, G), (0, 0)), 'edge')
    for n in meta: x, y, w, h = best[n]; J[n] = dict(x=round(x / S, 6), y=round(y / H, 6), w=round(w / S, 6), h=round(h / H, 6), **meta[n])
    im = Image.fromarray((at * 255 + .5).astype('u1')); o = R + '/public/tex/posters'; im.save(R + '/artifacts/street/posters_atlas.png')
    q = 78
    while True:
        im.save(o + '.webp', quality=q, method=6)
        if os.path.getsize(o + '.webp') < 900 * 1024 or q < 40: break
        q -= 4
    json.dump(dict(size=[S, H], posters=J), open(o + '.json', 'w'), ensure_ascii=False, indent=0); print('px per m', ppm, 'quality', q, os.path.getsize(o + '.webp') // 1024, 'kB', len(J))
    cr = [dict(item=f"{P[n][4]} ({P[n][2]})", author=P[n][3], licence='CC0' if PK[n]['lic'] == 'CC0' else 'Public domain', url=PK[n]['page'], use='poster in public/tex/posters.webp, name ' + n) for n in P]
    json.dump(cr, open(R + '/docs/credits.d/street-posters.json', 'w'), ensure_ascii=False, indent=1)
