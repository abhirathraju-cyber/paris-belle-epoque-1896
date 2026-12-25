"""Hair, beards, brows and lashes as cards that follow the skin. Texture columns: 0 dense lock, 1 medium, 2 wisps, 3 tuft."""
import numpy as np
import mh
from mh import BI, Mesh
from garments import bvh, tagged, TAGS


class Face:
    """the head surface in rest pose, addressed by MakeHuman uv pixels so that roots land on the same feature of every face"""
    def __init__(s, X):
        hw = mh.weights()[:, [BI['head'], BI['neck_01']]].sum(1); s.m = mh.bodypart(X, 'body', lambda i: hw[i] > .5)
        px, py = s.m.uv[:, 0] * 2048, (1 - s.m.uv[:, 1]) * 2048; ok = (px > 1290) & (py > 360) & (py < 1750); s.m = s.m.sub(ok[s.m.F].all(1)); s.p = np.c_[s.m.uv[:, 0] * 2048, (1 - s.m.uv[:, 1]) * 2048]
        s.N = s.m.normals(); s.tree = bvh(s.m.V, s.m.F); s.uvtree = bvh(np.c_[s.p / 100, np.zeros(len(s.p))], s.m.F); c = s.m.V[s.p[:, 0] < 1900]; s.top = c[:, 1].max()
        crown = s.m.V[s.m.V[:, 1] > s.top - .11]; s.c = (crown.min(0) + crown.max(0)) / 2; s.half = np.ptp(crown, axis=0) / 2
    def at(s, x, y):
        """skin pixel -> point, normal (x runs down the face, y = 1058 is the middle, smaller y = the person's left)"""
        h = s.uvtree.find_nearest((x / 100, y / 100, 0)); f = s.m.F[h[2]]; a, b, c = s.p[f]; q = np.array([h[0][0], h[0][1]]) * 100; M = np.array([b - a, c - a]).T
        try: v, w = np.linalg.solve(M, q - a)
        except np.linalg.LinAlgError: v = w = 1 / 3
        k = np.array([1 - v - w, v, w]); n = k @ s.N[f]; return k @ s.m.V[f], n / np.linalg.norm(n)
    def pick(s, rng):
        """random skin pixel, even over the real surface"""
        if not hasattr(s, 'cum'): v = s.m.V[s.m.F]; s.cum = np.cumsum(np.linalg.norm(np.cross(v[:, 1] - v[:, 0], v[:, 2] - v[:, 0]), axis=1)); s.cum /= s.cum[-1]
        f = s.m.F[np.searchsorted(s.cum, rng.random())]; a, b = rng.random(2); a, b = (1 - a, 1 - b) if a + b > 1 else (a, b); return s.p[f].T @ [1 - a - b, a, b]
    def near(s, q):
        h = s.tree.find_nearest(tuple(q)); f = s.m.F[h[2]]; n = s.N[f].mean(0); n = n / np.linalg.norm(n); c = np.array(h[0]); return c, n, (np.asarray(q) - c) @ n


def card(face, q, n, d, length, width, seg=3, lift=.0008, rise=0., drop=0., curl=None, col=0, taper=.55, hug=1., v0=0., v1=1., nmix=.8, shade=1., rng=None, twist=0., root=.62):
    """one card from root q along d. rise: metres the tip stands off; drop: pull downwards; curl(t) -> extra direction; hug: how far it follows the skin"""
    P, Q = [], q + n * lift; step = length / seg; d = d - n * (d @ n); d /= np.linalg.norm(d); V, U, M, C = [], [], [], []; thin = width < .0125; nc = 2 if thin else 3
    for i in range(seg + 1):
        t = i / seg; c, m, h = face.near(Q); n2 = m if h < .03 else n
        w = np.cross(n2, d); w /= np.linalg.norm(w); 
        if twist: w = w * np.cos(twist) + n2 * np.sin(twist)
        k = width * (1 - (1 - taper) * t) / 2; arch = -n2 * k * .22
        for a in ((-1, 1) if thin else (-1, 0, 1)):
            V.append(Q + w * a * k + (arch if a else 0)); U.append(((col + .5 + a * .48) / 4, (v0 + (v1 - v0) * t) * .5)); nn = n2 * nmix + w * a * .45 + d * .1; M.append(nn / np.linalg.norm(nn)); C.append(shade * (root + (1 - root) * min(1, t * 2.2)))
        if i == seg: break
        d = d + np.array([0, -1, 0]) * drop / seg + (curl(t) / seg if curl else 0); want = lift + rise * ((i + 1) / seg) ** 1.4; d /= np.linalg.norm(d); Q = Q + d * step; c, m, h = face.near(Q)
        if hug: Q = Q + m * (want - h) * (hug if h > want else 1)
        d2 = Q - (V[-1] + V[-2]) / 2 if thin else Q - V[-2]; d = d2 / np.linalg.norm(d2)
    F = []
    for i in range(seg):
        for a in range(nc - 1): j = i * nc + a; F += [(j, j + nc, j + 1), (j + 1, j + nc, j + 1 + nc)]
    return V, F, U, M, C


def part(tag):
    """decorator: everything a function adds to the fur belongs to this part"""
    def deco(fn):
        def run(fur, *a, **k): n = fur.n; r = fn(fur, *a, **k); fur.parts.append((n, fur.n, tag)); return r
        return run
    return deco


SOLID = (8 / 1024, 521 / 1024)          # a patch of the hair sheet that is solid: single hairs take their colour from it


class Fur:
    def __init__(s, colour, rng, vary=.16): s.V, s.F, s.U, s.M, s.C = [], [], [], [], []; s.colour = np.array(colour); s.rng = rng; s.vary = vary; s.n = 0; s.parts = []; s.lash = []
    def add(s, face, *a, tone=1., **k):
        V, F, U, M, C = card(face, *a, **k); s.F += [tuple(int(i) + s.n for i in f) for f in F]; s.V += V; s.U += U; s.M += M; j = max(.4, 1 + s.rng.normal(0, s.vary)) * tone; s.C += [np.r_[s.colour * c * j, 1] for c in C]; s.n += len(V)
    def strand(s, face, q, n, d, length, width=.0006, curl=None, rise=.0, lift=.0004, drop=0., tone=1., seg=3, hug=.6):
        """one tapered hair"""
        Q = q + n * lift; d = d - n * (d @ n) * .6; d = d / np.linalg.norm(d); k = s.n; j = max(.4, 1 + s.rng.normal(0, s.vary)) * tone; P = [Q]
        for i in range(seg):
            t = (i + 1) / seg; d = d + np.array([0, -1, 0]) * drop / seg + (curl(t) / seg if curl else 0); d = d / np.linalg.norm(d); Q = Q + d * length / seg; c, m, h = face.near(Q); Q = Q + m * (lift + rise * t ** 1.3 - h) * hug; P.append(Q)
        w = np.cross(n, d); w = w / max(np.linalg.norm(w), 1e-6)
        for i, p in enumerate(P):
            f = width * (1 - i / seg) ** .7 / 2; M = n + w * .3
            for sg in ((-1, 1) if i < seg else (0,)): s.V.append(p + w * sg * f); s.U.append(SOLID); s.M.append((n + w * sg * .4) / np.linalg.norm(n + w * sg * .4)); s.C.append(np.r_[s.colour * j, 1])
        for i in range(seg - 1): a = k + 2 * i; s.F += [(a, a + 1, a + 2), (a + 1, a + 3, a + 2)]
        a = k + 2 * (seg - 1); s.F.append((a, a + 1, a + 2)); s.n += 2 * seg + 1
    def mesh(s, W=None):
        F = np.array(s.F); V = np.array(s.V); M = np.array(s.M); g = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); bad = (g * M[F].sum(1)).sum(1) < 0; F[bad] = F[bad][:, ::-1]
        m = Mesh(s.V, F, s.U, None, np.array(s.C), 'hair', np.array(s.M)); m.W[:, BI['head']] = 1; m.C[:, :3] /= .6; [(m.W.__setitem__((slice(a, a + k), BI['lid_' + q]), 1), m.W.__setitem__((slice(a, a + k), BI['head']), 0)) for a, k, q in s.lash]; tagged(m, 'hair')
        for a, b, t in s.parts: m.C[a:b, 4] = TAGS.index(t) / 255
        return m


@part('brow')
def brows(fur, face, x=1683, y_in=20, length=112, height=46, lift=0., tilt=-.15, tone=1.):
    """both eyebrows as skin decals. x: pixel row of the brow; y_in: start from the middle; tilt lowers the outer end"""
    nu, nv = 14, 4
    for sg in (-1, 1):
        k = fur.n
        for j in range(nv + 1):
            for i in range(nu + 1):
                u, v = i / nu, j / nv; q, m = face.at(x + (v - .55) * height + tilt * u * 20 - lift, 1058 + sg * (y_in + length * u)); fur.V.append(q + m * .0007); fur.U.append((.02 + .47 * u, .5 + .25 * (.06 + .9 * v))); fur.M.append(m); fur.C.append(np.r_[fur.colour * tone, 1])
        for j in range(nv):
            for i in range(nu): a = k + j * (nu + 1) + i; fur.F += [(a, a + 1, a + nu + 1), (a + 1, a + nu + 2, a + nu + 1)]
        fur.n += (nu + 1) * (nv + 1)
        for i in range(int(height * 3.2)):
            u = fur.rng.random() ** .85; e = fur.rng.normal(0, .40); hh = height * (.60 - .40 * u); xx = x + (e - .05) * hh * .7 + tilt * u * 20 - 9 * np.sin(np.pi * min(1, u * 1.1)); yy = 1058 + sg * (y_in - 2 + length * u); q, m = face.at(xx, yy); q2, _ = face.at(xx - 13 * (1 - 1.6 * u) + 8 * e, yy + sg * 15)
            fur.strand(face, q, m, q2 - q, .0092 * fur.rng.uniform(.6, 1.25) * (1 - .25 * u), .00062, rise=.0008 + .0016 * fur.rng.random(), seg=2, hug=.9, tone=tone * fur.rng.uniform(.8, 1.25))


def lashes(fur, X, face, length=.0085, n=9):
    """strips along the lids, from the base mesh's lash helpers"""
    V0, _, G = mh.base()
    for side in 'lr':
        i = sorted({v for g in G if g.startswith(f'helper-{side}-eyelashes') for x in G[g] for v in x[0]}); P = X[i]; y0 = np.median(P[:, 1]); mid = P[:, 0].mean(); sg = np.sign(mid)
        for hi in (1, 0):
            q = P[(P[:, 1] > y0) if hi else (P[:, 1] <= y0)]; s = q[:, 0] * sg; lo, hx = s.min(), s.max(); e = []
            for a in np.linspace(lo, hx, n + 1):
                w = np.exp(-((s - a) / ((hx - lo) / n * .8)) ** 2) * (1 + 0 * s); back = q[:, 2] > np.average(q[:, 2], weights=w) - .0005; w = w * (back + .05); e.append((q * w[:, None]).sum(0) / w.sum())
            e = np.array(e); k = fur.n; ln = length * (1 if hi else .5)
            fur.lash.append((fur.n, 3 * (n + 1), side)) if hi else None
            for j, a in enumerate(e):
                u = j / n; out = np.array([sg * (u - .35) * .9, .42 if hi else -.35, -1.]); out /= np.linalg.norm(out); vv = .5 + .25 * .97
                fur.V += [a - out * .0006, a + out * ln * .55, a + out * ln + [0, .0016 if hi else -.0004, 0]]; uu = .51 + .48 * u; fur.U += [(uu, vv), (uu, vv - .12), (uu, vv - .23)]; fur.M += [np.array([0, .4, -.9])] * 3; fur.C += [np.r_[fur.colour * (.42 if hi else .7), 1]] * 3
            for j in range(n):
                for r in (0, 1): a = k + j * 3 + r; fur.F += [(a, a + 3, a + 1), (a + 3, a + 4, a + 1)]
            fur.n += 3 * (n + 1)


@part('moustache')
def moustache(fur, face, style='walrus', n=46, length=.03, thick=1.):
    """rooted between nose and lip. styles: walrus (over the lip), handlebar (swept, tips up), chevron (clipped)"""
    for sg in (-1, 1):
        for layer in range(3):
            for i in range(n):
                t = (i + fur.rng.random()) / n; yy = 1058 + sg * (3 + 52 * t); xx = 1833 + 12 * t ** 1.5 - layer * 6 * (1 - .4 * t); q, m = face.at(xx, yy)
                side = np.array([-1. if sg < 0 else 1., 0, 0]); side = side if (face.at(1845, 1058 + sg * 60)[0][0] > 0) == (side[0] > 0) else -side
                if style == 'walrus': d = np.array([0, -1, 0]) + side * (.25 + .75 * t); cur = None; L = length * (.78 + .3 * t); dr, ri = .5, .005
                elif style == 'handlebar': d = np.array([0, -.62 + .35 * t, 0]) + side * (.55 + .8 * t); cur = (lambda s, t=t: np.array([0, (3.4 * s * s - .5) * (.4 + t), 0]) + side * .5); L = length * (.75 + .75 * t); dr, ri = .1, .006
                else: d = np.array([0, -1, 0]) + side * (.15 + .5 * t); cur = None; L = length * .62; dr, ri = .3, .003
                stray = 0; j = fur.rng.normal(0, .22 if stray else .11, 3); fur.add(face, q, m, d + j, L * fur.rng.uniform(.62, 1.22), (.0088 if layer == 0 else .0062) * thick, seg=3 if style != 'chevron' else 2, lift=.0008 + .0016 * layer, rise=ri * (.6 + .45 * layer + (.8 if stray else 0)) * thick * fur.rng.uniform(.6, 1.4), drop=dr, curl=cur, hug=.35, col=2 if stray else (0, 1, 1, 3)[fur.rng.integers(4)], taper=.7, twist=fur.rng.normal(0, .3), tone=(.62 + .13 * layer) * fur.rng.uniform(.85, 1.15))
                if layer == 2 and i % 2: fur.strand(face, q, m, d + fur.rng.normal(0, .25, 3), L * fur.rng.uniform(.9, 1.35), .00062, curl=cur, rise=ri * 2.4, drop=dr, hug=.4, tone=1.05)


@part('beard')
def beard(fur, face, n=260, length=.035, top=1770, chin=1., cheeks=True, thick=1., point=0., gap=True):
    """full beard from the sideburns under the jaw. length in metres at the chin"""
    k = 0; n = int(n * 3.0); wob = fur.rng.uniform(0, 6.28, 3)
    while k < n:
        xx, yy = face.pick(fur.rng); a = abs(yy - 1058)
        edge = 1868 - (a - 60) * .62 if a > 60 else 1890                      # upper line of the beard: cheek to mouth corner
        edge += 9 * np.sin(yy / 13 + wob[0]) + 6 * np.sin(yy / 5.3 + wob[1]) + fur.rng.normal(0, 9)      # never a drawn line
        if xx < edge or (a < 58 and xx < 1890) or (a < 24 and xx < 1884) or a > 250 or xx > 2030 or (a > 160 and xx > 1960): continue
        if not cheeks and a > 90: continue
        q, m = face.at(xx, yy); jaw = np.clip((xx - 1800) / 160, .25, 1); L = length * (.35 + .65 * jaw) * (1 - .45 * (a / 250)) * fur.rng.uniform(.5, 1.2)
        u = k / n; under, stray = u < .4, u > .86; thin = np.clip((xx - edge) / 55, .3, 1)      # short and dense against the skin, then the body of the beard, then single hairs that stand away
        if stray: L *= fur.rng.uniform(1., 1.3)
        elif under: L *= .7
        d = np.array([-q[0] * 3.5 * point, -1, -.18]) + fur.rng.normal(0, .42 if stray else .2, 3); c1 = fur.rng.normal(0, .5, 3) * [1, .3, 1]
        if stray:
            for _ in range(3): fur.strand(face, q + fur.rng.normal(0, .002, 3), m, d + fur.rng.normal(0, .25, 3), L * fur.rng.uniform(.8, 1.2), .00062, seg=3, rise=.006 + .5 * L * fur.rng.random(), curl=lambda t, c1=c1: c1, drop=.4, hug=.4, tone=1.1)
            k += 1; continue
        fur.add(face, q, m, d, L, .0105 * thick * (.5 + .5 * jaw) * (.6 + .4 * thin), seg=2 if L < .025 else 3, lift=.0008 if under else .002, rise=(.002 + .10 * L if under else .004 + .26 * L * fur.rng.uniform(.6, 1.3)) + (.2 * L if stray else 0), drop=.7, curl=lambda t, c1=c1: c1, hug=.25, col=2 if stray or thin < .45 else (0, 1, 1, 3)[fur.rng.integers(4)], taper=.75, twist=fur.rng.normal(0, .35), tone=(.62 if under else .84) + .28 * jaw * fur.rng.random()); k += 1


def cropped(fur, face, n=1650, length=.040, front=1560, part=None, down=0., low=1., width=.0088, burns=0., bald=0.):
    """a man's or boy's short hair: combed from the front (or a parting) back and down. front: hairline pixel; burns: sideburn length in pixels"""
    k = tries = 0
    while k < n and tries < 60000:
        tries += 1; xx, yy = face.pick(fur.rng); a = abs(yy - 1058); q, m = face.at(xx, yy)
        side = a > 215; line = front + 22 * np.cos(a / 60) * (a < 180) + (np.clip((a - 120) / 90, 0, 1) * 150)
        if a > 255 and a < 330: line = 1660 + burns                                                      # in front of the ear
        elif a >= 330: line = 1690 + 40 * low                                                           # behind it and down the nape
        if xx > line or (265 < a < 335 and xx > 1688) or (bald and q[1] > face.top - .045 * bald): continue
        if a >= 330 and q[1] < face.top - .165 - .012 * low: continue
        c = face.c; back = np.array([0, -.25, 1.]) if q[1] > face.top - .05 else np.array([0, -1.2, .75])
        if part is not None and q[1] > face.top - .075 and q[2] < c[2] + .05: s = 1 if q[0] > part else -1; back = np.array([s * 1.25, -.3, .5])
        if down and q[2] < c[2]: back = back * (1 - down) + np.array([0, -1, -.3]) * down
        L = length * fur.rng.uniform(.75, 1.25) * (1 if q[1] > face.top - .075 else .62)
        stray = fur.rng.random() < .10; near = np.clip((line - xx) / 45, 0, 1); fur.add(face, q, m, back + fur.rng.normal(0, .34 if stray else .17, 3), L * (.65 + .35 * near) * fur.rng.uniform(.8, 1.15), width * fur.rng.uniform(.8, 1.2) * (.7 + .3 * near), seg=2, lift=.0014 + .0035 * fur.rng.random() * near, rise=.003 + .003 * fur.rng.random() + (.007 if stray else 0), drop=.15, col=2 if stray else 3 if near < .4 else 0 if fur.rng.random() < .55 else 1, taper=.8, twist=fur.rng.normal(0, .2), root=.80, tone=.78 + .20 * fur.rng.random()); k += 1


def updo(fur, face, n=300, bun=(0., -.035, .075), size=.042, puff=.016, parting=False, front=1560):
    """1890s woman's hair: drawn up and back over a soft roll from the hairline to a coil on the crown. bun: offset from the crown's centre"""
    c = face.c + [0, face.half[1] * 0, 0]; target = np.array([bun[0], face.top + bun[1], c[2] + bun[2]]); k = 0; tries = 0
    while k < n and tries < 60000:
        tries += 1; xx, yy = face.pick(fur.rng); a = abs(yy - 1058); line = front + 18 * np.cos(a / 55) * (a < 180) + np.clip((a - 120) / 90, 0, 1) * 135
        if a > 255 and a < 335: line = 1668
        elif a >= 335: line = 1735
        if xx > line or (270 < a < 335 and xx > 1690): continue
        q, m = face.at(xx, yy); d = target - q; edge = np.clip((xx - (line - 150)) / 150, 0, 1); L = min(np.linalg.norm(d) * .85, .115)
        if L < .006: continue
        L = max(L, .024)
        fur.add(face, q, m, d / np.linalg.norm(d) + m * .5, L, .021 * fur.rng.uniform(.8, 1.2), seg=4, lift=.003, rise=puff * fur.rng.uniform(.7, 1.1), hug=1., col=0 if fur.rng.random() < .7 else 1, taper=.85, root=.92, tone=.84 + .16 * fur.rng.random()); k += 1
    for i in range(90):                                                      # loose hairs at the nape, the temples and over the forehead
        if i < 50: xx, yy = 1735 + fur.rng.uniform(-25, 12), 1058 + fur.rng.choice([-1, 1]) * fur.rng.uniform(345, 640)
        elif i < 74: xx, yy = 1650 + fur.rng.uniform(-30, 25), 1058 + fur.rng.choice([-1, 1]) * fur.rng.uniform(205, 250)
        else: xx, yy = front + fur.rng.uniform(-18, 6), 1058 + fur.rng.uniform(-150, 150)
        if not (380 < yy < 1735): continue
        q, m = face.at(xx, yy); c1 = fur.rng.normal(0, 1.1, 3); d = (np.array([0, -1, .1]) if i < 74 else target - q) + fur.rng.normal(0, .45, 3); d /= np.linalg.norm(d)
        for _ in range(5): fur.strand(face, q + fur.rng.normal(0, .0016, 3), m, d + fur.rng.normal(0, .15, 3), fur.rng.uniform(.018, .055), .0006, seg=4, rise=fur.rng.uniform(.003, .012), curl=lambda t, c1=c1 + fur.rng.normal(0, .3, 3): c1 * np.cos(3 * t), hug=.3, tone=.95)
    # the coil: ribbons wound round a small torus
    for t in range(8):
        for j in range(16):
            a0 = 2 * np.pi * (j + .5 * (t % 2)) / 16; P = []
            for s in range(4):
                a = a0 + s * .16; ph = .25 + .29 * t; r = size * (.12 + .88 * np.sin(ph)); p = target + np.array([np.cos(a) * r, .002 + size * .72 * np.cos(ph), 0]) + np.array([0, 0, np.sin(a) * r]) ; P.append(p)
            V = []; kk = fur.n
            for s, p in enumerate(P):
                o = p - target; o[1] *= .7; o /= np.linalg.norm(o); up = np.cross(o, P[min(s + 1, 3)] - P[max(s - 1, 0)]); up /= np.linalg.norm(up)
                for b in (-1, 1): fur.V.append(p + up * b * .0105 + o * .002); fur.U.append(((.5 + b * .45) / 4, .06 + .3 * s / 3)); nn = o + up * b * .4; fur.M.append(nn / np.linalg.norm(nn)); fur.C.append(np.r_[fur.colour * (.75 + .3 * fur.rng.random()), 1])
            for s in range(3): b = kk + 2 * s; fur.F += [(b, b + 1, b + 2), (b + 1, b + 3, b + 2)]
            fur.n += 8


def roots(flesh, X, colour, front=1560, burns=0., beard=0., stub=0., strength=.92, low=1.):
    """darken the skin where hair grows: scalp up to the hairline, and jaw for a beard or stubble. flesh: Mesh with .px (skin pixels)"""
    px, py = flesh.px[:, 0], flesh.px[:, 1]; a = np.abs(py - 1058); head = (px > 1290) & (py > 360) & (py < 1750); sm = lambda x, lo, hi: np.clip((x - lo) / (hi - lo), 0, 1)
    line = front + 22 * np.cos(a / 60) * (a < 180) + np.clip((a - 120) / 90, 0, 1) * 150; line = np.where((a > 245) & (a < 335), 1665 + burns, line); line = np.where(a >= 335, 1720 + 20 * low, line)
    k = sm(line - px, -14, 26) * head; k = np.where((a > 262) & (a < 336) & (px > 1690), 0, k) * strength; k = np.where((px <= 1290) & (flesh.V[:, 1] > flesh.V[:, 1].max() - .15) & (flesh.V[:, 2] > flesh.V[flesh.V[:, 1] > flesh.V[:, 1].max() - .15, 2].mean() - .03), strength, k)      # the back of the crown lies outside the face map
    jaw = sm(px - (1858 - np.clip(a - 50, 0, 200) * .55), -20, 40) * (1 - sm(a, 225, 265)) * (1 - sm(px, 1990, 2035)); lip = (a < 62) * sm(px, 1812, 1826) * (1 - sm(px, 1842, 1850)); mouth = np.exp(-((px - 1866) / 17) ** 2 - (a / 58) ** 4)
    b = np.maximum(jaw, lip) * (1 - mouth) * head; c = np.array(colour) * .55 / np.array([.25, .16, .12]); cs = np.array(colour) / np.array([.42, .26, .19])
    flesh.C[:, :3] *= 1 - k[:, None] * (1 - np.clip(c, .05, 1.5)); flesh.C[:, :3] *= 1 - (b * np.maximum(beard, stub))[:, None] * (1 - np.clip(cs, .1, 1)); return flesh
