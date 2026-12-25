"""Harness horse: skin, hair, harness, skeleton and clips on the sculpt.
Blender -b --factory-startup --python-exit-code 1 --python tools/assets/horse/horse.py -- percheron|cab [--shots names] [--noglb]
Run sculpt.py and tex.py first. Authored in sculpt space (x right, y forward, z up); C turns it into glTF axes.
"""
import math, os, sys
D_ = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [D_, os.path.join(D_, '..', 'vehicles')]
from kit import *
import gait as gt
from gait import V, J, ORDER, PARENT, TOE, HO, HD, HN, weights, pchip
import bpy

argv = sys.argv[sys.argv.index('--')+1:]; KIND = argv[0]; HV = KIND == 'percheron'; SC = 1.035 if HV else .985
Z_ = np.load(os.path.join(ROOT, f'artifacts/vehicles/horse_{KIND}.npz')); DF, DO, DH = Z_['D'].astype(float), Z_['o'], float(Z_['h']); XF, XH, hs, hw = (float(Z_[k]) for k in ('xf', 'xh', 'hs', 'hw')); gt.setup(XF, XH)
C = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], float); ex, ey, ez = V(1, 0, 0), V(0, 1, 0), V(0, 0, 1); nJ = len(ORDER); rng = np.random.default_rng(7)

def field(p):
    p = np.atleast_2d(np.asarray(p, float)); q = (np.abs(p*V(1, 0, 0))+p*V(0, 1, 1)-DO)/DH; i = np.clip(np.floor(q).astype(int), 0, np.array(DF.shape)-2); f = np.clip(q-i, 0, 1); r = 0
    for a in (0, 1):
        for b in (0, 1):
            for c in (0, 1): r = r+DF[i[:, 0]+a, i[:, 1]+b, i[:, 2]+c]*(f[:, 0] if a else 1-f[:, 0])*(f[:, 1] if b else 1-f[:, 1])*(f[:, 2] if c else 1-f[:, 2])
    return r
def grad(p, e=.0035): p = np.atleast_2d(p); return unit(np.stack([field(p+k*e)-field(p-k*e) for k in np.eye(3)], 1))
def snap(p, off=0., it=6):
    p = np.atleast_2d(np.asarray(p, float)).copy()
    for _ in range(it): p -= grad(p)*np.clip(field(p)-off, -.03, .03)[:, None]
    return p
def ray(a, b, n=260):
    """first surface crossing going from a (outside) to b"""
    a, b = np.asarray(a, float), np.asarray(b, float); t = np.linspace(0, 1, n); d = field(a+(b-a)*t[:, None]); k = np.nonzero(d < 0)[0]
    if not len(k): raise RuntimeError(f'ray missed {a} {b}')
    if k[0] == 0:                                      # starts inside another part: come from the middle instead
        k = np.nonzero(d[::-1] > 0)[0]; return b+(a-b)*t[k[0]] if len(k) else b+unit(a-b)*.13
    k = k[0]; f = d[k-1]/(d[k-1]-d[k]); return a+(b-a)*(t[k-1]+f*(t[k]-t[k-1]))

# ------------------------------------------------------------------ skin mesh: thin one half, put it back on the sculpt, mirror
def skin(tris):
    me = bpy.data.meshes.new('h'); v, f = Z_['v'].astype(float), Z_['f']; me.from_pydata(v.tolist(), [], f.tolist()); ob = bpy.data.objects.new('h', me); bpy.context.scene.collection.objects.link(ob); z = v[:, 2]; y = v[:, 1]
    g = ob.vertex_groups.new(name='k'); s_, n_ = (v-HO) @ HD/hs, (v-HO) @ HN/hs; hd_ = (y > 1.04) & (z > 1.35); w = np.clip(.45*hd_+.5*(hd_ & (s_ > .40))+.35*(hd_ & (np.hypot(s_-.19, n_-.01) < .05))+.50*gt.smooth(.75, .45, z), 0, .99); [g.add([int(i) for i in np.nonzero((w >= a) & (w < a+.1))[0]], float(a+.05), 'REPLACE') for a in np.arange(0, 1, .1)]
    m = ob.modifiers.new('d', 'DECIMATE'); m.ratio = tris/2/len(f); m.vertex_group = 'k'; m.invert_vertex_group = True; m.vertex_group_factor = .55; m.use_symmetry = False
    dg = bpy.context.evaluated_depsgraph_get(); dg.update(); e = ob.evaluated_get(dg).to_mesh(); e.calc_loop_triangles(); v = np.array([q.co for q in e.vertices]); t = np.array([q.vertices for q in e.loop_triangles]); bpy.data.objects.remove(ob)
    for _ in range(2 if HV else 1):                    # flanks and quarters come out of the thinning too coarse to carry the dapples: split long edges there
        tr = lambda p: (p[1] < .70) & (p[2] > .80); mp_ = {}; out = []; v = list(map(tuple, v))
        def mid_(a, b):
            k = (min(a, b), max(a, b))
            if k not in mp_:
                p, q = np.array(v[k[0]]), np.array(v[k[1]]); m_ = (p+q)/2; mp_[k] = -1
                if np.linalg.norm(p-q) > .058 and tr(m_): mp_[k] = len(v); v.append(tuple(m_))
            return mp_[k]
        for a, b, c in t:
            m = [mid_(a, b), mid_(b, c), mid_(c, a)]; n_ = sum(x >= 0 for x in m)
            if n_ == 0: out.append((a, b, c)); continue
            if n_ == 3: out += [(a, m[0], m[2]), (m[0], b, m[1]), (m[2], m[1], c), (m[0], m[1], m[2])]; continue
            while m[0] < 0 or (n_ == 2 and m[1] < 0): a, b, c = b, c, a; m = m[1:]+m[:1]
            out += [(a, m[0], c), (m[0], b, c)] if n_ == 1 else [(m[0], b, m[1]), (a, m[0], m[1]), (a, m[1], c)]
        v = np.array(v); t = np.array(out)
    ed = {}
    for q in t:
        for a, b in ((0, 1), (1, 2), (2, 0)): k = (min(q[a], q[b]), max(q[a], q[b])); ed[k] = ed.get(k, 0)+1
    mid = np.zeros(len(v), bool); mid[[i for k, c in ed.items() if c == 1 and v[k[0]][0] < .02 and v[k[1]][0] < .02 for i in k]] = True; v = snap(v); v[mid, 0] = 0; k = len(v); side = np.nonzero(~mid)[0]; mp = np.arange(k); mp[side] = k+np.arange(len(side))
    V_ = np.concatenate([v, v[side]*V(-1, 1, 1)]); T = np.concatenate([t, mp[t][:, ::-1]]); q = V_[T]; fn = np.cross(q[:, 1]-q[:, 0], q[:, 2]-q[:, 0]); sm_ = (V_[:, 1]-1.06)*HD[1]+(V_[:, 2]-1.965)*HD[2]; print('muzzle verts', ((V_[:, 1] > 1.2) & (sm_ > .48)).sum(), 'of', len(V_)); print('faces turned in:', ((fn*grad(q.mean(1))).sum(1) < 0).sum(), 'of', len(T)); return V_, T
body, BT = skin(8600 if HV else 9500); BN = grad(body); BN[np.abs(body[:, 0]) < 1e-9, 0] = 0; BN = unit(BN)
nf = lambda p, f, o=3, s=0: fbm(p, f, o, s)
hp = lambda p: ((p-HO) @ HD/hs, (p-HO) @ HN/hs)
def coat(v, kind):
    """vertex tints (linear) for each coat; the texture carries hair and dapples"""
    x, y, z = np.abs(v[:, 0]), v[:, 1], v[:, 2]; s, n = hp(v); head = gt.smooth(1.02, 1.10, y)*gt.smooth(1.40, 1.5, z); leg = gt.smooth(.80, .46, z); muz = head*gt.smooth(.44, .57, s); eye = head*np.exp(-((s-.193)**2+(n-.01)**2)/.0016); ear = 0; m = nf(v, 3.2)-.5; f = nf(v, 11, 3, 5)-.5; belly = gt.smooth(1.0, .82, z)*gt.smooth(.12, .0, x)
    mix = lambda a, b, t: a*(1-t[:, None])+np.asarray(b)*t[:, None]; one = np.ones((len(v), 3))
    dap = np.zeros(len(v))
    if kind == 'grey':                                 # dappled grey, dark-legged, whitening head
        q = dapple(v); on_ = np.clip(np.maximum(gt.smooth(-.02, -.40, y), gt.smooth(.05, .35, y)*gt.smooth(1.5, 1.35, z))*.65+.45, 0, 1)*(1-.8*head)*gt.smooth(.55, .85, z); dap = np.clip(on_*1.15, 0, 1)
        c = one*V(.335, .320, .298)*(1+.45*m+.2*f)[:, None]; c = mix(c, V(.108, .103, .098), on_*(1-q)*.95); c = mix(c, V(.44, .425, .395), on_*q*.7); c = mix(c, V(.44, .43, .41), .55*head*(1-muz)); c = mix(c, V(.045, .044, .045), .92*gt.smooth(.92, .48, z)); c = mix(c, V(.055, .050, .049), .9*muz); c = mix(c, V(.07, .064, .06), .65*eye)
    elif kind == 'white':                              # old grey gone white, flea-bitten, stained
        c = one*V(.50, .485, .458)*(1+.22*m+.14*f)[:, None]; c = mix(c, V(.095, .080, .074), .75*muz); c = mix(c, V(.09, .08, .072), .6*eye); c = mix(c, V(.28, .23, .165), .4*gt.smooth(.70, .3, z)); c = mix(c, V(.32, .26, .19), .35*belly); c = mix(c, V(.27, .205, .125), .5*gt.smooth(-.5, -.7, y)*gt.smooth(1.35, 1.0, z)*nf(v, 6, 3, 4))
    elif kind == 'flea':                               # flea-bitten: cream ground (the runtime material throws the flecks on warm pale coats), darker joints
        c = one*V(.47, .425, .355)*(1+.25*m+.2*f)[:, None]; c = mix(c, V(.13, .10, .085), .8*muz); c = mix(c, V(.12, .095, .08), .6*eye); c = mix(c, V(.20, .165, .13), .7*gt.smooth(.62, .36, z)); c = mix(c, V(.30, .235, .165), .45*belly); c = mix(c, V(.30, .25, .20), .4*gt.smooth(-.45, -.72, y))
    elif kind == 'iron':                               # iron grey
        q = dapple(v); dap = np.clip((1-head)*(.35+.65*np.clip(gt.smooth(.1, -.35, y)+gt.smooth(.15, .4, y), 0, 1))*gt.smooth(.75, .95, z), 0, 1); c = one*V(.098, .092, .086)*(1+.6*m+.3*f)[:, None]*(.62+1.55*q*(1-head)*(.35+.65*np.clip(gt.smooth(.1, -.35, y)+gt.smooth(.15, .4, y), 0, 1))*gt.smooth(.75, .95, z))[:, None]; c = mix(c, V(.028, .027, .029), .85*leg); c = mix(c, V(.03, .029, .029), .7*muz); c = mix(c, V(.21, .20, .19), .45*head)
    elif kind == 'bay':
        c = one*V(.150, .072, .036)*(1+.45*m+.3*f)[:, None]; c = mix(c, V(.022, .016, .013), .95*leg); c = mix(c, V(.030, .021, .017), .85*muz); c = mix(c, V(.23, .135, .078), .35*belly); c = mix(c, V(.10, .04, .02), .5*gt.smooth(1.47, 1.56, z)*(y < .6))
    elif kind == 'dark':                               # brown, nearly black
        c = one*V(.052, .029, .019)*(1+.6*m+.3*f)[:, None]; c = mix(c, V(.016, .013, .012), .9*leg); c = mix(c, V(.12, .058, .028), .55*muz*(1-gt.smooth(.60, .62, s))); c = mix(c, V(.10, .05, .025), .4*belly)
    else:                                              # chestnut with a star
        c = one*V(.185, .080, .037)*(1+.45*m+.3*f)[:, None]; c = mix(c, V(.12, .052, .025), .5*leg); c = mix(c, V(.16, .085, .06), .6*muz); star = head*np.exp(-((s-.13)/.045)**2-(x/.022)**2)*gt.smooth(.03, .05, n); c = mix(c, V(.75, .72, .66), .9*(star > .35)*1.); c = mix(c, V(.70, .67, .62), .9*(gt.smooth(.24, .21, z)*(v[:, 0] < 0)*(y < 0)))
    sw = .42*np.exp(-((y-.16)/.10)**2)*gt.smooth(.85, 1.0, z)+.46*np.exp(-(((y-.62)+(z-1.3)*.45)/.09)**2)*gt.smooth(.9, 1.0, z)       # sweat under pad and collar
    ax = np.abs(x); tr = .42*np.exp(-(((z-(1.10-.10*(.5-y)))/.045)**2))*gt.smooth(-.72, -.5, y)*gt.smooth(.6, .4, y)*(ax > .12)+.22*np.exp(-((z-1.02)/.05)**2)*gt.smooth(-.2, -.45, y)      # rubbed by trace and breeching
    fl = .50*gt.smooth(.62, .5, y)*gt.smooth(.30, .42, y)*gt.smooth(1.25, 1.0, z)*nf(v, 9, 3, 7)+.42*gt.smooth(-.38, -.5, y)*gt.smooth(1.05, .9, z)*gt.smooth(.6, .8, z)*(ax < .13)                                     # wet behind the elbow and between the thighs
    c = c*(1-np.clip(sw*1.0+tr+fl, 0, .68))[:, None]; no = head*np.maximum(np.exp(-(((s-.585)/.017)**2+((n-.008)/.012)**2)**1.5), .8*np.exp(-((n+.039)/.0042)**2)*gt.smooth(.48, .50, s)); c = c*(1-.88*no)[:, None]; dust = gt.smooth(.45, .08, z)*nf(v, 20, 3, 9); return np.clip(dappled(mix(c*(.88 if kind in ('grey', 'white', 'iron', 'flea') else .74), V(.22, .19, .155), .22*dust), dap), 0, .7)
_hv = Z_['v'].astype(float); _o = rng.permutation(len(_hv)); _tk = []; from mathutils.kdtree import KDTree
def _dots():
    """middles of the dapples: scattered over the trunk at least 8 cm apart, mirrored loosely"""
    out = []; cell = {}
    for i in _o:
        q = _hv[i]
        if q[2] < .62: continue
        k = tuple((q/.080).astype(int)); near_ = [r for a in (-1, 0, 1) for b in (-1, 0, 1) for c in (-1, 0, 1) for r in cell.get((k[0]+a, k[1]+b, k[2]+c), ())]
        if all(np.linalg.norm(q-r) > .080 for r in near_): cell.setdefault(k, []).append(q); out.append(q)
    a = np.array(out); return np.concatenate([a, a*V(-1, 1, 1)+rng.normal(0, .012, a.shape)*(a[:, :1] > .06)])
_dots()          # no longer used for the coat, but it draws random numbers that the hair after it counts on
def dapple(v):
    """how pale the coat is between the dark net and the pale spots: only the mean. The spots themselves are drawn in the surface (src/world/horsecoat.ts), for the corners stand 3 cm apart and painted on them every spot was a little polygon"""
    return np.full(len(v), .45)
def dappled(c, t):
    """tells the surface how strongly to dapple: where the coat is dappled its blue rises above its red, which the surface takes back"""
    c = c.copy(); c[:, 2] = c[:, 2]*(1-t)+c[:, 0]/.97*t; return c
KINDS = ('grey', 'white', 'iron', 'flea') if HV else ('bay', 'dark', 'chestnut', 'flea')
HAIRC = dict(grey=((.045, .044, .044), (.24, .235, .225)), white=((.30, .27, .22), (.50, .47, .41)), iron=((.018, .017, .016), (.09, .087, .083)), flea=((.20, .17, .13), (.40, .36, .29)), bay=((.012, .010, .009), (.035, .026, .02)), dark=((.012, .010, .009), (.03, .022, .017)), chestnut=((.10, .038, .015), (.21, .095, .038)))

def box_uv(v, t, n):
    """flat charts by facing, V along the lie of the hair (down the legs, tailwards on the trunk, down the face)"""
    c = v[t].mean(1); fn = unit(n[t].sum(1)); a = np.abs(fn); s, _ = hp(c); head = (c[:, 1] > 1.04) & (c[:, 2] > 1.38); neck = (c[:, 1] > .58) & (c[:, 2] > 1.22) & ~head; legs = (c[:, 2] < .92) & ((np.abs(c[:, 0]) > .09) | (c[:, 2] < .74)) & ((c[:, 1] > .34) | (c[:, 1] < -.30)); q = v[t]; U = np.zeros((len(t), 3, 2)); sx = np.sign(c[:, 0]+1e-9)[:, None]
    flow = np.tile(-ey, (len(t), 1)); flow[legs] = -ez; flow[head] = HD; flow[neck] = unit(V(0, -.75, -.66)); side = a[:, 0] >= np.maximum(a[:, 1], a[:, 2])*.42
    nrm = np.where(side[:, None], sx*ex, np.where((a[:, 1] > a[:, 2])[:, None], np.sign(fn[:, 1:2])*ey, np.sign(fn[:, 2:3])*ez)); fl = flow-nrm*(flow*nrm).sum(1)[:, None]; bad = np.linalg.norm(fl, axis=1) < .3; fl[bad] = np.where((np.abs(nrm[bad, 2]) > .5)[:, None], -ey, -ez); fl = unit(fl); ac = np.cross(fl, nrm)
    U[..., 0] = (q*ac[:, None]).sum(2)+c[:, :1]*0; U[..., 1] = (q*fl[:, None]).sum(2); return U

G = Geo(); G.push(C*SC)
def put(p, W): p['W'] = W; p.setdefault('X', None); return p
def rigid(n, b): w = np.zeros((n, nJ)); w[:, ORDER.index(b)] = 1; return w
unC = lambda P: (P/SC) @ C
def wmix(p, body=0., bone_='body'):
    w = weights(unC(p['V'])); r = rigid(len(w), bone_); return w*(1-body)+r*body
s_ = HO; ph = G.tri(body, BT, box_uv(body, BT, BN), 'horse', coat(body, KINDS[0]), ang=80); put(ph, weights(body)); ph['K'] = {k: coat(body, k) for k in KINDS}; ph['Nn'] = BN @ C.T

# hooves with a rim, growth rings and a worn iron shoe; ears; eyes
def hoof(k, sg, s):
    x = sg*(XF if k == 'F' else XH); y0 = TOE[k]; u = 1.34 if HV else 1.; n = 22; q = np.arange(n)*PI2/n; rows = []; cols = []
    for h, gr in ((.0, 1.0), (.006, 1.005), (.018, .985), (.030, .965), (.034, .972), (.050, .925), (.054, .932), (.070, .885), (.080, .868), (.086, .84), (.094, .78)):
        front = y0-(h*.62); back = y0-.124*(.93 if HV else .90)*u**.7+h*.10-h*.25; cy = (front+back)/2; d = (front-back)/2; w = .063*u*gr*(1-.10*h/.09); r = np.stack([x+w*np.sin(q)*(1-.12*np.maximum(-np.cos(q), 0)), cy+d*np.cos(q), np.full(n, .010+h*(1-.28*np.maximum(-np.cos(q), 0)))], 1); rows.append(r); cols.append(np.full(n, .75+.5*rng.random()))
    P = np.array(rows)[:, ::-1]; base = V(.085, .072, .060) if HV and False else V(.060, .050, .043); col = base*np.array(cols).ravel()[:, None]*(1+.5*(nf(P.reshape(-1, 3), 60)-.5))[:, None]; p = G.grid(P, 'horse', col, True, 50); put(p, rigid(len(p['V']), 'foot'+k+s))
    a = np.linspace(-2.35, 2.35, 24); m = rows[0].mean(0); hw_, hd_ = .063*u, (rows[0][:, 1].max()-rows[0][:, 1].min())/2; pts = np.stack([x+np.sin(a)*(hw_-.010), m[1]+np.cos(a)*(hd_-.010), np.full(24, .0055)], 1); p = G.sweep(rrect(.0105, .024, .002), pts, 'brass', srgb('#5d5a55'), normal=ez); put(p, rigid(len(p['V']), 'foot'+k+s))
for k in 'FH':
    for sg, s in ((-1, 'L'), (1, 'R')): hoof(k, sg, s)
for sg, s in ((-1, 'L'), (1, 'R')):
    b = HO+HD*-.012*hs+HN*.018+ex*sg*.046*hw; tip = V(sg*.030, .030, .152)*(.84 if HV else .86); up = unit(tip); fwd = unit(np.cross(ex*sg, up)*sg); fwd = unit(V(sg*.35, 1, -.1)); fwd = unit(fwd-up*(fwd @ up)); sd = np.cross(up, fwd); rows = []
    for t_ in np.linspace(-.12, 1, 13):
        r = .0275*hw*float(np.interp(t_, [-.12, 0, .25, .5, .75, .93, 1], [.85, .92, 1.12, 1.02, .70, .28, .04])); op = float(np.interp(t_, [-.12, .05, .3, 1], [.05, .55, .80, .75])); a = np.linspace(op, PI2-op, 17); c_ = b+tip*t_+fwd*(-.006*math.sin(t_*3)); rows.append(c_+np.cos(a)[:, None]*r*.80*fwd+np.sin(a)[:, None]*r*sd)
    n0 = len(G.parts); rows = np.array(rows); G.shell(rows, .0032, 'horse', (1, 1, 1), 70, flip=False, inner=('horse', (.5, .5, .5))); 
    for i, p in enumerate(G.parts[n0:]): put(p, rigid(len(p['V']), 'ear'+s)); p['earIn'] = i == 1; p['tipz'] = unC(p['V'])[:, 2]-b[2]
    e = HO+HD*.193*hs+HN*.012*hs+ex*sg*(.0745*hw*hs+.004); o = unit(V(sg*1, .22, .10)); p = G.lathe([(0, -.012), (.018, -.008), (.0212, .000), (.0185, .0095), (.0115, .0165), (.0098, .0176), (0, .0198)], 'eye', (.022, .012, .007), e, o, 24, 80); put(p, rigid(len(p['V']), 'head'))

# ------------------------------------------------------------------ hair: tapered locks that hang and are pushed out of the skin
def lock(root, d0, length, w0, th, n=9, pull=V(0, 0, -1), stiff=.35, off=.008, wob=.006, sides=3, bone_=None, mat='hair', shade=None, tip=.12, wfn=None):
    st = length/(n-1); d = unit(d0); p = np.asarray(root, float); P = [p]; ph_ = rng.uniform(0, 6.3); wd = rng.normal(size=3)
    for i in range(1, n):
        d = unit(d*stiff+unit(pull)*(1-stiff)*.55+d*.25); p = p+d*st+wd*wob*math.sin(ph_+i*.9)*.5; f = field(p)[0]
        if f < off: p = p+grad(p)[0]*(off-f)
        P.append(p)
    P = np.array(P); N = grad(P); far = field(P) > .12; N[far] = unit(np.cross(np.gradient(P, axis=0)[far], ex)) if far.any() else N[far]
    t = np.linspace(0, 1, n); sc = np.interp(t, [0, .15, .55, .85, 1], [.75, 1, .85, .45, tip]); sh = (.70+.6*rng.random()) if shade is None else shade; p = G.sweep(np.stack([np.cos(np.arange(sides)*PI2/sides)*th/2, np.sin(np.arange(sides)*PI2/sides)*w0/2], 1), P, mat, (1, 1, 1), normal=N, scale=sc, ang=100, ends=False)
    p['hair'] = np.clip(sh*(1+.35*np.repeat(t, sides)[:len(p['V'])])*(1+.4*(nf(unC(p['V']), 120)-.5)), 0, 2); w = wfn(unC(p['V'])) if wfn else (rigid(len(p['V']), bone_) if bone_ else weights(unC(p['V']))); p['U'] = p['U']; put(p, w); return p
NT_ = np.array([(.42, 1.22, .28), (.55, 1.36, .26), (.69, 1.52, .225), (.81, 1.675, .19), (.92, 1.80, .152), (1.02, 1.885, .10)])
nm_ = 250 if HV else 230
for i in range(nm_):                                   # mane, falling to the right, a few locks to the left
    a = (i+rng.random())/nm_; y = .53+a*.50; c = V(0, y, float(pchip(NT_[:, 0], NT_[:, 1], np.array([y]))[0])); up = unit(V(0, -.62, .78)); r = ray(c+up*.6, c)+ex*rng.uniform(-.018, .014); L = (.29 if HV else .25)*(.65+.35*math.sin(math.pi*min(1, a*1.15+.08)))*rng.uniform(.75, 1.15)*(1 if a > .1 else .6); sg = -1 if rng.random() < .07 else 1
    lock(r-up*.004, up*.75+ex*sg*.85, L, rng.uniform(.015, .029), .006, 7, V(sg*.12, -.20, -1), .30, .004+rng.random()*.010, .010, wfn=None)
for i in range(44): a = rng.uniform(-1, 1); lock(HO+HD*(-.02+.02*rng.random())+ex*a*.022+HN*.045, HN*.5+HD*.6+ex*a*.25, rng.uniform(.11, .20), .012, .005, 6, HD*1+ex*a*.15-HN*.15, .3, .003+rng.random()*.006, .006, bone_='head')
def tw(v):                                             # tail weights
    w = np.zeros((len(v), nJ)); y, z = v[:, 1], v[:, 2]; a1 = gt.smooth(-.77, -.83, y); a2 = gt.smooth(1.34, 1.14, z); a3 = gt.smooth(1.10, .80, z)
    for b, q in (('pelvis', 1-a1), ('tail1', a1*(1-a2)), ('tail2', a1*a2*(1-a3)), ('tail3', a1*a2*a3)): w[:, ORDER.index(b)] = q
    return w
dock = spline([V(0, -.74, 1.425), V(0, -.815, 1.395), V(0, -.865, 1.29), V(0, -.885, 1.17)], 14); p = G.tube(dock, np.linspace(.036, .016, 14), 'horse', (1, 1, 1), 12); put(p, tw(unC(p['V']))); p['dock'] = True
nt = 125 if HV else 120; end = .62 if HV else .52
for i in range(nt):
    a = (i/nt)**1.25; k = dock[int(a*13.5)]; q = rng.uniform(-1.9, 1.9); o = V(math.sin(q)*.9, -math.cos(q)*.8-.15, .15); L = k[2]-end+rng.normal(0, .045)-(.10*rng.random()); lock(k+o*.022, o*.55+V(0, -.35, -.55), max(L, .2), rng.uniform(.013, .026), .007, 7, V(o[0]*.10, -.05+.03*o[1], -1), .42, .006, .012, wfn=tw, tip=.10)
if HV:                                                 # feathering on the fetlocks
    for k, x0, y0 in (('F', XF, .452), ('H', XH, -.700)):
        for sg, s in ((-1, 'L'), (1, 'R')):
            for i in range(36):
                q = rng.normal(0, .95); z = rng.uniform(.17, .335); r = snap(V(sg*x0+math.sin(q)*.05, y0+.03-math.cos(q)*.06, z))[0]; lock(r, grad(r)[0]*.5-ez, rng.uniform(.06, .12)*(1 if z < .28 else .7), rng.uniform(.007, .012), .004, 4, V(math.sin(q)*.12, -.30*math.cos(q), -1), .4, .003+.006*rng.random(), .003, 3, wfn=None)

# ------------------------------------------------------------------ harness
BLK = srgb('#1d1815'); BRN = srgb('#3a2417'); BR = srgb('#cdb987'); ST = srgb('#8d8a84')
def strap(pts, wd, th=.005, col=BLK, lift=.0015, closed=False, W=None, nrm=None, m=None, mat='leather', stitch=True):
    P = np.asarray(pts, float); N = grad(P) if nrm is None else np.asarray(nrm, float); P = P+N*(lift+th/2); sec = np.array([(-th/2, -wd/2), (-th/2, wd/2), (th*.28, wd/2), (th/2, wd/2-th*.55), (th/2, -wd/2+th*.55), (th*.28, -wd/2)])
    p = G.sweep(sec, P, mat, col, normal=N, closed=closed, ang=38); v = unC(p['V']); p['C'] = p['C']*(.72+.7*nf(v, 24, 3, 2))[:, None]; put(p, weights(v) if W is None else (W(v) if callable(W) else rigid(len(v), W))); return p
def buckle(c, along, n, w, col=BR, W='head'):
    t = unit(along); n = unit(n-t*(n @ t)); b = np.cross(t, n); q = np.array([c+n*.008+t*a+b*e for a, e in rrect(w*1.05, w*1.35, w*.18, 2)]); p = G.tube(q, w*.075, 'brass', col, n=5, closed=True); f = (lambda P_: W(unC(P_['V'])) if callable(W) else rigid(len(P_['V']), W)); put(p, f(p)); p = G.rod(c+n*.010-t*w*.5, c+n*.011+t*w*.5, w*.05, 'brass', col, 6); put(p, f(p))
def ringlet(c, n, r, th, col=BR, W='body', k=14):
    F = frame(n); q = np.array([c+F[:, 0]*r*math.cos(a)+F[:, 1]*r*math.sin(a) for a in np.arange(k)*PI2/k]); p = G.tube(q, th, 'brass', col, n=6, closed=True); put(p, rigid(len(p['V']), W) if isinstance(W, str) else W(unC(p['V'])))
def around(y, zc, a0, a1, n, slant=0.):
    out = []
    for a in np.linspace(a0, a1, n): d = V(math.sin(a), slant*math.cos(a), math.cos(a)); c = V(0, y, zc); out.append(ray(c+d*.75, c))
    return np.array(out)
body_w = lambda k: (lambda v: weights(v)*(1-k)+rigid(len(v), 'body')*k)
# collar: stuffed roll, front roll, hames in the groove between
CC = V(0, .600 if HV else .585, 1.300); Lg = unit(V(0, .34, -.62)); nn = 40; cs, od = [], []
for a in np.arange(nn)*PI2/nn: d = unit(ex*math.sin(a)*.66-Lg*math.cos(a)); h = ray(CC+d*.95, CC); cs.append(h); od.append(d)
cs = np.array(cs); od = np.array(od); pl = np.cross(ex, Lg); pl = pl if pl[1] > 0 else -pl                                    # plane normal, forwards
for _ in range(3): cs = (np.roll(cs, 1, 0)+cs*2+np.roll(cs, -1, 0))/4
aa = np.arange(nn)*PI2/nn; fat = 1+.22*np.exp(-((np.abs(aa-math.pi)-1.25)/.75)**2); fat = np.where(np.cos(aa) > .75, .74, fat); rb = .046 if HV else .040; ce = cs+od*(rb*.62*fat)[:, None]
k_ = 14; sec = np.array([(math.copysign(abs(math.cos(a))**.85, math.cos(a))*rb*.80, math.sin(a)*rb*1.12) for a in np.arange(k_)*PI2/k_]); p = G.sweep(sec, ce, 'leather', BLK, normal=od, scale=fat, closed=True, ang=60); v = unC(p['V']); p['C'] = BLK*(.65+.8*nf(v, 14, 4))[:, None]*np.where(((v-np.repeat(np.concatenate([ce, ce[:1]]), k_, 0)) @ pl > -.01), 1, 1.9)[:, None]; put(p, rigid(len(v), 'body'))
fr = cs+od*(rb*.80*fat)[:, None]+pl*rb*1.15; p = G.tube(fr, (.0175 if HV else .015), 'leather', BLK*1.15, n=10, closed=True); put(p, rigid(len(p['V']), 'body')); ha = cs+od*(rb*1.36*fat+.004)[:, None]+pl*rb*.52
for sg in (-1, 1):
    ix = [i for i in range(nn) if sg*od[i][0] > .10]; ix.sort(key=lambda i: -od[i][2]); h = ha[ix]; o = od[ix]; top = h[0]; horn = np.array([top+V(sg*.050, -.075, .150), top+V(sg*.040, -.050, .105), top+V(sg*.016, -.018, .045)]); P = np.concatenate([horn, h]); N = np.concatenate([np.tile(unit(V(sg, 0, .2)), (3, 1)), o]); q = spline(P, 48); Nq = resample(N, 48); t = np.linspace(0, 1, 48); p = G.sweep(rrect(.011, .030, .0035), q, 'leather', srgb('#5a2c1e') if HV else srgb('#34322f'), normal=Nq, scale=np.stack([np.ones(48), np.interp(t, [0, .1, .5, .9, 1], [.62, .85, 1.1, .9, .7])], 1), cap=.002); put(p, rigid(len(p['V']), 'body'))
    b = P[0]; u_ = unit(P[0]-P[1]); p = G.lathe([(.007, -.006), (.012, 0), (.010, .005), (.0165, .013), (.0185, .021), (.0150, .031), (.0060, .038), (0, .039)], 'brass', BR, b, u_, 18, 60); put(p, rigid(len(p['V']), 'body'))
    j = int(np.argmin(np.abs(P[:, 2]-1.36))); ringlet(P[j]+N[j]*.022, ex, .019, .0038)                                        # rein ring
    j = int(np.argmin(np.abs(h[:, 2]-1.13))); TA = h[j]+o[j]*.012; p = G.box(TA, (.016, .075, .040), 'brass', srgb('#a9a49a'), .004, np.stack([unit(V(sg, .15, 0)), unit(np.cross(ez, V(sg, .15, 0))*1.), ez], 1)); put(p, rigid(len(p['V']), 'body'))
for i0, w_ in ((0, .020), (nn//2, .022)):                                                                                     # hame straps, top and bottom
    c = (ha[(i0-3) % nn]+ha[(i0+3) % nn])/2; q = np.array([ha[(i0+j) % nn] for j in range(-3, 4)]); q[:, 0] = np.linspace(q[0, 0], q[-1, 0], 7); p = G.sweep(rrect(.006, w_, .0015), q+od[i0]*.004, 'leather', BLK, normal=np.tile(od[i0], (7, 1))); put(p, rigid(len(p['V']), 'body')); buckle(q[3], ex, od[i0], w_, W='body')
# pad (sellette), girth, terrets
ys = .165; sad = around(ys, 1.16, -1.15, 1.15, 33); w = .085 if HV else .10; p = strap(sad, w, .016, lift=.012, W=body_w(.85)); p = strap(sad, w*1.45, .012, lift=.004, col=BRN*.8, W=body_w(.8)); strap(sad[2:-2], w*.42, .006, lift=.027, W=body_w(.85))
strap(around(ys, 1.16, 1.10, PI2-1.10, 60), .055, .007, W=body_w(.5), lift=.005); TER = {}
for sg in (-1, 1):
    a = .24*sg; h = ray(V(math.sin(a)*.8, ys, 1.16+math.cos(a)*.8), V(0, ys, 1.16)); n = grad(h)[0]; b = h+n*.032; p = G.lathe([(.014, 0), (.014, .004), (.006, .008), (.006, .014)], 'brass', BR, b, n, 14); put(p, rigid(len(p['V']), 'body')); TER[sg] = b+n*.032; ringlet(TER[sg], ey, .0185, .0036)
    q = ray(V(sg*.8, ys, 1.20), V(0, ys, 1.20)); buckle(q+V(sg, 0, 0)*.028, ez, V(sg, 0, 0), .042, W='body')
# back strap, crupper, hip straps
yb = np.linspace(ys-.04, -.715, 40); bs = np.array([ray(V(0, y, 2.0), V(0, y, 1.1)) for y in yb]); strap(bs, .034, .005); q = np.array([dock[2]+V(math.sin(a)*.045, -.01+0*a, 0)+V(0, .03*math.cos(a), .042*math.cos(a)) for a in np.linspace(0, PI2, 18, endpoint=False)]); p = G.tube(q, .0085, 'leather', BLK, n=8, closed=True); put(p, rigid(len(p['V']), 'pelvis'))
hz = 1.02 if HV else 1.08; hipw = lambda v: weights(v)*.35+rigid(len(v), 'pelvis')*.65
for y in ((-.36, -.50) if HV else (-.42,)): strap(around(y, 1.15, -1.72, 1.72, 60), .026, .0055, W=hipw, lift=.0045)
# breeching, right round the quarters, held by the hip straps
br, bn = [], []
for a in np.linspace(-1, 1, 71):
    sg = 1 if a > 0 else -1; b = abs(a); zz = hz-.02+.08*gt.smooth(.45, 1, b)
    if b < .45: an = b/.45*1.35; c = V(0, -.52, zz); d = V(sg*math.sin(an), -math.cos(an), 0)
    else: c = V(0, np.interp(b, [.45, 1], [-.46, .10]), zz); d = V(sg, 0, 0)
    h = ray(c+d*.75, c); n = grad(h)[0]*V(1, 1, .15); br.append(h); bn.append(unit(n))
br = np.array(br); bn = np.array(bn)
for _ in range(4): br[1:-1] = (br[:-2]+br[1:-1]*2+br[2:])/4
def brw(v): q = gt.smooth(.08, -.40, v[:, 1])[:, None]; return .30*weights(v)+.70*(rigid(len(v), 'body')*(1-q)+rigid(len(v), 'pelvis')*q)
strap(br, .048, .008, nrm=bn, lift=.010, W=brw); [ringlet(br[i]+bn[i]*.016, ez, .024, .0045, W=brw) for i in (0, 70)]
# traces: from the hame tug back past the quarters
TRE = {}
for sg in (-1, 1):
    A0 = TA*V(sg, 1, 1) if TA[0] > 0 else TA*V(-sg, 1, 1); A0 = V(sg*abs(TA[0]), TA[1]-.02, TA[2]); E = V(sg*(.335 if HV else .30), -.88, .93 if HV else .98); q = np.linspace(0, 1, 26); P = A0+(E-A0)*q[:, None]
    for i, p_ in enumerate(P):
        if -.76 < p_[1] < .52:
            try: P[i, 0] = sg*max(abs(ray(V(sg*.8, p_[1], p_[2]), V(0, p_[1], p_[2]))[0])+.014, .20)
            except RuntimeError: pass
    for _ in range(6): P[1:-1, 0] = (P[:-2, 0]+P[1:-1, 0]*2+P[2:, 0])/4
    def trw(v): q = .5*gt.smooth(.1, -.4, v[:, 1])[:, None]; return rigid(len(v), 'body')*(1-q)+rigid(len(v), 'pelvis')*q
    strap(P, .040, .011, nrm=np.tile(V(sg, 0, 0), (26, 1)), lift=0, W=trw); TRE[sg] = P[-1]; c = P[7]; buckle(c+V(sg*.012, 0, 0), ey, V(sg, 0, 0), .040, W='body'); s2 = [V(sg*(abs(np.interp(.30, [0, 1], [P[8, 0], P[8, 0]]))+.0), ys, z) for z in np.linspace(P[8, 2]+.012, P[8, 2]+.10, 5)]
if not HV:                                             # shaft tugs, hung from the pad
    for sg in (-1, 1): q = np.array([V(sg*.318+sg*math.cos(a)*.034, ys, 1.15+math.sin(a)*.046) for a in np.arange(18)*PI2/18]); p = G.sweep(rrect(.008, .034, .002), q, 'leather', BLK, normal=np.array([V(sg*math.cos(a), 0, math.sin(a)) for a in np.arange(18)*PI2/18]), closed=True); put(p, rigid(len(p['V']), 'body')); q = ray(V(sg*.8, ys, 1.27), V(0, ys, 1.27)); P = np.array([q+V(sg*.02, 0, .03), V(sg*.300, ys, 1.235), V(sg*.316, ys, 1.198)]); p = G.sweep(rrect(.007, .030, .002), spline(P, 8), 'leather', BLK, normal=V(sg, 0, .3)); put(p, rigid(len(p['V']), 'body')); buckle(P[1]+V(sg*.004, 0, 0), ez, V(sg, 0, 0), .030, W='body')
# bridle
Hh = lambda s, n, x: HO+HD*s*hs+HN*n*hs+ex*x*hs
on = lambda s, n, sg: ray(Hh(s, n, sg*.4), Hh(s, n, 0))
def ringh(s, cn, a0, a1, n, sl=0.):
    out = []
    for a in np.linspace(a0, a1, n, endpoint=abs(a1-a0) < 6): d = unit(HN*math.cos(a)+ex*math.sin(a)); c = Hh(s, cn, 0); out.append(ray(c+d*.32+HD*sl*math.cos(a), c+HD*sl*math.cos(a)))
    return np.array(out)
hd = lambda P, w, **k: strap(P, w, .0045, W='head', **k)
hd(ringh(.40, -.030, 0, PI2, 40, .0), .030, closed=True); hd(ringh(.055, -.03, -1.75, 1.75, 30, .02), .022); hd(ringh(.02, -.05, -2.2, 2.2, 34, -.03), .026)
tl = spline([on(.060, -.030, 1)+ex*.004, Hh(.085, -.085, .088*hw), Hh(.125, -.150, .070*hw), Hh(.165, -.200, .030), Hh(.172, -.208, 0), Hh(.165, -.200, -.030), Hh(.125, -.150, -.070*hw), Hh(.085, -.085, -.088*hw), on(.060, -.030, -1)-ex*.004], 30); tn = tl-Hh(.09, -.06, 0); p = G.sweep(rrect(.004, .017, .001), tl, 'leather', BLK, normal=tn); put(p, rigid(len(p['V']), 'head')); BIT = {}
for sg in (-1, 1):
    q = np.array([on(s, n, sg) for s, n in zip(np.linspace(.075, .495, 22), np.interp(np.linspace(0, 1, 22), [0, .3, .75, 1], [-.040, -.052, -.046, -.034]))]); hd(q, .024); c = q[-1]; n = grad(c)[0]; BIT[sg] = c+n*.012-ez*.006
    ringlet(BIT[sg], V(sg, .1, 0), .027, .0042, srgb('#b9b5ab'), 'head', 18); p = G.sweep(rrect(.007, .013, .002), np.array([BIT[sg]+HN*.042, BIT[sg]+HN*.02, BIT[sg]-HN*.05, BIT[sg]-HN*.092-HD*.006]), 'brass', srgb('#b9b5ab'), normal=V(sg, 0, 0)); put(p, rigid(len(p['V']), 'head')); buckle(q[5]+n*0, q[6]-q[4], V(sg, .1, 0), .024); buckle(q[17], q[18]-q[16], V(sg, .1, 0), .024)
    r = on(.055, -.012, sg); n = grad(r)[0]; p = G.lathe([(.019, 0), (.019, .004), (.015, .008), (.008, .0115), (0, .0125)], 'brass', BR, r+n*.005, n, 22, 60); put(p, rigid(len(p['V']), 'head'))
    # blinker: squarish, dished, standing off the eye
    rows = []
    for a in np.linspace(-1, 1, 9): rows.append([Hh(.190+a*.054, -.034+(b+1)/2*.086-.010*max(0, abs(a)-.6)/.4*(b > 0), sg*((.088*hw)+.007+.015*((b+1)/2)**1.4-.005*a*a)) for b in np.linspace(-1, 1, 9)])
    n0 = len(G.parts); G.shell(np.array(rows), .0055, 'leather', BLK, flip=sg < 0, inner=('leather', BLK*.8)); [put(p, rigid(len(p['V']), 'head')) for p in G.parts[n0:]]; c = Hh(.190, .012, sg*(.088*hw+.0165)); p = G.lathe([(.013, 0), (.011, .003), (0, .004)], 'brass', BR, c, V(sg, .05, 0), 18, 60); put(p, rigid(len(p['V']), 'head')); st_ = np.array([Hh(.140, .050, sg*(.088*hw+.0205)), Hh(.100, .070, sg*.060), Hh(.06, .072, sg*.02)]); p = G.sweep(rrect(.004, .012, .001), spline(st_, 8), 'leather', BLK, normal=HN); put(p, rigid(len(p['V']), 'head'))
    # rein to the terret, over the hame ring
    m = (BIT[sg]*.45+TER[sg]*.55); j = V(sg*(.235 if HV else .205), .60, 1.47); q = spline([BIT[sg], BIT[sg]*.55+j*.45+V(sg*.02, 0, -.035), j, TER[sg]*.6+j*.4+V(sg*.0, 0, .02), TER[sg]], 40)
    f = field(q); q = q+grad(q)*np.maximum(.012-f, 0)[:, None]
    def rw(v): h = gt.smooth(1.02, 1.36, v[:, 1]); nk = (1-h)*gt.smooth(.60, .98, v[:, 1]); w = np.zeros((len(v), nJ)); w[:, ORDER.index('head')] = h; w[:, ORDER.index('neck1')] = nk*.5; w[:, ORDER.index('neck2')] = nk*.5; w[:, 0] = 1-h-nk; return w
    p = G.sweep(rrect(.0045, .021, .001), q, 'leather', BRN, normal=V(sg, 0, .15)); put(p, rw(unC(p['V'])))

# ------------------------------------------------------------------ scene, colours, skeleton, clips
def colours(kind):
    lo, hi = (V(*c) for c in HAIRC[kind])
    for p in G.parts:
        if 'K' in p: p['C'] = p['K'][kind]
        elif 'hair' in p: h = p['hair'][:, None]; p['C'] = lo+(hi-lo)*np.clip(h-.5, 0, 1); lowz = gt.smooth(.45, .15, unC(p['V'])[:, 2])[:, None]*(kind in ('grey', 'white', 'flea')); p['C'] = p['C']*(1-.45*lowz)
        elif 'earIn' in p: b = coat(np.tile(V(.3, .3, 1.3), (1, 1)), kind)[0]; t = gt.smooth(.05, .14, p['tipz'])[:, None]; p['C'] = np.tile(b*(.42 if p['earIn'] else .95), (len(p['V']), 1))*(1-.55*t)
        elif 'dock' in p: p['C'] = np.tile((lo+hi)/2, (len(p['V']), 1))
S = Scene(); d = {}
for b in ORDER: S.node(b, None, PARENT[b], C @ (J[b]-(J[PARENT[b]] if PARENT[b] else 0))*SC)
em = lambda n, b, p: S.node(n, None, b, C @ (np.asarray(p, float)-J[b])*SC)
for sg, s in ((-1, 'L'), (1, 'R')): em('terret'+s, 'body', TER[sg]); em('trace'+s, 'body', TRE[sg]); em('bit'+s, 'head', BIT[sg]); (HV or em('shaftTug'+s, 'body', V(sg*.318, ys, 1.15))); em('breeching'+s, 'body', br[70 if sg > 0 else 0])
em('poleStrap', 'body', ha[nn//2]+V(0, .03, -.02))
# split normals, then the sculpt's own normals back on the skin; coats as extra colour attributes
colours(KINDS[0]); parts = G.parts; S.node(f'horse_{KIND}', Geo()); nd = S.names[f'horse_{KIND}']; nd['geo'].parts = [{k: v for k, v in p.items()} for p in parts]
from mathutils.kdtree import KDTree
EXTRA = {}
def coat_of(kind):
    colours(kind); g = Geo(); g.parts = parts; return g
kd = KDTree(len(body)); [kd.insert(v, i) for i, v in enumerate(body @ (C*SC).T)]; kd.balance()
S.finish(.30, lambda P, N, m: (1-.35*gt.smooth(.5, .10, P[:, 1])*nf(P, 25, 3, 4) if m != 'eye' else np.ones(len(P))), power=.8)
# the light on a glossy flank broke into crinkles at the point of the hip: on the trunk the normals are the mean over some 3 cm
_z = BN.copy(); _w = gt.smooth(.88, 1.0, body[:, 2])*gt.smooth(-.75, -.62, body[:, 1])*gt.smooth(.66, .52, body[:, 1]); _pb = body @ (C*SC).T
for _i in np.nonzero(_w > .01)[0]: _r = kd.find_range(_pb[_i], .075); _g = np.exp(-(np.array([a[2] for a in _r])/.034)**2); _z[_i] = (BN[[a[1] for a in _r]]*_g[:, None]).sum(0)/_g.sum()
BN = unit(BN*(1-_w[:, None])+unit(_z)*_w[:, None])
c = nd['data']['horse']; q = [kd.find(p) for p in c['P']]; near = np.array([a[2] < 1e-5 for a in q]); ix = np.array([a[1] for a in q]); c['N'][near] = (BN @ C.T)[ix[near]]
for dd in nd['data'].values(): w = dd.pop('W'); top = np.argsort(-w, 1)[:, :4]; tw_ = np.take_along_axis(w, top, 1); tw_[tw_ < .02] = 0; tw_ /= tw_.sum(1, keepdims=True); dd['J'] = np.where(tw_ > 0, top, 0); dd['Wt'] = tw_
base = {m: dd['C'].copy() for m, dd in nd['data'].items()}
nd['coats'] = {}
for k in KINDS[1:]:                                    # same corners, other colours: look the colour up by position and part
    colours(k); src = {}
    for m in ('horse', 'hair'):
        pv = np.concatenate([p['V'] for p in parts if p['mat'] == m]); pc = np.concatenate([np.broadcast_to(p['C'], p['V'].shape) for p in parts if p['mat'] == m]); key = {tuple(r): i for i, r in enumerate(np.round(pv*2e5).astype(int).tolist())}; ii = np.array([key[tuple(r)] for r in np.round(nd['data'][m]['P']*2e5).astype(int).tolist()]); nd['coats'].setdefault(m, {})[k] = pc[ii]
colours(KINDS[0]); [nd['data'][m].update(Cx={k: v for k, v in q.items()}) for m, q in nd['coats'].items()]; clips = gt.bake(); S.skin = dict(joints=ORDER, ibm=np.stack([np.block([[np.eye(3), np.zeros((3, 1))], [-(C @ J[b]*SC)[None], np.ones((1, 1))]]).reshape(16) for b in ORDER]))
for n_, cl in clips.items():
    S.anims.append(dict(name=n_, times=np.arange(cl['nk']+1)*cl['dur']/cl['nk'], tracks=[(b, 'rotation', cl['q'][:, j]) for j, b in enumerate(ORDER)]+[('body', 'translation', cl['t']*SC)], extras=dict(stride=round(gt.GAIT[n_]['stride']*SC, 4) if n_ in gt.GAIT else 0)))
print('limits hit:', gt.WARN[:4]); print({m: len(dd['T']) for m, dd in nd['data'].items()}); print('strides', {k: round(v['stride']*SC, 3) for k, v in gt.GAIT.items()}); print({n: [round(float(x), 3) for x in S.world(S.names[n])[1]] for n in S.names if n[:3] in ('ter', 'tra', 'bit', 'sha', 'bre', 'pol')})
if '--noglb' not in argv: S.pack(f'public/models/horse_{KIND}.glb', '--lod-min', '/hair=.42', '--lods', '.20,.035', '--pos', '12', '--nrm', '8', '--uv', '11')

if '--shots' in argv:
    want = argv[argv.index('--shots')+1:]; studio(size=(1500, 1000)); T_ = lambda n: {k: os.path.join(ROOT, f'public/tex/{n}/{k}.webp') for k in 'cn'}
    def posed(clip, ph):
        fn = gt.CLIPS[clip][0]; P_ = fn(ph); R = np.stack([C @ P_.R[b] @ C.T for b in ORDER]); t = np.stack([C @ P_.p[b]*SC for b in ORDER]); r0 = np.stack([C @ J[b]*SC for b in ORDER]); tt = t-np.einsum('jab,jb->ja', R, r0)
        def f(d_, c_, P, N):
            o = 0; n = 0
            for k in range(4): j, w = c_['J'][:, k], c_['Wt'][:, k, None]; o = o+w*(np.einsum('nab,nb->na', R[j], P)+tt[j]); n = n+w*np.einsum('nab,nb->na', R[j], N)
            return o, unit(n)
        return f
    def look(coat_, clip, ph, off, nx=''):
        for m in ('horse', 'hair'): nd['data'][m]['C'] = base[m] if coat_ == KINDS[0] else nd['coats'][m][coat_]
        nd['data']['horse']['C'] = nd['data']['horse']['C']*1.9*('--plain' not in argv)+nd['data']['horse']['C']*('--plain' in argv); us = .8 if coat_ == 'grey' else .4; u0 = nd['data']['horse']['U']; nd['data']['horse']['U'] = u0/us; obs = show(S, tex=dict(horse=T_('horse')) if '--plain' not in argv else {}, off=off, pose=posed(clip, ph)); nd['data']['horse']['U'] = u0
        for o_ in obs:
            if o_.data.materials[0].name == 'horse':
                mt = bmat('horse') if False else o_.data.materials[0]
                if coat_ != 'grey' and HV or coat_ == 'grey': mt.name = 'horse_'+coat_
    k0 = argv[argv.index('--coat')+1] if '--coat' in argv else KINDS[0]; look(k0, 'stand', 0., (0, 0, 0))
    if 'gaits' in want:
        for i in range(4): look(k0, 'trot', i/8, (0, 0, -6-i*0+0)) if False else None
    CAM = dict(side=((6.3, 1.25, -.2), (0, 1.02, -.25), 62), q=((2.5, 1.65, -3.6), (0, 1.12, -.35), 50), head=((1.05, 1.80, -2.2), (0, 1.70, -1.15), 55), rear=((2.0, 1.55, 2.7), (0, 1.05, .05), 50), legs=((1.5, .7, -1.9), (0, .45, -.3), 50), shoulder=((1.75, 1.45, -1.3), (.1, 1.25, -.35), 50))
    for n_, a in CAM.items():
        if n_ in want: shoot(f'artifacts/vehicles/horse_{KIND}_{k0}_{n_}.jpg', *a)
    for clip in ('walk', 'trot'):
        if clip in want:
            for o_ in list(bpy.data.objects):
                if o_.name.startswith('horse_'): bpy.data.objects.remove(o_)
            for i in range(3): look(k0, clip, i/6, (0, 0, -3.1*i))
            shoot(f'artifacts/vehicles/horse_{KIND}_{clip}.jpg', (11, 1.3, -3.3), (0, 1.0, -3.3), 45, (1800, 620))
