"""Coat textures, tileable: horse (plain short coat) and horse-grey (dappled). Run with the numpy/scipy Python.
c multiplies the vertex tint (mean about .7 sRGB-neutral), n OpenGL, r = AO, roughness, height. Hair lies along +V."""
import os, sys
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, gaussian_filter1d, map_coordinates
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..')); n = 1024; rng = np.random.default_rng(11)
nm = lambda a: (a-a.mean())/a.std()
g = lambda s: nm(gaussian_filter(rng.standard_normal((n, n)), s, mode='wrap'))
Y, X = np.meshgrid(np.arange(n), np.arange(n), indexing='ij')
def coat(L, w):
    """combed hair: long thin noise bent by a slow swirl, in tufts"""
    h = 0
    for l, t, a in ((L, w, 1.), (L*.6, w*.55, .7), (L*2, w*2.6, .8)): h = h+a*nm(gaussian_filter1d(gaussian_filter1d(rng.standard_normal((n, n)), l, axis=0, mode='wrap'), t, axis=1, mode='wrap'))
    dx = 9*g(60)+3.5*g(18); return nm(map_coordinates(h, [Y+2*g(30), X+dx], order=1, mode='wrap'))
def save(name, c, h, rough, ao, amp):
    d = os.path.join(ROOT, 'public/tex', name); os.makedirs(d, exist_ok=True); gx = (np.roll(h, -1, 1)-np.roll(h, 1, 1))/2; gy = (np.roll(h, -1, 0)-np.roll(h, 1, 0))/2; N = np.stack([-gx*amp, gy*amp, np.ones_like(h)], -1); N /= np.linalg.norm(N, axis=-1, keepdims=True)
    im = lambda a: Image.fromarray(np.uint8(np.clip(a, 0, 1)*255+.5)); im(c).save(d+'/c.webp', quality=78, method=6); im(N*.5+.5).save(d+'/n.webp', quality=72, method=6); hh = (h-h.min())/(h.max()-h.min()); im(np.stack([ao, rough, hh], -1)).save(d+'/r.webp', quality=60, method=6); print(name, [os.path.getsize(f'{d}/{k}.webp')//1024 for k in 'cnr'], c.mean())
h = coat(9, .9); t = 1+.075*np.clip(h, -2, 2)+.045*g(26)+.03*g(90); c = np.clip(.74*t, 0, 1)[..., None]*np.array([1.0, .985, .965]); save('horse', c, h, np.clip(.56-.05*h+.05*g(40), 0, 1), np.clip(.93+.05*h, 0, 1), .16)
# dapples: jittered cells, pale middles, dark net between, fading in and out
h = coat(6, .75); k = 11; pt = (np.stack(np.meshgrid(np.arange(k), np.arange(k), indexing='ij'), -1).reshape(-1, 2)+.5+rng.uniform(-.36, .36, (k*k, 2)))*n/k; pt[:, 1] += ((pt[:, 0]*k/n).astype(int) % 2)*n/k*.5
wy = Y+9*g(14)+5*g(6); wx = X+9*g(14)+5*g(6); d1 = np.full((n, n), 1e9); d2 = d1.copy(); size = rng.uniform(.75, 1.25, len(pt))
for (py, px), s in zip(pt, size):
    d = np.hypot((wy-py+n/2) % n-n/2, (wx-px+n/2) % n-n/2)/s; m = d < d1; d2 = np.where(m, d1, np.minimum(d2, d)); d1 = np.where(m, d, d1)
e = np.clip((d2-d1)/(n/k*.75), 0, 1); spot = np.clip(1.25-d1/(n/k*.50), 0, 1)*np.clip(e*2.2, 0, 1); fade = np.clip(.75+.25*g(70), .3, 1); net = 1-(1-gaussian_filter(spot, 7, mode='wrap'))*.52*fade
t = net*(1+.085*np.clip(h, -2, 2)+.04*g(22))*(.92+.05*g(80)); flea = (g(1.3) > 2.55); t = np.where(flea, t*.72, t); c = np.clip(.88*t, 0, 1)[..., None]*np.array([1.0, .992, .975]); save('horse-grey', c, h, np.clip(.58-.05*h, 0, 1), np.clip(.94+.05*h, 0, 1), .14)
