"""The shared 66-bone rig: canonical rest joints, a person's own rest joints, and taking a scan out of its pose. numpy only.
Rest rotations are all identity and the clips turn bones only, so every person may have his own bone offsets; the legs keep the shared lengths so that feet meet the ground."""
import json, os, struct, numpy as np
from scan import ROOT


def glb(path):
    b = open(path, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; return json.loads(b[20:20 + n]), b[28 + n:]


def acc(g, bin, i):
    a = g['accessors'][i]; v = g['bufferViews'][a['bufferView']]; t = {5121: 'u1', 5123: 'u2', 5125: 'u4', 5126: 'f4'}[a['componentType']]; k = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4, 'MAT4': 16}[a['type']]
    return np.frombuffer(bin, t, a['count'] * k, v.get('byteOffset', 0) + a.get('byteOffset', 0)).reshape(-1, k)


_g, _ = glb(os.path.join(ROOT, 'public/models/near-workman.glb')); _j = _g['skins'][0]['joints']
BONES = [_g['nodes'][i]['name'] for i in _j]; BI = {b: i for i, b in enumerate(BONES)}; PARENT = [-1] * len(BONES)
for k, i in enumerate(_j):
    for c in _g['nodes'][i].get('children', []):
        if c in _j: PARENT[_j.index(c)] = k
CANON = np.zeros((len(BONES), 3))
for k in range(len(BONES)): CANON[k] = np.array(_g['nodes'][_j[k]].get('translation', [0, 0, 0])) + (CANON[PARENT[k]] if PARENT[k] >= 0 else 0)


def sm(x, a, b): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def unit(v): return v / np.linalg.norm(v, axis=-1, keepdims=True)
def kids(b): return [i for i in range(len(BONES)) if _under(i, BI[b])]
def _under(i, k):
    while i >= 0:
        if i == k: return True
        i = PARENT[i]
    return False


def align(a, b):
    a, b = unit(np.array(a, float)), unit(np.array(b, float)); v = np.cross(a, b); c = a @ b; K = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]]); return np.eye(3) + K + K @ K / (1 + c)


def frame(d, s): d = unit(d); s = unit(s - d * (s @ d)); return np.stack([d, s, np.cross(d, s)], 1)


class Pose:
    """J: joints seen in the scan (metres): pelvis neck head, and sh el wr kn1 kn4 hip kn an ba with _r _l. s: size against the rig"""
    def __init__(p, J, s):
        J = {k: np.array(v, float) for k, v in J.items()}; p.J, p.s = J, s; H = CANON.copy(); o = H[BI['pelvis']]; rel = lambda n: o + (J[n] - J['pelvis']) / s
        def move(b, to): H[kids(b)] += to - H[BI[b]]
        mid = lambda a, b: (H[BI[a]] + H[BI[b]]) / 2
        for i, b in enumerate(('spine_01', 'spine_02', 'spine_03')): H[BI[b]] = o + (rel('neck') - o) * (.16, .28, .40)[i]
        move('neck_01', rel('neck')); move('head', rel('head'))
        for q in '_r', '_l':
            move('clavicle' + q, rel('neck') + (rel('sh' + q) - rel('neck')) * [.15, .6, .5]); move('upperarm' + q, rel('sh' + q))
            for a, b, x, y in (('upperarm', 'lowerarm', 'sh', 'el'), ('lowerarm', 'hand', 'el', 'wr')): d = unit(CANON[BI[b + q]] - CANON[BI[a + q]]); move(b + q, H[BI[a + q]] + d * np.linalg.norm(J[y + q] - J[x + q]) / s)
            H[BI['forearm_twist' + q]] = mid('lowerarm' + q, 'hand' + q)
        p.H = H; p.A = np.zeros((len(BONES), 4, 4)); I = np.eye(3)
        def put(b, R, j, stretch=1., d=None):                               # rest (rig units) to scan (metres)
            S = I + (stretch - 1) * np.outer(d, d) if d is not None else I; A = np.eye(4); A[:3, :3] = R @ S * s; A[:3, 3] = j - A[:3, :3] @ H[BI[b]]
            for k in kids(b): p.A[k] = A
        put('pelvis', I, J['pelvis']); put('neck_01', I, J['neck']); put('head', I, J['head'])
        for q in '_r', '_l':
            Ra = I
            for a, b, x, y in (('upperarm', 'lowerarm', 'sh', 'el'), ('lowerarm', 'hand', 'el', 'wr')):
                d = H[BI[b + q]] - H[BI[a + q]]; Ra = align(Ra @ d, J[y + q] - J[x + q]) @ Ra; put(a + q, Ra, J[x + q])
            C = CANON; h = BI['hand' + q]; Rh = frame(J['mid' + q] - J['wr' + q], J['ind' + q] - J['pin' + q]) @ frame(C[BI['middle_01' + q]] - C[h], C[BI['index_01' + q]] - C[BI['pinky_01' + q]]).T
            put('hand' + q, Rh, J['wr' + q]); d = unit(J['wr' + q] - J['el' + q]); T = Rh @ Ra.T                                     # half of the hand's turn about the forearm goes to the twist bone
            w = np.array([T[2, 1] - T[1, 2], T[0, 2] - T[2, 0], T[1, 0] - T[0, 1]]) @ d; a = np.arctan2(w, np.trace(T) - 1 + 1e-9); p.twist = getattr(p, 'twist', {}); p.twist[q] = np.degrees(a)
            K = np.array([[0, -d[2], d[1]], [d[2], 0, -d[0]], [-d[1], d[0], 0]]); Rt = (I + np.sin(a / 2) * K + (1 - np.cos(a / 2)) * K @ K) @ Ra
            t = BI['forearm_twist' + q]; A = np.eye(4); A[:3, :3] = Rt * s; A[:3, 3] = (J['el' + q] + J['wr' + q]) / 2 - A[:3, :3] @ H[t]; p.A[t] = A
            Rl = I
            for a, b, x, y in (('thigh', 'calf', 'hip', 'kn'), ('calf', 'foot', 'kn', 'an')):
                d = H[BI[b + q]] - H[BI[a + q]]; L = np.linalg.norm(d); e = J[y + q] - J[x + q]; Rl = align(Rl @ d, e) @ Rl; put(a + q, Rl, J[x + q], np.linalg.norm(e) / s / L, d / L)
            d = H[BI['ball' + q]] - H[BI['foot' + q]]; put('foot' + q, align(Rl @ d, J['ba' + q] - J['an' + q]) @ Rl, J['an' + q])

    def rest(p, V, W, N=None):
        """scan pose to rest pose, the exact inverse of skinning: playing the scan's own pose gives the scan back"""
        M = np.einsum('ij,jkl->ikl', W, p.A); I = np.linalg.inv(M); V = np.einsum('ikl,il->ik', I, np.c_[V, np.ones(len(V))])[:, :3]
        return V if N is None else (V, unit(np.einsum('ilk,il->ik', M[:, :3, :3], N)))


class Clips:
    """clips of the raw file, to look at poses without a browser"""
    def __init__(c): c.g, c.b = glb(os.path.join(ROOT, 'artifacts/people/raw/clips.glb')); c.names = [a['name'] for a in c.g['animations']]
    def pose(c, H, name, u, scale=1.):
        a = c.g['animations'][c.names.index(name)]; R = [np.eye(3)] * len(BONES); P = CANON[0].copy()
        for ch in a['channels']:
            v = acc(c.g, c.b, a['samplers'][ch['sampler']]['output']); q = v[int(u * (len(v) - 1))].astype(float); n = c.g['nodes'][ch['target']['node']]['name']
            if ch['target']['path'] == 'translation': P = q
            elif n in BI:
                x, y, z, w = q / np.linalg.norm(q); R[BI[n]] = np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])
        G = np.zeros((len(BONES), 4, 4)); done = {}
        def world(i):
            if i in done: return done[i]
            L = np.eye(4); L[:3, :3] = R[i]; L[:3, 3] = P if i == 0 else H[i] - H[PARENT[i]]; done[i] = L if PARENT[i] < 0 else world(PARENT[i]) @ L; return done[i]
        for i in range(len(BONES)): T = np.eye(4); T[:3, 3] = -H[i]; G[i] = world(i) @ T
        return G


def skinned(G, V, W): return np.einsum('ij,jkl,il->ik', W, G, np.c_[V, np.ones(len(V))])[:, :3]
