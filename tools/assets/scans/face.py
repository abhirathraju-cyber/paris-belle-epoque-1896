"""Nobody in the game may be a real person: every scanned face is changed into another one. warp() moves the points of a head (scan pose, metres) by soft bumps placed from a few landmarks.
All amounts are shares of the size of the feature. nose_w, nose_p (how far it stands out), nose_l (longer), nose_d (droop of the tip), hump, jaw, chin_f, chin_l, cheek (width of the cheekbones), hollow (cheeks in, or out if negative),
brow_f, brow_y, eyes (apart), lids (heavier), lip, long (whole face below the eyes), ear, skull (width)."""
import numpy as np


def sm(x, a, b): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def g(x, s): return np.exp(-(x / s) ** 2)


def landmarks(V, eye):
    """nose tip, under the nose, mouth and chin from the profile of the front of the face"""
    x0, ye, _ = eye; F = V[np.abs(V[:, 0] - x0) < .006]; ys = np.arange(ye - .15, ye + .03, .002); pr = np.array([F[np.abs(F[:, 1] - y) < .003][:, 2].min() if (np.abs(F[:, 1] - y) < .003).any() else np.nan for y in ys]); k = (ys > ye - .06) & (ys < ye - .015); i = np.nanargmin(np.where(k, pr, np.nan))
    return dict(tip=(ys[i], pr[i]), profile=np.c_[ys, pr])


def warp(P, L, k):
    """L: x (middle), eye (y), tip (y, z), base (y of the nostrils), mouth, chin (y); half: from the middle to the pupil; back: z of the ears"""
    q = lambda n: k.get(n, 0.); Q = P.copy(); x = P[:, 0] - L['x']; y = P[:, 1]; z = P[:, 2]; ax = np.abs(x); s = np.sign(x); ty, tz = L['tip']; front = 1 - sm(z, tz + .035, tz + .105); face = 1 - sm(z, tz + .06, tz + .15); H = L['eye'] - L['chin']; low = sm(L['eye'] - y, .01, H); under = 1 - sm(L['chin'] - y, .015, .07)
    dx = np.zeros(len(P)); dy = np.zeros(len(P)); dz = np.zeros(len(P)); d = L['eye'] - L['base']
    ns = g(ax, .021) * (1 - sm(z, tz + .022, tz + .042)); up = sm(y, L['base'] - .010, L['base'] + .004); down = 1 - sm(y, L['eye'] - .004, L['eye'] + .014); nose = ns * up * down; wing = g(y - L['base'] - .008, .016)
    dx += x * nose * q('nose_w') * (.55 + .75 * wing); dz -= nose * (tz + .034 - z).clip(0) * q('nose_p') * 1.25; t = g(y - ty, .013) * ns; dy -= t * d * q('nose_l'); dy -= t * .012 * q('nose_d'); dz -= g(ax, .010) * g(y - (L['eye'] - d * .42), .010) * front * .012 * q('hump')
    jaw = g(y - (L['chin'] + .022), .034) * under; dx += x * jaw * q('jaw') * (1 - sm(z, L['back'] - .01, L['back'] + .05)); ch = g(ax, .026) * g(y - L['chin'] - .008, .019) * front; dz -= ch * .05 * q('chin_f'); dy -= low * under * H * q('chin_l') * .5 * face
    ck = g(y - (L['eye'] - .030), .022) * sm(ax, .022, .050) * face; dx += x * ck * q('cheek'); ho = g(y - (L['mouth'] + .012), .022) * g(ax - .050, .020) * face; dx -= s * ho * .035 * q('hollow'); dz += ho * .035 * q('hollow')
    br = g(y - (L['eye'] + .020), .010) * (1 - sm(ax, .040, .060)) * front; dz -= br * .03 * q('brow_f'); dy += br * .05 * q('brow_y'); ey = g(y - L['eye'], .017) * sm(ax, .006, .02) * (1 - sm(ax, .045, .07)) * front; dx += s * ey * L['half'] * q('eyes'); dy -= g(y - L['eye'] - .007, .006) * sm(ax, .010, .02) * (1 - sm(ax, .04, .055)) * front * .02 * q('lids')
    lp = g(ax, .030) * g(y - L['mouth'], .010) * front; dz -= lp * .03 * q('lip'); dx += x * g(y - L['mouth'], .014) * front * g(ax, .034) * q('mouth'); dy -= low * under * H * q('long') * face; ea = g(z - L['back'], .022) * sm(ax, .066, .078) * g(y - L['eye'] + .012, .04); dx += s * ea * .05 * q('ear'); dx += x * sm(y, L['chin'], L['eye'] + .02) * q('skull')
    Q[:, 0] += dx; Q[:, 1] += dy; Q[:, 2] += dz; return Q
