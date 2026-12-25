"""Sculpt the horse as a distance field: lofted masses melted together, then muscles, tendons and hollows laid on as strokes.
  python3 tools/assets/horse/sculpt.py percheron|cab
Writes artifacts/vehicles/horse_<kind>.npz (half grid x >= 0 and the raw surface); horse.py turns that into the model.
Space: x right, y forward, z up, metres, before the final scale.
"""
import os, sys
import numpy as np
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import gaussian_filter
from scipy.spatial import cKDTree
from skimage.measure import marching_cubes

KIND = sys.argv[1] if len(sys.argv) > 1 else 'percheron'; HV = KIND == 'percheron'
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..')); H = .007
V = lambda *a: np.array(a, float)
ax_x = np.arange(0, .42, H); ax_y = np.arange(-1.05, 1.62, H); ax_z = np.arange(.03, 2.12, H)
D = np.full((len(ax_x), len(ax_y), len(ax_z)), .5, np.float32)
def smooth(a, b, x): t = np.clip((x-a)/(b-a), 0, 1); return t*t*(3-2*t)
def box(lo, hi):
    s = [slice(max(0, int(np.floor((l-a[0])/H))), min(len(a), int(np.ceil((h-a[0])/H))+1)) for l, h, a in zip(lo, hi, (ax_x, ax_y, ax_z))]
    return tuple(s), np.stack(np.meshgrid(ax_x[s[0]], ax_y[s[1]], ax_z[s[2]], indexing='ij'), -1)
def smin(a, b, k): h = np.clip(.5+.5*(b-a)/k, 0, 1); return b*(1-h)+a*h-k*h*(1-h)
def blend(s, d, k): D[s] = smin(D[s], d.astype(np.float32), k)
def carve(s, d, k): D[s] = -smin(-D[s], d.astype(np.float32), k)
def dense(t, n): t = np.array(t, float); return PchipInterpolator(np.arange(len(t)), t)(np.linspace(0, len(t)-1, n))

def loft(C, up, hu, hd, w, eu, ed, k, pad=.09):
    """swept super-ellipse: centres C, up vectors, half height above and below, half width, exponents"""
    C, up, hu, hd, w = (np.asarray(q, float) for q in (C, up, hu, hd, w)); eu = np.broadcast_to(eu, (len(C),)); ed = np.broadcast_to(ed, (len(C),)); r = np.maximum(np.maximum(hu, hd), w)
    s, P = box((C-r[:, None]).min(0)-pad, (C+r[:, None]).max(0)+pad); Q = P.reshape(-1, 3); T = np.gradient(C, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); _, i = cKDTree(C).query(Q)
    a = ((Q-C[i])*T[i]).sum(1); st = np.where(a > 0, 1, -1); j = np.clip(i+st, 0, len(C)-1); L = np.linalg.norm(C[j]-C[i], axis=1); f = np.where(L > 0, np.clip(np.abs(a)/np.maximum(L, 1e-9), 0, 1), 0); g = lambda x: x[i]*(1-f)+x[j]*f; g3 = lambda x: x[i]*(1-f)[:, None]+x[j]*f[:, None]
    c, n, t = g3(C), g3(up), g3(T); q = Q-c; e = (q*t).sum(1); b = np.cross(t, n); u = (q*n).sum(1); v = (q*b).sum(1); over = np.where(j == i, e, 0); wide = g(w); hh = np.where(u > 0, g(hu), g(hd)); ee = np.where(u > 0, g(eu), g(ed))
    kk = ((np.abs(u)/hh)**ee+(np.abs(v)/wide)**ee+(np.abs(over)/np.minimum(hh, wide))**ee+1e-12)**(1/ee); l = np.sqrt(u*u+v*v+over*over); blend(s, ((kk-1)*np.maximum(l, .3*np.minimum(hh, wide))/np.maximum(kk, .3)).reshape(P.shape[:3]), k)
def column(axis, t, cx, cc, hu, hd, w, eu, ed, k, pad=.09):
    """stack of flat sections: axis 2 (z, limbs; hu forwards, hd backwards) or 1 (y, trunk; hu up, hd down)"""
    t, cx, cc, hu, hd, w = (np.broadcast_to(np.asarray(q, float), np.shape(t)) for q in (t, cx, cc, hu, hd, w)); o = np.argsort(t); t, cx, cc, hu, hd, w = (q[o] for q in (t, cx, cc, hu, hd, w)); eu = np.broadcast_to(eu, t.shape)[o]; b = 3-axis
    lo = np.zeros(3); hi = np.zeros(3); lo[0] = (cx-w).min()-pad; hi[0] = (cx+w).max()+pad; lo[b] = (cc-hd).min()-pad; hi[b] = (cc+hu).max()+pad; lo[axis] = t[0]-pad; hi[axis] = t[-1]+pad; s, P = box(lo, hi); q = P[..., axis]; g = lambda v: np.interp(q, t, v); u = P[..., b]-g(cc); v = P[..., 0]-g(cx); W = g(w)
    hh = np.where(u > 0, g(hu), g(hd)); e = np.where(u > 0, g(eu), ed); over = np.maximum(np.maximum(t[0]-q, q-t[-1]), 0); m = np.minimum(hh, W); kk = ((np.abs(u)/hh)**e+(np.abs(v)/W)**e+(over/(m*.35))**e+1e-12)**(1/e); l = np.sqrt(u*u+v*v+over*over); blend(s, (kk-1)*np.maximum(l, .3*m)/np.maximum(kk, .3), k)
def ell(c, r, k, R=None, cut=False, pad=.05):
    c, r = V(*c), V(*r); m = r.max()+pad; s, P = box(c-m, c+m); q = P-c; q = q if R is None else q @ np.asarray(R, float); a = np.linalg.norm(q/r, axis=-1); b = np.linalg.norm(q/r**2, axis=-1); d = a*(a-1)/np.maximum(b, 1e-6)
    (carve if cut else blend)(s, d, k)
def rx(a): a = np.radians(a); c, s = np.cos(a), np.sin(a); return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])
def stroke(pts, h, w, side=(.03, .07), O=None, A=None, B=None, taper=True, xr=None):
    """raise (h > 0) or sink the surface along a line drawn in side view. pts in (y, z), or in (A, B) from O; w: half width; side: |x| where it fades in"""
    O = V(0, 0, 0) if O is None else O; A = V(0, 1, 0) if A is None else A; B = V(0, 0, 1) if B is None else B; pts = np.array(pts, float); p3 = O+pts[:, :1]*A+pts[:, 1:]*B; m = np.max(w)*2.6; s, P = box(np.r_[0, p3.min(0)[1:]-m], np.r_[.42, p3.max(0)[1:]+m]); q = P-O; a = q @ A; b = q @ B
    m1 = len(pts); fine = PchipInterpolator(np.arange(m1), pts)(np.linspace(0, m1-1, (m1-1)*6+1)) if m1 > 2 else pts; hh = np.interp(np.linspace(0, m1-1, len(fine)), np.arange(m1), np.broadcast_to(h, (m1,))); ww = np.interp(np.linspace(0, m1-1, len(fine)), np.arange(m1), np.broadcast_to(w, (m1,)))
    best = np.full(a.shape, 9.); par = np.zeros(a.shape)
    for i in range(len(fine)-1):
        d = fine[i+1]-fine[i]; f = np.clip(((a-fine[i, 0])*d[0]+(b-fine[i, 1])*d[1])/(d @ d), 0, 1); e = np.hypot(a-fine[i, 0]-d[0]*f, b-fine[i, 1]-d[1]*f); c = e < best; best = np.where(c, e, best); par = np.where(c, i+f, par)
    L = len(fine)-1; ht = np.interp(par, np.arange(L+1), hh)*(np.clip(np.minimum(par, L-par)/(.3*L)+.15, 0, 1) if taper else 1); g = ht*np.exp(-(best/np.interp(par, np.arange(L+1), ww))**2); x = P[..., 0]; g = g*smooth(side[0], side[1], x) if side else g
    if xr: g = g*smooth(xr[0]-.02, xr[0], x)*smooth(xr[1]+.02, xr[1], x)
    D[s] -= g.astype(np.float32)

# ------------------------------------------------------------------ tables: heavy | light
XF, XH = (.178, .165) if HV else (.150, .145)
# y, top, bottom, half width, upper exponent
T = [(-.780, 1.345, 1.00, .14, 2), (-.70, 1.45, .93, .215, 2.1), (-.57, 1.525, .90, .268, 2.2), (-.42, 1.562, .885, .292, 2.25), (-.28, 1.560, .865, .292, 2.2), (-.08, 1.520, .815, .298, 2.15), (.10, 1.505, .775, .306, 2.1), (.24, 1.528, .757, .296, 1.8),
     (.35, 1.566, .757, .268, 1.6), (.46, 1.560, .775, .248, 1.55), (.57, 1.50, .82, .245, 1.8), (.67, 1.41, .885, .228, 2), (.75, 1.30, .96, .178, 2)] if HV else \
    [(-.785, 1.34, 1.02, .115, 2), (-.70, 1.442, .97, .185, 2.0), (-.57, 1.512, .945, .228, 1.95), (-.42, 1.548, .94, .245, 1.9), (-.28, 1.548, .900, .238, 1.95), (-.08, 1.512, .862, .243, 2.05), (.10, 1.497, .825, .252, 2.1), (.24, 1.522, .795, .243, 1.75),
     (.35, 1.565, .795, .215, 1.45), (.46, 1.555, .815, .198, 1.45), (.57, 1.50, .865, .195, 1.7), (.67, 1.41, .93, .180, 2), (.745, 1.30, 1.01, .140, 2)]
t = dense(T, 90); c = t[:, 2]+(t[:, 1]-t[:, 2])*.47; column(1, t[:, 0], 0, c, t[:, 1]-c, c-t[:, 2], t[:, 3], t[:, 4], 2.15, .01)
if HV: T = [(y, a+.012*np.exp(-((y+.42)/.2)**2), b-.030-.030*np.exp(-((y-.35)/.35)**2), w*(1.06+.05*np.exp(-((y+.45)/.2)**2)+.05*np.exp(-((y-.55)/.2)**2)), e) for y, a, b, w, e in T]      # deep chest, broad quarters
# neck: y, z, crest side, throat side, half width
N = [(.40, 1.20, .29, .25, .19), (.55, 1.37, .272, .265, .172), (.69, 1.53, .240, .235, .140), (.81, 1.68, .205, .185, .114), (.92, 1.80, .165, .148, .095), (1.02, 1.885, .105, .105, .080)] if HV else \
    [(.42, 1.22, .28, .24, .150), (.55, 1.36, .255, .250, .132), (.69, 1.52, .212, .212, .104), (.81, 1.675, .175, .158, .084), (.92, 1.80, .142, .126, .072), (1.02, 1.885, .095, .090, .063)]
if HV: N = [(y, z, a*1.10, b*1.06, w*1.16) for y, z, a, b, w in N[:-1]]+[N[-1]]
t = dense(N, 50); C = np.stack([t[:, 0]*0, t[:, 0], t[:, 1]], 1); tg = np.gradient(C, axis=0); tg /= np.linalg.norm(tg, axis=1, keepdims=True); loft(C, np.cross(V(1, 0, 0), tg), t[:, 2], t[:, 3], t[:, 4], 1.7 if HV else 1.6, 2.1, .07)
# head frame: s down the face, n out of the forehead
HO, HD, HN = V(0, 1.06, 1.965), V(0, .64, -.768), V(0, .768, .64); hs = 1.03 if HV else .97
P3 = lambda s, n, x: HO+HD*s*hs+HN*n*hs+V(x*hs, 0, 0)
HT = [(-.040, .012, .035, .035), (0, .040, .095, .070), (.07, .062, .135, .086), (.15, .064, .150, .090), (.23, .056, .145, .084), (.32, .046, .118, .067), (.42, .041, .088, .055), (.51, .040, .072, .052), (.575, .036, .064, .051), (.615, .022, .052, .044), (.640, .002, .034, .026)]
t = dense(HT, 60); hw = 1.10 if HV else 1.0; loft(np.array([P3(s, 0, 0) for s in t[:, 0]]), np.tile(HN, (60, 1)), t[:, 1]*hs, t[:, 2]*hs, t[:, 3]*hs*hw, 2.7, 2.0, .035)
RH = np.stack([V(1, 0, 0), HD, HN], 1)              # columns: head axes
ell(P3(.205, -.098, .040*hw), (.036, .110, .078), .022, RH)          # jaw plate
ell(P3(.190, .022, .062*hw), (.034, .052, .030), .020, RH)           # brow and socket
ell(P3(.575, .006, .030), (.026, .038, .032), .016, RH)              # nostril wing
ell(P3(.594, -.026, .016), (.030, .028, .026), .018, RH); ell(P3(.580, -.064, .010), (.026, .028, .022), .016, RH)      # lips, chin
hst = lambda p, h, w, side=(.012, .03), **k: stroke(p, h, w, side, HO, HD*hs/hs**0, HN, **k)
S_ = lambda p: [(a*hs, b*hs) for a, b in p]
hst(S_([(.235, -.012), (.30, -.016), (.375, -.020)]), .0075, .0075)  # facial crest
hst(S_([(.27, .012), (.36, .008), (.47, .004)]), -.006, .020)        # hollow beside the nasal bone
hst(S_([(.30, -.055), (.40, -.050), (.49, -.045)]), -.007, .022)     # hollow behind the cheek teeth
hst(S_([(.105, -.055), (.115, -.12), (.17, -.175)]), .005, .014); hst(S_([(.075, -.06), (.085, -.12)]), -.008, .016)   # edge of the jaw
hst(S_([(.125, .038), (.155, .046)]), -.009, .017, (.03, .05))       # hollow above the eye
hst(S_([(.490, -.041), (.545, -.038), (.60, -.040), (.640, -.034)]), -.0095, .0048, (.0, .008), taper=False)            # mouth
hst(S_([(.545, -.012), (.56, .020), (.592, .028), (.612, .010)]), .0065, .0080, (.02, .032))                            # rim of the nostril
ell(P3(.583, .009, .0555), (.017, .0195, .0125), .004, RH @ rx(-28), cut=True)
ell(P3(.193, .012, .094*hw), (.0215, .0215, .0190), .006, RH, cut=True)                                                  # eye socket
hst(S_([(.168, .008), (.180, .027), (.200, .029), (.218, .014)]), .0048, .0060, (.06, .075)); hst(S_([(.172, .000), (.193, -.010), (.216, .004)]), .0035, .0055, (.06, .075))
# limbs: z, centre y, half depth, half width, x offset
q = 1.0 if HV else 0
F = [(1.28, .47, .13, .05, -.02), (1.12, .54, .168, .088, -.012), (1.00, .525, .160, .102, -.006), (.92, .495, .134, .096, 0), (.83, .488, .102, .080, 0), (.72, .496, .078, .064, 0), (.62, .502, .058, .050, 0), (.555, .506, .056, .053, 0), (.50, .505, .054, .054, 0), (.445, .499, .040, .042, 0), (.36, .505, .028, .029, 0), (.285, .504, .028, .030, 0), (.235, .497, .044, .043, 0), (.17, .510, .039, .039, 0), (.112, .530, .050, .052, 0), (.06, .537, .046, .048, 0)] if HV else \
    [(1.26, .47, .12, .045, -.015), (1.12, .54, .152, .070, -.01), (1.00, .525, .140, .080, -.005), (.92, .495, .112, .074, 0), (.83, .488, .082, .061, 0), (.72, .496, .061, .049, 0), (.62, .502, .047, .039, 0), (.555, .506, .046, .042, 0), (.50, .505, .044, .043, 0), (.445, .499, .032, .033, 0), (.36, .504, .021, .022, 0), (.285, .503, .021, .023, 0), (.235, .497, .034, .033, 0), (.17, .510, .029, .029, 0), (.112, .530, .040, .042, 0), (.06, .537, .036, .038, 0)]
G = [(1.38, -.48, .18, .08, -.03), (1.20, -.515, .262, .130, -.015), (1.06, -.522, .272, .142, -.005), (.94, -.508, .236, .124, 0), (.85, -.520, .182, .100, 0), (.76, -.560, .132, .078, 0), (.68, -.605, .094, .060, 0), (.625, -.643, .082, .052, 0), (.57, -.653, .070, .052, 0), (.50, -.659, .052, .043, 0), (.42, -.655, .034, .032, 0), (.32, -.655, .032, .031, 0), (.25, -.665, .046, .045, 0), (.18, -.652, .040, .040, 0), (.115, -.633, .050, .052, 0), (.06, -.625, .046, .048, 0)] if HV else \
    [(1.36, -.49, .16, .06, -.02), (1.20, -.515, .238, .100, -.01), (1.06, -.522, .245, .106, -.005), (.94, -.508, .205, .094, 0), (.85, -.520, .152, .076, 0), (.76, -.560, .108, .059, 0), (.68, -.605, .076, .046, 0), (.625, -.643, .068, .040, 0), (.57, -.653, .058, .041, 0), (.50, -.659, .042, .033, 0), (.42, -.657, .026, .025, 0), (.32, -.657, .025, .024, 0), (.25, -.665, .036, .034, 0), (.18, -.652, .030, .030, 0), (.115, -.633, .040, .042, 0), (.06, -.625, .036, .038, 0)]
for tab, x0, k in ((F, XF, .050), (G, XH, .055)):
    t = dense(tab, 90)
    if HV: lg = smooth(1.0, .75, t[:, 0]); cn = np.exp(-((t[:, 0]-.36)/.10)**2); t[:, 2] *= 1+lg*(.10+.10*cn); t[:, 3] *= 1+lg*(.17+.14*cn)
    column(2, t[:, 0], x0+t[:, 4], t[:, 1], t[:, 2], t[:, 2], t[:, 3], 2.15, 2.15, k)
u = 1.50 if HV else 1.
def rod(pts, r, k):
    p = dense(pts, 24); r = np.interp(np.linspace(0, 1, 24), np.linspace(0, 1, len(r)), r); loft(p, np.tile(V(1, 0, 0), (24, 1)), r, r, r, 2, 2, k, .03)
tn = 0 if HV else .012; rod([(XF, .463+tn*.5, .455), (XF, .456+tn, .36), (XF, .452+tn, .27), (XF, .458, .235)], [.018*u, .0155*u, .017*u, .021*u], .012)       # flexor tendons, then hock to fetlock behind
rod([(XH, -.705, .56), (XH, -.704+tn*.6, .44), (XH, -.704+tn*.6, .34), (XH, -.706, .27)], [.020*u, .0160*u, .0165*u, .021*u], .012)
if not HV:                                                   # skin between bone and tendon, or daylight shows through
    ell((XF, .482, .355), (.0085, .020, .105), .010); ell((XH, -.682, .39), (.0085, .020, .125), .010)
rod([(XH-.004, -.640, .80), (XH, -.700, .70), (XH, -.734, .635)], [.030*u, .016*u, .018*u], .028)                               # Achilles tendon to the point of the hock
ell((XF, .545, .53), (.036*u, .018*u, .055), .030); ell((XF-.036*u, .50, .515), (.014, .030, .034), .014)                                 # knee
ell((XF, .452, .515), (.020*u, .022*u, .030), .014); ell((XH+.03*u, -.655, .575), (.016, .030, .040), .016); ell((XH-.034*u, -.65, .555), (.016, .032, .036), .016)
for x0, y0, s in ((XF, .458, 1), (XH, -.705, 1)): ell((x0, y0-.006, .225), (.021*u, .013*u, .020), .014)              # sesamoids
# ------------------------------------------------------------------ surface anatomy, side view (y, z)
m = 2.0 if HV else 1.95; mw = 1.0 if HV else .88
S = lambda p, h, w, side=(.05, .10), **k: stroke(p, h*m, w*mw, side, **k)
S([(.395, 1.49), (.50, 1.31), (.605, 1.13)], .007, .024); S([(.46, 1.49), (.59, 1.29), (.675, 1.15)], -.006, .030); S([(.335, 1.45), (.44, 1.27), (.53, 1.14)], .011, .042)    # shoulder blade ridge, front groove, infraspinatus
S([(.66, 1.13), (.665, 1.05)], .012, .060, (.08, .13))                                                                                                                  # point of the shoulder
S([(.31, 1.25), (.42, 1.08), (.475, .965)], .018, .058); S([(.255, 1.30), (.30, 1.12), (.38, .97)], -.009, .036); S([(.57, 1.06), (.49, .985), (.435, .93)], -.010, .018)  # triceps, line behind it, line below
S([(.415, .955), (.395, .905)], .014, .024, (.08, .12)); S([(.53, .92), (.545, .82), (.535, .71)], .010, .024, (.10, .15)); S([(.468, .90), (.480, .78), (.487, .66)], -.0075, .013, (.10, .15)); S([(.44, .88), (.448, .77), (.468, .65)], .007, .018, (.10, .15))      # elbow, forearm
S([(.72, 1.36), (.83, 1.53), (.95, 1.72)], -.012, .020, (.03, .06)); S([(.62, 1.42), (.76, 1.62), (.90, 1.80)], .009, .045, (.03, .06)); S([(.50, 1.56), (.66, 1.70), (.80, 1.83)], -.007, .035, (.02, .05))   # jugular groove, neck muscle, hollow under the crest
for i in range(8): y = .205-i*.068; S([(y+.03, 1.32), (y, 1.14), (y-.012, .98)], .0026 if HV else .0044, .017, (.12, .18))                                                      # ribs, faint
S([(-.27, 1.36), (-.345, 1.17), (-.30, 1.03)], -.020, .055, (.10, .16)); S([(-.19, 1.27), (-.27, 1.12), (-.33, 1.02)], .008, .030, (.12, .18))                                   # flank
S([(-.285, 1.435), (-.255, 1.40)], .013, .048, (.10, .16)); S([(-.40, 1.42), (-.54, 1.33)], .012, .085, (.06, .12))                                                                 # point of the hip, gluteus
S([(-.46, 1.36), (-.555, 1.18), (-.555, 1.00), (-.50, .88)], -.007, .032, (.08, .13)); S([(-.62, 1.39), (-.695, 1.20), (-.675, 1.02), (-.60, .87)], -.009, .032, (.06, .11))     # biceps femoris lines
S([(-.41, 1.18), (-.40, 1.02)], .008, .080, (.10, .16)); S([(-.335, .985), (-.35, .935)], .009, .040, (.08, .13)); S([(-.46, .84), (-.52, .74)], .009, .030, (.08, .12)); S([(-.545, .87), (-.60, .74)], -.009, .018, (.08, .12))      # quadriceps, stifle, gaskin
S([(-.70, .62), (-.69, .55)], .004, .02, (.1, .15)); S([(.50, .465), (.487, .36), (.485, .27)], -.004, .0075, (XF+.005, XF+.015)); S([(-.672, .50), (-.682, .38), (-.682, .28)], -.004, .0075, (XH+.005, XH+.015))   # groove before the tendon
stroke([(.40, .90), (.15, .80), (-.10, .84), (-.28, .90)], .006, .03, (.02, .06))                                                                                        # belly line, spur vein
# double rump and spine: grooves along the middle
yy = ax_y[None, :, None]; zz = ax_z[None, None, :]; xx = ax_x[:, None, None]
D += ((.013 if HV else .004)*np.exp(-(xx/.030)**2)*smooth(-.10, -.32, yy)*smooth(-.80, -.70, yy)*smooth(1.25, 1.36, zz)).astype(np.float32)
D += (.016*np.exp(-(xx/.035)**2)*smooth(.60, .72, yy)*smooth(.92, .98, zz)*smooth(1.30, 1.20, zz)*smooth(.9, .8, yy)).astype(np.float32)            # between the pectorals
ell((.095, .690, 1.075), (.085*(1.15 if HV else .95), .070, .115), .05, rx(-12))                                                                           # breast muscle
ell((0, -.17, .895), (.042, .13, .026), .06)                                                                 # sheath
# skin: fine unevenness; veins on head, shoulder, belly and inside the legs
s_h = (yy-HO[1])*HD[1]+(zz-HO[2])*HD[2]; keep = smooth(.02, .12, s_h)*smooth(1.0, 1.1, yy); D = (gaussian_filter(D, .9)*(1-keep)+gaussian_filter(D, .35)*keep).astype(np.float32)
rng = np.random.default_rng(3)
def vein(p, h, w=.0045, **k): stroke(p, h, w, taper=True, **k)
vein(S_([(.27, -.028), (.33, -.010), (.40, .010), (.46, .012)]), .0026, side=(.03, .05), O=HO, A=HD, B=HN); vein(S_([(.33, -.010), (.36, -.035), (.42, -.045)]), .0022, side=(.03, .05), O=HO, A=HD, B=HN)
for p in ([(.36, .90), (.18, .93), (.02, .90), (-.14, .93)], [(.18, .93), (.10, 1.00), (.00, 1.02)], [(.53, .93), (.56, .80), (.52, .66)], [(.60, 1.05), (.52, 1.12), (.46, 1.22)], [(-.44, .92), (-.49, .80), (-.60, .70)]): vein([(a+rng.normal(0, .006), b+rng.normal(0, .006)) for a, b in p], .0040 if HV else .0044, .0060, side=(.08, .13))
v, f, _, _ = marching_cubes(np.pad(D, ((0, 0), (1, 1), (1, 1)), constant_values=.5), 0, spacing=(H, H, H)); v += V(0, ax_y[0]-H, ax_z[0]-H)
lab = np.arange(len(v))                             # keep the biggest piece only
from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
_, lab = connected_components(coo_matrix((np.ones(len(f)*2), (np.r_[f[:, 0], f[:, 1]], np.r_[f[:, 1], f[:, 2]])), shape=(len(v),)*2), directed=False); big = np.bincount(lab).argmax(); f = f[lab[f[:, 0]] == big]
out = os.path.join(ROOT, f'artifacts/vehicles/horse_{KIND}.npz'); os.makedirs(os.path.dirname(out), exist_ok=True); np.savez(out, D=D, o=V(ax_x[0], ax_y[0], ax_z[0]), h=H, v=v.astype(np.float32), f=f.astype(np.int32), xf=XF, xh=XH, hs=hs, hw=hw); print(KIND, len(v), len(f), v.min(0), v.max(0))
