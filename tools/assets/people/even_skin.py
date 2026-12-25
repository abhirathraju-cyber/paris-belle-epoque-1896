"""Close-up skin: the front of each face was projected paler than its sides, with a hard seam before the ear.
Brings the broad colour of all skin towards one tone and keeps pores, lips, lids and stubble. Run once after the skin pictures are made:
   python even_skin.py <in c.webp> <out c.webp>"""
import sys, numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter as G
def lin(a): return np.where(a <= .04045, a / 12.92, ((a + .055) / 1.055) ** 2.4)
def srgb(a): a = np.clip(a, 0, 1); return np.where(a <= .0031308, a * 12.92, 1.055 * a ** (1 / 2.4) - .055)
im = Image.open(sys.argv[1]).convert('RGB'); a = lin(np.asarray(im) / 255.); n = a.shape[0]; L = a @ [.2126, .7152, .0722]
face = L[int(n * .25):int(n * .75), int(n * .1):int(n * .5)]; mid = np.median(face[face > np.percentile(face, 40)])
m = np.clip((L / mid - .5) / .2, 0, 1)                       # leaves out the scalp under the hair and dark stubble
soft = lambda s: np.stack([G(a[..., i] * m, s) / (G(m, s) + 1e-3) for i in range(3)], -1)
s = n / 1024; ok = m > .9; tone = np.array([np.median(a[..., i][ok]) for i in range(3)])
low = .5 * soft(14 * s) + .5 * soft(46 * s); gain = np.clip((tone / np.maximum(low, 1e-3)), .6, 1.7) ** .72
out = a * (1 + (gain - 1) * m[..., None]); 
Image.fromarray((srgb(out) * 255 + .5).astype('uint8')).save(sys.argv[2], quality=90, method=6)
