"""raw/m3/light_*.npy, raw.npz -> what the game reads: light_{day,gas}.webp (root of the share of a top level), light_grid.bin (17 x 27 x 3 places, six sides, day rgb and candle level as halves), places.json. Run with the project's Python."""
import json, os, sys, numpy as np
from PIL import Image
from scipy import ndimage as nd
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../..', (sys.argv[1:] or ['raw/m3'])[0], ''); J = json.load(open(D + 'places.json')); J['wall'] = {}
for k in ('day', 'gas'):
    a = np.load(D + f'light_{k}.npy').astype('f'); on = a.sum(2) > 1e-6; l0 = nd.median_filter(a.sum(2), 3); lit = nd.percentile_filter(l0, 85, 13); hid = (l0 < .30 * lit) | ~on; hid = nd.binary_dilation(hid, iterations=1) & (l0 < .6 * lit) | ~on; ix = nd.distance_transform_edt(hid, return_distances=False, return_indices=True); a = np.where(hid[..., None], a[ix[0], ix[1]] * .8, a); on = a.sum(2) > 1e-6      # wall under pilasters and panels never sees light: take it from beside, or a black rim shows
    med = np.stack([nd.median_filter(a[..., i], 3) for i in range(3)], 2); l = lambda q: q.sum(2, keepdims=True)
    a = np.where(on[..., None], a, med); s = np.sqrt(np.maximum(a, 0)); g = np.zeros_like(s); w = np.zeros(s.shape[:2] + (1,), 'f')      # edge-keeping blur against grain
    for dy in range(-2, 3):
        for dx in range(-2, 3):
            q = np.roll(s, (dy, dx), (0, 1)); e = np.exp(-(dx * dx + dy * dy) / 3 - (np.abs(l(q) - l(s)) / (.05 * l(s) + .01)) ** 2) * np.roll(on, (dy, dx), (0, 1))[..., None]; g += q * e; w += e
    s = np.where(w > 0, g / np.maximum(w, 1e-6), s); Y = s @ np.array([.2126, .7152, .0722], 'f'); W = (on & (Y > 0)).astype('f')      # brightness: single bright specks out, then an even blur where the light is weak; colour: broad only, or packing makes blotches of it
    m5 = nd.median_filter(Y, 5); Y = np.where(Y > m5 * 1.25 + .004, m5, Y); b = nd.gaussian_filter(Y * W, 1.6) / np.maximum(nd.gaussian_filter(W, 1.6), 1e-4); q = np.exp(-(np.abs(b - Y) / (.10 * b + .004)) ** 2); Y = np.where(W > 0, b * q + Y * (1 - q), Y); C = np.stack([nd.gaussian_filter(s[..., i] * W, 6) / np.maximum(nd.gaussian_filter(s @ np.array([.2126, .7152, .0722], 'f') * W, 6), 1e-5) for i in range(3)], 2); s = np.where(on[..., None], Y[..., None] * C, s); top = float(np.percentile(s[on], 99.8)); J['wall'][k] = top * top
    # beside a flame it is brighter than the picture can hold: it keeps its colour there, or it would turn white and look blue in the warm room
    rs = np.random.RandomState(1); s = s / np.maximum(s.max(2, keepdims=True) / top, 1); im = np.clip(s / top, 0, 1) * 255 + rs.rand(*s.shape[:2])[..., None]; Image.fromarray(np.clip(im, 0, 255).astype('u1')).save(D + f'light_{k}.webp', quality=96, method=6); print(k, 'top', top * top, 'mean', (s[on] ** 2).mean(0), os.path.getsize(D + f'light_{k}.webp') // 1024, 'kB')
z = np.load(D + 'raw.npz'); X0, Y0, NX, NY, *H = z['dims']; NX, NY = int(NX), int(NY); d, g = [z[k].reshape(3, NY, NX, 6, 4, 3).mean(4) for k in ('gridday', 'gridgas')]      # height, along, across, side
for a in (d, g):       # places inside walls take their neighbours' light
    for h in range(3):
        m = a[h].sum((2, 3)); ok = m > np.percentile(m, 50) * .06; i = nd.distance_transform_edt(~ok, return_distances=False, return_indices=True); a[h] = a[h][i[0], i[1]]
lum = lambda c: (c * [.2126, .7152, .0722]).sum(-1); J['tint'] = (g.mean((0, 1, 2, 3)) / lum(g.mean((0, 1, 2, 3)))).tolist(); v = np.concatenate([d, lum(g)[..., None]], -1)      # h, y, x, side, 4
# three axes: z = along the room (game -Z = Blender +Y), sides in the order +x -x +y -y +z -z of the game; heights of one side lie together
order = [0, 1, 4, 5, 3, 2]; v = v[:, ::-1][:, :, :, order]; out = np.transpose(v, (1, 3, 0, 2, 4)).reshape(NY, 18, NX, 4); out.astype('<f2').tofile(D + 'light_grid.bin'); J['grid'] = {'x0': float(X0), 'z0': float(-(Y0 + NY - 1)), 'n': [NX, 18, NY], 'h': [float(q) for q in H]}
json.dump(J, open(D + 'places.json', 'w')); print('grid', out.shape, out[..., :3].mean(), out[..., 3].mean(), 'flames', len(J['candles']))
