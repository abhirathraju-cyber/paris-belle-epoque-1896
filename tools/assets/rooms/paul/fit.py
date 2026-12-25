"""Saint-Paul-Saint-Louis: everything set in its place."""
from church import *
def carved():
    """pilasters, arches, galleries, entablature, ribs, mouldings of the drum"""
    out = []; h = TOP - 2.2
    for s in ('e', 'w'):
        sg = 1 if s == 'e' else -1
        for i in range(NB + 1): out += put(pil(h), s, Y0 + BAY_ * i + (.5 if i == 0 else -.5 if i == NB else 0))
        for x in XS:
            y = YC + x; a = [(1.95, .02), (1.95, 5.7)] + arc(0, 5.7, 1.95, 0, pi, 26)[1:-1] + [(-1.95, 5.7), (-1.95, .02)]; out += put([bar(a, .26, .08)] + [block(q * 2.12, 5.45, .52, .24, .16) for q in (-1, 1)] + console(0, 7.55, .40, .80, .28), s, y)
            g = [(1.5, GAL + .1), (1.5, 11.6)] + arc(0, 11.6, 1.5, 0, pi, 20)[1:-1] + [(-1.5, 11.6), (-1.5, GAL + .1)]; out += put([bar(g, .20, .06)] + [cuts(block(0, GAL - .40, 5.0, .28, .16), .4, 0)] + balusters(3.0, GAL), s, y)
        out += put(pil(h), s, A + .55) + put(pil(h), s, A + DEEP - .35)
        for y, d in ((A, 0), (-A, 180)): out += [move(turn(o, d), (sg * (A + DEEP - .55), y, 0)) for o in pil(h)]
        out += put([bar([(1.3, 7.6), (1.3, 11.2)] + arc(0, 11.2, 1.3, 0, pi, 16)[1:-1] + [(-1.3, 11.2), (-1.3, 7.6)], .2, .08), block(0, 7.36, 3.1, .24, .18)], s, 0, DEEP)
    for q in (-54, -18, 18, 54): t = math.radians(q); out += [move(turn(o, math.degrees(t)), (A * math.sin(t), A + DEEP + A * math.cos(t), 0)) for o in pil(h, .74)]
    out += entablature_() + ribs([Y0 + .48, Y0 + BAY_, Y0 + 2 * BAY_, -A - .48, A + .48, A + DEEP - .2]) + [move(o, (0, 0, 0), (0, 0, pi / 2)) for o in ribs([-A - .48, A + .48])]
    R_ = lambda p: lathe([(A - q, z) for q, z in p], 96, 'stone', S2, deg=30)
    for p in ([(0, DR0 - .3), (.12, DR0 - .28), (.12, DR0 + .1), (.2, DR0 + .16), (.2, DR0 + .4), (.45, DR0 + .46), (.5, DR0 + .62), (0, DR0 + .7)], [(0, DR1 - .7), (.1, DR1 - .68), (.1, DR1 - .3), (.18, DR1 - .24), (.4, DR1 - .1), (.45, DR1 + .05), (0, DR1 + .12)]): o = R_(p); o.data.flip_normals(); out.append(o)
    for k in range(8):
        a = tau * k / 8; q = [cuts(block(0, DR0 + .7, .62, DR1 - DR0 - 1.6, .10, t=S2), 0, .6), block(0, DR1 - 1.0, .74, .3, .16, t=S2)]; out += [move(turn(o, math.degrees(a)), (A * math.sin(a), A * math.cos(a), 0)) for o in q]
        P = [(math.cos(t) * (A - .02), DR1 + (A * 1.05 - .02) * math.sin(t)) for t in np.linspace(.03, math.acos(1.05 / A), 16)]; V = [(s * .17 * (r / A + .25), r - e, z - e * .6) for r, z in P for s, e in ((-1, 0), (-1, .09), (1, .09), (1, 0))]; o = mesh(V, [(i * 4 + j, i * 4 + j + 1, i * 4 + 5 + j, i * 4 + 4 + j) for i in range(15) for j in range(3)], 'stone', S2); (o.data.polygons[1].normal.y > 0) and o.data.flip_normals(); out.append(turn(sharp(o, 30), math.degrees(a)))
    # medallion in each hanging corner
    for k in range(4): a = math.radians(45 + 90 * k); r = A * 1.21; o = move(lathe([(.0, .10), (.62, .12), (.72, .20), (.86, .12), (.9, 0)], 32, 'stone', S2), (0, 0, 0), (pi / 2 + .52, 0, 0)); out.append(move(turn(o, math.degrees(a)), (r * math.sin(a), r * math.cos(a), TOP + 2.35))); out += [move(turn(move(q, (0, -.13, -.42), (.52, 0, 0)), math.degrees(a)), (r * math.sin(a), r * math.cos(a), TOP + 2.35)) for q in bust(k)]
    return out
def bust(k):
    """one of the four evangelists in the corners under the dome: head, beard and shoulders in relief"""
    f = lambda a, r, z: r * (1 + .10 * math.sin(a * 7 + k + z * 6)); b = lathe([(0, 0), (.40, .02), (.44, .14), (.40, .32), (.24, .44), (.11, .50), (.10, .56)], 28, 'stone', S2, rfn=f, deg=80); o = [b, sphere(.15, (.02 * (k - 1.5), -.04, .70), 14, 'stone', S2, (.86, .95, 1.15)), sphere(.11, (.02 * (k - 1.5), -.13, .57), 10, 'stone', S2, (.8, .7, 1.4)), sphere(.17, (.02 * (k - 1.5), .02, .76), 10, 'stone', S2, (1, .95, .95)), box(.30, .06, .36, ((-1) ** k * .30, -.33, .10), 'stone', S2, .02, rot=(.2, 0, (-1) ** k * .4))]
    return [move(q, (0, 0, 0), None, (1, .55, 1)) for q in o]
def organ_():
    """west gallery on four columns, its instrument on both sides of the window"""
    z = 6.2; y = Y0; T = '#5a371d'; out = [box(2 * A, 2.9, .30, (0, y + 1.45, z), 'oakwork', DK2, .01), moulding([(0, z - .12), (.08, z - .04), (.08, z + .3), (.16, z + .38), (.16, z + .46), (0, z + .5)], [(A, y + 2.9), (-A, y + 2.9)], 'oakwork', T, False)]
    for i in range(30): x = -A + .15 + (2 * A - .3) * i / 29; out.append(lathe([(.035, z + .46), (.035, z + .55), (.02, z + .6), (.04, z + .8), (.02, z + 1.08), (.035, z + 1.18), (.035, z + 1.26)], 8, 'oakwork', T, at=(x, y + 2.86, 0)))
    out.append(cuts(box(2 * A, .14, .1, (0, y + 2.86, z + 1.25), 'oakwork', T, .02), .5, 0))
    for x in (-3.4, -1.7, 1.7, 3.4): out += [lathe([(.24, 0), (.24, .14), (.2, .18), (.17, .3), (.17, 1.6), (.14, 5.6), (.19, 5.7), (.15, 5.8), (.24, 6.05), (.24, 6.2)], 24, 'oakwork', T, at=(x, y + 2.6, 0))]
    for s in (-1, 1):
        out += [cuts(box(2.6, 1.1, 1.3, (s * 3.15, y + .75, z + .3), 'oakwork', T, .01), .4, .4)] + [box(.12, .4, 4.0 - .5 * abs(q - 1), (s * (1.92 + q * 1.22), y + 1.1, z + 1.6), 'oakwork', T, .02) for q in (0, 1, 2)] + [box(1.4, .55, .3, (s * (2.53 + q * 1.22), y + 1.05, z + 5.1 + .5 * q), 'oakwork', T, .04) for q in (0, 1)]
        for q in (0, 1):
            for k in range(9): x = s * (2.05 + q * 1.22 + k * .12); out.append(pipe(x, y + 1.18, z + 1.65, 3.1 + .5 * q - abs(k - 4) * .12, .052))
    return out
def furnish():
    out = []; LINE = lambda x, y, z=0: stick(x, y, z, .34)
    # high altar: six tall candlesticks, a painting in a frame of columns
    z = .34; yb = A + DEEP + A - .15; hi = altar(3.2, (.66, .64, .59)) + [box(1.5, .05, .46, (0, -.875, .42), 'brass', GOLD, .015)] + [sphere(.10, (q, -.90, .72), 10, 'brass', GOLD, (.8, .4, 1)) for q in (-.42, 0, .42)] + [box(.24, .05, .22, (q, -.90, .46), 'brass', GOLD, .02) for q in (-.42, 0, .42)] + [box(4.4, 2.6, .17, (0, -1.3, 0), 'flag', FL, .01)]
    for o in hi[:-1]: move(o, (0, 0, .17))
    hi += [move(o, (0, -.02, 2.7)) for o in painting(2.3, 3.6, 7)]
    for s in (-1, 1): hi += [lathe([(.27, 0), (.27, 1.5), (.3, 1.55), (.22, 1.7), (.2, 2.0), (.17, 6.0), (.21, 6.05), (.18, 6.12), (.28, 6.5), (.3, 6.6)], 28, 'marblework', (.10, .07, .06), at=(s * 1.75, -.35, 0)), lathe([(.21, 1.72), (.24, 1.8), (.21, 1.9)], 24, 'brass', GOLD, at=(s * 1.75, -.35, 0)), lathe([(.19, 6.02), (.24, 6.3), (.31, 6.55), (.29, 6.62)], 20, 'brass', GOLD, at=(s * 1.75, -.35, 0))]
    hi += [cuts(box(4.3, .7, .5, (0, -.35, 6.62), 'marblework', (.50, .45, .38), .02), .5, 0), prism([(-2.3, 7.12), (2.3, 7.12), (0, 8.35)], .5, 'marblework', (.50, .45, .38), .02, (0, -.3, 0)), sphere(.33, (0, -.62, 7.5), 16, 'brass', GOLD, (1, .3, 1))] + [tube([(math.sin(a) * .3, -.62, 7.5 + math.cos(a) * .3), (math.sin(a) * (.62 + .12 * (i % 2)), -.62, 7.5 + math.cos(a) * (.62 + .12 * (i % 2)))], [.02, .004], 5, 'brass', GOLD) for i, a in enumerate(np.linspace(0, tau, 24, False))]
    out += [move(o, (0, yb, z)) for o in hi]
    for i in range(6): out += LINE((-1.25, -.85, -.45, .45, .85, 1.25)[i], yb - .16, z + .17 + 1.39)
    # rail before the choir: a gap in the middle
    for s in (-1, 1): out += [move(o, (s * 2.55, A - .02, .17)) for o in balusters(3.3, 0)]
    # side altars in the transepts, each under a painting; a lamp that always burns
    for s, seed in (('e', 11), ('w', 23)):
        sg = 1 if s == 'e' else -1; out += put(altar(2.2), s, 0, DEEP - .02) + put([move(o, (0, -.02, 2.15)) for o in painting(2.6, 3.9, seed)], s, 0, DEEP - .02)
        for q in (-.8, .8): out += LINE(sg * (A + DEEP - .16), q, 1.40)
    # chapels: altar with a figure, confessionals, paintings
    for i, y in enumerate([YC + x for x in XS]):
        for s in ('e', 'w'):
            sg = 1 if s == 'e' else -1; k = (i + (s == 'w')) % 3; off = CH_X - A - .01
            if k == 0: out += put(altar(1.7), s, y, off) + put([move(o, (0, -.28, 1.91)) for o in statue(1.35)], s, y, off); [out.extend(LINE(sg * (CH_X - .17), y + q, 1.40)) for q in (-.55, .55)]; [out.extend(stand(sg * (CH_X - 1.9), y + q, 0, 1.15, 5)) for q in (-1.25, 1.25)]
            elif k == 1: out += put(confessional(), s, y, off)
            else: out += put([move(o, (0, 0, 1.35)) for o in painting(1.6, 1.75, 40 + i)], s, y, off); out += put([move(o, (0, -.45, 0)) for o in bench(-1.1, 1.1, 0, pi)], s, y, off)
    # pulpit on the last pier on the left; chairs in the nave, straw, set out in rows and not quite straight; shells; alms
    out += [move(turn(o, 270), (-A + .2, -A - BAY_ - .05, 0)) for o in pulpit()]
    y = Y0 + 7.4
    while y < -A - .6:
        for s in (-1, 1):
            for i in range(5):
                x = s * (1.05 + i * .56)
                if abs(y - (-A - BAY_)) < 1.4 and x < -2.6: continue
                if rr.random() < .94: out += chair(x + rr.uniform(-.03, .03), y + rr.uniform(-.05, .05), rr.uniform(-.09, .09))
        y += .92
    for s, d in ((1, 90), (-1, 270)): out += [move(turn(o, d), (s * (A - .17), Y0 + .5, 0)) for o in shell_font()]
    out += stand(-3.4, -A - .9, 0, 1.2, 5) + stand(3.4, -A - .9, 0, 1.2, 5) + [move(o, (3.55, Y0 + 3.6, 0)) for o in stove(0, 0, pi / 2 + pi)[:4]]
    # inner porch of oak under the organ, its padded doors
    T = '#55341c'; out += [cuts(box(4.2, .12, 3.6, (0, Y0 + 1.55, 0), 'oakwork', T, .01), .4, .5)] + [cuts(box(.12, 1.5, 3.6, (s * 2.04, Y0 + .8, 0), 'oakwork', T, .01), 0, .5) for s in (-1, 1)] + [box(4.5, 1.75, .16, (0, Y0 + .85, 3.6), 'oakwork', T, .03)] + [box(.92, .06, 2.4, (s * .48, Y0 + 1.64, .02), 'velvet', '#3f1410', .02) for s in (-1, 1)] + [move(bar([(.96, .02), (.96, 2.46), (-.96, 2.46), (-.96, .02)][::-1], .12, .06, 'oakwork', T), (0, Y0 + 1.62, 0), (0, 0, pi))]
    # great brass light under the dome on its long chain, lamp of the sanctuary
    c = 5.2; out += [move(o, (0, 0, 0)) for o in lustre(c)][:0] + big_lustre(4.4) + [tube([(0, A + 1.4, 3.4 + .8), (0, A + 1.4, TOP + A - .1)], .008, 5, 'iron', IRON), lathe([(0, 3.3), (.05, 3.34), (.16, 3.55), (.17, 3.72), (.12, 3.8), (.13, 3.84)], 20, 'brass', BR, at=(0, A + 1.4, 0))] + [tube([(.13 * math.cos(q), A + 1.4 + .13 * math.sin(q), 3.83), (0, A + 1.4, 4.25)], .005, 4, 'brass', BR) for q in (0, 2.1, 4.2)]; things.FLAMES.append((0, A + 1.4, 3.87, 1)); return out
def big_lustre(z):
    top = DR1 + A * 1.05 + .5; o = [lathe([(0, 0), (.05, .01), (.08, .06), (.2, .13), (.26, .26), (.2, .42), (.06, .5), (.045, .62), (.09, .68), (.05, .8), (.045, 1.1), (.09, 1.2), (.03, 1.32), (0, 1.35)], 28, 'brass', (.30, .20, .08), at=(0, 0, z)), tube([(0, 0, z + 1.3 + (top - z - 1.3) * i / 10) for i in range(11)], .012, 6, 'iron', IRON)]
    for n, R0, z0, zz in ((12, 1.05, .30, .40), (6, .55, .72, .95)):
        for i in range(n):
            a = tau * i / n; c, s = math.cos(a), math.sin(a); P = spline([(r_ * c, r_ * s, z + h) for r_, h in ((.05, z0), (R0 * .4, z0 - .16), (R0 * .8, z0 - .15), (R0 * .98, z0 - .02), (R0, zz))], 5); o += [tube(P, .013, 6, 'brass', (.30, .20, .08)), lathe([(0, zz - .01), (.055, zz), (.063, zz + .02), (.05, zz + .008), (.016, zz + .005), (.02, zz + .05)], 12, 'brass', (.30, .20, .08), at=(R0 * c, R0 * s, z))] + candle(R0 * c, R0 * s, z + zz + .03, r2.uniform(.12, .2), .013)
    return o
def glass():
    """panes by group: name -> (objects, strength in the bake)"""
    g = {}; pane = lambda w, h, z: box(w, .02, h, (0, .55, z), 'pane', (1, 1, 1), 0)
    clear = [];
    for s in ('e', 'w'):
        for x in XS: g.setdefault('low_' + s, []).extend(put(pane(1.5, 3.3, 3.4), s, YC + x, CH_X - A - .1)); g.setdefault('high_' + s, []).extend(put(pane(1.5, 3.0, 10.0), s, YC + x, CH_X - A - .1))
        g['trans_' + s] = put(pane(2.7, 5.1, 7.5), s, 0, DEEP) + put(pane(3.7, 3.0, 15.95), s, 0, DEEP)
        for x in XS:
            t = 1.9 / A; o = box(2.6, 3.6, .02, (0, 0, 0), 'pane', (1, 1, 1), 0); sg = 1 if s == 'e' else -1; r = A + .86; q = move(o, (0, 0, 0), (0, 0, pi / 2)); q = move(q, (0, 0, 0), (0, pi / 2 - t, 0)); q = move(q, (r * math.cos(t), 0, r * math.sin(t))); g.setdefault('clere_' + s, []).extend([move(q if sg > 0 else move(q, (0, 0, 0), (0, 0, pi)), (0, YC + x, TOP))])
    g['west'] = [move(turn(pane(3.0, 6.1, 9.6), 180), (0, Y0, 0))]; g['drum'] = [move(turn(pane(1.35, 3.6, DR0 + 1.7), 45 * k + 22.5), (A * math.sin(math.radians(45 * k + 22.5)), A * math.cos(math.radians(45 * k + 22.5)), 0)) for k in range(8)]
    g['apse'] = [move(turn(pane(1.6, 4.9, 8.6), d), (A * math.sin(math.radians(d)), A + DEEP + A * math.cos(math.radians(d)), 0)) for d in (-36, 0, 36)]; return g
def leading():
    """glazing bars: iron, in the plane of the panes"""
    out = []; T = (.03, .03, .03)
    def net(w, h, z, nx, nz): return [box(.025, .03, h, (-w / 2 + w * (i + 1) / (nx + 1), .52, z), 'iron', T, 0) for i in range(nx)] + [box(w, .03, .025, (0, .52, z + h * (i + 1) / (nz + 1)), 'iron', T, 0) for i in range(nz)]
    for s in ('e', 'w'):
        for x in XS: out += put(net(1.5, 3.3, 3.4, 3, 7), s, YC + x, CH_X - A - .1) + put(net(1.5, 3.0, 10, 3, 6), s, YC + x, CH_X - A - .1)
        out += put(net(2.6, 4.9, 7.6, 5, 10) + net(3.6, 2.8, 16.0, 7, 5), s, 0, DEEP)
    out += [move(turn(o, 180), (0, Y0, 0)) for o in net(3, 6.1, 9.6, 5, 11)]
    for k in range(8): a = math.radians(45 * k + 22.5); out += [move(turn(o, math.degrees(a)), (A * math.sin(a), A * math.cos(a), 0)) for o in net(1.35, 3.6, DR0 + 1.7, 2, 6)]
    for d in (-36, 0, 36): a = math.radians(d); out += [move(turn(o, d), (A * math.sin(a), A + DEEP + A * math.cos(a), 0)) for o in net(1.6, 4.9, 8.6, 3, 9)]
    return out
