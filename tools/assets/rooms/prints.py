"""Old views of the quarter for the print shop, cut from museum scans in reference/ (public domain, CC0; docs/credits.d/prints.json) and laid on one sheet: public/tex/prints.webp and src/game/rooms/prints.json.
Red library stamps are later than 1896 and are painted out. python tools/assets/rooms/prints.py"""
import glob, json, unicodedata, numpy as np
from fnmatch import fnmatch
from PIL import Image
from scipy.ndimage import binary_dilation, gaussian_filter
R = ''
# file, crop (fractions x0 y0 x1 y1), height on the sheet, real width in metres of the picture, words
L = [('gare-vincennes/1874-gare*262-2.jpg', (.112, .105, .898, .842), 512, .30, 'gare', 'La gare de Vincennes, 1874', 'The Vincennes station, 1874'),
 ('place-bastille/1889-vue*', (.012, .02, .988, .98), 512, .52, 'vue', 'La Bastille à vol d’oiseau, 1889', 'The Bastille from the air, 1889'),
 ('phares-bastille/1882-souvenir*', (.015, .02, .985, .98), 640, .46, 'fete', 'Souvenir du 14 juillet 1882', 'Souvenir of 14 July 1882'),
 ('place-bastille/1877-colonne*', (.29, .277, .705, .612), 640, .20, 'boulevard', 'La Colonne vue du boulevard, eau-forte', 'The Column from the boulevard, etching'),
 ('place-bastille/1877-place*', (.286, .22, .704, .661), 720, .20, 'colonne', 'La Colonne de Juillet, eau-forte', 'The July Column, etching'),
 ('rue-saint-antoine/1889-la-maison*', (.15, .109, .85, .853), 880, .28, 'baudin', 'Rue Saint-Antoine, 1889', 'Rue Saint-Antoine, 1889'),
 ('rue-des-francs-bourgeois/1887-d-ap*', (.014, .02, .98, .915), 880, .34, 'tourelle', 'La maison à tourelle, 1887', 'The house with the turret, 1887'),
 ('rue-pavee/*11461-2.jpg', (.048, .025, .98, .945), 880, .24, 'lamoignon', 'L’hôtel Lamoignon, eau-forte', 'The Hôtel Lamoignon, etching')]
W, sheet, out, x, y, row = 2048, Image.new('RGB', (2048, 2300), (205, 196, 170)), {}, 4, 4, 0
for pat, (a, b, c, d), h, wide, key, fr, en in L:
    f = [q for q in glob.glob(R + 'reference/' + pat.split('/')[0] + '/*') if fnmatch(unicodedata.normalize('NFC', q), '*' + pat.split('/')[1])][0]
    im = Image.open(f).convert('RGB'); w0, h0 = im.size; p = np.asarray(im.crop((int(a * w0), int(b * h0), int(c * w0), int(d * h0)))).astype(float)
    if key != 'fete':
        red = (p[..., 0] - p[..., 1] > 62) & (p[..., 1] - p[..., 2] < 45); red[:int(len(p) * .8)] = False; ys, xs = np.nonzero(red); m = np.zeros(red.shape, bool)
        if len(ys): yy, xx = np.mgrid[:red.shape[0], :red.shape[1]]; cy, cx = np.median(ys), np.median(xs); m = ((yy - cy) / (np.ptp(np.percentile(ys, [3, 97])) / 2 + 9)) ** 2 + ((xx - cx) / (np.ptp(np.percentile(xs, [3, 97])) / 2 + 9)) ** 2 < 1.4
        if m.any(): k = (~m)[..., None].astype(float); soft = gaussian_filter(p * k, (14, 14, 0)) / np.maximum(gaussian_filter(k, (14, 14, 0)), 1e-3); rng = np.random.default_rng(3); p = np.where(m[..., None], soft + rng.normal(0, 7, p.shape[:2])[..., None], p)
        print(key, int(m.sum()), 'red')
    if key == 'baudin': g = p.mean(2, keepdims=True); p = 255 * ((g + (p - g) * .55) / 255) ** .72  # the wash has browned since; brought back towards new paper
    im = Image.fromarray(np.clip(p, 0, 255).astype('uint8')); w = round(im.width * h / im.height)
    im = im.resize((w, h), Image.LANCZOS)
    if x + w > W - 4: x, y, row = 4, y + row + 8, 0
    sheet.paste(im, (x, y)); out[key] = dict(box=[x, y, w, h], w=wide, h=round(wide * h / w, 4), fr=fr, en=en); x += w + 8; row = max(row, h); print(key, w, h, x, y)
H = y + row + 4; print('height', H); sheet = sheet.crop((0, 0, W, H)); sheet.save(R + 'public/tex/prints.webp', quality=80, method=6)
json.dump(dict(size=[W, H], prints=out), open(R + 'src/game/rooms/prints.json', 'w'), ensure_ascii=False, indent=1); sheet.resize((1024, H // 2)).save(R + 'artifacts/rooms/prints.jpg')
