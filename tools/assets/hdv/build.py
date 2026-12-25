"""The Hotel de Ville of Paris as finished in 1882 (Ballu and Deperthes). Run: py build.py <parts dir> <out dir>
Sizes are read off a photograph of about 1900 (Braun) whose camera was solved against the plan of our map (docs/SOURCES.md); good to about .3 m on the west front.
Building frame: see mesh.py. Writes near.npz and far.npz; shade.py adds the dirt, join.py writes the model."""
import sys, math
import numpy as np
from mesh import Mesh, Frame
S = (.59, .583, .555)                  # limestone 14 years in the smoke: grey, not honey
st = lambda k=1: tuple(c * k for c in S)
SL, LEAD, WOOD, IRON, DARK = (.78, .8, .86), (.30, .31, .33), (.085, .07, .055), (.10, .105, .10), (.03, .03, .032)
AX = {'arch': 1}
# ---- profiles (out, up)
STRING = [(0, 0), (.05, 0), (.05, .16), (.09, .18), (.09, .34), (.13, .38), (.13, .42), (.02, .44), (.02, .66), (.07, .7), (.12, .78), (.3, .8), (.3, .92), (.36, .97), (.4, 1.05), (.4, 1.1), (0, 1.16)]        # 1.16 high
CORN = [(0, 0), (.05, 0), (.05, .2), (.1, .22), (.1, .42), (.15, .48), (.02, .5), (.02, 1.0), (.08, 1.04), (.12, 1.12), (.38, 1.15), (.38, 1.3), (.45, 1.36), (.5, 1.46), (.5, 1.52), (0, 1.58)]            # 1.58 high
TOP = [(0, 0), (.05, 0), (.05, .16), (.1, .18), (.1, .34), (.02, .36), (.02, .5)]                                                                                                # below the brackets
CROWN = [(0, 0), (.62, .02), (.62, .2), (.7, .26), (.78, .4), (.78, .46), (.1, .52)]
BASE = [(0, 0), (.06, 0), (.06, .3), (0, .36)]
CAPB = [(0, 0), (.06, .04), (.1, .14), (.1, .3), (.16, .36), (.16, .5), (0, .55)]
IMP = [(0, 0), (.05, .03), (.09, .12), (.09, .22), (0, .25)]
ARCH = [(0, 0), (0, .06), (.1, .06), (.12, .1), (.22, .1), (.24, .14), (.28, 0)]
HOOD = [(0, 0), (.06, .05), (.1, .14), (.28, .18), (.28, .28), (.34, .36), (0, .42)]

ARCH3 = [(0, 0), (0, .07), (.2, .12), (.28, 0)]
class H(Mesh):
    def run(s, path, prof, *a, **k):
        if s.q or max(p[1] for p in prof) - min(p[1] for p in prof) > .45: Mesh.run(s, path, prof, *a, **k)       # far: only the big lines
    def frame(s, *a, **k):
        if s.q: Mesh.frame(s, *a, **k)
    def panel(s, *a, **k):
        if s.q: Mesh.panel(s, *a, **k)
    def archrun(s, h, prof, *a, **k):
        if not s.q: prof = [(0, 0), (0, max(p[1] for p in prof)), (prof[-1][0], 0)]
        Mesh.archrun(s, h, ARCH3 if prof is ARCH and s.coarse > 1 else prof, *a, **k)
    # ---- orders
    def pil(s, x, z, y0, y1, w=.62, d=.16, hc=.8, flutes=5, tint=None, cap=True):
        """pilaster against the wall plane z: base, fluted shaft, leafy capital; y1 is the top of the capital"""
        t = tint or st(1.03); h = w / 2
        if not s.q: s.box(x - h, x + h, y0, y1, z, z + d, tint=t, skip='bdu'); return
        s.run([(x - h, z), (x - h, z + d), (x + h, z + d), (x + h, z)], [(.1, 0), (.1, .16), (.07, .24), (.05, .28), (.05, .34), (0, .4)], y=y0, tint=t, caps=False)
        L = [(x - h, z), (x - h, z + d)]
        if flutes and s.coarse == 1:
            m = w * .12; g = (w - 2 * m) / flutes
            for i in range(flutes): a = x - h + m + g * i; L += [(a + g * .12, z + d), (a + g * .3, z + d - .035), (a + g * .7, z + d - .035), (a + g * .88, z + d)]
        L += [(x + h, z + d), (x + h, z)]; s.vrun(L, y0 + .4, y1 - hc, tint=t)
        if cap: s.put('capital', x, y1 - hc, z, (w, hc, d * 2.2))
        else: s.run([(x - h, z), (x - h, z + d), (x + h, z + d), (x + h, z)], [(0, 0), (.04, .05), (.04, .3), (.1, .4), (.1, .55), (0, .58)], y=y1 - .58, tint=t, caps=False)
    def col(s, x, z, y0, y1, r=.33, hc=.75, fl=True, tint=None, drum=False):
        """engaged column standing free of the wall by most of its girth"""
        t = tint or st(1.04)
        if not s.q: s.box(x - r, x + r, y0, y1, z - r, z + r * .9, tint=t, skip='bdu'); return
        fl = fl and s.coarse == 1; n = 10 if s.coarse == 1 else 6; c = lambda k: [((math.cos(a) * (r - (.03 if fl and j % 2 else 0)), math.sin(a) * (r - (.03 if fl and j % 2 else 0)))) for j, a in [(j, math.pi * 1.12 - j * math.pi * 1.24 / (n * 2)) for j in range(n * 2 + 1)]]
        s.box(x - r * 1.35, x + r * 1.35, y0, y0 + .14, z - r, z + r * 1.35, tint=t, skip='bd'); s.lathe([(r * 1.32, 0), (r * 1.36, .07), (r * 1.3, .13), (r * 1.12, .17), (r * 1.1, .21), (r * 1.18, .27), (r * 1.1, .31), (r, .36)], x, z, y0 + .14, 14, tint=t, a0=-.4, a1=math.pi + .4)
        P = [(x + a, z + b) for a, b in c(1)]; s.vrun(P, y0 + .5, y0 + (y1 - y0) * .36, 1, 1, (x, z), tint=t); s.vrun(P, y0 + (y1 - y0) * .36, y1 - hc, 1, .87, (x, z), tint=t); s.put('capital', x, y1 - hc, z, (r * 1.75, hc, r * 1.75))
        if drum: s.lathe([(r * 1.0, 0), (r * 1.14, .03), (r * 1.14, .1), (r * 1.0, .13)], x, z, y0 + (y1 - y0) * .34, 14, tint=t, a0=-.4, a1=math.pi + .4)
    def niche(s, x, z, y0, y1, w=.95, d=.42, kind=0, name=None, k=.86, shelf=True, wallbox=None):
        """a round niche: returns the hole for the wall; the statue stands in it"""
        sp = y1 - w / 2; r = w / 2; n = s.seg(10, 4)
        if s.q:
            A = [math.pi * i / n for i in range(n + 1)]; f = d / r
            Q = [[(x - r * math.cos(a), y0, z - d * math.sin(a)), (x - r * math.cos(b), y0, z - d * math.sin(b)), (x - r * math.cos(b), sp, z - d * math.sin(b)), (x - r * math.cos(a), sp, z - d * math.sin(a))] for a, b in zip(A, A[1:])]
            nn = lambda a: (math.cos(a), 0, math.sin(a)); s.quads('limestone', Q, N=[[nn(a), nn(b), nn(b), nn(a)] for a, b in zip(A, A[1:])], tint=st(.92))
            E = [math.pi / 2 * j / 5 for j in range(6)]; p = lambda a, e: (x - r * math.cos(a) * math.cos(e), sp + r * math.sin(e), z - d * math.sin(a) * math.cos(e) * (1 - .06 * (round(a / math.pi * n) % 2))); Q = [[p(a, e), p(b, e), p(b, g), p(a, g)] for a, b in zip(A, A[1:]) for e, g in zip(E, E[1:])]
            s.quads('limestone', [q for q in Q], tint=st(.92)); s.quads('limestone', [[(x - r * math.cos(a), y0, z - d * math.sin(a)), (x - r * math.cos(a), y0, z), (x - r * math.cos(b), y0, z), (x - r * math.cos(b), y0, z - d * math.sin(b))] for a, b in zip(A, A[1:])], tint=st(.9))
            s.archrun(dict(x=x, w=w, y1=y1, arch=True), [(0, 0), (0, .05), (.09, .07), (.13, 0)], z, tint=st(1.02), legs=0)
            if shelf: s.run([(x - r - .12, z), (x - r - .12, z + .06), (x + r + .12, z + .06), (x + r + .12, z)], [(0, 0), (.1, .1), (.16, .14), (.16, .24), (0, .27)], y=y0 - .27, tint=st(), caps=False)
        else: s.quads('limestone', [[(x - r, y0, z + .03), (x + r, y0, z + .03), (x + r, y1, z + .03), (x - r, y1, z + .03)]], tint=st(.45))
        if name: s.put(name, x, y0 + .1, z - d * .28, k, turn=s.rs.uniform(-.25, .25))
        return dict(x=x, w=w, y0=y0, y1=y1, arch=True, d=.0 if s.q else .3, nosill=True)
    STAT = ['scholar', 'cavalier', 'orator', 'ancient', 'artist', 'city']; _k = 0
    def who(s, pick=None):
        p = pick or ['scholar', 'cavalier', 'ancient', 'orator', 'artist']; s._k += 1; return p[(s._k * 7 + s._k // 5) % len(p)]
    # ---- windows
    def pane(s, h, z, kind=0):
        """glass that knows its room: one sheet for the opening"""
        z = z if s.q else z + h.get('d', .4) + .03       # far away the walls have no holes: the glass lies on them
        x, w, y0, y1 = h['x'], h['w'], h['y0'], h['y1']; room = (s.rs.rand(), w, y1 - y0, kind); uv = lambda p: ((p[0] - x) / w + .5, (p[1] - y0) / (y1 - y0))
        if h.get('arch'): sp = s.arc(h)[0][1]; P = [(x, sp)] + [(x + w / 2, y0), (x + w / 2, sp)][:1] + s.arc(h)[::-1] + [(x - w / 2, y0)]
        else: P = [(x - w / 2, y0), (x + w / 2, y0), (x + w / 2, y1), (x - w / 2, y1)]
        I = [(0, i, i + 1) for i in range(1, len(P) - 1)] + ([(0, len(P) - 1, 1)] if h.get('arch') else []); k = 1 + .08 / w; yc = (y0 + y1) / 2; s.add('window', [(x + (p[0] - x) * k, yc + (p[1] - yc) * (1 + .08 / (y1 - y0)), z - .025) for p in P], [(0, 0, 1)] * len(P), [uv(p) for p in P], I, room=room)
    def timber(s, h, z, bars=2, stile=True, blind=0, tint=WOOD):
        x, w, y0, y1 = h['x'], h['w'], h['y0'], h['y1']; sp = s.arc(h)[0][1] if h.get('arch') else y1; a, b = x - w / 2, x + w / 2; t = .075; s.pane(h, z)
        if s.q:
            B = lambda x0, x1, y0_, y1_, d=.05: s.box(x0, x1, y0_, y1_, z, z + d, 'paintedWood', tint, skip='blr' if x1 - x0 > y1_ - y0_ else 'bdu')
            s.box(a, a + t, y0, sp, z, z + .05, 'paintedWood', tint, skip='bdul'); s.box(b - t, b, y0, sp, z, z + .05, 'paintedWood', tint, skip='bdur'); B(a + t, b - t, y0, y0 + .12)
            if h.get('arch'): s.archrun(dict(x=x, w=w - 2 * t, y1=y1 - t, arch=True, flat=h.get('flat', 1)), [(0, 0), (0, .05), (t, .05)], z, 'paintedWood', tint); B(a + t, b - t, sp - .05, sp + .05, .06); 
            else: B(a + t, b - t, y1 - t, y1)
            if stile: B(x - .05, x + .05, y0 + .12, y1 - t, .065)
            for i in range(1, bars + 1): y = y0 + (sp - y0) * i / (bars + 1); B(a + t, b - t, y - .018, y + .018, .035)
        if blind: s.blind(h, z + (.1 if s.q else h.get('d', .4) + .08), blind, sp)
    def blind(s, h, z, f, sp):
        """white canvas blind let down outside the glass, now and then pushed out at the foot"""
        a, b = h['x'] - h['w'] / 2 + .03, h['x'] + h['w'] / 2 - .03; y = sp - (sp - h['y0']) * f; o = z + (.5 if s.rs.rand() < .3 and s.q else .03); g = s.rs.uniform(.8, 1); c = (.62 * g, .6 * g, .55 * g); n = 4 if s.q else 1; pt = lambda t: (sp + (y - sp) * t, z + (o - z) * t ** 1.5)
        s.quads('canvas', [[(a, pt((i + 1) / n)[0], pt((i + 1) / n)[1]), (b, pt((i + 1) / n)[0], pt((i + 1) / n)[1]), (b, pt(i / n)[0], pt(i / n)[1]), (a, pt(i / n)[0], pt(i / n)[1])] for i in range(n)], tint=c)
        if s.q: s.box(a, b, y - .04, y, o - .02, o + .02, 'paintedWood', (.3, .28, .24))
    def cross(s, h, z, rows=(.6,), w=.15):
        """stone mullion and transoms, the glass behind them"""
        x, y0, y1 = h['x'], h['y0'], h['y1']; a, b = x - h['w'] / 2, x + h['w'] / 2; s.pane(h, z)
        if not s.q: return
        t = st(1.02); s.vrun([(x - w / 2, z), (x - w / 2, z + .14), (x - w / 4, z + .22), (x + w / 4, z + .22), (x + w / 2, z + .14), (x + w / 2, z)], y0, y1 - (.02 if h.get('arch') else 0), tint=t)
        for r in rows: y = y0 + (y1 - y0) * r; s.box(a, b, y - w / 2, y + w / 2, z, z + .19, tint=t)
        for c in ((a + x - w / 2) / 2, (b + x + w / 2) / 2):         # leaded lights
            s.box(c - .02, c + .02, y0, y1 - (.3 if h.get('arch') else 0), z, z + .03, 'paintedWood', DARK, skip='budlr')
        for i in range(1, 6): y = y0 + (y1 - y0) * i / 6; s.box(a, b, y - .012, y + .012, z, z + .025, 'paintedWood', DARK, skip='blrdu') if not h.get('arch') or i < 5 else None
    def key(s, x, y, z, k=.42): s.put('bracket', x, y - k * .5, z, (k * .8, k * 1.15, k * .6)) if s.q else None
    def lid(s, x0, x1, z0, z1, lo, hi=None):
        """closes a ledge that stands off the wall: its underside at lo, its top at hi"""
        s.quads('limestone', [[(x0, lo, z0), (x1, lo, z0), (x1, lo, z1), (x0, lo, z1)]] + ([[(x0, hi, z1), (x1, hi, z1), (x1, hi, z0), (x0, hi, z0)]] if hi else []), tint=st())
    # ---- lines of mouldings with their breaks
    def line(s, x0, x1, z, breaks, d=.2, w=.8, ends=(0, 0)):
        """path along a wall with a step forward at each pilaster; ends: how far the line comes out of the wall behind at each end"""
        P = [(x0, z - ends[0])] if ends[0] else []; P.append((x0, z))
        for b in sorted(breaks if s.q else []):
            b, dd, ww = b if isinstance(b, tuple) else (b, d, w)
            if b - ww / 2 <= x0 + .02: P[-1] = (x0, z + dd); P += [(b + ww / 2, z + dd), (b + ww / 2, z)]
            elif b + ww / 2 >= x1 - .02: P += [(b - ww / 2, z), (b - ww / 2, z + dd), (x1, z + dd)]
            else: P += [(b - ww / 2, z), (b - ww / 2, z + dd), (b + ww / 2, z + dd), (b + ww / 2, z)]
        if P[-1][0] < x1 - 1e-6: P.append((x1, z))
        if ends[1]: P.append((x1, z - ends[1]))
        return P
    def brackets(s, x0, x1, y, z, k=(.42, .5, .55), gap=.62):
        n = max(2, round((x1 - x0) / gap)); [s.put('bracket', x0 + (x1 - x0) * (i + .5) / n, y, z, k) for i in range(n)] if s.q else None
    def balusters(s, x0, x1, y, z, h=.62, gap=.3, tint=None, k=1):
        """rail, foot and turned balusters"""
        t = tint or st(1.02); s.box(x0, x1, y, y + .12, z - .16, z + .16, tint=t, skip='d'); s.box(x0, x1, y + .12 + h, y + .28 + h, z - .19, z + .19, tint=t, skip='')
        if not s.q: s.box(x0, x1, y + .12, y + .12 + h, z - .05, z + .05, tint=st(.6), skip='du'); return
        n = max(1, round((x1 - x0) / gap)); [s.put('baluster', x0 + (x1 - x0) * (i + .5) / n, y + .12, z, (h * k, h, h * k)) for i in range(n)]
    def pierced(s, x0, x1, y, z, h=.6, t=.14):
        """balustrade of pierced panels between little piers, as over the middle of the front"""
        c = st(1.02); s.box(x0, x1, y, y + .1, z - t, z + t, tint=c, skip='d'); s.box(x0, x1, y + .1 + h, y + .24 + h, z - t - .04, z + t + .04, tint=c, skip=''); n = max(1, round((x1 - x0) / 1.4)); w = (x1 - x0) / n
        if not s.q: s.box(x0, x1, y + .1, y + .1 + h, z - .05, z + .05, tint=st(.55), skip='du'); return
        for i in range(n):
            a = x0 + w * i; s.box(a, a + .16, y + .1, y + .1 + h, z - t, z + t, tint=c, skip='du'); s.box(a + w - .16, a + w, y + .1, y + .1 + h, z - t, z + t, tint=c, skip='du'); m = (w - .32) / 3
            for j in range(3):
                q = a + .16 + m * (j + .5)
                if j < 2: s.box(q + m / 2 - .04, q + m / 2 + .04, y + .1, y + .1 + h, z - .08, z + .08, tint=c, skip='du')
                ring = [(q + math.cos(u) * m * .38, y + .1 + h / 2 + math.sin(u) * h * .4, z) for u in np.linspace(0, math.tau, 9)]; s.sweep(ring, .045, 4, 'limestone', c)
    # ---- dormers
    def dormer(s, x, y, z, big=True, back=2.6):
        if big:         # stone, with a pediment
            t = st(1.03); h = dict(x=x, w=1.5, y0=y + .75, y1=y + 3.45, d=.3); s.wall(x - 1.35, x + 1.35, y, y + 3.65, z, [h], 'limestone', t, step=2); s.timber(h, z - .28, 2, blind=s.rs.choice([0, 0, .5, .8])); s.frame(h, .16, .07, z, tint=t)
            s.box(x - 1.35, x + 1.35, y, y + 3.65, z - back, z, 'limestone', st(.95), skip='bfud')
            for q in (-1.12, 1.12): s.pil(x + q, z, y + .3, y + 3.62, .3, .1, .42, 0, t)
            s.run([(x - 1.35, z - back * .6), (x - 1.35, z + .1), (x + 1.35, z + .1), (x + 1.35, z - back * .6)], [(0, 0), (.05, .05), (.05, .26), (.1, .32), (.26, .36), (.26, .46), (.32, .55), (0, .6)], y=y + 3.62, tint=t, caps=False); Y = y + 4.2
            s.box(x - .95, x + .95, Y, Y + .62, z - .5, z + .02, tint=t, skip='bd'); s.run([(x - 1.0, z - .5), (x - 1.0, z + .04), (x + 1.0, z + .04), (x + 1.0, z - .5)], [(0, 0), (.1, .06), (.1, .14), (0, .16)], y=Y + .6, tint=t, caps=False)
            s.quads('limestone', [[(x - 1.05, Y + .74, z), (x + 1.05, Y + .74, z), (x, Y + 1.36, z), (x, Y + 1.36, z)]], tint=t); s.quads('limestone', [[(x - 1.12, Y + .74, z + .12), (x, Y + 1.46, z + .12), (x, Y + 1.46, z - .5), (x - 1.12, Y + .74, z - .5)], [(x, Y + 1.46, z + .12), (x + 1.12, Y + .74, z + .12), (x + 1.12, Y + .74, z - .5), (x, Y + 1.46, z - .5)], [(x - 1.12, Y + .74, z + .12), (x - .9, Y + .74, z + .12), (x, Y + 1.34, z + .12), (x, Y + 1.46, z + .12)], [(x + .9, Y + .74, z + .12), (x + 1.12, Y + .74, z + .12), (x, Y + 1.46, z + .12), (x, Y + 1.34, z + .12)]], tint=t)
            s.quads('zinc', [[(x - 1.5, y + 4.2, z + .1), (x + 1.5, y + 4.2, z + .1), (x + 1.5, y + 4.35, z - back), (x - 1.5, y + 4.35, z - back)]], tint=LEAD); s.put('relief', x, Y + .06, z + .03, (.85, 1.1, .8))
        else:           # sheet metal, round-headed hood
            h = dict(x=x, w=1.2, y0=y + .45, y1=y + 2.85, d=.2); s.wall(x - 1.0, x + 1.0, y, y + 3.0, z, [h], 'zinc', LEAD, step=3); s.timber(h, z - .2, 2, blind=s.rs.choice([0, 0, .4, .9])); s.box(x - 1.0, x + 1.0, y, y + 3.0, z - back, z, 'zinc', LEAD, skip='bfud'); s.frame(h, .12, .06, z, 'zinc', LEAD)
            s.run([(x - 1.0, z - back * .6), (x - 1.0, z + .03), (x + 1.0, z + .03), (x + 1.0, z - back * .6)], [(0, 0), (.06, .04), (.2, .1), (.2, .18), (0, .22)], y=y + 2.98, mat='zinc', tint=LEAD, caps=False); n = s.seg(8, 3); A = [(x - 1.1 + 2.2 * i / n, y + 3.2 + .62 * math.sin(math.pi * i / n)) for i in range(n + 1)]
            s.quads('zinc', [[(a[0], y + 3.18, z + .12), (b[0], y + 3.18, z + .12), (b[0], b[1], z + .12), (a[0], a[1], z + .12)] for a, b in zip(A, A[1:])] + [[(a[0], a[1], z + .12), (b[0], b[1], z + .12), (b[0], b[1], z - back), (a[0], a[1], z - back)] for a, b in zip(A, A[1:])], tint=LEAD); s.put('relief', x, y + 3.2, z + .12, (.6, .9, .6)); s.put('urn', x, y + 3.75, z + .05, .32)
    def crest(s, a, b, h=.95, pitch=.62):
        """ironwork along a ridge, in the building frame (u, y, v)"""
        a, b = np.array(a, float), np.array(b, float); L = np.linalg.norm(b - a); e = (b - a) / L; F0 = s.F; n = np.array([e[2], 0, -e[0]]); s.F = Frame(); s.F.o = a; s.F.t = e; s.F.n = np.cross(e, (0, 1, 0)); 
        s.box(0, L, 0, .08, -.05, .05, 'iron', IRON, skip='d'); s.box(0, L, h * .62, h * .7, -.03, .03, 'iron', IRON, skip='') if h < 1.3 else None
        if s.q and h > 1.3:       # the pavilions: crosses with a ring in each, a stout rail over them
            k = max(1, round(L / pitch)); w = L / k; s.box(0, L, h - .16, h, -.08, .08, 'iron', IRON, skip=''); g = h * .62; H_ = (h - .16 + .08) / 2
            for i in range(k):
                x = w * i; c = x + w / 2
                for p, q in ((x, x + w), (x + w, x)): s.sweep([(p, .08, 0), (q, h - .16, 0)], .055, 4, tint=IRON)
                s.sweep([(c + math.cos(u) * w * .27, H_ + math.sin(u) * w * .27, 0) for u in np.linspace(0, math.tau, 9)], .055, 4, tint=IRON); s.box(x - .035, x + .035, .08, h - .16, -.035, .035, 'iron', IRON, skip='du')
        elif s.q:
            k = max(1, round(L / pitch)); w = L / k
            for i in range(k):
                x = w * i; c = x + w / 2; s.sweep([(x, 0, 0), (c, h * .62, 0)], .04, 3, tint=IRON); s.sweep([(x + w, 0, 0), (c, h * .62, 0)], .04, 3, tint=IRON); s.sweep([(c + math.cos(q) * w * .3, h * .33 + math.sin(q) * h * .22, 0) for q in np.linspace(0, math.tau, 7)], .035, 3, tint=IRON); s.quads('iron', [[(c - .06, h * .7, 0), (c + .06, h * .7, 0), (c + .1, h * .85, 0), (c, h * 1.05, 0)], [(c - .06, h * .7, 0), (c, h * 1.05, 0), (c - .1, h * .85, 0), (c - .06, h * .7, 0)]], tint=IRON)
        else: s.box(0, L, .08, h * .62, -.02, .02, 'iron', IRON, skip='du')
        s.F = F0
    def roof(s, foot, top, y0, y1, mat='slate', tint=SL, lead=.5, sides='fbrl', kick=.0):
        """hipped roof between two upright-sided rectangles (u0, u1, v0 back, v1 front); the top edge capped with lead"""
        (a, b, c, d), (e, f, g, h) = foot, top; F, K = {'f': [(a, y0, d), (b, y0, d), (f, y1, h), (e, y1, h)], 'r': [(b, y0, d), (b, y0, c), (f, y1, g), (f, y1, h)], 'b': [(b, y0, c), (a, y0, c), (e, y1, g), (f, y1, g)], 'l': [(a, y0, c), (a, y0, d), (e, y1, h), (e, y1, g)]}, None
        for k in sides: s.slope(*F[k], mat, tint)
        P = [(e - .14, h + .14), (f + .14, h + .14), (f + .14, g - .14), (e - .14, g - .14)]; F0 = s.F; s.F = Frame(); s.run(P, [(-.1, 0), (0, 0), (.0, .14), (.1, .2), (.1, .3), (0, .36), (0, lead * .8), (.12, lead * .9), (.12, lead + .1), (-.2, lead + .14)], y=y1 - .18, mat='zinc', tint=LEAD, closed=True); s.quads('zinc', [[(e, y1 + lead - .05, h), (f, y1 + lead - .05, h), (f, y1 + lead - .05, g), (e, y1 + lead - .05, g)]], tint=LEAD)
        if s.q:         # lead rolls on the hips
            for k in ((a, d, e, h), (b, d, f, h), (a, c, e, g), (b, c, f, g)): s.sweep([(k[0], y0, k[1]), (k[2], y1, k[3])], .09, 5, 'zinc', LEAD)
        s.F = F0
    def chimney(s, u0, u1, v0, v1, y0, band, y1, long='u'):
        """tall stack: plain shaft, band, panelled head with an ornament, cornice on brackets, parapet. (u0..u1, v0..v1)"""
        F0 = s.F; s.F = Frame(); t = st(.98); R = lambda o=0: [(u0 - o, v1 + o), (u1 + o, v1 + o), (u1 + o, v0 - o), (u0 - o, v0 - o)]; n = 2 if s.q else 1; ys = np.linspace(y0, band, 1 + (5 if s.q else 1))
        for p, q in zip(R(), R()[1:] + R()[:1]):
            for i in range(len(ys) - 1): s.quads('limestoneAshlar', [[(p[0], ys[i], p[1]), (q[0], ys[i], q[1]), (q[0], ys[i + 1], q[1]), (p[0], ys[i + 1], p[1])]], tint=t)
        s.run(R(), [(0, 0), (.08, .06), (.08, .3), (.16, .36), (.16, .5), (0, .55)], y=band, tint=t, closed=True); top = y1 - 1.5
        for p, q in zip(R(-.04), R(-.04)[1:] + R(-.04)[:1]):
            p, q = np.array(p), np.array(q); L = np.linalg.norm(q - p); e = (q - p) / L; G = Frame(p[0], p[1], (-e[1], e[0])); s.F = G; s.wall(0, L, band + .5, top + .34, 0, [], 'limestone', t, step=2)
            for x in (.22, L - .22): s.box(x - .2, x + .2, band + .55, top, 0, .07, tint=t, skip='bdu')
            if L > 3 and s.q and e[1] ** 2 + (p[1] > -13) > 0: h = top - band - .55; s.panel(.55, L - .55, band + .75, top - .2, .0, .05, .08, tint=t); s.put('cartouche', L / 2, band + .55 + h * .12, .0, (min(2.4, h * .78), h * .78, 1.3))
            if s.q: s.brackets(.1, L - .1, top + .02, 0, (.4, .34, .34), .55)
            s.F = Frame()
        s.run(R(-.04), [(0, 0), (.3, .02), (.3, .12), (.42, .24), (.42, .3), (.05, .36), (.05, .42), (.0, .44), (.0, 1.0), (.1, 1.06), (.1, 1.16), (-.3, 1.2)], y=top + .3, tint=st(.9), closed=True); s.quads('zinc', [[(u0, y1, v1), (u1, y1, v1), (u1, y1, v0), (u0, y1, v0)]], tint=DARK)
        if s.q:
            for i in range(3): s.lathe([(.16, 0), (.16, .55), (.2, .6), (.2, .7), (.1, .7)], u0 + (u1 - u0) * (.5 if long == 'v' else (i + 1) / 4), v0 + (v1 - v0) * (.5 if long == 'u' else (i + 1) / 4), y1 - .05, 6, 'limestone', (.62, .26, .17))
        s.F = F0

# ------------------------------------------------------------ pieces of the building
Y1, Y2, Y3 = 10.5, 18.92, 25.75       # tops of the string over the ground floor, of the main cornice, of the cornice of the pavilions
def wing(m, F, xs, W, x0, x1, first='flat', door=None, dorm=True, stats=True, gf=True, foot=True, fence=None):
    """a wing of equal bays: xs the middles, W the bay; x0..x1 the wall. first: flat (with a low storey over it) or arch"""
    m.F = F; P = [xs[0] - W / 2 + i * W for i in range(len(xs) + 1)]; H1, H2, HB = [], [], []; t = st()
    for i, x in enumerate(xs):
        if i == door: HB.append(dict(x=x, w=1.7, y0=0, y1=3.05, d=.5, nosill=True)); m.F = F; m.box(x - .85, x + .85, 0, 3.05, -.6, -.5, 'paintedWood', DARK, skip='budlr')
        else:
            for q in (-.47, .47): h = dict(x=x + q, w=.72, y0=1.1, y1=3.0, d=.3); HB.append(h); m.timber(h, -.28, 1, False)
        h = dict(x=x, w=1.78, y0=5.15, y1=8.5, arch=True, d=.42); H1.append(h); m.timber(h, -.4, 1, blind=m.rs.choice([0, .75, .85, .95, 1, .9]) if first == 'flat' else 0)
        if first == 'flat': a = dict(x=x, w=1.78, y0=11.2, y1=14.5, d=.4); b = dict(x=x, w=1.32, y0=15.92, y1=17.1, d=.35); H2 += [a, b]; m.timber(a, -.38, 1, blind=m.rs.choice([0, 0, .7, .9, 1, .96])); m.timber(b, -.33, 1, blind=m.rs.choice([0, 0, .5]))
        else: a = dict(x=x, w=1.9, y0=11.1, y1=16.0, arch=True, d=.45); H2.append(a); m.timber(a, -.43, 2)
    m.F = F
    if gf: m.wall(x0, x1, 0, 3.15, .1, HB, tint=st(.93)); m.wall(x0, x1, 3.15, 9.4, 0, H1, tint=t)
    m.wall(x0, x1, 9.4, 18.0, 0, H2, tint=st(1.02), marksy=(Y1,))
    if gf:
        m.run(m.line(x0, x1, .1, [], 0), BASE, y=0, tint=st(.9), caps=False); m.run(m.line(x0, x1, .1, P, .16, .8), CAPB, y=3.08, tint=t, caps=False)
        for p in P:
            if x0 - .1 < p < x1 + .1: m.box(p - .4, p + .4, .36, 3.1, .1, .26, tint=st(.92), skip='bdu'); m.pil(p, 0, 3.6, 9.36, .56, .18, .85, 0)
        for i, x in enumerate(xs):
            h = H1[i]; m.archrun(dict(h, w=h['w'] + .02), ARCH, 0, tint=st(1.04)); m.key(x, 8.95, .05)
            for q in (-1, 1): m.run([(x + q * 1.05 - .14, 0), (x + q * 1.05 - .14, .06), (x + q * 1.05 + .14, .06), (x + q * 1.05 + .14, 0)], IMP, y=7.38, tint=t, caps=False)
            m.run([(x - .95, 0), (x - .95, .05), (x + .95, .05), (x + .95, 0)], IMP, y=4.9, tint=t, caps=False)
            if m.q and m.coarse == 1: m.panel(x - .95, x + .95, 3.85, 4.75, .02, .05); [m.lathe([(.26, 0), (.26, .05), (.2, .07), (.17, .03), (0, .03)], 0, 0, 0, 12) if 0 else m.sweep([(x + q + .2 * math.cos(u), 4.3 + .2 * math.sin(u), .0) for u in np.linspace(0, math.tau, 13)], .04, 4, 'limestone', t) for q in (-.5, 0, .5)]
    m.run(m.line(x0, x1, 0, P, .18), STRING, y=9.36, tint=st(1.03), caps=False)
    for p in P:
        if x0 - .1 < p < x1 + .1: m.box(p - .4, p + .4, 10.45, 10.95, 0, .24, tint=t, skip='bd'); m.pil(p, 0, 10.95, 17.42, .58, .18, .86, 0)
    for i, x in enumerate(xs):
        if first == 'flat':
            m.frame(H2[2 * i], .2, .08, 0, tint=st(1.04)); m.run([(x - 1.12, 0), (x - 1.12, .06), (x + 1.12, .06), (x + 1.12, 0)], HOOD, y=15.08, tint=t, caps=False); m.key(x, 15.0, .04, .5); m.frame(H2[2 * i + 1], .15, .06, 0, tint=st(1.03), sill=True)
        else: m.archrun(H2[i], ARCH, 0, tint=st(1.04), legs=0); m.key(x, 16.4, .05, .5); m.balusters(x - .95, x + .95, 10.55, .02, .4, .24)
        if m.coarse == 1 or first != 'arch': m.put('relief', x, 17.9, .03, (.95, .8, .8))
    m.run(m.line(x0, x1, 0, P, .2, .9), [(o, h) for o, h in CORN], y=17.36, tint=st(1.03), caps=False)
    if stats:
        for p in P:
            if x0 + .3 < p < x1 - .3: m.box(p - .48, p + .48, 18.8, 19.42, -.55, .42, tint=t, skip='bd'); m.put('city' if stats == 'city' else m.who(['city', 'ancient', 'scholar', 'city', 'orator']), p, 19.5, .0, .98, turn=m.rs.uniform(-.3, .3))
    m.box(x0, x1, 18.85, 19.2, -.6, -.35, tint=t, skip='bd')
    if dorm:
        for i, x in enumerate(xs): m.dormer(x, 19.15, -.55, i % 2 == 1)
def pavilion(m, F, W, kind='one', mid='arch', door=False, x0=None):
    """one face of a corner pavilion, W wide, its middle at x = 0 of F: a niche between two columns at each corner on three floors"""
    m.F = F; c = W / 2 - 2.05; z = .32; t = st(); hw = W / 2; inner = c - 1.45; nc = [c - 1, c + 1]; C = [-c - 1, -c + 1, c - 1, c + 1]
    if kind == 'one': B, w = [0], 1.95; ip = [-2.0, 2.0]
    else: g = 2 * inner / 3; B, w = [-g, 0, g], 1.75; ip = [-g * 1.5 + .1, -g / 2, g / 2, g * 1.5 - .1]
    LV = [(3.6, 9.36, 5.15, 8.5, Y1), (10.95, 17.42, 10.95, 16.05, Y2), (19.35, 24.4, 19.75, 23.6, Y3)]
    HB, HO = [], [[], [], []]
    for x in B:
        for q in (-.5, .5):
            if not door: h = dict(x=x + q, w=.78, y0=1.1, y1=2.85, d=.3); HB.append(h); m.timber(h, -.28, 1, False)
        for l, (a, b, p, q, _) in enumerate(LV):
            if l == 0 and door: h = dict(x=x, w=3.4, y0=0, y1=8.6, arch=True, d=.8, nosill=True); HO[0].append(h); m.gate(h, -.8); continue
            if l == 1 and mid == 'mezz': h = dict(x=x, w=1.8, y0=11.2, y1=14.5, d=.42); k = dict(x=x, w=1.4, y0=15.92, y1=17.1, d=.35); HO[1] += [h, k]; m.timber(h, -.4, 1, blind=m.rs.choice([0, .4, .9])); m.timber(k, -.33, 1); continue
            h = dict(x=x, w=w + (.35 if l == 1 and kind == 'one' else 0), y0=p, y1=q, arch=True, d=.45); HO[l].append(h); m.timber(h, -.43, 2 if l == 1 else 1, blind=m.rs.choice([0, 0, .5, .8]))
    m.F = F
    # middle part of the wall, then the two corners standing forward
    m.wall(-inner, inner, 0, 3.15, .08, HB if not door else [dict(HO[0][0], y1=3.15, arch=False)], tint=st(.93)); m.wall(-inner, inner, 3.15, 9.4, 0, [dict(h, y0=3.15) if door else h for h in HO[0]], tint=t); m.wall(-inner, inner, 9.4, 18, 0, HO[1], tint=st(1.02), marksy=(Y1,)); m.wall(-inner, inner, 18, 25.2, 0, HO[2], tint=st(1.03), marksy=(Y2,))
    for s in (-1, 1):
        a, b = sorted((s * inner, s * hw)); x = s * c; m.wall(a, b, 0, 3.15, z + .12, [], tint=st(.92)); h = [m.niche(x, z, y0, y1, .95, .5, name=m.who(), k=.9 if l else .84) for l, (y0, y1) in enumerate(((5.35, 7.95), (12.0, 15.1), (20.0, 23.0)))]
        m.wall(a, b, 3.15, 9.4, z, h[:1], tint=t); m.wall(a, b, 9.4, 18, z, h[1:2], tint=st(1.02), marksy=(Y1,)); m.wall(a, b, 18, 25.2, z, h[2:], tint=st(1.03), marksy=(Y2,)); e = s * inner; m.F = F
        m.quads('limestoneAshlar', [[(e, 0, 0), (e, 0, z), (e, 25.2, z), (e, 25.2, 0)] if s > 0 else [(e, 0, z), (e, 0, 0), (e, 25.2, 0), (e, 25.2, z)]], tint=t)
        for l, (a_, b_, *_r) in enumerate(LV):
            for q in (-1, 1): m.box(x + q - .42, x + q + .42, (.36, 10.45, 18.85)[l], (3.1, 10.95, 19.35)[l], z, z + .42, tint=st(.95), skip='bd'); m.col(x + q, z + .1, a_, b_, .3, .8, drum=l == 2) if l == 2 or door else m.pil(x + q, z, a_, b_, .62, .17, .8, 5); m.put('capital', x + q, a_ + 1.05, z + .1, (.56, .62, .56)) if l == 2 else None
            y = (8.35, 15.75, 23.55)[l]
            if m.q: m.put('cartouche' if l == 1 else 'relief', x, y, z, (.95, .95, .8) if l == 1 else (.42, .9, .7))
    m.quads('limestoneAshlar', [[(-hw, 0, 0), (-hw, 0, z), (-hw, 25.8, z), (-hw, 25.8, 0)], [(-hw, 0, z), (-hw, 0, z + .12), (-hw, 3.15, z + .12), (-hw, 3.15, z)], [(hw, 0, z + .12), (hw, 0, z), (hw, 3.15, z), (hw, 3.15, z + .12)], [(hw, 0, z), (hw, 0, 0), (hw, 25.8, 0), (hw, 25.8, z)]], tint=t)
    for l, (a_, b_, *_r) in enumerate(LV):
        for x in ip: m.box(x - .36, x + .36, (.36, 10.45, 18.85)[l], (3.1, 10.95, 19.35)[l], 0, .22, tint=st(.95), skip='bd') if abs(x) < inner else None; (m.col(x, .08, a_, b_, .27, .78) if l == 1 and kind == 'one' and not door else m.pil(x, 0, a_, b_, .5, .15, .78, 5 if l else 0)) if abs(x) < inner else None
    BK = [(s * c, .42, 3.0) for s in (-1, 1)]
    def ent(prof, y, z0, wd=.0, tint=None): m.run([(-hw, -.6), (-hw, z + z0)] + [(-inner - .0, z + z0), (-inner, z0 * .5), (inner, z0 * .5), (inner, z + z0)] + [(hw, z + z0), (hw, -.6)], prof, y=y, tint=tint or st(1.03), caps=False)
    for s in (-1, 1):
        a, b = sorted((s * inner, s * hw))
        for y0, y1 in ((9.36, 10.5), (17.36, 18.93), (24.36, 24.86), (25.28, 25.8)): m.lid(a, b, z, z + .28, y0, y1); m.lid(-inner, inner, 0, .14, y0, y1) if s > 0 else None
    if door:
        for q in (-1, 1):
            for pr, y, z0 in ((BASE, 0, .12), (CAPB, 3.08, .28)): L = [(-hw, -.6), (-hw, z + z0), (-inner, z + z0), (-inner, z0 * .5), (-1.9, z0 * .5), (-1.9, -.1)]; m.run(L if q < 0 else [(-x, v) for x, v in L[::-1]], pr, y=y, tint=st(1.03), caps=False)
    else: ent(BASE, 0, .12); ent(CAPB, 3.08, .28)
    ent(STRING, 9.36, .28); ent(CORN, 17.36, .28); ent(TOP, 24.36, .28)
    if m.q:
        for a, b, q in ((-hw, -inner, z), (-inner, inner, 0), (inner, hw, z)): m.brackets(a + .1, b - .1, 24.84, q + .24, (.4, .46, .6), .62)
    ent([(0, 0), (0, .5)], 24.84, .2, tint=st(.85)); ent(CROWN, 25.28, .22); ent([(0, 0), (0, .62), (.06, .66), (.06, .78), (-.3, .8)], 25.75, .02)
    for l, H_ in enumerate(HO):
        for h in H_:
            if h.get('arch'): m.archrun(h, ARCH if h['w'] < 2.5 else [(a * 1.7, b * 1.6) for a, b in ARCH], 0, tint=st(1.04)); m.key(h['x'], h['y1'] + .4, .05, .5)
            else: m.frame(h, .18, .07, 0, tint=st(1.03)); 
            if h.get('arch') and h['w'] < 2.5:
                for q in (-1, 1): X = h['x'] + q * (h['w'] / 2 + .16); m.run([(X - .15, 0), (X - .15, .06), (X + .15, .06), (X + .15, 0)], IMP, y=h['y1'] - h['w'] / 2 - .22, tint=t, caps=False)
    if mid == 'mezz': [m.run([(x - 1.15, 0), (x - 1.15, .06), (x + 1.15, .06), (x + 1.15, 0)], HOOD, y=15.08, tint=t, caps=False) for x in B]
    if kind == 'one': m.run([(-1.75, .05), (-1.75, .62), (1.75, .62), (1.75, .05)], [(0, 0), (.1, .06), (.16, .22), (.16, .3), (0, .32)], y=18.68, tint=t, caps=False); m.box(-1.75, 1.75, 18.6, 18.98, .05, .62, tint=t, skip='b'); m.balusters(-1.6, 1.6, 18.98, .5, .5, .26); [m.box(q - .16, q + .16, 18.98, 19.8, .34, .68, tint=t, skip='d') for q in (-1.6, 1.6)]
    for x in B:
        if not door: m.run([(x - 1.2, 0), (x - 1.2, .05), (x + 1.2, .05), (x + 1.2, 0)], IMP, y=4.9, tint=t, caps=False)
        for y in (17.9, 23.95): m.put('relief', x, y, .04, (.9 if kind == 'one' else .75, .8, .8))
def pavroof(m, u, v, W, D, su, back=False, door=False):
    """steep hipped roof of a corner pavilion: slate, lead, pierced crest with urns, stone dormers, two stacks. (u, v) the middle; su: the side that looks out"""
    a, b, c, d = u - W / 2 + .35, u + W / 2 - .35, v - D / 2 + .35, v + D / 2 - .35; T = (u - 2.75, u + 2.75, v - D / 2 + 4.9, v + D / 2 - 4.9) if not door else (u - 1.75, u + 1.75, v - 1.5, v + 1.5); y0, y1 = 26.4, 34.8 if door else 36.2; m.roof((a, b, c, d), T, y0, y1, lead=.75); q = [(T[0], T[3]), (T[1], T[3]), (T[1], T[2]), (T[0], T[2])]
    m.F = Frame(); Y = y1 + .72
    for i, p in enumerate(q):
        n = q[(i + 1) % 4]; m.crest((p[0], Y, p[1]), (n[0], Y, n[1]), 1.5, .9); m.box(p[0] - .16, p[0] + .16, Y, Y + 1.6, p[1] - .16, p[1] + .16, 'iron', IRON, skip='d'); m.put('urnlead', p[0], Y + 1.6, p[1], 1.35)
    for n, off, w in (((0, 1), D / 2, W), ((0, -1), D / 2, W), ((1, 0), W / 2, D), ((-1, 0), W / 2, D)):
        F = Frame(u + n[0] * off, v + n[1] * off, n); m.F = F
        inner = n[0] == -su or n[1] == (1 if back else -1) or (door and n[1] != -1)
        if not inner: lucarne(m, F, 0, 26.35, -.5)
        if m.q and not inner:
            for s in (-1, 1):
                m.put('cartouche', s * (w / 2 - 1.95), 26.4, -.18, (2.3, 1.75, 1.6))
                if w > 15: h = Frame(); m.F = F; bull(m, s * 3.0, 31.4, -2.55); m.F = F
    if door: [m.chimney(u + q * (W / 2 - 1.0) - .7, u + q * (W / 2 - 1.0) + .7, v - .6, v + 2.2, 26, 32.6, 36.6, 'v') for q in (-1, 1)]; return
    m.chimney(u - su * (W / 2 - 1.0) - .75, u - su * (W / 2 - 1.0) + .75, v - 1.2, v + 2.0, 26, 34.6, 39.2, 'v'); m.chimney(u - 1.6, u + 1.6, v - D / 2 + .7, v - D / 2 + 2.1, 26, 34.6, 39.0, 'u') if not back else m.chimney(u - 1.6, u + 1.6, v + D / 2 - 2.1, v + D / 2 - .7, 26, 34.6, 39.0, 'u')
def bull(m, x, y, z):
    """round roof light in lead"""
    m.sweep([(x + .42 * math.cos(u), y + .5 * math.sin(u), z + .1 - .5 * math.sin(u) * .45) for u in np.linspace(0, math.tau, 13)], .13, 6, 'zinc', LEAD); m.quads('paintedWood', [[(x - .4, y - .45, z + .3), (x + .4, y - .45, z + .3), (x + .4, y + .45, z - .1), (x - .4, y + .45, z - .1)]], tint=DARK)
def lucarne(m, F, x, y, z, k=1.):
    """the tall stone dormer of the pavilions: arched window between columns, entablature, attic with a pediment"""
    m.F = F; t = st(1.03); h = dict(x=x, w=1.62, y0=y + .85, y1=y + 4.3, arch=True, d=.35); m.wall(x - 1.6, x + 1.6, y, y + 5.0, z, [h], 'limestone', t, step=2.5); m.timber(h, z - .33, 2); m.archrun(h, ARCH, z, tint=t); m.key(x, y + 4.75, z + .04, .45); m.box(x - 1.6, x + 1.6, y, y + 5.0, z - 3.2, z, 'limestone', st(.96), skip='bfud')
    for q in (-1.33, 1.33): m.box(x + q - .3, x + q + .3, y, y + .85, z, z + .36, tint=t, skip='bd'); m.col(x + q, z + .12, y + .85, y + 5.0, .2, .55, drum=True); m.put('urn', x + q * 1.62, y, z + .15, .85)
    m.run([(x - 1.62, z - 2.4), (x - 1.62, z + .34), (x + 1.62, z + .34), (x + 1.62, z - 2.4)], [(0, 0), (.05, .04), (.05, .34), (.02, .36), (.02, .56), (.1, .62), (.3, .66), (.3, .78), (.38, .9), (0, .96)], y=y + 5.0, tint=t, caps=False); m.box(x - 1.6, x + 1.6, y + 4.98, y + 5.9, z - 2.4, z + .32, tint=t, skip='bu'); Y = y + 5.94; m.quads('zinc', [[(x - 1.7, Y, z + .3), (x + 1.7, Y, z + .3), (x + 1.7, Y + .2, z - 3.2), (x - 1.7, Y + .2, z - 3.2)]], tint=LEAD)
    m.box(x - .85, x + .85, Y, Y + .85, z - .5, z + .1, tint=t, skip='bd'); m.run([(x - .95, z - .5), (x - .95, z + .12), (x + .95, z + .12), (x + .95, z - .5)], [(0, 0), (.12, .07), (.12, .16), (0, .18)], y=Y + .82, tint=t, caps=False)
    m.quads('limestone', [[(x - 1.05, Y + .98, z + .2), (x + 1.05, Y + .98, z + .2), (x, Y + 1.72, z + .2), (x, Y + 1.72, z + .2)], [(x - 1.1, Y + .98, z + .22), (x, Y + 1.8, z + .22), (x, Y + 1.8, z - .6), (x - 1.1, Y + .98, z - .6)], [(x, Y + 1.8, z + .22), (x + 1.1, Y + .98, z + .22), (x + 1.1, Y + .98, z - .6), (x, Y + 1.8, z - .6)]], tint=t); m.put('relief', x, Y + .08, z + .1, (.72, 1.35, 1)); m.put('relief', x, Y + 1.03, z + .2, (.38, .8, .7))
    if m.q: [m.put('garland', x + q, Y + .05, z + .02, (1.1, .5, 1)) for q in (-1.12, 1.12)]
def gate(m, h, z):
    """great arched carriage door: iron grille above, oak leaves standing half open below, dark passage behind"""
    x, w, y0, y1 = h['x'], h['w'], h['y0'], h['y1']; sp = m.arc(h)[0][1]; a, b = x - w / 2, x + w / 2; m.quads('paintedWood', [[(a, y0, z - 2.6), (b, y0, z - 2.6), (b, y1, z - 2.6), (a, y1, z - 2.6)]], tint=DARK); m.quads('limestone', [[(a, y0, z), (a, y0, z - 2.6), (a, sp, z - 2.6), (a, sp, z)], [(b, y0, z), (b, y0, z - 2.6), (b, sp, z - 2.6), (b, sp, z)][::-1]], tint=st(.35)); A = m.arc(h); m.quads('limestone', [[(p[0], p[1], z), (p[0], p[1], z - 2.6), (q[0], q[1], z - 2.6), (q[0], q[1], z)] for p, q in zip(A, A[1:])], tint=st(.3))
    if not m.q: return
    I = lambda p, r=.03, n=4: m.sweep(p, r, n, tint=DARK); 
    for i in range(1, 14): X = a + w * i / 14; top = sp + math.sqrt(max(0, (w / 2) ** 2 - (X - x) ** 2)); I([(X, y0 + .1, z), (X, top, z)], .022, 4); 
    for y in (y0 + .15, y0 + 1.3, sp - .35, sp + .05): m.box(a, b, y, y + .09, z - .03, z + .03, 'iron', DARK, skip='')
    m.box(a, b, y0 + .2, y0 + 1.3, z - .02, z + .015, 'iron', DARK, skip='')
    for r in (.62, .34): I([(x - r * w / 2 * math.cos(u), sp + .1 + r * w / 2 * math.sin(u), z + .03) for u in np.linspace(0, math.pi, 13)], .035)
    for u in np.linspace(.25, math.pi - .25, 7): I([(x - .34 * w / 2 * math.cos(u), sp + .1 + .34 * w / 2 * math.sin(u), z + .03), (x - .97 * w / 2 * math.cos(u), sp + .97 * w / 2 * math.sin(u), z + .03)], .03)
    for i in range(6): X = a + w * (i + .5) / 6; I([(X + .2 * math.cos(u), sp - .75 + .28 * math.sin(u), z + .02) for u in np.linspace(0, math.tau, 9)], .025)
H.gate = gate

def middle(m):
    """the old front, rebuilt: seven bays between two high pavilions with a corner turret each"""
    F = Frame(0, -1); m.F = F; t = st(); B = [4.3 * i for i in range(-3, 4)]; C = [s * c for s in (-1, 1) for c in (2.15, 6.45, 10.75, 15.05, 16.55)]; PC = [s * c for s in (-1, 1) for c in (25.55, 27.05)]; H0, H1 = [], []
    # seven bays
    for x in B:
        if x == 0: h = dict(x=0, w=2.9, y0=1.3, y1=8.65, arch=True, d=1.0); H0.append(h); middoor(m)
        else: H0.append(dict(x=x, w=2.7, y0=3.05, y1=8.6, arch=True, d=.38))
        w = dict(x=x, w=2.0, y0=11.0, y1=16.85, d=.45); H1.append(w); m.cross(w, -.45, (.47, .74))
    m.wall(-17.2, 17.2, 0, 3.05, 0, [dict(H0[3], y1=3.05, arch=False)], tint=st(.94)); m.wall(-17.2, 17.2, 3.05, 9.4, 0, [dict(h, y0=max(3.05, h['y0'])) for h in H0], tint=t); m.wall(-17.2, 17.2, 9.4, 18, 0, H1, tint=st(1.02), marksy=(Y1,))
    for h in H0:
        m.archrun(h, ARCH, 0, tint=st(1.04))
        for q in (-1, 1): X = h['x'] + q * (h['w'] / 2 + .14); m.run([(X - .14, 0), (X - .14, .08), (X + .14, .08), (X + .14, 0)], IMP, y=h['y1'] - h['w'] / 2 - .2, tint=t, caps=False)
        if h['x']:
            x = h['x']; w = dict(x=x, w=1.75, y0=3.7, y1=7.15, d=.35); m.wall(x - 1.35, x + 1.35, 3.05, 8.6, -.38, [w], 'limestone', st(1.0), step=2); m.cross(w, -.73, (.62,)); m.frame(w, .17, .06, -.38, tint=st(1.03)); m.panel(x - 1.1, x + 1.1, 1.0, 2.6, .0, .05, tint=st(.95))
    for h in H1: m.frame(h, .16, .06, 0, tint=st(1.03))
    for i in range(8): m.box(-1.45 - .0 * i, 1.45, 0, 1.3 - .1625 * i, -.02 + .3 * i, .3 + .3 * i, tint=st(.95), skip='bd')
    # two bays of each pavilion
    for s in (-1, 1):
        x = s * 21.1; g = dict(x=x, w=6.1, y0=0, y1=8.55, arch=True, d=1.5, nosill=True); a, b = sorted((s * 17.2, s * 28.4)); O = []
        for q in (-2.15, 2.15): w = dict(x=x + q, w=1.75, y0=11.0, y1=14.55, d=.42); O.append(w); m.cross(w, -.42, (.62,)); m.frame(w, .16, .06, 0, tint=st(1.03))
        m.wall(a, b, 0, 9.4, -.4, [g], tint=t, marksy=(3.05,)); m.F = Frame(0, -2.9); i = dict(x=x, w=4.5, y0=0, y1=7.55, arch=True, d=.5, nosill=True); m.wall(x - 3.05, x + 3.05, 0, 8.55, 0, [i], 'limestone', st(.96), step=2); m.archrun(i, ARCH, 0, tint=t); m.gate(i, -.5); m.F = F
        m.archrun(g, [(a_ * 2.1, b_ * 1.7) for a_, b_ in ARCH], -.4, tint=st(1.04)); m.wall(a, b, 9.4, 18, 0, O, tint=st(1.02), marksy=(Y1,)); m.box(a, b, 9.2, 9.4, -.4, 0, tint=t, skip='bu'); m.put('cartouche', x, 8.55, -.3, (1.5, 1.1, 1.5))
        for q in (-2.15, 2.15):         # round lights in shells over the windows
            y = 15.95; m.archrun(dict(x=x + q, w=1.72, y1=y + .72, arch=True), [(0, 0), (.02, .09), (.16, .1), (.24, .05), (.24, 0)], 0, tint=st(1.03), legs=.83); m.sweep([(x + q + .42 * math.cos(u), y + .1 + .42 * math.sin(u), .02) for u in np.linspace(0, math.tau, 17)], .08, 6, 'limestone', st(1.03)); m.add('paintedWood', [(x + q, y + .1, .012)] + [(x + q + .4 * math.cos(u), y + .1 + .4 * math.sin(u), .012) for u in np.linspace(0, math.tau, 13)[:-1]], [(0, 0, 1)] * 13, np.zeros((13, 2)), [(0, i_ + 1, (i_ + 1) % 12 + 1) for i_ in range(12)], DARK); m.run([(x + q - 1, 0), (x + q - 1, .04), (x + q + 1, .04), (x + q + 1, 0)], IMP, y=14.85, tint=t, caps=False)
    # columns below, statues above
    for x in C + PC:
        m.box(x - .46, x + .46, .36, 3.0, -.4 if abs(x) > 17 else 0, .84, tint=st(.95), skip='bd'); m.col(x, .42, 3.0, 9.36, .34, .72)
    for x in C + PC + [-21.1, 21.1]:
        m.box(x - .3, x + .3, 10.45, 11.2, 0, .5, tint=t, skip='bd'); m.put('console', x, 11.05, .0, (1.0, 1.55, 1.15)); m.put(m.who(), x, 12.66, .3, .98, turn=m.rs.uniform(-.35, .35)); m.box(x - .52, x - .4, 12.6, 15.55, 0, .12, tint=t, skip='bdu'); m.box(x + .4, x + .52, 12.6, 15.55, 0, .12, tint=t, skip='bdu'); h = dict(x=x, w=.9, y1=16.0, arch=True); m.archrun(h, [(0, 0), (0, .55), (.06, .62), (.14, .62), (.14, 0)], 0, tint=st(1.03))
    for a, b in [(c - .56, c + .56) for c in (-21.1, -10.75, -6.45, -2.15, 2.15, 6.45, 10.75, 21.1)] + [q for s in (-1, 1) for q in (tuple(sorted((s * 14.49, s * 17.11))), tuple(sorted((s * 24.99, s * 27.61))))]: m.run([(a, 0), (a, .2), (b, .2), (b, 0)], [(0, 0), (.06, .05), (.4, .12), (.4, .22), (.46, .3), (0, .34)], y=16.1, tint=t, caps=False)
    m.quads('limestoneAshlar', [[(-17.2, 0, -.4), (-17.2, 0, 0), (-17.2, 9.4, 0), (-17.2, 9.4, -.4)], [(17.2, 0, 0), (17.2, 0, -.4), (17.2, 9.4, -.4), (17.2, 9.4, 0)]], tint=t)
    GAPS = ((-28.4, -24.15), (-18.05, -1.45), (1.45, 18.05), (24.15, 28.4))      # the foot and the ledge stop at the gates and the door
    for a, b in GAPS: m.run([(a, 0), (b, 0)], BASE, y=0, tint=st(.92))
    BR = [(x, .8, 1.0) for x in C + PC]
    def br(l, extra=0): return m.line(-28.4, 28.4, 0, l)
    L = [(s * (x), .82, w) for s in (-1, 1) for x, w in ((2.15, 1.0), (6.45, 1.0), (10.75, 1.0), (15.8, 2.5), (26.3, 2.5))]; m.run(br(L), STRING, y=9.36, tint=st(1.03), caps=False); [m.run(m.line(a, b, 0, [(b_, .9, w) for b_, _, w in L if a < b_ < b]), [(0, 0), (.07, .05), (.07, .16), (0, .2)], y=2.86, tint=t) for a, b in GAPS]
    for b_, d_, w in L: m.lid(b_ - w / 2, b_ + w / 2, 0, d_, 9.36, 10.5); m.lid(b_ - w / 2, b_ + w / 2, 0, .9, 2.86, 3.05)
    m.run(br([]), [(o * 1.35, h * .98) for o, h in CORN], y=17.36, tint=st(1.03), caps=False); n = 96
    if m.q: [m.box(-28.3 + 56.6 * (i + .5) / n - .13, -28.3 + 56.6 * (i + .5) / n + .13, 18.33, 18.5, .1, .44, tint=t, skip='bu') for i in range(n)]
    # balustrade and clock
    m.box(-16.8, 16.8, 18.85, 19.25, -.35, .25, tint=t, skip='bd'); [m.pierced(a, b, 19.25, .0) for a, b in ((-16.6, -4.7), (4.7, 16.6))]
    clock(m, F)
    for s in (-1, 1): midormer(m, F, s * 8.6, 19.2, -.9)
    # high pavilions over the outer bays
    for s in (-1, 1): highpav(m, s)
def middoor(m):
    """two oak leaves with raised panels in a moulded stone frame, a carved half round over them"""
    O, z = (.12, .092, .07), -1.0; m.quads('paintedWood', [[(-1.45, 1.3, z), (1.45, 1.3, z), (1.45, 6.6, z), (-1.45, 6.6, z)]], tint=O); m.quads('limestone', [[(-1.45, 6.6, z + .1), (1.45, 6.6, z + .1), (1.45, 8.65, z + .1), (-1.45, 8.65, z + .1)]], tint=st(.95)); m.run([(-1.45, z + .1), (1.45, z + .1)], HOOD, y=6.45, tint=st(1.03)); m.put('cartouche', 0, 6.95, z + .1, (1.7, 1.45, 1.3))
    m.box(-.05, .05, 1.3, 6.45, z, z + .1, 'paintedWood', O, skip='bdu')
    for s in (-1, 1):
        for y0, y1 in ((1.62, 2.75), (3.0, 4.75), (5.0, 6.15)): h = dict(x=s * .72, w=.86, y0=y0, y1=y1); m.frame(h, .1, .07, z, 'paintedWood', O, sill=True); m.box(s * .72 - .28, s * .72 + .28, y0 + .15, y1 - .15, z, z + .05, 'paintedWood', (.15, .115, .088), skip='b')
        m.lathe([(.05, 0), (.06, .03), (.03, .06)], s * .2, z + .1, 3.0, 8, 'bronze', (.8, .7, .4)); m.box(s * 1.38 - .07, s * 1.38 + .07, 1.3, 6.45, z, z + .22, 'limestone', st(1.0), skip='bd')
def midormer(m, F, x, y, z):
    m.F = F; t = st(1.03); h = dict(x=x, w=1.5, y0=y + .9, y1=y + 5.0, arch=True, d=.35); m.wall(x - 1.3, x + 1.3, y, y + 6.1, z, [h], 'limestone', t, step=2); m.cross(h, z - .35, (.4, .72)); m.archrun(h, ARCH, z, tint=t); m.box(x - 1.3, x + 1.3, y, y + 6.4, z - 3.2, z, 'limestone', st(.95), skip='bfud')
    for q in (-1.1, 1.1): m.pil(x + q, z, y + .5, y + 6.1, .28, .08, .4, 0, t)
    m.put('relief', x, y + 5.3, z + .04, (1.0, 1.3, .9)); m.run([(x - 1.3, z - 2.6), (x - 1.3, z + .1), (x + 1.3, z + .1), (x + 1.3, z - 2.6)], [(0, 0), (.06, .05), (.2, .12), (.2, .22), (.26, .3), (0, .34)], y=y + 6.1, tint=t, caps=False); m.box(x - 1.2, x + 1.2, y + 6.4, y + 7.1, z - 2.8, z, tint=t, skip='bd'); m.run([(x - 1.2, z - 2.6), (x - 1.2, z), (x + 1.2, z), (x + 1.2, z - 2.6)], [(0, 0), (.14, .06), (.14, .14), (0, .16)], y=y + 7.08, tint=t, caps=False); m.quads('zinc', [[(x - 1.3, y + 7.22, z), (x + 1.3, y + 7.22, z), (x + 1.3, y + 7.4, z - 3), (x - 1.3, y + 7.4, z - 3)]], tint=LEAD); m.put('cartouche', x, y + 7.2, z - .15, (1.7, .95, 1))
def clock(m, F):
    m.F = F; t = st(1.03); m.box(-5.0, 5.0, 18.85, 19.3, -.4, .3, tint=t, skip='bd'); m.box(-2.2, 2.2, 19.3, 20.3, -.4, .32, tint=t, skip='bd')
    m.box(-2.6, 2.6, 20.3, 28.0, -3.6, -.1, tint=t, skip='bdu'); y = 22.65; m.box(-1.45, 1.45, 20.3, 24.2, -.1, .12, tint=t, skip='bd')
    m.F = Frame(0, -1 + .12); A = np.linspace(0, math.tau, 25 if m.q else 13); r0, r1 = .92, 1.14
    pr = [(r1 + .1, 0), (r1 + .1, .12), (r1, .22), (r0 + .04, .22), (r0, .1), (r0, .06)]
    for (a, za), (b, zb) in zip(pr, pr[1:]): m.quads('limestone', [[(a * math.cos(u), y + a * math.sin(u), za), (a * math.cos(w), y + a * math.sin(w), za), (b * math.cos(w), y + b * math.sin(w), zb), (b * math.cos(u), y + b * math.sin(u), zb)] for u, w in zip(A, A[1:])], tint=t)
    k = len(A) - 1; m.add('enamel', [(0, y, .07)] + [(r0 * math.cos(u), y + r0 * math.sin(u), .07) for u in A[:-1]], [(0, 0, 1)] * (k + 1), [(.5, .5)] + [(.5 + .5 * math.cos(u), .5 + .5 * math.sin(u)) for u in A[:-1]], [(0, i + 1, (i + 1) % k + 1) for i in range(k)], (.8, .79, .74))
    if m.q:         # the figures of the dial; the hands are a part of their own (two places: hour, minute), turned by the game
        bar = lambda u, a, b, w, z=.085: m.quads('iron', [[(math.sin(u) * a - math.cos(u) * w, y + math.cos(u) * a + math.sin(u) * w, z), (math.sin(u) * a + math.cos(u) * w, y + math.cos(u) * a - math.sin(u) * w, z), (math.sin(u) * b + math.cos(u) * w, y + math.cos(u) * b - math.sin(u) * w, z), (math.sin(u) * b - math.cos(u) * w, y + math.cos(u) * b + math.sin(u) * w, z)]], tint=DARK)
        [bar(math.tau * i / 12 + d, .64, .82, .016) for i in range(12) for d in (-.07, 0, .07)]; m.put('hand', 0, y, .1, (1, .62, 1), tilt=-math.radians(405)); m.put('hand', 0, y, .12, (.75, .95, 1), tilt=-math.radians(180)); [bar(math.tau * i / 60, .85, .89, .008) for i in range(60)]
    m.F = F
    for q in (-2.25, 2.25): m.col(q, .12, 24.35, 27.9, .23, .55, drum=True); m.box(q - .36, q + .36, 20.3, 24.35, -.1, .42, tint=t, skip='bd')
    m.run([(-2.65, -3), (-2.65, .3), (2.65, .3), (2.65, -3)], IMP, y=24.1, tint=t, caps=False); m.panel(-1.75, 1.75, 24.55, 27.75, -.09, .22, .1, tint=st(.95)); m.put('orator', 0, 24.7, .02, (1.15, 1.06, .6)); m.put('city', -.8, 24.7, -.02, (.75, .82, .5), turn=.5); m.put('ancient', .8, 24.7, -.02, (.75, .82, .5), turn=-.5); [m.put('garland', q, 24.7, -.12, (1.1, 1.8, 1.2)) for q in (-1.4, 1.4)]
    m.lid(-2.7, 2.7, -.15, .36, 27.9); m.run([(-2.7, -3), (-2.7, .36), (2.7, .36), (2.7, -3)], [(0, 0), (.05, 0), (.05, .3), (.02, .32), (.02, .6), (.12, .66), (.34, .7), (.34, .84), (.42, .96), (0, 1.0)], y=27.9, tint=t, caps=False); Y = 28.88
    m.quads('limestone', [[(-2.9, Y, .3), (2.9, Y, .3), (0, Y + 1.5, .3), (0, Y + 1.5, .3)], [(-3.1, Y, .62), (0, Y + 1.66, .62), (0, Y + 1.66, -1.2), (-3.1, Y, -1.2)], [(0, Y + 1.66, .62), (3.1, Y, .62), (3.1, Y, -1.2), (0, Y + 1.66, -1.2)], [(-3.1, Y, .62), (-2.6, Y, .62), (0, Y + 1.4, .62), (0, Y + 1.66, .62)], [(2.6, Y, .62), (3.1, Y, .62), (0, Y + 1.66, .62), (0, Y + 1.4, .62)]], tint=t); m.put('relief', 0, Y + .15, .3, (1.0, 1.7, 1.2))
    m.put('reclining', -1.45, Y + .75, -.1, (.72, .95, .9), tilt=0); m.put('reclining', 1.45, Y + .75, -.1, (-.72, .95, .9)); m.put('cartouche', 0, Y + 1.2, -.05, (1.7, 1.7, 1.6))
    s = 1; 
    ys = lambda u: 19.35 + 2.0 * math.sqrt(max(0, 1 - ((u - 1.4) / 3.5) ** 2)); U_ = np.linspace(1.4, 4.9, 9 if m.q else 4)      # the falling curves on which two women lie
    for g in (-1, 1):
        for a, b in zip(U_, U_[1:]):
            A_, B_ = sorted((g * a, g * b)); ya, yb = ys(abs(A_)), ys(abs(B_)); m.quads('limestone', [[(A_, 19.0, .34), (B_, 19.0, .34), (B_, yb, .34), (A_, ya, .34)], [(A_, ya, .34), (B_, yb, .34), (B_, yb, -.45), (A_, ya, -.45)], [(A_, ya - .22, .44), (B_, yb - .22, .44), (B_, yb, .44), (A_, ya, .44)], [(A_, ya, .44), (B_, yb, .44), (B_, yb, .34), (A_, ya, .34)], [(A_, ya - .22, .34), (B_, yb - .22, .34), (B_, yb - .22, .44), (A_, ya - .22, .44)]], tint=t)
        m.put('reclining', g * 3.05, 21.12, .12, (g * 1.0, 1.05, 1.15), tilt=-g * .5)
    m.put('city', -1.75, 20.45, .62, .85, turn=-.4); m.put('ancient', 1.75, 20.45, .62, .85, turn=.4)
    m.quads('zinc', [[(-2.9, Y, .0), (0, Y + 1.6, .0), (0, Y + 1.6, -7), (-2.9, Y, -5.6)], [(0, Y + 1.6, 0), (2.9, Y, 0), (2.9, Y, -5.6), (0, Y + 1.6, -7)]], tint=LEAD)
    m.box(-2.57, 2.57, 20, 28.9, -5.6, -3.0, 'limestone', st(.95), skip='bfud')
def highpav(m, s):
    """upper floor, roof, stacks and turret of a high pavilion; s = 1 on the river side"""
    F = Frame(0, -.85); m.F = F; t = st(1.03); x = s * 21.1; a, b = sorted((s * 16.75, s * 28.4)); O = []
    for q in (-2.15, 2.15): h = dict(x=x + q, w=1.65, y0=20.6, y1=24.2, arch=True, d=.42); O.append(h); m.cross(h, -.42, (.36, .7)); m.archrun(h, ARCH, 0, tint=t); [m.run([(X - .14, 0), (X - .14, .06), (X + .14, .06), (X + .14, 0)], IMP, y=23.15, tint=t, caps=False) for X in (x + q - 1, x + q + 1)]
    m.F = F; O += [m.niche(x, 0, 20.95, 23.75, .95, .5, name=m.who(), k=.9), m.niche(s * 26.75, 0, 20.95, 23.75, .95, .5, name=m.who(), k=.9)]; m.wall(a, b, 18.85, 26.0, 0, O, tint=t)
    for q in (17.35, 24.95): m.pil(s * q, 0, 19.3, 25.6, .7, .12, .8, 0, t); m.put('garland', s * q, 20.7, .12, (1.5, 2.3, 1.3))
    m.box(a, b, 18.85, 19.25, 0, .3, tint=t, skip='bd'); m.run([(x - 3.3, 0), (x - 3.3, .1), (x + 3.3, .1), (x + 3.3, 0)], IMP, y=20.35, tint=t, caps=False); [m.put('relief', x + q, 24.85, .02, (.75, 1.1, .8)) for q in (-2.15, 2.15)]
    # walls round the pavilion
    v0, v1 = -20.6, -.85; ui, uo = s * 16.75, s * 31.0; G = Frame(ui, 0, (-s, 0)); m.F = G; f = lambda v: -v * (1 if s < 0 else -1) * -1
    pts = [(ui, -.85, v0, (-s, 0), 17.8), (uo, -2.3, v0, (s, 0), 0)]
    for u, va, vb, n, y0 in pts:
        G = Frame(u, 0, n); X = sorted((-n[0] * va, -n[0] * vb)); hs = []; vx = lambda v: -n[0] * v; m.F = G
        if u == uo:
            q = vx(-4.15); hs = [dict(x=q, w=1.5, y0=4.9, y1=8.4, arch=True, d=.4), dict(x=q, w=1.1, y0=11.0, y1=13.5, d=.35), dict(x=q, w=1.35, y0=20.6, y1=24.0, arch=True, d=.4)]; [m.timber(h, -h['d'], 2) for h in hs]; [m.archrun(hs[i], ARCH, 0, tint=t) for i in (0, 2)]; m.frame(hs[1], .15, .06, 0, tint=t); m.run([(q - .85, 0), (q - .85, .05), (q + .85, .05), (q + .85, 0)], HOOD, y=13.75, tint=t, caps=False)
            for pr, y in ((BASE, 0), (CAPB, 3.08), (STRING, 9.36), (CORN, 17.36)): m.run([(vx(-2.3), 0), (vx(-6.2), 0)] if n[0] > 0 else [(vx(-6.2), 0), (vx(-2.3), 0)], pr, y=y, tint=t, caps=False)
        else: h = dict(x=vx(-3.2), w=1.5, y0=20.6, y1=24.2, arch=True, d=.4); hs = [h]; m.cross(h, -.4, (.36, .7)); m.archrun(h, ARCH, 0, tint=t)
        m.wall(X[0], X[1], y0, 26, 0, hs, tint=st(1.0), step=1.6)
    G = Frame(0, v0, (0, -1)); m.F = G; m.wall(*sorted((-ui, -uo)), 0, 26, 0, [], tint=st(.95), step=4)
    # bracket cornice and parapet all round, the turret standing out
    A_ = [(s * 16.75, v0), (s * 16.75, -.85), (s * 28.05, -.85), (s * 28.05, .3), (s * 31.3, .3), (s * 31.3, -2.3), (s * 31.0, -2.3), (s * 31.0, v0)]; path = A_ if s > 0 else A_[::-1]; m.F = Frame()
    for pr, y, cc in (([(0, 0), (.06, .02), (.06, .26), (0, .3)], 25.35, t), ([(.02, 0), (.02, .7)], 25.65, st(.85)), (CROWN, 26.38, t), ([(-.1, 0), (-.1, .78), (-.04, .84), (-.04, .98), (-.5, 1.0)], 26.88, t)): m.run(path, pr, y=y, tint=cc, caps=False)
    for (p, q) in zip(path, path[1:]):
        p, q = np.array(p), np.array(q); L = np.linalg.norm(q - p); e = (q - p) / L
        if L > 1: m.F = Frame(p[0], p[1], (-e[1], e[0])); m.brackets(.05, L - .05, 25.85, .02, (.42, .52, .66), .66)
    for u in (17.0, 25.2, 28.3): m.F = Frame(0, -.85 if u < 28 else .3); gargoyle(m, s * u, 26.75, .7)
    # roof
    a, b = sorted((s * 17.1, s * 30.7)); c = s * 23.9; m.roof((a, b, v0 + .3, -1.2), (c - 2.45, c + 2.45, -11.1, -9.6), 27.8, 42.5, lead=.8); Y = 43.25; m.crest((c - 2.4, Y, -10.35), (c + 2.4, Y, -10.35), 1.05)
    for q in (-1, 1): m.F = Frame(); m.box(c + q * 2.4 - .2, c + q * 2.4 + .2, Y, Y + 1.35, -10.55, -10.15, 'zinc', LEAD, skip='d'); m.put('herald', c + q * 2.4, Y + 1.4, -10.35, .98, turn=.3 * q)
    midormer(m, Frame(0, -.85), s * 23.3, 26.9, -.45)
    for u, sd in ((18.2, -1), (30.2, 1)): m.chimney(s * u - .8, s * u + .8, -12.2, -6.0, 27.0, 38.0, 44.0, 'v')
    turret(m, s)
def gargoyle(m, x, y, z):
    if m.q: m.sweep([(x, y, z - .5), (x, y + .02, z + .35), (x, y - .02, z + .9), (x, y + .08, z + 1.45), (x, y + .02, z + 1.7)], [.17, .15, .12, .14, .05], 6, 'limestone', st(.95))
def turret(m, s):
    """square corner turret: narrow below, carried out on rows of corbels, its own little roof"""
    t = st(1.02); u0, u1, v0 = 28.05, 31.3, -2.3; W = u1 - u0; path = lambda o=0, z=.3: [(s * (u0 - o), -.9), (s * (u0 - o), z + o), (s * (u1 + o), z + o), (s * (u1 + o), v0 - o)] if s > 0 else [(s * (u1 + o), v0 - o), (s * (u1 + o), z + o), (s * (u0 - o), z + o), (s * (u0 - o), -.9)]
    L0, L1, zl = u0 + .55, u1 - .3, -.3; low = [(s * L0, -.9), (s * L0, zl), (s * L1, zl), (s * L1, v0)]; low = low if s > 0 else low[::-1]
    # the lower stage
    for F, xs, hs in ((Frame(0, zl), sorted((s * L0, s * L1)), s * (L0 + L1) / 2), (Frame(s * L1, 0, (s, 0)), sorted((-s * zl, -s * v0)), -s * (zl + v0) / 2)):
        m.F = F; h = dict(x=hs, w=.42, y0=4.95, y1=6.7, arch=True, d=.35); m.wall(*xs, 0, 7.4, 0, [h], 'limestoneAshlar', t, step=1.2); m.pane(h, -.33); m.archrun(h, [(0, 0), (0, .05), (.12, .05), (.12, 0)], 0, tint=t); y = 4.05
        if m.q: d = [(hs - .85, y), (hs, y + .42), (hs + .85, y), (hs, y - .42)]; m.sweep([(*p, .02) for p in d + d[:1]], .05, 4, 'limestone', t); m.sweep([(hs + .22 * math.cos(u), 1.75 + .36 * math.sin(u), .02) for u in np.linspace(0, math.tau, 13)], .07, 5, 'limestone', t); m.add('paintedWood', [(hs + .2 * math.cos(u), 1.75 + .34 * math.sin(u), .012) for u in np.linspace(0, math.tau, 11)[:-1]], [(0, 0, 1)] * 10, np.zeros((10, 2)), [(0, i, i + 1) for i in range(1, 9)], DARK)
    m.F = Frame(); a, b = sorted((s * 28.2, s * (L0 + .1))); m.box(a, b, 0, 10, -1.6, -.88, tint=t, skip='bdu')
    m.F = Frame(); m.run(low, BASE, y=0, tint=t, caps=False); m.run(low, CAPB, y=3.08, tint=t, caps=False); m.run(low, IMP, y=4.55, tint=t, caps=False)
    m.run(low, [(0, 0), (.06, .02), (.08, .3), (.16, .34), (.16, .62), (.26, .68), (.26, .8), (.28, 1.0), (.42, 1.06), (.42, 1.5), (.5, 1.55), (.58, 1.7), (.58, 1.95), (.0, 2.0)], y=7.05, tint=t, caps=False)
    for F, a, b in ((Frame(0, zl), *sorted((s * L0, s * L1))), (Frame(s * L1, 0, (s, 0)), *sorted((-s * zl, -s * v0)))): m.F = F; m.brackets(a, b, 7.35, .1, (.3, .34, .22), .3); m.brackets(a - .1, b + .1, 8.05, .22, (.3, .46, .3), .3)
    # upper stages
    for k, (F, xs, x) in enumerate(((Frame(0, .3), sorted((s * u0, s * u1)), s * (u0 + u1) / 2), (Frame(s * u1, 0, (s, 0)), sorted((-s * .3, -s * v0)), s * 1.0), (Frame(s * u0, 0, (-s, 0)), sorted((s * .3, s * -1.0)), None))):
        m.F = F; hs = []
        if x is not None:
            g = .0 if k == 0 else -.12; hs = [dict(x=x, w=1.5 + g * 2, y0=11.0, y1=14.6, d=.4), dict(x=x, w=1.0, y0=15.7, y1=16.7, d=.35), dict(x=x, w=1.3 + g, y0=20.6, y1=24.1, arch=True, d=.4)]; m.cross(hs[0], -.4, (.62,)); m.timber(hs[1], -.33, 0); m.cross(hs[2], -.4, (.36, .7), .12); m.frame(hs[0], .15, .06, 0, tint=t); m.frame(hs[1], .14, .06, 0, tint=t); m.archrun(hs[2], ARCH, 0, tint=t); m.run([(x - .95, 0), (x - .95, .05), (x + .95, .05), (x + .95, 0)], HOOD, y=16.95, tint=t, caps=False); m.run([(x - 1.0, 0), (x - 1.0, .06), (x + 1.0, .06), (x + 1.0, 0)], IMP, y=20.3, tint=t, caps=False); m.put('relief', x, 24.75, .02, (.55, 1.0, .8))
            for q in (xs[0] + .2, xs[1] - .2): m.box(q - .2, q + .2, 19.3, 25.3, 0, .06, tint=t, skip='bdu'); m.put('capital', q, 24.75, .0, (.42, .6, .3)) if m.q else None
        m.wall(*xs, 9.0, 26, 0, hs, tint=t)
    m.F = Frame(); m.run(path(), STRING, y=9.36, tint=t, caps=False); m.run(path(), HOOD, y=15.0, tint=t, caps=False); m.run(path(), CORN, y=17.36, tint=t, caps=False); m.run(path(), IMP, y=19.1, tint=t, caps=False)
    a, b = sorted((s * (u0 + .15), s * (u1 - .05))); c = (a + b) / 2; m.roof((a, b, -3.1, .1), (c - .38, c + .38, -1.85, -1.1), 27.8, 33.2, lead=.45); m.crest((c - .36, 33.6, -1.5), (c + .36, 33.6, -1.5), .95); m.F = Frame(); [m.sweep([(c + q, 33.6, -1.5), (c + q, 34.9, -1.5), (c + q, 35.6, -1.5)], [.06, .05, .01], 5, tint=IRON) for q in (-.4, .4)]

def tower(m):
    """bell tower astride the main ridge: stone box, leaded octagon open on eight sides, dome, lantern"""
    v = -10.0; T = LEAD; tz = (.36, .37, .385); m.F = Frame()
    for (w, y0, y1) in ((2.8, 28, 33.8),): 
        for n in ((0, 1), (1, 0), (0, -1), (-1, 0)): m.F = Frame(n[0] * w, v + n[1] * w, n); m.wall(-w, w, y0, y1, 0, [], 'zinc', T, step=2)
    P = lambda w: [(-w, v + w), (w, v + w), (w, v - w), (-w, v - w)]; m.F = Frame(); m.run(P(2.8), [(0, 0), (.1, .06), (.22, .2), (.22, .32), (.12, .4), (.12, .5)], y=33.4, mat='zinc', tint=T, closed=True)
    for n in ((0, 1), (1, 0), (0, -1), (-1, 0)):
        w = 2.92; m.F = Frame(n[0] * w, v + n[1] * w, n); m.wall(-w, w, 33.85, 38.9, 0, [], 'zinc', T, step=2); m.box(-2.1, 2.1, 34.3, 38.2, 0, .05, 'limestone', st(.6), skip='b'); [m.box(q - .3, q + .3, 33.9, 38.6, 0, .13, 'zinc', T, skip='bdu') for q in (-2.6, 2.6)]
        d = [(1.05 * math.sin(math.tau * i / 16) * (1.0 if i % 4 == 0 else .74 if i % 2 else .82), 36.2 + 1.2 * math.cos(math.tau * i / 16) * (1.0 if i % 4 == 0 else .74 if i % 2 else .82)) for i in range(17)]; m.add('zinc', [(0, 36.2, .22)] + [(*p, .14) for p in d], [(0, 0, 1)] * 18, [(0, 0)] + d, [(0, i + 2, i + 1) for i in range(16)], tint=LEAD); m.sweep([(*p, .12) for p in d], .1, 5, 'zinc', T); m.brackets(-2.8, 2.8, 38.45, .04, (.42, .5, .55), .75)
    m.F = Frame(); m.run(P(2.92), [(0, 0), (.1, 0), (.1, .5), (.62, .56), (.62, .78), (.75, .9), (.75, 1.0), (.4, 1.06), (.4, 1.3), (-.6, 1.35)], y=38.3, mat='zinc', tint=T, closed=True)
    m.quads('zinc', [[(-2.6, 39.6, v + 2.6), (2.6, 39.6, v + 2.6), (2.6, 39.6, v - 2.6), (-2.6, 39.6, v - 2.6)]], tint=T)
    for i in range(4): a = math.pi / 4 + i * math.pi / 2; m.put('beast', math.sin(a) * 3.95, 39.75, v + math.cos(a) * 3.95, .95, turn=a)
    oc = lambda r: [(r * math.cos(math.pi / 2 + math.pi / 8 - i * math.pi / 4), v + r * math.sin(math.pi / 2 + math.pi / 8 - i * math.pi / 4)) for i in range(8)]
    def ring(r, pr, y, tint=tz): m.F = Frame(); m.run(oc(r), pr, y=y, mat='zinc', tint=tint, closed=True)
    ring(3.45, [(0, 0), (.12, 0), (.12, .4), (0, .5), (0, 2.3), (.2, 2.4), (.32, 2.55), (.32, 2.75), (.0, 2.85), (-.35, 2.9)], 39.6)
    def stage(r, y0, y1, aw, sill, top, corn):
        p = oc(r); 
        for i in range(8):
            a, b = np.array(p[i]), np.array(p[(i + 1) % 8]); L = np.linalg.norm(b - a); e = (b - a) / L; G = Frame(a[0], a[1], (-e[1], e[0])); m.F = G; h = dict(x=L / 2, w=aw, y0=sill, y1=top, arch=True, d=.35, rmat='zinc'); m.wall(0, L, y0, y1, 0, [h], 'zinc', tz, step=3); m.archrun(h, [(0, 0), (0, .06), (.1, .06), (.1, 0)], 0, 'zinc', tz); m.F = Frame(*(p[i][0], p[i][1])); m.lathe([(.2 * r / 3, 0), (.2 * r / 3, .1), (.14 * r / 3, .2), (.15 * r / 3, (y1 - y0) * .4), (.13 * r / 3, y1 - y0 - .25), (.22 * r / 3, y1 - y0)], 0, 0, y0, 8, 'zinc', tz)
            # inside face of the wall, so that the open stage is not hollow paper
            m.F = Frame(b[0] * .88, v + (b[1] - v) * .88, (e[1], -e[0])); m.wall(0, L * .88, y0, y1, 0, [dict(x=L * .44, w=aw, y0=sill, y1=top, arch=True, d=0, nosill=True)], 'zinc', (.1, .1, .1), step=9)
            if m.q: m.F = G; [m.sweep([(L / 2 - aw / 2 + aw * (j + .5) / 5, sill - .75 if False else y0 + .1, -.15), (L / 2 - aw / 2 + aw * (j + .5) / 5, sill + .05, -.15)], .03, 4, 'iron', IRON) for j in range(5)]
        ring(r, corn, y1)
    stage(3.25, 42.45, 47.6, 1.45, 43.2, 47.1, [(0, 0), (.08, .05), (.08, .35), (.3, .45), (.48, .6), (.48, .78), (.1, .9), (.1, 1.5), (.18, 1.55), (.18, 1.65), (-.5, 1.7)])
    if m.q: [m.put('urnlead', p[0], 49.25, p[1], .62) for p in oc(3.35)]
    m.F = Frame(); m.lathe([(2.95, 0), (2.95, .15), (2.85, .7), (2.55, 1.3), (2.1, 1.75), (1.85, 2.0), (1.85, 2.15), (2.2, 2.35), (2.5, 2.6), (2.5, 2.8), (2.3, 2.9), (0, 2.95)], 0, v, 49.0, 16, 'zinc', T); m.quads('zinc', [[(-2.6, 43, v + 2.6), (2.6, 43, v + 2.6), (2.6, 43, v - 2.6), (-2.6, 43, v - 2.6)]], tint=T)
    m.lathe([(2.1, 0), (2.18, .04), (2.18, .1), (2.1, .14)], 0, v, 52.75, 16, 'iron', IRON); [m.sweep([(2.14 * math.cos(u), 51.9, v + 2.14 * math.sin(u)), (2.14 * math.cos(u), 52.8, v + 2.14 * math.sin(u))], .035, 4, 'iron', IRON) for u in np.linspace(0, math.tau, 25 if m.q else 9)[:-1]]
    stage(1.72, 51.9, 54.9, .72, 52.1, 54.6, [(0, 0), (.06, .04), (.06, .3), (.28, .4), (.4, .5), (.4, .62), (-.3, .7)]); m.F = Frame()
    m.lathe([(1.62, 0), (1.62, .12), (1.55, .5), (1.32, 1.1), (.95, 1.65), (.5, 2.05), (.2, 2.2), (.16, 2.45), (.3, 2.52), (.16, 2.6), (.12, 2.75)], 0, v, 55.4, 16, 'zinc', T); m.lathe([(.05, 0), (.28, .12), (.34, .32), (.28, .52), (.05, .62)], 0, v, 58.1, 10, 'bronze', (1, .85, .5)); m.sweep([(0, 58.6, v), (0, 62.6, v)], [.05, .02], 5, tint=IRON); m.quads('iron', [[(0, 61.7, v), (.95, 61.75, v + .1), (.95, 62.2, v + .1), (0, 62.25, v)], [(.95, 61.75, v + .09), (0, 61.7, v - .01), (0, 62.25, v - .01), (.95, 62.2, v + .09)]], tint=IRON); m.box(-.5, .5, 60.5, 60.56, v - .02, v + .02, 'iron', IRON, skip='')
def mainroof(m):
    a, b = -16.7, 16.7; m.roof((a, b, -19.6, -1.9), (-12.6, 12.6, -11.4, -9.4), 19.4, 33.2, lead=.75); Y = 33.9; m.F = Frame()
    for s in (-1, 1):
        m.crest(*(((s * 3.6, Y, -10.4), (s * 12.6, Y, -10.4)) if s > 0 else ((-12.6, Y, -10.4), (-3.6, Y, -10.4))), 1.5)
        for u in (5.4, 9.0, 12.5): m.box(s * u - .22, s * u + .22, Y, 36.6, -10.62, -10.18, 'zinc', LEAD, skip='d'); m.put('herald', s * u, 36.65, -10.4, .98, turn=-.2 * s)
def wingroof(m, s):
    a, b = sorted((s * 31.0, s * 57.9)); m.F = Frame(); m.slope((a, 19.1, -6.75), (b, 19.1, -6.75), (b, 27.7, -10.6), (a, 27.7, -10.6), tint=SL); m.slope((b, 19.1, -20.8), (a, 19.1, -20.8), (a, 27.7, -17), (b, 27.7, -17), tint=SL)
    m.run([(a, -10.5), (b, -10.5)], [(0, 0), (.12, .02), (.12, .16), (.22, .22), (.22, .4), (.1, .46), (.1, .6), (-.4, .66)], y=27.5, mat='zinc', tint=LEAD, caps=False); m.quads('zinc', [[(a, 28.1, -10.6), (b, 28.1, -10.6), (b, 28.1, -17), (a, 28.1, -17)]], tint=(.5, .5, .5)); m.run([(b, -17.1), (a, -17.1)], [(0, 0), (.12, .2), (0, .62)], y=27.5, mat='zinc', tint=LEAD, caps=False)
    [m.put('urnlead', s * u, 28.05, -10.3, .32) for u in (33.6, 36.9, 40.2, 43.5, 46.8, 50.1, 53.4)]; stack(m, s * 44, -14, 27.9, 30.0); stack(m, s * 34.5, -14, 27.9, 31.2, True)
def stack(m, u, v, y0, y1, round_=False):
    m.F = Frame()
    if round_: m.lathe([(.8, 0), (.8, y1 - y0 - 1.1), (.95, y1 - y0 - .95), (.85, y1 - y0 - .8), (1.05, y1 - y0 - .2), (.95, y1 - y0), (.6, y1 - y0)], u, v, y0, 14, 'limestone', st(.7))
    else: m.box(u - 1.7, u + 1.7, y0, y1, v - .5, v + .5, tint=st(.85), skip='d'); m.run([(u - 1.7, v + .5), (u + 1.7, v + .5), (u + 1.7, v - .5), (u - 1.7, v - .5)], [(0, 0), (.2, .1), (.3, .3), (.3, .45), (0, .5)], y=y1 - .45, tint=st(.8), closed=True)
def pedestal(m, x, v):
    if not m.q: return
    F0 = m.F; t = st(1.05)
    for n in ((0, 1), (1, 0), (0, -1), (-1, 0)): m.F = Frame(x + n[0] * .72, v + n[1] * .72, n); m.frame(dict(x=0, w=.98, y0=.5, y1=1.5), .08, .05, 0, tint=t, sill=True); m.put('cartouche', 0, .55, .0, (.85, .88, .5))
    m.F = F0; m.run([(x - .72, .72), (x + .72, .72), (x + .72, -.72), (x - .72, -.72)], [(.12, 0), (.12, .05), (.07, .12), (.02, .15), (0, .2)], y=.29, tint=t, closed=True)
def terrace(m):
    """balustrade before the middle, with pedestals for lamps and two bronze figures; railing before the wings"""
    v = 6.0; m.F = Frame(0, v); t = st(1.05); lamps, bronze = [-22.6, -13.8, 13.8, 22.6], [-10.6, 10.6]; gaps = [(-21.9, -14.5), (14.5, 21.9)]; P = sorted(lamps + bronze + [-26.5, 26.5])
    for x in P: m.box(x - .85, x + .85, 0, .3, -.85, .85, tint=t, skip='d'); m.box(x - .72, x + .72, .3, 1.75, -.72, .72, tint=t, skip='d'); m.run([(x - .72, .72), (x + .72, .72), (x + .72, -.72), (x - .72, -.72)], [(0, 0), (.1, .06), (.14, .16), (.14, .24), (-.72, .26)], y=1.68, tint=t, closed=True); pedestal(m, x, v)
    def bal(a, b): 
        n = max(1, round((b - a) / 3.6)); w = (b - a) / n
        for i in range(n): m.balusters(a + w * i + (.0 if i == 0 else .2), a + w * (i + 1), .22, 0, .62, .27, t, .95); m.box(a + w * i - .2, a + w * i + .2, 0, 1.25, -.22, .22, tint=t, skip='d') if i else None
        m.box(a, b, 0, .22, -.24, .24, tint=t, skip='d')
    bal(-9.75, 9.75); bal(-26.0 + .4, -23.45); bal(23.45, 25.7); bal(11.45, 12.95); bal(-12.95, -11.45)
    for x in lamps: m.put('candelabrum', x, 1.94, 0, 1); 
    for i, x in enumerate(bronze): m.put('bronze', x, 1.94, 0, 1.0, turn=.0)
    for s in (-1, 1):       # low iron railing before the wings
        F = Frame(0, -3.0); m.F = F; a, b = sorted((s * 31.6, s * 57.4)); d = s * 44.65
        for p, q in ((a, d - 1.6), (d + 1.6, b)):
            m.box(p, q, 0, .22, -.14, .14, tint=st(.8), skip='d'); m.box(p, q, .98, 1.03, -.02, .02, 'iron', IRON, skip=''); m.box(p, q, .34, .38, -.02, .02, 'iron', IRON, skip='')
            if m.q: n = round((q - p) / .19); [m.box(p + (q - p) * i / n - .012, p + (q - p) * i / n + .012, .22, 1.22, -.012, .012, 'iron', IRON, skip='db') for i in range(n + 1)]
            else: m.box(p, q, .4, .95, -.005, .005, 'iron', IRON, skip='du')
def sides(m):
    """stage 1 for now: north (Rivoli) and south (quay) flanks and the back, in the same language but plainer"""
    # corner pavilions: fronts
    for s in (-1, 1):
        for vv, n, md in ((-3.35, (0, 1), 'arch' if s > 0 else 'mezz'), (-85.3, (0, -1), 'mezz')): pavilion(m, Frame(s * 64.6, vv, n), 14.0, 'one', md); 
        for v in (-12.45, -76.1): pavilion(m, Frame(s * 71.35, v, (s, 0)), 18.2, 'three', 'arch' if s > 0 else 'mezz'); pavroof(m, s * 64.6, v, 14.0, 18.2, s, v < -40)
        # backs of the pavilions
        for v, n in ((-21.55, (0, -1)), (-67.0, (0, 1))): m.F = Frame(s * 64.6, v, n); m.wall(-7, 7, 0, 26.5, 0, [], tint=st(.98), step=2.5); [m.run([(-7, 0), (7, 0)], pr, y=y, tint=st(), caps=False) for pr, y in ((STRING, 9.36), (CORN, 17.36), (CROWN, 25.28))]
        for v in (-12.45, -76.1): m.F = Frame(s * 57.6, v, (-s, 0)); m.wall(-9.5, 9.5, 0, 26.5, 0, [], tint=st(.98), step=2.5); m.run([(-9.1, 0), (9.1, 0)], CROWN, y=25.28, tint=st(), caps=False)
    m.F = Frame(65.7, 0, (1, 0)); W = 3.52; xs = [44.3 + W * (i - 6) for i in range(13)]; ns = [-x for x in xs[::-1]]; wing(m, Frame(65.7, 0, (1, 0)), xs, W, 21.5, 67.0, 'arch', stats='city'); m.F = Frame(); m.slope((65.0, 19.1, -21.5), (65.0, 19.1, -67.0), (61.2, 27.7, -67), (61.2, 27.7, -21.5), tint=SL); m.slope((43, 19.1, -67), (43, 19.1, -21.5), (46.5, 27.7, -21.5), (46.5, 27.7, -67), tint=SL); m.quads('zinc', [[(46.5, 28, -21.5), (61.2, 28, -21.5), (61.2, 28, -67), (46.5, 28, -67)]], tint=(.5, .5, .5))
    # north: a gallery one storey high flush with the pavilions, the upper floors twelve metres back
    N = Frame(-59.6, 0, (-1, 0)); wing(m, N, ns, W, -67, -21.5, 'arch', stats=False, gf=False); m.F = Frame(); m.slope((-58.9, 19.1, -67.0), (-58.9, 19.1, -21.5), (-55, 27.7, -21.5), (-55, 27.7, -67), tint=SL); m.slope((-43, 19.1, -21.5), (-43, 19.1, -67), (-46.5, 27.7, -67), (-46.5, 27.7, -21.5), tint=SL); m.quads('zinc', [[(-55, 28, -21.5), (-46.5, 28, -21.5), (-46.5, 28, -67), (-55, 28, -67)]], tint=(.5, .5, .5)); gallery(m, Frame(-71.0, 0, (-1, 0)), [-x for x in xs], W)
    back(m)
    # walls to the courts, never seen from the street
    m.F = Frame(0, -20.9, (0, -1)); m.wall(-57, 57, 0, 19.2, 0, [], tint=st(.9), step=99); m.F = Frame(-42.8, 0, (1, 0)); m.wall(21, 85, 0, 19.2, 0, [], tint=st(.9), step=99); m.F = Frame(42.8, 0, (-1, 0)); m.wall(-85, -21, 0, 19.2, 0, [], tint=st(.9), step=99)
def gallery(m, F, xs, W):
    m.F = F; P = [xs[0] + W / 2 - i * W for i in range(len(xs) + 1)]; H1, HB = [], []; a, b = -67.0, -21.5
    for x in xs: h = dict(x=x, w=1.9, y0=5.1, y1=8.55, arch=True, d=.42); H1.append(h); m.timber(h, -.4, 1); [(HB.append(k), m.timber(k, -.28, 1, False)) for k in (dict(x=x + q, w=.72, y0=1.1, y1=3.0, d=.3) for q in (-.47, .47))]
    m.wall(a, b, 0, 3.15, .1, HB, tint=st(.93)); m.wall(a, b, 3.15, 9.4, 0, H1, tint=st()); m.run([(a, .1), (b, .1)], BASE, y=0, tint=st(.9), caps=False); m.run(m.line(a, b, .1, P, .16), CAPB, y=3.08, tint=st(), caps=False); m.run(m.line(a, b, 0, P, .18), STRING, y=9.36, tint=st(1.03), caps=False)
    for p in P: m.box(p - .4, p + .4, .36, 3.1, .1, .26, tint=st(.92), skip='bdu'); m.pil(p, 0, 3.6, 9.36, .56, .18, .85, 0); m.box(p - .32, p + .32, 10.45, 11.6, -.5, .15, tint=st(), skip='bd'); m.put('urn', p, 11.6, -.18, 1.1)
    for h in H1: m.archrun(h, ARCH, 0, tint=st(1.04)); m.key(h['x'], 8.95, .05)
    for p, q in zip(P[1:], P): m.balusters(p + .32, q - .32, 10.45, -.18, .62, .3)
    m.quads('zinc', [[(a, 10.5, -.3), (b, 10.5, -.3), (b, 10.5, -11.4), (a, 10.5, -11.4)]], tint=(.5, .5, .5))
def back(m):
    """the Rue de Lobau: fifteen bays of columns on two floors, an attic with round lights under curved pediments and women between them, a door pavilion with two lions at each end, five plain bays beyond"""
    F = Frame(0, -88.2, (0, -1)); m.F = F; t = st(); W = 3.735; xs = [W * (i - 7) for i in range(15)]; P = [x - W / 2 for x in xs] + [xs[-1] + W / 2]; H1, H2 = [], []; e = 28.15
    for x in xs: a = dict(x=x, w=2.15, y0=3.75, y1=8.65, arch=True, d=.45); b = dict(x=x, w=2.35, y0=10.95, y1=16.35, arch=True, d=.45); H1.append(a); H2.append(b); m.timber(a, -.43, 3); m.timber(b, -.43, 2, blind=m.rs.choice([0, 0, 0, .6]))
    m.F = F; m.wall(-e, e, 0, 3.15, .08, [], tint=st(.93), step=1.8); m.wall(-e, e, 3.15, 9.4, 0, H1, tint=t); m.wall(-e, e, 9.4, 18, 0, H2, tint=st(1.02), marksy=(Y1,)); m.wall(-e, e, 18, 22.3, 0, [], tint=st(1.02), marksy=(Y2,))
    for h in H1 + H2 if m.q else []:
        m.archrun(h, ARCH, 0, tint=st(1.04)); m.key(h['x'], h['y1'] + .4, .05, .55)
        for q in (-1, 1): X = h['x'] + q * (h['w'] / 2 + .15); m.run([(X - .15, 0), (X - .15, .06), (X + .15, .06), (X + .15, 0)], IMP, y=h['y1'] - h['w'] / 2 - .22, tint=t, caps=False)
    for p in P:
        m.box(p - .46, p + .46, .36, 3.1, .08, .66, tint=st(.93), skip='bdu'); m.box(p - .46, p + .46, 10.5, 10.95, 0, .62, tint=t, skip='bd'); m.col(p, .22, 3.6, 9.36, .33, .82); m.col(p, .22, 10.95, 17.42, .32, .86); m.box(p - .5, p + .5, 18.9, 19.4, 0, .75, tint=t, skip='bd'); m.put(('city', 'ancient')[P.index(p) % 2], p, 19.45, .4, .92, turn=m.rs.uniform(-.25, .25))
    B = [(p, .6, 1.0) for p in P]
    for pr, y, h in ((CAPB, 3.08, .55), (STRING, 9.36, 1.16), (CORN, 17.36, 1.58), (HOOD, 21.85, .42)):
        m.run(m.line(-e, e, 0 if y > 4 else .08, B), pr, y=y, tint=st(1.03), caps=False); [m.lid(max(-e, p - .5), min(e, p + .5), 0, .6, y + .01, y + h) for p in P]
    m.run([(-e, .08), (e, .08)], BASE, y=0, tint=st(.9), caps=False); [m.put('relief', x, 17.9, .03, (.9, .8, .8)) for x in xs]
    for i, x in enumerate(xs):
        if i % 2 == 0: m.frame(dict(x=x, w=1.9, y0=19.55, y1=21.45), .12, .06, 0, tint=t, sill=True); m.put('cartouche', x, 19.7, .02, (1.6, 1.55, 1)); continue
        A_ = np.linspace(0, math.tau, 17); m.sweep([(x + .62 * math.cos(u), 20.5 + .62 * math.sin(u), .05) for u in A_], .13, 6, 'limestone', st(1.04)); m.sweep([(x + .86 * math.cos(u), 20.5 + .86 * math.sin(u), .0) for u in A_], .05, 4, 'limestone', st(1.04)); m.add('paintedWood', [(x, 20.5, .02)] + [(x + .56 * math.cos(u), 20.5 + .56 * math.sin(u), .02) for u in A_[:-1]], [(0, 0, 1)] * 17, np.zeros((17, 2)), [(0, j + 1, (j + 1) % 16 + 1) for j in range(16)], DARK)
        g = dict(x=x, w=3.5, y1=23.45, arch=True, flat=.68); m.archrun(g, [(0, 0), (0, .5), (.12, .56), (.3, .7), (.42, .74), (.42, 0)], 0, tint=st(1.04)); c = [(p[0], p[1], .22) for p in m.arc(g)]; k = len(c); m.add('limestone', [(x, 22.2, .22)] + c, [(0, 0, 1)] * (k + 1), [(0, 0)] + [(p[0] - x, p[1] - 22) for p in c], [(0, j + 2, j + 1) for j in range(k - 1)], st(.98)); m.put('cartouche', x, 22.28, .22, (1.9, 1.1, 1.2))
        d = m.arc(g, .42); m.quads('zinc', [[(p[0], p[1] + .02, .1), (q[0], q[1] + .02, .1), (q[0], q[1] + .02, -1.6), (p[0], p[1] + .02, -1.6)] for p, q in zip(d, d[1:])], tint=LEAD)
    m.roof((-28.4, 28.4, -87.75, -54), (-26.4, 26.4, -83.3, -60), 22.2, 30.2, lead=.75); zz = lambda y: -.45 - (y - 22.2) / 8 * 4.45; m.F = F
    for i in range(0, 15, 2):
        x = xs[i]
        if i % 4 == 2: bull(m, x, 28.0, zz(28.0))
        for q in ([-W / 2, W / 2] if i % 4 == 0 else []): z = zz(25.6); m.box(x + q - .5, x + q + .5, 25.0, 26.2, z - 1.0, z + .42, 'zinc', LEAD, skip='bd'); m.box(x + q - .36, x + q + .36, 25.15, 26.0, z + .42, z + .44, 'paintedWood', DARK, skip='budlr')
    m.F = Frame(); [m.put('urnlead', p, 30.9, -83.5, .55) for p in P[1:-1:2]]
    # railing before the arcade
    m.F = Frame(0, -89.5, (0, -1)); m.box(-27.9, 27.9, 0, .2, -.12, .12, tint=st(.8), skip='d'); [m.box(-27.9, 27.9, y, y + .05, -.02, .02, 'iron', IRON, skip='') for y in (.32, .95)]; n = 260
    if m.q: [m.box(x - .012, x + .012, .2, 1.15, -.012, .012, 'iron', IRON, skip='db') for x in np.linspace(-27.9, 27.9, n)]
    for s in (-1, 1):
        u, v, w, d = s * 33.75, -83.55, 11.3, 10.9; pavilion(m, Frame(u, -88.95, (0, -1)), w, 'one', 'arch', door=True); pavroof(m, u, v, w, d, s, True, True)
        for n in (-1, 1):
            m.F = Frame(u + n * w / 2, v, (n, 0)); m.wall(-d / 2, d / 2, 0, 26.5, 0, [], tint=st(.98), step=2.2); [m.run([(-d / 2, 0), (d / 2, 0)], pr, y=y, tint=t, caps=False) for pr, y in ((CAPB, 3.08), (STRING, 9.36), (CORN, 17.36), (TOP, 24.36), (CROWN, 25.28))]
            if m.q: m.brackets(-d / 2, d / 2, 24.84, .02, (.4, .46, .6), .66)
        m.F = Frame(u, v + d / 2, (0, 1)); m.wall(-w / 2, w / 2, 15, 26.5, 0, [], tint=st(.95), step=4)
        m.F = Frame(u, -90.5, (0, -1))
        for q in (-1, 1): x = q * 3.6; m.box(x - .8, x + .8, 0, .3, -1.05, .95, tint=t, skip='d'); m.box(x - .7, x + .7, .3, 1.4, -.95, .85, tint=t, skip='d'); m.run([(x - .7, .85), (x + .7, .85), (x + .7, -.95), (x - .7, -.95)], [(0, 0), (.1, .06), (.13, .15), (.13, .22), (-.7, .24)], y=1.33, tint=t, closed=True); m.put('lion', x, 1.57, -.05, 1.18, turn=0)
        # the plain bays on to the corner pavilion
        L = Frame(0, -85.3, (0, -1)); lo, hi = sorted((-s * 39.4, -s * 57.65)); w5 = (hi - lo) / 5; wing(m, L, [lo + w5 * (i + .5) for i in range(5)], w5, lo, hi, 'arch', stats=True)
        m.F = Frame(); a, b = sorted((s * 39.2, s * 57.7)); m.slope((b, 19.1, -84.8), (a, 19.1, -84.8), (a, 27.7, -81), (b, 27.7, -81), tint=SL); m.slope((a, 19.1, -66), (b, 19.1, -66), (b, 27.7, -70), (a, 27.7, -70), tint=SL); m.quads('zinc', [[(a, 27.72, -70), (b, 27.72, -70), (b, 27.72, -81), (a, 27.72, -81)]], tint=(.5, .5, .5)); m.run([(b, -80.9), (a, -80.9)], [(0, 0), (.12, .02), (.12, .16), (.22, .22), (.22, .4), (.1, .46), (-.4, .5)], y=27.5, mat='zinc', tint=LEAD, caps=False)
def skirt(m):
    """plain plinth from the pavement to half a metre below it, round everything"""
    m.F = Frame(); L = [(-71.75, -2.7), (-57.4, -2.7), (-57.4, -5.9), (-31.4, -5.9), (-31.0, .1), (-17, .1), (-17, -.45), (17, -.45), (17, .1), (31.0, .1), (31.4, -5.9), (57.4, -5.9), (57.4, -2.7), (71.75, -2.7), (71.75, -21.6), (66, -21.6), (66, -67), (71.75, -67), (71.75, -85.7), (57.5, -85.7), (39.5, -85.7), (39.5, -88.8), (-39.5, -88.8), (-39.5, -85.7), (-57.5, -85.7), (-71.75, -85.7)]
    m.run(L, [(0, -.5), (0, .02)], tint=st(.8), closed=True)
def filler(m):
    """floors between the courts seen only from above"""
    m.F = Frame(); m.quads('zinc', [[(-42.8, 19, -53), (42.8, 19, -53), (42.8, 19, -88), (-42.8, 19, -88)], [(-18, 19, -20.8), (18, 19, -20.8), (18, 19, -54), (-18, 19, -54)]], tint=(.5, .5, .5))

def small(q):
    """turned things and the great lamp, as parts of their own"""
    o = {}; I = np.eye(4)
    def one(f): m = H(q); m.F = Frame(); f(m); return m.merged()
    bal = [(.23, 0), (.23, .1), (.13, .17), (.26, .4), (.1, .84), (.2, .92), (.2, 1)]; o['baluster'] = one(lambda m: m.lathe(bal, n=6, deg=60, tint=st(.86))); urn = [(.2, 0), (.2, .08), (.08, .14), (.08, .22), (.26, .4), (.28, .6), (.2, .68), (.26, .72), (.24, .78), (.12, .88), (.07, 1.0), (.03, 1.14)]
    o['urn'] = one(lambda m: m.lathe(urn[:1] + urn[2:7] + urn[8:], n=9, deg=60, tint=st(1.0))); o['urnlead'] = one(lambda m: m.lathe(urn, n=10, mat='zinc', tint=LEAD))
    def cand(m):         # iron lamp standard, five gas lanterns, about five metres
        t = IRON; m.lathe([(.5, .0), (.5, .1), (.42, .16), (.36, .3), (.4, .42), (.4, .5), (.3, .58), (.26, .7), (.34, .86), (.36, 1.0), (.26, 1.14), (.17, 1.22), (.2, 1.28), (.2, 1.34), (.12, 1.42), (.15, 1.7), (.1, 2.2), (.17, 2.3), (.17, 2.42), (.1, 2.55), (.08, 3.0), (.12, 3.06), (.08, 3.12), (.07, 3.5), (.14, 3.58), (.14, 3.7), (.05, 3.8)], n=12, mat='iron', tint=t)
        for i in range(4): a = i * math.pi / 2; c, s = math.cos(a), math.sin(a); m.sweep([(c * r, y, s * r) for r, y in ((.28, .62), (.44, .56), (.56, .36), (.6, .14), (.7, .06), (.74, .14), (.68, .2))], [.05, .075, .085, .08, .07, .05, .03], 6, tint=t)      # scrolled feet
        for i in range(4):
            a = math.pi / 4 + i * math.pi / 2; c, s = math.cos(a), math.sin(a); m.sweep([(c * r, y, s * r) for r, y in ((.05, 2.55), (.35, 2.4), (.62, 2.55), (.74, 2.85), (.74, 3.0))], .035, 5, tint=t); m.sweep([(c * r, y, s * r) for r, y in ((.05, 3.1), (.3, 3.0), (.45, 2.75), (.3, 2.62))], .022, 4, tint=t); m.box(-.42 * abs(c) + c * .4, .42 * abs(c) + c * .4, .2, .6, s * .4 - .1, s * .4 + .1, 'iron', t, skip='d') if 0 else None
        for x, y, z in LANTERNS[:9 if m.q else 1]: lantern(m, x, y, z)
    o['candelabrum'] = one(cand); o['bracket'] = scrollbracket(q); o['console'] = corbel(q); o['capital'] = capital(q); o['cartouche'] = arms(q); o['relief'] = foliage(q);
    for n in ('cartouche', 'relief'):
        for p in o[n].values(): p['UV'] = np.stack([p['P'][:, 0] + p['P'][:, 2] * .7, p['P'][:, 1]], 1)
    o['hand'] = one(lambda m: m.quads('iron', [[(-.03, -.2, 0), (.03, -.2, 0), (.05, .55, 0), (-.05, .55, 0)], [(-.05, .55, 0), (.05, .55, 0), (0, .9, 0), (0, .9, 0)]], tint=DARK)); return o
def scrollbracket(q):
    """small S-shaped bracket, 1 x 1 x 1, foot on the wall"""
    m = H(q); L = [(0, 0), (.3, .02), (.38, .16), (.3, .32), (.42, .46), (.78, .5), (.95, .62), (.95, .84), (1, .86), (1, 1)]; t = st(1.03)
    if not q: L = [(0, 0), (.35, .1), (.95, .6), (1, 1)]
    m.quads('limestone', [[(-.5, a[1], a[0]), (.5, a[1], a[0]), (.5, b[1], b[0]), (-.5, b[1], b[0])] for a, b in zip(L, L[1:])] + [[(.5 * s, a[1], a[0]), (.5 * s, a[1], 0), (.5 * s, b[1], 0), (.5 * s, b[1], b[0])][::s] for a, b in zip(L, L[1:]) for s in (1, -1)], tint=t); return m.merged()
def rolled(m, c, r, turn, start, n, z, w, t):
    """a scroll in the plane of the wall, winding inwards and standing out towards its eye"""
    k = max(6, round(n * 7)); P = [(c[0] + turn * r * (1 - .8 * i / k) * math.cos(start + i / k * n * math.tau), c[1] + r * (1 - .8 * i / k) * math.sin(start + i / k * n * math.tau), z + .5 * r * i / k) for i in range(k + 1)]
    m.sweep(P, [w * (1 - .5 * i / k) for i in range(k + 1)], 3, 'limestone', t)
def leafs(m, a, b, w, z, t):
    a, b = np.array(a, float), np.array(b, float); d = b - a; e = np.array([-d[1], d[0]]) / np.linalg.norm(d) * w; c = a + d * .45; L, R, M = c + e, c - e, a + d * .5
    f = lambda g: (*(e / w * g), .75); O, G, K = (0, 0, 1), f(.66), f(-.66)       # one normal a point: soft, and cheap in the file
    m.quads('limestone', [[(*a, 0), (*M, z), (*L, .0), (*L, .0)], [(*M, z), (*b, z * .7), (*L, .0), (*L, .0)], [(*a, 0), (*R, .0), (*R, .0), (*M, z)], [(*R, .0), (*b, z * .7), (*b, z * .7), (*M, z)]], tint=t, N=[[O, O, G, G], [O, O, G, G], [O, K, K, O], [K, O, O, O]])
def arms(q):
    """arms of the city by hand: domed oval shield in a rolled frame, three towers over it, scrolls and leaves; 1 wide, 1 high, .22 deep"""
    m = H(q); t = st(1.06)
    if not q: return m.merged()
    A_ = np.linspace(0, math.tau, 13); o = lambda k, z: [(k * .23 * math.cos(u), .44 + k * .31 * math.sin(u), z) for u in A_]; R = [o(1, .06), o(.62, .15), o(0, .18)]; dome = lambda p: (p[0] * 3, (p[1] - .44) * 2, 1)
    for a, b in zip(R, R[1:]): m.quads('limestone', [[a[i], a[i + 1], b[i + 1], b[i]] for i in range(12)], tint=st(.98))
    m.sweep(o(1.1, .06), .04, 4, 'limestone', t); m.sweep([(-.13, .36, .15), (-.06, .31, .19), (.06, .31, .19), (.13, .36, .15)], .025, 4, 'limestone', t); m.box(-.012, .012, .33, .56, .15, .2, tint=t, skip='bd')
    m.box(-.2, .2, .78, .85, 0, .16, tint=t, skip='b'); [m.box(x - .05, x + .05, .85, h, .02, .14, tint=t, skip='bd') for x, h in ((-.14, .95), (0, 1.0), (.14, .95))]
    for s in (-1, 1): rolled(m, (s * .34, .66), .12, s, math.pi, 1.1, .03, .036, t); rolled(m, (s * .33, .2), .13, s, 2.2, 1.1, .03, .038, t); leafs(m, (s * .26, .5), (s * .5, .44), .07, .08, t); leafs(m, (s * .1, .1), (s * .3, .0), .055, .08, t); leafs(m, (s * .3, .8), (s * .47, .9), .05, .06, t)
    m.sweep([(-.1, .1, .05), (0, .03, .12), (.1, .1, .05)], .045, 4, 'limestone', t); return m.merged()
def foliage(q):
    """a strip of carved scrolls and leaves round a boss, 2.1 wide, .5 high, .1 deep"""
    m = H(q); t = st(1.05)
    if not q: return m.merged()
    m.lathe([(.13, 0), (.1, .05), (.0, .08)], 0, .02, 0, 8, 'limestone', t) if False else m.quads('limestone', [[(.13 * math.cos(a), .25 + .16 * math.sin(a), 0), (.13 * math.cos(b), .25 + .16 * math.sin(b), 0), (0, .25, .11), (0, .25, .11)] for a, b in zip(np.linspace(0, math.tau, 9), np.linspace(0, math.tau, 9)[1:])], tint=t)
    for s in (-1, 1):
        rolled(m, (s * .38, .23), .17, s, 2.6, 1.15, .015, .034, t); rolled(m, (s * .78, .27), .14, s, -2.6, 1.05, .015, .03, t)
        for a, b, w in (((.2, .36), (.3, .5), .05), ((.2, .12), (.28, .0), .05), ((.54, .3), (.66, .47), .05), ((.56, .16), (.68, .03), .05), ((.88, .32), (1.05, .24), .05)): leafs(m, (s * a[0], a[1]), (s * b[0], b[1]), w, .06, t)
    return m.merged()
def capital(q):
    """leafy capital for a half column or a pilaster: shaft radius .5, 1 high; two rows of leaves, corner scrolls, hollow-sided top"""
    m = H(q); t = st(1.05)
    if not q: return m.merged()
    m.lathe([(.55, 0), (.55, .05), (.47, .06), (.47, .5), (.58, .86)], n=7, tint=st(.8), a0=-.5, a1=math.pi + .5)
    def leaf(a, L, w):
        c, s = math.sin(a), math.cos(a); pt = lambda r, y, k: (c * r + s * k, y, s * r - c * k); R = [(r, y, w * f) for (r, y), f in zip(L, (.85, 1.05, .4))]
        for (r0, y0, w0), (r1, y1, w1) in zip(R, R[1:]): m.quads('limestone', [[pt(r0 - .05, y0, -w0), pt(r0 + .035, y0, 0), pt(r1 + .035, y1, 0), pt(r1 - .05, y1, -w1)], [pt(r0 + .035, y0, 0), pt(r0 - .05, y0, w0), pt(r1 - .05, y1, w1), pt(r1 + .035, y1, 0)]], tint=t)
    for a in (-80, -40, 0, 40, 80): leaf(math.radians(a), [(.52, .05), (.6, .37), (.76, .38)], .16)
    for a in (-60, -20, 20, 60): leaf(math.radians(a), [(.51, .2), (.6, .64), (.79, .63)], .15)
    for a in (-45, 45):
        a = math.radians(a); c, s = math.sin(a), math.cos(a); O = [(.74 + .15 * math.cos(u), .74 + .13 * math.sin(u)) for u in np.linspace(0, math.tau, 7)]; f = lambda r, y, k: (c * r + s * k, y, s * r - c * k)
        for k, g in ((-.07, 1), (.07, -1)): m.quads('limestone', [[f(.74, .74, k + g * -.03), f(*p, k), f(*e, k), f(*e, k)][:: -g] for p, e in zip(O, O[1:])], tint=t)
        m.quads('limestone', [[f(*p, -.07), f(*p, .07), f(*e, .07), f(*e, -.07)] for p, e in zip(O, O[1:])], tint=t)
    B = [(-.7, -.3), (-.6, .1), (-.74, .74), (0, .6), (.74, .74), (.6, .1), (.7, -.3)]; m.run(B, [(0, 0), (0, .07), (.05, .14)], y=.86, tint=t, caps=False); m.quads('limestone', [[(p[0], .86, p[1]), (0, .86, -.3), (0, .86, -.3), (e[0], .86, e[1])] for p, e in zip(B, B[1:])], tint=st(.8)); m.box(-.09, .09, .83, 1.0, .58, .7, tint=t, skip='b'); return m.merged()
def corbel(q):
    """carved corbel under a statue, 1 x 1 x .55: a gadrooned bell under a moulded slab, a drop at the foot"""
    m = H(q); t = st(1.03); pr = [(.0, 0), (.09, .03), (.12, .1), (.07, .17), (.15, .3), (.28, .5), (.4, .66), (.43, .74), (.36, .78)]; S = 14
    for (a, b), (c, d) in zip(pr, pr[1:]):
        for i in range(S):
            f = lambda j, r, y: ((r * (1 + (.09 if j % 2 else -.06) * (.17 < y < .75))) * math.cos(math.pi - math.pi * j / S), y, (r * (1 + (.09 if j % 2 else -.06) * (.17 < y < .75))) * math.sin(math.pi * j / S)); m.quads('limestone', [[f(i, a, b), f(i + 1, a, b), f(i + 1, c, d), f(i, c, d)]], tint=t)
    m.run([(-.38, 0), (-.38, .4), (.38, .4), (.38, 0)], [(-.2, 0), (.02, 0), (.06, .08), (.12, .1), (.12, .22), (-.2, .23)], y=.77, tint=t, caps=False); return m.merged()
LANTERNS = [(0, 3.8, 0)] + [(.74 * math.cos(math.pi / 4 + i * math.pi / 2), 3.0, .74 * math.sin(math.pi / 4 + i * math.pi / 2)) for i in range(4)]
def lantern(m, x, y, z):
    a, b = .13, .23; sq = lambda r: [(x - r, z + r), (x + r, z + r), (x + r, z - r), (x - r, z - r)]; m.run(sq(a), [(-.1, 0), (.02, 0), (.02, .05), (-.1, .06)], y=y, mat='iron', tint=IRON, closed=True)
    A, B_ = sq(a), sq(b)
    for i in range(4): j = (i + 1) % 4; m.quads('lampglass', [[(A[i][0], y + .05, A[i][1]), (A[j][0], y + .05, A[j][1]), (B_[j][0], y + .6, B_[j][1]), (B_[i][0], y + .6, B_[i][1])]]); m.sweep([(A[i][0], y + .04, A[i][1]), (B_[i][0], y + .62, B_[i][1])], .014, 3, tint=IRON)
    m.run(sq(b), [(0, 0), (.04, .02), (.04, .06), (-.08, .16), (-.13, .2), (-.13, .27), (-.23, .3)], y=y + .58, mat='iron', tint=IRON, closed=True); m.lathe([(.05, 0), (.07, .05), (.02, .12), (0, .16)], x, z, y + .88, 6, 'iron', IRON); m.lathe([(.012, 0), (.05, .07), (.045, .14), (0, .28)], x, z, y + .14, 6, 'flame')
def carved(dir, q):
    o = {}
    for n in ('scholar', 'cavalier', 'city', 'orator', 'ancient', 'artist', 'herald', 'reclining', 'seated', 'beast', 'garland', 'lion'):
        r = open(f'{dir}/{n}.' + ('near' if q else 'far'), 'rb').read(); nv, nt, _ = np.frombuffer(r, 'u4', 3); P = np.frombuffer(r, 'f4', nv * 3, 12).reshape(-1, 3).astype(float); N = np.frombuffer(r, 'f4', nv * 3, 12 + nv * 12).reshape(-1, 3).astype(float); I = np.frombuffer(r, 'u4', nt * 3, 12 + nv * 24).reshape(-1, 3).astype(int); m, t = {'lion': ('bronze', (.85, .82, .7)), 'herald': ('bronze', (1.0, .9, .62)), 'beast': ('zinc', LEAD)}.get(n, ('limestone', st(1.06)))
        o[n] = {m: dict(P=P, N=N, UV=np.stack([P[:, 0] + P[:, 2] * .7, P[:, 1]], 1), C=np.tile([*t, 1.], (len(P), 1)), I=I, R=None)}
    p = o['seated']['limestone']; o['bronze'] = {'bronze': dict(p, C=np.tile([.7, .72, .6, 1.], (len(p['P']), 1)), UV=p['UV'] * .45)}; return o
def whole(q, dir):
    m = H(q); m.coarse = 1 if q else 2; middle(m)
    for s in (-1, 1): xs = [44.65 + 3.45 * (i - 3) for i in range(7)]; xs = xs if s > 0 else [-x for x in xs[::-1]]; wing(m, Frame(0, -6.1), xs, 3.45, *sorted((s * 30.9, s * 57.7)), 'flat', door=3); wingroof(m, s)
    tower(m); mainroof(m); terrace(m); m.coarse = 2; sides(m); filler(m); skirt(m); return m, {**carved(dir, q), **small(q)}
MERGE = ('cartouche', 'garland', 'reclining', 'seated', 'urn', 'candelabrum', 'console', 'beast', 'lion', 'urnlead', 'bronze')       # few of each: into the body, so they cost no draws
def bake(m, body, parts):
    """puts the rarer parts into the merged body"""
    for n in [k for k in m.inst if k in MERGE]:
        for mat, p in parts[n].items():
            M = np.array(m.inst[n]); k, v = len(M), len(p['P']); L = M[:, :3, :3]; P = np.einsum('kij,vj->kvi', L, p['P']) + M[:, None, :3, 3]; N = np.einsum('kij,vj->kvi', np.linalg.inv(L).transpose(0, 2, 1), p['N']); N /= np.maximum(np.linalg.norm(N, axis=2, keepdims=True), 1e-9); I = np.concatenate([(p['I'] if np.linalg.det(l) > 0 else p['I'][:, ::-1]) + i * v for i, l in enumerate(L)])
            add = dict(P=P.reshape(-1, 3), N=N.reshape(-1, 3), UV=np.tile(p['UV'], (k, 1)), C=np.tile(p['C'], (k, 1)), I=I, R=None); b = body.get(mat)
            body[mat] = add if b is None else dict(P=np.concatenate([b['P'], add['P']]), N=np.concatenate([b['N'], add['N']]), UV=np.concatenate([b['UV'], add['UV']]), C=np.concatenate([b['C'], add['C']]), I=np.concatenate([b['I'], I + len(b['P'])]), R=None)
        del m.inst[n]
def save(path, m, parts):
    if not m.q: [m.inst.pop(k, None) for k in ('relief', 'garland', 'console', 'hand', 'cartouche', 'urn', 'urnlead', 'bronze', 'beast', 'capital')]
    b = m.merged(); bake(m, b, parts); o = {}
    for p in [*b.values(), *(q for n in m.inst for q in parts[n].values())]: t = p['P'][p['I']]; p['I'] = p['I'][np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1) > 1e-7]      # no triangles without area
    for mat, p in b.items(): o.update({f'body|{mat}|{k}': v.astype('i4' if k == 'I' else 'f4') for k, v in p.items() if v is not None})
    for n, M in m.inst.items(): o[f'inst|{n}'] = np.array(M, 'f4'); o.update({f'part|{n}|{mat}|{k}': v.astype('i4' if k == 'I' else 'f4') for mat, p in parts[n].items() for k, v in p.items() if v is not None})
    np.savez(path, **o); tr = {k: len(v['I']) for k, v in b.items()}; ti = {k: (len(v), sum(len(p['I']) for p in parts[k].values())) for k, v in m.inst.items()}; pl = sum(a * c for a, c in ti.values()); print(path, 'triangles', sum(tr.values()) + pl, 'draws', len(tr) + sum(len(parts[k]) for k in ti), '\n merged', tr, '\n placed', pl, {k: f'{a}x{c}' for k, (a, c) in ti.items()}, flush=True)
if __name__ == '__main__':
    dir, out = sys.argv[1:3]
    for q, n in ((1, 'near'), (0, 'far')): save(f'{out}/{n}.npz', *whole(q, dir))
