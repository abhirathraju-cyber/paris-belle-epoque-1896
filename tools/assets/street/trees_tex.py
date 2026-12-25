"""Leaf textures drawn from scratch (numpy + PIL): plane leaf and horse chestnut leaflet, upper and lower faces, height for bump, bark.
python3 tools/assets/street/trees_tex.py   -> raw/street/trees/t_*.png"""
import os, math, numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy.ndimage import gaussian_filter, zoom
R = os.path.abspath(os.path.join(os.path.dirname(__file__), '../../../raw/street/trees')); os.makedirs(R, exist_ok=True)
N = 1024; SS = 2; M = N * SS
def fb(seed, base=6, oct=5):
    r = np.random.RandomState(seed); o = np.zeros((N, N)); a = 1
    for k in range(oct):
        n = base * 2**k; o += a * zoom(r.rand(n + 3, n + 3), N / n, order=3)[:N, :N]; a *= .55
    return (o - o.min()) / (o.max() - o.min())
def srgb(l): l = np.clip(l, 0, 1); return np.where(l <= .0031308, l * 12.92, 1.055 * l ** (1/2.4) - .055)
def edge(P, wob, seed, teeth=0, curve=.0):
    """polygon with slightly hollow edges between the points"""
    out = []; n = len(P)
    for i in range(n):
        a, b = np.array(P[i], float), np.array(P[(i+1) % n], float); d = b - a; q = np.array([-d[1], d[0]])
        for t in np.linspace(0, 1, 8, endpoint=False): out.append(a + d * t + q * curve * 4 * t * (1 - t))
    return out
def layers(outline, veins, seed, name, up, down, vein_up, vein_dn, gloss=.0):
    """outline in unit square coords (x right, y up); veins: list of (pts, w0, w1)"""
    im = Image.new('L', (M, M), 0); ImageDraw.Draw(im).polygon([(p[0] * M, (1 - p[1]) * M) for p in outline], fill=255); mask = np.asarray(im.resize((N, N), Image.LANCZOS)) / 255.
    def draw(vs, scale=1):
        v = Image.new('L', (M, M), 0); d = ImageDraw.Draw(v)
        for pts, w0, w1 in vs:
            for i in range(len(pts) - 1):
                t = i / max(1, len(pts) - 2); w = (w0 * (1 - t) + w1 * t) * M * scale; (x0, y0), (x1, y1) = pts[i], pts[i+1]
                d.line([(x0*M, (1-y0)*M), (x1*M, (1-y1)*M)], fill=255, width=max(1, int(round(w)))); r = w / 2; d.ellipse([x1*M-r, (1-y1)*M-r, x1*M+r, (1-y1)*M+r], fill=255)
        return np.asarray(v.resize((N, N), Image.LANCZOS)) / 255.
    V = draw(veins); halo = gaussian_filter(draw(veins, 2.2), 7); big, fine = fb(seed), fb(seed + 1, 40, 4); cells = np.abs(fb(seed + 2, 60, 2) - .5) * 2
    ins = gaussian_filter(mask, 14); rim = np.clip((ins - .5) * 2, 0, 1)
    def face(base, vein, k):
        b = np.array(base)[None, None]; c = b * (1 + (.34 * (big - .5) + .22 * (fine - .5) + .10 * (cells - .5)) * k)[..., None]
        c = c * (1 + .28 * halo * k)[..., None] * (.86 + .14 * rim)[..., None]; c[..., 0] *= 1 + .25 * (big - .5)
        return c * (1 - V[..., None] * .75) + np.array(vein) * V[..., None] * .75
    for f, b, v, k in (('u', up, vein_up, 1), ('d', down, vein_dn, .7)):
        Image.fromarray((np.dstack([srgb(face(b, v, k)), mask]) * 255 + .5).astype('u1'), 'RGBA').save(f'{R}/t_{name}_{f}.png')
    h = .5 - .32 * gaussian_filter(V, 1.5) - .25 * gaussian_filter(draw(veins, 3), 9) + .12 * gaussian_filter(cells, 2) + .1 * (fine - .5); Image.fromarray((np.clip(h, 0, 1) * 255).astype('u1')).save(f'{R}/t_{name}_h.png')
def bend(a, b, k, n=10):
    a, b = np.array(a, float), np.array(b, float); d = b - a; q = np.array([-d[1], d[0]]); return [tuple(a + d * t + q * k * 4 * t * (1 - t)) for t in np.linspace(0, 1, n)]
# London plane: 3 to 5 lobes, sinuses a third to a half deep, few coarse pointed teeth, broad cordate base
half = [(0, .02), (.07, -.055), (.19, -.065), (.33, -.05), (.345, .015), (.53, .02), (.47, .115), (.525, .20), (.425, .245), (.55, .315), (.60, .37), (.605, .435), (.72, .60), (.555, .57), (.50, .635), (.42, .575), (.285, .535), (.275, .62), (.335, .715), (.235, .765), (.225, .87), (.125, .925), (0, 1.14)]
def plane(seed, name, wide=1, deep=1):
    r = np.random.RandomState(seed); sx = lambda: 1
    L = [(-x * wide * (1 + .05 * r.randn()), y + .012 * r.randn()) for x, y in half[1:-1]]; Rr = [(x * wide * (1 + .05 * r.randn()), y + .012 * r.randn()) for x, y in half[1:-1]]
    if deep != 1:
        f = lambda P: [(x * (deep if i in (15, 16) else 1), y - (.05 * (1 / deep - 1) if i in (15, 16) else 0)) for i, (x, y) in enumerate(P)]; L, Rr = f(L), f(Rr)
    P = [(0, .02)] + Rr + [(0, 1.14)] + L[::-1]; T = lambda p: (.5 + p[0] * .62, .09 + p[1] * .77)
    O = edge([T(p) for p in P], 0, seed, curve=.035); v = []; o = T((0, .02))
    ends = [((0, 1.10), .013, 0), ((.70 * wide, .585), .010, .06), ((-.70 * wide, .585), .010, -.06), ((.50 * wide, .025), .007, .08), ((-.50 * wide, .025), .007, -.08)]
    for e, w, k in ends:
        m = bend(o, T(e), -k, 14); v.append((m, w, .002)); n = 7 if w > .009 else 4
        for j in range(n):
            t = (j + 1.6) / (n + 2); i = int(t * 13); p = np.array(m[i]); d = np.array(m[i+1]) - p; d /= np.linalg.norm(d)
            for s in (1, -1):
                a = s * math.radians(46 + 6 * r.randn()); q = np.array([d[0]*math.cos(a) - d[1]*math.sin(a), d[0]*math.sin(a) + d[1]*math.cos(a)]); ln = (.22 if e[0] == 0 else .16) * math.sin(math.pi * min(.95, .25 + t * .75)) + .03
                b = bend(p, p + q * ln, -.07 * s, 8); v.append((b, .0045, .0012))
                for g in (3, 5):
                    a2 = -s * .8; z = np.array([q[0]*math.cos(a2) - q[1]*math.sin(a2), q[0]*math.sin(a2) + q[1]*math.cos(a2)]); v.append((bend(b[g], np.array(b[g]) + z * ln * .4, .05, 5), .002, .001))
    layers(O, v, seed, name, (.078, .150, .030), (.15, .21, .088), (.20, .27, .10), (.26, .30, .15))
plane(3, 'pa', 1.0); plane(11, 'pb', .92, .8); plane(23, 'pc', 1.03, 1.15)
def leaflet(seed, name):
    r = np.random.RandomState(seed); T = lambda p: (.5 + p[0], .03 + p[1] * .94); w = lambda t: .165 * (math.sin(math.pi * min(1, t ** 1.75)) ** .8) * (1 - .1 * t) + .012 * (1 - t)
    pr = [(t, w(t)) for t in np.linspace(0, .97, 60)]; tooth = lambda i: (1 + (.055 if i % 2 else -.02) * (i > 14))
    P = [(x * tooth(i), t) for i, (t, x) in enumerate(pr)] + [(0, 1.0)] + [(-x * tooth(i), t) for i, (t, x) in enumerate(pr)][::-1]
    v = [([T((.004 * math.sin(t * 5), t)) for t in np.linspace(0, .985, 14)], .015, .002)]
    for j in range(17):
        t = .1 + j * .05
        for s in (1, -1):
            t0 = t + (.012 if s > 0 else 0); t1 = min(.985, t0 + .13); v.append((bend(T((0, t0)), T((s * w(t1) * .93, t1)), .05 * s, 8), .0055, .0015))
    layers([T(p) for p in P], v, seed, name, (.074, .145, .033), (.125, .185, .076), (.13, .19, .07), (.2, .25, .12))
leaflet(5, 'ca')
print('ok')
