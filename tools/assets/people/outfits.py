"""The cast. Each entry: body and face targets, skin cell, hair, clothes. Add an outfit by adding a function."""
import numpy as np
import zlib
import mh, sculpt, person, hair, garments as g, wear, wardrobe as wd
from mh import both


def face(**k):
    """short names for face targets; l-* goes to both sides"""
    out = {'expression/units/caucasian/mouth-compression': .6}; r = np.random.default_rng(zlib.crc32(repr(sorted(k.items())).encode()))
    rest = dict(eyes__l_eye_height2_decr=.38, eyes__l_eye_height1_decr=.25, eyes__l_eye_height3_decr=.25, eyes__l_eye_eyefold_down=.45, eyes__l_eye_scale_decr=.18, eyes__l_eye_push1_in=.3, mouth__mouth_scale_vert_decr=.3, mouth__mouth_laugh_lines_in=.45, mouth__mouth_lowerlip_volume_decr=.3, mouth__mouth_upperlip_volume_decr=.25, mouth__mouth_angles_up=.12, cheek__l_cheek_bones_incr=.25, eyebrows__eyebrows_trans_forward=.35)
    for a, n in (('brown', 2), ('cheek', 2), ('eye', 8), ('jaw', 3), ('nose', 4), ('temple', 2), ('top', 2)):      # nobody is the same on both sides
        out[f'asym/asym-{a}-{r.integers(1, n + 1)}-{r.choice(["l", "r"])}'] = float(r.uniform(.25, .6))
    for n, v in {**rest, **k}.items():
        d, t = n.split('__'); t = t.replace('_', '-')
        for a, b in both(f'{d}/{t}', v).items(): out[a] = b
    return out


BLACK = (.016, .016, .018); DARKHAIR = (.06, .036, .022)


def waiter():
    T = {**mh.macro(1, 36, .32, .48), **face(nose__nose_hump_incr=.35, nose__nose_scale_vert_incr=.3, chin__chin_prominent_incr=.3, head__head_oval=.5, arms__l_upperarm_shoulder_muscle_decr=.6, cheek__l_cheek_bones_incr=.35, eyes__l_eye_bag_incr=.3, mouth__mouth_scale_horiz_incr=.2, ears__l_ear_wing_incr=.3)}
    X = mh.body(T); w = wear.Wearer(X, 11); X = sculpt.head(X, 0.35, True, 1896, 0.2); f = person.flesh(X, 0, 1.49)
    wear.boots(w); wear.trousers(w, BLACK); wear.shirt(w); wear.cuffs(w, (.52, .51, .48)); wear.vest(w, BLACK, chain=True, bottom=w.y['waist'] - .022, points=0.); wear.stand_collar(w, wings=.02); wear.bow_tie(w)
    for i, m in enumerate(w.out):                                             # the trouser top bulges through the tight apron: cut it away where that covers it
        t = g.TAGS[int(round(m.C[0, 4] * 255))]
        if t == 'trousers': a = np.abs(m.V[:, 0]) < .15; lo = m.V[:, 1] < 1.052; w.out[i] = m.sub(~(a & lo & (m.V[:, 1] > .72) & (m.V[:, 2] < -.02))[m.F].all(1))
    wear.long_apron(w)
    F = hair.Face(X); u = hair.Fur(DARKHAIR, w.rng, vary=.22); hair.brows(u, F); hair.lashes(u, X, F); hair.moustache(u, F, 'handlebar'); hair.cropped(u, F, part=.03, burns=20); hair.roots(f, X, DARKHAIR, burns=20, stub=.22)
    return dict(X=X, skin=f, eyes=person.eyes(X, 0), hair=u.mesh(), wear=w, looks=LOOKS['waiter'], scale=.985, height=1.72, clips=['walk_man', 'waiter_walk_tray', 'waiter_serve', 'idle_a', 'talk'])


def covered(m, y, back=0., low=.014):
    """drop what a hat hides: faces wholly above the band. back: how much lower the band sits behind (metres per metre of depth)"""
    v = m.V[:, 1] > y + low - back * m.V[:, 2]; return m.sub(~v[m.F].all(1))


def tucked(m, frame, low):
    """the same, along the tilted band of the hat"""
    R, c = frame; v = ((m.V - c) @ R)[:, 1] > low; return m.sub(~v[m.F].all(1))


def dyes(L, base):
    """base: mean vertex colour of each part. A look may name a pattern for a part: check or stripe, drawn by src/render/people.ts on the near level"""
    D = []
    for n, d in [('as made', L.get('first', {}))] + L['dyes']:
        q = {}; d = dict(d); pat = d.pop('pattern', None)
        d = {**d, **({'gigot': d['coat']} if 'coat' in d else {})}
        for part, c in d.items():
            if part not in ('skin', 'hair'): c = np.array(c); k = np.clip((c.mean() - .10) / .14, 0, 1); c = (c * (.66 + .34 * k) + c.mean() * .34 * (1 - k)) * (.84 + .08 * k) + .009 * (1 - k)          # old dyes in daylight are duller than one thinks
            for t in (['hair', 'brow', 'moustache', 'beard'] if part == 'hair' else [part]):
                i = g.TAGS.index(t)
                if i in base: q[str(i)] = [round(float(min(24, x)), 3) for x in (np.array(c) if part == 'skin' else np.array(c) / (.6 if part == 'hair' else .8) / np.maximum(base[i], 1e-3) * (.8 if part == 'hair' else .9))]
        D.append(dict(name=n, **(dict(tint=q) if q else {}), **(dict(pattern={str(g.TAGS.index(t)): v for t, v in {**pat, **({'gigot': pat['coat']} if 'coat' in pat else {})}.items()}) if pat else {})))
    return D


def looks(p, ms):
    """extras for dress() in src/render/people.ts. dyes: multipliers of COLOR_0 for each part; variants: parts to hide and the spare hat to put on"""
    L = p.get('looks');
    if not L: return {}
    base = {}
    for m in ms + [p['hair']]:
        for t in np.unique(np.round(m.C[:, 4] * 255).astype(int)): base.setdefault(int(t), []).append(m.C[np.round(m.C[:, 4] * 255) == t][:, :3])
    base = {t: np.concatenate(v).mean(0) for t, v in base.items()}; D = dyes(L, base)
    names = [n for n, _ in p.get('spare', [])]; V = [dict(name='as made')]
    for n, hide, hat in L.get('variants', []): V.append(dict(name=n, hide=[g.TAGS.index(t) for t in hide], **(dict(spare=names.index(hat)) if hat else {})))
    return dict(dyes=D, variants=V, base={str(t): [round(float(x), 5) for x in v] for t, v in base.items()})


def finish(X, w, f, u, eyes, hat=None, spare=(), **k):
    """hat: arguments for wardrobe.hat, put on last so that it fits over the hair"""
    F = k.pop('face'); m = u.mesh()
    alt = []
    if hat:
        y = wd.hat(w, F, **hat); m, f = (tucked(q, w.hat_frame, .006 if hat['kind'] == 'lady' else .012) for q in (m, f))
        for n, h in spare: o = len(w.out); wd.hat(w, F, **{**h, 'y': y}); alt.append((n, w.out[o:])); del w.out[o:]
    return dict(X=X, skin=f, eyes=person.eyes(X, eyes), hair=m, wear=w, spare=alt, **k)


WHITE = (.54, .53, .505)


# colours of cloth are inferred: dark wools and black dominate every street photograph in reference/
FAIR, RED, DARK, GREY, BLACKH = (.27, .165, .080), (.125, .060, .032), (.050, .030, .019), (.27, .25, .215), (.022, .017, .015); PALE, RUDDY, TAN = (1.06, 1.08, 1.09), (1.02, .93, .91), (.90, .85, .82)
K = (.044, .041, .039); WHOLE = ['hat', 'ribbon', 'flowers', 'button']
def suit(c, tr=None, vest=None, **k): return dict(coat=c, trousers=tr or c, vest=vest or c, **k)
def gown(c, **k): return dict(bodice=c, gigot=c, skirt=c, braid=c, **k)
LOOKS = dict(
    waiter=dict(dyes=[('fair', dict(hair=FAIR, skin=PALE)), ('grey', dict(hair=GREY, skin=RUDDY)), ('black hair', dict(hair=BLACKH, skin=TAN))], variants=[]),
    bourgeoise=dict(first=dict(bodice=(.034, .030, .032), gigot=(.034, .030, .032)), dyes=[('bottle green', gown((.026, .046, .034), ribbon=(.05, .09, .06), hair=DARK)), ('plum', gown((.060, .024, .040), ribbon=(.09, .03, .05), hair=BLACKH, skin=PALE)), ('dark brown', gown((.068, .043, .027), ribbon=(.10, .06, .03), hair=RED, skin=PALE)), ('black skirt, grey bodice', dict(bodice=(.20, .19, .18), gigot=(.20, .19, .18), skirt=K, ribbon=K, hair=GREY, skin=RUDDY)), ('navy', gown((.030, .032, .043), hair=FAIR)),
        ('white blouse, black skirt', dict(bodice=(.52, .49, .41), gigot=(.52, .49, .41), skirt=K, braid=K, hair=DARK, skin=PALE)), ('rust', gown((.140, .062, .038), hair=BLACKH)), ('cream blouse, brown skirt', dict(bodice=(.46, .40, .30), gigot=(.46, .40, .30), skirt=(.085, .055, .034), braid=(.085, .055, .034), hair=RED, skin=PALE)),
        ('striped blouse, grey skirt', dict(bodice=(.49, .47, .41), gigot=(.49, .47, .41), skirt=(.105, .100, .096), braid=K, hair=FAIR, pattern=dict(bodice='stripe', gigot='stripe')))], variants=[('boater', WHOLE, 'boater'), ('large black hat', WHOLE, 'black')]),
    gentleman=dict(dyes=[('charcoal', suit((.050, .049, .050), (.060, .058, .058), K, hair=DARK, skin=PALE)), ('dark brown', suit((.058, .042, .031), (.075, .066, .058), hair=(.10, .055, .030), skin=RUDDY)), ('black, striped grey trousers', suit(K, (.13, .127, .125), (.16, .15, .135), hair=GREY)), ('blue black', suit((.026, .027, .034), K, K, hair=BLACKH, skin=TAN))], variants=[('soft hat', WHOLE, 'felt'), ('bowler again', [], None), ('soft hat again', WHOLE, 'felt'), ('bowler again', [], None), ('top hat', WHOLE, 'top')]),
    workman=dict(first=dict(coat=(.135, .138, .148), collar=(.135, .138, .148)), dyes=[('washed-out blouse', dict(coat=(.25, .25, .245), collar=(.25, .25, .245), trousers=(.095, .096, .105), hair=FAIR, skin=RUDDY)), ('indigo', dict(coat=(.048, .051, .064), collar=(.048, .051, .064), trousers=(.05, .046, .042), hair=GREY)), ('brown jacket', dict(coat=(.085, .062, .044), collar=(.085, .062, .044), trousers=(.055, .052, .05), hair=DARK, skin=TAN)), ('unbleached linen', dict(coat=(.30, .27, .22), collar=(.30, .27, .22), trousers=(.075, .052, .036), hair=RED, skin=PALE)),
        ('buff canvas', dict(coat=(.34, .27, .165), collar=(.34, .27, .165), trousers=(.10, .085, .07), hair=BLACKH)), ('black jacket, brown corduroy', dict(coat=K, collar=K, trousers=(.15, .105, .062), hair=GREY, skin=TAN)), ("house painter's white", dict(coat=(.50, .47, .385), collar=(.50, .47, .385), trousers=(.43, .40, .32), hair=DARK)),
        ('rust jacket, checked trousers', dict(coat=(.150, .078, .046), collar=(.150, .078, .046), trousers=(.19, .17, .135), hair=FAIR, pattern=dict(trousers='check')))], variants=[('felt hat', WHOLE, 'felt'), ('beret', WHOLE, 'beret'), ('felt hat, no moustache', WHOLE + ['moustache'], 'felt')]),
    cabman=dict(dyes=[('drab', dict(coat=(.130, .108, .080), collar=(.130, .108, .080), hair=DARK, skin=RUDDY)), ('black', dict(coat=K, collar=K)), ('bottle green', dict(coat=(.030, .044, .034), collar=(.030, .044, .034), hair=(.12, .07, .04)))], variants=[('bowler', WHOLE, 'bowler')]),
    customer=dict(dyes=[('black', suit(K, collar=K, tie=(.05, .012, .014), hair=DARK, skin=TAN)), ('charcoal', suit((.052, .051, .053), collar=(.052, .051, .053), tie=K, hair=FAIR, skin=PALE)), ('blue serge', suit((.031, .034, .043), collar=(.031, .034, .043), tie=K, hair=BLACKH)), ('summer grey', suit((.21, .20, .185), collar=(.21, .20, .185), tie=(.04, .05, .08), hair=RED, skin=RUDDY)), ('black jacket, grey trousers', suit(K, (.10, .098, .096), collar=K, tie=(.10, .09, .07), hair=GREY, skin=RUDDY)),
        ('brown check', suit((.175, .135, .090), collar=(.175, .135, .090), tie=(.10, .02, .02), hair=DARK, pattern=dict(coat='check', trousers='check', vest='check', collar='check'))), ('buff jacket, dark trousers', suit((.32, .26, .165), (.060, .054, .048), collar=(.32, .26, .165), tie=K, hair=BLACKH, skin=TAN)), ('rust brown', suit((.140, .074, .044), collar=(.140, .074, .044), tie=(.03, .05, .035), hair=RED, skin=PALE)),
        ('black jacket, striped trousers', suit(K, (.19, .185, .175), (.36, .33, .27), collar=K, tie=(.16, .16, .15), hair=DARK, pattern=dict(trousers='stripe'))), ('pale grey check', suit((.27, .245, .195), collar=(.27, .245, .195), tie=(.05, .035, .06), hair=FAIR, skin=RUDDY, pattern=dict(coat='check', trousers='check', vest='check', collar='check')))],
        variants=[('cap', WHOLE, 'cap'), ('boater', WHOLE, 'boater'), ('bowler again', [], None), ('boater again', WHOLE, 'boater')]),
    laundress=dict(dyes=[('black skirt, blue print', dict(shirt=(.17, .20, .27), collar=(.17, .20, .27), cuffs=(.17, .20, .27), skirt=K, long_apron=(.34, .33, .30), belt=(.34, .33, .30), hair=BLACKH)), ('all dark, white apron', dict(shirt=(.045, .040, .043), collar=(.045, .040, .043), cuffs=(.045, .040, .043), skirt=(.040, .037, .040), long_apron=(.42, .41, .37), belt=(.42, .41, .37), hair=FAIR, skin=PALE)), ('grey, sacking apron', dict(shirt=(.22, .21, .20), collar=(.22, .21, .20), cuffs=(.22, .21, .20), skirt=(.07, .05, .04), long_apron=(.20, .165, .115), belt=(.20, .165, .115), hair=GREY, skin=RUDDY))]),
    grandmother=dict(dyes=[('black blouse', dict(shawl=K, skirt=K, hair=(.40, .385, .36))), ('grey blouse', dict(shawl=(.15, .145, .14), skirt=(.05, .043, .050), hair=(.17, .15, .13), skin=RUDDY)), ('green-brown', dict(shawl=(.065, .068, .045), skirt=(.055, .042, .032), hair=GREY, skin=PALE))]),
    schoolboy=dict(dyes=[('grey smock', dict(coat=(.15, .15, .155), hair=DARK, skin=TAN)), ('dark blue smock', dict(coat=(.030, .040, .070), hair=FAIR, skin=PALE)), ('brown', dict(coat=(.080, .058, .042), trousers=(.05, .04, .035), hair=RED, skin=PALE))], variants=[('cap', WHOLE, 'cap'), ('bareheaded is not possible: hair is cut under the hat', [], None)][:1]),
    policeman=dict(dyes=[('fair', dict(hair=FAIR, skin=RUDDY)), ('grey', dict(hair=GREY)), ('red', dict(hair=RED, skin=PALE))], variants=[]),
    lady=dict(first=dict(coat=(.056, .050, .047)), dyes=[('dark green', dict(coat=(.026, .044, .034), skirt=(.026, .044, .034), hair=RED, skin=PALE)), ('brown', dict(coat=(.070, .045, .030), skirt=(.070, .045, .030), hair=FAIR)), ('grey jacket, black skirt', dict(coat=(.13, .125, .12), skirt=K, hair=GREY, skin=RUDDY)), ('navy', dict(coat=(.031, .034, .045), skirt=(.031, .034, .045), hair=BLACKH)),
        ('cream jacket, black skirt', dict(coat=(.46, .42, .34), skirt=K, hair=DARK, skin=PALE)), ('rust', dict(coat=(.135, .062, .038), skirt=(.135, .062, .038), hair=BLACKH)), ('buff', dict(coat=(.31, .25, .165), skirt=(.20, .162, .108), hair=RED, skin=PALE)), ('grey check', dict(coat=(.19, .182, .168), skirt=(.19, .182, .168), hair=FAIR, pattern=dict(coat='check', skirt='check'))), ('black', dict(coat=K, skirt=K, hair=GREY))], variants=[('straw hat', WHOLE, 'straw')]),
    marketwoman=dict(dyes=[('black blouse', dict(shawl=K, long_apron=(.33, .32, .29), hair=DARK)), ('grey', dict(shawl=(.14, .135, .13), shirt=K, cuffs=K, long_apron=(.19, .155, .11), hair=GREY, skin=RUDDY)), ('green-brown', dict(shawl=(.070, .072, .046), skirt=K, hair=RED, skin=PALE)),
        ('rust shawl, white apron', dict(shawl=(.165, .070, .040), long_apron=(.50, .47, .385), hair=BLACKH)), ('pale blouse, buff shawl', dict(shawl=(.29, .225, .140), shirt=(.47, .44, .36), cuffs=(.47, .44, .36), long_apron=(.115, .125, .155), hair=DARK, skin=TAN)), ('checked shawl, white apron', dict(shawl=(.24, .22, .185), long_apron=(.50, .47, .385), skirt=K, hair=FAIR, pattern=dict(shawl='check')))]),
    oldworkman=dict(dyes=[('washed out', dict(coat=(.21, .22, .235), collar=(.21, .22, .235), skin=RUDDY)), ('black', dict(coat=(.032, .031, .033), collar=(.032, .031, .033), hair=(.42, .41, .385))), ('unbleached', dict(coat=(.28, .25, .20), collar=(.28, .25, .20), hair=(.15, .12, .095), skin=TAN)), ('brown', dict(coat=(.105, .073, .048), collar=(.105, .073, .048), hair=GREY)), ('buff', dict(coat=(.32, .255, .16), collar=(.32, .255, .16), hair=(.42, .41, .385), skin=RUDDY)), ('rust', dict(coat=(.150, .078, .046), collar=(.150, .078, .046)))], variants=[('cap', WHOLE, 'cap')]),
    rider=dict(dyes=[('grey tweed', dict(coat=(.115, .112, .108), collar=(.115, .112, .108), vest=(.115, .112, .108), trousers=(.115, .112, .108), garter=(.115, .112, .108), belt=(.11, .107, .10), hat=(.115, .112, .108), hair=FAIR, skin=RUDDY)), ('dark brown', dict(coat=(.060, .042, .028), collar=(.060, .042, .028), vest=(.060, .042, .028), trousers=(.060, .042, .028), garter=(.060, .042, .028), belt=(.057, .040, .027), hat=(.060, .042, .028), hair=BLACKH, skin=TAN))], variants=[('boater', WHOLE, 'boater')]))


# more cloth for a full street, put after the first ones so that no look already in use changes. How many dyes there are must share no factor with the number of hats, or some pairs never come up
def _coat(c, **k): return dict(coat=c, collar=c, **k)
def _dress(c, **k): return dict(coat=c, skirt=c, **k)
def _print(c, apron, skirt=K, **k): return dict(shirt=c, collar=c, cuffs=c, skirt=skirt, long_apron=apron, belt=apron, **k)
MORE = dict(
    gentleman=[('iron grey', suit((.105, .103, .102), K, (.105, .103, .102), hair=FAIR, skin=RUDDY)), ('fawn overcoat', suit((.23, .185, .125), (.055, .052, .052), K, hair=DARK)), ('bottle green', suit((.030, .040, .032), (.085, .080, .072), K, hair=RED, skin=PALE)), ('black, buff waistcoat', suit(K, (.070, .067, .066), (.33, .28, .19), hair=BLACKH, skin=PALE)), ('mouse brown', suit((.135, .115, .092), hair=GREY, skin=TAN)), ('dark, checked trousers', suit((.046, .044, .048), (.17, .16, .145), K, hair=DARK, skin=RUDDY, pattern=dict(trousers='check')))],
    customer=[('olive', suit((.085, .080, .048), collar=(.085, .080, .048), tie=(.09, .03, .02), hair=GREY, skin=TAN)), ('chestnut jacket, grey trousers', suit((.105, .060, .036), (.125, .120, .114), collar=(.105, .060, .036), tie=K, hair=DARK, skin=PALE)), ('cream linen', suit((.42, .385, .30), collar=(.42, .385, .30), tie=(.04, .05, .08), hair=BLACKH, skin=TAN))],
    workman=[('slate blue', _coat((.110, .125, .155), trousers=(.060, .056, .052), hair=DARK, skin=RUDDY)), ('patched grey', _coat((.165, .155, .140), trousers=(.120, .092, .062), hair=GREY)), ('dark green jacket', _coat((.040, .050, .036), trousers=(.105, .100, .094), hair=RED, skin=PALE)), ('faded blouse, buff trousers', _coat((.205, .235, .285), trousers=(.27, .215, .135), hair=BLACKH, skin=TAN))],
    cabman=[('navy', _coat((.030, .034, .048), hair=GREY, skin=RUDDY)), ('fawn', _coat((.225, .175, .115), hair=RED, skin=PALE)), ('maroon', _coat((.075, .030, .028), hair=BLACKH, skin=TAN))],
    laundress=[('pink print', _print((.36, .225, .205), (.40, .39, .35), hair=DARK, skin=PALE)), ('white bodice, blue apron', _print((.46, .44, .385), (.130, .155, .215), (.060, .056, .058), hair=RED, skin=PALE)), ('brown', _print((.110, .075, .050), (.30, .27, .215), (.075, .052, .036), hair=FAIR)), ('lilac print, black apron', _print((.27, .225, .285), K, (.115, .108, .104), hair=BLACKH, skin=TAN)), ('green', _print((.070, .092, .066), (.43, .41, .36), (.050, .046, .044), hair=DARK, skin=RUDDY))],
    grandmother=[('plum shawl', dict(shawl=(.075, .035, .050), skirt=K, hair=GREY)), ('fawn shawl', dict(shawl=(.245, .200, .140), skirt=(.075, .056, .042), hair=(.40, .385, .36), skin=PALE)), ('checked shawl', dict(shawl=(.200, .185, .160), skirt=K, hair=(.17, .15, .13), pattern=dict(shawl='check'))), ('navy shawl, grey skirt', dict(shawl=(.032, .036, .052), skirt=(.120, .114, .110), hair=(.40, .385, .36), skin=RUDDY)), ('rust shawl', dict(shawl=(.140, .064, .040), skirt=(.045, .040, .040), hair=GREY, skin=TAN))],
    schoolboy=[('black smock', dict(coat=K, hair=RED, skin=PALE)), ('faded blue smock', dict(coat=(.170, .195, .245), hair=BLACKH, skin=TAN)), ('fawn', dict(coat=(.25, .205, .140), trousers=(.070, .056, .044), hair=DARK)), ('grey check', dict(coat=(.190, .180, .160), trousers=(.060, .056, .054), hair=FAIR, skin=RUDDY, pattern=dict(coat='check'))), ('bottle green', dict(coat=(.036, .050, .038), hair=DARK, skin=PALE))],
    bourgeoise=[('dove grey', gown((.215, .205, .200), ribbon=(.09, .08, .10), hair=DARK, skin=PALE)), ('violet', gown((.066, .050, .075), ribbon=(.08, .055, .09), hair=GREY, skin=PALE)), ('fawn', gown((.29, .235, .160), ribbon=(.08, .05, .03), hair=BLACKH)), ('pale blue blouse, navy skirt', dict(bodice=(.29, .34, .41), gigot=(.29, .34, .41), skirt=(.032, .036, .050), braid=(.032, .036, .050), hair=FAIR, skin=PALE)), ('wine blouse, black skirt', dict(bodice=(.125, .030, .036), gigot=(.125, .030, .036), skirt=K, braid=K, hair=DARK)), ('pink blouse, grey skirt', dict(bodice=(.42, .275, .245), gigot=(.42, .275, .245), skirt=(.150, .143, .138), braid=K, hair=RED, skin=PALE))],
    lady=[('violet', _dress((.060, .045, .068), hair=DARK, skin=PALE)), ('dove grey', _dress((.225, .215, .208), hair=BLACKH, skin=PALE)), ('wine', _dress((.105, .028, .034), hair=FAIR)), ('fawn jacket, brown skirt', dict(coat=(.255, .200, .130), skirt=(.075, .050, .034), hair=DARK, skin=RUDDY)), ('black jacket, grey skirt', dict(coat=K, skirt=(.155, .148, .142), hair=RED, skin=PALE)), ('slate blue', _dress((.092, .108, .140), hair=GREY, skin=RUDDY)), ('olive jacket, dark skirt', dict(coat=(.105, .100, .060), skirt=(.046, .043, .036), hair=BLACKH, skin=TAN))],
    marketwoman=[('blue shawl', dict(shawl=(.075, .092, .130), long_apron=(.40, .38, .33), hair=GREY, skin=RUDDY)), ('white shawl, blue apron', dict(shawl=(.42, .40, .35), skirt=K, long_apron=(.120, .145, .200), hair=RED, skin=PALE)), ('brown, black apron', dict(shawl=(.110, .076, .050), shirt=(.24, .20, .15), cuffs=(.24, .20, .15), long_apron=(.055, .051, .050), hair=BLACKH, skin=TAN)), ('plum shawl', dict(shawl=(.085, .036, .052), skirt=(.105, .098, .094), long_apron=(.36, .33, .27), hair=FAIR))],
    oldworkman=[('indigo', _coat((.046, .052, .072), hair=(.42, .41, .385), skin=TAN)), ('slate', _coat((.120, .122, .132), hair=GREY, skin=RUDDY)), ('green-black', _coat((.040, .046, .036), hair=(.15, .12, .095))), ('faded blue', _coat((.205, .235, .285), hair=GREY, skin=TAN))])
for _n, _d in MORE.items(): LOOKS[_n]['dyes'] = LOOKS[_n]['dyes'] + _d
def _bodice(d):
    """market woman and grandmother have put off their shawls: its colour is that of the blouse now, with collar and cuffs"""
    d = dict(d); c = d.pop('shawl', None); pat = d.get('pattern')
    if c is not None: d.update(shirt=c, cuffs=c, collar=c)
    if 'long_apron' in d: d['belt'] = d['long_apron']
    if pat and 'shawl' in pat: d['pattern'] = {'shirt': pat['shawl'], 'cuffs': pat['shawl'], 'collar': pat['shawl']}
    return d
for _n in ('marketwoman', 'grandmother'): LOOKS[_n]['dyes'] = [(n, _bodice(d)) for n, d in LOOKS[_n]['dyes']]


def bourgeoise():
    T = {**mh.macro(0, 29, .35, .48), **face(head__head_oval=.6, nose__nose_scale_vert_incr=.2, nose__nose_point_up=.3, mouth__mouth_cupidsbow_incr=.4, cheek__l_cheek_bones_incr=.3, chin__chin_width_decr=.4)}
    X = mh.body(T); w = wear.Wearer(X, 23); X = sculpt.head(X, 0.12, False, 1903, 0.3); f = person.flesh(X, 2, 1.52); dress = (.034, .030, .032); pale = (.22, .21, .195)          # woven pale and dyed dark by the first look: a pale look can not be got from a dark one
    wear.boots(w, female=True); import near; w.near = dict(size=.009, keep=3, crease=lambda w, q: None, sew=near.sewn, armhole=.035); wd.bodice(w, pale); wd.gigot(w, pale, size=.120, kind='folded'); del w.near; wd.gored(w, dress, trim=[(.10, .118)]); wd.belt(w, w.bodice, w.y['waist'] + .016, dress, h=.056, mat='cloth_wool', buckle=None, lift=.014); wd.nape(w, pale, 'cloth_wool', .012, down=.058, out=.014, over=w.bodice); w.out[-1] = near.g.tagged(w.out[-1], 'bodice')          # as near-bourgeoise
    H = (.13, .075, .038); F = hair.Face(X); u = hair.Fur(H, w.rng, vary=.22); hair.brows(u, F, height=26, tone=.85); hair.lashes(u, X, F); hair.updo(u, F, n=460, puff=.024, bun=(0., -.078, .086)); hair.roots(f, X, H)
    return finish(X, w, f, u, 1, dict(kind='lady', tint=(.20, .145, .080), brim=.098, y=F.top - .046, tilt=(-7, 6), extra=dict(ribbon=(.030, .025, .030), feather=(.030, .026, .028), flowers=[(.20, .035, .05), (.26, .13, .12), (.30, .24, .17)], n=7)), face=F, looks=LOOKS['bourgeoise'], spare=[('boater', dict(kind='boater', tint=(.40, .31, .18), tilt=(-3, 3))), ('black', dict(kind='lady', brim=.090, tint=(.022, .020, .021), tilt=(-6, 7), band=(.02, .018, .02), extra=dict(ribbon=(.022, .02, .022), feather=(.024, .022, .024), n=0, plumes=((-.7, .055, (.35, .95, .10), .18), (-1.1, .05, (.2, .9, .5), .18), (-1.6, .045, (-.1, .7, .8), .16)))))], scale=.935, height=1.64, clips=['walk_woman', 'idle_c', 'talk'])


def gentleman(who='gentleman', tint=(1, 1, 1), H=(.17, .145, .112), full=True):
    T = {**mh.macro(1, 54, .38, .62), **face(arms__l_upperarm_shoulder_muscle_decr=.7, head__head_rectangular=.4, nose__nose_hump_incr=.5, nose__nose_scale_vert_incr=.5, chin__chin_prominent_incr=.2, eyes__l_eye_bag_incr=.6, head__head_age_incr=.4)}
    X = mh.body(T); w = wear.Wearer(X, 31); X = sculpt.head(X, 0.85, True, 1910, 0.3); f = person.flesh(X, 1, 1.49, tint=tint); y = w.y; black = (.031, .030, .031)
    wear.boots(w); wear.trousers(w, (.085, .083, .085), ease=.013); wear.shirt(w, under=True); wear.cuffs(w, WHITE); wear.vest(w, (.045, .044, .046), neck=.15); wear.stand_collar(w, wings=.024); wear.bow_tie(w, (.05, .015, .02), size=.9)
    wd.coat(w, black, hem=.60, seam=y['waist'] - .015, tight=1., ease=.021, sleeve=.023, vb=y['neck'] - .23, fasten=y['waist'] - .02, cut=.05, cutp=.8, lapel=.062, buttons=3, double=.050, pockets=False, breast=False, flare=.022, dirt=.05, fbend=3.)
    F = hair.Face(X); u = hair.Fur(H, w.rng, vary=.22); hair.brows(u, F, tone=1.1); hair.lashes(u, X, F); hair.moustache(u, F, 'walrus'); full and hair.beard(u, F, n=330, length=.050, point=.35); hair.cropped(u, F, burns=60); hair.roots(f, X, H, burns=60, beard=.3 if full else 0)
    return finish(X, w, f, u, 1, dict(kind='bowler', tint=(.024, .022, .021), tilt=(3, 2)), face=F, looks=LOOKS[who], spare=[('top', dict(kind='top', tint=(.012, .012, .014), tilt=(3, -1))), ('felt', dict(kind='felt', tint=(.060, .055, .050), tilt=(2, -3)))], scale=1.0, height=1.75, clips=['stroll', 'walk_man', 'idle_b', 'talk'])


def workman():
    T = {**mh.macro(1, 41, .66, .50), **face(arms__l_upperarm_shoulder_muscle_decr=.7, head__head_square=.5, nose__nose_width2_incr=.4, chin__chin_width_incr=.4, chin__chin_jaw_drop_decr=.2, cheek__l_cheek_inner_decr=.4, ears__l_ear_wing_incr=.4)}
    X = mh.body(T); w = wear.Wearer(X, 43); X = sculpt.head(X, 0.7, True, 1917, 0.2); f = person.flesh(X, 1, 1.47, tint=(.93, .90, .88)); y = w.y; blue = (.125, .134, .152)
    wear.boots(w, (.045, .032, .022)); wear.trousers(w, (.075, .052, .034), 'cloth_velvet', ease=.018, leg=.034, hem=.046, baggy=.012, dirt=.45); wear.shirt(w, (.36, .35, .33), under=True)
    wd.coat(w, blue, 'cloth_cotton', hem=y['hip'] - .13, seam=y['hip'] + .05, ease=.022, sleeve=.027, puff=.024, grow=.10, bend=.35, neck='fall', buttons=3, fasten=y['sh'] - .13, pockets=False, breast=False, crease=.12, arm=.011, torso=.010, dirt=.5, gather=.005, flare=.03, bx=0.)
    H = (.055, .034, .022); F = hair.Face(X); u = hair.Fur(H, w.rng, vary=.22); hair.brows(u, F); hair.lashes(u, X, F); hair.moustache(u, F, 'walrus', length=.034); hair.cropped(u, F, burns=30); hair.roots(f, X, H, burns=30, stub=.45)
    return finish(X, w, f, u, 0, dict(kind='cap', tint=(.045, .045, .052), y=F.top - .052, tilt=(4, 3), extra='glazed'), face=F, looks=LOOKS['workman'], spare=[('felt', dict(kind='felt', tint=(.070, .052, .038), tilt=(-3, 5))), ('beret', dict(kind='beret', tint=(.028, .030, .042), tilt=(4, -6)))], scale=.965, height=1.69, clips=['walk_man', 'push_cart', 'idle_a', 'talk'])


def porter():
    """shirtsleeves, sash, straw hat: see near.py"""
    T = {**mh.macro(1, 32, .62, .44), **face(arms__l_upperarm_shoulder_muscle_decr=.5, head__head_oval=.5, nose__nose_hump_incr=.3, chin__chin_height_incr=.3)}
    X = mh.body(T); w = wear.Wearer(X, 47); X = sculpt.head(X, .5, True, 1907, .1); f = person.flesh(X, 1, 1.47, arm=1., tint=(.93, .90, .88)); y = w.y; linen = (.40, .385, .35)
    wear.boots(w, (.045, .032, .022)); wear.trousers(w, (.085, .064, .044), 'cloth_velvet', ease=.018, leg=.036, hem=.046, waist=.035, baggy=.014, dirt=.5); wear.shirt(w, linen, roll=1.12, ease=.013, sleeve=.030, grow=.20, blouse=.016, low=y['waist'] - .045, full=.012); wear.cuffs(w, linen, u0=1.02, u1=1.14, thick=.008, puff=.004, rmin=.056, rmax=.066); w.out[-1] = g.tagged(w.out[-1], 'cuffs')
    wd.fallcollar(w, *wear.neck_curve(w, 44, .002, .004, .25), (.060, .070, .110), 'cloth_cotton', .014, .034, point=.7); w.out[-1] = g.tagged(w.out[-1], 'tie'); wd.sash(w, w.shirt, y['waist'] + .000, (.120, .030, .026)); H = (.11, .068, .040); F = hair.Face(X); u = hair.Fur(H, w.rng, vary=.22); hair.brows(u, F); hair.lashes(u, X, F); hair.moustache(u, F, 'chevron'); hair.cropped(u, F, burns=30); hair.roots(f, X, H, burns=30, stub=.4)
    return finish(X, w, f, u, 1, dict(kind='straw', tint=(.40, .31, .17), band=(.05, .045, .045), y=F.top - .056, tilt=(-3, 3)), face=F, looks=LOOKS['porter'], spare=[('cap', dict(kind='cap', tint=(.050, .046, .044), tilt=(4, 3)))], scale=.975, height=1.71, clips=['walk_man', 'push_cart', 'idle_a', 'talk'])


def cabman():
    T = {**mh.macro(1, 58, .42, .78), **face(arms__l_upperarm_shoulder_muscle_decr=.7, head__head_fat_incr=.5, head__head_round=.4, nose__nose_volume_incr=.6, nose__nose_width3_incr=.4, eyes__l_eye_bag_incr=.8, cheek__l_cheek_volume_incr=.4)}
    X = mh.body(T); w = wear.Wearer(X, 57); X = sculpt.head(X, 0.95, True, 1924, 0.7); f = person.flesh(X, 1, 1.47, tint=(1.04, .90, .85)); y = w.y; drab = (.060, .062, .078)
    wear.boots(w); wear.trousers(w, (.05, .05, .055), ease=.016, leg=.026, dirt=.3); wear.shirt(w, under=True); wear.stand_collar(w, (.45, .44, .41), turn=.03)
    wd.coat(w, drab, hem=.36, seam=y['waist'] - .03, ease=.028, sleeve=.030, neck='fall', double=.062, buttons=5, bmat='brass', btint=(.50, .42, .22), fasten=y['waist'] - .06, cut=.045, cutp=1.1, pockets=True, breast=False, flare=.075, dirt=.3, crease=.24, bend=2., gather=.002)
    H = (.30, .268, .215); F = hair.Face(X); u = hair.Fur(H, w.rng, vary=.22); hair.brows(u, F, tone=1.1); hair.lashes(u, X, F); hair.moustache(u, F, 'walrus', length=.040, thick=1.2); hair.cropped(u, F, burns=110); hair.roots(f, X, H, burns=110, stub=.35)
    return finish(X, w, f, u, 1, dict(kind='coachman', tint=(.025, .024, .024), tilt=(2, 1)), face=F, looks=LOOKS['cabman'], spare=[('bowler', dict(kind='bowler', tint=(.022, .020, .019), tilt=(2, -3)))], scale=.975, height=1.70, clips=['drive_cab', 'idle_a', 'walk_man'])


def customer(who='customer', tint=(1, 1, 1), H=(.10, .055, .028), tache='chevron'):
    T = {**mh.macro(1, 27, .36, .42), **face(arms__l_upperarm_shoulder_muscle_decr=.7, head__head_oval=.4, nose__nose_scale_vert_incr=.3, nose__nose_point_up=.2, chin__chin_prominent_incr=.2, mouth__mouth_lowerlip_volume_incr=.3, ears__l_ear_wing_incr=.5)}
    X = mh.body(T); w = wear.Wearer(X, 67); X = sculpt.head(X, 0.25, True, 1931, 0.15); f = person.flesh(X, 0, 1.49, tint=tint); y = w.y; brown = (.115, .088, .060)
    wear.boots(w, (.05, .028, .016)); wear.trousers(w, brown); wear.shirt(w, under=True); wear.cuffs(w, WHITE); wear.vest(w, brown, neck=.13); wear.stand_collar(w, turn=.034); wear.bow_tie(w, (.03, .045, .09), size=.75)
    wd.coat(w, brown, 'cloth_tweed', hem=y['hip'] - .06, seam=y['hip'] + .055, vb=y['neck'] - .17, vw=.062, lapel=.045, fasten=y['waist'] + .03, cut=.10, cutp=1.2, buttons=3, flare=.012, dirt=0., gather=.0015)
    F = hair.Face(X); u = hair.Fur(H, w.rng, vary=.22); hair.brows(u, F, height=40); hair.lashes(u, X, F); hair.moustache(u, F, tache); hair.cropped(u, F, burns=10); hair.roots(f, X, H, burns=10)
    return finish(X, w, f, u, 2, dict(kind='bowler', tint=(.022, .019, .018), tilt=(3, -2)), face=F, looks=LOOKS[who], spare=[('boater', dict(kind='boater', tint=(.42, .33, .19), tilt=(2, 3))), ('cap', dict(kind='cap', tint=(.060, .050, .040), tilt=(2, 4), cloth='cloth_tweed'))], scale=.99, height=1.73, clips=['sit_idle', 'sit_sip', 'sit_smoke', 'walk_man', 'read_paper', 'idle_a'])


def laundress():
    T = {**mh.macro(0, 34, .55, .58), **face(head__head_round=.5, nose__nose_width2_incr=.3, chin__chin_width_incr=.2, cheek__l_cheek_volume_incr=.3)}
    X = mh.body(T); w = wear.Wearer(X, 71); X = sculpt.head(X, 0.25, False, 1938, 0.5); f = person.flesh(X, 2, 1.49, arm=1., tint=(1., .93, .90)); y = w.y; white = (.47, .455, .42)
    wear.boots(w, (.03, .024, .02), female=True); wear.shirt(w, white, roll=1.12, ease=.013, sleeve=.030, grow=.18, blouse=.014, low=y['waist'] - .004); wear.cuffs(w, white, u0=1.02, u1=1.16, thick=.006, rmin=.050, rmax=.058); wd.skirt(w, (.135, .115, .11), front=.25, side=.30, back=.43, hem=.085, pleats=.8, gather=.004, dirt=.4)
    wear.long_apron(w, (.18, .195, .225), top=y['waist'] + .016, hem=.20, wrap=1.45); wd.fallcollar(w, *wear.neck_curve(w, 44, .002, .006, .25), white, 'cloth_cotton', .014, .030, point=.3)
    H = (.055, .032, .02); F = hair.Face(X); u = hair.Fur(H, w.rng, vary=.22); hair.brows(u, F, height=26, tone=.855); hair.lashes(u, X, F); hair.updo(u, F, n=560, puff=.018, bun=(0., -.012, .060)); hair.roots(f, X, H)
    return finish(X, w, f, u, 0, face=F, looks=LOOKS['laundress'], scale=.92, height=1.61, clips=['walk_woman', 'idle_c', 'talk'])


def grandmother():
    T = {**mh.macro(0, 66, .35, .62), **face(head__head_age_incr=.6, nose__nose_hump_incr=.4, eyes__l_eye_bag_incr=.5, mouth__mouth_upperlip_volume_decr=.5)}
    X = mh.body(T); w = wear.Wearer(X, 83); X = sculpt.head(X, 1.05, False, 1945, 0.2); f = person.flesh(X, 3, 1.50); y = w.y; black = (.030, .029, .033)
    wear.boots(w, female=True); wear.shirt(w, black, ease=.013, sleeve=.028, grow=.14, blouse=.016, low=y['waist'] - .010, full=.022); wear.cuffs(w, black, thick=.004, puff=.003, rmin=.040, rmax=.050); wd.skirt(w, (.050, .043, .040), front=.27, side=.33, back=.43, hem=.10, pleats=.8, gather=.004, dirt=.3)
    wear.long_apron(w, (.060, .057, .064), top=y['waist'] + .016, hem=.17, wrap=1.6); wd.belt(w, w.shirt, y['waist'] + .024, (.060, .057, .064), h=.056, mat='cloth_cotton', buckle=None, lift=.007, lip=.022); wd.fallcollar(w, *wear.neck_curve(w, 44, .002, .006, .25), black, 'cloth_cotton', .016, .030, point=.3)          # no shawl, as near.py
    H = (.25, .23, .195); F = hair.Face(X); u = hair.Fur(H, w.rng, vary=.22); hair.brows(u, F, height=31, tone=1.); hair.lashes(u, X, F); hair.updo(u, F, n=560, puff=.008, parting=True, bun=(0., -.050, .080), size=.034); hair.roots(f, X, H)
    return finish(X, w, f, u, 1, face=F, looks=LOOKS['grandmother'], scale=.90, height=1.57, clips=['walk_old', 'idle_c', 'talk'])


def schoolboy():
    T = {**mh.macro(.75, 10, .45, .48), **face(cheek__l_cheek_volume_incr=.3, ears__l_ear_wing_incr=.5, nose__nose_point_up=.4)}
    X = mh.body(T); w = wear.Wearer(X, 91); X = sculpt.head(X, 0.0, False, 1952, 0.5); f = person.flesh(X, 2, 1.48); y = w.y; black = (.034, .034, .040)
    wear.boots(w, (.05, .035, .024)); wd.stockings(w, (.030, .030, .034), y['knee'] + .01); wear.trousers(w, (.07, .07, .08), ease=.014, leg=.030, cut=y['knee'] + .02, dirt=0.); wear.shirt(w, under=True)
    wd.coat(w, black, 'cloth_cotton', hem=y['knee'] + .10, seam=y['hip'] + .06, ease=.020, sleeve=.027, puff=.018, grow=.09, bend=.5, neck='fall', collar_tint=WHITE, buttons=5, fasten=y['waist'], pockets=False, breast=False, crease=.35, arm=.006, torso=.004, gather=.005, flare=.055, bx=0.); wd.belt(w, w.coat, y['waist'] + .005, (.03, .018, .012))
    H = (.16, .095, .048); F = hair.Face(X); u = hair.Fur(H, w.rng, vary=.22); hair.brows(u, F, height=36); hair.lashes(u, X, F); hair.cropped(u, F, length=.030, down=.7); hair.roots(f, X, H)
    return finish(X, w, f, u, 2, dict(kind='beret', tint=(.025, .028, .045), y=F.top - .046, tilt=(8, 4)), face=F, looks=LOOKS['schoolboy'], spare=[('cap', dict(kind='cap', tint=(.035, .035, .042), tilt=(5, -4)))], scale=.765, height=1.34, clips=['walk_man', 'idle_a', 'idle_b', 'talk'])


def schoolgirl():
    """frock, apron, black stockings, straw hat: see near.py"""
    T = {**mh.macro(.12, 9, .42, .48), **face(cheek__l_cheek_volume_incr=.4, nose__nose_point_up=.5, head__head_round=.3)}
    X = mh.body(T); w = wear.Wearer(X, 97); X = sculpt.head(X, 0.0, False, 1961, 0.5); f = person.flesh(X, 2, 1.48); y = w.y; smock, white = (.27, .28, .30), (.42, .405, .37)
    wear.boots(w, (.035, .028, .024), female=True); wd.stockings(w, (.030, .030, .034), y['knee'] + .04); wear.shirt(w, smock, ease=.013, sleeve=.027, grow=.18, blouse=.018, low=y['waist'] + .010, full=.020, pleats=.0045); wear.cuffs(w, smock, thick=.004, puff=.003, rmin=.034, rmax=.046); w.out[-1] = g.tagged(w.out[-1], 'cuffs')
    wd.skirt(w, smock, front=.20, side=.24, back=.30, hem=y['knee'] - .13, pleats=.9, gather=.004, dirt=.3); wear.long_apron(w, white, top=y['waist'] + .016, hem=y['knee'] - .09, wrap=1.7); wd.belt(w, w.shirt, y['waist'] + .026, white, h=.054, mat='cloth_cotton', buckle=None, lift=.007, lip=.020); wd.fallcollar(w, *wear.neck_curve(w, 44, .002, .006, .25), white, 'cloth_cotton', .014, .040, point=.0)
    H = (.17, .10, .052); F = hair.Face(X); u = hair.Fur(H, w.rng, vary=.22); hair.brows(u, F, height=36); hair.lashes(u, X, F); hair.updo(u, F, n=560, puff=.008, parting=True, bun=(0., -.050, .080)); hair.roots(f, X, H)
    return finish(X, w, f, u, 1, dict(kind='straw', tint=(.42, .33, .19), band=(.05, .06, .11), y=F.top - .040, tilt=(12, 5), brim=.120), face=F, looks=LOOKS['schoolgirl'], scale=.735, height=1.28, clips=['walk_woman', 'idle_c', 'idle_b', 'talk'])


def policeman():
    T = {**mh.macro(1, 38, .52, .52), **face(arms__l_upperarm_shoulder_muscle_decr=.5, head__head_rectangular=.5, chin__chin_prominent_incr=.4, nose__nose_scale_vert_incr=.4, cheek__l_cheek_bones_incr=.3)}
    X = mh.body(T); w = wear.Wearer(X, 101); X = sculpt.head(X, 0.5, True, 1959, 0.4); f = person.flesh(X, 0, 1.49); y = w.y; navy = (.024, .027, .042)
    wear.boots(w); wear.trousers(w, navy); wear.shirt(w, under=True); wd.coat(w, navy, hem=y['hip'] - .15, seam=y['hip'] + .05, ease=.018, tight=.7, neck='stand', double=.055, buttons=6, bmat='brass', btint=(.62, .62, .64), fasten=y['waist'] - .03, pockets=False, breast=False, flare=.03, gather=.0015)
    wd.belt(w, w.coat, y['waist'] - .01, (.014, .013, .013), buckle=(.62, .62, .64))
    H = (.165, .102, .054); F = hair.Face(X); u = hair.Fur(H, w.rng, vary=.22); hair.brows(u, F); hair.lashes(u, X, F); hair.moustache(u, F, 'handlebar'); hair.cropped(u, F, burns=15); hair.roots(f, X, H, burns=15, stub=.2)
    return finish(X, w, f, u, 3, dict(kind='kepi', tint=navy, band=(.018, .020, .032), y=F.top - .060), face=F, looks=LOOKS['policeman'], scale=1.0, height=1.75, clips=['stroll', 'idle_b', 'idle_a', 'walk_man'])


def lady():
    """dark tailor-made walking suit, white front, large black hat"""
    T = {**mh.macro(0, 41, .42, .50), **face(head__head_oval=.3, head__head_age_incr=.25, nose__nose_hump_incr=.35, nose__nose_scale_vert_incr=.3, chin__chin_prominent_incr=.2, eyes__l_eye_bag_incr=.3)}
    X = mh.body(T); w = wear.Wearer(X, 131); X = sculpt.head(X, 0.34, False, 1966, 0.25); f = person.flesh(X, 2, 1.52, tint=(1., .96, .94)); y = w.y; c = (.056, .050, .047); pale = (.20, .19, .18)
    wear.boots(w, female=True); wd.bodice(w, (.44, .43, .40), 'cloth_cotton', lace=WHITE, under=.12); wd.gored(w, c)
    wd.coat(w, pale, hem=y['hip'] - .03, seam=y['waist'] - .01, tight=1., ease=.014, arms=False, kind='rest', vb=y['neck'] - .20, buttons=2, fasten=y['waist'] + .01, lapel=.092, flare=.075, pockets=False, breast=False); wd.gigot(w, pale, kind='folded')
    H = (.050, .030, .019); F = hair.Face(X); u = hair.Fur(H, w.rng, vary=.22); hair.brows(u, F, height=27, tone=.85); hair.lashes(u, X, F); hair.updo(u, F, n=460, puff=.026, bun=(0., -.074, .086)); hair.roots(f, X, H)
    return finish(X, w, f, u, 0, dict(kind='lady', tint=(.022, .020, .021), brim=.105, y=F.top - .046, tilt=(-7, 5), extra=dict(ribbon=(.026, .024, .026), feather=(.026, .024, .026), flowers=[(.13, .035, .05), (.05, .035, .06), (.16, .07, .08)], n=6)), face=F, looks=LOOKS['lady'], spare=[('straw', dict(kind='lady', brim=.100, tint=(.24, .175, .10), tilt=(-6, 7), extra=dict(ribbon=(.05, .02, .03), feather=(.22, .19, .15), flowers=[(.26, .22, .17), (.15, .07, .12)], n=9, plumes=((-1., .05, (.3, .9, .4), .16),))))], scale=.945, height=1.66, clips=['walk_woman_b', 'walk_woman', 'walk_umbrella_woman', 'idle_c', 'talk'])


def marketwoman():
    """stout, sleeves rolled, big sacking apron"""
    T = {**mh.macro(0, 50, .55, .85), **face(head__head_round=.7, head__head_age_incr=.45, nose__nose_width2_incr=.5, neck__neck_double_incr=.5, cheek__l_cheek_volume_incr=.5, eyes__l_eye_bag_incr=.5)}
    X = mh.body(T); w = wear.Wearer(X, 141); X = sculpt.head(X, 0.8, False, 1973, 0.8); f = person.flesh(X, 3, 1.49, arm=1., tint=(1., .90, .87)); y = w.y; c = (.060, .052, .058)
    wear.boots(w, (.03, .024, .02), female=True); wear.shirt(w, c, roll=1.12, ease=.013, sleeve=.028, grow=.14, blouse=.012, low=y['waist'] - .010); wear.cuffs(w, c, u0=1.02, u1=1.16, thick=.006, rmin=.052, rmax=.062); wd.skirt(w, (.050, .043, .040), front=.27, side=.33, back=.43, hem=.10, pleats=.8, gather=.004, dirt=.6)
    wear.long_apron(w, (.140, .147, .162), top=y['waist'] + .016, hem=.17, wrap=1.6); wd.belt(w, w.shirt, y['waist'] + .024, (.140, .147, .162), h=.056, mat='cloth_cotton', buckle=None, lift=.007, lip=.022); wd.fallcollar(w, *wear.neck_curve(w, 44, .002, .006, .25), c, 'cloth_cotton', .016, .030, point=.3)          # no shawl, as near.py
    H = (.12, .095, .070); F = hair.Face(X); u = hair.Fur(H, w.rng, vary=.22); hair.brows(u, F, height=34, tone=1.); hair.lashes(u, X, F); hair.updo(u, F, n=560, puff=.014, bun=(0., -.010, .064)); hair.roots(f, X, H)
    return finish(X, w, f, u, 2, face=F, looks=LOOKS['marketwoman'], scale=.92, height=1.61, clips=['idle_c', 'talk', 'walk_woman_b', 'push_cart'])


def oldworkman():
    """long loose blouse to mid-thigh over corduroys, grey beard, soft felt hat"""
    T = {**mh.macro(1, 66, .45, .48), **face(arms__l_upperarm_shoulder_muscle_decr=.8, head__head_age_incr=.7, head__head_rectangular=.3, nose__nose_hump_incr=.5, nose__nose_width2_incr=.3, eyes__l_eye_bag_incr=.7, cheek__l_cheek_inner_decr=.6)}
    X = mh.body(T); w = wear.Wearer(X, 151); X = sculpt.head(X, 1.15, True, 1980, 0.05); f = person.flesh(X, 1, 1.47, tint=(.97, .90, .87)); y = w.y; c = (.066, .070, .084)
    wear.boots(w, (.05, .036, .026)); wear.trousers(w, (.060, .050, .040), 'cloth_velvet', ease=.018, leg=.034, hem=.044, baggy=.014, dirt=.6); wear.shirt(w, (.34, .32, .29), under=True)
    wd.coat(w, c, 'cloth_cotton', hem=y['hip'] - .30, seam=y['hip'] + .02, ease=.026, sleeve=.030, puff=.026, grow=.10, bend=.35, neck='fall', buttons=2, fasten=y['sh'] - .13, pockets=False, breast=False, crease=.14, arm=.011, torso=.011, dirt=.6, gather=.006, flare=.06, bx=0.)
    H = (.27, .26, .24); F = hair.Face(X); u = hair.Fur(H, w.rng, vary=.22); hair.brows(u, F, tone=.8); hair.lashes(u, X, F); hair.moustache(u, F, 'walrus'); hair.beard(u, F, n=330, length=.062, point=.15); hair.cropped(u, F, burns=60); hair.roots(f, X, H, burns=60, beard=.3)
    return finish(X, w, f, u, 1, dict(kind='felt', tint=(.045, .038, .032), y=F.top - .056, tilt=(-2, 4)), face=F, looks=LOOKS['oldworkman'], spare=[('cap', dict(kind='cap', tint=(.040, .040, .046), tilt=(4, 3)))], scale=.95, height=1.66, clips=['walk_old', 'idle_a', 'talk', 'push_cart', 'stroll'])


def rider():
    T = {**mh.macro(1, 28, .55, .42), **face(arms__l_upperarm_shoulder_muscle_decr=.5, head__head_oval=.5, chin__chin_prominent_incr=.3, nose__nose_scale_vert_incr=.2)}
    X = mh.body(T); w = wear.Wearer(X, 113); X = sculpt.head(X, 0.2, True, 1987, 0.15); f = person.flesh(X, 0, 1.49, arm=.5); y = w.y; tweed = (.155, .125, .085); kn = y['knee'] - .085
    import near; wear.boots(w, (.055, .03, .018)); wd.stockings(w, (.075, .080, .070), y['knee'] - .04); near.anklet(w, (.055, .03, .018)); wear.trousers(w, tweed, 'cloth_tweed', ease=.016, leg=.026, hem=.040, baggy=.012, cut=kn, dirt=0., kind='ride'); wd.garter(w, kn, tweed, 'cloth_tweed', h=.040, t=.012, top=.004); wear.shirt(w, under=True); wear.cuffs(w, WHITE); wear.vest(w, tweed, 'cloth_tweed', neck=.13); wear.stand_collar(w, turn=.034); wear.bow_tie(w, (.11, .022, .020), size=.8)
    wd.coat(w, tweed, 'cloth_tweed', hem=y['hip'] - .085, seam=y['hip'] + .05, vb=y['neck'] - .16, vw=.060, lapel=.042, fasten=y['waist'] - .035, cut=.05, cutp=.9, buttons=4, flare=.010, gather=.0010, kind='ride', saddle=True, vent=.10, short=.115, pockets=False); near.saddled(w, kn); wd.belt(w, w.coat, y['waist'] + .010, np.array(tweed) * .95, mat='cloth_tweed', h=.042, buckle=None)
    H = (.085, .048, .026); F = hair.Face(X); u = hair.Fur(H, w.rng, vary=.22); hair.brows(u, F, height=42); hair.lashes(u, X, F); hair.moustache(u, F, 'handlebar', length=.024); hair.cropped(u, F, burns=10); hair.roots(f, X, H, burns=10)
    return finish(X, w, f, u, 2, dict(kind='cap', tint=tweed, y=F.top - .052, tilt=(2, -2), cloth='cloth_tweed'), face=F, looks=LOOKS['rider'], spare=[('boater', dict(kind='boater', tint=(.42, .33, .19), tilt=(4, 0)))], scale=.99, height=1.73, clips=['ride_bicycle', 'walk_man', 'idle_a'])


# two black Parisians in the ordinary good clothes of the customer and the gentleman: a young man and an elderly one (inferred, docs/SOURCES.md). Their dyes never touch skin or hair
LOOKS['student'] = dict(first=suit((.031, .034, .043), collar=(.031, .034, .043), tie=(.10, .02, .02)), dyes=[('black jacket, grey trousers', suit(K, (.10, .098, .096), collar=K, tie=(.05, .012, .014))), ('summer grey', suit((.21, .20, .185), collar=(.21, .20, .185), tie=(.04, .05, .08))), ('brown', suit((.115, .088, .060), collar=(.115, .088, .060), tie=K))], variants=[('boater', WHOLE, 'boater'), ('bowler again', [], None)])
LOOKS['doctor'] = dict(dyes=[('charcoal', suit((.050, .049, .050), (.060, .058, .058), K)), ('black, striped grey trousers', suit(K, (.13, .127, .125), (.16, .15, .135)))], variants=[('top hat', WHOLE, 'top'), ('soft hat', WHOLE, 'felt')])
def student(): return customer('student', (.40, .335, .33), (.020, .016, .014), 'chevron')
def doctor(): return gentleman('doctor', (.31, .255, .245), (.24, .225, .20), False)


_sl = lambda c, s, t, **k: dict(shirt=c, cuffs=c, belt=s, trousers=t, **k)
LOOKS['porter'] = dict(dyes=[('grey shirt, blue sash', _sl((.24, .235, .23), (.030, .040, .085), (.055, .052, .050), hair=DARK, skin=TAN)), ('faded blue shirt, black sash', _sl((.20, .225, .27), K, (.090, .070, .050), hair=BLACKH)), ('unbleached, red sash, blue trousers', _sl((.36, .32, .25), (.125, .030, .026), (.060, .068, .090), hair=FAIR, skin=RUDDY)), ('striped shirt, blue sash', _sl((.40, .385, .35), (.030, .040, .085), (.060, .050, .040), hair=DARK, pattern=dict(shirt='stripe'))), ('brown check shirt', _sl((.17, .13, .10), K, (.050, .048, .050), hair=GREY, skin=TAN))], variants=[('cap', WHOLE, 'cap')])
_sm = lambda c, **k: dict(shirt=c, cuffs=c, skirt=c, **k)
LOOKS['schoolgirl'] = dict(dyes=[('blue and white check', _sm((.30, .33, .38), hair=FAIR, skin=PALE, pattern=dict(shirt='check', cuffs='check', skirt='check'))), ('black frock', _sm(K, hair=DARK)), ('faded pink', _sm((.36, .24, .22), hair=BLACKH, skin=TAN)), ('unbleached', _sm((.38, .34, .27), hair=RED, skin=PALE)), ('indigo', _sm((.055, .065, .110), hair=FAIR, skin=RUDDY)), ('brown check', _sm((.24, .18, .13), hair=DARK, pattern=dict(shirt='check', cuffs='check', skirt='check')))], variants=[])
CAST = dict(schoolgirl=schoolgirl, porter=porter, student=student, doctor=doctor, waiter=waiter, bourgeoise=bourgeoise, gentleman=gentleman, workman=workman, cabman=cabman, customer=customer, laundress=laundress, grandmother=grandmother, schoolboy=schoolboy, policeman=policeman, rider=rider, lady=lady, marketwoman=marketwoman, oldworkman=oldworkman)
