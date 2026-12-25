# Posters: crop shares (l, t, r, b), height m, year, artist, title, whitening, [rotation]
P = {
 'steinlen_lait': ((0.055, 0.04, 0.045, 0.028), 1.36, 1894, 'Théophile-Alexandre Steinlen', 'Lait pur stérilisé de la Vingeanne', 0.75),
 'steinlen_chat_noir': ((0.01, 0.01, 0.01, 0.015), 1.39, 1896, 'Théophile-Alexandre Steinlen', 'Tournée du Chat Noir de Rodolphe Salis', 1),
 'steinlen_bodiniere': ((0.035, 0.035, 0.03, 0.03), 0.6, 1894, 'Théophile-Alexandre Steinlen', 'À la Bodinière, exposition T.-A. Steinlen', 0.75),
 'lautrec_divan': ((0.06, 0.035, 0.06, 0.035), 0.8, 1893, 'Henri de Toulouse-Lautrec', 'Divan Japonais', 0.75),
 'lautrec_jane_avril': ((0.045, 0.065, 0.04, 0.055), 1.24, 1893, 'Henri de Toulouse-Lautrec', 'Jane Avril, Jardin de Paris', 0.75),
 'lautrec_mirliton': ((0.03, 0.015, 0.025, 0.025), 0.8, 1893, 'Henri de Toulouse-Lautrec', 'Bruant au Mirliton', 0.5),
 'lautrec_revue_blanche': ((0.01, 0.01, 0.01, 0.01), 1.25, 1895, 'Henri de Toulouse-Lautrec', 'La Revue blanche', 0.8),
 'cheret_palais_glace': ((0.003, 0.0, 0.003, 0.003), 1.24, 1893, 'Jules Chéret', 'Palais de Glace, Champs-Élysées', 1),
 'cheret_lidia': ((0.02, 0.004, 0.05, 0.02), 1.24, 1895, 'Jules Chéret', 'Alcazar d’Été, Lidia', 0.75),
 'cheret_aureole': ((0.035, 0.022, 0.06, 0.03), 1.24, 1893, 'Jules Chéret', 'L’Auréole du Midi', 0.75),
 'cheret_geraudel': ((0.035, 0.04, 0.02, 0.025), 1.24, 1893, 'Jules Chéret', 'Pastilles Géraudel', 0.75),
 'cheret_jeannette': ((0.055, 0.03, 0.05, 0.025), 1.24, 1893, 'Jules Chéret', 'Savon de Jeannette', 0.75),
 'cheret_radical': ((0.03, 0.01, 0.035, 0.035), 1.24, 1894, 'Jules Chéret', 'Le Radical, Madame Sans-Gêne', 0.75),
 'defeure_cent': ((0.055, 0.03, 0.08, 0.02), 0.62, 1894, 'Georges de Feure', 'Salon des Cent, 5e exposition', 0.7),
 'meunier_bullier': ((0.035, 0.02, 0.037, 0.018), 1.24, 1894, 'Georges Meunier', 'Bullier', 0.75),
 'meunier_royan': ((0.025, 0.02, 0.1, 0.025), 1.24, 1895, 'Georges Meunier', 'Chemins de fer de l’État, Paris-Royan', 0.75),
 'gray_salon_cycle': ((0.065, 0.015, 0.045, 0.04), 1.24, 1894, 'Henri Gray', 'Salon du cycle', 0.4),
 'baylac_hallot': ((0.036, 0.025, 0.022, 0.03), 1.24, 1894, 'Lucien Baylac', 'Cycles gros tubes Hallot', 0.75),
 'fraipont_ouest': ((0.035, 0.025, 0.03, 0.03), 1.05, 1895, 'Gustave Fraipont', 'Chemins de fer de l’Ouest et de Brighton', 0.75),
 'tauzin_bretagne': ((0.045, 0.07, 0.04, 0.085), 1.05, 1895, 'Louis Tauzin', 'Chemin de fer d’Orléans, plages de Bretagne', 0.75),
 'galice_fleurs': ((0.04, 0.025, 0.025, 0.02), 1.24, 1895, 'Louis Galice', 'Bois de Boulogne, Fête des fleurs', 0.75),
 'concert_epoque': ((0.005, 0.005, 0.005, 0.01), 1.27, 1893, 'Unknown (Paris Musées)', 'Grand Concert de l’Époque, 10 boulevard Beaumarchais', 0.5),
}
SC = dict(notice_theatre=1.1, notice_logement=.9, notice_defense=.8, notice_bal=.85, notice_concert=.9, notice_vente=.9, notice_course=.85)      # resolution of the notices against the pictures
def notice(rows, wm, hm, base, ink='#1c1916', ppm=640, frame=False):
    """typographic bill: rows of (text, cap height m, font, colour or None)"""
    def f(n):
        s = paper(n, wm, hm, ppm, base); H = sum(r[1] for r in rows); g = (hm - H - .10 * hm) / (len(rows)); y = .05 * hm + g / 2
        for t, h, k, *c in rows:
            y += h; m = s.text(t, wm / 2, y, h, k, track=.05, maxw=wm * .88); y += g; w = noise(s.H, s.W, 3.5, s.seed + 3, 2); s.put(m * np.clip(.88 + .4 * (w - .35), 0, 1), (c or [ink])[0])
        if frame: s.frame(.018, .004, ink, gap=.009)
        return s
    return f
NOTICES = {
 'notice_defense': notice([('DÉFENSE', .05, 'grot'), ('D’AFFICHER', .05, 'grot'), ('LOI DU 29 JUILLET 1881', .022, 'cond')], .5, .26, '#e6dfcc'),
 'notice_theatre': notice([('THÉÂTRE DU MARCHÉ-NEUF', .034, 'didot'), ('Direction : M. PRADELIN', .015, 'ital'), ('MARDI 26 MAI 1896', .024, 'grot'), ('à 8 heures ½ précises', .015, 'ital'), ('LA FILLE', .062, 'fat'), ('DU PASSEUR', .062, 'fat'), ('Drame en cinq actes & neuf tableaux', .017, 'reg'), ('Le Passeur . . . . . MM. DELFOSSE', .013, 'reg'), ('Jean Corbrion . . . . . BERTHONNET', .013, 'reg'), ('Madeleine . . . . . Mmes LACHAUSSOIS', .013, 'reg'), ('La mère Hurtrel . . . . . SAVIGNARD', .013, 'reg'), ('On commencera par', .012, 'ital'), ('LE PARAPLUIE DE MON ONCLE', .024, 'slab'), ('Comédie en un acte', .013, 'ital'), ('Loges, 4 fr. — Orchestre, 2 fr. 50 — Galeries, 1 fr. — Amphithéâtre, 0 fr. 50', .011, 'reg')], .6, .86, '#d9c65a'),
 'notice_vente': notice([('ÉTUDE DE M^e TESSANDIER, COMMISSAIRE-PRISEUR', .014, 'didot'), ('VENTE', .085, 'slab'), ('AUX ENCHÈRES PUBLIQUES', .026, 'grot'), ('D’UN BON', .018, 'didot'), ('MOBILIER', .062, 'fat'), ('Armoires, Commodes, Literie, Glaces, Pendules', .015, 'reg'), ('Batterie de cuisine, Linge, Vins en bouteilles', .015, 'reg'), ('LE JEUDI 28 MAI 1896, À 2 HEURES', .024, 'grot'), ('Exposition le matin, de 9 heures à 11 heures', .014, 'ital'), ('AU COMPTANT', .02, 'didot')], .6, .8, '#e2875c'),
 'notice_bal': notice([('SAMEDI 30 MAI 1896', .026, 'grot', '#8c1d17'), ('GRAND', .06, 'fat', '#1d2f55'), ('BAL', .14, 'ult', '#8c1d17'), ('DU QUARTIER', .042, 'slab', '#1d2f55'), ('SALLE DE LA CLOCHE BLEUE', .024, 'didot', '#1d2f55'), ('Orchestre de 12 musiciens', .02, 'ital', '#1d2f55'), ('VALSES — POLKAS — QUADRILLES', .018, 'cond', '#1d2f55'), ('Entrée : 50 centimes', .022, 'didot', '#8c1d17')], .62, .82, '#e6d7a0'),
 'notice_logement': notice([('À LOUER', .06, 'slab'), ('POUR LE TERME DE JUILLET', .02, 'grot'), ('Appartement de trois pièces', .02, 'ital'), ('EAU & GAZ', .022, 'didot'), ('S’adresser au concierge', .017, 'ital')], .42, .32, '#e9c8c0'),
 'notice_concert': notice([('CONCERT DES TOURELLES', .034, 'fat'), ('TOUS LES SOIRS', .028, 'grot'), ('ROMANCES — CHANSONNETTES', .02, 'didot'), ('BOISSONNADE', .05, 'slab'), ('le joyeux ferblantier', .018, 'ital'), ('LES SŒURS MÉRIGON', .034, 'lat'), ('duettistes', .015, 'ital'), ('M^l^l^e PÉROLINE', .032, 'wide'), ('dans son répertoire', .015, 'ital'), ('ENTRÉE LIBRE', .036, 'grot')], .6, .84, '#9fc0b4'),
 'notice_course': notice([('VÉLODROME DE LA PORTE-NEUVE', .026, 'didot', '#23335c'), ('DIMANCHE 31 MAI', .036, 'grot', '#9c2a1c'), ('GRANDES COURSES', .05, 'fat', '#23335c'), ('DE BICYCLETTES', .042, 'fat', '#23335c'), ('Vitesse — Tandems — 50 kilomètres', .018, 'ital', '#23335c'), ('MUSIQUE', .024, 'slab', '#9c2a1c'), ('Pelouse, 1 fr. — Tribunes, 3 fr.', .017, 'reg', '#23335c')], .62, .72, '#c9d6d2'),
}
