"""Close-up people: near-<name>. A head subdivided from the quads of the base mesh and sculpted over bony landmarks, eyes set deeper with a wet line,
beard, hair, brows and lashes as single strands, hands with their own resting curl. Shares the rig, the clips and the cut of the clothes with people-<name>.
near_tex.py bakes the skin. Run through make.sh near-gentleman."""
import os
import numpy as np
import mh, sculpt, person, hair, garments as g, wear, wardrobe as wd, outfits
from mh import BI, BONES, Mesh
from sculpt import sm, MM

# where each piece of MakeHuman's 2048 skin goes on this person's own sheet (unit: 1 = the sheet)
P = {
 'head': ((1290, 2048, 360, 1750), ([1290, 1560, 2048], [0, 180, 1400]), ([360, 640, 1470, 1750], [0, 200, 1848, 2048])),
 'hand': ((738, 1142, 1630, 2040), ([738, 1142], [1412, 2044]), ([1630, 2040], [4, 1040])),
 'neck': ((520, 1040, 40, 345), ([520, 1040], [1412, 2044]), ([40, 345], [1056, 1540])),
 'arm':  ((1235, 1548, 240, 505), ([1235, 1548], [1412, 2044]), ([240, 505], [1556, 2044])),
}


def remap(uv, limb=False):
    """limb: the forearm lies partly inside the head's box on MakeHuman's sheet"""
    import uvmap
    px, py = uv[:, 0] * 2048, (1 - uv[:, 1]) * 2048; n, x = uvmap.piece_of(px, py); n = np.where((n == 0) & limb, list(P).index('arm'), n); out = np.zeros_like(uv)
    for i, k in enumerate(P): m = n == i; _, (a, b), (c, d) = P[k]; out[m, 0] = np.interp(x[m], a, b); out[m, 1] = np.interp(py[m], c, d)
    return out / 2048, n


def quads(X, keep, level):
    """Catmull-Clark surface of part of the base mesh, uvs and skin weights carried along. keep(vertex indices) -> bool"""
    import bpy
    V0, T, G = mh.base(); W0 = mh.weights(); ok = keep(np.arange(len(X))); fs = [x for k in G if k.startswith('body') for x in G[k] if all(ok[x[0]])]
    use = np.unique([v for f in fs for v in f[0]]); at = {int(v): i for i, v in enumerate(use)}; me = bpy.data.meshes.new('q'); me.from_pydata([tuple(p) for p in X[use]], [], [[at[v] for v in f[0]] for f in fs])
    uv = me.uv_layers.new(name='uv'); uv.data.foreach_set('uv', np.array([T[t] for f in fs for t in f[1]], np.float32).ravel()); ob = bpy.data.objects.new('q', me); bpy.context.scene.collection.objects.link(ob)
    bones = [b for b in range(len(BONES)) if W0[use, b].max() > 1e-4]
    for b in bones:
        vg = ob.vertex_groups.new(name=BONES[b])
        for i, v in enumerate(use):
            if W0[v, b] > 1e-4: vg.add([i], float(W0[v, b]), 'REPLACE')
    md = ob.modifiers.new('s', 'SUBSURF'); md.levels = level; md.subdivision_type = 'CATMULL_CLARK'; md.uv_smooth = 'PRESERVE_BOUNDARIES'; md.boundary_smooth = 'PRESERVE_CORNERS'
    ev = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()); m2 = ev.to_mesh(); n = len(m2.vertices); co = np.zeros(n * 3, np.float32); m2.vertices.foreach_get('co', co); co = co.reshape(-1, 3).astype(float)
    lv = np.zeros(len(m2.loops), int); m2.loops.foreach_get('vertex_index', lv); lu = np.zeros(len(lv) * 2, np.float32); m2.uv_layers[0].data.foreach_get('uv', lu); lu = lu.reshape(-1, 2).astype(float); W = np.zeros((n, len(BONES)), np.float32)
    for v in m2.vertices:
        for e in v.groups: W[v.index, bones[e.group]] = e.weight
    assert all(p.loop_total == 4 for p in m2.polygons); key = np.c_[lv, np.round(lu * 1e6).astype(int)]; uq, first, inv = np.unique(key, axis=0, return_index=True, return_inverse=True); q = inv.ravel().reshape(-1, 4)
    F = np.concatenate([q[:, [0, 1, 2]], q[:, [0, 2, 3]]]); src = uq[:, 0]; W /= np.maximum(W.sum(1, keepdims=True), 1e-6); ev.to_mesh_clear(); bpy.data.objects.remove(ob); m = Mesh(co[src], F, lu[first], W[src], mat='skinhd'); m.px = np.c_[m.uv[:, 0] * 2048, (1 - m.uv[:, 1]) * 2048]; return m


# ---------------------------------------------------------------- the head
def deeper(X, d=.0032):
    """eyes, lids and lashes go back together, so that the brow and the cheekbone stand in front of them"""
    X = np.asarray(X).copy()
    for c in person.CENTRES(X).values(): r = np.linalg.norm((X - c) * [1, 1.25, .8], axis=1); X[:, 2] += d * (1 - sm(r, .0135, .027))
    return X


def bones(F, k=1.):
    """the skull under the skin, as ridges and hollows in millimetres"""
    h = F.h; up = np.array([0, 1., 0])
    for sg in (-1, 1):
        g_ = F.sag[sg]; o = F.out[sg]; L = lambda *q: [h.at(x, 1058 + sg * y) for x, y in q]; lump = lambda x, y, a, r: F.lump(h.at(x, 1058 + sg * y), a * k, r)
        R = lambda ln, a, w, geo=1.: F.fold(ln, -a * k, w, 0, 1, up, geo=geo)                                    # a ridge; negative = a hollow
        R(L((1694, 18), (1687, 45), (1688, 80), (1698, 112), (1714, 138)), 2.3, 5.2)                             # brow ridge
        R(L((1712, 34), (1708, 62), (1711, 92), (1722, 118)), -1.5, 3.4)                                         # the hollow under it, above the lid
        R(L((1778, 78), (1772, 108), (1762, 140), (1750, 172), (1740, 205)), 2.4, 6.5)                           # cheekbone and its arch
        R(L((1812, 100), (1806, 130), (1795, 165), (1785, 200)), -2.4, 9.)                                       # hollow below
        R(L((1640, 150), (1668, 168), (1695, 176)), -1.8, 9.); R(L((1600, 118), (1640, 126), (1680, 134)), .9, 4.)     # temple, and the line that bounds it
        R(L((1722, 13), (1745, 15), (1768, 18)), -.9, 3.2); R(L((1772, 14), (1786, 17), (1797, 16)), .5, 2.6)    # plane at the side of the nose, wing cartilage
        lump(1886, 205, 1.6, 9); lump(1745, 62, -.9 * g_, 6)                                                     # jaw angle, tear trough
    L = lambda *q: [h.at(x, 1058 + y) for x, y in q]; tw = F.tw[0] * 2
    for sg in (-1, 1): F.lump(h.at(1612, 1058 + sg * 62), 1.7 * k, 13); F.lump(h.at(1652, 1058 + sg * 96), -.8 * k, 9)          # two bosses of the forehead, the shallow dip above each brow
    for x, am in ((1638, .55), (1618, .5), (1597, .4)): F.fold(L((x + 5, -120), (x - 3, -60), (x + 4, 0), (x - 2, 58), (x + 6, 118)), am * k, 2.6, 0, 1, up, geo=1.)          # and its long shallow furrows
    F.fold(L((1712, 0), (1732, tw * .5), (1750, tw), (1768, tw)), -1.3 * k, 3.0, 0, 1, up, geo=1.); F.lump(h.at(1738, 1058 + tw), .9 * k, 4.5); F.lump(h.at(1786, 1058 + tw - 4), .5, 3.2); F.lump(h.at(1786, 1058 + tw + 4), .5, 3.2); F.lump(h.at(1700, 1058), -1.0 * k, 5)


def sculpted(X, age, seed, fat, k=1., man=True):
    F = sculpt.Field(X, age, bool(man), int(seed), fat); F.items = [it if it[0] == 'l' or it[8] else (it[0], it[1], it[2] * .5, it[3] * (1.7 if it[3] < 1.6 * MM else 1.35), *it[4:]) for it in F.items if not (it[0] == 'f' and abs(it[3] - 1.8 * MM) < 1e-7 and abs(it[5] - 4 * MM) < 1e-7)]; bones(F, k); return F          # fine lines are shallow dips in skin, not cuts


def moved(F, V, N, X=None, geo=True):
    """points of the head after sculpture"""
    h = F(V, geo=True)[0]
    if not geo: h = 0 * h
    h = h * sm(V[:, 1], F.E[1] - .165, F.E[1] - .13) * sculpt.keep_lids(F, V); Q = V + N * h[:, None]
    return Q + F.lopsided(Q) * 1.25 * sm(Q[:, 1], F.E[1] - .165, F.E[1] - .12)[:, None] * (np.abs(Q[:, 0]) < .12)[:, None]


def head(X, F, neck_y=1.49, level=2):
    W = mh.weights(); hw = W[:, [BI['head'], BI['neck_01']]].sum(1); m = quads(X, lambda i: (hw[i] > .02) & (X[i, 1] > neck_y - .03) & (np.abs(X[i, 0]) < .13), level)
    uv, n = remap(m.uv); ok = (n[m.F] == 0).all(1) | (n[m.F] == 2).all(1); m.uv = uv; px = m.px; m = m.sub(ok); m.px = px[m.idx]; m.V0 = m.V.copy(); m.N0 = m.normals(); m.V = moved(F, m.V, m.N0); return m


MACRO = (1, 45, .55, .66); WOMAN = (0, 40, .45, .50)          # the bodies on which the heads of the bank were fitted (scanfit.py)


def sheet(X, X0, neck_y=1.46):
    """the skin of head and neck of X, twice subdivided. X0 only says which quads belong to it, so that every head has the same points in the same order"""
    W = mh.weights(); hw = W[:, [BI['head'], BI['neck_01'], BI['lid_l'], BI['lid_r']]].sum(1); mine = lambda i: (hw[i] > .02) & (X0[i, 1] > neck_y) & (np.abs(X0[i, 0]) < .13); m = quads(X, mine, 2); V0 = m.V if X is X0 else quads(X0, mine, 2).V; uv, n = remap(m.uv); own = m.W[:, [BI['head'], BI['neck_01'], BI['lid_l'], BI['lid_r']]].sum(1) > .5
    good = (n == 0) | (n == 2); h = np.where(good)[0]; C_ = (person.CENTRES(X0)['l'] + person.CENTRES(X0)['r']) / 2; lost = np.where(~good & own & (V0[:, 1] > C_[1] - .03) & (V0[:, 2] > C_[2] + .09))[0]
    for i in lost: k = h[np.argmin(((m.px[h] - m.px[i]) ** 2).sum(1))]; uv[i] = uv[k]; n[i] = n[k]          # a few squares lie outside the sheet's boxes: they left a hole at the back of the head
    ok = (n[m.F] == 0).all(1) | (n[m.F] == 2).all(1); m.uv = uv; px = m.px; m = m.sub(ok); m.px = px[m.idx]; return m


def laid(X, z, X0):
    """a head wrapped on a scan by scanfit.py, its points then laid on the scan itself; hair, lids, nostrils and the inside of the mouth stay as the sheet left them"""
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    m = sheet(X, X0); N = m.normals(); SV, SF = z['SV'].astype(float), z['SF']
    tree = BVHTree.FromPolygons([tuple(v) for v in SV], [tuple(int(i) for i in f) for f in SF]); C = person.CENTRES(X); d = np.zeros(len(m.V)); w = np.zeros(len(m.V)); a_ = np.abs(m.px[:, 1] - 1058); hair_ = scalp(m.px) | (m.px[:, 0] < max(1636, float(z.get('above', 0)))) | ((a_ > 235) & (a_ < 345) & (m.px[:, 0] > 1640) if not z.get('ears', True) else False); eye = np.min([np.linalg.norm((m.V - C[q]) * [1, 1.2, 1], axis=1) for q in 'lr'], 0); mouth = X[[493, 494]].mean(0); mm = np.linalg.norm((m.V - mouth) * [.45, 2.2, 1], axis=1)
    for i in range(len(m.V)):
        if hair_[i] or eye[i] < .0150 or m.V[i, 1] < 1.51: continue
        h = tree.find_nearest(Vector(m.V[i]), .004)
        if h[0] is not None and np.dot(h[1], N[i]) > .6: d[i] = (np.array(h[0]) - m.V[i]) @ N[i]; w[i] = 1
    w *= sm(eye, .0150, .0180) * sm(mm, .006, .012); _, inv = np.unique(np.round(m.V, 6), axis=0, return_inverse=True); inv = inv.ravel(); k = np.bincount(inv); d = d * w; f = inv[m.F]; q = np.bincount(inv, d) / k          # one value for both sides of a seam
    for _ in range(2): s_ = np.zeros(len(k)); c_ = np.zeros(len(k)); [(np.add.at(s_, f[:, a], q[f[:, b]]), np.add.at(c_, f[:, a], 1)) for a in range(3) for b in range(3) if a != b]; q = .5 * q + .5 * s_ / np.maximum(c_, 1)
    m.V = m.V + N * q[inv][:, None]; print('   head on the scan: %d of %d points laid, %.2f mm on average' % ((w > 0).sum(), len(w), 1000 * np.abs(d[w > 0]).mean())); return m


def bank(names, macro, out):
    """build.py bank: the heads of scanfit.py as one set of points each, for faces to be mixed from and scan_tex.py to paint. The plain head of the same body is one of them"""
    import json
    X0 = mh.body(mh.macro(*macro)); m = sheet(X0, X0); q = dict(X0=X0, F=m.F, uv=m.uv, px=m.px, W=m.W, V_plain=m.V, N_plain=m.normals(), X_plain=X0)
    j = np.zeros(len(X0)); a = np.array(json.load(open(mh.DATA + '/rigs/standard/weights.mixamo_unity.json'))['weights']['mixamorig:Jaw']); j[a[:, 0].astype(int)] = a[:, 1]; q['jaw'] = np.clip((sheet(X0 + j[:, None] * [0, 0, .01], X0).V - m.V)[:, 2] / .01, 0, 1)
    for n in names:
        z = np.load(f'{mh.ROOT}/artifacts/people/raw/scanfit-{n}.npz'); v = laid(z['X'], z, X0); assert len(v.V) == len(m.V) and (v.F == m.F).all(); q.update({'V_' + n: v.V, 'N_' + n: v.normals(), 'X_' + n: z['X']})
        if 'hand_S' in z:
            h = scanhand(z['X'], z['hand_S'], '_l'); q.update(hand_V=h.V, hand_F=h.F, hand_uv=h.uv, hand_px=h.px, hand_S=h.S, hand_SN=h.SN, hand_N=h.N0, hand_dv=z['hand_dv'])
    np.savez(f'{mh.ROOT}/artifacts/people/raw/bank-{out}.npz', **q); print('BUILT bank', out, names, len(m.V))


def shapes(**k):
    """MakeHuman's face shapes by short names, both sides alike"""
    q = {}; [q.update(mh.both(n.replace('__', '/', 1).replace('_', '-'), v)) for n, v in k.items()]; return q


# who is mixed from what. Every face is moved well away from the scans it came from: other nose, jaw, brow, cheeks and ears, a share of the plain head, and marks of the skin from both
SKINS = {
    'near-grandmother': dict(bank='women', macro=(0, 74, .40, .55), mix=dict(w1=.26, w4=.18, plain=.56), seed=97, low=1.497, fine=dict(dark=(.20, .19, .175), light=(.50, .485, .455), share=.6, grey=.6, brow=.35, lash=.5, size=.85), age=1.2, brow=0., red=.2, hand=1.3, face=dict(head__head_round=.45, head__head_fat_decr=.7, head__head_age_incr=.8, nose__nose_hump_incr=.5, nose__nose_scale_vert_incr=.5, nose__nose_width2_decr=.5, nose__nose_width3_decr=.5, nose__nose_point_down=.4, cheek__l_cheek_bones_incr=.6, cheek__l_cheek_volume_decr=.5, eyes__l_eye_bag_incr=.3, eyes__l_eye_eyefold_down=.4, chin__chin_prominent_incr=.45, chin__chin_width_decr=.4, mouth__mouth_upperlip_volume_decr=.6, mouth__mouth_lowerlip_volume_decr=.3, mouth__mouth_angles_up=.8, mouth__mouth_scale_horiz_decr=.35, eyes__l_eye_trans_in=.3, eyes__l_eye_scale_decr=.25, forehead__forehead_scale_vert_decr=.5, ears__l_ear_scale_decr=.5)),
    'near-schoolgirl': dict(mouth=.68, bank='women', macro=(.12, 9, .42, .48), mix=dict(w2=.09, w3=.04, plain=.87), seed=107, low=1.497, fine=dict(dark=(.10, .056, .026), light=(.24, .15, .075), share=.35, brow=.2, lash=.8), age=0., brow=0., red=.3, hand=.8, face=dict(cheek__l_cheek_volume_incr=.4, nose__nose_point_up=.5, head__head_round=.3)),
    'near-schoolboy': dict(bank='women', macro=(.75, 10, .45, .48), mix=dict(w3=.10, w2=.05, plain=.85), seed=103, low=1.497, fine=dict(beard=0, moustache=0, dark=(.075, .043, .021), light=(.17, .105, .055), share=.35, brow=.22, lash=.7, burns=0), age=0., brow=0., red=.3, burns=0, hand=.8, face=dict(cheek__l_cheek_volume_incr=.3, ears__l_ear_wing_incr=.5, nose__nose_point_up=.4)),          # no child was scanned: a boy's plain head, and of the grown-ups only a trace
    'near-marketwoman': dict(bank='women', mix=dict(w4=.46, w1=.22, plain=.32), seed=61, low=1.497, fine=dict(dark=(.085, .066, .048), light=(.30, .28, .25), share=.4, grey=.25, brow=.45, lash=.7), age=1., brow=0., red=.32, tint=(.90, .97, .97), hand=1.4, face=dict(head__head_round=.8, head__head_fat_incr=.35, nose__nose_width2_incr=.4, nose__nose_width3_incr=.35, nose__nose_volume_incr=.35, nose__nose_point_up=.4, nose__nose_scale_vert_decr=.35, neck__neck_double_incr=.5, cheek__l_cheek_volume_incr=.8, cheek__l_cheek_bones_incr=.2, eyes__l_eye_bag_incr=.2, eyes__l_eye_trans_out=.25, eyes__l_eye_height2_incr=.35, eyebrows__eyebrows_trans_up=.35, chin__chin_width_incr=.4, chin__chin_height_decr=.4, mouth__mouth_angles_up=.8, mouth__mouth_scale_horiz_decr=.2, mouth__mouth_lowerlip_volume_incr=.3)),
    'near-laundress': dict(bank='women', mix=dict(w3=.44, w1=.20, plain=.36), seed=67, low=1.497, fine=dict(dark=(.110, .058, .026), light=(.24, .135, .062), share=.4, brow=.5, lash=.8), age=.65, brow=0., red=.32, tint=(.93, 1.0, 1.0), hand=1.4, face=dict(head__head_round=.35, nose__nose_point_up=.5, nose__nose_width2_incr=.2, nose__nose_scale_vert_decr=.35, cheek__l_cheek_bones_incr=.5, chin__chin_width_incr=.25, chin__chin_height_decr=.2, mouth__mouth_lowerlip_volume_incr=.3, mouth__mouth_scale_horiz_incr=.35, eyes__l_eye_trans_out=.3, eyes__l_eye_height2_incr=.3, eyebrows__eyebrows_angle_up=.3, ears__l_ear_wing_incr=.2)),
    'near-lady': dict(bank='women', mix=dict(w1=.24, w2=.26, plain=.50), seed=73, low=1.497, fine=dict(dark=(.030, .019, .012), light=(.075, .046, .028), share=.3, grey=.06, brow=.5, lash=1.), age=.5, brow=0., red=.1, face=dict(head__head_oval=.55, head__head_fat_decr=.4, nose__nose_hump_incr=.35, nose__nose_scale_vert_incr=.3, nose__nose_width2_decr=.4, nose__nose_width3_decr=.4, cheek__l_cheek_bones_incr=.45, cheek__l_cheek_volume_decr=.4, chin__chin_prominent_incr=.3, chin__chin_width_decr=.55, mouth__mouth_scale_horiz_incr=.25, mouth__mouth_angles_up=.35, eyebrows__eyebrows_trans_up=.5, eyes__l_eye_height2_incr=.3, eyes__l_eye_corner1_up=.3)),
    'near-bourgeoise': dict(bank='women', mix=dict(w2=.40, w1=.18, plain=.42), seed=79, age=.3, fine=dict(dark=(.052, .029, .015), light=(.12, .070, .036), share=.35, brow=.5, lash=1.), brow=0., red=.15, face=dict(head__head_oval=.7, nose__nose_scale_vert_incr=.45, nose__nose_hump_incr=.35, nose__nose_point_up=.3, nose__nose_width2_decr=.6, nose__nose_width3_decr=.5, nose__nose_scale_depth_incr=.4, mouth__mouth_cupidsbow_incr=.4, mouth__mouth_scale_horiz_incr=.35, cheek__l_cheek_bones_incr=.35, cheek__l_cheek_volume_decr=.3, chin__chin_width_decr=.35, chin__chin_prominent_incr=.3, eyes__l_eye_epicanthus_out=.8, eyes__l_eye_eyefold_up=.3, eyes__l_eye_scale_incr=.3, eyes__l_eye_height2_incr=.45, eyes__l_eye_height1_incr=.3, eyebrows__eyebrows_trans_up=.3, ears__l_ear_scale_decr=.3)),
    'near-customer': dict(mix=dict(m1=.74, m2=.26), seed=3, low=1.497, fine=dict(beard=.8, moustache=1., dark=(.050, .027, .013), light=(.105, .058, .028), share=.35, grey=.05), face=dict(nose__nose_hump_incr=.75, nose__nose_width3_decr=.8, nose__nose_width2_decr=.6, nose__nose_point_down=.55, nose__nose_scale_vert_incr=.45,
                    chin__chin_height_incr=.5, chin__chin_width_decr=.7, chin__chin_prominent_incr=.4, cheek__l_cheek_bones_incr=.7, cheek__l_cheek_volume_decr=.7, head__head_fat_decr=.7, head__head_oval=.6, ears__l_ear_scale_decr=.5, ears__l_ear_lobe_decr=.8, ears__l_ear_wing_decr=.6, eyebrows__eyebrows_trans_up=.6, eyes__l_eye_scale_incr=.25, eyes__l_eye_height2_incr=.35, eyes__l_eye_trans_in=.4, mouth__mouth_scale_horiz_decr=.35, forehead__forehead_scale_vert_incr=.4)),
    'near-waiter': dict(mix=dict(m1=.52, m2=.12, plain=.36), seed=11, low=1.497, fine=dict(beard=0, moustache=0, dark=(.022, .015, .010), light=(.050, .032, .020), share=.25, grey=0., part=-.034, brow=.8), age=.45, brow=.55, red=.1, face=dict(head__head_oval=.8, head__head_fat_decr=.8, forehead__forehead_scale_vert_incr=.3, nose__nose_scale_vert_incr=.6, nose__nose_width2_decr=.8, nose__nose_width3_decr=.9, nose__nose_width1_decr=.4, nose__nose_curve_convex=.5, nose__nose_point_up=.25, nose__nose_scale_depth_incr=.35, chin__chin_prominent_incr=.6, chin__chin_width_decr=.7, chin__chin_height_incr=.4, cheek__l_cheek_bones_incr=.8, cheek__l_cheek_volume_decr=.8, mouth__mouth_scale_horiz_incr=.35, mouth__mouth_upperlip_height_incr=.3, eyes__l_eye_height2_incr=.4, eyes__l_eye_trans_in=.35, ears__l_ear_wing_incr=.45, ears__l_ear_scale_decr=.35, eyebrows__eyebrows_angle_up=.5, eyebrows__eyebrows_trans_up=.35)),
    'near-rider': dict(macro=(1, 26, .55, .52), mix=dict(m1=.28, m2=.03, plain=.69), seed=71, low=1.497, fine=dict(beard=0, moustache=.60, span=.92, tips=2.6, thick=.60, slim=1, pale=1.9, dark=(.062, .035, .018), light=(.135, .078, .040), share=.35, grey=0., brow=.5), age=.05, brow=.25, red=.2, stub=(.095, .070, .052), face=dict(head__head_oval=1., head__head_fat_decr=1., forehead__forehead_scale_vert_incr=.3, cheek__l_cheek_inner_decr=.4, eyes__l_eye_height2_incr=.35, nose__nose_scale_vert_incr=.3, nose__nose_width2_decr=.7, nose__nose_width3_decr=.7, nose__nose_curve_concave=.4, nose__nose_point_up=.4, chin__chin_prominent_incr=.4, chin__chin_width_decr=.6, chin__chin_height_incr=.25, cheek__l_cheek_bones_incr=.6, cheek__l_cheek_volume_decr=.6, eyebrows__eyebrows_trans_up=.4, ears__l_ear_scale_decr=.2)),
    'near-gentleman': dict(mix=dict(m2=.62, m1=.16, plain=.22), seed=19, low=1.497, fine=dict(moustache=.85, dark=(.030, .022, .017), light=(.12, .095, .075), share=.25, grey=.22, iris='grey', part=.034), age=.95, brow=.1, red=.2, beard=.35, stub=(.13, .115, .10), face=dict(head__head_rectangular=.7, head__head_fat_decr=1., nose__nose_greek_incr=.4, nose__nose_hump_incr=1., nose__nose_width3_decr=.9, nose__nose_width2_decr=.7, nose__nose_width1_decr=.5, nose__nose_scale_vert_incr=.4, nose__nose_point_down=.5, forehead__forehead_scale_vert_incr=.5, cheek__l_cheek_volume_decr=1., cheek__l_cheek_bones_incr=.8, chin__chin_width_decr=.8, chin__chin_height_incr=.5, chin__chin_prominent_incr=.3, ears__l_ear_lobe_incr=.4, ears__l_ear_scale_incr=.3, eyebrows__eyebrows_trans_up=.6, eyes__l_eye_height2_incr=.35, eyes__l_eye_trans_out=.3, mouth__mouth_scale_horiz_incr=.3)),
    'near-workman': dict(mix=dict(m1=.44, m2=.16, plain=.40), seed=29, low=1.497, fine=dict(beard=0, moustache=1., tips=-.7, dark=(.034, .020, .012), light=(.080, .050, .030), share=.3, grey=.08), age=.95, brow=.6, red=.55, tint=(.86, .95, .95), stub=(.075, .060, .050), face=dict(head__head_square=.9, head__head_scale_vert_decr=.1, nose__nose_width1_incr=.7, nose__nose_width2_incr=.9, nose__nose_width3_incr=.7, nose__nose_scale_vert_decr=.4, nose__nose_volume_incr=.6, chin__chin_width_incr=.8, chin__chin_height_decr=.5, chin__chin_cleft_incr=.5, cheek__l_cheek_bones_incr=.7, cheek__l_cheek_inner_decr=.7, ears__l_ear_wing_incr=.8, eyebrows__eyebrows_trans_forward=.6, forehead__forehead_scale_vert_decr=.6)),
    'near-porter': dict(mix=dict(m1=.18, m3=.12, m2=.18, plain=.52), seed=61, low=1.497, fine=dict(beard=0, moustache=.75, tips=-.1, dark=(.075, .045, .026), light=(.19, .125, .075), share=.35, grey=0), age=.45, brow=.4, red=.5, stub=(.12, .095, .075), face=dict(head__head_oval=.5, head__head_fat_decr=.5, nose__nose_scale_vert_incr=.3, nose__nose_width2_decr=.3, nose__nose_hump_incr=.35, chin__chin_height_incr=.4, chin__chin_width_decr=.3, cheek__l_cheek_bones_incr=.4, cheek__l_cheek_inner_decr=.5, ears__l_ear_wing_incr=.4)),
    'near-oldworkman': dict(mix=dict(m2=.50, m1=.22, plain=.28), seed=37, low=1.497, fine=dict(beard=1., moustache=1., tips=-.2, dark=(.20, .188, .168), light=(.33, .312, .285), share=.6, grey=.5, burns=60), age=1.15, brow=0., red=.34, tint=(.88, 1.0, 1.02), beard=.4, stub=(.16, .15, .135), face=dict(head__head_age_incr=.8, head__head_fat_decr=.7, head__head_rectangular=.3, nose__nose_hump_incr=.35, nose__nose_curve_concave=.3, nose__nose_width2_incr=.35, forehead__forehead_scale_vert_decr=.4, eyes__l_eye_trans_in=.3, eyebrows__eyebrows_trans_down=.4, cheek__l_cheek_bones_incr=.6, nose__nose_point_down=.5, nose__nose_width3_incr=.3, nose__nose_volume_incr=.3, cheek__l_cheek_inner_decr=.6, cheek__l_cheek_volume_decr=.8, eyes__l_eye_bag_incr=.4, ears__l_ear_scale_incr=.35, ears__l_ear_lobe_incr=.4, chin__chin_prominent_incr=.4)),
    'near-student': dict(mix=dict(m3=.50, m1=.12, plain=.38), seed=83, low=1.497, fine=dict(beard=0, moustache=.45, tips=.3, size=.7, crop=True, dark=(.012, .010, .009), light=(.030, .025, .021), share=.2, brow=.3), age=.3, brow=.4, red=0., face=dict(head__head_oval=.7, head__head_fat_decr=.7, forehead__forehead_scale_vert_incr=.4, nose__nose_scale_vert_incr=.4, nose__nose_width3_decr=.35, nose__nose_hump_incr=.3, cheek__l_cheek_bones_incr=.6, cheek__l_cheek_volume_decr=.6, chin__chin_width_decr=.5, chin__chin_height_incr=.4, chin__chin_prominent_incr=.4, mouth__mouth_scale_horiz_incr=.2, eyes__l_eye_trans_out=.3, eyes__l_eye_height2_incr=.3, eyebrows__eyebrows_trans_up=.5, eyebrows__eyebrows_angle_up=.3, ears__l_ear_scale_decr=.25)),
    'near-doctor': dict(mix=dict(m4=.46, m2=.16, plain=.38), seed=89, low=1.497, fine=dict(beard=0, moustache=.95, tips=.4, crop=True, dark=(.11, .105, .098), light=(.36, .345, .32), share=.55, grey=.4, brow=.8, burns=60), age=1., brow=.2, red=0., face=dict(head__head_rectangular=.6, head__head_fat_decr=.4, forehead__forehead_scale_vert_incr=.4, nose__nose_scale_vert_incr=.45, nose__nose_greek_incr=.3, nose__nose_width2_decr=.3, cheek__l_cheek_bones_incr=.5, cheek__l_cheek_volume_decr=.4, chin__chin_width_incr=.4, chin__chin_height_incr=.4, chin__chin_prominent_incr=.3, eyes__l_eye_trans_in=.2, eyes__l_eye_bag_incr=.3, eyebrows__eyebrows_trans_up=.4, ears__l_ear_scale_incr=.3)),
    'near-cabman': dict(mix=dict(m2=.52, m1=.30, plain=.18), seed=43, low=1.497, fine=dict(beard=0, moustache=1.2, tips=-1.2, burns=60, dark=(.15, .125, .10), light=(.40, .37, .33), share=.55, grey=.4), age=1.05, brow=.15, red=.45, tint=(.92, .95, .94), stub=(.13, .115, .10), hand=1.1, face=dict(head__head_round=.6, head__head_fat_incr=.5, nose__nose_volume_incr=.8, nose__nose_width3_incr=.5, nose__nose_flaring_incr=.3, nose__nose_scale_vert_decr=.3, cheek__l_cheek_volume_incr=.5, chin__chin_height_decr=.4, chin__chin_prominent_decr=.3, neck__neck_double_incr=.4, ears__l_ear_scale_incr=.2, ears__l_ear_wing_incr=.3, eyebrows__eyebrows_angle_down=.4)),
    'near-policeman': dict(mix=dict(m1=.22, m2=.36, plain=.42), seed=53, low=1.497, fine=dict(beard=0, moustache=.75, tips=2.4, dark=(.115, .066, .032), light=(.24, .15, .078), share=.35), age=.5, brow=.35, red=.35, tint=(1.03, .99, .96), stub=(.11, .085, .062), face=dict(head__head_rectangular=.9, head__head_fat_incr=.35, nose__nose_curve_convex=.4, nose__nose_scale_vert_incr=.6, nose__nose_width2_decr=.6, nose__nose_width3_decr=.5, chin__chin_prominent_incr=.7, chin__chin_width_incr=.4, chin__chin_height_incr=.2, cheek__l_cheek_volume_incr=.3, ears__l_ear_scale_decr=.3, eyebrows__eyebrows_trans_up=.6, forehead__forehead_scale_vert_incr=.15)),
}


def womanline(a, y=0.):
    """hairline of a woman's drawn-up hair on the sheet: low and round over the brow, down past the temple to the ear, never ruled"""
    line = 1580 + 120 * sm(a, 60, 225) + 4 * np.sin(a / 8.3 + .9 * np.sign(y)) + 2.5 * np.sin(a / 3.7 + 2 * np.sign(y)); line = np.where((a > 255) & (a < 335), 1668, line); return np.where(a >= 335, 1735, line)


NAPE = lambda a: 1788 + 9 * np.sin(a / 5.1) + 6 * np.sin(a / 2.3 + 1)          # a man's hair ends down the nape in no ruled line, and thins out over a finger's breadth (see NAPE_SOFT)
NAPE_SOFT = 75


def scalped(px, burns):
    """where the hair of the head grows, 0..1: the same line for the dyed points and for the painted scalp"""
    x, a = px[:, 0], np.abs(px[:, 1] - 1058)
    if burns is None:          # a woman's hair, drawn up from the line that updo() follows
        return np.where(((a > 268) & (a < 337) & (x > 1688)) | (x < 1290), 0, sm(womanline(a, px[:, 1] - 1058) - x, -4, 34))
    return scalp(px) * sm(hairline(burns)(x, a) - x, -4, np.where(a >= 335, NAPE_SOFT, 26)) * np.where((a > 250) & (a < 345) & (x > 1676), 0, 1)


for n_, b_ in dict(customer=30, waiter=30, rider=20, gentleman=60, workman=30, porter=30, oldworkman=40, cabman=60, policeman=20, student=10, doctor=40).items(): SKINS['near-' + n_]['burns'] = b_


def mixed(X, scan):
    """a face of nobody: so much of each head of the bank, then MakeHuman's own shapes on top. scan: bank, mix {head: share, 'plain' is one}, face (targets), hand (size). The neck runs into that of the body under the clothes.
    Returns the base points (for eyes, lids and hands) and the fine head"""
    B = np.load(f"{mh.ROOT}/artifacts/people/raw/bank-{scan.get('bank', 'men')}.npz"); X0 = B['X0']; mix = scan['mix']; tot = sum(mix.values()); mac = mh.macro(*scan.get('macro', WOMAN if scan.get('bank') == 'women' else MACRO)); dX = mh.body({**mac, **shapes(**scan['face'])}) - X0; m = sheet(X0, X0); P = m.V.copy()
    nk = lambda V: sm(V[:, 1], 1.500 + .045 * sm(V[:, 2], -.105, -.04), 1.550 + .055 * sm(V[:, 2], -.105, -.04))[:, None]; hw = mh.weights()[:, [BI[b] for b in ('head', 'neck_01', 'lid_l', 'lid_r')]].sum(1)[:, None]          # the neck goes in under a collar
    base = sheet(X, X0).V; k = nk(P); V = sum(B['V_' + n] * v for n, v in mix.items()) / tot + sheet(X0 + dX, X0).V - P; m.V = base + (V - base) * k
    if scan.get('bank') == 'women':          # where a fringe hung, the scan's edge is a ridge: over forehead and temples only the broad shape is kept
        x_, a_ = m.px[:, 0], np.abs(m.px[:, 1] - 1058); wf = np.maximum((1 - sm(x_, 1660, 1674)) * (a_ < 245), sm(a_, 124, 140) * (1 - sm(a_, 236, 250)) * (1 - sm(x_, 1722, 1740))) * (x_ > 1290); _, inv = np.unique(np.round(P, 6), axis=0, return_inverse=True); inv = inv.ravel(); n_ = np.bincount(inv); q = np.stack([np.bincount(inv, (m.V - P)[:, j]) for j in range(3)], 1) / n_[:, None]; wf = (np.bincount(inv, wf) / n_)[:, None]; f = inv[m.F]; E_ = np.unique(np.sort(np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]), 1), axis=0); E_ = np.concatenate([E_, E_[:, ::-1]]); dg = np.maximum(np.bincount(E_[:, 0], minlength=len(n_)), 1)[:, None]; q0 = q
        for op in (np.maximum,) * 4 + (np.minimum,) * 4: v_ = wf[:, 0].copy(); op.at(v_, E_[:, 0], wf[E_[:, 1], 0]); wf = v_[:, None]          # points whose place on the sheet is not known lie among the others
        wf = np.maximum(wf, sm(np.bincount(inv, P[:, 1]) / n_, 1.698, 1.710)[:, None])          # one point left where it was pulled a dimple into the brow
        for _ in range(220): q = q + wf * (np.stack([np.bincount(E_[:, 0], q[E_[:, 1], j], len(n_)) for j in range(3)], 1) / dg - q)
        t = np.stack([np.bincount(inv, m.V[:, j]) for j in range(3)], 1) / n_[:, None] + q - q0; t0 = t.copy()
        for _ in range(60): t = t + .5 * wf * (np.stack([np.bincount(E_[:, 0], t[E_[:, 1], j], len(n_)) for j in range(3)], 1) / dg - t)          # and the skin itself: the plain head has a crease down the middle
        m.V = m.V + (t - t0)[inv]
        m.V = m.V + (q - q0)[inv]; print('   forehead smoothed, up to %.1f mm' % (1000 * np.linalg.norm(q - q0, axis=1).max()))
    help_ = np.zeros(len(X0), bool); help_[13380:] = True; near_ = np.linalg.norm(X0 - person.CENTRES(X0)['l'] * [0, 1, 1], axis=1) < .16; on = np.where(help_ & near_, 1., hw[:, 0])[:, None]; Y = sum(B['X_' + n] * v for n, v in mix.items()) / tot; real = {n: v for n, v in mix.items() if n != 'plain'}; ye = sum(B['X_' + n] * v for n, v in real.items()) / sum(real.values())
    if mix.get('plain', 0) > .7:          # hardly anything of the scans is in the lids: their eyeballs go to where the lids are
        cs, cy = person.CENTRES(ye), person.CENTRES(Y); ye = ye + np.where(X0[:, :1] * cs['l'][0] > 0, cy['l'] - cs['l'], cy['r'] - cs['r'])
    Y = np.where((help_ & near_)[:, None], ye, Y) + dX          # eyeballs from the scans: the plain head's are too large
   
    XH = X + (Y - X) * on * nk(X0) + (B['hand_dv'] if 'hand_dv' in B else np.load(f'{mh.ROOT}/artifacts/people/raw/bank-men.npz')['hand_dv'] * .45) * scan.get('hand', 1.); C = person.CENTRES(XH); P_ = mh.fitted(mh.PACKS + '/makehuman_system_assets/eyes/high-poly/high-poly.mhclo', XH)[0]
    for q in 'lr':
        e = P_[P_[:, 0] * C[q][0] > 0]; R = float((np.ptp(e, axis=0) / 2)[:2].mean()); c = C[q]; r = m.V - c; ln = np.linalg.norm(r, axis=1); on_ = (ln < R + .0005) & (r[:, 2] < .004); m.V[on_] = c + r[on_] / ln[on_][:, None] * (R + .0005)          # lids lie on the ball
        print('   eye', q, c.round(4), 'radius %.4f, %d points of the lids lifted' % (R, on_.sum()))
    low_ = m.V[:, 1] < scan.get('low', 1.497); keep_ = ~low_[m.F].all(1); jaw = B['jaw']; px = m.px; m = m.sub(keep_); m.px = px[m.idx]; m.jaw = jaw[m.idx]; print('   face mixed from', mix, 'and changed by %.1f mm on average, %.1f at most' % (1000 * np.linalg.norm(dX[hw[:, 0] > .5], axis=1).mean(), 1000 * np.linalg.norm(dX[hw[:, 0] > .5], axis=1).max())); return XH, m


def KD(P):
    from mathutils.kdtree import KDTree
    t = KDTree(len(P)); [t.insert(tuple(p), i) for i, p in enumerate(P)]; t.balance(); return t


def scalp(px):
    """where the scan has hair, in pixels of MakeHuman's skin"""
    x, a = px[:, 0], np.abs(px[:, 1] - 1058); line = 1600 + np.clip((a - 105) / 75, 0, 1) * 130; line = np.where((a > 175) & (a < 262), 1748, line); line = np.where(a >= 335, 1830, line); return (x < line) & ~((a >= 262) & (a < 337) & (x > 1686)) & (x > 1290)


def scanhand(X, S_, s, level=1, cut=.16):
    """hand whose shape came from a scan; S: the same points where they lay on the scan, for the bake"""
    H = mh.standard()['H']; W = mh.weights(); a, h = BI['lowerarm' + s], BI['hand' + s]; d = H[h] - H[a]; u = ((X - H[a]) @ d) / (d @ d); cols = [i for i, b in enumerate(BONES) if b.endswith(s) and (b[:4] in ('hand', 'inde', 'midd', 'ring', 'pink', 'thum', 'fore', 'lowe') or b.startswith('upperarm'))]; aw = W[:, cols].sum(1); test = lambda i: (aw[i] > .6) & (u[i] > 1 - cut - .04)
    def one(P):
        m = quads(P, test, level); uv, n = remap(m.uv, True); m.uv = uv; px = m.px; m = m.sub((n[m.F] >= 0).all(1)); m.px = px[m.idx]; return m
    m = one(X); m.V0 = m.V.copy(); m.N0 = m.normals()
    if S_ is not None: q = one(np.nan_to_num(S_)); assert len(q.V) == len(m.V); m.S = q.V; m.SN = q.normals()
    return m


def hand(X, s, level=1, cut=.16, age=.8, veins=.3, cords=.6):
    H = mh.standard()['H']; W = mh.weights(); a, h = BI['lowerarm' + s], BI['hand' + s]; d = H[h] - H[a]; u = ((X - H[a]) @ d) / (d @ d); cols = [i for i, b in enumerate(BONES) if b.endswith(s) and (b[:4] in ('hand', 'inde', 'midd', 'ring', 'pink', 'thum', 'fore', 'lowe') or b.startswith('upperarm'))]; aw = W[:, cols].sum(1)
    m = quads(X, lambda i: (aw[i] > .6) & (u[i] > 1 - cut - .04), level); uv, n = remap(m.uv, True); m.uv = uv; px = m.px; m = m.sub((n[m.F] >= 0).all(1)); m.px = px[m.idx]; m.V0 = m.V.copy(); m.N0 = m.normals()
    q = m.V0 * ([1, 1, 1] if s == '_r' else [-1, 1, 1]); nn = m.N0 * ([1, 1, 1] if s == '_r' else [-1, 1, 1]); hh, _, _ = sculpt.hand_field(None, q, nn, age, veins=veins, cords=cords); m.V = m.V0 + m.N0 * hh[:, None] * .8; return m


def curl(m, s, set_):
    """turns the fingers about their own joints in the rest pose: the clips then add their curl to a hand that already hangs like one. set_: finger -> three (flex, spread, roll) in degrees"""
    H, T = mh.standard()['H'], mh.standard()['T']; W = m.W; V = m.V.copy(); sx = 1 if s == '_r' else -1; k1 = {f: H[BI[f + '_01' + s]] for f in mh.FINGERS}; hd = H[BI['hand' + s]]; across = k1['pinky'] - k1['index']; along = k1['middle'] - hd; back = np.cross(across, along) * sx; back /= np.linalg.norm(back)
    m1 = m.V[W[:, BI['middle_03' + s]] > .5].mean(0) - H[BI['middle_02' + s]]; back = -back if m1 @ back > 0 else back          # fingers bend away from the back
    M = {}; out = np.zeros_like(V); tot = np.zeros(len(V))
    for f in mh.FINGERS:
        R, t = np.eye(3), np.zeros(3)
        for j in (1, 2, 3):
            b = BI[f'{f}_0{j}{s}']; e = H[BI[f'{f}_0{j + 1}{s}']] if j < 3 else T[b]; d = e - H[b]; d = d / np.linalg.norm(d); fl, sp, ro = set_.get(f, [(0, 0, 0)] * 3)[j - 1]
            ax = np.cross(d, -back); ax /= np.linalg.norm(ax); r = mh.rotm(ax, np.radians(fl)) @ mh.rotm(back, np.radians(sp * sx)) @ mh.rotm(d, np.radians(ro * sx)); A = R @ r; t = R @ (H[b] - r @ H[b]) + t; R = A; M[b] = (R.copy(), t.copy())
    for b, (R, t) in M.items(): w = W[:, b][:, None]; out += w * (V @ R.T + t); tot += W[:, b]
    tip = lambda P, f: P[W[:, BI[f + '_03' + s]] > .9].mean(0); print('   thumb to index %.0f -> %.0f mm, middle tip to wrist %.0f -> %.0f' % tuple(1000 * np.linalg.norm(a) for a in (tip(V, 'thumb') - k1['index'], tip(out, 'thumb') - k1['index'], tip(V, 'middle') - hd, tip(out, 'middle') - hd)))
    m.V = out + V * (1 - tot)[:, None]; return m


# ---------------------------------------------------------------- strands
def frame(N, D): w = np.cross(N, D); return w / np.maximum(np.linalg.norm(w, axis=1, keepdims=True), 1e-9)
def nrm(v): return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)


class Strands:
    """thin tapered ribbons. All paths of one call have the same number of points, so that they can be clumped"""
    def __init__(s, skin, rng, seed_px): s.skin = skin; s.rng = rng; s.tree = g.bvh(skin.V, skin.F); s.N = skin.normals(); T = skin.F; s.area = np.linalg.norm(np.cross(skin.V[T[:, 1]] - skin.V[T[:, 0]], skin.V[T[:, 2]] - skin.V[T[:, 0]]), axis=1); s.parts = []; s.Fo = seed_px
    def roots(s, n, prob):
        """n points of the skin, thick where prob(px, a, side, V) is high"""
        T = s.skin.F; c = s.skin.px[T].mean(1); a = c[:, 1] - 1058; p = s.area * np.clip(prob(c[:, 0], np.abs(a), np.sign(a), s.skin.V[T].mean(1)), 0, None); f = s.rng.choice(len(T), n, p=p / p.sum()); u, v = s.rng.random((2, n)); fl = u + v > 1; u[fl], v[fl] = 1 - u[fl], 1 - v[fl]; k = np.c_[1 - u - v, u, v][..., None]
        q = (s.skin.V[T[f]] * k).sum(1); px = (s.skin.px[T[f]] * k).sum(1); return q, nrm((s.N[T[f]] * k).sum(1)), px[:, 0], px[:, 1] - 1058
    def out(s, Q, lift):
        """keep points at least lift above the skin"""
        from mathutils import Vector
        for i in range(len(Q)):
            h = s.tree.find_nearest(Vector(Q[i]), .03)
            if h[0] is None: continue
            c, n = np.array(h[0]), np.array(h[1]); e = (Q[i] - c) @ n
            if e < lift[i]: Q[i] += n * (lift[i] - e)
        return Q
    def grow(s, q, n, d, L, seg=4, stand=.35, drop=.5, wave=0., stray=None, lift=.0006):
        """paths (points, strands, 3). stand: how far the root leaves the skin; drop: how fast it bends down"""
        m = len(q); r = s.rng; d = nrm(d); d = nrm(d + n * np.broadcast_to(stand, m)[:, None]); Q = q - n * .0004; path = [Q]; ph = r.uniform(0, 6.28, (m, 2)); fr = r.uniform(5, 9, m); side = frame(n, d); bend = r.normal(0, .22, (m, 3)) if stray is None else stray
        for i in range(seg):
            t = (i + 1) / seg; d = nrm(d + np.array([0, -1, 0]) * np.broadcast_to(drop, m)[:, None] / seg + bend / seg + side * (wave * np.cos(ph[:, 0] + fr * t))[:, None] + n * (wave * .5 * np.cos(ph[:, 1] + fr * t))[:, None]); Q = s.out(Q + d * (L / seg)[:, None], np.broadcast_to(lift, m) * min(1, t * 2)); path.append(Q)
        return np.array(path)
    def clump(s, P, per=22, k=.6, up=1.3):
        """tips lean towards the nearest of a few leading strands"""
        n = P.shape[1]; G = s.rng.choice(n, max(2, n // per), replace=False); d = ((P[0][:, None] - P[0][G][None]) ** 2).sum(2); j = G[d.argmin(1)]; off = P[0] - P[0][j]; t = np.linspace(0, 1, len(P))[:, None, None]; kk = k * t ** up * np.clip(s.rng.normal(1, .35, n), 0, 1.4)[None, :, None]; return P * (1 - kk) + (P[:, j] + off * (1 - .75 * t)) * kk
    def ribbon(s, P, width, col, tag, vol=None, mix=.5, root=.5, bone='head', taper=.85, start=0.):
        """P: paths; width, col per strand; vol(points) -> outward direction of the mass of hair, which gives most of the shading"""
        k, n = P.shape[:2]; D = np.gradient(P, axis=0); D = nrm(D); Nn = nrm(vol(P)) if vol else nrm(np.broadcast_to(s.near(P[0]), P.shape)); w = np.cross(Nn, D); w = nrm(w); t = np.linspace(0, 1, k); hw = (np.asarray(width)[None, :] * (1 - taper * t[:, None] ** 1.4) * (1 - start * (t[:, None] == 0)) / 2)[..., None]
        V, M, C, F = [], [], [], []; w = w * np.cos(s.tw(n))[None, :, None] + Nn * np.sin(s.tw(n))[None, :, None]; tone = (root + (1 - root) * np.clip(t * 1.8, 0, 1))[:, None, None]
        A = P[:-1] - w[:-1] * hw[:-1]; B = P[:-1] + w[:-1] * hw[:-1]; V = np.concatenate([np.stack([A, B], 2).transpose(1, 0, 2, 3).reshape(n, -1, 3), P[-1][:, None]], 1); side = np.stack([nrm(Nn[:-1] - w[:-1] * mix), nrm(Nn[:-1] + w[:-1] * mix)], 2).transpose(1, 0, 2, 3).reshape(n, -1, 3); M = np.concatenate([side, Nn[-1][:, None]], 1)
        c = (np.asarray(col)[None] * tone); C = np.concatenate([np.repeat(c[:-1].transpose(1, 0, 2), 2, 1), c[-1][:, None]], 1); f = []
        for i in range(k - 2): a = 2 * i; f += [(a, a + 1, a + 2), (a + 1, a + 3, a + 2)]
        a = 2 * (k - 2); f.append((a, a + 1, a + 2)); f = np.array(f); per = 2 * (k - 1) + 1; F = (f[None] + np.arange(n)[:, None, None] * per).reshape(-1, 3); m = Mesh(V.reshape(-1, 3), F, np.zeros((n * per, 2)), None, np.c_[C.reshape(-1, 3), np.ones(n * per)], 'hairstrand', M.reshape(-1, 3)); m.W[:, BI[bone]] = 1
        gn = np.cross(m.V[F[:, 1]] - m.V[F[:, 0]], m.V[F[:, 2]] - m.V[F[:, 0]]); bad = (gn * m.N[F].sum(1)).sum(1) < 0; m.F[bad] = m.F[bad][:, ::-1]; g.tagged(m, tag); s.parts.append(m); return m
    def tw(s, n): s._tw = getattr(s, '_tw', {}); return s._tw.setdefault(n, s.rng.normal(0, .5, n))
    def near(s, Q):
        from mathutils import Vector
        return np.array([np.array(s.tree.find_nearest(Vector(q))[1]) for q in Q])


def grey(rng, n, dark, light, share, vary=.18):
    """pepper and salt: each hair is one or the other"""
    k = np.clip(rng.normal(share * .8, .20, n), 0, .8); k[rng.random(n) < .07] = 1; k = k[:, None]; return (light * k + dark * (1 - k)) * np.exp(rng.normal(0, vary, n))[:, None] * (1 + rng.normal(0, .03, (n, 3)))


def beard_zone(x, a):
    """how thick the beard grows at skin pixel x, a: the same field paints the stubble"""
    edge = np.where(a > 60, 1872 - (a - 60) * .64, 1888.); edge = np.where(a > 214, np.maximum(1660., edge - (a - 214) * 3.2), edge); z = sm(x - edge, -16, 26) * (1 - sm(a, 246, 262)) * (1 - sm(x, 2000, 2034)) * np.where(a > 160, 1 - sm(x, 1950, 1975), 1); lip = np.exp(-(((x - 1866) / 15) ** 2 + (a / 54) ** 4)); return z * (1 - lip) * np.where((a < 40) & (x < 1905), .55, 1)


def face_hair(st, F, dark, light, X, share=.45, beard=1., moustache=1., brow=1., droop=1., lash=1., sweep=1., fine=1.):
    """beard, moustache, brow: how full, 0 = none. droop: length of the moustache"""
    r = st.rng; out = {1: F.out[1], -1: F.out[-1]}; O = lambda sg: np.where(sg[:, None] > 0, out[1], out[-1]); chin = F.h.at(1930, 1058); jaw = chin + [0, .012, .050]; vb = lambda P: P - jaw + [0, .010, 0]; N = int
    # beard: under-hair, body and strays
    for n, k, len_, wid, tone, std in () if not beard else ((N(1300), .5, .55, .0014, .62, .25), (N(3500), .55, 1., .00108, 1., .42), (N(420), 0, 1.22, .00050, 1.15, .8)):
        q, nn, x, y = st.roots(n, lambda x, a, s, V: beard_zone(x, a) ** (1.2 if k else .8)); a, sg = np.abs(y), np.sign(y); low = sm(x, 1800, 1935) * (1 - .55 * np.clip(a / 250, 0, 1)); L = (.009 + .034 * low * min(1, beard) ** 1.6) * len_ * np.clip(r.normal(1, .16, n), .5, 1.5)
        d = np.array([0, -1., -.30]) + np.c_[-(q[:, 0] - chin[0]) * 7 * low, 0 * low, -.35 * (x > 1955)] + r.normal(0, .30 if not k else .16, (n, 3)); p = st.grow(q, nn, d, L, 3 if std < .3 else 4, stand=std + .35 * low, drop=.75, wave=.13); p = st.clump(p, 20, k) if k else p; st.ribbon(p, wid * (.6 + .5 * low) * np.clip(r.normal(1, .2, n), .5, 1.5), grey(r, n, dark, light, share * (.7 + .6 * low.mean())) * tone, 'beard', vb, root=.42)
    # moustache: parted at the philtrum, combed out and down, a few hairs over the lip
    for n, k, wid, tone in () if not moustache else ((N(1100 * moustache / fine ** 1.5), .5 if fine == 1 else .28, .00092 * fine, .95), (N(110 / fine), 0, .00048 * fine ** .5, 1.15)):
        q, nn, x, y = st.roots(n, lambda x, a, s, V: sm(x, 1806 + a * .10, 1818 + a * .10) * (1 - sm(x, 1840 + a * .28, 1850 + a * .28)) * (1 - sm(a, 56, 72)) * ((.7 + .3 * sm(a, 0, 7)) if fine == 1 else (1.25 - .25 * sm(a, 0, 9)))); a, sg = np.abs(y), np.sign(y); t = np.clip(a / 60, 0, 1); L = (.015 + .012 * t) * droop * np.clip(r.normal(1, .15, n), .5, 1.4)
        d = O(sg) * ((.45 if fine == 1 else .16) + (.75 if fine == 1 else 1.04) * t)[:, None] * sweep + np.array([0, -.85, -.05]) + r.normal(0, .13 if k else .3, (n, 3)); p = st.grow(q, nn, d, L, 3 if fine == 1 else 5, stand=.18 + .42 * sm(x, 1816, 1842), drop=.8, wave=.08 if fine == 1 else .16, lift=.0016); p = st.clump(p, 18, k) if k else p; c = F.h.at(1838, 1058) + [0, .004, .026]; st.ribbon(p, wid * np.clip(r.normal(1, .2, n), .5, 1.4), grey(r, n, dark * 1.1, light, share) * tone, 'moustache', lambda P: P - c, root=.5)
    # brows
    n = N(430 * brow); q, nn, x, y = st.roots(n, lambda x, a, s, V: np.exp(-((x - (1690 - 13 * np.sin(np.pi * np.clip((a - 18) / 125, 0, 1)) + .05 * a)) / (7.2 - .030 * a)) ** 2) * sm(a, 16, 34) * (1 - sm(a, 108, 146))); a, sg = np.abs(y), np.sign(y); u = np.clip((a - 20) / 115, 0, 1)
    d = O(sg) * (.35 + .9 * u)[:, None] + np.array([0, 1., 0]) * (.9 - 1.35 * u)[:, None] * 1. + r.normal(0, .22, (n, 3)); p = st.grow(q, nn, d, .0078 * np.clip(r.normal(1, .25, n), .4, 1.7), 3, stand=.35, drop=.05, wave=.05); st.ribbon(p, np.full(n, .00042 * min(1, brow ** .5)), grey(r, n, dark * 1.1, light, share * .8), 'brow', None, root=.7)
    # lashes, along the real edge of each lid
    for side in 'lr':
        a, b, hi, lo = person.opening(X, side); c = person.CENTRES(X)[side]; s_ = np.sign(c[0]); R = np.linalg.norm(F.h.ahead(c[0], c[1])[2] - c[2])
        for top, m, ln in ((1, 78, .0078), (0, 44, .0046)):
            xx = np.linspace(a + .001, b - .001, m) + r.normal(0, .00015, m); yy = np.polyval(hi if top else lo, xx) + (.0002 if top else -.0003); q = lid_edge(st, F, X, side, xx, yy); u = (xx - c[0]) * s_ / (b - a) * 2
            d = np.c_[s_ * (.55 * u + r.normal(0, .12, m)), np.full(m, .15 if top else -.45), np.full(m, -1.)]; L = ln * lash * np.clip(r.normal(1, .15, m), .6, 1.3) * (1 - .35 * u * u * (u < 0)); D = nrm(d); P_ = [q]
            for i in range(3): D = nrm(D + np.array([0, .42 if top else -.12, 0])); P_.append(P_[-1] + D * (L / 3)[:, None])
            st.ribbon(np.array(P_), np.full(m, .00030), np.tile(dark * .55, (m, 1)), 'brow', lambda P: np.broadcast_to([0, .5, -1.], P.shape), root=1., bone='lid_' + side if top else 'head')


def lid_edge(st, F, X, side, xx, yy):
    """the lid seen from the front at x, y"""
    from mathutils import Vector
    out = []; c = person.CENTRES(X)[side]
    for x, y in zip(xx, yy):
        h = st.tree.ray_cast(Vector((x, y, c[2] - .06)), Vector((0, 0, 1)), .1); z = h[0][2] if h[0] is not None else c[2] - .012; z = z if abs(z - c[2] + .0125) < .006 else c[2] - .0125; out.append((x, y, z))
    out = np.array(out); z = out[:, 2]; out[:, 2] = np.convolve(np.r_[z[:1].repeat(4), z, z[-1:].repeat(4)], np.ones(9) / 9, 'valid'); return out


def head_hair(st, F, dark, light, share, hat, top, burns=60, n=3400, fine=1., cut=1.):
    """what a hat leaves to be seen: sides, sideburns and nape"""
    r = st.rng; R, c = hat
    def zone(x, a, s, V):
        line = 1560 + 22 * np.cos(a / 60) * (a < 180) + np.clip((a - 120) / 90, 0, 1) * 150; line = np.where((a > 255) & (a < 330), 1660 + burns, line); line = np.where(a >= 330, 1722, line)
        if fine < 1: line = np.where(a < 175, 1582 + np.clip((a - 105) / 75, 0, 1) * 125, np.where(a < 262, 1722 + burns * .3, np.where(a >= 330, NAPE(a), line)))          # grown as on the scanned man
        z = sm(line - x, -14 / fine, np.where(a >= 330, NAPE_SOFT, 22 / fine) if fine < 1 else 22 / fine); z = np.where((a > 262) & (a < 337) & (x > 1686), 0, z)
        z = np.where((a >= 330) & (V[:, 1] < top - .176), 0, z); return z * (((V - c) @ R)[:, 1] < .012) * (a > (170 if fine == 1 else 104))
    n = int(n / fine ** 1.4); q, nn, x, y = st.roots(n, zone); lowd = sm(top - .10 - q[:, 1], 0, .07); nape = sm(x, 1690, 1780) * (np.abs(y) >= 330) * (fine < 1); L = (1 - .55 * nape) * cut * (.034 - .020 * lowd) * np.clip(r.normal(1, .18, n), .5, 1.4); front = np.abs(y) < 262
    d = np.where(front[:, None], [0, -1., .55], [0, -1., .12]) + r.normal(0, .14, (n, 3)); p = st.grow(q, nn, d, L, 3, stand=.28 - .16 * nape, drop=.25, wave=.07, lift=.0012 * (1 - .7 * nape) + .0045 * r.random(n) * (1 - .7 * lowd) * (1 - .8 * nape)); p = st.clump(p, 16, .5 if fine == 1 else .32); C = np.array([0, top - .10, F.E[2] + .085]); st.ribbon(p, .00105 * fine * np.clip(r.normal(1, .2, n), .5, 1.4), grey(r, n, dark, light, share), 'hair', lambda P: (P - C) * [1, .55, 1], root=.5)


def crown(st, F, m, dark, light, share, top, burns=30, n=3600, fine=1., part=-.030):
    """a man's own hair without a hat: parted on his left, combed over and back with a little oil, short at the sides. Every strand creeps along the skull"""
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    r = st.rng; E = F.E; N = m.normals(); tree = BVHTree.FromPolygons([tuple(v) for v in m.V], [tuple(int(i) for i in f) for f in m.F]); line = hairline(burns)
    q, nn, x, y = st.roots(n, lambda x, a, s, V: np.where((a > 262) & (a < 337) & (x > 1686), 0, sm(line(x, a) - x, -8, np.where(a >= 335, NAPE_SOFT, 20)) * (1 + 5 * (a < 200) * sm(x - line(x, a), -130, -40))) * (V[:, 1] > top - .176)); up = sm(q[:, 1], top - .080, top - .035); s_ = np.where(q[:, 0] > part, 1., -1.); back = sm(q[:, 2], E[2] + .02, E[2] + .12)
    over = np.c_[s_ * (1.0 - .6 * back), .1 * np.ones(n), .50 + 1.0 * back]; side = np.c_[0 * s_, -.85 * np.ones(n), .60 - .55 * back]; d = nrm(over * up[:, None] + side * (1 - up[:, None])) + r.normal(0, .07, (n, 3)); L = (.018 + .030 * up) * np.clip(r.normal(1, .15, n), .6, 1.4); h = r.random(n) ** 1.5 * (.0012 + .0042 * up); P = [q + nn * .0002]; k_ = 5
    for i in range(k_):
        t = (i + 1) / k_; d = d + np.array([0, -.25, 0]) * (1 - .8 * up)[:, None]; Q = np.empty_like(q); M = np.empty_like(q); step = P[-1] + nrm(d - nn * (d * nn).sum(1, keepdims=True)) * (L / k_)[:, None]
        for j in range(n): a = tree.find_nearest(Vector(step[j])); Q[j] = a[0]; M[j] = a[1]
        nn = nrm(nn * .3 + M * np.sign((M * nn).sum(1, keepdims=True))); P.append(Q + nn * (.0006 + h * np.sin(np.pi * min(.5, t * .7)))[:, None])
    p = st.clump(np.array(P), 20, .30); C = np.array([0, top - .10, E[2] + .085]); st.ribbon(p, .0021 * fine * np.clip(r.normal(1, .25, n), .4, 1.5), grey(r, n, dark, light, share), 'hair', lambda P: P - C, root=.6)


def hairline(burns): return lambda x, a: np.where(a < 175, 1575 + np.clip((a - 105) / 75, 0, 1) * 130, np.where(a < 262, 1722 + burns * .3, NAPE(a)))


def haired(m, col, burns, thick, man=True):
    """the scalp takes the colour of the hair (scan_tex.py paints it as combed hair in greys) and stands out by the thickness of the hair, so that no skin shines through"""
    k = scalped(m.px, burns) * (m.V[:, 1] > m.V[:, 1].max() - .176); _, inv = np.unique(np.round(m.V, 6), axis=0, return_inverse=True); inv = inv.ravel(); c = np.bincount(inv); f = inv[m.F]; q = np.bincount(inv, k) / c
    for _ in range(3): s_ = np.zeros(len(c)); c_ = np.zeros(len(c)); [(np.add.at(s_, f[:, i], q[f[:, j]]), np.add.at(c_, f[:, i], 1)) for i in range(3) for j in range(3) if i != j]; q = .4 * q + .6 * s_ / np.maximum(c_, 1)
    k = q[inv]; m.V = m.V + m.normals() * (thick * k ** 1.5)[:, None]; m.C[:, :3] = m.C[:, :3] * (1 - k[:, None]) + np.array(col) * k[:, None]; m.scalp = k > .5; return m


def updo(st, F, fc, dark, light, share, hat, bun, puff, n=3300, size=.042, front=1560, fine=False):
    """a woman's hair of the nineties: drawn up from the hairline over a soft roll to a coil on the crown, every lock of single strands"""
    r = st.rng; aim = np.array([bun[0], fc.top + bun[1], fc.c[2] + bun[2]]); C = np.array([0, fc.top - .10, F.E[2] + .085]); vol = lambda P: (P - C) * [1, .8, 1]
    def zone(x, a, s, V):
        line = womanline(a, s) + front - 1560; z = sm(line - x, -9, 14) * (1 + 2.4 * np.exp(-np.clip(line - x, 0, None) / 34)); return np.where(((a > 268) & (a < 337) & (x > 1688)) | (x < 1200), 0, z)      # below 1200 is the neck's own piece
    def flat(P):
        """what would stand up through the crown of the hat lies under it"""
        if hat is None: return P
        R, c = hat; q = (P - c) @ R; q[..., 1] = np.where(q[..., 1] > .004, .004 + .1 * (q[..., 1] - .004).clip(0, .03), q[..., 1]); return q @ R.T + c
    for m, wid, tone, lf, ck in ((n // 6, .0060, .55, .45, .2), (n, .00165, 1., 1., .45), (n // 9, .0006, 1.2, 1.25, 0)) if not fine else ((n // 6, .0060, .55, .45, .2), (int(n * .75), .0014, .95, 1., .45), (int(n * .5), .00042, 1.1, 1.12, .25), (n // 6, .00026, 1.2, 1.3, 0)):
        q, nn, x, y = st.roots(m, zone if wid < .005 else lambda x, a, s, V: zone(x + 34, a, s, V) * (zone(x, a, s, V) > 0)); sp = r.normal(1, .10, m); lock = np.sin(y / 17. + 2.1 * np.sin(x / 60.)); far = np.linalg.norm(aim - q, axis=1); Q = q - nn * .0006; path = [Q]; d = nrm(nrm(aim - q) + nn * .55); k = 6
        for i in range(k):
            t = (i + 1) / k; d = nrm(d * .45 + nrm(aim + np.c_[0 * sp, 0 * sp, 0 * sp] - Q) * .8); Q = Q + d * (np.minimum(far * .93, .135) / k)[:, None]; Q = st.out(Q, (.0015 + (puff * np.sin(np.pi * min(1, t * .62 + .10)) ** .8 * (1 + .10 * lock) * sp * lf))); path.append(Q)
        P = flat(np.array(path)); P = st.clump(P, 34, ck) if ck else P + r.normal(0, .0012, P.shape) * np.linspace(0, 1, k + 1)[:, None, None]
        st.ribbon(P, wid * np.clip(r.normal(1, .2, m), .6, 1.4), grey(r, m, dark, light, share, .15) * tone * (1 + .16 * lock[:, None]), 'hair', vol, root=.8, taper=.6, mix=.35, start=.85)
    # short hairs that escape at the nape, the temples and the brow
    m = 420; q, nn, x, y = st.roots(m, lambda x, a, s, V: zone(x, a, s, V) * np.exp(-((zone(x, a, s, V) - 2.2) / 1.2) ** 2) * np.where(a > 200, 1.6, .5)); d = np.where(np.abs(y)[:, None] > 200, [0, -1., .15], nrm(aim - q)) + r.normal(0, .5, (m, 3)); p = st.grow(q, nn, d, .020 * np.clip(r.normal(1, .4, m), .4, 2.2), 5, stand=.5, drop=.2, wave=.55); st.ribbon(flat(p), np.full(m, .00042), grey(r, m, dark, light, share), 'hair', vol, root=.9)
    m = 760; a0 = r.uniform(0, 6.283, m); ph = r.uniform(.15, 2.0, m); P = []                   # the coil
    for i in range(7): a = a0 + i * .20; rr = size * (.14 + .88 * np.sin(ph + .05 * np.sin(3 * a))) * (1 + .03 * np.sin(5 * ph + a0)); P.append(aim + np.c_[np.cos(a) * rr, .002 + size * .74 * np.cos(ph), np.sin(a) * rr])
    st.ribbon(flat(np.array(P)), .0027 * np.clip(r.normal(1, .2, m), .6, 1.4), grey(r, m, dark, light, share, .15) * (.80 + .22 * np.sin(9 * ph))[:, None], 'hair', lambda P: P - aim + [0, .02, 0], root=.85, taper=.5, mix=.35)


def wet(X, F, st):
    """the line of tears along each lower lid, and the red corner by the nose"""
    ms = []
    for side in 'lr':
        a, b, hi, lo = person.opening(X, side); c = person.CENTRES(X)[side]; xx = np.linspace(a + .0006, b - .0006, 22); e = lid_edge(st, F, X, side, xx, np.polyval(lo, xx) + .0001); V = []
        for q in e: V += [q + [0, -.0002, .0002], q + [0, .0004, .0009], q + [0, .0007, .0024]]
        Q = [(3 * i + j, 3 * i + 3 + j, 3 * i + 4 + j, 3 * i + 1 + j) for i in range(21) for j in range(2)]; T = np.array([t for q in Q for t in ((q[0], q[1], q[2]), (q[0], q[2], q[3]))]); m = Mesh(V, T, np.full((len(V), 2), .5), None, np.tile([.20, .10, .085, 1], (len(V), 1)), 'eyewet'); m.W[:, BI['head']] = 1
        n = np.cross(m.V[T[:, 1]] - m.V[T[:, 0]], m.V[T[:, 2]] - m.V[T[:, 0]]); m.F = T[:, ::-1] if n[:, 2].mean() > 0 else T; ms.append(g.tagged(m, 'eye'))
    return ms


# ---------------------------------------------------------------- cloth
def rib(d, w): return np.exp(-(d / w) ** 2) - .55 * np.exp(-((d - 1.65 * w) / (.95 * w)) ** 2)                 # a fold: a crest, and the hollow on its lower side


def along(P, line):
    """distance to a polyline in the plane, signed by side, and how far along (0..1)"""
    L = np.asarray(line, float); best = np.full(len(P), 9.); sd = best.copy(); tt = np.zeros(len(P))
    for j in range(len(L) - 1):
        a, d = L[j], L[j + 1] - L[j]; t = np.clip(((P - a) @ d) / (d @ d), 0, 1); v = P - a - t[:, None] * d; e = np.linalg.norm(v, axis=1); m = e < best; best[m] = e[m]; sd[m] = (np.where(v[:, 1] < 0, e, -e))[m]; tt[m] = ((j + t) / (len(L) - 1))[m]
    return sd, tt


def crease(w, q):
    """Wool falls in few, long, soft folds: they run aslant from the armpit and fan from the inside of the elbow and the back of the knee, and the cloth between them is smooth. The small bumps of the simulation go first, then the folds are pushed out along the smooth normal"""
    amp = w.near.get('amp', 1.2); puffed = 'su' in q.A and 'ua' in q.A          # a leg-of-mutton sleeve keeps the gathers it fell into
    H = w.H; A = q.A; y = w.y; nb = np.zeros(len(q.V)); [nb.__setitem__(L[0], 1) for L in g.loops(q)]; edge = np.clip(q.lap(nb[:, None], 5, .5)[:, 0] * 2.5, 0, 1)
    up = sm(q.V[:, 1], y['waist'] - .10, y['waist'] + .02) if V_top(q) > y['sh'] - .02 else .6 * np.ones(len(q.V)); S = q.lap(q.V, 2 if puffed else w.near.get('smooth', 24), .5); q.V = q.V + (S - q.V) * (up * (1 - edge))[:, None]          # cloth of 6.5 mm: this takes away what is narrower than about 4 cm
    V = q.V; N = Mesh(q.lap(V, 10, .5), q.tris()).normals(False); h = np.zeros(len(V))
    def limb(j, u, fwd):
        a, b, c = (H[BI[x]] for x in j); lo = (u < 1)[:, None]; d1, d2 = (b - a) / np.linalg.norm(b - a), (c - b) / np.linalg.norm(c - b); ax = np.where(lo, d1, d2); o = np.where(lo, a, b); v = V - o; v = v - ax * (v * ax).sum(1, keepdims=True); v /= np.maximum(np.linalg.norm(v, axis=1, keepdims=True), 1e-9)
        F_ = nrm(fwd - ax * (ax @ fwd)[:, None]); return (v * F_).sum(1), np.arctan2((v * np.cross(ax, F_)).sum(1), (v * F_).sum(1)), np.linalg.norm(b - a)
    def spiral(u, ph, ln, u0, u1, p0, turn, amp, wd):
        """one fold winding slowly down a sleeve or leg from u0 to u1, dying away at both ends"""
        t = np.clip((u - u0) / (u1 - u0), 0, 1); d = np.angle(np.exp(1j * (ph - p0 - turn * t))) * .055; return amp * rib(d, wd) * np.sin(np.pi * t) ** .7
    if 'ua' in A and (A['aw'] > .5).any():
        for s, sg in (('_r', 1), ('_l', -1)):
            on = (A['aw'] > .35) & (V[:, 0] * sg > 0); u = A['ua']; c, ph, ln = limb(('upperarm' + s, 'lowerarm' + s, 'hand' + s), u, np.array([sg * -.25, 0, -1.])); e = np.zeros(len(V)); inner = (.5 + .5 * c) ** 1.3
            for k, (u0, sl, am) in enumerate(((.80, -.17, .0075), (.99, .03, .0085), (1.19, .20, .0060))): e += am * inner * rib((u - u0 - sl * (1 - c) - .03 * np.sin(ph + k)) * ln, .0145)          # three folds from the crook of the arm
            e = e * (.45 if puffed else 1); e += 0 if puffed else spiral(u, ph, ln, .06, .86, sg * 1.9, -sg * 1.5, .0052, .015) + spiral(u, ph, ln, .25, 1.02, -sg * 2.5, -sg * 1.1, .0036, .016) + spiral(u, ph, ln, 1.12, 1.86, sg * .9, sg * 1.3, .0040, .013); h += e * on * sm(A['aw'], .35, .6)
    if 'aw' in A and V[:, 1].max() > y['sh'] - .02:
        zc = H[BI['neck_01']][2] + .01; body = 1 - sm(A['aw'], .3, .6); P = V[:, :2]; ys = y['sh']; yw = y['waist']; fr = V[:, 2] < zc; tr = ys - yw
        for sg in (-1, 1):
            k_ = 1. if sg > 0 else .82                                                                 # a body is never the same on both sides
            for f, l, am, wd in ((1, [(.168, -.105), (.135, -.36 * tr), (.085, -.70 * tr)], .0062 * k_, .015), (1, [(.170, -.085), (.125, -.075), (.080, -.045)], .0042, .012), (0, [(.170, -.10), (.125, -.42 * tr), (.055, -.86 * tr)], .0066 * k_, .017), (0, [(.170, -.08), (.115, -.085), (.045, -.070)], .0040, .014)):
                d, t = along(P, [(sg * a, ys + b_) for a, b_ in l]); h += am * rib(d, wd * (1 + .5 * t)) * (1 - t) ** .7 * sm(t, 0, .12) * body * (fr == bool(f))
            d, t = along(P, [(sg * .172, yw + .040), (sg * .120, yw + .012), (sg * .060, yw + .022)]); h += .0050 * k_ * rib(d, .013) * (1 - t) ** .6 * body * np.where(fr, .7, 1.1)
    if 'ul' in A and V[:, 1].min() < y['knee'] - .1 and not hasattr(w, 'coat'):
        for s, sg in (('_r', 1), ('_l', -1)):
            on = (A['lw'] > .35) & (V[:, 0] * sg > 0); u = np.clip(A['ul'], 0, 2.2); c, ph, ln = limb(('thigh' + s, 'calf' + s, 'foot' + s), u, np.array([0, 0, -1.])); e = np.zeros(len(V)); back = (.5 - .5 * c) ** 1.2
            for u0, sl, am in ((.92, -.09, .0060), (1.08, .08, .0055)): e += am * back * rib((u - u0 - sl * (1 + c)) * ln, .016)
            e += spiral(u, ph, ln, 1.10, 1.80, sg * 1.2, sg * 1.4, .0042, .015)
            for k, u0 in enumerate((1.72, 1.86)): e += (.0050 + .0014 * k) * np.clip(.55 + .5 * np.cos(ph - 1.2 * (-1) ** k), 0, 1) * rib((u - u0 - .04 * np.sin(ph + 2.2 * k + sg)) * ln, .014)          # breaks on the boot
            h += e * on
    q.V = V + N * (amp * h * (1 - edge))[:, None]


def covered(ms, w, i, j, lo, hi):
    """take away what a buttoned coat always hides of pieces i to j of w.out: the back, and the front between lo and hi. After hide(), which would eat into the new edges"""
    z = w.H[BI['neck_01']][2] - .01
    for k in [k for k, m in enumerate(ms) if hasattr(m, 'under')]: m = ms[k]; h = (m.V[:, 2] > z) | ((m.V[:, 1] > lo) & (m.V[:, 1] < hi)); ms[k] = m.sub(~h[m.F].all(1))
    ms[:] = [m for m in ms if len(m.F)]


def V_top(q): return q.V[:, 1].max()


def match(p, ms, who):
    """the colour of each part becomes that of the figure now in use, so that its middle and far levels, its colourings and its factors hold for the near one too. The factors are read from public/models/people-<who>.glb"""
    import json, struct
    f_ = f"{os.environ.get('PUB', mh.ROOT + '/public')}/models/people-{who}.glb"; b = open(f_ if os.path.exists(f_) else f'{mh.ROOT}/public/models/people-{who}.glb', 'rb').read(); js = json.loads(b[20:20 + struct.unpack('<I', b[12:16])[0]]); old = next(n['extras']['dyes'] for n in js['nodes'] if 'dyes' in n.get('extras', {})); new = outfits.looks(p, ms)['dyes']; k = {}
    for o, n in zip(old[1:], new[1:]):
        for t, c in o['tint'].items():
            if t == '0' or t not in n['tint'] or max(c + n['tint'][t]) > 5.9: continue
            if t not in k or min(c) > min(k[t][1]): k[t] = (np.array(n['tint'][t]) / np.array(c), c)
    for m in ms + [p['hair']]:
        t = np.round(m.C[:, 4] * 255).astype(int)
        for i, (f, _) in k.items():
            m.C[t == int(i), :3] *= f
        if m is p['hair']: m.C[t == g.TAGS.index('hair'), :3] *= p.get('hairgain', 1.)
    print('   colours matched to people-' + who, {g.TAGS[int(i)]: np.round(f, 2).tolist() for i, (f, _) in k.items()})


class OnFront:
    """rays from the front that would slip through the opening and land inside the back are moved outwards until they meet the front"""
    def __init__(s, sf, z): s.sf, s.z = sf, z
    def ray(s, o, d):
        for k in range(16):
            r = s.sf.ray([o[0] + np.sign(o[0]) * .003 * k, *o[1:]], d)
            if r[0][2] < s.z: break
        return r


def front(w, sf, ps, bx, double, e0, e1, vb, hw, thr):
    """a front that really laps over, left over right for a man and right over left for a woman, and lapels with a straight, thick edge. w.near: side +1 when the edge lies on the wearer's right; lw width of the lapel; peak"""
    sd = w.near.get('side', 1); lw = w.near.get('lw', 1.); peak = w.near.get('peak', True)
    ys = np.linspace(vb + .002, e0, 26); far = double + .05; edge = sd * (double + .026) + bx; k = np.linspace(0, 1, 7); k = 1 - k if sd > 0 else k; XY = np.stack([np.stack([[edge - sd * q * far, y_] for q in k]) for y_ in ys])
    if not double: far, edge = .046, sd * .024 + bx; XY = np.stack([np.stack([[edge - sd * q * far, y_] for q in k]) for y_ in ys])
    off = (lambda j: 1 - j) if sd > 0 else (lambda j: j); sf = OnFront(sf, w.H[BI['neck_01']][2] - .005); lap = g.panel(sf, XY, .0012, .0030, roll=(lambda i, j: -.0150 * sm(np.array(off(j)), .55, .85)) if double else (lambda i, j: -.0200 * sm(np.array(off(j)), .78, 1.))); ps += lap
    for q in lap if double else (): m = (edge - q.V[:, 0]) * sd > .97 * far; q.V[m, 2] += .014          # the far edge goes well under the cloth
    top = w.y['neck'] - .010
    for sg in (-1, 1):
        ts = np.r_[np.linspace(0, .80, 18), .84, .845, .92, 1.]; W_ = lw * (np.interp(ts, [0, .06, .25, .55, .80, .84, .845, 1.], [.004, .024, .050, .072, .088, .092, .052, .044]) if peak else np.interp(ts, [0, .06, .25, .55, .80, .84, .845, 1.], [.004, .022, .050, .070, .080, .078, .050, .044]))
        if double and sg == sd: W_ = np.where(ts < .8, np.interp(ts, [0, .04, .3, .8], [double + .022, double + .027, double + .030, .088 * lw]), W_)
        rise = np.interp(ts, [0, .5, .80, .84, .845, 1], [0, 0, .010, .022, -.004, -.006]) if peak else np.interp(ts, [0, .5, .80, .84, .845, 1], [0, 0, -.004, -.006, -.010, -.006]); yy = vb - .004 + (top - vb + .004) * ts
        A = [(sg * (hw(np.array([v]))[0] - .001), v) for v in yy]; XY = np.stack([np.stack([[x + sg * W_[i] * q, v + rise[i] * q] for q in np.linspace(0, 1, 7)]) for i, (x, v) in enumerate(A)])[::-1]
        if sg < 0: XY = XY[:, ::-1]
        near_fold = (lambda j: 1 - j) if sg < 0 else (lambda j: j); ps += g.panel(sf, XY, .0060, .0028, roll=lambda i, j, q=near_fold: .0060 * np.exp(-((q(j)) / .28) ** 2) + .0015 * q(j) - .0050 * (i < .17))


def sewn(w, p, s, sg, u1=.17, u0=-.06):
    """the head of a full sleeve, sewn to the armhole of the bodice: the first hand's breadth is a gathered bridge from the seam to the puff, in place of what crumpled there"""
    a, b = w.H[BI['upperarm' + s]], w.H[BI['lowerarm' + s]]; d = nrm(b - a); x = nrm(np.cross(d, [0, 0, 1.])); z = np.cross(x, d); L = [w.coat.V[l] for l, c in g.loops(w.coat) if abs((w.coat.V[l].mean(0) - a)[0]) < .09 and abs((w.coat.V[l].mean(0) - a)[1]) < .12 and len(l) > 12]
    if not L: print('   no armhole found', s); return p
    S = max(L, key=len); WS = w.coat.W[[l for l, c in g.loops(w.coat) if len(l) == len(S) and np.allclose(w.coat.V[l], S)][0]]; c0 = S.mean(0); e = S - c0; th = np.mod(np.arctan2(e @ z, e @ x), 2 * np.pi); o = np.argsort(th); S = np.stack([np.interp(np.arange(180) * np.pi / 90, np.r_[th[o] - 2 * np.pi, th[o], th[o] + 2 * np.pi], np.tile(S[o][:, k], 3)) for k in range(3)], 1)
    t3 = np.r_[th[o] - 2 * np.pi, th[o], th[o] + 2 * np.pi]; WS = np.stack([np.interp(np.arange(180) * np.pi / 90, t3, np.tile(WS[o][:, k], 3)) for k in range(WS.shape[1])], 1)
    S = (np.roll(S, 2, 0) + np.roll(S, 1, 0) + S + np.roll(S, -1, 0) + np.roll(S, -2, 0)) / 5; R = S - S.mean(0); R -= np.outer(R @ d, d); R = nrm(R); u = p.A['ua']; q = np.mod(np.arctan2(p.A['su'], p.A['cu']), 2 * np.pi)
    def ring(v):
        m = np.abs(u - v) < .022; k = np.argsort(q[m]); Q, t = p.V[m][k], q[m][k]; A = np.stack([np.interp(np.arange(180) * np.pi / 90, np.r_[t - 2 * np.pi, t, t + 2 * np.pi], np.tile(Q[:, j], 3)) for j in range(3)], 1)
        for _ in range(3): A = (np.roll(A, 1, 0) + 2 * A + np.roll(A, -1, 0)) / 4
        return A
    E, E2 = ring(u1), ring(u1 + .05); ln = np.linalg.norm(E - S, axis=1, keepdims=True); m0 = (R * .85 + d * .55) * ln * 1.3; m1 = nrm(E2 - E) * ln * .9; i = np.where(u < u1 + .05)[0]; t = np.clip((u[i] - u0) / (u1 - u0), 0, 1)[:, None]; j = q[i] * 90 / np.pi; j0 = j.astype(int) % 180; f = (j % 1)[:, None]; at = lambda A: A[j0] * (1 - f) + A[(j0 + 1) % 180] * f
    P = at(S) * (2 * t ** 3 - 3 * t ** 2 + 1) + at(m0) * (t ** 3 - 2 * t ** 2 + t) + at(E) * (3 * t ** 2 - 2 * t ** 3) + at(m1) * (t ** 3 - t ** 2); g_ = np.sin(q[i] * 27 + 1.3 * np.sin(q[i] * 5)) * (.6 + .4 * np.sin(q[i] * 7 + 1)); P += (at(R) * .55 + d * .45) * (g_ * .0034 * np.sin(np.pi * t[:, 0] ** .6) ** .8)[:, None]
    wt = at(WS); wt = wt * (1 - sm(t, .0, .8)) + p.W[i] * sm(t, .0, .8); p.W[i] = wt / wt.sum(1, keepdims=True)          # the seam moves with the bodice's own edge
    # the seam is bound with a cord of the same stuff, thin on the shoulder and thick under the arm, where cloth and sleeve gape
    B = S.copy()
    for _ in range(24): B = (np.roll(B, 1, 0) + 2 * B + np.roll(B, -1, 0)) / 4
    k_ = sm(c0[1] + .030 - B[:, 1], 0, .045); rr = (.0028 + .0100 * k_ + .0080 * sm(c0[1] - .015 - B[:, 1], 0, .030))[None, :, None]; T = nrm(np.roll(B, -1, 0) - np.roll(B, 1, 0)); O = R - T * (R * T).sum(1, keepdims=True); O = nrm(O); Z = np.cross(T, O); f_ = np.linspace(0, 2 * np.pi, 11)[:, None, None]; cord = g.sheet(B[None] + O[None] * .002 + rr * (O[None] * np.cos(f_) + Z[None] * np.sin(f_)), np.repeat(WS[None], 11, 0), True, 1 if sg > 0 else 2)
    if ((cord.V - np.tile(B, (11, 1))) * cord.normals()).sum() < 0: cord.F = [f0[::-1] for f0 in cord.F]
    w.cords = getattr(w, 'cords', []) + [cord]
    back = np.clip(u0 - u[i], 0, .2)[:, None]; P += back * (-at(R) * .06 - d * .02) - (t < .02) * at(R) * .0015; k = sm(u[i], u1 - .02, u1 + .05)[:, None]; p.V[i] = P * (1 - k) + p.V[i] * k; return p


# ---------------------------------------------------------------- people
HANG = dict(index=[(8, -4, 0), (-8, 0, 0), (-4, 0, 0)], middle=[(4, 0, 0), (-10, 0, 0), (-5, 0, 0)], ring=[(0, 3, 0), (-12, 0, 0), (-6, 0, 0)], pinky=[(-2, 7, 0), (-14, 0, 0), (-6, 0, 0)], thumb=[(4, -15, 0), (4, -8, 0), (14, 0, 0)])


BARE = False          # set by build.py for bare-<name>: the same man with his hat off
def collar_clear(w, neck, gap=.0022):
    """a stand-up collar was cut for the plain neck: where the real nape is thicker it came through. The collar goes out as a whole there, both its sides alike"""
    c = w.H[BI['neck_01']]; V = neck.V; ok = (V[:, 1] > c[1] - .06) & (V[:, 1] < c[1] + .12) & (V[:, 2] > c[2] - .02); N = neck.normals()[ok]; V = V[ok]; t = KD(V)
    for m in w.out:
        if g.TAGS[int(round(m.C[0, 4] * 255))] not in ('linen', 'collar', 'coat', 'shirt', 'vest', 'tie'): continue
        k = np.where((np.abs(m.V[:, 0]) < .10) & (m.V[:, 1] > c[1] - .03) & (m.V[:, 1] < c[1] + .10) & (m.V[:, 2] > c[2] - .01))[0]
        if not len(k): continue
        j = np.array([t.find(tuple(m.V[i]))[1] for i in k]); d = ((m.V[k] - V[j]) * N[j]).sum(1); far = np.linalg.norm(m.V[k] - V[j], axis=1); push = np.where(far < .025, np.clip(gap - d, 0, .014), 0); s_ = KD(m.V[k]); print('   collar', g.TAGS[int(round(m.C[0, 4] * 255))], len(k), 'near', int((far < .025).sum()), 'deepest %.4f' % d.min(), 'pushed', int((push > 0).sum()))
        e = np.array([max(push[i] * (1 - r / .016) for _, i, r in s_.find_range(tuple(v), .016)) for v in m.V[k]]); m.V[k] += N[j] * (e * sm(m.V[k, 2], c[2] - .01, c[2] + .015))[:, None]


def looks_of(who): return {**outfits.LOOKS[who], 'variants': []} if BARE else outfits.LOOKS[who]


def figure(who, base, lean, body, face, cloth, dress, hat=None, spare=(), eyes=0, kind=None, hands=None, neck=1.49, scan=None, **k):
    """who: the figure whose near level this is. base: face targets of the clothes' body, as in outfits.py, so that rig and cut agree. lean: targets of the head. body: (age, man, seed, fat) of its old sculpture.
    face: age, seed, fat, bone (how far the skull shows), deep, hair (dark, light, share), and how full beard, moustache and brows are. dress(w, X): puts the clothes on, returns the pieces a coat hides"""
    if BARE: hat, spare = None, ()
    X = mh.body(base); w = wear.Wearer(X, cloth.pop('rng')); w.near = dict(size=.0065, keep=1, crease=crease, front=front, **cloth); man = body[1]; XH, whole = mixed(X, scan) if scan else (deeper(mh.body(lean), face.get('deep', .0032)), None); hands = {**dict(age=.8, veins=.3, cords=.6, cut=.16), **(hands or {})}
    F = sculpted(XH, face['age'], face['seed'], face['fat'], face.get('bone', 1.), man); sculpt.LAST['F'] = F; XD = XH.copy(); XD[[] if scan else np.asarray(F.h.m.src)] = (XH[[]] if scan else moved(F, F.h.m.V, F.h.N))
    if scan: face['burns'] = scan.get('burns')
    under = dress(w, X)
    if man and hasattr(w, 'coat'):          # of the shirt under a coat only the front is kept: its back and armpits came through as white patches
        for i, m in enumerate(w.out):
            if g.TAGS[int(round(m.C[0, 4] * 255))] == 'shirt': w.out[i] = m.sub(((np.abs(m.V[:, 0]) < w.near.get('shirt', .088)) & (m.V[:, 2] < w.H[BI['neck_01']][2]))[m.F].all(1))
    fc = hair.Face(XD); whole = hm = whole or head(XH, F, neck); hf = None; alt = []; lady = hat and hat['kind'] == 'lady'
    if man: collar_clear(w, whole)
    if hat:
        fine = lambda h: {**h, 'extra': {**(h.get('extra') if isinstance(h.get('extra'), dict) else {}), 'fine': True}} if not isinstance(h.get('extra'), str) else h
        hat = {q: (fc.top - (.046 if v is None else .052) if q == 'y' and not isinstance(v, float) else v) for q, v in hat.items()}; yh = wd.hat(w, fc, **fine(hat)); hf = w.hat_frame; px = hm.px
        for n, h in spare: o = len(w.out); wd.hat(w, fc, **{**fine(h), 'y': yh}); alt.append((n, w.out[o:])); del w.out[o:]
        w.hat_frame = hf; hm = outfits.tucked(hm, hf, .000 if lady else .034); hm.px = px[hm.idx]
    if scan and scan.get('fine'):          # the better heads: heads.py
        import heads; hm.jaw = whole.jaw[hm.idx] if hat else whole.jaw; return heads.put_on(who, XH, F, w, hm, hf, fc, alt, face, scan, hands, under, man, k)
    if scan: px, jw = hm.px, whole.jaw; haired(hm, (np.array(face['hair'][0]) * (1 - face['hair'][2]) + np.array(face['hair'][1]) * face['hair'][2]) / .8, face['burns'], .0016 if hat or not man else .0050)
    st = Strands(hm, np.random.default_rng(face['seed'] % 97), None); dark, light = (np.array(c) / .8 for c in face['hair'][:2]); share = face['hair'][2]
    face_hair(st, F, dark, light, XH, share * .9, **{q: face[q] for q in ('beard', 'moustache', 'brow', 'droop', 'lash', 'sweep', 'fine') if q in face})
    if man and not hat: crown(st, F, hm, dark, light, share * .9, fc.top, burns=face.get('burns', 30), fine=face.get('fine', 1.))
    elif man: head_hair(st, F, dark, light, share * .9, hf, fc.top, burns=face.get('burns', 60), fine=face.get('fine', 1.))
    else: face['updo'] = {**face['updo']}; updo(st, F, fc, dark, light, share, hf, **face['updo'])
    q = {j: v for j, v in hands.items() if j != 'hang'}; hs = [curl(scanhand(XH, None, s, cut=hands['cut']) if scan else hand(XH, s, **q), s, hands.get('hang', HANG)) for s in ('_r', '_l')]; fl = Mesh.join([hm] + hs, 'skinhd'); sc_ = np.r_[hm.scalp, np.zeros(len(fl.V) - len(hm.V), bool)] if hasattr(hm, 'scalp') else None; fl.W = person.lids(XH, fl.V, fl.W); inner(fl, XH, (scan or {}).get('mouth', 1.)); ey = person.eyes(XH, eyes, white=.90); ey.C[:, :3] *= [.80, .78, .75]
    None if scan else save_bake('near-' + who, [whole] + hs, XH, face, man, hands)
    p = dict(X=XH, skin=fl, eyes=ey, hair=Mesh.join(st.parts, 'hairstrand'), extra=[], wear=w, spare=alt, looks=looks_of(who), atlas=2048, **k); p['wet'] = wet(XH, F, st); p['centres'] = person.CENTRES(XH if scan else sculpt.head(X, *body)); p['match'] = who
    if sc_ is not None: p['scalp'] = sc_
    if scan:          # how far each point goes with the lower jaw, for src/world/speak.ts
        ms_ = [fl, p['hair']]; k_ = whole.V[:, 1] < whole.V[:, 1].max(); from_ = whole.V[k_]; tree_ = KD(from_); p['jaw'] = [np.array([whole.jaw[k_][tree_.find(tuple(v))[1]] if v[1] > 1.45 else 0 for v in q.V]) for q in ms_]
    if who == 'lady':          # between the collar of the coat and its back a little of the nape shows: it takes the coat's shade there
        k_ = sm(fl.V[:, 2], -.01, .01) * (1 - sm(fl.V[:, 1], w.y['neck'] + .004, w.y['neck'] + .012)) * (np.abs(fl.V[:, 0]) < .10); fl.C[:, :3] *= (1 - .86 * k_)[:, None]
    p['match'] = who; p['hairgain'] = face.get('gain', 1.)
    if under:
        p['under'] = under
        for m in w.out[under[0]:under[1]]: m.under = True
    sculpt.LAST['F'] = F; return p


def under_cuffs(w, h, s):
    """the wrist inside the stiff cuff is made thinner, so that it stays inside when the hand turns"""
    if s not in getattr(w, 'cuffed', {}): return h
    c, d, lo, hi = w.cuffed[s]; t = (h.V - c) @ d; e = h.V - c - t[:, None] * d; h.V = h.V - e * (.13 * (1 - sm(t, hi - .012, hi - .001)) * (np.linalg.norm(e, axis=1) < .06))[:, None]; return h


def over_cuffs(w, gap=.004):
    """the stiff cuff turned with the forearm alone and came through the sleeve in white patches as soon as the arm moved: it goes with the end of the sleeve now, and where that lies closer than the cuff it is lifted over it, its layers in their order"""
    from mathutils.kdtree import KDTree
    tag = lambda m: g.TAGS[int(round(m.C[0, 4] * 255))]; coats = [m for m in w.out if tag(m) == 'coat']; V, W = np.concatenate([m.V for m in coats]), np.concatenate([m.W for m in coats])
    for q in [m for m in w.out if tag(m) in ('cuffs', 'linen') and abs(m.V[:, 0].mean()) > .28]:
        s = '_r' if q.V[:, 0].mean() > 0 else '_l'; d = nrm(w.H[BI['hand' + s]] - w.H[BI['lowerarm' + s]]); c = q.V.mean(0); t = (q.V - c) @ d; r = np.linalg.norm(q.V - c - t[:, None] * d, axis=1); lo, hi = t.min(), t.max(); at = np.linspace(lo, hi, 7); R = np.maximum.accumulate([r[np.abs(t - x) < (hi - lo) / 5].max() for x in at]); most = 0
        i = np.where((np.abs((V - c) @ d) < .05) & (np.linalg.norm(V - c, axis=1) < .08))[0]; kd = KDTree(len(i)); [kd.insert(tuple(V[a]), int(a)) for a in i]; kd.balance(); q.W[:] = np.mean([W[[h[1] for h in kd.find_n(tuple(v), 40)]].mean(0) for v in q.V], 0)          # stiff: one weight for all of it, or its two layers cross
        t = (V - c) @ d; e = V - c - t[:, None] * d; r = np.linalg.norm(e, axis=1); k = sm(t, lo - .030, lo) * (r < .075) * (t < hi + .02); up = np.maximum(np.interp(t, at, R) + gap - r, 0) * k; j = np.where((np.abs(t) < .12) & (r < .10))[0]; f = e[j] / np.maximum(r[j], 1e-4)[:, None]; b1 = nrm(np.cross(d, [0, 0, 1.])); P = np.c_[t[j], f @ b1 * .042, f @ np.cross(d, b1) * .042]          # place on the sleeve, whatever the layer
        kd = KDTree(len(P)); [kd.insert(tuple(v), i) for i, v in enumerate(P)]; kd.balance(); near_ = [[h[1] for h in kd.find_range(tuple(v), .011)] for v in P]; u = np.array([up[j][n].max() for n in near_]); u = np.array([u[n].mean() for n in near_]); lift = np.zeros(len(V)); lift[j] = u; V = V + e / np.maximum(r, 1e-4)[:, None] * lift[:, None]; most = u.max(); o = 0          # all layers by what the innermost needs
        for m in coats: m.V = V[o:o + len(m.V)].copy(); o += len(m.V)
        w.__dict__.setdefault('cuffed', {})[s] = (c, d, lo, hi)
        print('   cuff%s goes with the sleeve, which was lifted %.1f mm at most' % (s, 1000 * most))


def gentleman(who='gentleman'):
    arms = dict(arms__l_upperarm_shoulder_muscle_decr=.7)
    def dress(w, X):
        y = w.y; wear.boots(w); wear.trousers(w, (.085, .083, .085), ease=.013); wear.shirt(w, under=True); wear.cuffs(w, outfits.WHITE, u0=1.78, u1=1.98, rmin=.0365, rmax=.0395, puff=.0005, thick=.002, slim=.003); o = len(w.out); wear.vest(w, (.045, .044, .046), neck=.15); u = (o, len(w.out), y['waist'] - .040, y['neck'] - .229); wear.stand_collar(w, wings=.024); wear.bow_tie(w, (.05, .015, .02), size=.9)
        wd.coat(w, (.031, .030, .031), hem=.60, seam=y['waist'] - .015, tight=1., ease=.021, sleeve=.023, vb=y['neck'] - .23, fasten=y['waist'] - .02, cut=.05, cutp=.8, lapel=.062, buttons=3, double=.050, cuff=1.945, pockets=True, breast=False, flare=.004, dirt=.05, fbend=3.); over_cuffs(w); return u
    return figure(who, {**mh.macro(1, 54, .38, .62), **outfits.face(**arms, head__head_rectangular=.4, nose__nose_hump_incr=.5, nose__nose_scale_vert_incr=.5, chin__chin_prominent_incr=.2, eyes__l_eye_bag_incr=.6, head__head_age_incr=.4)},
        {**mh.macro(1, 54, .38, .62), **outfits.face(**arms, head__head_rectangular=.35, head__head_fat_decr=.35, nose__nose_hump_incr=.55, nose__nose_scale_vert_incr=.35, nose__nose_width1_decr=.45, nose__nose_scale_depth_incr=.35, cheek__l_cheek_bones_incr=.55, cheek__l_cheek_volume_decr=.35, eyebrows__eyebrows_trans_forward=.6, eyes__l_eye_push1_in=.35, eyes__l_eye_eyefold_down=.35, eyes__l_eye_bag_incr=.35, head__head_age_incr=.4)},
        (.85, True, 1910, .3), dict(age=.62, seed=1910, fat=.22, hair=((.085, .060, .042), (.34, .318, .285), .33), fine=.65, brow=.1), dict(rng=31), dress,
        dict(kind='bowler', tint=(.024, .022, .021), tilt=(3, 2)), [('top', dict(kind='top', tint=(.012, .012, .014), tilt=(3, -1))), ('felt', dict(kind='felt', tint=(.060, .055, .050), tilt=(2, -3)))], scan=SKINS['near-' + who], eyes=1, scale=1.0, height=1.75, clips=['stroll', 'walk_man', 'idle_b', 'talk'])


def lady():
    def dress(w, X):
        y = w.y; c = (.056, .050, .047); pale = (.20, .19, .18); wear.boots(w, female=True); o = len(w.out); wd.bodice(w, (.44, .43, .40), 'cloth_cotton', lace=outfits.WHITE, under=.12); w.out[o].bare = (.14, y['neck'] - .202, .04); u = (o, len(w.out) - 1, y['waist'] - .10, y['neck'] - .204); wd.gored(w, c)
        wd.coat(w, pale, hem=y['hip'] - .03, seam=y['waist'] - .01, tight=1., ease=.014, arms=False, kind='rest', vb=y['neck'] - .20, buttons=3, bx=-.012, fasten=y['waist'] + .01, lapel=.092, flare=.075, pockets=False, breast=False); wd.gigot(w, pale, kind='folded'); wd.nape(w, pale, 'cloth_wool', .014, down=.064, over=w.bodice, inside=True); w.out[-1] = g.tagged(w.out[-1], 'coat'); return u
    return figure('lady', {**mh.macro(0, 41, .42, .50), **outfits.face(head__head_oval=.3, head__head_age_incr=.25, nose__nose_hump_incr=.35, nose__nose_scale_vert_incr=.3, chin__chin_prominent_incr=.2, eyes__l_eye_bag_incr=.3)},
        {**mh.macro(0, 38, .42, .46), **outfits.face(head__head_oval=.5, head__head_fat_decr=.25, head__head_age_incr=.12, nose__nose_hump_incr=.30, nose__nose_scale_vert_incr=.2, nose__nose_width1_decr=.35, chin__chin_prominent_incr=.15, cheek__l_cheek_bones_incr=.45, cheek__l_cheek_volume_decr=.15, mouth__mouth_lowerlip_volume_incr=.25)},
        (.34, False, 1966, .25), dict(age=.13, seed=1966, fat=.30, bone=.38, deep=.0010, hair=((.050, .030, .019), (.10, .062, .038), .25), beard=0, moustache=0, brow=.3, lash=1.12, updo=dict(bun=(0., -.074, .086), puff=.026)), dict(rng=131, side=-1, lw=1.05, peak=False, amp=.8, plastron=.14, flat=.075, sew=sewn, open=.012, armhole=.035), dress,
        dict(kind='lady', tint=(.022, .020, .021), brim=.105, tilt=(-7, 5), y=None, extra=dict(ribbon=(.026, .024, .026), feather=(.026, .024, .026), flowers=[(.13, .035, .05), (.05, .035, .06), (.16, .07, .08)], n=6)), [('straw', dict(kind='lady', brim=.100, tint=(.24, .175, .10), tilt=(-6, 7), extra=dict(ribbon=(.05, .02, .03), feather=(.22, .19, .15), flowers=[(.26, .22, .17), (.15, .07, .12)], n=9, plumes=((-1., .05, (.3, .9, .4), .16),))))],
        hands=dict(age=.3, veins=.10, cords=.35), scan=SKINS['near-lady'], neck=1.545, scale=.945, height=1.66, clips=['walk_woman_b', 'walk_woman', 'walk_umbrella_woman', 'idle_c', 'talk'])


def bourgeoise():
    dark = (.034, .030, .032); pale = (.22, .21, .195)
    def dress(w, X): wear.boots(w, female=True); wd.bodice(w, pale); wd.gigot(w, pale, size=.120, kind='folded'); wd.gored(w, dark, trim=[(.10, .118)]); wd.belt(w, w.bodice, w.y['waist'] + .016, dark, h=.056, mat='cloth_wool', buckle=None, lift=.014); wd.nape(w, pale, 'cloth_wool', .012, down=.058, out=.014, over=w.bodice); w.out[-1] = g.tagged(w.out[-1], 'bodice')          # collar of the same stuff; a waistband over both edges
    return figure('bourgeoise', {**mh.macro(0, 29, .35, .48), **outfits.face(head__head_oval=.6, nose__nose_scale_vert_incr=.2, nose__nose_point_up=.3, mouth__mouth_cupidsbow_incr=.4, cheek__l_cheek_bones_incr=.3, chin__chin_width_decr=.4)}, {}, (.12, False, 1903, .3), dict(age=.1, seed=1903, fat=.3, bone=.3, hair=((.095, .056, .030), (.17, .11, .065), .25), fine=.65, beard=0, moustache=0, brow=.3, lash=1.1, updo=dict(bun=(0., -.078, .086), puff=.024)), dict(rng=23, amp=.8, sew=sewn, armhole=.035), dress,
        dict(kind='lady', tint=(.20, .145, .080), brim=.098, y=None, tilt=(-7, 6), extra=dict(ribbon=(.030, .025, .030), feather=(.030, .026, .028), flowers=[(.20, .035, .05), (.26, .13, .12), (.30, .24, .17)], n=7)), [('boater', dict(kind='boater', tint=(.40, .31, .18), tilt=(-3, 3))), ('black', dict(kind='lady', brim=.090, tint=(.022, .020, .021), tilt=(-6, 7), band=(.02, .018, .02), extra=dict(ribbon=(.022, .02, .022), feather=(.024, .022, .024), n=0, plumes=((-.7, .055, (.35, .95, .10), .18), (-1.1, .05, (.2, .9, .5), .18), (-1.6, .045, (-.1, .7, .8), .16)))))],
        scan=SKINS['near-bourgeoise'], eyes=1, hands=dict(age=.1, veins=.05, cords=.3), neck=1.545, scale=.935, height=1.64, clips=['walk_woman', 'idle_c', 'talk'])


def rolled(w, tint, wide=0., step=.003):
    """a wide sleeve turned up three times over the elbow: three thick turns, each a little narrower than the one above, so that one sees it was rolled and not cut short. wide: for a man's thicker arm; step: how much narrower each turn is"""
    o = len(w.out)
    for u0, u1, r in ((.90, 1.03, wide), (.98, 1.10, wide - step), (1.05, 1.165, wide - 2 * step)): wear.cuffs(w, tint, u0=u0, u1=u1, thick=.009, puff=.004, rmin=.060 + r, rmax=.068 + r)
    w.out[o:] = [g.tagged(m, 'cuffs') for m in w.out[o:]]          # light cloth is taken for white linen otherwise and stays white whatever the blouse is dyed


def buttoned(w, tint, n=7):
    """a strip down the front of a blouse from collar to waistband, with small buttons"""
    y = w.y; sf = g.Surface(w.shirt); top, low = y['neck'] - .012, y['waist'] + .012; w.add(g.finish(g.panel(sf, g.rows_between([(-.014, top), (-.014, low)], [(.014, top), (.014, low)], 24, 2), .0012, .0022), 'cloth_cotton', np.array(tint) * 1.03)); w.out[-1] = g.tagged(w.out[-1], 'shirt'); bs = []
    for yy in np.linspace(top - .035, low + .035, n): a, N, k = sf.ray([0, yy, -1], [0, 0, 1]); bs.append(g.button(a + N * .0036, N, k, .0058, .003))
    w.add(g.finish(bs, 'horn', (.55, .52, .46)))


def laundress():
    white = (.47, .455, .42)
    def dress(w, X):
        y = w.y; wear.boots(w, (.03, .024, .02), female=True); wear.shirt(w, white, roll=1.12, ease=.015, sleeve=.034, grow=.26, blouse=.030, low=y['waist'] + .010, full=.040, pleats=.0055); buttoned(w, white); rolled(w, white); wd.skirt(w, (.135, .115, .11), front=.25, side=.30, back=.43, hem=.085, pleats=.8, gather=.004, dirt=.4)
        wear.long_apron(w, (.18, .195, .225), top=y['waist'] + .016, hem=.20, wrap=1.45); wd.fallcollar(w, *wear.neck_curve(w, 44, .002, .006, .25), white, 'cloth_cotton', .014, .030, point=.3); wd.nape(w, white, 'cloth_cotton', .012, down=.052, out=.014, over=w.shirt); w.out[-1] = g.tagged(w.out[-1], 'shirt')
        wd.belt(w, w.shirt, y['waist'] + .026, (.15, .162, .19), h=.054, mat='cloth_cotton', buckle=None, lift=.007, lip=.022)          # the apron's band, tied all the way round over the edge of the blouse
    return figure('laundress', {**mh.macro(0, 34, .55, .58), **outfits.face(head__head_round=.5, nose__nose_width2_incr=.3, chin__chin_width_incr=.2, cheek__l_cheek_volume_incr=.3)}, {}, (.25, False, 1938, .5), dict(age=.25, seed=1938, fat=.5, bone=.3, hair=((.055, .032, .02), (.11, .07, .045), .25), fine=.65, beard=0, moustache=0, brow=.3, lash=1., updo=dict(bun=(0., -.012, .060), puff=.018)), dict(rng=71, amp=.8, smooth=10), dress,
        scan=SKINS['near-laundress'], eyes=0, hands=dict(age=.5, veins=.2, cords=.4, cut=.86), scale=.92, height=1.61, clips=['walk_woman', 'idle_c', 'talk'])


def customer(who='customer'):
    """the same café customer in his brown suit"""
    brown = (.115, .088, .060)
    def dress(w, X):
        y = w.y; wear.boots(w, (.05, .028, .016)); wear.trousers(w, brown, ease=.014, leg=.026); wear.shirt(w, under=True); wear.cuffs(w, outfits.WHITE, u0=1.86, u1=1.98, rmin=.0345, rmax=.0385, puff=.0005, thick=.002); o = len(w.out); wear.vest(w, brown, neck=.13); u = (o, len(w.out), y['waist'] + .012, y['neck'] - .40); wear.stand_collar(w, turn=.034); wear.bow_tie(w, (.03, .045, .09), size=.80, y=-.016, fwd=.024)
        wd.coat(w, brown, 'cloth_tweed', hem=y['hip'] - .06, seam=y['hip'] + .055, vb=y['neck'] - .17, vw=.062, lapel=.045, fasten=y['waist'] + .03, cut=.10, cutp=1.2, buttons=3, cuff=1.94, sleeve=.024, flare=.012, dirt=0., gather=.0015); return u
    return figure(who, {**mh.macro(1, 45, .55, .66)}, {}, (.5, True, 1931, .5), dict(age=.5, seed=1931, fat=.5, bone=0., hair=((.080, .058, .042), (.30, .27, .235), .45), beard=.36, moustache=0.85, droop=.88, sweep=.62, brow=.03, burns=30, fine=.65), dict(rng=67, lw=.72, peak=False, open=.018, flat=.06, amp=1.), dress,
        dict(kind='bowler', tint=(.022, .019, .018), tilt=(3, -2)), [('boater', dict(kind='boater', tint=(.42, .33, .19), tilt=(2, 3))), ('cap', dict(kind='cap', tint=(.060, .050, .040), tilt=(2, 4), cloth='cloth_tweed'))], eyes=2, scan=SKINS['near-' + who], scale=.99, height=1.73, clips=['sit_idle', 'sit_sip', 'sit_smoke', 'walk_man', 'read_paper', 'idle_a'])


def workman():
    arms = dict(arms__l_upperarm_shoulder_muscle_decr=.7); blue = (.125, .134, .152)
    def dress(w, X):
        y = w.y; wear.boots(w, (.045, .032, .022)); wear.trousers(w, (.075, .052, .034), 'cloth_velvet', ease=.018, leg=.034, hem=.046, baggy=.012, dirt=.45); wear.shirt(w, (.36, .35, .33), under=True)
        wd.coat(w, blue, 'cloth_cotton', hem=y['hip'] - .13, seam=y['hip'] + .05, ease=.022, sleeve=.027, puff=.024, grow=.10, bend=.35, neck='fall', buttons=3, fasten=y['sh'] - .13, pockets=False, breast=False, crease=.12, arm=.011, torso=.010, dirt=.5, gather=.005, flare=.03, bx=0.)
    return figure('workman', {**mh.macro(1, 41, .66, .50), **outfits.face(**arms, head__head_square=.5, nose__nose_width2_incr=.4, chin__chin_width_incr=.4, chin__chin_jaw_drop_decr=.2, cheek__l_cheek_inner_decr=.4, ears__l_ear_wing_incr=.4)},
        {**mh.macro(1, 43, .66, .46), **outfits.face(**arms, head__head_square=.5, head__head_fat_decr=.25, nose__nose_width2_incr=.3, nose__nose_hump_incr=.25, nose__nose_scale_depth_incr=.3, chin__chin_width_incr=.4, chin__chin_jaw_drop_decr=.2, cheek__l_cheek_bones_incr=.5, cheek__l_cheek_inner_decr=.4, eyebrows__eyebrows_trans_forward=.6, eyes__l_eye_eyefold_down=.3, ears__l_ear_wing_incr=.35)},
        (.7, True, 1917, .2), dict(age=.55, seed=1917, fat=.2, hair=((.055, .034, .022), (.20, .165, .13), .18), fine=.65, beard=0, moustache=.85, droop=1.15, sweep=.45, brow=.1, burns=30), dict(rng=43, amp=1., smooth=10, shirt=.040), dress,
        dict(kind='cap', tint=(.045, .045, .052), y='cap', tilt=(4, 3), extra='glazed'), [('felt', dict(kind='felt', tint=(.070, .052, .038), tilt=(-3, 5))), ('beret', dict(kind='beret', tint=(.028, .030, .042), tilt=(4, -6)))], scan=SKINS['near-workman'], eyes=0, hands=dict(age=.9, veins=.22, cords=.7), neck=1.47, scale=.965, height=1.69, clips=['walk_man', 'push_cart', 'idle_a', 'talk'])


def porter():
    """a man at work in the warm days of the end of May: loose collarless shirt with the sleeves rolled up, wide flannel sash, corduroys, neckerchief, broad straw hat. After the wool carders of reference/street-trades/1899-cardeurs-de-matelas-*"""
    linen = (.40, .385, .35)
    def dress(w, X):
        y = w.y; wear.boots(w, (.045, .032, .022)); wear.trousers(w, (.085, .064, .044), 'cloth_velvet', ease=.018, leg=.036, hem=.046, waist=.035, baggy=.014, dirt=.5); wear.shirt(w, linen, roll=1.12, ease=.013, sleeve=.030, grow=.20, blouse=.016, low=y['waist'] - .045, full=.012, pleats=.0030); buttoned(w, linen, n=4); rolled(w, linen, .014, .007)
        wd.sash(w, w.shirt, y['waist'] + .000, (.120, .030, .026)); scarf(w, w.shirt, (.060, .070, .110))
    return figure('porter', {**mh.macro(1, 32, .62, .44), **outfits.face(arms__l_upperarm_shoulder_muscle_decr=.5)}, {}, (.5, True, 1907, .1), dict(age=.4, seed=1907, fat=.1, hair=((.10, .060, .034), (.20, .13, .08), .3), beard=0, moustache=.7, brow=.1, burns=30), dict(rng=47, amp=1., smooth=10), dress,
        dict(kind='straw', tint=(.40, .31, .17), band=(.05, .045, .045), y=None, tilt=(-3, 3)), [('cap', dict(kind='cap', tint=(.050, .046, .044), tilt=(4, 3)))], scan=SKINS['near-porter'], eyes=1, hands=dict(age=.7, veins=.3, cords=.6, cut=.86), neck=1.47, scale=.975, height=1.71, clips=['walk_man', 'push_cart', 'idle_a', 'talk'])


def waiter():
    """the garçon: black waistcoat, white sleeves, long apron; seen from a metre away in the café"""
    K = outfits.BLACK
    def dress(w, X):
        wear.boots(w); wear.trousers(w, K); wear.shirt(w); wear.cuffs(w, (.52, .51, .48), rmin=.0345, rmax=.0385); wear.vest(w, K, chain=True, bottom=w.y['waist'] - .022, points=0.); wear.stand_collar(w, wings=.02); wear.bow_tie(w)
        for i, m in enumerate(w.out):
            if g.TAGS[int(round(m.C[0, 4] * 255))] == 'trousers': a = np.abs(m.V[:, 0]) < .15; w.out[i] = m.sub(~(a & (m.V[:, 1] < 1.052) & (m.V[:, 1] > .72) & (m.V[:, 2] < -.02))[m.F].all(1))
        from mathutils import Vector
        bt = g.bvh(w.vest.V, w.vest.F)          # the shirt came through the waistcoat on the shoulder: under it, it keeps 7 mm away
        for i, m in enumerate(w.out):
            if g.TAGS[int(round(m.C[0, 4] * 255))] != 'shirt': continue
            V = m.V.copy()
            for j, v in enumerate(m.V):
                h = bt.find_nearest(Vector(v), .03)
                if h[0] is None: continue
                P, N = np.array(h[0]), np.array(h[1]); d = v - P; o = d @ N; side = np.linalg.norm(d - N * o)
                if o > -.007: V[j] = v - N * (o + .007) * (1 - sm(side, .002, .016))
            m.V = V
        wear.long_apron(w)
    return figure('waiter', {**mh.macro(1, 38, .42, .52), **outfits.face(arms__l_upperarm_shoulder_muscle_decr=.6)}, {}, (.4, True, 1896, .2), dict(age=.4, seed=1896, fat=.3, bone=0., hair=((.050, .030, .019), (.13, .10, .075), .10), fine=.6, beard=0, moustache=0, droop=.66, sweep=1.25, brow=.1, burns=20), dict(rng=11), dress,
        scan=SKINS['near-waiter'], eyes=0, scale=.985, height=1.72, clips=['walk_man', 'waiter_walk_tray', 'waiter_serve', 'idle_a', 'talk'])


def scarf(w, on, tint, y0=-.012):
    """a soft square, rolled and knotted at the throat; its two ends go down inside the jacket"""
    P, O, a = wear.neck_curve(w, 96, y0, .010, 0.); n = len(P); d = np.minimum(a, 2 * np.pi - a); r = 14; T = nrm(np.roll(P, -1, 0) - np.roll(P, 1, 0)); up = nrm(np.cross(T, O)); up *= np.sign(up[:, 1:2]); rows = []; W = wear.neckW(n, .45); tw = np.random.default_rng(4).uniform(0, 6, 4)
    for i in range(r):
        b = -i * 2 * np.pi / r; f = 1 + .16 * np.sin(5 * b + 9 * a + tw[0]) + .10 * np.sin(3 * b - 14 * a + tw[1]) + .05 * np.sin(23 * a + tw[2]); q = (sm(d, .10, .5) * .35 + .65) * (1 - .62 * sm(d, 1.0, 1.9)); rows.append(P + O * (.007 - .006 * sm(d, 1.0, 1.9) + np.cos(b) * .0085 * f * q)[:, None] + up * (np.sin(b) * .017 * f * q)[:, None])
    ps = [g.sheet(np.stack(rows + rows[:1]), np.stack([W] * (r + 1)), True)]; c = P[0] + O[0] * .014 + np.array([0, -.004, 0]); k = np.arange(20) * 2 * np.pi / 20
    t_ = np.linspace(-1, 1, 12); ps.append(g.sheet(np.stack([c + np.c_[np.sin(k) * .0165 * np.sqrt(max(1 - v * v, .001)) * (1 + .10 * np.sin(4 * k + 3 * v)), np.full(20, -v * .0165), -np.cos(k) * .0125 * np.sqrt(max(1 - v * v, .001)) * (1 + .12 * np.sin(5 * k - 4 * v))] for v in t_]), np.broadcast_to(W[0], (12, 20, len(BONES))).copy(), True))
    sf = g.Surface(on)
    for sg, ln, sp in ((1, .092, .010), (-1, .078, .013)):
        v = np.linspace(0, 1, 18); L_ = [(c[0] + sg * (.002 + sp * q ** .8) - (.008 + .013 * q), c[1] - .008 - ln * q) for q in v]; R_ = [(c[0] + sg * (.002 + sp * q ** .8) + (.008 + .013 * q), c[1] - .008 - ln * q) for q in v]; ps += g.panel(sf, g.rows_between(L_, R_, 18, 13), .004, .002, roll=lambda i, j, s_=sg: .010 * (1 - i) + .0042 * np.sin(j * 16 + s_ + i * 1.5) * (.4 + .6 * i))
    w.add(g.finish(ps, 'silk', tint, uvscale=1.6)); w.out[-1].C[:, 4:6] = [g.TAGS.index('tie') / 255, 1]


def anklet(w, tint, h=.020):
    """the stitched top of a boot: the shoe's own upper edge ran jagged through the stocking"""
    for s, sg, reg in (('_r', 1, 3), ('_l', -1, 4)):
        B = w.boot.V[w.boot.V[:, 0] * sg > 0]; top = np.percentile(B[:, 1], 99) - .012; R = B[np.abs(B[:, 1] - top) < .018]; c = (R.min(0) + R.max(0)) / 2; r = np.ptp(R, axis=0) / 2 + .003; a = np.arange(36) * 2 * np.pi / 36; W = np.zeros((36, len(BONES)), np.float32); W[:, BI['calf' + s]] = .8; W[:, BI['foot' + s]] = .2; dip = .012 * np.sin(a) ** 2
        ring = lambda o, yy: np.c_[c[0] + np.sin(a) * (r[0] + o), yy - dip, c[2] - np.cos(a) * (r[2] + o)]; m = g.finish(wear.orient_out(g.sheet(np.stack([ring(-.012, top + h * .55), ring(-.001, top + h * .75), ring(.0022, top + h * .55), ring(.0026, top), ring(.0010, top - h), ring(-.006, top - h * 1.2)]), np.stack([W] * 6), True, reg), (c[0], None, c[2])), 'leather', tint); w.add(m); w.out[-1].C[:, 4] = g.TAGS.index('boots') / 255
        for q in w.out:
            if g.TAGS[int(round(q.C[0, 4] * 255))] == 'stockings': k = (1 - sm(q.V[:, 1], top + .01, top + .06)) * (q.V[:, 0] * sg > 0); q.V[:, [0, 2]] += (c[[0, 2]] - q.V[:, [0, 2]]) * (.16 * k)[:, None]; q.V[:, 1] = np.maximum(q.V[:, 1], .10)


def saddled(w, kn):
    """after the coat: the breeches end inside their knee bands, and no shirt lies in the armpits"""
    for i, m in enumerate(w.out):
        t = g.TAGS[int(round(m.C[0, 4] * 255))]
        if t == 'trousers':
            k = 1 - sm(m.V[:, 1], kn + .004, kn + .045)
            for s, sg in (('_r', 1), ('_l', -1)):
                a, b = w.H[BI['calf' + s]], w.H[BI['foot' + s]]; u = np.clip((a[1] - m.V[:, 1]) / (a[1] - b[1]), 0, 1)[:, None]; c = a + (b - a) * u; q = k * (m.V[:, 0] * sg > 0); d = m.V - c; d[:, 1] = 0; rr = np.linalg.norm(d, axis=1); m.V -= d * (np.clip(rr - .061, 0, .035) / np.maximum(rr, 1e-6) * q)[:, None]; W1 = np.zeros_like(m.W); W1[:, BI['calf' + s]] = 1; q = (1 - sm(m.V[:, 1], kn + .030, kn + .105)) * (m.V[:, 0] * sg > 0); m.W = m.W * (1 - q[:, None]) + W1 * q[:, None]          # the band and the cloth just over it go with the shin alone
        if t == 'shirt': w.out[i] = m.sub((np.abs(m.V[:, 0]) < .088)[m.F].all(1))
    # scraps of cloth, a few centimetres each, stood off the hem behind (one threw a ragged shade over it left of the saddle): what hangs on nothing there goes
    for i, m in enumerate(w.out):
        if g.TAGS[int(round(m.C[0, 4] * 255))] != 'coat' or not len(m.F): continue
        F = np.array(m.F); inv = np.unique(np.round(m.V, 5), axis=0, return_inverse=True)[1].ravel(); lab = np.arange(inv.max() + 1); e = np.concatenate([np.stack([inv[F[:, k]], inv[F[:, (k + 1) % F.shape[1]]]], 1) for k in range(F.shape[1])])
        while True:
            was = lab.copy(); t = np.minimum(lab[e[:, 0]], lab[e[:, 1]]); np.minimum.at(lab, e[:, 0], t); np.minimum.at(lab, e[:, 1], t); lab = lab[lab]
            if (lab == was).all(): break
        c = lab[inv]; n = np.bincount(c, minlength=len(lab)); scrap = (n[c] < 500) & (m.V[:, 2] > 0) & (m.V[:, 1] < w.y['waist'] - .06)
        if scrap.any(): print('   scraps at the hem: %d points' % scrap.sum(), m.V[scrap].min(0).round(3), m.V[scrap].max(0).round(3)); w.out[i] = m.sub(~scrap[F].any(1))
    # Seat and coat tails lie on each other and must move as one. Copying weights point by point left the tails 70% on the thigh over a seat that was 25% on it, and one cut through the other:
    # so one smooth field of weights in space is made from the breeches, and both take it.
    tag = lambda m: g.TAGS[int(round(m.C[0, 4] * 255))]; tr = [m for m in w.out if tag(m) == 'trousers']; T = np.concatenate([m.V for m in tr]); TW = np.concatenate([m.W for m in tr]).astype(float); on = T[:, 1] > .70; T, TW = T[on], TW[on]
    _, inv = np.unique(np.floor(T / .010).astype(int), axis=0, return_inverse=True); inv = inv.ravel(); n = np.bincount(inv); cV = np.stack([np.bincount(inv, T[:, j]) for j in range(3)], 1) / n[:, None]; cW = np.stack([np.bincount(inv, TW[:, j]) for j in range(TW.shape[1])], 1) / n[:, None]
    def field(V):
        out = []
        for i in range(0, len(V), 2000):
            d2 = (((V[i:i + 2000, None] - cV[None]) * [1, .8, 1]) ** 2).sum(2); e = np.exp(-(d2 - d2.min(1, keepdims=True)) / (2 * .032 ** 2)); out.append(e @ cW / e.sum(1, keepdims=True))
        out = np.concatenate(out); b = .65 * sm(V[:, 2], -.04, .06)[:, None]; P1 = np.zeros_like(out); P1[:, BI['pelvis']] = 1; return out * (1 - b) + P1 * b          # behind, seat and tail hang from the hips: led by the thighs they wrapped round the saddle like tights
    ct = [m for m in w.out if tag(m) == 'coat' and len(m.V)]; low = min(m.V[m.W[:, g.ARMS].sum(1) < .3][:, 1].min() for m in ct if len(m.F) > 1500); print('   coat hem at %.3f, waist %.3f' % (low, w.y['waist']))
    from mathutils import Vector
    co = w.coat.keep(w.coat.A['aw'] < .4); bt = g.bvh(co.V, co.F)          # the seat lies in the coat's shade, so where it comes through near the hem it shows as black slits: it keeps 11 mm behind the coat
    for m in tr:
        D = np.zeros_like(m.V); key, inv = np.unique(np.round(m.V, 5), axis=0, return_index=True, return_inverse=True)[1:]; inv = inv.ravel(); Dk = np.zeros((len(key), 3)); n_ = 0
        for j, i in enumerate(key):
            v = m.V[i]
            if v[1] < low - .06 or v[1] > w.y['waist']: continue
            h = bt.find_nearest(Vector(v), .035)
            if h[0] is None: continue
            P, N = np.array(h[0]), np.array(h[1]); d = (v - P) @ N; gap = .011 * (1 - sm(h[3], .014, .034))
            if d > -gap: Dk[j] = -N * (d + gap) * (1 - sm(h[3], .014, .034)); n_ += 1
        f = inv[np.array(m.F)] if not isinstance(m.F, np.ndarray) else inv[m.F]; e = np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]); e = np.concatenate([e, e[:, ::-1]]); dg = np.maximum(np.bincount(e[:, 0], minlength=len(key)), 1)[:, None]
        for _ in range(3): Dk = np.where(np.linalg.norm(Dk, axis=1, keepdims=True) > 0, Dk, .9 * np.stack([np.bincount(e[:, 0], Dk[e[:, 1], c], len(key)) for c in range(3)], 1) / dg)
        m.V = m.V + Dk[inv]; print('   seat kept behind the coat at %d points, up to %.1f mm' % (n_, 1000 * np.linalg.norm(Dk, axis=1).max()))
    for m in ct + tr + [w.coat]:
        k = (1 - sm(m.V[:, 1], w.y['waist'] - .05, w.y['waist'] + .05)) * (m.W[:, g.ARMS].sum(1) < .3)
        if any(m is t for t in tr): k = k * sm(m.V[:, 1], low - .10, low - .02); m.whole = w.y['waist'] - .04
        i = np.where(k > 0)[0]
        if len(i): m.W = m.W.copy(); m.W[i] = m.W[i] * (1 - k[i, None]) + field(m.V[i]) * k[i, None]


# a cyclist's body: the waist narrower than the chest, back and calves of one who rides every day. The head is as it was, so hats and hair fit
FIT = {'torso/measure-waist-circ-decr': .6, 'torso/torso-muscle-dorsi-incr': .5, 'torso/torso-vshape-incr': .5, 'hip/hip-scale-horiz-decr': .25, 'legs/measure-calf-circ-incr': .06, **{'legs/%s-lowerleg-%s' % (s, k): v for s in 'lr' for k, v in (('muscle-incr', .25), ('scale-horiz-incr', .45))}}


def rider(foot=False):
    """the player: seen from behind and from the side for the whole game, so the coat is cut and draped on the saddle, with the hands on the bars. foot: the same clothes cut and draped on the standing man (near-walker, clothes only): carried over from the saddle the sleeves were pinched at the elbow and the breeches stood out behind the knee"""
    kind = 'stand' if foot else 'ride'
    tweed = (.155, .125, .085); arms = dict(arms__l_upperarm_shoulder_muscle_decr=.5)
    def dress(w, X):
        y = w.y; kn = y['knee'] - .085; lt = (.055, .030, .018); wear.boots(w, lt); wd.stockings(w, (.075, .080, .070), y['knee'] - .04); anklet(w, lt)
        wear.trousers(w, tuple(.80 * c for c in tweed), 'cloth_tweed', ease=.016, leg=.026, hem=.040, baggy=.024 if foot else .016, cut=kn, dirt=0., kind='stand+step' if foot else 'ride'); wd.garter(w, kn, tuple(.80 * c for c in tweed), 'cloth_tweed', h=.050, t=.015, top=-.003); wear.shirt(w, under=True)
        wear.cuffs(w, outfits.WHITE, u0=1.86, u1=1.975, rmin=.0345, rmax=.0385, puff=.0005, thick=.002); o = len(w.out); wear.vest(w, tweed, 'cloth_tweed', neck=.13, vw=.038); [setattr(m, 'bare', (.05, y['neck'] - .180)) for m in w.out[o:]]; u = (o, len(w.out), y['waist'] - .06, y['neck'] - .30); wear.stand_collar(w, h=.040, turn=.026); scarf(w, [w.layers[-1], w.layers[-2]], (.105, .020, .018))
        wd.coat(w, tweed, 'cloth_tweed', hem=y['hip'] - (.040 if foot else .070), seam=y['hip'] + .05, ease=.014, sleeve=.019, tight=.8 if foot else .5, pad=.016, vb=y['neck'] - .16, vw=.060, lapel=.042, fasten=y['waist'] - .035, buttons=4, cuff=1.95, flare=.010, gather=.0010, dirt=0., kind=kind, saddle=not foot, even=None if foot else dict(top=y['waist'] + .004, hem=y['hip'] - .048, rise=.040, ease=.008, flare=.005), breast=False, pockets=False, style='norfolk', gain=1.6); saddled(w, kn)
        yb = y['waist'] + .010          # the pleats of the back are in the fold map (drape.py): laid strips broke through the cloth as black cuts, twice
        wd.belt(w, w.coat, yb, np.array(tweed) * .95, mat='cloth_tweed', h=.042, buckle=(.30, .22, .11), lift=.0045, at=-.62, loops=(-1.9, 1.9, -2.70, 2.70))
        for m in w.out:                                     # the herringbone at its true size, a hand has some ten rows of it
            if m.mat == 'cloth_tweed': m.uv = m.uv * 1.45
        return u
    p = figure('rider', {**mh.macro(1, 28, .55, .42), **FIT, **outfits.face(**arms, head__head_oval=.5, chin__chin_prominent_incr=.3, nose__nose_scale_vert_incr=.2)}, {}, (.2, True, 1987, .15), dict(age=.2, seed=1987, fat=.15, bone=0., hair=((.085, .048, .026), (.12, .075, .042), .15), beard=0, moustache=.42, droop=.55, sweep=1.3, brow=.03, burns=20, fine=.65), dict(rng=113, amp=.8, smooth=9, open=-.004, flat=.05, lw=.62, peak=False), dress,
        dict(kind='cap', tint=tweed, y='cap', tilt=(2, -2), cloth='cloth_tweed'), [('boater', dict(kind='boater', tint=(.42, .33, .19), tilt=(4, 0)))], eyes=2, scan=SKINS['near-rider'], scale=.99, height=1.73, clips=['ride_bicycle', 'walk_man', 'idle_a'])
    p['clothes_only'] = foot; return p

def oldworkman():
    c = (.066, .070, .084)
    def dress(w, X):
        y = w.y; wear.boots(w, (.05, .036, .026)); wear.trousers(w, (.060, .050, .040), 'cloth_velvet', ease=.018, leg=.034, hem=.044, baggy=.014, dirt=.6); wear.shirt(w, (.34, .32, .29), under=True)
        wd.coat(w, c, 'cloth_cotton', hem=y['hip'] - .30, seam=y['hip'] + .02, ease=.026, sleeve=.030, puff=.026, grow=.10, bend=.35, neck='fall', buttons=2, fasten=y['sh'] - .13, pockets=False, breast=False, crease=.14, arm=.011, torso=.011, dirt=.6, gather=.006, flare=.06, bx=0.)
    return figure('oldworkman', {**mh.macro(1, 66, .45, .50), **outfits.face(arms__l_upperarm_shoulder_muscle_decr=.8)}, {}, (1.15, True, 1980, .05), dict(age=1., seed=1980, fat=.1, bone=0., hair=((.14, .13, .115), (.40, .385, .35), .6), fine=.7, beard=1.1, moustache=1.1, droop=1.2, sweep=.55, brow=.5, burns=60), dict(rng=151, amp=1., smooth=10), dress,
        dict(kind='felt', tint=(.045, .038, .032), y=None, tilt=(-2, 4)), [('cap', dict(kind='cap', tint=(.040, .040, .046), tilt=(4, 3)))], scan=SKINS['near-oldworkman'], eyes=1, neck=1.47, scale=.95, height=1.66, clips=['walk_old', 'idle_a', 'talk', 'push_cart', 'stroll'])


def cabman():
    drab = (.060, .062, .078)
    def dress(w, X):
        y = w.y; wear.boots(w); wear.trousers(w, (.05, .05, .055), ease=.016, leg=.026, dirt=.3); wear.shirt(w, under=True); wear.stand_collar(w, (.45, .44, .41), turn=.03)
        wd.coat(w, drab, hem=.36, seam=y['waist'] - .03, ease=.028, sleeve=.030, neck='fall', double=.062, buttons=5, bmat='brass', btint=(.50, .42, .22), fasten=y['waist'] - .06, cut=.045, cutp=1.1, pockets=True, breast=False, flare=.075, dirt=.3, crease=.24, bend=2., gather=.002)
    return figure('cabman', {**mh.macro(1, 58, .42, .78), **outfits.face(arms__l_upperarm_shoulder_muscle_decr=.7)}, {}, (.95, True, 1924, .7), dict(age=.8, seed=1924, fat=.7, bone=0., hair=((.17, .145, .115), (.40, .375, .33), .55), fine=.65, beard=0, moustache=1.3, droop=1.35, sweep=.5, brow=.4, burns=110), dict(rng=57), dress,
        dict(kind='coachman', tint=(.025, .024, .024), tilt=(2, 1)), [('bowler', dict(kind='bowler', tint=(.022, .020, .019), tilt=(2, -3)))], scan=SKINS['near-cabman'], eyes=1, neck=1.47, scale=.975, height=1.70, clips=['drive_cab', 'idle_a', 'walk_man'])


def policeman():
    navy = (.024, .027, .042); silver = (.62, .62, .64)
    def dress(w, X):
        y = w.y; wear.boots(w); wear.trousers(w, navy); wear.shirt(w, under=True); wd.coat(w, navy, hem=y['hip'] - .15, seam=y['hip'] + .05, ease=.018, tight=.7, neck='stand', double=.055, buttons=6, bmat='brass', btint=silver, fasten=y['waist'] - .03, pockets=False, breast=False, flare=.03, gather=.0015)
        wd.belt(w, w.coat, y['waist'] - .01, (.014, .013, .013), buckle=silver)          # no cape: on a warm day it stays at the station (inferred), and over the tunic it read as a second coat
    return figure('policeman', {**mh.macro(1, 40, .55, .56), **outfits.face(arms__l_upperarm_shoulder_muscle_decr=.5)}, {}, (.5, True, 1959, .4), dict(age=.5, seed=1959, fat=.4, bone=0., hair=((.150, .092, .048), (.24, .155, .085), .30), fine=.65, beard=0, moustache=.62, droop=.80, sweep=1.35, brow=.1, burns=15), dict(rng=101), dress,
        dict(kind='kepi', tint=navy, band=(.018, .020, .032), y=None), scan=SKINS['near-policeman'], eyes=3, scale=1.0, height=1.75, clips=['stroll', 'idle_b', 'idle_a', 'walk_man'])


def grandmother():
    """black gathered blouse with long full sleeves, dark apron, grey hair parted and knotted low; no hat. No shawl: draped over the arms it looked like a jumper, at every length"""
    def dress(w, X):
        y = w.y; black = (.030, .029, .033); wear.boots(w, female=True); wear.shirt(w, black, ease=.014, sleeve=.028, grow=.20, blouse=.022, low=y['waist'] + .010, full=.022, pleats=.0050); buttoned(w, black); wear.cuffs(w, black, thick=.004, puff=.003, rmin=.040, rmax=.050); wd.skirt(w, (.050, .043, .040), front=.27, side=.33, back=.43, hem=.10, pleats=.8, gather=.004, dirt=.3)
        ap = (.060, .057, .064); wear.long_apron(w, ap, top=y['waist'] + .016, hem=.17, wrap=1.6); wd.belt(w, w.shirt, y['waist'] + .026, ap, h=.054, mat='cloth_cotton', buckle=None, lift=.007, lip=.022); wd.fallcollar(w, *wear.neck_curve(w, 44, .002, .006, .25), black, 'cloth_cotton', .016, .030, point=.3); wd.nape(w, black, 'cloth_cotton', .012, down=.052, out=.014, over=w.shirt); w.out[-1] = g.tagged(w.out[-1], 'shirt')          # without it the bare nape shows through a slit under the collar
    return figure('grandmother', {**mh.macro(0, 66, .35, .62), **outfits.face(head__head_age_incr=.6, nose__nose_hump_incr=.4, eyes__l_eye_bag_incr=.5, mouth__mouth_upperlip_volume_decr=.5)}, {},
        (1.05, False, 1945, .2), dict(age=1., seed=1945, fat=.2, bone=.8, hair=((.17, .16, .145), (.42, .40, .37), .5), beard=0, moustache=0, brow=.3, lash=.6, updo=dict(bun=(0., -.050, .080), puff=.008)), dict(rng=83, amp=.8), dress, eyes=1, scan=SKINS['near-grandmother'], hands=dict(age=1.1, veins=.5, cords=.6, cut=.86), scale=.90, height=1.57, clips=['walk_old', 'idle_c', 'talk'])


def schoolboy():
    """black smock with white collar and belt, short trousers, beret"""
    def dress(w, X):
        y = w.y; black = (.034, .034, .040); wear.boots(w, (.05, .035, .024)); wd.stockings(w, (.030, .030, .034), y['knee'] + .01); wear.trousers(w, (.07, .07, .08), ease=.014, leg=.030, cut=y['knee'] + .02, dirt=0.); wear.shirt(w, under=True)
        wd.coat(w, black, 'cloth_cotton', hem=y['knee'] + .10, seam=y['hip'] + .06, ease=.020, sleeve=.027, puff=.018, grow=.09, bend=.5, neck='fall', collar_tint=outfits.WHITE, buttons=5, fasten=y['waist'], pockets=False, breast=False, crease=.35, arm=.006, torso=.004, gather=.005, flare=.055, bx=0.); wd.belt(w, w.coat, y['waist'] + .005, (.03, .018, .012))
    return figure('schoolboy', {**mh.macro(.75, 10, .45, .48), **outfits.face(cheek__l_cheek_volume_incr=.3, ears__l_ear_wing_incr=.5, nose__nose_point_up=.4)}, {},
        (0., True, 1952, .5), dict(age=0., seed=1952, fat=.7, bone=0., hair=((.075, .043, .021), (.17, .105, .055), .35), burns=0, beard=0, moustache=0, brow=.3, lash=.9), dict(rng=91, amp=.8), dress,
        dict(kind='beret', tint=(.025, .028, .045), y=None, tilt=(8, 4)), [('cap', dict(kind='cap', tint=(.035, .035, .042), tilt=(5, -4)))], eyes=2, scan=SKINS['near-schoolboy'], hands=dict(age=0., veins=0., cords=.1, cut=.86), scale=.765, height=1.34, clips=['walk_man', 'idle_a', 'idle_b', 'talk'])


def schoolgirl():
    """full frock to the calf, white pinafore apron and collar, black stockings, straw hat, hair tied behind. A loose smock like the boy's made a man's dust coat of it. After reference/crowds-clothing/1895-enfants-d-ouvriers-*-ph104.jpg"""
    smock, white = (.27, .28, .30), (.42, .405, .37)
    def dress(w, X):
        y = w.y; wear.boots(w, (.035, .028, .024), female=True); wd.stockings(w, (.030, .030, .034), y['knee'] + .04); wear.shirt(w, smock, ease=.013, sleeve=.027, grow=.18, blouse=.018, low=y['waist'] + .010, full=.020, pleats=.0045); wear.cuffs(w, smock, thick=.004, puff=.003, rmin=.034, rmax=.046); w.out[-1] = g.tagged(w.out[-1], 'cuffs')
        wd.skirt(w, smock, front=.20, side=.24, back=.30, hem=y['knee'] - .13, pleats=.9, gather=.004, dirt=.3); wear.long_apron(w, white, top=y['waist'] + .016, hem=y['knee'] - .09, wrap=1.7); wd.belt(w, w.shirt, y['waist'] + .026, white, h=.054, mat='cloth_cotton', buckle=None, lift=.007, lip=.020); wd.fallcollar(w, *wear.neck_curve(w, 44, .002, .006, .25), white, 'cloth_cotton', .014, .040, point=.0)
    return figure('schoolgirl', {**mh.macro(.12, 9, .42, .48), **outfits.face(cheek__l_cheek_volume_incr=.4, nose__nose_point_up=.5, head__head_round=.3)}, {},
        (0., False, 1961, .5), dict(age=0., seed=1961, fat=.7, bone=0., hair=((.10, .060, .030), (.22, .14, .075), .35), burns=None, beard=0, moustache=0, brow=.25, lash=.9, updo=dict(bun=(0., -.050, .080), puff=.008)), dict(rng=97, amp=.8), dress,
        dict(kind='straw', tint=(.42, .33, .19), band=(.05, .06, .11), y=None, tilt=(12, 5), brim=.120), [], eyes=1, scan=SKINS['near-schoolgirl'], hands=dict(age=0., veins=0., cords=.1, cut=.86), scale=.735, height=1.28, clips=['walk_woman', 'idle_c', 'idle_b', 'talk'])


def marketwoman():
    """stout, sleeves rolled over bare forearms"""
    def dress(w, X):
        y = w.y; c = (.060, .052, .058); wear.boots(w, (.03, .024, .02), female=True); wear.shirt(w, c, roll=1.12, ease=.015, sleeve=.032, grow=.24, blouse=.026, low=y['waist'] + .010, full=.038, pleats=.0055); buttoned(w, c); rolled(w, c); wd.skirt(w, (.050, .043, .040), front=.27, side=.33, back=.43, hem=.10, pleats=.8, gather=.004, dirt=.6)
        wear.long_apron(w, (.140, .147, .162), top=y['waist'] + .016, hem=.17, wrap=1.6); wd.belt(w, w.shirt, y['waist'] + .026, (.118, .124, .137), h=.054, mat='cloth_cotton', buckle=None, lift=.007, lip=.022); wd.fallcollar(w, *wear.neck_curve(w, 44, .002, .006, .25), c, 'cloth_cotton', .016, .030, point=.3); wd.nape(w, c, 'cloth_cotton', .012, down=.052, out=.014, over=w.shirt); w.out[-1] = g.tagged(w.out[-1], 'shirt')          # no shawl by day at the end of May: cut short enough to show the sleeves it looked like a tunic of today, longer like a jersey
    return figure('marketwoman', {**mh.macro(0, 50, .55, .85), **outfits.face(head__head_round=.7, head__head_age_incr=.45, nose__nose_width2_incr=.5, neck__neck_double_incr=.5, cheek__l_cheek_volume_incr=.5, eyes__l_eye_bag_incr=.5)},
        {**mh.macro(0, 50, .55, .80), **outfits.face(head__head_round=.55, head__head_age_incr=.35, nose__nose_width2_incr=.4, nose__nose_volume_incr=.3, neck__neck_double_incr=.45, cheek__l_cheek_volume_incr=.35, cheek__l_cheek_bones_incr=.35, eyes__l_eye_bag_incr=.2, eyes__l_eye_eyefold_down=.3)},
        (.8, False, 1973, .8), dict(age=.66, seed=1973, fat=.7, bone=.6, deep=.0020, hair=((.12, .095, .070), (.30, .28, .25), .35), gain=1.9, beard=0, moustache=0, brow=.3, lash=.9, updo=dict(bun=(0., -.010, .064), puff=.014)), dict(rng=141, amp=.8, smooth=10), dress, eyes=2, scan=SKINS['near-marketwoman'], hands=dict(age=.8, veins=.25, cords=.4, cut=.86), scale=.92, height=1.61, clips=['idle_c', 'talk', 'walk_woman_b', 'push_cart'])


def inner(f, X, k_=1.):
    """what shows between the lips is dark; k_: a child's mouth is narrower, or two specks stand under its corners"""
    d = f.V - X[[493, 494]].mean(0); k = (np.abs(d[:, 0]) < .028 * k_) & (np.abs(d[:, 1]) < .012 * k_) & (d[:, 2] > .0075 + 15 * d[:, 0] ** 2) & (d[:, 2] < .09); f.C[k, :3] = (.10, .045, .04)


def save_bake(name, parts, X, face, man, hands):
    """what near_tex.py needs: smooth points and normals per part, before sculpture"""
    q = {}
    for i, m in enumerate(parts[:2]): i = 'head' if i == 0 else 'hand'; q.update({i + '_V': m.V0, i + '_N': m.N0, i + '_F': m.F, i + '_uv': m.uv, i + '_px': m.px}); q.update({i + '_S': m.S, i + '_SN': m.SN} if hasattr(m, 'S') else {})
    np.savez(mh.ROOT + f'/artifacts/people/raw/{name}-bake.npz', X=X, par=[face['age'], face['seed'], face['fat'], face.get('bone', 1.), man], hands=[hands['age'], hands['veins'], hands['cords']], **q)


outfits.CAST.update({'near-student': lambda: customer('student'), 'near-doctor': lambda: gentleman('doctor'), 'near-gentleman': gentleman, 'near-lady': lady, 'near-bourgeoise': bourgeoise, 'near-laundress': laundress, 'near-customer': customer, 'near-waiter': waiter, 'near-rider': rider, 'near-walker': lambda: rider(True), 'near-oldworkman': oldworkman, 'near-cabman': cabman, 'near-policeman': policeman, 'near-workman': workman, 'near-porter': porter, 'near-marketwoman': marketwoman, 'near-grandmother': grandmother, 'near-schoolboy': schoolboy, 'near-schoolgirl': schoolgirl})
