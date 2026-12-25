"""More scanned heads for the bank of near faces (scanfit.py, scan_tex.py, heads.py). scanfit.py takes them in with: from heads_more import more; FIGURES.update(more(marks))
python heads_more.py fit w4 : wraps our head on the scan. blender -b --python heads_more.py -- bank women2 w1 w2 w3 w4 : all heads on one mesh. python heads_more.py skin women2 w4 : bakes the skin.
Places are pixels of scanfit.scanviews(). None of these faces may be used as it is: mix and reshape it (docs/PEOPLE.md)."""
import sys, os
BODY_W, BODY_M = (0, 40, .45, .50), (1, 45, .55, .66)


def more(marks):
    q = {}
    # a woman of 60, short hair with a loose fringe, both ears free, head leaning a little
    q['w4'] = marks([(405, 517), (418, 500), (435, 490), (455, 484), (475, 481), (495, 483), (515, 490), (540, 508), (515, 517), (490, 523), (465, 527), (440, 524), (420, 516), (475, 464), (420, 483), (520, 474),
                     (693, 494), (712, 474), (725, 461), (742, 452), (760, 448), (780, 449), (800, 455), (825, 467), (725, 495), (745, 498), (765, 496), (785, 491), (805, 480), (765, 428), (715, 443), (815, 443),
                     (541, 690), (716, 682), (560, 722), (700, 715), (623, 737), (625, 696), (612, 510), (620, 605),
                     (535, 860), (772, 836), (648, 845), (590, 848), (710, 835), (640, 838), (603, 837), (683, 827), (648, 866), (605, 865), (705, 855), (652, 917), (655, 960), (650, 1033)],
                    [(575, 507), (498, 585), (620, 796), (632, 650), (632, 530), (678, 775), (535, 730)], [(578, 402), (660, 485), (538, 716), (530, 560), (520, 420), (490, 690), (622, 640)],
                    [(535, 440), (490, 434), (445, 438), (395, 452), (350, 478)], [(672, 402), (715, 386), (760, 376), (810, 386), (850, 405)],
                    scan='HSR0112-Body-044', fine='HSR0112-Body-044-LOD0', size=1.02, iris=dict(r=(466, 505), l=(762, 468)), macro=BODY_W, ears=True, above=1640)
    # a woman of 23, dark hair drawn back, a loose lock before her left cheek, liner and lipstick
    q['w3'] = marks([(376, 428), (385, 420), (397, 414), (412, 410), (432, 408), (455, 412), (475, 422), (504, 446), (480, 450), (460, 453), (437, 455), (412, 450), (392, 440), (425, 392), (375, 408), (475, 402),
                     (665, 455), (695, 429), (715, 425), (739, 425), (760, 432), (776, 440), (788, 449), (797, 457), (692, 461), (712, 467), (735, 470), (758, 469), (780, 464), (747, 402), (695, 413), (797, 418),
                     (487, 630), (650, 638), (500, 656), (634, 664), (562, 682), (567, 625), (585, 430), (577, 520),
                     (441, 764), (682, 768), (560, 782), (510, 774), (620, 777), (560, 766), (530, 752), (590, 756), (555, 835), (510, 822), (605, 826), (555, 868), (555, 920), (560, 965)], [], [],
                    [(520, 345), (480, 330), (430, 322), (370, 326), (325, 350)], [(660, 350), (700, 342), (745, 332), (805, 343), (852, 385)],
                    scan='HSR0015-Body-054', fine='HSR0015-Body-054-LOD0', size=1.03, iris=dict(r=(437, 426), l=(727, 440)), macro=BODY_W, ears=False, above=1612, twin=((.9989, .0469, .0016), .16397, .050))
    # a man of 64, dark skin, short grey stubble; he looks aside, and a hat covers him down to the brows and the tops of the ears
    q['m4'] = marks([(302, 488), (318, 474), (335, 468), (355, 464), (378, 463), (398, 470), (415, 481), (440, 494), (422, 497), (403, 500), (378, 502), (350, 500), (325, 495), (365, 446), (305, 455), (415, 455),
                     (628, 500), (650, 488), (668, 477), (688, 470), (710, 468), (738, 474), (762, 485), (782, 498), (655, 503), (680, 508), (708, 514), (732, 517), (758, 511), (702, 459), (655, 471), (765, 474),
                     (396, 650), (649, 655), (425, 682), (620, 699), (512, 719), (530, 660), (525, 450), (530, 550),
                     (345, 798), (685, 836), (510, 832), (425, 818), (605, 840), (500, 782), (455, 765), (550, 773), (500, 888), (430, 868), (570, 888), (500, 915), (510, 985), (520, 1080)], [], [],
                    [(425, 392), (390, 382), (355, 374), (320, 366), (285, 356)], [(625, 402), (660, 392), (700, 381), (745, 372), (785, 380)],
                    scan='HSR0161-Body-006', fine='HSR0161-Body-006-LOD0', size=.87, iris=dict(r=(370, 485), l=(722, 495)), macro=BODY_M, ears=False, above=1676, turn=-56)
    # a man of 24, dark skin, thin moustache, a bathing cap over the hair
    q['m3'] = marks([(345, 578), (362, 567), (380, 560), (400, 553), (425, 550), (452, 553), (475, 565), (503, 594), (482, 594), (460, 599), (425, 601), (395, 596), (368, 584), (425, 515), (365, 533), (490, 535),
                     (698, 595), (715, 574), (735, 560), (758, 552), (785, 549), (812, 555), (835, 567), (853, 577), (722, 596), (750, 602), (778, 605), (808, 599), (835, 585), (775, 520), (715, 540), (835, 533),
                     (483, 765), (717, 765), (505, 812), (695, 812), (600, 806), (600, 755), (600, 560), (600, 650),
                     (462, 967), (745, 963), (605, 955), (530, 950), (675, 950), (602, 893), (550, 878), (655, 878), (605, 1038), (530, 1020), (680, 1022), (605, 1060), (600, 1130), (600, 1182)],
                    [(580, 540), (492, 650), (640, 818), (635, 690), (640, 560), (700, 775), (530, 765)], [(650, 548), (732, 645), (580, 806), (580, 680), (560, 560), (518, 775), (695, 760)],
                    [(505, 440), (450, 435), (395, 432), (330, 435), (290, 455)], [(690, 440), (740, 428), (785, 430), (835, 436), (895, 458)],
                    scan='HSR0042-Body-045', fine='HSR0042-Body-045-LOD0', size=.87, iris=dict(r=(425, 572), l=(780, 574)), macro=BODY_M, ears=True, above=1625)
    return q


# what is taken off each skin. edge: texels lost along hair or hat; spots: how much of a mole or red mark stays; lid: liner and lash shadow healed; lips: tone of a bare lip against the cheek, where paint was; liner: drawn lines round the eye go too; hair: how much darker than the skin beside it counts as hair; brow: how far drawn brows are lightened; shade: rows over which a hat's shadow is lifted
CLEAN = dict(w4=dict(edge=12, spots=.25, lid=.5, marks=[(1667, -21, 9)]), w3=dict(edge=14, spots=.3, lid=1., liner=True, hair=.95, brow=.35, lips=(.80, .56, .58)), m4=dict(edge=10, spots=.35, lid=.4, shade=(1690, 1735), wool=True, marks=[(1917, -27, 11)]), m3=dict(edge=12, spots=.35, lid=.3))


def clean(which, name):
    """after scan_tex.bank: hair, hat and paint out of the photograph; same file, same form"""
    import numpy as np, scan_tex as st, scanfit as sf, sculpt
    from scipy import ndimage as nd
    k = CLEAN[name]; f = f'{sf.OUT}skin-{name}.npz'; raw = f'{sf.OUT}raw-skin-{name}.npz'; s = dict(np.load(raw)); z = np.load(f'{sf.OUT}bank-{which}.npz'); c, n, ok, h = s['c'].astype(float), s['n'].astype(float), s['ok'].copy(), s['h']; im, h0 = sculpt.raster(z['uv'], z['F'], z['px'], len(h)); px = im[tuple(nd.distance_transform_edt(~h0, return_distances=False, return_indices=True))]
    x, a = px[..., 0], np.abs(px[..., 1] - 1058); sm = sculpt.sm; G = lambda q, r: np.stack([nd.gaussian_filter(q[..., j], r) for j in range(q.shape[-1])], -1) if q.ndim == 3 else nd.gaussian_filter(q, r)
    low = lambda q, m, r: G(q * m[..., None], r) / np.maximum(G(m.astype(float), r), 1e-6)[..., None]
    brow = (np.abs(x - 1688) < 26) & (a > 8) & (a < 165) & ~((a > 122) & (x < 1678)); lid = (x > 1700) & (x < 1748) & (a > 18) & (a < 140); lips = (np.abs(x - 1866) < 32) & (a < 72); nostril = (np.abs(x - 1812) < 26) & (a < 50); ear = (a > 235) & (a < 345) & (x > 1640) & (x < 1845); plain = h & ~brow & ~lid & ~lips & ~nostril & ~ear
    if name in ('w3', 'm4'): ok &= ~((a > 222) & (x > 1700))          # scraps of nape between hair and collar
    if k.get('wool'):          # his collar is grey where skin is brown; the hat's lining is black
        c0 = np.maximum(c, .003); q = c0[..., 0] / c0[..., 2]; m = h & ok; fr, fl = np.median(q[m]), np.median(c0.mean(2)[m]); wool = m & (G(q, 3) < .72 * fr) & (x > 1895) & (px[..., 1] < 1058 - 30); lining = m & (G(c0.mean(2), 2) < .34 * fl) & (x < 1700) & (a > 80); under = m & (G(c0.mean(2), 2) < .30 * fl) & (x > 1930)
        ok &= ~nd.binary_dilation(nd.binary_opening(wool, iterations=2) | lining | under, iterations=12)
    for mx, my, mr in k.get('marks', ()): ok &= ~((x - mx) ** 2 + (px[..., 1] - 1058 - my) ** 2 < mr ** 2)          # a mark by which she would be known: gone
    # 1. the border with hair or hat: a strip goes, and what is darker than the skin beside it; ears keep theirs
    rim = nd.binary_dilation(~ok & h & plain & ((x < 1700) | (a > 165)), iterations=k['edge']) & plain & ((x < 1690) | (a > 165)); ok &= ~rim
    c0 = np.maximum(c, .003); lum = c0.mean(2); m = ok & plain; ref = low(c0, m, 40).mean(2); hair = plain & ((x < 1672) | ((a > 170) & (x < 1790))) & (lum < k.get('hair', .86) * ref); ok &= ~nd.binary_dilation(nd.binary_opening(hair, iterations=1), iterations=5)
    # 2. moles and red marks: fine colour kept, blots of 3 to 15 texels levelled
    b = np.log(np.maximum(low(c0, ok | brow | lid, 3), .003) / np.maximum(low(c0, ok | brow | lid, 22), .003)) * (ok | brow | lid)[..., None]; blot = np.where(((np.abs(b).max(2) > .13) | (b[..., 0] - b[..., 1] > .06))[..., None], b, 0); blot = G(blot, 2) * (G(plain.astype(float), 4) * (ok))[..., None]; c0 = c0 * np.exp(-(1 - k['spots']) * blot)
    # high on the brow the tone is that of the cheek: no haze from the hair above
    if 'shade' not in k: lo = np.maximum(low(c0, ok & plain, 26), .003); fm = np.median(c0[h & ok & (a > 60) & (a < 165) & (x > 1755) & (x < 1815)], axis=0); w = ((1 - sm(x, 1625, 1672)) * (h & plain & ok))[..., None]; c0 = c0 * (1 + w * (np.clip(fm * .96 / lo, .7, 1.6) - 1))
    # 3. lids: liner and the shadow of lashes give way to the tone of the skin round the eye
    ck = h & ok & (a > 60) & (a < 165) & (x > 1755) & (x < 1815); fm = np.median(c0[ck], axis=0); L = k.get('liner'); zone = (lid | ((x > 1712) & (x < 1756) & (a > 14) & (a < 172))) if L else lid; q = G((zone & h).astype(float), 5) * k['lid']; dark = sm(-(c0.mean(2) / fm.mean()), *((-.80, -.62) if L else (-.72, -.42))) * q
    if L: dark = np.maximum(dark, q * sm(-(c0[..., 0] / np.maximum(c0[..., 2], .003)) / (fm[0] / fm[2]), -.80, -.62))          # white of the eye on the lid
    dark = np.clip(G(nd.grey_dilation(dark, 7), 3), 0, 1); c0 = np.exp(np.log(c0) * (1 - dark[..., None]) + dark[..., None] * np.log(fm * ([.88, .82, .80] if L else [.80, .74, .72]) * np.clip((np.maximum(c0, .003) / np.maximum(low(c0, h, 7), .003)) ** .6, *((.92, 1.08) if L else (.5, 2))))); n = n * (1 - dark[..., None] * [.8, .8, 0])
    if 'lips' in k:          # 4. paint: only where redder than the skin; light, dark and fine lines stay
        red = c0[..., 0] / np.maximum(c0[..., 1], .003) / (fm[0] / fm[1]); w = G(sm(red, 1.12, 1.40) * lips, 2)[..., None]; lo = np.maximum(low(c0, red * lips > 1.2, 14), .003); c0 = c0 * np.exp(w * .85 * np.log(np.clip(fm * k['lips'] / lo, .3, 6)))
    if 'brow' in k: w = (G((brow & h).astype(float), 3) * sm(-c0.mean(2) / fm.mean(), -.8, -.5) * k['brow'])[..., None]; c0 = c0 * np.exp(w * np.log(np.maximum(fm / c0, 1)))
    if 'shade' in k:          # 5. under the brim: brought to the tone of the cheek, its fine marks kept
        w = (1 - sm(x, *k['shade'])) * h; lo = np.maximum(low(c0, ok & h, 45), .003); c0 = c0 * (1 + w[..., None] * (np.clip(fm * .85 / lo, .8, 2.2) - 1))
    # 6. what was lost is filled from clean skin only, the scalp in the tone of the forehead
    ok &= h; tone = .4 * fm + .6 * np.median(c0[ok & plain], axis=0); top = plain | (brow & ('shade' in k)); src = ok & ~ear & ~brow & ~lid & ~lips & ~nostril; t = st.fill(c0, src); t = np.where((h & ~ok)[..., None], t, c0); soft = G(ok.astype(float), 5)[..., None]; far = h & ~ok; c1 = np.where(far[..., None], t, c0); mix = np.clip(2 * soft - 1, 0, 1); c1 = np.where((ok & top)[..., None], c0 * mix + st.fill(c0, src & (soft[..., 0] > .9)) * (1 - mix), c1)
    w = ((1 - np.clip(1.6 * G(ok.astype(float), 22), 0, 1)) * (h & ~ok))[..., None] * (1 - G((lid | lips | nostril).astype(float), 6))[..., None]; c1 = c1 * (1 + w * (tone / np.maximum(low(c1, h, 12), .003) - 1))
    n = np.where((plain & ok)[..., None], n * mix + np.array([0, 0, 1.]) * (1 - mix), n); n[h & ~ok & plain] = [0, 0, 1]; n /= np.maximum(np.linalg.norm(n, axis=-1, keepdims=True), 1e-9)
    np.savez(f, c=c1.astype('f4'), n=n.astype('f4'), ok=ok, h=h); print(name, 'cleaned: kept %.0f %% of the sheet, was %.0f %%' % (100 * ok[h].mean(), 100 * s['ok'][h].mean()), 'cheek', fm.round(3))


def pairs(name, limit=8.):
    """each landmark against its partner turned over the middle of the face, mm. The sheet follows a wrong landmark faithfully, so its own numbers never show one; this does"""
    import numpy as np, scanfit as sf
    P = [(0, 23, 'outer corner')] + [(1 + i, 22 - i, 'upper lid') for i in range(6)] + [(7, 16, 'inner corner')] + [(8 + i, 24 + i, 'lower lid') for i in range(5)] + [(13, 29, 'crease'), (14, 31, 'crease'), (15, 30, 'crease'), (32, 33, 'nose wing'), (34, 35, 'wing base'), (40, 41, 'mouth corner'), (43, 44, 'mouth line'), (46, 47, 'upper lip'), (49, 50, 'lower lip')]
    B = np.load(f'{sf.OUT}scanfit-{name}.npz')['B']; a, b = B[[p[0] for p in P]], B[[p[1] for p in P]]; n = a - b; n = np.median(n / np.linalg.norm(n, axis=1)[:, None], 0); n /= np.linalg.norm(n); c = np.median((a + b) / 2 @ n); e = 1000 * np.linalg.norm(a - 2 * (a @ n - c)[:, None] * n - b, axis=1)
    print(name, 'left against right, mm: median %.1f, worst %.1f (%s)' % (np.median(e), e.max(), P[int(e.argmax())][2]), *[f'  LOOK AGAIN: {p[2]} {q:.0f}' for p, q in zip(P, e) if q > limit])


def upright(sc, figures):
    """two repairs as a scan is read, so that everything after sees them. turn: degrees, for a head that looks aside. twin: (normal, offset, from) of her plane of symmetry: beyond it on the left, where hair hangs, the right side stands in, turned over"""
    import numpy as np
    base = sc.Scan; todo = {k[q]: k for k in figures.values() if k.get('turn') or k.get('twin') for q in ('scan', 'fine')}
    class Scan(base):
        def __init__(s, name, *a, **kw):
            super().__init__(name, *a, **kw); k = todo.get(name, {}); t = np.radians(k.get('turn', 0.))
            if t: R = np.array([[np.cos(t), 0, np.sin(t)], [0, 1, 0], [-np.sin(t), 0, np.cos(t)]]); s.V = s.V @ R.T; s.N = s.N @ R.T
            if 'twin' in k:
                top_ = s.V[s.V[:, 1] > s.V[:, 1].max() - .25]; mid = np.median(top_, 0); s.frame = [mid[0], s.V[:, 1].max() - .16, mid[2]]
                n, c, cut = np.array(k['twin'][0]), *k['twin'][1:]; n = n / np.linalg.norm(n); h = s.V @ n - c; top = s.V[:, 1] > 1.40; keep = ~((h < -cut) & top)[s.F].all(1); src = ((h > cut * .97) & top)[s.F].all(1); m = len(s.V)
                s.V = np.r_[s.V, s.V - 2 * h[:, None] * n]; s.N = np.r_[s.N, s.N - 2 * (s.N @ n)[:, None] * n]; s.uv = np.r_[s.uv[keep], s.uv[src][:, ::-1]]; s.F = np.r_[s.F[keep], s.F[src][:, ::-1] + m]
    sc.Scan = Scan; import scanfit as sf; plain = sf.scanviews          # the marks were set on the picture of the untouched scan: added points must not move its frame (they did once, by several pixels: her nose slid)
    def scanviews(s):
        f = getattr(s, 'frame', None); return plain(s) if f is None else {n: sc.view(s, y, 0, f, h, 1200)[1] for n, y, h in (('front', 0, .12), ('right', 1.57, .13), ('left', -1.57, .13))}
    sf.scanviews = scanviews


if __name__ == '__main__':
    sys.dont_write_bytecode = True; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); a = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    if a[0] == 'bank': import near; near.bank(a[2:], near.WOMAN if a[1].startswith('women') else near.MACRO, a[1]); sys.exit(0)          # in Blender. build.py knows only the names men and women, and would lay women2 on the man's body
    import scanfit as sf, scanned as sc
    sf.FIGURES.update(more(sf.marks)); upright(sc, sf.FIGURES)
    if a[0] == 'fit': [(sf.fit(n), pairs(n)) for n in a[1:]]
    if a[0] == 'skin':
        import scan_tex
        for n in a[2:]:          # scan_tex writes skin-<n>.npz; that raw picture is kept beside it so that clean can be run again alone
            scan_tex.bank(a[1], n); os.replace(f'{sf.OUT}skin-{n}.npz', f'{sf.OUT}raw-skin-{n}.npz'); clean(a[1], n)
    if a[0] == 'clean': [clean(a[1], n) for n in a[2:]]
