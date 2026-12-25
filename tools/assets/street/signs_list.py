# The signs themselves (read by signs.py). All trade names are invented.
SIGNS = {}
def sign(style, gilt=False):
    def d(f): SIGNS[f.__name__] = (f, style); return f
    return d
def make(n):
    f, style = SIGNS[n]; s = f(n); c, m = s.out(); return c, m, dict(wm=s.wm, hm=s.hm, style=style, gilt=bool(s.gilt))
def reg(name, style, f): SIGNS[name] = (f, style)
PP = 400
# ---- shop fascias
def fascia(name, text, kind, base, ink, k='didot', wm=3.6, hm=.52, sub=None, left=None, right=None, shade=None, cap_=.24, track=.12, orn=True, border=None, fill=.8, ksub='didot', **wx):
    def f(n):
        s = Sign(n, wm, hm, PP, base, .22 if kind == 'glass' else .5); y = hm * .5 + cap_ / 2 - (.045 if sub else 0); wt = wm * fill
        if left or right: wt = wm * min(fill, .56)
        m = s.text(text, wm / 2, y, cap_, k, track=track, maxw=wt)
        xs = np.where(m.max(0) > .5)[0]; x0, x1 = xs[0] / s.k, xs[-1] / s.k
        if border: s.frame(.035, .005, border, notch=.03 if orn else 0, gap=.012)
        if ink == 'gold':
            if kind != 'glass': s.shade(m, cap_ * .09, shade or '#1a120a', '#0c0805')
            s.outline(m, .0022, '#2a1a08'); s.gold(m, bevel=.42)
        else: s.shade(m, cap_ * .13, shade or '#5a2a1c', outline=None); s.outline(m, .0025, '#1b1410'); s.flat(m, ink)
        ic = 'gold' if ink == 'gold' else ink
        def small(t, x, yy, h, mw, kk=ksub):
            q = s.text(t, x, yy, h, kk, track=.14, maxw=mw); s.gold(q, bevel=.25) if ink == 'gold' else s.flat(q, ink)
        if sub: small(sub, wm / 2, hm - .062, .05, wm * .7)
        side = (x0 - .06) 
        for t, x in ((left, (x0 + .04) / 2), (right, (x1 + wm - .04) / 2)):
            if not t: continue
            L = t.split('|'); hh = min(.085, .2 / len(L))
            for i, q in enumerate(L): small(q, x, hm / 2 + hh / 2 + (i - (len(L) - 1) / 2) * hh * 1.75, hh, x0 - .16)
        if orn and not left and x0 > .42:
            for x, fl in ((x0 / 2 + .03, 1), (wm - x0 / 2 - .03, -1)): s.scroll(x, y - cap_ / 2, min(.34, x0 * .55), ic, fl, .0035)
        return s.weather(**({**dict(kind='glass', craze=0, fade=.06, dust=.28, chips=.05) , **wx} if kind == 'glass' else {**dict(dust=.32, fade=.18, craze=.3, chips=.14), **wx}))
    reg(name, 'fascia_' + kind, f)
fascia('cafe_1', 'CAFÉ VAUCLIN', 'glass', '#0b0c0d', 'gold', 'didot', 4.4, .55, left='BILLARDS|AU 1^e^r', right='GLACES|SORBETS', cap_=.25, track=.14, border='gold')
fascia('cafe_2', 'CAFÉ DU PONT-LEVIS', 'wood', '#22382c', '#e6d5a4', 'wide', 4.0, .52, cap_=.23, shade='#8a3b22', border='#c9a95c')
fascia('cafe_3', 'AUX DEUX TOURELLES', 'wood', '#4a1717', 'gold', 'fat', 3.8, .55, sub='CAFÉ — RESTAURANT — VINS FINS', cap_=.22, border='gold')
fascia('tabac', 'TABAC', 'wood', '#6d1a14', '#f0e2bd', 'slab', 2.6, .5, left='CIGARES|TIMBRES', right='LIQUEURS|CAFÉ', cap_=.25, shade='#2a0c08', border='#d8b56a')
fascia('boulangerie', 'BOULANGERIE CORBRION', 'glass', '#1a0f0a', 'gold', 'didot', 3.7, .52, sub='PAINS DE LUXE  —  PAIN DE GRUAU  —  PAIN DE SEIGLE', cap_=.2, border='gold')
fascia('vins_1', 'VINS', 'wood', '#5b1512', '#ecc75c', 'fat', 3.4, .5, left='L. MALVAUX', right='LIQUEURS', cap_=.29, track=.3, shade='#1c0705', border='#c99b3f')
fascia('vins_2', 'AU TONNEAU D’ARGENT', 'wood', '#2c2016', '#e9dcc0', 'lat', 3.8, .52, sub='COMMERCE DE VINS — TRAITEUR', cap_=.19, shade='#7c2a1a', border='#b99a62')
fascia('hotel', 'HÔTEL DE LA CLOCHE BLEUE', 'wood', '#1d2a3d', '#efe5cb', 'wide', 4.0, .48, cap_=.17, shade='#7a8aa0', border='#cbb27a')
fascia('chapellerie', 'CHAPELLERIE TESSANDIER', 'glass', '#0c0b0e', 'gold', 'didot', 4.0, .5, cap_=.2, border='gold')
fascia('mercerie', 'À LA BOBINE D’OR', 'wood', '#39424b', 'gold', 'didot', 3.5, .52, sub='MERCERIE — RUBANS — DENTELLES — BONNETERIE', cap_=.2, border='gold')
fascia('epicerie', 'ÉPICERIE HURTREL', 'wood', '#7a5a26', '#f3e6c4', 'slab', 3.8, .52, sub='CAFÉS TORRÉFIÉS — HUILES — SAVONS — BOUGIES', cap_=.2, shade='#3a2008', border='#e6cf95')
fascia('coiffeur', 'COIFFEUR', 'wood', '#dcd5c2', '#22365a', 'clar', 2.8, .48, left='ARSÈNE', right='BARBE|POSTICHES', cap_=.21, track=.18, shade='#a8906a', border='#22365a')
fascia('pharmacie', 'PHARMACIE QUÉNARDEL', 'glass', '#07140f', 'gold', 'didot', 3.6, .52, sub='ORDONNANCES — HERBORISTERIE', cap_=.21, border='gold')
fascia('boucherie', 'BOUCHERIE PRADELIN', 'wood', '#74100f', 'gold', 'fat', 3.6, .5, cap_=.23, border='gold')
fascia('charbonnier', 'BOIS & CHARBONS', 'wood', '#2a2622', '#d9c793', 'slab', 2.9, .46, cap_=.2, shade='#6b2a18', orn=False, craze=.5, dust=.5, chips=.24)
fascia('horlogerie', 'HORLOGERIE', 'glass', '#0d0f16', 'gold', 'wide', 3.0, .48, sub='J. LACHAUSSOIS — BIJOUTERIE — RÉPARATIONS', cap_=.18, border='gold')
fascia('quincaillerie', 'QUINCAILLERIE ROUVENAT', 'wood', '#2f4a3a', '#eadfb8', 'clar', 4.0, .5, sub='OUTILS — SERRURES — FERS & CLOUS', cap_=.2, shade='#15241b', border='#c8b071')
fascia('librairie', 'LIBRAIRIE MÉRIGON', 'wood', '#26211c', 'gold', 'didot', 3.2, .48, sub='LIVRES ANCIENS & MODERNES', cap_=.19, border='gold')
fascia('cremerie', 'CRÉMERIE DU MARAIS', 'wood', '#cfd6d2', '#2a4f74', 'lat', 3.2, .48, sub='LAIT — BEURRE — ŒUFS — FROMAGES', cap_=.18, shade='#9aa7a6', border='#2a4f74')
fascia('teinturerie', 'TEINTURERIE CAZALOU', 'wood', '#3a2a4a', '#efe2c6', 'narrow', 3.4, .48, sub='NETTOYAGE À SEC — DEUIL EN 24 HEURES', cap_=.2, shade='#170f20', border='#c4a869')
fascia('papeterie', 'PAPETERIE SAVIGNARD', 'wood', '#7d7257', '#1f1a14', 'wide', 3.3, .46, cap_=.17, shade='#c9bd98', border='#1f1a14')
fascia('cordonnier', 'CORDONNERIE', 'wood', '#3d2a1a', '#e2c98c', 'bio', 2.6, .44, sub='CHAUSSURES SUR MESURE — RESSEMELAGES', cap_=.15, shade='#120b06', border=None, orn=False)
fascia('patisserie', 'PÂTISSERIE BERTHONNET', 'wood', '#e2d9c4', 'gold', 'didot', 3.6, .5, cap_=.22, shade='#7a5f3a', border='gold')
fascia('blanchisserie', 'BLANCHISSERIE', 'wood', '#6d86a0', '#f4efe0', 'clar', 2.8, .44, cap_=.18, shade='#2f4358', orn=True, border='#f4efe0')
fascia('meubles', 'MEUBLES GUILLEMARD', 'wood', '#5a2f18', '#f0dcae', 'fat', 4.0, .52, sub='ÉBÉNISTERIE — SIÈGES — LITERIE — FABRIQUE AU FOND DE LA COUR', cap_=.21, shade='#20100a', border='#d3aa5c')
# ---- hanging and balcony signs
def carotte(n):
    s = Sign(n, .36, 1.0, 420); Y, X = np.mgrid[0:s.H, 0:s.W].astype('f'); y = Y / s.H; x = (X / s.W - .5) * 2; hw = .30 + .66 * np.sin(np.pi * np.clip(y, 0, 1)) ** .8; m = np.clip((hw - np.abs(x)) * s.W / 2 + .5, 0, 1); q = x / hw
    s.put(m, (col('#9c1d14') * (1.08 - .5 * np.abs(q)[..., None] ** 2)), .35); b = np.clip(1 - np.abs(np.abs(q) - .86) * 26, 0, 1) * m; s.flat(b, '#e6c05a')
    for i, ch in enumerate('TABAC'): t = s.text(ch, .18, .315 + i * .128, .09, 'slab'); s.outline(t, .003, '#3a0a06'); s.flat(t, '#f3e3b6')
    a = s.a.copy(); s.weather(dust=.25, fade=.12, craze=.2, chips=.1); s.a = a; return s
reg('tabac_carotte', 'hanging', carotte)
def dentiste(n):
    s = Sign(n, 2.6, .42, PP); m = s.text('DENTISTE', 1.3, .31, .22, 'didot', track=.3, maxw=2.4); s.shade(m, .016, '#7a5a1e', '#3a2810'); s.gold(m, bevel=.5); return s
reg('dentiste', 'letters', dentiste)
def plaque(name, lines, wm, hm, base, ink, k='didot', border=None, kind='wood', rnd=0):
    def f(n):
        s = Sign(n, wm, hm, PP if wm > .8 else 560, base, .25 if kind == 'glass' else .5); H = sum(l[1] for l in lines); g = (hm - H - (.1 if border else .05) * hm * 2) / max(1, len(lines)); y = (.1 if border else .05) * hm + g / 2
        for t, h, *kk in lines:
            y += h; q = s.text(t, wm / 2, y, h, (kk or [k])[0], track=.08, maxw=wm * .84); y += g
            if ink == 'gold': s.gold(q, bevel=.35)
            else: s.flat(q, ink)
        if border: s.frame(min(wm, hm) * .05, .005, border, notch=.02, gap=.01)
        return s.weather(kind=kind, **(dict(craze=0, fade=.05, dust=.22, chips=.04) if kind == 'glass' else dict(dust=.3, fade=.15, craze=.3, chips=.15)))
    reg(name, 'panel_' + kind, f)
plaque('dentiste_panel', [('CABINET DENTAIRE', .055), ('A. DELFOSSE', .085, 'fat'), ('Dents & Dentiers', .06, 'ital'), ('AU 1^e^r ÉTAGE', .045)], .8, .5, '#0c0c0d', 'gold', border='gold', kind='glass')
plaque('hotel_panel', [('HÔTEL', .14, 'fat'), ('MEUBLÉ', .09), ('Chambres & Cabinets', .055, 'ital'), ('AU MOIS & À LA JOURNÉE', .04)], .8, .66, '#d8cfb8', '#6a1712', border='#6a1712')
plaque('boulangerie_panel', [('Brioches', .075, 'script2'), ('GALETTES', .06), ('CROISSANTS', .06), ('Petits Fours', .07, 'script2')], .5, .62, '#1a0f0a', 'gold', border='gold', kind='glass')
plaque('vins_panel', [('VINS', .10, 'fat'), ('À EMPORTER', .045), ('depuis 50 c. le litre', .045, 'ital')], .56, .42, '#5b1512', '#ecc75c', border='#c99b3f')
plaque('cafe_panel_1', [('DÉJEUNERS', .06), ('DÎNERS', .06), ('à toute heure', .05, 'ital')], .5, .4, '#0b0c0d', 'gold', border='gold', kind='glass')
plaque('cafe_panel_2', [('BIÈRES', .07), ('DE MARS', .05), ('Le Bock 30 c.', .05, 'ital')], .5, .4, '#0b0c0d', 'gold', border='gold', kind='glass')
plaque('coiffeur_panel', [('TAILLE', .05), ('DE CHEVEUX', .05), ('50 c.', .08, 'fat'), ('BARBE 25 c.', .045)], .44, .44, '#dcd5c2', '#22365a', border='#22365a')
# ---- letters painted on walls (alpha)
def wall(name, lines, wm, hm, ink, amt=.55, ground=None, ppm=150):
    def f(n):
        s = Sign(n, wm, hm, ppm, None, .9)
        if ground: s.put(np.ones((s.H, s.W), 'f'), ground)
        for t, y, h, kk, w in lines: m = s.text(t, wm / 2, y, h, kk, track=.08, maxw=w or wm * .92); s.shade(m, h * .06, '#6b5a48') if h > .4 and not ground else None; s.flat(m, ink, brush=.1)
        return s.wear_alpha(amt)
    reg(name, 'wall', f)
wall('wall_ebenisterie', [('ÉBÉNISTERIE', .62, .42, 'slab', None), ('ROUVENAT & FILS', 1.18, .34, 'grot', None), ('SIÈGES — BRONZES — MARQUETERIE', 1.55, .16, 'sans', None)], 5.2, 1.75, '#26231f')
wall('wall_bains', [('BAINS', .62, .46, 'fat', None), ('CHAUDS & DE VAPEUR', .92, .15, 'sans', None), ('AU FOND DU PASSAGE', 1.17, .11, 'sans', None)], 2.4, 1.32, '#23405c')
wall('wall_vins', [('VINS EN GROS', .5, .36, 'slab', None), ('A. BOISSONNADE', .92, .24, 'didot', None)], 3.8, 1.1, '#6b1c14')
wall('wall_defense', [('DÉFENSE D’AFFICHER', .17, .12, 'grot', None), ('LOI DU 29 JUILLET 1881', .33, .075, 'grot', 1.3)], 1.8, .4, '#1d1b18', .45, ppm=220)
wall('wall_remise', [('REMISES & ÉCURIES À LOUER', .22, .15, 'sans', None), ('S’ADRESSER AU CONCIERGE', .44, .09, 'sans', None)], 2.8, .52, '#2a2622', ppm=180)
# ---- enamel
def enamel_wx(s, chips=.3):
    H, W, k = s.H, s.W, s.k; Y, X = np.mgrid[0:H, 0:W].astype('f'); x = np.minimum(X, W - X) / k; y = np.minimum(Y, H - Y) / k; d = np.hypot(np.minimum(x - .018, 9), np.minimum(y - .018, 9)) # screw holes at the corners
    n = noise(H, W, .012 * k, s.seed + 30, 4); m = sm(.0, .004, .006 + .010 * chips * n * 2 - d); hole = sm(0, .001, .0035 - d); e = np.minimum(x, y); m = np.maximum(m, sm(.80, .82, n + .30 * np.exp(-e / .005) - .16) * min(1, chips * 3))
    s.put(m, '#33211a', .9); s.put(sm(0, .004, .013 - d) * (1 - m) * .5, '#8a4a22', .8); s.put(hole, '#6b675f', .5)
    run = sm(.55, .9, noise(H, W, .03 * k, s.seed + 31, 4, 1, 14)) * .10; s.put(run + .10 * sm(.6, 1, Y / H), '#54493c'); return s
def rue(name, words, arr, wm=None, hm=.4):
    def f(n):
        L = words.split('|'); big = max(L, key=len); w = wm or max(.62, min(1.05, .1 + len(big) * .068)); s = Sign(n, w, hm, 580, '#1b3a7a', .16); Y, X = np.mgrid[0:s.H, 0:s.W].astype('f'); d = np.minimum(np.minimum(X, s.W - X), np.minimum(Y, s.H - Y)) / s.k
        band = lambda a, b: np.clip((b - d) * s.k + .5, 0, 1) * np.clip((d - a) * s.k + .5, 0, 1)
        s.put(band(-1, .035), '#1f4a36'); s.put(band(.028, .031), '#0e1512'); s.put(band(.031, .035), '#e9ebe6'); s.put(band(-1, .003), '#132a20')
        top = .045 + .03; m = s.text(arr, w / 2, .092, .032, 'sans', track=.06); s.flat(m, '#eceee9', brush=.01)
        ys, hs = ((.225, .088), (.332, .062)) if len(L) == 2 else ((.265, .1),)[:1] + ((0, 0),)
        rows = [(L[0], .19, .06), (L[1], .322, .098)] if len(L) == 2 else [(L[0], .275, .105)]
        for t, y, h in rows: s.flat(s.text(t, w / 2, y, h, 'sans', track=.05, maxw=w - .13), '#eef0ea', brush=.01)
        return enamel_wx(s, .25)
    reg('rue_' + name, 'enamel', f)
rue('saint_antoine', 'RUE|SAINT-ANTOINE', '4^e ARR^t'); rue('place_bastille', 'PLACE|DE LA BASTILLE', '4^e ARR^t'); rue('place_bastille_11', 'PLACE|DE LA BASTILLE', '11^e ARR^t'); rue('place_bastille_12', 'PLACE|DE LA BASTILLE', '12^e ARR^t')
rue('beaumarchais', 'BOULEVARD|BEAUMARCHAIS', '4^e ARR^t'); rue('henri_iv', 'BOULEVARD|HENRI IV', '4^e ARR^t'); rue('de_la_bastille', 'RUE|DE LA BASTILLE', '4^e ARR^t'); rue('charenton', 'RUE|DE CHARENTON', '12^e ARR^t'); rue('lyon', 'RUE DE LYON', '12^e ARR^t'); rue('bd_bastille', 'BOULEVARD|DE LA BASTILLE', '12^e ARR^t')
rue('faubourg', 'RUE DU FAUBOURG|SAINT-ANTOINE', '11^e ARR^t'); rue('roquette', 'RUE|DE LA ROQUETTE', '11^e ARR^t'); rue('tournelles', 'RUE|DES TOURNELLES', '4^e ARR^t')
def digit(ch, side):
    def f(n):
        w = .11 if side == 'S' else .085; s = Sign(n, w, .15, 640, '#1b3a7a', .16); Y, X = np.mgrid[0:s.H, 0:s.W].astype('f'); x = X / s.k; W = w; d = np.minimum(Y, s.H - Y) / s.k
        if side in 'LS': d = np.minimum(d, x)
        if side in 'RS': d = np.minimum(d, W - x)
        s.put(np.clip((.007 - d) * s.k + .5, 0, 1), '#e9ebe6'); s.put(np.clip((.003 - d) * s.k + .5, 0, 1), '#1b3a7a')
        s.flat(s.text(ch, w / 2 + (.006 if side == 'L' else -.006 if side == 'R' else 0), .113, .078, 'didot', w=None, maxw=.066), '#eef0ea', brush=.01); s.put(.12 * sm(.6, 1, Y / s.H), '#54493c'); return s
    return f
for c_ in '0123456789':
    for sd in 'LRS':
        if not (sd != 'R' and c_ == '0'): reg(f'num_{sd}{c_}', 'enamel', digit(c_, sd))
def small_enamel(name, lines, wm, hm, base='#1b3a7a', ink='#eef0ea', ppm=900):
    def f(n):
        s = Sign(n, wm, hm, ppm, base, .16); s.frame(.007, .003, ink); H = len(lines)
        for i, (t, h) in enumerate(lines): s.flat(s.text(t, wm / 2, hm * (i + .5) / H * .8 + hm * .1 + h / 2, h, 'sans', track=.05, maxw=wm * .82), ink, brush=.01)
        return enamel_wx(s, .2)
    reg(name, 'enamel', f)
small_enamel('gaz_etages', [('EAU & GAZ', .034), ('À TOUS LES ÉTAGES', .024)], .32, .17)
small_enamel('concierge', [('CONCIERGE', .03)], .24, .08, '#ecebe2', '#20242c')
# ---- gilding on windows, awning letters (alpha)
def window(name, t, wm, hm, h, k, arc=None, y=None, sub=None, ppm=440):
    def f(n):
        s = Sign(n, wm, hm, ppm, None, .3); m = s.text(t, wm / 2, y or hm * .5 + h / 2, h, k, track=.1, maxw=wm * .94 if not arc else None, arc=arc)
        s.shade(m, h * .07, '#1c0d08', '#120805'); s.outline(m, .0018, '#1a0f08'); s.gold(m, bevel=.12, prism=True, worn=.35)
        if sub: q = s.text(sub[0], wm / 2, sub[1], sub[2], sub[3], maxw=wm * .9); s.outline(q, .0012, '#1a0f08'); s.gold(q, bevel=0, prism=False)
        s.wear_alpha(.1); return s
    reg(name, 'window', f)
window('window_cafe', 'CAFÉ', 1.1, .5, .16, 'didot', arc=1.1, y=.27, sub=('Vauclin', .43, .075, 'script'))
window('window_billard', 'BILLARDS', 1.0, .2, .11, 'didot')
window('window_dejeuners', 'Déjeuners & Dîners', 1.1, .22, .09, 'script2', ppm=500)
window('window_bieres', 'BIÈRES — LIQUEURS', 1.3, .17, .08, 'didot')
window('window_vins', 'VINS FINS', 1.0, .2, .11, 'fat')
window('window_patisserie', 'Pâtisserie', .9, .24, .11, 'script2', ppm=500)
def awning(name, t, wm, ink, k='clar', h=.12):
    def f(n): s = Sign(n, wm, .2, 380, None, .9); m = s.text(t, wm / 2, .16, h, k, track=.14, maxw=wm * .97); s.flat(m, ink, brush=.12); s.wear_alpha(.16, .1); return s
    reg(name, 'awning', f)
awning('awning_cafe_1', 'CAFÉ VAUCLIN', 1.9, '#5a1512'); awning('awning_cafe_2', 'CAFÉ DU PONT-LEVIS', 2.6, '#1f3a2c'); awning('awning_bieres', 'BIÈRES — VINS — LIQUEURS', 3.0, '#5a1512'); awning('awning_glaces', 'GLACES & SORBETS', 2.3, '#5a1512'); awning('awning_boulangerie', 'BOULANGERIE', 1.8, '#3a2212')
# ---- table things
def soucoupe(p):
    def f(n): s = Sign(n, .034, .018, 3600, None, .15); m = s.text(p, .017, .0135, .009, 'didot', track=.06, maxw=.031); s.flat(m, '#1f3466', brush=.05); return s
    return f
for p in ('25', '30', '40', '50', '60', '75'): reg('price_' + p, 'china', soucoupe(p + ' c.' if p != '75' else '75 c.'))
def paper(n, wm, hm, ppm, base='#e4dac2'):
    s = Sign(n, wm, hm, ppm, base, .85); g = noise(s.H, s.W, .003 * s.k + 2, s.seed, 2); b = noise(s.H, s.W, .06 * s.k, s.seed + 1, 4); s.c *= (1 + .025 * (g - .5) + .07 * (b - .5))[..., None]; return s
def menu(n):
    s = paper(n, .15, .235, 2400, '#e8dec4'); ink = '#2a1d16'; red = '#7c1f16'; s.frame(.007, .0007, red, notch=.008, gap=.0022)
    s.flat(s.text('CAFÉ VAUCLIN', .075, .029, .0088, 'didot', track=.12, maxw=.115), red); s.flat(s.text('Consommations', .075, .044, .0066, 'script2'), ink); s.line(.050, .045, .105, .0006, red)
    I = [('Café, la tasse', '0.30'), ('Café au lait', '0.50'), ('Chocolat', '0.60'), ('Thé', '0.75'), ('Bock', '0.30'), ('Demi de bière', '0.50'), ('Vin rouge, le verre', '0.25'), ('Vin blanc, le verre', '0.30'), ('Absinthe', '0.40'), ('Vermouth', '0.40'), ('Amer', '0.40'), ('Cognac, fine', '0.60'), ('Cassis', '0.35'), ('Sirops, groseille, orgeat', '0.40'), ('Citron pressé', '0.50'), ('Limonade', '0.30'), ('Glace, vanille ou fraise', '0.75')]
    for i, (a, b) in enumerate(I):
        y = .062 + i * .0088; m = s.text(a, .018, y, .0036, 'reg', anchor='l'); s.flat(m, ink); q = s.text(b, .132, y, .0036, 'reg', anchor='r'); s.flat(q, ink); x0 = np.where(m.max(0) > .3)[0][-1] / s.k + .003
        k = int((.119 - x0) / .0022)
        for j in range(k): s.a[int(y * s.k) - 1, int((x0 + j * .0022) * s.k)] = 1; s.c[int(y * s.k) - 3:int(y * s.k), int((x0 + j * .0022) * s.k):int((x0 + j * .0022) * s.k) + 3] = col(ink)
    s.flat(s.text('Le pourboire est laissé à l’appréciation des clients', .075, .2205, .0026, 'ital'), ink)
    Y, X = np.mgrid[0:s.H, 0:s.W].astype('f'); d = np.hypot(X / s.k - .108, Y / s.k - .178); s.put(np.clip(1 - np.abs(d - .0165) / .0011, 0, 1) * .22 * noise(s.H, s.W, .01 * s.k, 3, 3), '#5a3a22'); return s
reg('menu_card', 'paper', menu)
NEWS = ("Moscou, 26 mai. — Les cloches du Kremlin ont sonné dès l’aube. Leurs Majestés l’Empereur et l’Impératrice se rendent aujourd’hui à la cathédrale de l’Assomption, où la cérémonie du couronnement doit durer plusieurs heures. La foule couvre les places depuis la nuit. ",
 "Le temps est beau sur Paris, avec quelques nuages dans l’après-midi. Le baromètre se maintient. On annonce pour demain une chaleur modérée et des vents faibles du nord-est. ",
 "Hier soir, vers dix heures, un cheval d’omnibus s’est abattu devant la gare de Vincennes. La circulation a été interrompue pendant vingt minutes. Le cocher en est quitte pour la peur, et la bête a pu regagner son dépôt. ",
 "Les ouvriers ébénistes du faubourg se réuniront samedi à la salle du quartier pour entendre le rapport de leur commission. L’ordre du jour porte sur la durée de la journée et sur le prix des façons. ",
 "Le concours de pêche du canal a réuni dimanche quatre-vingts lignes. Le premier prix, une montre d’argent, est allé à un ferblantier de la rue de Lappe pour une carpe de six livres. ",
 "Les vélocipédistes sont de nouveau priés de tenir leur droite et de faire usage de la trompe aux carrefours. Trois procès-verbaux ont été dressés hier boulevard Henri IV. ")
def journal(n):
    s = paper(n, .46, .62, 1500, '#ddd3bd'); ink = '#262220'; s.flat(s.text('LE RÉVERBÈRE', .23, .062, .036, 'didot', track=.06, maxw=.40), ink); s.flat(s.text('JOURNAL DU SOIR, POLITIQUE & LITTÉRAIRE', .23, .077, .0062, 'reg', track=.12), ink)
    for y, w in ((.084, .0012), (.0865, .0005), (.0985, .0005)): s.line(y, .02, .44, w, ink)
    s.flat(s.text('Cinquième année. — N° 1,482', .022, .0952, .0046, 'reg', anchor='l'), ink); s.flat(s.text('MARDI 26 MAI 1896', .23, .0952, .0052, 'didot'), ink); s.flat(s.text('5 centimes le numéro', .438, .0952, .0046, 'reg', anchor='r'), ink)
    im = Image.new('L', (s.W, s.H)); d = ImageDraw.Draw(im); px = .0062 * s.k; ft = font('reg', px); C = 5; cw = .42 / C; i = 0; heads = {0: ['LE COURONNEMENT', 'À MOSCOU'], 1: ['LA JOURNÉE'], 2: ['UN ACCIDENT', 'PLACE DE LA BASTILLE'], 3: ['CHEZ LES ÉBÉNISTES'], 4: ['CHRONIQUE VÉLOCIPÉDIQUE']}; order = [0, 1, 2, 3, 5]
    for c in range(C):
        x = (.02 + c * cw + .003) * s.k; w = (cw - .006) * s.k; y = .108 * s.k
        def head(L, y):
            for h in L: q = font('didot', px * 1.25); L_ = q.getlength(h); q = font('didot', px * 1.25 * min(1, w / L_)); d.text((x + w / 2, y), h, font=q, fill=255, anchor='mt'); y += px * 1.5
            d.line((x + w * .35, y + 3, x + w * .65, y + 3), fill=255, width=2); return y + px * .9
        y = head(heads[c], y); k = order[c]; words = NEWS[k].split(); line = ''; first = True; wi = 0; end = (.60 if c not in (3,) else .44) * s.k
        while y < end:
            if wi >= len(words):
                if line: d.text((x, y), line, font=ft, fill=255); y += px * 1.08; line = ''
                k = (k + 1) % 6; words = NEWS[k].split(); wi = 0; y += px * .5; first = True
                if y > end - px * 4: break
            ind = px if first else 0; W_ = words[wi]; t = (line + ' ' + W_).strip()
            if ft.getlength(t) + ind > w:   # justify
                parts = line.split(' '); tot = sum(ft.getlength(p) for p in parts); gap = (w - ind - tot) / max(1, len(parts) - 1); xx = x + ind
                for p in parts: d.text((xx, y), p, font=ft, fill=255); xx += ft.getlength(p) + gap
                y += px * 1.08; line = ''; first = False
            else: line = t; wi += 1
        if c: d.line(((.02 + c * cw) * s.k, .104 * s.k, (.02 + c * cw) * s.k, .603 * s.k), fill=200, width=2)
    s.flat(np.asarray(im, 'f') / 255, ink, brush=.2)
    x = (.02 + 3 * cw + .004); X0 = int(x * s.k); X1 = int((x + 1 * cw - .008) * s.k); m = np.zeros((s.H, s.W), 'f'); a, b = int(.452 * s.k), int(.598 * s.k); m[a:b, X0:X1] = 1; m[a+4:b-4, X0+4:X1-4] = 0; s.flat(m, ink); cx = x + cw / 2 - .004
    for t, y, h, kk in (('SAMEDI', .474, .0085, 'didot'), ('GRAND BAL', .492, .0105, 'fat'), ('DE QUARTIER', .508, .008, 'didot'), ('Orchestre de', .526, .0052, 'ital'), ('12 MUSICIENS', .540, .007, 'didot'), ('Entrée : 50 c.', .560, .006, 'ital'), ('LES DAMES GRATIS', .580, .0052, 'didot')): s.flat(s.text(t, cx, y, h, kk, maxw=cw - .016), ink)
    f = np.exp(-(np.abs(np.linspace(0, 1, s.H) - .5) * s.H / s.k / .0016) ** 2)[:, None] * .16; s.c *= (1 - f)[..., None]; return s
reg('newspaper', 'paper', journal)
def slate(n):
    s = Sign(n, .5, .7, 900, '#23262a', .8); s.c *= (1 + .5 * (noise(s.H, s.W, .12 * s.k, 4, 5, 2, 1)[..., None] - .45)); ink = '#e6e3d8'; m = np.zeros((s.H, s.W), 'f')
    for t, y, h, k in (('Plat du jour', .10, .038, 'script2'),): m = np.maximum(m, s.text(t, .25, y, h, k, maxw=.42))
    for i, (a, b) in enumerate((('Potage', '0.20'), ('Bœuf gros sel', '0.60'), ('Navarin', '0.75'), ('Petits pois', '0.30'), ('Brie', '0.25'), ('Fraises', '0.40'), ('Vin, la chopine', '0.40'))): y = .19 + i * .066; m = np.maximum(m, s.text(a, .045, y, .022, 'script2', anchor='l', maxw=.3)); m = np.maximum(m, s.text(b, .455, y, .022, 'ital', anchor='r'))
    m = nd.gaussian_filter(nd.grey_dilation(m, size=(3, 3)), .7); g = noise(s.H, s.W, 3.2, 8, 2); s.put(np.clip(m * 1.15, 0, 1) * np.clip(.35 + 1.5 * (g - .18), 0, 1) * .92, ink); 
    for x0, x1, y in ((.10, .40, .125),): s.put(np.clip(1 - np.abs(np.mgrid[0:s.H, 0:s.W][0] / s.k - y - .002 * np.sin(np.arange(s.W) / s.k * 30)) / .0018, 0, 1) * ((np.arange(s.W) > x0 * s.k) & (np.arange(s.W) < x1 * s.k)) * g * 1.3, ink)
    fr = '#4b3018'; Y, X = np.mgrid[0:s.H, 0:s.W].astype('f'); d = np.minimum(np.minimum(X, s.W - X), np.minimum(Y, s.H - Y)) / s.k; w = np.clip((.024 - d) * s.k, 0, 1); s.put(w, col(fr) * (1 + .35 * (noise(s.H, s.W, 8, 5, 3, 20, 1)[..., None] - .5)), .6); s.put(np.clip(1 - np.abs(d - .025) / .003, 0, 1) * .6, '#0d0a08'); return s
reg('slate', 'slate', slate)
# ---- kiosk and Morris column
def header(name, t, wm, hm, h, base, ink, k='didot', ppm=420):
    def f(n): s = Sign(n, wm, hm, ppm, base, .4); m = s.text(t, wm / 2, hm / 2 + h / 2, h, k, track=.2, maxw=wm * .86); s.gold(m, bevel=.3) if ink == 'gold' else s.flat(m, ink); s.frame(.012, .004, ink); return s.weather(dust=.25, fade=.1, craze=.15, chips=.12)
    reg(name, 'header', f)
header('kiosk_journaux', 'JOURNAUX', 1.2, .2, .1, '#1d3327', 'gold'); header('kiosk_etrangers', 'JOURNAUX ÉTRANGERS', 1.2, .2, .07, '#1d3327', 'gold'); header('kiosk_reverbere', 'LE RÉVERBÈRE', 1.2, .2, .1, '#1d3327', 'gold', 'fat'); header('morris_spectacles', 'SPECTACLES', 1.2, .18, .09, '#1d3327', 'gold'); header('bureau_omnibus', 'BUREAU DES OMNIBUS', 2.4, .3, .13, '#1f3a2c', '#efe6c8', 'clar')
