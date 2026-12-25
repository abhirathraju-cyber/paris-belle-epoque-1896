"""The king's body for the statue: MakeHuman's CC0 figure, strong, in the pose of Dupaty and Cortot's marble. Writes an obj in the horse's frame.
python3 tools/assets/places/king.py raw/places/king.obj"""
import sys, os, json, numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../people')); import mh
B, P = mh.BI, mh.PARENT; S = mh.standard(); H, T = S['H'], S['T']; n = len(mh.BONES); X = mh.body(mh.macro(1, 30, .92, .52)); N = lambda v: np.array(v, float) / np.linalg.norm(v)
AIM = {  # directions in the world: x his right, y up, -z forward
    'thigh_r': (.52, -.42, -.76), 'thigh_l': (-.52, -.42, -.76), 'calf_r': (-.02, -1, .10), 'calf_l': (.02, -1, .10), 'foot_r': (.12, -.5, -1), 'foot_l': (-.12, -.5, -1),
    'clavicle_r': (.95, .22, -.28), 'upperarm_r': (.62, -.02, -.78), 'lowerarm_r': (.42, .1, -.9), 'hand_r': (.4, .02, -.92),
    'upperarm_l': (-.3, -.93, .12), 'lowerarm_l': (.42, .02, -.86), 'hand_l': (.62, .02, -.7)}
TWIST = {'lowerarm_r': 40, 'hand_r': 95, 'hand_l': 20}      # degrees about the bone itself
LEAN = {'spine_01': (1, 0, 0, 4), 'spine_03': (1, 0, 0, -2), 'neck_01': (0, 1, 0, 6), 'head': (0, 1, 0, 14)}
CURL = {'l': (48, 55, 30), 'r': (6, 14, 10)}
R = np.repeat(np.eye(3)[None], n, 0)
for i, b in enumerate(mh.BONES):
    p = P[i]; f = b.split('_')
    if p >= 0: R[i] = R[p]
    if b in LEAN: a = LEAN[b]; R[i] = mh.rotm(a[:3], np.radians(a[3])) @ R[i]
    if b in AIM: R[i] = mh.align(R[i] @ (T[i] - H[i]), N(AIM[b])) @ R[i]
    if b in TWIST: R[i] = mh.rotm(R[i] @ (T[i] - H[i]), np.radians(TWIST[b])) @ R[i]
    if b.startswith('forearm_twist'): R[i] = mh.rotm(R[i] @ (T[i] - H[i]), np.radians(TWIST['hand' + b[-2:]] * .6)) @ R[i]
    if f[0] in mh.FINGERS:      # the fingers at rest are already bent a little: bend them further about the same axis
        o = lambda k: B[f[0] + '_0' + str(k) + '_' + f[2]]; a = N(T[o(1)] - H[o(1)]); c = N(T[o(3)] - H[o(3)]); g = CURL[f[2]][int(f[1]) - 1]
        g *= .45 if f[0] == 'thumb' else {'ring': 1.5, 'pinky': 1.8}.get(f[0], 1) if f[2] == 'r' else 1
        R[i] = R[i] @ mh.rotm(np.cross(a, c), np.radians(g))
J, E = np.zeros((n, 3)), np.zeros((n, 3))
for i in range(n):
    p = P[i]; J[i] = H[i] if p < 0 else J[p] + R[p] @ (H[i] - H[p]); E[i] = J[i] + R[i] @ (T[i] - H[i])
Y = mh.skin(X, H, J, R, np.ones(n), T); K, SEAT = 1.2, np.array([0, 1.55, -.1]); c = J[B['pelvis']]; f = lambda q: (q - c) * K + SEAT; Y = f(Y)
G = mh.base()[2]; fc = [x[0] for x in G['body']]; u = sorted({v for q in fc for v in q}); m = {v: i + 1 for i, v in enumerate(u)}
with open(sys.argv[1], 'w') as o:
    o.write('o king\n')
    for v in u: o.write('v %.4f %.4f %.4f\n' % tuple(Y[v]))
    for q in fc: o.write('f ' + ' '.join(str(m[v]) for v in q) + '\n')
EY = {}
for s in 'lr':
    q = sorted({v for g in G if g.startswith('helper-' + s + '-eye') and 'lash' not in g for x in G[g] for v in x[0]})
    if q: EY[s] = [Y[q].mean(0).tolist(), float((Y[q].max(0) - Y[q].min(0)).max() / 2)]
json.dump({'joints': {b: f(J[i]).tolist() for i, b in enumerate(mh.BONES)}, 'ends': {b: f(E[i]).tolist() for i, b in enumerate(mh.BONES)}, 'eyes': EY}, open(sys.argv[1] + '.json', 'w'))
for b in ('pelvis', 'neck_01', 'head', 'calf_l', 'foot_l', 'hand_l', 'hand_r', 'upperarm_r'): print(b, np.round(f(J[B[b]]), 2))
print(EY, Y[u].max(0), Y[u].min(0))
