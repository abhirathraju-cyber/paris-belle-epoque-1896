"""The painted glass of Saint-Gervais: raw/m4/gervais/glass.webp, eight panels (4 by 2), each a figure under a canopy in the manner of the 16th century. Drawn by arithmetic, nothing copied; what the real windows show is not claimed. Run with the project's Python."""
import math, os, random, numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage as nd
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../..', 'raw/m4/gervais'); os.makedirs(OUT, exist_ok=True); q = random.Random(1517); W, H = 768, 1536; ALL = Image.new('RGB', (W * 4, H * 2))
RED, BLUE, GREEN, GOLD, WHITE, VIOLET, SKIN = (176, 16, 20), (22, 50, 168), (22, 110, 52), (232, 168, 44), (214, 218, 200), (104, 34, 120), (226, 188, 160)
def folds(m, col, seed):
    y, x = np.mgrid[0:H, 0:W] / W; r = np.random.RandomState(seed); f = np.zeros((H, W))
    for _ in range(6): k = r.uniform(5, 26); f += np.sin(x * k * 2 + np.sin(y * r.uniform(2, 6) + r.uniform(0, 6)) * r.uniform(.6, 2) + r.uniform(0, 6)) / 6
    return np.clip((np.array(col)[None, None] * (.78 + .55 * f[..., None])), 0, 255), m
def panel(n):
    ground, robe, cloak = [(BLUE, RED, WHITE), (RED, BLUE, GOLD), (BLUE, GREEN, RED), (RED, WHITE, BLUE), (GREEN, RED, BLUE), (BLUE, GOLD, VIOLET), (RED, GREEN, WHITE), (BLUE, VIOLET, GOLD)][n]; im = Image.new('RGB', (W, H), ground); d = ImageDraw.Draw(im); lead = Image.new('L', (W, H), 0); L = ImageDraw.Draw(lead); c = W / 2 + q.uniform(-14, 14)
    for i in range(9):       # damask on the ground
        for j in range(14): x, y = 40 + i * 86 + (j % 2) * 43, 260 + j * 84; k = tuple(int(v * 1.5 + 14) for v in ground); d.ellipse((x - 14, y - 20, x + 14, y + 20), outline=k, width=4); d.line((x, y - 30, x, y + 30), fill=k, width=3)
    def shape(P, col, seed, curved=None):
        m = Image.new('L', (W, H), 0); ImageDraw.Draw(m).polygon(P, fill=255); a, _ = folds(None, col, seed); im.paste(Image.fromarray(a.astype('u1')), (0, 0), m); L.line(P + [P[0]], fill=255, width=9, joint='curve')
    lean = q.uniform(-26, 26); hx, hy = c + lean, 520
    arcp = lambda P: [(float(a), float(b)) for a, b in zip(nd.gaussian_filter1d(np.interp(np.linspace(0, len(P) - 1, 90), range(len(P)), [p[0] for p in P]), 2.4, mode='nearest'), nd.gaussian_filter1d(np.interp(np.linspace(0, len(P) - 1, 90), range(len(P)), [p[1] for p in P]), 2.4, mode='nearest'))]
    d.ellipse((hx - 104, hy - 110, hx + 104, hy + 98), fill=GOLD if ground != GOLD else WHITE); L.ellipse((hx - 104, hy - 110, hx + 104, hy + 98), outline=255, width=8)
    shape(arcp([(hx - 40, 606), (c - 150, 680), (c - 190, 900), (c - 170, 1200), (c - 205, 1330), (c + 190, 1330), (c + 165, 1180), (c + 185, 880), (c + 150, 680), (hx + 40, 606), (hx - 40, 606)]), robe, n * 7)
    s = q.choice((-1, 1)); shape(arcp([(hx - s * 60, 610), (c - s * 190, 720), (c - s * 235, 1000), (c - s * 215, 1310), (c - s * 60, 1318), (c + s * 20, 1120), (c + s * 175, 1020), (c + s * 160, 900), (c - s * 10, 880), (c - s * 50, 720), (hx - s * 60, 610)]), cloak, n * 7 + 3)
    if cloak != GOLD: d.line(arcp([(c - s * 60, 1318), (c + s * 20, 1120), (c + s * 175, 1020)]), fill=GOLD, width=14)
    for x, y, w, h in ((hx, hy, 62, 80), (c + s * 70, 830, 34, 30), (c - s * 30, 860, 30, 34)): d.ellipse((x - w, y - h, x + w, y + h), fill=SKIN); L.ellipse((x - w, y - h, x + w, y + h), outline=230, width=5)
    hair = q.choice([(150, 96, 40), (210, 190, 150), (120, 70, 30)]); d.pieslice((hx - 72, hy - 92, hx + 72, hy + 60), 180, 360, fill=hair); d.ellipse((hx - 50, hy - 50, hx + 50, hy + 66), fill=SKIN)
    if n % 3: d.ellipse((hx - 40, hy + 18, hx + 40, hy + 112), fill=hair); d.ellipse((hx - 34, hy - 20, hx + 34, hy + 34), fill=SKIN)
    for e in (-20, 20): d.ellipse((hx + e - 8, hy - 8, hx + e + 8, hy + 2), fill=(70, 40, 26)); d.arc((hx + e - 15, hy - 24, hx + e + 15, hy - 2), 200, 340, fill=(90, 52, 34), width=4)
    d.line((hx, hy - 4, hx - 5, hy + 20, hx + 4, hy + 22), fill=(130, 84, 60), width=4); d.line((hx - 14, hy + 38, hx + 14, hy + 38), fill=(140, 50, 40), width=5)
    t = n % 4; X = c + s * 128        # what the hand holds: a staff, a book, a palm, a sword
    if t == 0: d.line((X, 560, X - s * 10, 1300), fill=GOLD, width=16); d.arc((X - 46, 500, X + 46, 600), 150, 400, fill=GOLD, width=16)
    if t == 1: d.rectangle((X - 62, 770, X + 42, 900), fill=(190, 40, 30)); d.rectangle((X - 50, 780, X + 32, 890), fill=WHITE); L.rectangle((X - 62, 770, X + 42, 900), outline=255, width=6)
    if t == 2: [d.line((X, 1000 - i * 26, X + s * 60 * math.sin(i / 14 * 3.1) * k, 960 - i * 30), fill=(90, 170, 60), width=9) for i in range(15) for k in (-1, 1)]; d.line((X, 1020, X, 560), fill=(90, 170, 60), width=10)
    if t == 3: d.line((X, 600, X, 1250), fill=WHITE, width=18); d.line((X - 50, 880, X + 50, 880), fill=GOLD, width=16)
    # canopy and pillars, white with yellow stain; border; foot with letters that say nothing
    ST = (222, 214, 180)
    for sx in (0, W - 92): d.rectangle((sx, 0, sx + 92, H), fill=ST); [d.rectangle((sx + 14, y, sx + 78, y + 30), fill=GOLD) for y in range(300, 1360, 176)]; [d.line((sx + k, 0, sx + k, H), fill=(150, 140, 108), width=5) for k in (26, 66)]; L.line((sx + (92 if sx == 0 else 0), 300, sx + (92 if sx == 0 else 0), 1380), fill=255, width=9); L.line([(sx + 46, y) for y in (0, H)], fill=0)
    d.rectangle((0, 0, W, 215), fill=ST); d.chord((92, 130, W - 92, 520), 180, 360, fill=ground); d.arc((86, 124, W - 86, 520), 180, 360, fill=GOLD, width=22); L.arc((80, 118, W - 80, 520), 180, 360, fill=255, width=9)
    for i in range(6): x = 90 + i * (W - 180) / 5; d.ellipse((x - 44, 52, x + 44, 140), fill=GOLD if i % 2 else (188, 176, 138)); L.ellipse((x - 44, 52, x + 44, 140), outline=200, width=5)
    d.pieslice((W / 2 - 90, 20, W / 2 + 90, 200), 180, 360, fill=(240, 226, 180)); L.line((0, 40, W, 40), fill=255, width=8)
    d.rectangle((0, 1336, W, H), fill=ST); d.rectangle((92, 1380, W - 92, 1470), fill=(236, 226, 190)); L.line((0, 1336, W, 1336), fill=255, width=9); L.rectangle((92, 1380, W - 92, 1470), outline=230, width=6); x = 112
    while x < W - 130: w = q.uniform(14, 34); d.line((x, 1400, x + q.uniform(-4, 8), 1450), fill=(40, 26, 14), width=8); d.line((x, q.choice((1400, 1425, 1450)), x + w * .7, q.choice((1400, 1425, 1450))), fill=(40, 26, 14), width=6); x += w + 6
    # the ground and the cloths are pieced together: breaks between near points
    P = np.array([(q.uniform(0, W), q.uniform(0, H)) for _ in range(105)]); y, x = np.mgrid[0:H:3, 0:W:3]; D = (x[..., None] - P[:, 0]) ** 2 + (y[..., None] - P[:, 1]) ** 2; near = D.argmin(-1); e = (np.abs(np.diff(near, axis=0, prepend=near[:1])) + np.abs(np.diff(near, axis=1, prepend=near[:, :1]))) > 0; e = nd.zoom(nd.binary_dilation(e).astype('f'), 3, order=1)[:H, :W]; tone = np.random.RandomState(n).uniform(.72, 1.2, len(P))[near]; tone = nd.zoom(tone, 3, order=0)[:H, :W]
    keep = np.ones((H, W)); yy, xx = np.mgrid[0:H, 0:W]; keep[((xx - hx) / 74) ** 2 + ((yy - hy) / 100) ** 2 < 1] = 0; a = np.asarray(im, 'f') * np.where(keep, tone, 1)[..., None]; l = np.maximum(np.asarray(lead, 'f') / 255, e * keep * .92); fr = np.minimum.reduce([xx, W - 1 - xx]); l = np.maximum(l, (fr < 6) * 1.); l[np.abs((yy % 384) - 383) < 8] = 1
    dirt = nd.gaussian_filter(l, 22); a *= (1 - l)[..., None] * np.clip(1.12 - dirt * 1.0, .4, 1.1)[..., None]; g = np.random.RandomState(n + 50).rand(H // 8, W // 8); g = nd.zoom(nd.gaussian_filter(g, 1.2), 8, order=1); a *= (.72 + .56 * g)[..., None]; return Image.fromarray(np.clip(a, 0, 255).astype('u1'))
for n in range(8): ALL.paste(panel(n), ((n % 4) * W, (n // 4) * H))
ALL = ALL.resize((2048, 2048), Image.LANCZOS); ALL.save(OUT + '/glass.webp', quality=88, method=6); ALL.resize((1000, 1000)).save(OUT + '/glass_look.jpg'); print('glass', os.path.getsize(OUT + '/glass.webp') // 1024, 'kB', np.asarray(ALL).mean((0, 1)))
