"""The best heads we can make, for near figures whose entry in near.SKINS has 'fine': near.figure() hands over to put_on() once clothes and hat are on, build.py calls after() for the shade.
What differs from the older near heads: the skin is one scanned man's own photograph, whole (head_tex.py), on a skull mixed from two men and changed again; eyeballs with a set-back iris behind a clear cornea,
a tear line and the red corner; hair three times finer; and the shade of hat, brow and collar worked out by rays for every point."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, mh, person, sculpt, near, wear, hair, garments as g, wardrobe as wd, outfits
from mh import BI, BONES, Mesh
from near import nrm
sm = sculpt.sm

def eyeballs(X, open_=0.):
    """for each eye: the white with the iris set back in it (one mesh, 'eyehd'), and the clear shell over it ('cornea'). uv: the eye seen from straight ahead, 25 mm across"""
    P, *_ = mh.fitted(mh.PACKS + '/makehuman_system_assets/eyes/high-poly/high-poly.mhclo', X); out = []; na = 48
    for sg in (1, -1):
        p = P[P[:, 0] * sg > 0]; R = float((np.ptp(p, axis=0) / 2)[:2].mean()); c = (p.min(0) + p.max(0)) / 2; c[2] = p[:, 2].min() + R * 1.035; A = mh.rotm([0, 1, 0], -sg * .030); L = 5.85e-3; k = R / .0118; L *= k; tl = np.arcsin(L / R); zl = -np.cos(tl) * R
        def lathe(prof, mat):          # prof: (radius, z) from the middle outwards
            V, U = [], []
            for r, z in prof:
                for j in range(na): a = 2 * np.pi * j / na; V.append(c + A @ [r * np.cos(a), r * np.sin(a), z]); U.append([.5 + r * np.cos(a) / .025, .5 + r * np.sin(a) / .025])
            F = []
            for i in range(len(prof) - 1):
                for j in range(na): a, b, d, e = i * na + j, i * na + (j + 1) % na, (i + 1) * na + j, (i + 1) * na + (j + 1) % na; F += ([] if i == 0 and prof[0][0] < 1e-6 else [[a, b, d]]) + [[b, e, d]]
            m = Mesh(V, F, np.array(U), None, np.ones((len(V), 4)), mat); n = np.cross(m.V[m.F[:, 1]] - m.V[m.F[:, 0]], m.V[m.F[:, 2]] - m.V[m.F[:, 0]]); m.F = m.F[:, ::-1] if n[:, 2].mean() > 0 else m.F; m.W[:, BI['eye_r' if sg > 0 else 'eye_l']] = 1; g.tagged(m, 'eye'); return m
        iris = [(0, zl + 1.15e-3 * k), (1.6e-3 * k, zl + 1.05e-3 * k), (3.2e-3 * k, zl + .95e-3 * k), (4.8e-3 * k, zl + .80e-3 * k), (5.5e-3 * k, zl + .55e-3 * k), (L, zl)]          # the iris lies about 3 mm behind the front of the cornea
        ball = [(np.sin(t) * R, -np.cos(t) * R) for t in np.linspace(tl, 1.45, 12)[1:]]; out.append(lathe(iris + ball, 'eyehd'))
        bulge = [(r * L * 1.10, zl - 2.35e-3 * k * (1 - (r * 1.0) ** 2) ** .85 - (.00005 if r < 1 else -.0002)) for r in np.linspace(0, 1, 11)]; out.append(lathe(bulge, 'cornea'))
    return out


def ball_of(X, sg):
    P, *_ = mh.fitted(mh.PACKS + '/makehuman_system_assets/eyes/high-poly/high-poly.mhclo', X); p = P[P[:, 0] * sg > 0]; R = float((np.ptp(p, axis=0) / 2)[:2].mean()); c = (p.min(0) + p.max(0)) / 2; c[2] = p[:, 2].min() + R * 1.035; return c, R


def socket(m, X, droop=0.):
    """the lining of the lids goes: it lay over the ball as a dark rag. And the upper lids come down a little: a man at rest does not stare"""
    lid = m.W[:, [BI['lid_l'], BI['lid_r']]]; out = np.zeros(len(m.V), bool)
    for sg, j in ((1, 1), (-1, 0)):
        c, R = ball_of(X, sg); r = m.V - c; out |= (np.linalg.norm(r, axis=1) < R + .00062) & (np.abs(r[:, 0]) < .02); m.V = m.V + lid[:, j:j + 1] * ((r @ mh.rotm([1, 0, 0], np.radians(-droop)).T) - r)
    return ~out[m.F].all(1)


def rims(m, X):
    """the free edge of each lid as it is seen from the front, found by feeling for it: side -> points of the upper and of the lower edge, from the smaller x to the larger"""
    from mathutils import Vector
    t = g.bvh(m.V, m.F); out = {}
    for sg, side in ((1, 'r'), (-1, 'l')):
        c, R = ball_of(X, sg); skin = lambda x, y: t.ray_cast(Vector((x, y, c[2] - .07)), Vector((0, 0, 1)), .07); up, lo = [], []
        for x in np.linspace(c[0] - .019, c[0] + .019, 153):
            ys = c[1] + np.arange(-.012, .012, .00015); hit = [skin(x, y)[0] for y in ys]; free = np.array([h is None or h[2] > c[2] - .001 for h in hit])
            if not free.any(): continue
            i = np.flatnonzero(free); mid = i[np.argmin(np.abs(ys[i] - c[1]))]; a = b = mid
            while a > 0 and free[a - 1]: a -= 1
            while b < len(ys) - 1 and free[b + 1]: b += 1
            if a == 0 or b == len(ys) - 1 or b - a < 6 or abs(x - c[0]) > .0155: continue
            lo.append((x, ys[a], hit[a - 1][2])); up.append((x, ys[b], hit[b + 1][2]))
        k = np.ones(7) / 7; f = lambda q: np.c_[np.array(q)[:, 0], *[np.convolve(np.pad(np.array(q)[:, i], 3, 'edge'), k, 'valid') for i in (1, 2)]]; out[side] = f(up), f(lo); print('   eye', side, 'opening %.1f by %.1f mm' % (1000 * (up[-1][0] - up[0][0]), 1000 * (np.array(up)[:, 1] - np.array(lo)[:, 1]).max()))
    return out


SHUT = np.radians(36)          # how far gaze.ts turns the bone of a lid when it blinks


def lids(m, X, E):
    """the upper lid goes with its bone just so far that its edge meets the lower one, whatever the width of the eye there; it fades out below the brow and at the corners"""
    hd = BI['head']; W = m.W.copy(); W[:, hd] += W[:, BI['lid_l']] + W[:, BI['lid_r']]; W[:, [BI['lid_l'], BI['lid_r']]] = 0
    for sg, side in ((1, 'r'), (-1, 'l')):
        c, R = ball_of(X, sg); up, lo = E[side]; x = m.V[:, 0]; U, L = on(up, x), on(lo, x); ang = lambda q: np.arctan2(q[:, 1] - c[1], c[2] - q[:, 2]); need = np.clip((ang(U) - ang(L)) / SHUT, 0, 1.2) + .02; h = m.V[:, 1] - U[:, 1]; r = m.V - c
        k = need * (1 - sm(h, .0012, .0095)) * sm(h, -.0022, -.0010) * sm(x, up[0, 0] - .003, up[0, 0] + .001) * (1 - sm(x, up[-1, 0] - .001, up[-1, 0] + .003)) * (np.linalg.norm(r, axis=1) < R + .010) * (r[:, 2] < .002); W[:, BI['lid_' + side]] = W[:, hd] * np.clip(k, 0, 1); W[:, hd] *= 1 - np.clip(k, 0, 1)
    return W


def dusk(X, E, deep=1.):
    """the soft shade of the lids on the ball. It stays with the lids when the eye turns: a film just over the ball, darkest at the edge. alpha = how dark"""
    out = []
    for sg, side in ((1, 'r'), (-1, 'l')):
        c, R = ball_of(X, sg); up, lo = E[side]; n = 40; xx = np.linspace(up[0, 0] - .0004, up[-1, 0] + .0004, n); U, L = on(up, xx)[:, 1], on(lo, xx)[:, 1]; rows = np.linspace(-.18, 1.18, 22); V, A = [], []
        for x, u, l in zip(xx, U, L):
            for t in rows:
                y = l + (u - l) * t; q = np.array([x, y, 0]) - [c[0], c[1], 0]; z = np.sqrt(max(R * R - q @ q, 0)); lift = 1 + (.00022 + .00125 * max(0, 1 - (q @ q) / .0064 ** 2) ** .8) / R; V.append(c + np.array([q[0], q[1], -z]) * lift); e = min(xx[-1] - x, x - xx[0]); du, dl = (u - y) * 1000, (y - l) * 1000
                A.append(np.clip(.80 * np.exp(-np.clip(du, 0, 9) / 1.25) + .16 * np.exp(-np.clip(du, 0, 9) / 4) + .42 * np.exp(-np.clip(dl, 0, 9) / .55) + .40 * np.exp(-max(e, 0) * 1000 / 1.3), 0, .92) * deep)
        w = len(rows); T = np.array([t for i in range(n - 1) for j in range(w - 1) for t in ((w * i + j, w * i + w + j, w * i + w + j + 1), (w * i + j, w * i + w + j + 1, w * i + j + 1))]); m = Mesh(V, T, np.full((n * w, 2), .5), None, np.c_[np.zeros((n * w, 3)), A], 'cornea'); m.W[:, BI['head']] = 1; m.film = True
        nn = np.cross(m.V[T[:, 1]] - m.V[T[:, 0]], m.V[T[:, 2]] - m.V[T[:, 0]]); m.F = T[:, ::-1] if nn[:, 2].mean() > 0 else T; out.append(m)
    return out


def mouth(X, k=1.):
    """a hollow of dark red behind the lips (black looked like a drawn line), or a speaker's head would be seen through"""
    c = X[[493, 494]].mean(0) + [0, 0, .016]; V, F = [], []
    for i in range(9):
        for j in range(20): t, u = np.pi * i / 8, 2 * np.pi * j / 20; s = .024 * k * np.sin(t) * np.cos(u); V.append(c + [s, .013 * k * np.sin(t) * np.sin(u), .013 * np.cos(t) + 12 / k * s * s])          # it bends back with the jaw, or its ends come out at the corners
    for i in range(8):
        for j in range(20): a, b, d, e = i * 20 + j, i * 20 + (j + 1) % 20, (i + 1) * 20 + j, (i + 1) * 20 + (j + 1) % 20; F += [(a, b, d), (b, e, d)]
    V, F = np.array(V), np.array(F); n = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); inn = (n * (V[F].mean(1) - c)).sum(1) < 0; F[~inn] = F[~inn][:, ::-1]; F = F[V[F].mean(1)[:, 2] > c[2] - .006]; m = Mesh(V, F, np.full((len(V), 2), .985), None, np.tile([1, 1, 1, .10], (len(V), 1)), 'eyehd'); m.W[:, BI['head']] = 1; return m


def on(e, x): return np.c_[x, np.interp(x, e[:, 0], e[:, 1]), np.interp(x, e[:, 0], e[:, 2])]


def tears(X, F, st):
    """the wet line where the lower lid meets the ball, a rounded bead a fifth of a millimetre high, and the pink corner by the nose"""
    ms = []
    for side in 'lr':
        hi, lo = st.rims[side]; a, b = lo[0, 0], lo[-1, 0]; n = 34; xx = np.linspace(a + .0006, b - .0006, n); e = on(lo, xx); V = []; off = [(-.0001, -.0001), (.0002, -.00015), (.0005, .0003), (.0006, .0014)]
        for q in e: V += [q + [0, y, z] for y, z in off]
        w = len(off); T = np.array([t for i in range(n - 1) for j in range(w - 1) for t in ((w * i + j, w * i + w + j, w * i + w + j + 1), (w * i + j, w * i + w + j + 1, w * i + j + 1))]); m = Mesh(V, T, np.full((len(V), 2), .5), None, np.ones((len(V), 4)), 'cornea'); m.W[:, BI['head']] = 1
        nn = np.cross(m.V[T[:, 1]] - m.V[T[:, 0]], m.V[T[:, 2]] - m.V[T[:, 0]]); m.F = T[:, ::-1] if nn[:, 2].mean() > 0 else T; ms.append(g.tagged(m, 'eye'))
        inn = a if abs(a) < abs(b) else b; s = np.sign(inn); q = on(lo, np.array([inn + s * .0010]))[0] + [0, .0004, .0016]; V, T = [], []
        for i in range(7):
            for j in range(10): t, u = np.pi / 2 * i / 6, 2 * np.pi * j / 10; V.append(q + [s * .0014 * np.sin(t) * np.cos(u), .0008 * np.sin(t) * np.sin(u), -.0009 * np.cos(t)])
        for i in range(6):
            for j in range(10): u, v, x, y = i * 10 + j, i * 10 + (j + 1) % 10, (i + 1) * 10 + j, (i + 1) * 10 + (j + 1) % 10; T += [(u, v, x), (v, y, x)]
        T = np.array(T); m = Mesh(V, T, np.full((len(V), 2), .985), None, np.ones((len(V), 4)), 'eyehd'); nn = np.cross(m.V[T[:, 1]] - m.V[T[:, 0]], m.V[T[:, 2]] - m.V[T[:, 0]]); m.F = T[:, ::-1] if nn[:, 2].mean() > 0 else T; m.W[:, BI['head']] = 1; ms.append(g.tagged(m, 'eye'))
    return ms


WHITE = np.array([.42, .39, .35])
def groom(st, F, X, k, hat, top, skin):
    """every hair on its own. Widths are near a third of a millimetre: thinner ones only flicker at the distance they are seen from"""
    r = st.rng; dark, light = np.array(k['dark']) / .8, np.array(k['light']) / .8; O = lambda y: np.where(np.sign(y)[:, None] > 0, F.out[1], F.out[-1]); chin = F.h.at(1930, 1058); jaw = chin + [0, .012, .050]; vb = lambda P: P - jaw + [0, .010, 0]; B = k.get('beard', 0); M_ = k.get('moustache', 0); size = k.get('size', 1.)
    # brows: over the photograph's own, only what stands away from the skin
    line = lambda a: 1690 - 13 * np.sin(np.pi * np.clip((a - 18) / 125, 0, 1)) + .05 * a; n = int(1300 * k.get('brow', 1.)); slim = 1 if k['man'] else .60; q, nn, x, y = st.roots(n, lambda x, a, s, V: np.exp(-((x - line(a)) / (slim * (10 - .035 * a))) ** (2 if k['man'] else 4)) * sm(a, 14, 30) * (1 - sm(a, 110, 146))); u = np.clip((np.abs(y) - 20) / 115, 0, 1)
    d = O(y) * (.62 + .75 * u)[:, None] + np.array([0, 1., 0]) * (.72 - 1.15 * u)[:, None] + r.normal(0, .12, (n, 3)); p = st.grow(q, nn, d, (.0074 if k['man'] else .0050) * np.clip(r.normal(1, .25, n), .4, 1.7 if k['man'] else 1.3), 4, stand=.10, drop=.10, wave=.05, lift=.0003); st.ribbon(p, np.full(n, .00022 if k['man'] else .00016), near.grey(r, n, dark * 1.2, light, .5), 'brow', None, root=.8)
    # beard, trimmed: short and dense on the cheeks, longer at the chin; its edge thins out into stubble
    for n, len_, wid, k_ in ((int(5200 * size), 1., .00042, .30), (1500, 1.35, .00022, .0)) if B else ():
        q, nn, x, y = st.roots(n, lambda x, a, s, V: near.beard_zone(x, a) ** .55 * (.35 + .65 * sm(near.beard_zone(x, a), .15, .8))); a = np.abs(y); z = near.beard_zone(x, a); low = sm(x, 1800, 1935) * (1 - .6 * np.clip(a / 240, 0, 1)); L = (.0035 + .0055 * sm(z, .2, .9) + .020 * low * B) * len_ * np.clip(r.normal(1, .18, n), .5, 1.5)
        d = np.array([0, -1., -.22]) + np.c_[-(q[:, 0] - chin[0]) * 6 * low, 0 * low, -.25 * (x > 1955)] + O(y) * (.18 * np.clip(a / 90, 0, 1))[:, None] + r.normal(0, .20, (n, 3)); p = st.grow(q, nn, d, L, 3, stand=.22 + .30 * low, drop=.55, wave=.20); p = st.clump(p, 14, k_) if k_ else p; g_ = np.clip(k['share'] * (.6 + 1.6 * low) , 0, .8); c = near.grey(r, n, dark, light, k['share'], .16); w = r.random(n) < g_ * k.get('grey', 0) * 4; c[w] = WHITE
        st.ribbon(p, wid * np.clip(r.normal(1, .2, n), .5, 1.5), c, 'beard', vb, root=.62)
    # moustache: full, parted, brushed outwards, the ends drawn together and turned up a little
    for n, wid, k_, st_ in ((int(2000 * size * k.get('thick', 1.)), .00044, .45, .10), (420, .00021, 0, .22)) if M_ else ():
        q, nn, x, y = st.roots(n, lambda x, a, s, V: (sm(x, 1813 + a * .34, 1826 + a * .34) * (1 - sm(x, 1839 + a * .16, 1850 + a * .16)) if k.get('slim') else sm(x, 1804 + a * .12, 1815 + a * .12) * (1 - sm(x, 1842 + a * .26, 1853 + a * .26))) * (1 - sm(a, 58 * k.get('span', 1.), 76 * k.get('span', 1.))) * (1.5 - .5 * sm(a, 3, 14))); a, s_ = np.abs(y), np.sign(y); s_[s_ == 0] = 1; t = np.clip(a / 62, 0, 1); hi = np.clip((x - 1806) / 40, 0, 1); L = M_ * (.013 + .016 * t ** .8) * np.clip(r.normal(1, .14, n), .5, 1.35)
        d = O(y) * (.12 + 1.3 * t ** .7)[:, None] + np.array([0, -1., -.10]) * (.95 - .55 * t)[:, None] + r.normal(0, st_, (n, 3)); p = st.grow(q, nn, d, L, 5, stand=.30 + .30 * hi, drop=.55, wave=.07, lift=.0010 + .0022 * r.random(n) * (1 - .5 * t))
        tt = np.linspace(0, 1, 6)[:, None]; out_ = np.abs(p[..., 0] - F.h.at(1838, 1058)[0]); p[..., 1] += k.get('tips', 1.) * .0085 * np.clip((out_ - .024) / .020, 0, 1.3) ** 2 * tt          # the ends rise, or hang (tips below 0)
        p = st.clump(p, 16, k_, 1.) if k_ else p; c = near.grey(r, n, dark * 1.1 * k.get('pale', 1.), light * k.get('pale', 1.), k['share'], .16); w = r.random(n) < k.get('grey', 0); c[w] = WHITE; ctr = F.h.at(1838, 1058) + [0, .006, .028]; st.ribbon(p, wid * np.clip(r.normal(1, .2, n), .5, 1.4), c, 'moustache', lambda P: P - ctr, root=.55)
    # what the hat leaves of the hair: the mass is painted on the scalp (head_tex.py), locks lie over it, and single hairs break the edge. Without a hat the whole head of it
    real = st.roots; st.roots = lambda n, prob: real(n, lambda *q: np.where(prob(*q) > .42, prob(*q), 0)); burns = k['burns']
    if k.get('crop'):          # short and tightly curled: each hair a small coil that stands
        n = 7000 if hat is not None else 11000; q, nn, x, y = st.roots(n, lambda x, a, s, V: near.scalped(np.c_[x.ravel(), a.ravel() + 1058], burns).reshape(np.shape(x))); L = .0052 * np.clip(r.normal(1, .22, n), .5, 1.5); ph = r.uniform(0, 6.28, n); e1 = nrm(np.cross(nn, r.normal(0, 1, (n, 3)))); e2 = np.cross(nn, e1); tt = np.linspace(0, 1, 10)[:, None, None]; w = 1.35 * 2 * np.pi * tt; rad = (.00125 * np.clip(r.normal(1, .2, n), .5, 1.5))[None, :, None]
        p = q[None] - nn[None] * .0004 + nn[None] * L[None, :, None] * tt * .75 + rad * (e1[None] * np.cos(w + ph[None, :, None]) + e2[None] * np.sin(w + ph[None, :, None]) - e1[None] * np.cos(ph)[None, :, None] - e2[None] * np.sin(ph)[None, :, None]); st.ribbon(p, np.full(n, .00040), near.grey(r, n, dark, light, k['share'], .16), 'hair', lambda P: np.broadcast_to(nn, P.shape), root=.6, taper=.5)
    elif not k['man']: near.updo(st, F, k['fc'], dark, light, k['share'], hat, fine=True, **k['updo'])
    elif hat is not None: near.head_hair(st, F, dark, light, k['share'], hat, top, burns=burns, n=int(1700 * size), fine=.60, cut=.88); near.head_hair(st, F, dark, light, k['share'], hat, top, burns=burns, n=260, fine=.24, cut=.9)
    else: near.crown(st, F, skin, dark, light, k['share'], top, burns=burns, n=int(3600 * size), fine=.55, part=k.get('part', -.030)); near.crown(st, F, skin, dark, light, k['share'], top, burns=burns, n=900, fine=.16, part=k.get('part', -.030))
    st.roots = real
    # lashes: near.face_hair makes them with the brows; here alone, two rows above
    for side in 'lr':
        hi, lo = st.rims[side]; a, b = hi[0, 0], hi[-1, 0]; c = person.CENTRES(X)[side]; s_ = np.sign(c[0])
        for top_, m, ln in ((1, 150, .0074), (0, 60, .0042)):
            xx = np.linspace(a + .0012, b - .001, m) + r.normal(0, .00018, m); q = on(hi if top_ else lo, xx) + [0, .0001 if top_ else -.0002, .0002]; u = (xx - c[0]) * s_ / (b - a) * 2; d = np.c_[s_ * (.60 * u + r.normal(0, .16, m)), np.full(m, .05 if top_ else -.45), np.full(m, -1.)]; L = ln * np.clip(r.normal(1, .18, m), .5, 1.3) * (1 - .4 * u * u * (u < 0)); D = nrm(d); P_ = [q]
            for i in range(4): D = nrm(D + np.array([0, .34 if top_ else -.10, 0])); P_.append(P_[-1] + D * (L / 4)[:, None])
            st.ribbon(np.array(P_), np.full(m, .00013), np.tile(dark * .55, (m, 1)), 'brow', lambda P: np.broadcast_to([0, .5, -1.], P.shape), root=1., bone='lid_' + side if top_ else 'head')


def shade(points, normals, solid, rays, dist, seed=2):
    """how much of the sky a point sees past hat, brow, nose and shoulders, 0..1, and how much of the upper sky alone"""
    from mathutils import Vector
    V = np.concatenate([m.V for m in solid]); F = np.concatenate([m.F + o for m, o in zip(solid, np.cumsum([0] + [len(m.V) for m in solid[:-1]]))]); t = g.bvh(V, F); u = (np.arange(rays) + .5) / rays; ph = np.pi * (1 + 5 ** .5) * np.arange(rays); r = np.sqrt(u); L = np.c_[r * np.cos(ph), r * np.sin(ph), np.sqrt(1 - u)]; out = np.ones(len(points))
    key, inv = np.unique(np.round(np.c_[points * 1000, normals * 3]).astype(int), axis=0, return_index=True, return_inverse=True)[1:]; inv = inv.ravel(); val = np.zeros(len(key))
    for i, j in enumerate(key):
        n = normals[j]; s = np.array([0, 1., 0]) if abs(n[1]) < .9 else np.array([1., 0, 0]); x = nrm(np.cross(s, n)[None])[0]; y = np.cross(n, x); D = L @ np.stack([x, y, n]); o = Vector(points[j] + n * .0008); val[i] = np.mean([t.ray_cast(o, Vector(d), dist)[0] is None for d in D])
    return val[inv]


def sub(m, keep):
    """Mesh.sub, with what belongs to the points of a head"""
    o = {q: getattr(m, q) for q in ('px', 'jaw', 'scalp') if hasattr(m, q)}; m = m.sub(keep); [setattr(m, q, v[m.idx]) for q, v in o.items()]; return m


def put_on(who, XH, F, w, hm, hf, fc, alt, face, scan, hands, under, man, k):
    """the rest of near.figure() for a figure with a fine head. hm: the skin of head and neck, cut to the hat"""
    fine = {**dict(burns=face['burns'] if 'burns' in face else 30, dark=face['hair'][0], light=face['hair'][1], share=face['hair'][2]), **scan['fine'], 'man': man, 'fc': fc, 'updo': face.get('updo')}; hm.W = person.lids(XH, hm.V, hm.W); hm = sub(hm, socket(hm, XH)); E = rims(hm, XH); hm.W = lids(hm, XH, E)
    st = near.Strands(hm, np.random.default_rng(face['seed'] % 97), None); st.rims = E; mean = (np.array(fine['dark']) * (1 - fine['share'] * .6) + np.array(fine['light']) * fine['share'] * .6) / .8
    near.haired(hm, mean, fine['burns'], .0030 if fine.get('crop') else .0014 if hf is not None or not man else .0045); st.skin = hm; groom(st, F, XH, fine, hf, fc.top, hm); near.inner(hm, XH, scan.get('mouth', 1.))
    hs = [near.curl(near.under_cuffs(w, near.scanhand(XH, None, s, cut=hands['cut']), s), s, hands.get('hang', near.HANG)) for s in ('_r', '_l')]; fl = Mesh.join([hm] + hs, 'skinhdf'); n = len(hm.V); hair_ = Mesh.join(st.parts, 'hairstrand')
    ball = eyeballs(XH); eye = [m for m in ball + tears(XH, F, st) + [mouth(XH, scan.get('mouth', 1.))]]; [g.tagged(m, 'eye') for m in eye]; film = [g.tagged(m, 'other') for m in dusk(XH, E, 1. if man else .72)]
    p = dict(X=XH, skin=fl, eyes=Mesh.join([m for m in eye if m.mat == 'eyehd']), hair=hair_, wet=[m for m in eye if m.mat == 'cornea'] + film, extra=[], wear=w, spare=alt, looks=near.looks_of(who), atlas=2048, centres=person.CENTRES(XH), match=who, hairgain=face.get('gain', 1.), scalp=np.r_[hm.scalp, np.zeros(len(fl.V) - n, bool)], fine=True, iris=fine.get('iris', 'brown'), **k)
    tree = near.KD(hm.V); j = np.array([hm.jaw[tree.find(tuple(v))[1]] for v in hair_.V]) * (np.round(hair_.C[:, 4] * 255) == g.TAGS.index('beard')); p['jaw'] = [np.r_[hm.jaw, np.zeros(len(fl.V) - n)], j]
    b_ = np.round(hair_.C[:, 4] * 255) == g.TAGS.index('beard'); hair_.C[b_, 4] = g.TAGS.index('moustache') / 255          # the plainer levels know no beard of their own: it is dyed with the moustache
    if under:
        p['under'] = under
        for m in w.out[under[0]:under[1]]: m.under = True
    sculpt.LAST['F'] = F; return p


def after(ms, p):
    """the shade of hat, brow, collar and hair on every point of the head, by rays, in place of the coarser one of the whole figure"""
    skin = next(m for m in ms if m.mat == 'skinhdf'); XH, C, hair_ = p['X'], p['centres'], p['hair']; worn = [m for m in ms if m is not skin]; up = (skin.V[:, 1] > 1.44) & (np.abs(skin.V[:, 0]) < .14); solid = worn + [skin, p['eyes']]
    N_ = skin.normals(); lid = skin.W[:, [BI['lid_l'], BI['lid_r']]].sum(1); ball = np.array([C['r'] if x > 0 else C['l'] for x in skin.V[:, 0]]); q = (.75 * np.clip(lid * 1.4, 0, 1) * (skin.V[:, 2] < ball[:, 2]))[:, None]; skin.N = nrm(N_ * (1 - q) + nrm(skin.V - ball) * q)          # a lid rolled shut faces out from the ball
    skin.C[up, 3] = shade(skin.V[up], skin.N[up], solid, 96, .30)
    if p['match'] == 'rider':          # worked out with the head upright: bent over the bars the nape comes out of the collar, and what was shut in there stood in the light dark red
        V = skin.V; k_ = sm(V[:, 1], 1.525, 1.550) * (1 - sm(V[:, 1], 1.64, 1.67)) * sm(V[:, 2], -.05, -.02) * (np.abs(V[:, 0]) < .12); skin.C[:, 3] = np.maximum(skin.C[:, 3], .62 * k_)
    e = p['eyes']; mth = np.abs(e.C[:, 3] - .3) < 1e-6          # the hollow of the mouth
    for sg in (1, -1): f = (e.V[:, 0] * sg > 0) & ~mth; c = C['r' if sg > 0 else 'l']; o = shade(c + np.array([[x, y, -.0125] for x in (-.004, 0, .004) for y in (-.003, 0, .003)]), np.tile([0, 0, -1.], (9, 1)), worn, 64, .30).mean(); e.C[f, 3] = o; print('   eye sees %.2f of the sky' % o); p.setdefault('sky', {})[sg] = o
    for m in p['wet']:
        if np.round(m.C[0, 4] * 255) == g.TAGS.index('eye'): f = m.V[:, 0] > 0; m.C[:, 0] = np.where(f, p['sky'][1], p['sky'][-1]); m.C[:, 3] = 0
    h = hair_; a = shade(h.V, h.N, worn + [skin], 24, .25); _, inv = np.unique(np.floor(h.V / .005).astype(int), axis=0, return_inverse=True); inv = inv.ravel(); mean = np.bincount(inv, a) / np.bincount(inv); h.C[:, 3] = np.maximum(.3 * a + .7 * mean[inv], np.where(np.round(h.C[:, 4] * 255) == g.TAGS.index('hair'), .48, .30)); h.mat = 'hairhd'
