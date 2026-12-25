"""MakeHuman base mesh, targets, fitted parts and the shared rig, in numpy only.

Frame everywhere: metres, +Y up, front -Z, the person's right hand +X.
Data: raw/people/mpfb2 (assets CC0) and raw/people/packs (CC0 packs). No MakeHuman code is used.
"""
import gzip, json, os, re
import numpy as np
from functools import lru_cache

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '../../..'))
RAW = os.path.join(ROOT, 'raw/people')
DATA = os.path.join(RAW, 'mpfb2/src/mpfb/data')
PACKS = os.path.join(RAW, 'packs')
FLIP = np.array([-1., 1., -1.])


# ---------------------------------------------------------------- files
def read_obj(path):
    """Vertices, uvs, and per group lists of faces [(vi..),(ti..)]"""
    V, T, G, g = [], [], {}, 'body'
    for l in open(path, encoding='utf8', errors='replace'):
        if l.startswith('v '): V.append([float(x) for x in l.split()[1:4]])
        elif l.startswith('vt '): T.append([float(x) for x in l.split()[1:3]])
        elif l.startswith('g '): g = l[2:].strip()
        elif l.startswith('f '):
            c = [p.split('/') for p in l.split()[1:]]
            vi = [int(p[0]) - 1 for p in c]
            ti = [int(p[1]) - 1 if len(p) > 1 and p[1] else 0 for p in c]
            G.setdefault(g, []).append((vi, ti))
    return np.array(V), np.array(T or [[0, 0]]), G


@lru_cache(None)
def base():
    return read_obj(os.path.join(DATA, '3dobjs/base.obj'))


@lru_cache(None)
def target(name):
    p = os.path.join(DATA, 'targets', name + '.target.gz')
    if os.path.exists(p): f = gzip.open(p, 'rt')
    else: f = open(os.path.join(PACKS, 'hands01/targets', name + '.target'))
    i, d = [], []
    for l in f:
        if l[0] in '#"\n' or not l.strip(): continue
        a = l.split(); i.append(int(a[0])); d.append([float(x) for x in a[1:4]])
    return np.array(i, int), np.array(d).reshape(-1, 3)


# ---------------------------------------------------------------- body
def _tri(x, names, at):
    """piecewise linear weights of the named stops"""
    w = {n: 0. for n in names}
    x = min(max(x, at[0]), at[-1])
    for a, b, na, nb in zip(at, at[1:], names, names[1:]):
        if a <= x <= b:
            t = (x - a) / (b - a); w[na] += 1 - t; w[nb] += t; break
    return {k: v for k, v in w.items() if v > 1e-4}


def macro(gender=1., age=30., muscle=.5, weight=.5):
    """gender 1 = male; age in years; returns {target: weight}"""
    out = {}
    G = _tri(gender, ['female', 'male'], [0, 1])
    A = _tri(age, ['child', 'young', 'old'], [10, 25, 80])
    M = _tri(muscle, ['minmuscle', 'averagemuscle', 'maxmuscle'], [0, .5, 1])
    W = _tri(weight, ['minweight', 'averageweight', 'maxweight'], [0, .5, 1])
    for g, wg in G.items():
        for a, wa in A.items():
            out[f'macrodetails/caucasian-{g}-{a}'] = wg * wa
            for m, wm in M.items():
                for w, ww in W.items():
                    out[f'macrodetails/universal-{g}-{a}-{m}-{w}'] = wg * wa * wm * ww
                    if g == 'male' or a != 'child' or True:
                        out[f'macrodetails/proportions/{g}-{a}-{m}-{w}-idealproportions'] = .35 * wg * wa * wm * ww
    return out


def both(name, v):
    """expand a left target to both sides"""
    d, n = name.rsplit('/', 1)
    if n.startswith('l-'): return {name: v, f'{d}/r-{n[2:]}': v}
    if n.startswith('l_'): return {name: v, f'{d}/r_{n[2:]}': v}
    return {name: v}


def shape(targets):
    """body vertices in MakeHuman units and frame"""
    V = base()[0].copy()
    for n, w in targets.items():
        try: i, d = target(n)
        except FileNotFoundError:
            if 'proportions' in n: continue
            raise
        V[i] += d * w
    return V


# ---------------------------------------------------------------- rig
@lru_cache(None)
def _rigfile():
    return json.load(open(os.path.join(DATA, 'rigs/standard/rig.game_engine.json')))


SKIRT = [f'skirt_{s}_0{k}' for s in 'fblr' for k in (1, 2)]


LOOKING = ['eye_l', 'eye_r', 'lid_l', 'lid_r']          # each person's file puts these at his own eyes; the clips only turn them


def _order():
    r = _rigfile(); out = ['pelvis']
    def kids(b):
        ks = [k for k in r if r[k]['parent'] == b]
        ks.sort(key=lambda k: ('spine' not in k and 'neck' not in k and 'head' != k, k[-1] == 'r', k))
        for k in ks: out.append(k); kids(k)
        if b.startswith('lowerarm'): out.append('forearm_twist' + b[-2:])
    kids('pelvis')
    return out + SKIRT + LOOKING




BONES = _order()
BI = {b: i for i, b in enumerate(BONES)}


def parent_name(b):
    if b == 'pelvis': return None
    if b.startswith('forearm_twist'): return 'lowerarm' + b[-2:]
    if b in LOOKING: return 'head'
    if b.startswith('skirt'): return 'pelvis' if b.endswith('1') else b[:-1] + '1'
    return _rigfile()[b]['parent']


PARENT = [(-1 if parent_name(b) is None else BI[parent_name(b)]) for b in BONES]
CUBES = json.load(open(os.path.join(DATA, 'mesh_metadata/basemesh_vertex_groups.json')))


def joints(V):
    """head and tail of every body bone, from the joint cubes"""
    H, T = np.zeros((len(BONES), 3)), np.zeros((len(BONES), 3))
    def at(h):
        if h['strategy'] == 'MEAN': return V[h['vertex_indices']].mean(0)
        a, b = CUBES[h['cube_name']][0]; return V[a:b + 1].mean(0)
    for b, d in _rigfile().items():
        if b == 'Root': continue
        H[BI[b]], T[BI[b]] = at(d['head']), at(d['tail'])
    for s in '_l', '_r':
        a = BI['lowerarm' + s]; t = BI['forearm_twist' + s]
        H[t], T[t] = (H[a] + T[a]) / 2, T[a]
    # skirt bones hang from the hip line; sides use the thigh joints
    pl, pr = H[BI['thigh_l']], H[BI['thigh_r']]
    c = (pl + pr) / 2; up = (H[BI['spine_01']] - c); leg = H[BI['calf_l']][1] - pl[1]
    rt = (pr - pl) / np.linalg.norm(pr - pl); fw = np.cross(up, rt); fw /= np.linalg.norm(fw)
    if fw[2] < 0 and V is not None and MHFRAME[0]: fw = -fw
    r = np.linalg.norm(pr - pl) * .5
    for s, d in (('f', fw * r * 1.0), ('b', -fw * r * 1.1), ('l', -rt * r * 1.5), ('r', rt * r * 1.5)):
        a, b = BI[f'skirt_{s}_01'], BI[f'skirt_{s}_02']
        H[a] = c + d; T[a] = H[b] = c + d * 1.15 + [0, leg, 0]; T[b] = c + d * 1.3 + [0, leg * 1.95, 0]
    for b in LOOKING: H[BI[b]], T[BI[b]] = H[BI['head']], T[BI['head']]
    return H, T


MHFRAME = [True]


def rotm(axis, a):
    axis = np.asarray(axis, float); axis = axis / np.linalg.norm(axis)
    K = np.array([[0, -axis[2], axis[1]], [axis[2], 0, -axis[0]], [-axis[1], axis[0], 0]])
    return np.eye(3) + np.sin(a) * K + (1 - np.cos(a)) * K @ K


def align(a, b):
    a = a / np.linalg.norm(a); b = b / np.linalg.norm(b); v = np.cross(a, b); s = np.linalg.norm(v)
    if s < 1e-9: return np.eye(3)
    return rotm(v / s, np.arctan2(s, a @ b))


@lru_cache(None)
def weights():
    """dense weights of all 19158 base vertices, twist bones split along the forearm"""
    w = json.load(open(os.path.join(DATA, 'rigs/standard/weights.game_engine.json')))['weights']
    n = len(base()[0]); W = np.zeros((n, len(BONES)), np.float32)
    for b, l in w.items():
        if b == 'Root' or not l: continue
        a = np.array(l); W[a[:, 0].astype(int), BI[b]] += a[:, 1]
    V = shape(macro()); H, T = joints(V)
    for s in '_l', '_r':
        a, t = BI['lowerarm' + s], BI['forearm_twist' + s]
        d = T[a] - H[a]; u = np.clip(((V - H[a]) @ d) / (d @ d), 0, 1)
        k = np.clip((u - .25) / .7, 0, 1); k = k * k * (3 - 2 * k)
        W[:, t] = W[:, a] * k; W[:, a] *= 1 - k
    s = W.sum(1, keepdims=True); s[s == 0] = 1
    return W / s


FINGERS = ['thumb', 'index', 'middle', 'ring', 'pinky']


@lru_cache(None)
def standard():
    """The shared skeleton. Returns dict: H,T (rest joints in our frame, metres), Q (world rotation
    from MakeHuman's A pose to our rest pose, MakeHuman frame), H0,T0 (joints in the A pose, MH frame/units)."""
    V = shape(macro(1, 32, .5, .5)); H0, T0 = joints(V)
    for s in '_l', '_r':                                    # sloping shoulders of the period: joints 9% nearer the spine, a little lower
        c = BI['clavicle' + s]; d = (T0[c] - H0[c]) * [-.10, 0, 0] + [0, -.06, 0]; T0[c] += d
        for i, b in enumerate(BONES):
            k = i
            while PARENT[k] >= 0 and k != c: k = PARENT[k]
            if k == c and i != c: H0[i] += d; T0[i] += d
    n = len(BONES); Q = np.repeat(np.eye(3)[None], n, 0)
    L = {}
    for side, sx in (('_l', 1), ('_r', -1)):   # MH frame: left is +x, front +z
        ua, la, hd = BI['upperarm' + side], BI['lowerarm' + side], BI['hand' + side]
        du = T0[ua] - H0[ua]; want = np.array([sx * np.sin(np.radians(17)), -np.cos(np.radians(17)), -.05])
        Qu = align(du, want)
        dl = Qu @ (T0[la] - H0[la]); wl = np.array([sx * .16, -1, .27])
        Ql = align(dl, wl) @ Qu
        # palm normal in A pose: index/pinky knuckles and wrist
        i1, p1 = H0[BI['index_01' + side]], H0[BI['pinky_01' + side]]
        nrm = np.cross(i1 - H0[hd], p1 - H0[hd]) * sx      # towards the back of the hand or palm
        dh = Ql @ (T0[hd] - H0[hd]); wh = np.array([sx * .07, -1, .22])
        Qh = align(dh, wh) @ Ql
        ax = wh / np.linalg.norm(wh); m = Qh @ nrm; m -= ax * (m @ ax); m /= np.linalg.norm(m)
        # knuckle line should run front to back, thumb forward and a little in
        k = Qh @ (i1 - p1); k -= ax * (k @ ax); k /= np.linalg.norm(k)
        kw = np.array([-sx * .35, 0, 1.]); kw -= ax * (kw @ ax); kw /= np.linalg.norm(kw)
        Rt = align(k, kw); ang = np.arctan2(np.cross(k, kw) @ ax, k @ kw)
        Qh = rotm(ax, ang) @ Qh
        Q[ua], Q[la], Q[hd] = Qu, rotm(wl, ang * .12) @ Ql, Qh
        Q[BI['forearm_twist' + side]] = rotm(wl, ang * .72) @ Ql
        L[side] = ang
        for f in FINGERS:
            prev = Qh
            for j, a in enumerate({'thumb': (4, 10, 10)}.get(f, (17, 24, 15))):
                b = BI[f'{f}_0{j+1}{side}']; d = prev @ (T0[b] - H0[b]); d /= np.linalg.norm(d)
                pn = Qh @ nrm; pn = pn / np.linalg.norm(pn)
                flex = np.cross(d, -pn if FLEXSIGN[0] < 0 else pn)
                extra = {'index': -4, 'middle': 0, 'ring': 3, 'pinky': 5, 'thumb': 0}[f] if j < 2 else 0
                prev = rotm(flex, np.radians(a + extra)) @ prev; Q[b] = prev
        th, ca, ft, bl = (BI[x + side] for x in ('thigh', 'calf', 'foot', 'ball'))
        d = T0[th] - H0[th]; Qt = align(d, np.array([sx * .02, -1, .015])); Q[th] = Qt
        d = T0[ca] - H0[ca]; Q[ca] = align(d, np.array([sx * .015, -1, -.035]))
    # rest joints by forward kinematics, in MH frame
    H, T = np.zeros((n, 3)), np.zeros((n, 3))
    for i in range(n):
        p = PARENT[i]
        H[i] = H0[i] if p < 0 else H[p] + Q[p] @ (H0[i] - H0[p])
        T[i] = H[i] + Q[i] @ (T0[i] - H0[i])
    X = skin(V, H0, H, Q, np.ones(n), T0)
    sole = X[:13380][:, 1].min(); s = .1 * 1.75 / ((X[:13380][:, 1].max() - sole) * .1)
    f = lambda P: (P - [0, sole, 0]) * s * FLIP + [0, .022, 0]     # boots lift the sole 22 mm
    MHFRAME[0] = True
    return dict(H=f(H), T=f(T), Q=Q, H0=H0, T0=T0, s=s, angle=L)


FLEXSIGN = [-1]


def skin(V, Hp, Hs, R, stretch, Tp, W=None):
    """linear blend: each bone maps p -> Hs + R S (p - Hp), S stretches along the bone's own line"""
    W = weights() if W is None else W
    out = np.zeros_like(V)
    for b in range(len(BONES)):
        w = W[:, b]; k = np.nonzero(w > 1e-5)[0]
        if not len(k): continue
        d = V[k] - Hp[b]; ax = Tp[b] - Hp[b]; ax = ax / np.linalg.norm(ax)
        d = d + np.outer(d @ ax, ax) * (stretch[b] - 1)
        out[k] += w[k, None] * (Hs[b] + d @ R[b].T)
    return out


def body(targets):
    """a person's vertices on the shared rig, rest pose, our frame. Returns V (19158,3)."""
    S = standard(); V = shape(targets); H, T = joints(V)
    k = (S['H0'][BI['neck_01']] - S['H0'][BI['foot_l']])[1] / (H[BI['neck_01']] - H[BI['foot_l']])[1]
    V, H, T = V * k, H * k, T * k
    n = len(BONES); R = np.zeros((n, 3, 3)); st = np.ones(n)
    Hs = S['H'] ; toMH = lambda P: (P - [0, .022, 0]) * FLIP / S['s']
    for i in range(n):
        a, b = T[i] - H[i], S['T0'][i] - S['H0'][i]
        R[i] = S['Q'][i] @ (align(a, b) if not BONES[i] in ('head', 'pelvis') else np.eye(3))
        st[i] = np.linalg.norm(b) / np.linalg.norm(a) if BONES[i] not in ('head', 'pelvis') else 1
    X = skin(V, H, toMH(Hs), R, st, T)
    X = X * S['s'] * FLIP
    X[:, 1] += .022
    return X


# ---------------------------------------------------------------- fitted parts (.mhclo)
def fitted(path, X):
    """Fit a CC0 .mhclo part to the *unposed* or posed base vertices X. Returns V, groups, uv, ref, bary"""
    ref, w, off, sc, obj = [], [], [], {}, None
    on = False
    for l in open(path, encoding='utf8', errors='replace'):
        a = l.split()
        if not a or l[0] == '#': continue
        if a[0] == 'verts': on = True; continue
        if a[0] in ('weights', 'delete_verts', 'material'): on = False if a[0] != 'material' else on
        if a[0] == 'obj_file': obj = a[1]
        if a[0].endswith('_scale') and len(a) == 4: sc[a[0][0]] = (int(a[1]), int(a[2]), float(a[3]))
        if on and re.match(r'^\d', a[0]):
            if len(a) == 1: ref.append([int(a[0])] * 3); w.append([1, 0, 0]); off.append([0, 0, 0])
            elif len(a) >= 9:
                ref.append([int(x) for x in a[:3]]); w.append([float(x) for x in a[3:6]]); off.append([float(x) for x in a[6:9]])
    ref, w, off = np.array(ref), np.array(w), np.array(off)
    s = np.ones(3)
    for j, c in enumerate('xyz'):
        if c in sc: a, b, d = sc[c]; s[j] = abs(X[a, j] - X[b, j]) / d
    P = np.einsum('ijk,ij->ik', X[ref], w) + off * s * FLIP
    _, T, G = read_obj(os.path.join(os.path.dirname(path), obj))
    return P, T, G, ref, w


# ---------------------------------------------------------------- meshes
class Mesh:
    """Triangles with one uv per vertex (split at uv seams), dense skin weights, colour and material."""
    def __init__(s, V, F, uv=None, W=None, C=None, mat='cloth_wool', N=None, name=''):
        s.V = np.asarray(V, float); s.F = np.asarray(F, int).reshape(-1, 3); n = len(s.V)
        s.uv = np.zeros((n, 2)) if uv is None else np.asarray(uv, float)
        s.W = np.zeros((n, len(BONES)), np.float32) if W is None else np.asarray(W, np.float32)
        s.C = np.ones((n, 4)) if C is None else np.asarray(C, float); s.mat = mat; s.N = N; s.name = name

    def normals(s, weld=True):
        fn = np.cross(s.V[s.F[:, 1]] - s.V[s.F[:, 0]], s.V[s.F[:, 2]] - s.V[s.F[:, 0]])
        if weld:
            _, inv = np.unique(np.round(s.V, 5), axis=0, return_inverse=True); inv = inv.ravel()
        else: inv = np.arange(len(s.V))
        N = np.zeros((inv.max() + 1, 3))
        for k in range(3): np.add.at(N, inv[s.F[:, k]], fn)
        l = np.linalg.norm(N, axis=1, keepdims=True); l[l == 0] = 1
        return (N / l)[inv]

    def sub(s, keep):
        """keep triangles by mask, drop unused vertices"""
        F = s.F[keep]; u, inv = np.unique(F, return_inverse=True)
        m = Mesh(s.V[u], inv.reshape(-1, 3), s.uv[u], s.W[u], s.C[u], s.mat, None if s.N is None else s.N[u], s.name)
        m.idx = u; [setattr(m, k, getattr(s, k)) for k in ('bare', 'under', 'thin') if hasattr(s, k)]; return m

    def copy(s):
        return Mesh(s.V.copy(), s.F.copy(), s.uv.copy(), s.W.copy(), s.C.copy(), s.mat, None if s.N is None else s.N.copy(), s.name)

    @staticmethod
    def join(ms, mat=None):
        ms = [m for m in ms if len(m.F)]; o = np.cumsum([0] + [len(m.V) for m in ms])
        wide = max(m.C.shape[1] for m in ms)
        for m in ms:
            if m.C.shape[1] < wide: k = m.C.shape[1]; m.C = np.c_[m.C, np.zeros((len(m.V), wide - k))]; m.C[:, 8:] = -1
        N = None if any(m.N is None for m in ms) else np.concatenate([m.N for m in ms])
        return Mesh(np.concatenate([m.V for m in ms]), np.concatenate([m.F + k for m, k in zip(ms, o)]),
                    np.concatenate([m.uv for m in ms]), np.concatenate([m.W for m in ms]),
                    np.concatenate([m.C for m in ms]), mat or ms[0].mat, N, ms[0].name)


def faces_to_mesh(X, T, faces, W=None, mat='skin'):
    """obj faces to a Mesh, splitting vertices at uv seams. mesh.src = base vertex index"""
    key, V, U, S, F = {}, [], [], [], []
    for vi, ti in faces:
        q = []
        for v, t in zip(vi, ti):
            k = (v, t)
            if k not in key: key[k] = len(V); V.append(X[v]); U.append(T[t]); S.append(v)
            q.append(key[k])
        for j in range(1, len(q) - 1): F.append([q[0], q[j], q[j + 1]])
    m = Mesh(V, F, U, None if W is None else W[S], mat=mat); m.src = np.array(S); return m


def bodypart(X, group='body', test=None):
    """part of the base mesh; test(vertex indices) -> bool array selects vertices, faces need all"""
    _, T, G = base()
    f = [x for g in G if g.startswith(group) for x in G[g]]
    if test is not None:
        ok = test(np.arange(len(X))); f = [x for x in f if all(ok[x[0]])]
    return faces_to_mesh(X, T, f, weights())
