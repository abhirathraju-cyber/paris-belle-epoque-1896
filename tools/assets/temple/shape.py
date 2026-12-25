"""Temple du Marais, inside: the building. Drawn flat and bent round its plan.
Blender frame: origin in the middle of the round room, floor z = 0, +Y towards the chancel (walking in), +X to the right. Sizes: docs/TEMPLE.md.
Flat frame: x along the wall (right as one faces it), y into the wall (minus = standing out), z up."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(__file__), '../street')); from lib import *; import lib
R = 6.4; TH = .9; HA = 2.4; SPR = 5.8; WALL = 10.7; BAY = R * pi / 4; ST = (.66, .59, .46); ST2 = (.70, .63, .50); OAK = '#6b4424'; DK = '#452a18'
def cuts(o, sx=.24, sz=.6):
    """slice so that it can bend"""
    bm = bmesh.new(); bm.from_mesh(o.data); xs = [v.co.x for v in bm.verts]; zs = [v.co.z for v in bm.verts]
    for a, lo, hi, s in ((0, min(xs), max(xs), sx), (2, min(zs), max(zs), sz)):
        if not s: continue
        n = int((hi - lo) / s) + 1
        for i in range(1, n): c = [0, 0, 0]; c[a] = lo + (hi - lo) * i / n; d = [0, 0, 0]; d[a] = 1; bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=c, plane_no=d, dist=1e-4)
    bm.to_mesh(o.data); bm.free(); return o
def drop(o, fn):
    """take away faces nobody can see: fn(points) true"""
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.delete(bm, geom=[f for f in bm.faces if fn([v.co for v in f.verts])], context='FACES'); bm.to_mesh(o.data); bm.free(); return o
def wrap(o, f):
    _boxuv_keep(o); [setattr(v, 'co', f(v.co)) for v in o.data.vertices]; o.data.update(); return sharp(o, 32)
def _boxuv_keep(o): lib._boxuv(o.data)
def ring(p, r=R): a = p.x / r; q = r + p.y; return Vector((q * math.sin(a), q * math.cos(a), p.z))
class Oval:
    """wall round an oval: x = 0 at the back, arc length to the right"""
    def __init__(s, a, b, cy, z0=0): s.a, s.b, s.cy = a, b, cy; T = np.linspace(-pi, pi, 4001); P = np.stack([a * np.sin(T), cy + b * np.cos(T)], 1); L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); s.T, s.L = T, L - L[2000]
    def t(s, u): return float(np.interp(u, s.L, s.T))
    def u(s, t): return float(np.interp(t, s.T, s.L))
    def __call__(s, p): t = s.t(p.x); n = Vector((math.sin(t) / s.a, math.cos(t) / s.b)).normalized(); return Vector((s.a * math.sin(t) + n.x * p.y, s.cy + s.b * math.cos(t) + n.y * p.y, p.z))
RD, HD, ZD = 6.2, 5.8, 10.75
_t = np.linspace(0, 1.3, 600); _s = np.concatenate([[0], np.cumsum(np.hypot(np.diff(RD * np.cos(_t)), np.diff(HD * np.sin(_t))))]); SMAX = float(np.interp(math.acos(1.8 / RD), _t, _s))
def cap(p): t = float(np.interp(p.z, _s, _t)); a = p.x / RD; n = Vector((math.cos(t) / RD, math.sin(t) / HD)).normalized(); r = RD * math.cos(t) + n.x * p.y; return Vector((r * math.sin(a), r * math.cos(a), ZD + HD * math.sin(t) + n.y * p.y))
arc = lambda cx, cz, r, a0, a1, n: [(cx + r * math.cos(a0 + (a1 - a0) * i / n), cz + r * math.sin(a0 + (a1 - a0) * i / n)) for i in range(n + 1)]
def arched(cx, w, z0, spring, rise=None, n=14): h = w / 2; k = (rise or h) / h; return [(cx - h, z0), (cx + h, z0)] + [(x, spring + (z - spring) * k) for x, z in arc(cx, spring, h, 0, pi, n)]
def bar(path, w, d, mat='stone', t=ST2, closed=False, prof=None):
    """moulded band along a path in the wall's face (x, z), w wide outwards, standing d out"""
    n = len(path); prof = prof or [(0, 0), (0, .45), (.12, .5), (.18, .8), (.55, .85), (.62, 1), (.92, 1), (1, .8), (1, 0)]; V, F = [], []; m = len(prof)
    for i in range(n):
        p = Vector(path[i]); a = (p - Vector(path[i - 1])).normalized() if (i or closed) else None; b = (Vector(path[(i + 1) % n]) - p).normalized() if (i < n - 1 or closed) else None; a = a or b; b = b or a; na, nb = Vector((a.y, -a.x)), Vector((b.y, -b.x)); q = (na + nb).normalized(); q /= max(.3, q.dot(na))
        for o_, h in prof: V.append((p.x + q.x * o_ * w, -h * d, p.y + q.y * o_ * w))
    for i in range(n if closed else n - 1):
        j = (i + 1) % n
        for k in range(m - 1): F.append((i * m + k, i * m + k + 1, j * m + k + 1, j * m + k))
    return sharp(mesh(V, F, mat, t), 32)
def block(x, z, w, h, d, mat='stone', t=ST2, b=.012): return box(w, d, h, (x, -d / 2, z), mat, t, b)
def turn(o, deg): return move(o, (0, 0, 0), (0, 0, -math.radians(deg)))
def around(make, degs): out = []; [out.append(turn(p, d)) for d in degs for p in lib._flat([make()])]; return out
# ---------------------------------------------------------------- great surfaces: their light goes into pictures
def rotunda():
    out = []; e = BAY; q0 = arc(e, SPR, HA, pi, pi / 2, 14); q1 = arc(-e, SPR, HA, pi / 2, 0, 14)
    line = [(-e + HA, 0), (e - HA, 0)] + q0 + [(e, WALL), (-e, WALL)] + q1
    for a in (45, 135, 225, 315):
        o = prism([(x, z) for x, z in line], TH, 'stone', ST, 0, (0, TH / 2, 0), holes=[arched(0, 1.5, .16, 2.65), arched(0, 1.4, 5.55, 7.75, .22, 8)]); cuts(o); drop(o, lambda P: min(p.y for p in P) > TH - .01 or max(p.z for p in P) < .001 or min(p.z for p in P) > WALL - .01 or (abs(P[0].x) > e - .01 and max(abs(p.x) for p in P) - min(abs(p.x) for p in P) < .01 and all(p.z > SPR + HA - .01 for p in P))); out.append(turn(wrap(o, ring), a))
    return out
def dome():
    out = []; e = RD * pi / 4
    for a in (0, 90, 180, 270):
        o = prism([(-e, 0), (e, 0), (e, SMAX), (-e, SMAX)], .7, 'stone', ST, 0, (0, .35, 0), holes=[arched(0, 1.6, .22, 2.1, .62, 12)]); cuts(o, .3, .3); drop(o, lambda P: min(p.y for p in P) > .69 or max(p.z for p in P) < .001 or min(p.z for p in P) > SMAX - .001 or min(p.x for p in P) > e - .001 or max(p.x for p in P) < -e + .001); out.append(turn(wrap(o, cap), a))
    top = ZD + HD * math.sin(math.acos(1.8 / RD)); cone = lathe([(1.8, top), (1.8, top + .45), (1.62, top + .5), (1.5, top + 1.1), (1.25, top + 1.6), (1.0, top + 1.85), (1.0, top + 2.0), (.92, top + 2.05), (.92, top + 3.9), (.6, top + 4.3), (0, top + 4.45)], 48, 'stone', (.5, .47, .41)); cone.data.flip_normals(); out.append(cone); return out
def entablature():
    A = [(R + .1, 8.88), (R - .16, 8.88), (R - .16, 9.05), (R - .19, 9.07), (R - .19, 9.26), (R - .26, 9.33), (R - .26, 9.38), (R - .17, 9.4), (R - .17, 9.86), (R - .22, 9.9), (R - .27, 9.96), (R - .27, 10.12), (R - .34, 10.14), (R - .34, 10.34), (R - .84, 10.34), (R - .84, 10.46), (R - .92, 10.56), (R - .92, 10.62), (R - .7, 10.68), (R - .15, 10.76)]
    o = lathe(A, 144, 'stone', ST2, deg=25); o.data.flip_normals(); return [o]
def shell(ov, z0, z1, H, hole=None, holes=(), front=6.9, mat=ST, rho=0):
    """oval room: wall from z0 to z1, a dome H high over it, open towards the round room"""
    T = pi - math.asin(min(1, 2.46 / ov.a)); U = ov.u(T); o = prism([(-U, z0), (U, z0), (U, z1), (-U, z1)], .55, 'stone', mat, 0, (0, .275, 0), holes=holes); cuts(o, .2, .7); drop(o, lambda P: min(p.y for p in P) > .54 or max(p.z for p in P) < z0 + .001 or min(p.z for p in P) > z1 - .001); out = [wrap(o, ov)]
    t1 = math.acos(rho) if rho else pi / 2; n = 18; d = lathe([(math.cos(t1 * i / n), math.sin(t1 * i / n)) for i in range(n + 1)], 72, 'stone', mat, deg=180); d.data.flip_normals(); bend(d, lambda v: Vector((v.x * ov.a, ov.cy + v.y * ov.b, z1 + v.z * H)))
    bm = bmesh.new(); bm.from_mesh(d.data); bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, front, 0), plane_no=(0, -1, 0), clear_outer=True); bm.to_mesh(d.data); bm.free(); out.append(d); return out
CH = Oval(4.25, 3.6, 9.8); CP = Oval(3.1, 1.9, 8.0); CZ, PZ = .75, .45; CH_H, CP_H = 4.2, 3.5
def chancel():
    k = CH.u(.98); w = lambda c: arched(c, 1.25, CZ + 2.35, CZ + 4.3, .16, 8); out = shell(CH, CZ, 5.9, CH_H, holes=[w(-k), w(k)], rho=.52); z = 5.9 + CH_H * math.sin(math.acos(.52)); f = lambda k: lambda v: Vector((v.x * CH.a, CH.cy + v.y * CH.b, v.z))
    # hidden light over the oval opening, painted sky above it
    u = lathe([(.52, z), (.52, z + .16), (.70, z + .22), (.72, z + 1.25)], 72, 'stone', ST, deg=30); u.data.flip_normals(); bend(u, f(1)); s = lathe([(.72 * math.cos(pi / 2 * i / 8), z + 1.25 + .75 * math.sin(pi / 2 * i / 8)) for i in range(9)], 64, 'stone', (.6, .52, .36), deg=180); s.data.flip_normals(); bend(s, f(1))
    paintfn(s, lambda c, k: tuple(np.array((.62, .50, .30)) * (1 - g) + np.array((.40, .47, .50)) * g for g in [min(1, max(0, (fbm(c, .9) - .4) * 4))])[0]); return out + [u, s] + plate(0)
def plate(a):
    """closes the gap between a great arch and the oval behind it"""
    o = prism([(-3.6, 0), (3.6, 0), (3.6, 9.4), (-3.6, 9.4)], .3, 'stone', ST, 0, (0, 7.02, 0), holes=[[(-HA, .001), (HA, .001)] + arc(0, SPR, HA, 0, pi, 32)]); return [turn(cuts(o, .4, .7), a)]
def chapel(a): return plate(a) + [turn(o, a) for o in shell(CP, PZ, 5.6, CP_H, holes=[arched(0, 1.15, 4.0, 5.2, .2, 8)])]
def slab(poly, z0, z1, mat='flag', t=(.55, .51, .43), b=.012):
    o = prism([(x, -y) for x, y in poly], z1 - z0, mat, t, b); bend(o, lambda v: Vector((v.x, -v.z, v.y))); o.data.flip_normals() if False else None; bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); bm.to_mesh(o.data); bm.free(); return move(o, (0, 0, (z0 + z1) / 2))
def steps(n, rise, tread, w=2.9, back=7.4):
    out = []
    for i in range(n):
        e = (n - i) * tread; X = np.linspace(-w, w, 41); front = [(x, math.sqrt(R * R - x * x) + .25 - (e + .25) * (1 - abs(x / w) ** 5) * (1 - .22 * math.cos(x / w * pi * 1.0) * .5)) for x in X]; W = HA - .0; back_ = [(w, 6.0), (W + .1, 6.05), (W + .1, back), (-W - .1, back), (-W - .1, 6.05), (-w, 6.0)] if False else [(HA + .08, back), (-HA - .08, back)]
        f = [(x, y) for x, y in front if abs(x) <= HA + .32]; out.append(slab(f + back_, rise * i, rise * (i + 1)))
    return out
def floors():
    d = lathe([(0, 0), (2.4, 0), (4.8, 0), (7.3, 0)], 64, 'flag', (.52, .48, .41), deg=180); d.data.uv_layers.remove(d.data.uv_layers[0]); (d.data.polygons[0].normal.z < 0) and d.data.flip_normals()
    out = [d, box(5.2, 6, .1, (0, -9.6, -.1), 'flag', (.52, .48, .41), 0)]
    for ov, z, a in ((CH, CZ, 0), (CP, PZ, 90), (CP, PZ, 270)): P = [ov(Vector((u, .02, 0))) for u in np.linspace(-ov.u(pi - math.asin(2.44 / ov.a)), ov.u(pi - math.asin(2.44 / ov.a)), 60)]; out.append(turn(slab([(p.x, p.y) for p in P], z - .1, z, 'flag' if a else 'parquet', (.5, .46, .39) if a else (.30, .18, .09), 0), a))
    out += steps(5, .15, .3); [out.append(turn(s, a)) for a in (90, 270) for s in steps(3, .15, .28)]; return out
def porch():
    """vestibule under the organ loft"""
    X, Y0, Y1 = 2.5, -6.5, -11.8; P = (.60, .50, .32); out = [box(.3, 5.4, SPR, (s * (X + .15), (Y0 + Y1) / 2, 0), 'stone', P, 0) for s in (-1, 1)]; out += [prism([(-X, 0), (X, 0), (X, 8.4), (-X, 8.4)], .3, 'stone', P, 0, (0, Y1 - .15, 0), holes=[[(-.95, .001), (.95, .001), (.95, 3.55), (-.95, 3.55)]])]
    v = [(X * math.cos(pi * i / 24), y, SPR + X * math.sin(pi * i / 24)) for y in np.linspace(Y1, Y0 + .1, 7) for i in range(25)]; out.append(mesh(v, [(j * 25 + i, j * 25 + i + 1, j * 25 + i + 26, j * 25 + i + 25) for j in range(6) for i in range(24)], 'stone', ST)); out[-1].data.flip_normals() if out[-1].data.polygons[70].normal.z > 0 else None
    # loft floor, bowed out into the room
    f = [(x, -5.75 - .55 * (x / X) ** 2) for x in np.linspace(-HA + .02, HA - .02, 25)]; out.append(slab([(X, Y1), (HA - .02, Y1)][:1] + [(-X, Y1)] + f, 3.95, 4.0, 'plasterwork', (.62, .53, .36), 0)); out.append(slab([(X, Y1), (-X, Y1)] + f, 4.32, 4.36, 'parquet', (.26, .15, .08), 0)); return out
