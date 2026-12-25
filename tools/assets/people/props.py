"""Things people carry, as small unskinned GLBs. python props.py -> artifacts/people/raw/prop-<name>.glb, then tools/pack-glb.mjs.
Each file has one root node; its origin is where it is held (tray: middle of the underside), +Y up."""
import json, struct
import numpy as np
import mh
TAU = 2 * np.pi


class Part:
    def __init__(s, V, F, mat, col): s.V, s.F, s.mat, s.col, s.uv = np.asarray(V, float), np.asarray(F, int), mat, col, None


def lathe(prof, mat, col, seg=28, at=(0, 0, 0)):
    """turn a profile of (radius, height) points about the vertical through at; outer wall upwards, inner wall downwards"""
    a = np.arange(seg) * TAU / seg; at = np.asarray(at, float)
    V = np.concatenate([np.c_[np.sin(a) * r, np.full(seg, h), -np.cos(a) * r] for r, h in prof]) + at; F = []
    for i in range(len(prof) - 1):
        for j in range(seg):
            k = (j + 1) % seg; p, q, r, s = i * seg + j, i * seg + k, (i + 1) * seg + k, (i + 1) * seg + j; F += [(p, q, r), (p, r, s)]
    p = Part(V, F, mat, col); T = p.V[p.F] - at; n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])
    if (T[:, 0] * n).sum() < 0: p.F = p.F[:, ::-1]
    return p


def corners(p):
    """unshared corners with normals smoothed below 40 degrees and hard above"""
    T = p.V[p.F]; fn = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); ln = np.linalg.norm(fn, axis=1); ok = ln > 1e-12
    f, fn, un = p.F[ok], fn[ok], fn[ok] / ln[ok][:, None]; nn = np.zeros((len(f) * 3, 3)); inc = {}
    for c, v in enumerate(f.ravel()): inc.setdefault(v, []).append(c)
    for cs in inc.values():
        fi = np.array(cs) // 3; nn[cs] = ((un[fi] @ un[fi].T) > .766).astype(float) @ fn[fi]
    p.cuv = None if p.uv is None else p.uv[f].reshape(-1, 2)
    return p.V[f].reshape(-1, 3), nn / np.linalg.norm(nn, axis=1, keepdims=True)


def write(path, name, parts, extras):
    buf = bytearray(); views, acc = [], []
    def add(a, typ, ct, target, mm=False):
        while len(buf) % 4: buf.append(0)
        views.append(dict(buffer=0, byteOffset=len(buf), byteLength=a.nbytes, target=target)); buf.extend(a.tobytes())
        d = dict(bufferView=len(views) - 1, componentType=ct, count=len(a), type=typ)
        if mm: d.update(min=a.min(0).astype(float).tolist(), max=a.max(0).astype(float).tolist())
        acc.append(d); return len(acc) - 1
    mats = sorted({p.mat for p in parts}); prims = []
    for m in mats:
        V, N, C, Q = [], [], [], []
        for p in parts:
            if p.mat != m: continue
            v, n = corners(p); V.append(v); N.append(n); Q.append(v[:, [0, 2]] / .256 if p.cuv is None else p.cuv); C.append(np.tile(np.array(p.col, float), (len(v), 1)))
        V, N, C = np.concatenate(V), np.concatenate(N), np.concatenate(C)
        at = dict(_LOOK=add(np.zeros((len(V), 4), np.float32), 'VEC4', 5126, 34962), POSITION=add(V.astype(np.float32), 'VEC3', 5126, 34962, True), NORMAL=add(N.astype(np.float32), 'VEC3', 5126, 34962), TEXCOORD_0=add(np.concatenate(Q).astype(np.float32), 'VEC2', 5126, 34962), COLOR_0=add(C.astype(np.float32), 'VEC4', 5126, 34962))
        prims.append(dict(attributes=at, indices=add(np.arange(len(V)).astype(np.uint32), 'SCALAR', 5125, 34963), material=mats.index(m)))
    while len(buf) % 4: buf.append(0)
    g = dict(asset=dict(version='2.0', generator='paris-1896 tools/assets/people/props.py'), nodes=[dict(name=name, mesh=0, extras=extras)], scenes=[dict(nodes=[0])], scene=0,
             meshes=[dict(name=name, primitives=prims)], materials=[dict(name=m) for m in mats], accessors=acc, bufferViews=views, buffers=[dict(byteLength=len(buf))])
    j = json.dumps(g).encode(); j += b' ' * (-len(j) % 4)
    with open(path, 'wb') as f: f.write(struct.pack('<III', 0x46546C67, 2, 28 + len(j) + len(buf)) + struct.pack('<II', len(j), 0x4E4F534A) + j + struct.pack('<II', len(buf), 0x004E4942) + bytes(buf))
    print(path, mats, sum(acc[p['indices']]['count'] // 3 for p in prims), 'triangles')


GLASS, CHINA, METAL = (.80, .86, .82, 1.), (.62, .61, .57, 1.), (.60, .60, .61, 1.)


def bock(x, z, y0, fill=.80):
    """footed beer glass with a thick base, lager and a head"""
    at = (x, y0, z); lv = .052 + .085 * fill
    return [lathe([(.0005, 0), (.031, 0), (.032, .004), (.016, .012), (.012, .022), (.015, .032), (.027, .050), (.033, .080), (.0350, .150), (.0338, .1515), (.0325, .150), (.0308, .080), (.024, .052), (.0005, .044)], 'glassware', GLASS, 24, at),
            lathe([(.0005, .045), (.0235, .053), (.0302, .080), (.0312, lv), (.0005, lv)], 'beer', (.55, .24, .035, 1.), 24, at),
            lathe([(.0005, lv - .001), (.0313, lv), (.0322, lv + .014), (.026, lv + .019), (.0005, lv + .020)], 'china', (.72, .69, .60, 1.), 24, at)]


def saucer(x, z, y0):
    at = (x, y0, z)
    return [lathe([(.0005, 0), (.028, 0), (.030, .003), (.055, .011), (.064, .017), (.0645, .0185), (.063, .019), (.052, .0135), (.030, .0065), (.0005, .0055)], 'china', CHINA, 32, at)]


def cup(x, z, y0):
    at = np.array([x, y0 + .0055, z])
    o = [lathe([(.0005, 0), (.018, 0), (.019, .004), (.028, .020), (.034, .042), (.0365, .062), (.0355, .063), (.0340, .061), (.0315, .042), (.025, .020), (.0005, .008)], 'china', CHINA, 28, at),
         lathe([(.0005, .044), (.0320, .050), (.0005, .0502)], 'horn', (.020, .009, .004, 1.), 28, at)]
    t = np.linspace(-1.32, 1.32, 12); q = np.arange(6) * TAU / 6; C = np.c_[.031 + .021 * np.cos(t), .034 + .017 * np.sin(t), 0 * t]; V, F = [], []
    for k in range(12): V += [C[k] + np.array([np.cos(t[k]) * np.cos(a), np.sin(t[k]) * np.cos(a), 0]) * .003 + np.array([0, 0, .004 * np.sin(a)]) for a in q]
    for i in range(11):
        for j in range(6): k = (j + 1) % 6; F += [(i * 6 + j, i * 6 + k, (i + 1) * 6 + k), (i * 6 + j, (i + 1) * 6 + k, (i + 1) * 6 + j)]
    h = Part(np.array(V), F, 'china', CHINA); T = h.V[h.F]; mid = np.repeat(C, 6, 0)[h.F[:, 0]]
    if (np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]) * (T.mean(1) - mid)).sum() < 0: h.F = h.F[:, ::-1]
    h.V = h.V + at; return o + [h]


def tray():
    """round tray of silvered metal, 363 mm across: two bocks, a coffee on its saucer, a small glass on another"""
    t = .0022
    P = [lathe([(.0005, 0), (.160, 0), (.170, .003), (.176, .013), (.180, .016), (.1815, .0175), (.180, .019), (.1745, .0155), (.168, .0055), (.159, t), (.0005, t)], 'brass', METAL, 56)]
    P += bock(-.070, -.055, t) + bock(.035, -.090, t, .72) + saucer(.070, .045, t) + cup(.070, .045, t) + saucer(-.055, .070, t)
    at = (-.055, t, .070)
    P.append(lathe([(.0005, .0057), (.020, .0057), (.021, .010), (.024, .068), (.0232, .069), (.0222, .068), (.0195, .014), (.0005, .012)], 'glassware', GLASS, 20, at))
    P.append(lathe([(.0005, .0125), (.0190, .0145), (.0205, .040), (.0005, .040)], 'beer', (.30, .05, .02, 1.), 20, at)); return P


def basket():
    """oval wicker laundry basket with a bow handle, folded linen in it. Origin: the middle of the handle, where the hand closes"""
    wood, linen = (.42, .27, .13, 1.), (.50, .485, .45, 1.); y0, dx, seg = -.365, .055, 64; a = np.arange(seg) * TAU / seg; rows = 18; P = []
    def shell(inner):
        V, F = [], []
        for r in range(rows + 1):
            t = r / rows; w = (1 if r % 2 else -1) * np.cos(16 * a) * .0035 * (r < rows); g = .78 + .22 * t ** .7
            V.append(np.c_[dx + np.sin(a) * (.112 * g + w - .009 * inner), np.full(seg, y0 + .195 * t), -np.cos(a) * (.185 * g + w - .009 * inner)])
        for r in range(rows):
            for j in range(seg): k = (j + 1) % seg; p, q, u, v = r * seg + j, r * seg + k, (r + 1) * seg + k, (r + 1) * seg + j; F += [(p, q, u), (p, u, v)]
        p = Part(np.concatenate(V), F, 'straw', wood if not inner else (.22, .14, .07, .6)); T = p.V[p.F]; s = (np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]) * (T.mean(1) - [dx, y0 + .1, 0])).sum()
        if (s < 0) != inner: p.F = p.F[:, ::-1]
        return p
    def tube(C, r, mat, col, closed=False, q=6):
        C = np.asarray(C, float); n = len(C); t = np.roll(C, -1, 0) - np.roll(C, 1, 0) if closed else np.gradient(C, axis=0); t /= np.linalg.norm(t, axis=1, keepdims=True); up = np.array([1., .02, .01]); up = np.where(np.abs(t @ up)[:, None] > .9, [0, 1., 0], up)
        x = np.cross(t, up); x /= np.linalg.norm(x, axis=1, keepdims=True); y = np.cross(t, x); b = np.arange(q) * TAU / q; V = (C[:, None] + r * (np.cos(b)[None, :, None] * x[:, None] + np.sin(b)[None, :, None] * y[:, None])).reshape(-1, 3); F = []
        for i in range(n if closed else n - 1):
            for j in range(q): k = (j + 1) % q; u = (i + 1) % n; F += [(i * q + j, i * q + k, u * q + k), (i * q + j, u * q + k, u * q + j)]
        p = Part(V, F, mat, col); T = V[p.F]; mid = np.repeat(C, q, 0)[p.F[:, 0]]
        if (np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]) * (T.mean(1) - mid)).sum() < 0: p.F = p.F[:, ::-1]
        return p
    P += [shell(False), shell(True)]; ring = lambda rx, rz, y: np.c_[dx + np.sin(a) * rx, np.full(seg, y), -np.cos(a) * rz]
    P += [tube(ring(.111, .184, y0 + .197), .0085, 'straw', wood, True), tube(ring(.088, .145, y0 + .004), .007, 'straw', wood, True)]
    h = np.linspace(-1, 1, 41); arch = np.c_[dx * np.abs(h) ** 1.5, y0 + .19 + (.175) * (1 - np.abs(h) ** 2.6), h * .178]; P += [tube(arch + [o, 0, 0], .0065, 'straw', wood) for o in (-.005, .005)]
    V, F = [], []; m = 12                                                        # the linen: a crumpled heap
    for i in range(m + 1):
        r = i / m; f = 1 + .06 * np.sin(5 * a + 9 * r) * r; V.append(np.c_[dx + np.sin(a) * .100 * r * f, y0 + .175 + .058 * (1 - r ** 2.4) + .010 * r * np.sin(7 * a + 14 * r) + .006 * np.sin(11 * a - 21 * r) * r, -np.cos(a) * .172 * r * f])
    for i in range(m):
        for j in range(seg): k = (j + 1) % seg; F += [(i * seg + j, i * seg + k, (i + 1) * seg + k), (i * seg + j, (i + 1) * seg + k, (i + 1) * seg + j)]
    p = Part(np.concatenate(V), F, 'cloth_cotton', linen); T = p.V[p.F]
    if np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])[:, 1].sum() < 0: p.F = p.F[:, ::-1]
    return P + [p]


def pipe(C, r, mat, col, q=10):
    """round rod along points C, radius r (one or one per point), closed ends"""
    C = np.asarray(C, float); n = len(C); r = np.broadcast_to(r, n); t = np.gradient(C, axis=0); t /= np.linalg.norm(t, axis=1, keepdims=True); up = np.array([1., .02, .03]); x = np.cross(t, up); x /= np.linalg.norm(x, axis=1, keepdims=True); y = np.cross(t, x); b = np.arange(q) * TAU / q
    V = np.concatenate([(C[:, None] + r[:, None, None] * (np.cos(b)[None, :, None] * x[:, None] + np.sin(b)[None, :, None] * y[:, None])).reshape(-1, 3), C[[0, -1]]]); F = []
    for i in range(n - 1):
        for j in range(q): k = (j + 1) % q; F += [(i * q + j, i * q + k, (i + 1) * q + k), (i * q + j, (i + 1) * q + k, (i + 1) * q + j)]
    for j in range(q): k = (j + 1) % q; F += [(n * q, k, j), (n * q + 1, (n - 1) * q + j, (n - 1) * q + k)]
    p = Part(V, F, mat, col); T = V[p.F[:2 * q * (n - 1)]]; mid = np.repeat(np.repeat(np.arange(n - 1), q), 2)
    if (np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]) * (T.mean(1) - C[mid])).sum() < 0: p.F = p.F[:, ::-1]
    return p


def crook(y, r, back=1):
    a = np.linspace(0, np.pi * 1.05, 14); return np.c_[0 * a, y + r * np.sin(a), back * r * (1 - np.cos(a))]


def cane():
    """walking stick .88 m, bent handle running back from the hand. Origin: where the hand closes on the handle"""
    w = (.065, .030, .014, 1.); y = np.linspace(-.87, -.035, 10); return [pipe(np.r_[np.c_[0 * y, y, 0 * y - .035], crook(-.035, .035) + [0, 0, -.035]], np.r_[np.linspace(.0075, .0105, 10), np.full(14, .0108)], 'horn', w), pipe([[0, -.880, -.035], [0, -.868, -.035], [0, -.835, -.035]], .0088, 'brass', (.45, .33, .15, 1.))]


def umbrella():
    """open black umbrella 1.12 m across, eight ribs. Origin: where the fist closes on the stick"""
    top, R, sag = .95, .55, .215; P = []; seg, rings = 64, 10; a = np.arange(seg) * TAU / seg; V, F, W = [], [], []
    h = lambda t: top - sag * (1 - np.sqrt(1 - .80 * t ** 2)) / (1 - np.sqrt(.20))
    for i in range(rings + 1):
        t = i / rings; scal = np.abs(np.sin(4 * a)); V.append(np.c_[np.sin(a) * R * t * (1 - .085 * scal * t ** 2), h(t) + .020 * scal * t * (1 - t) - .004 * scal * t, -np.cos(a) * R * t * (1 - .085 * scal * t ** 2)])
    for i in range(rings):
        for j in range(seg): k = (j + 1) % seg; F += [(i * seg + j, i * seg + k, (i + 1) * seg + k), (i * seg + j, (i + 1) * seg + k, (i + 1) * seg + j)]
    V = np.concatenate(V); up = Part(V, F, 'cloth_cotton', (.020, .019, .019, 1.)); T = V[up.F]
    if np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])[:, 1].sum() < 0: up.F = up.F[:, ::-1]
    lo = Part(V - [0, .0015, 0], up.F[:, ::-1], 'cloth_cotton', (.013, .013, .013, .55)); P += [up, lo]; steel = (.05, .05, .052, 1.)
    for i in range(8):
        b = i * TAU / 8; e = np.array([np.sin(b), 0, -np.cos(b)]); t = np.linspace(.02, 1.015, 9); P.append(pipe(np.outer(R * t, e) + np.c_[0 * t, h(np.minimum(t, 1)) - .005, 0 * t], .0016, 'horn', steel, 5)); m = e * R * .5 + [0, h(.5) - .006, 0]; P.append(pipe([[0, top - .20, 0], m * .5 + np.array([0, (top - .20) * .5, 0]), m], .0014, 'horn', steel, 5))
    P += [pipe([[0, -.10, 0], [0, .3, 0], [0, top + .055, 0]], .0085, 'horn', (.05, .028, .016, 1.)), lathe([(.0005, top - .23), (.012, top - .23), (.012, top - .185), (.0005, top - .185)], 'horn', steel, 12), pipe(np.r_[[[0, .09, 0], [0, 0, 0]], crook(0, .028) * [1, -1, 1] - [0, .10, 0]], .0115, 'horn', (.16, .085, .035, 1.))]
    c, n = np.cos(.09), np.sin(.09); L = np.array([[c, -n, 0], [n, c, 0], [0, 0, 1.]]) @ np.array([[1., 0, 0], [0, c, -n], [0, n, c]])          # the stick leans a little in over the head
    for p in P: p.V = p.V @ L.T
    return P


def cigarette():
    """caporal cigarette 70 mm. Origin: between the fingers; the mouth end is +Z, the lit end -Z"""
    return [pipe([[0, 0, .032], [0, 0, 0], [0, 0, -.033]], .0038, 'china', (.62, .60, .54, 1.)), pipe([[0, 0, -.033], [0, 0, -.036], [0, 0, -.039]], [.0038, .0037, .0028], 'horn', (.20, .17, .15, 1.))]


def newspaper():
    """open newspaper, two pages 300 x 430 mm seen from each side, bent at the fold and drooping at the corners. Origin: middle of the sheet; the reader is at +Z"""
    nx, ny = 24, 14; u, v = np.meshgrid(np.linspace(-1, 1, nx + 1), np.linspace(-1, 1, ny + 1)); x = u * .292; z = .050 * (1 - np.abs(u)) ** 1.6 * -1 + .012 * np.sin(3 * u + 1.2) + .010 * np.sin(4.2 * v + 2 * u) * np.abs(u) + .018 * np.clip(v, 0, 1) ** 2 * np.abs(u); y = v * .215 - .010 * np.abs(u) ** 2 * np.clip(v, 0, 1); V = np.stack([x, y, z], -1).reshape(-1, 3); F = []
    for i in range(ny):
        for j in range(nx): p, q = i * (nx + 1) + j, i * (nx + 1) + j + 1; r, s = q + nx + 1, p + nx + 1; F += [(p, q, r), (p, r, s)]
    U = np.stack([(u + 1) / 2, .5 * (1 - (v + 1) / 2)], -1).reshape(-1, 2); a = Part(V, F, 'newsprint', (1., 1., 1., 1.)); a.uv = U * [1, 1] + [0, .5]; b = Part(V - [0, 0, .0012], a.F[:, ::-1], 'newsprint', (1., 1., 1., 1.)); b.uv = np.c_[1 - U[:, 0], U[:, 1]]; return [a, b]


def print_paper():
    """public/tex/people-newsprint/c.webp: outside (top half: back page and front page) and inside of the sheet, set in lines of grey that are not meant to be read"""
    import os
    from PIL import Image, ImageDraw, ImageFont, ImageFilter
    W, Hh = 1024, 768; im = Image.new('RGB', (W, 2 * Hh), (196, 188, 168)); d = ImageDraw.Draw(im); r = np.random.default_rng(1896)
    for page in range(4):
        x0, y0 = (page % 2) * 512 + 22, (page // 2) * Hh + 22; w, h = 468, Hh - 44; y = y0
        if page == 1:
            f = ImageFont.truetype('/System/Library/Fonts/Supplemental/Times New Roman Bold.ttf', 56); t = 'Le Petit Journal'; k = d.textlength(t, font=f); d.text((x0 + (w - k) / 2, y), t, font=f, fill=(34, 32, 30)); y += 74; f = ImageFont.truetype('/System/Library/Fonts/Supplemental/Times New Roman.ttf', 15); t = 'MARDI 26 MAI 1896'; d.text((x0 + (w - d.textlength(t, font=f)) / 2, y), t, font=f, fill=(50, 47, 44)); y += 20; d.line((x0, y, x0 + w, y), fill=(60, 56, 52)); y += 6
        cw = w / 5
        for c in range(5):
            yy = y + 3; cx = x0 + c * cw
            if c: d.line((cx - 3, y, cx - 3, y0 + h), fill=(120, 113, 102))
            while yy < y0 + h - 4:
                if r.random() < .035: yy += 5; d.rectangle((cx + 10, yy, cx + cw - 18, yy + 4), fill=(52, 49, 46)); yy += 11; continue
                xx = cx + (6 if r.random() < .12 else 0); end = cx + cw - 7 - (r.random() * 45 if r.random() < .12 else 0)
                while xx < end: l = min(r.uniform(4, 15), end - xx); g_ = int(r.uniform(88, 122)); d.rectangle((xx, yy, xx + l, yy + 1.6), fill=(g_, g_ - 4, g_ - 10)); xx += l + 2.5
                yy += 4.6
    o = mh.ROOT + '/public/tex/people-newsprint'; os.makedirs(o, exist_ok=True); im.filter(ImageFilter.GaussianBlur(.5)).resize((768, 1152), 3).save(o + '/c.webp', quality=60)


def held(way, out, down, clip, side='_r', turn=None):
    """upright in the world when the hand is as the clip sets it (way: where fingers point, where the palm faces)"""
    import clips as c
    d0, n0 = c.PALM[side]; q = c.quat(c.aim(np.asarray(way[0], float), np.asarray(way[1], float), d0, n0).T[None])[0]; return dict(bone='hand' + side, position=[round(float(x), 4) for x in d0 * out + n0 * down], quaternion=[round(float(x), 4) for x in q], clips=clip)


def level(clip, out, down, bone='hand_l'):
    """mean rotation that keeps a hanging thing upright in this clip, held out along the fingers and down from the palm"""
    import clips as c, motion
    d0, n0 = c.PALM['_l']; G = motion.C[clip]['A'].G[:, mh.BI[bone]]; U, _, Vt = np.linalg.svd(G.sum(0)); q = c.quat((U @ Vt).T[None])[0]; return dict(bone=bone, position=[round(float(x), 4) for x in d0 * out + n0 * down], quaternion=[round(float(x), 4) for x in q])


def hold():
    """where the tray hangs in hand_l, read from the clips so that it rides level"""
    import clips as c, motion
    motion.main(); d0, n0 = c.PALM['_l']; h = mh.BI['hand_l']; q = {}
    for k in ('waiter_walk_tray', 'waiter_serve'):
        G = motion.C[k]['A'].G[:, h]; U, _, Vt = np.linalg.svd(G.sum(0)); R = U @ Vt; q[k] = c.quat(R.T[None])[0]
        first = c.mat(q['waiter_walk_tray'][None])[0]; tilt = np.degrees(np.arccos(np.clip((G @ first)[:, 1, 1], -1, 1))).max(); print('%s: tray tilts at most %.1f degrees, palm normal up at least %.3f' % (k, tilt, (G @ n0)[:, 1].min()))
    return dict(bone='hand_l', position=[round(float(x), 4) for x in d0 * .085 + n0 * .026], quaternion=[round(float(x), 4) for x in q['waiter_walk_tray']])


if __name__ == '__main__':
    ex = dict(hold=hold()); print(ex); write(mh.ROOT + '/artifacts/people/raw/prop-tray.glb', 'people-tray', tray(), ex)
    ex = dict(hold=level('walk_woman', .075, .022)); print(ex); write(mh.ROOT + '/artifacts/people/raw/prop-basket.glb', 'people-basket', basket(), ex)
    import clips as c, motion
    def out(n, parts, h): print(n, h); write(mh.ROOT + f'/artifacts/people/raw/prop-{n}.glb', 'people-' + n, parts, dict(hold=h))
    out('cane', cane(), held(motion.CANE, .075, .030, ['walk_cane'])); out('umbrella', umbrella(), held(motion.UMBRELLA, .080, .030, ['walk_umbrella', 'walk_umbrella_woman']))
    A = motion.C['sit_smoke']['A']; J = A.fk(); h, i2, m2, i3, m3 = (mh.BI[b] for b in ('hand_r', 'index_02_r', 'middle_02_r', 'index_03_r', 'middle_03_r')); G = A.G[0, h]; p = G.T @ ((J[0, i2] + J[0, m2] + J[0, i3] + J[0, m3]) / 4 - J[0, h]); d0, n0 = c.PALM['_r']
    out('cigarette', cigarette(), dict(bone='hand_r', position=[round(float(x), 4) for x in p], quaternion=[round(float(x), 4) for x in c.quat(c.aim(n0, d0, np.array([0, 0, 1.]), np.array([0, 1., 0]))[None])[0]], clips=['sit_smoke']))
    A = motion.C['read_paper']['A']; J = A.fk(); b = mh.BI['spine_03']; mid = (J[:, mh.BI['hand_l']] + J[:, mh.BI['hand_r']]).mean(0) / 2 + [0, .10, -.098]; G = A.G.mean(0)[b]; u, _, v = np.linalg.svd(G); G = u @ v
    out('newspaper', newspaper(), dict(bone='spine_03', position=[round(float(x), 4) for x in G.T @ (mid - J[:, b].mean(0))], quaternion=[round(float(x), 4) for x in c.quat((G.T @ mh.rotm([1, 0, 0], -.30))[None])[0]], clips=['read_paper'])); print_paper()
