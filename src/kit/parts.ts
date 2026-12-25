/** Prototypes for instanced parts. A trailing R on the kind = the mirror image ('leafR:3:60:200'). `partMesh(name)` is memoised and pure. Names carry their size: 'leaf:4:55:230' = 4 rows, 55 x 230 cm. */
import { B, type Rand } from './mesh.ts';
import type { Mat, Mesh, P2, V3 } from './types.ts';

const cache = new Map<string, Mesh>();
export function partMesh(name: string): Mesh {
  let m = cache.get(name); if (m) return m;
  const [k, ...a] = name.split(':'), n = a.map(Number), R = k.endsWith('R'), f = PARTS[R ? k.slice(0, -1) : k]; if (!f) throw new Error('no part ' + name);
  const b = new B(); b.use('iron'); b.dirt = (_p, q) => (q[1] < -0.6 ? 0.7 : 1); f(b, n); b.mat = [...b.bufs.keys()][0]; m = b.finish()[0]; if (R) { for (let i = 0; i < m.position.length; i += 3) { m.position[i] *= -1; m.normal[i] *= -1; } for (let i = 0; i < m.index.length; i += 3) { const t = m.index[i]; m.index[i] = m.index[i + 1]; m.index[i + 1] = t; } } cache.set(name, m); return m;
}
/** The same part as it throws its shadow: no chamfers, bars as flat ribbons, round things with few sides, slats and panes left out. Only the outline counts there. */
class Outline extends B {
  box(x0: number, y0: number, z0: number, x1: number, y1: number, z1: number, _e = 0, skip = 'k') { return super.box(x0, y0, z0, x1, y1, z1, 0, skip); }
  lathe(prof: P2[], seg = 8, ...r: any[]) { return (super.lathe as any)(prof, Math.min(seg, 6), ...r); }
  rod(a: V3, c: V3, r: number, seg = 5) { return super.rod(a, c, r, Math.min(seg, 3)); }
  bar(p: P2[], w: number, d: number, z = 0, closed = false) { const q = p.length > 7 ? p.filter((_, i) => i % 2 === 0 || (!closed && i === p.length - 1)) : p, m = z + d / 2; for (let i = 0; i < q.length - (closed ? 0 : 1); i++) { const a = q[i], c = q[(i + 1) % q.length], l = Math.hypot(c[0] - a[0], c[1] - a[1]) || 1, x = (c[1] - a[1]) / l * w / 2, y = -(c[0] - a[0]) / l * w / 2; this.quad([a[0] - x, a[1] - y, m], [a[0] + x, a[1] + y, m], [c[0] + x, c[1] + y, m], [c[0] - x, c[1] - y, m]); } return this; }
}
const flat = (b: B, x0: number, y0: number, x1: number, y1: number, z: number) => b.quad([x0, y0, z], [x1, y0, z], [x1, y1, z], [x0, y1, z]);
const SHADES: Record<string, (b: B, n: number[]) => void> = {
  rail(b, [k, W, H]) { if (k !== 6) return rail(b, [k, W, H]); const w = W / 100, h = H / 100, n = Math.max(3, Math.round(w / .12)); flat(b, 0, h - .035, w, h - .005, 0); for (let i = 0; i < n; i++) { const x = (i + .5) * w / n; flat(b, x - .012, .07, x + .012, h - .02, 0); } },
  leaf(b, [rows, W, H, how = 0]) { if (how & 2) return; const w = W / 100, h = H / 100, s = .052, z = -.03; flat(b, 0, 0, s, h, z); flat(b, w - s, 0, w, h, z); flat(b, s, h - .06, w - s, h, z); flat(b, s, 0, w - s, .16, z); for (let i = 1; i < rows; i++) { const y = .16 + (h - .22) * i / rows; flat(b, s, y - .013, w - s, y + .013, z); } },
  /** closed, and on the side away from the street, so that no slat stands behind it */ shutter(b, [W, H, how = 0]) { flat(b, 0, 0, W / 100, H / 100, how & 4 ? .033 : .001); },
  folded(b, [H]) { b.box(0, .01, -.19, .052, H / 100, -.006, 0, 'kb'); },
  console(b) { b.slab([[0, 0], [.2, .05], [.2, .36], [.68, .5], [.97, .7], [1, 1], [0, 1]], -.5, .5, false); },
  pot(b, [k]) { b.lathe(k === 1 ? [[.12, 0], [.11, .35]] : k === 2 ? [[.11, 0], [.1, .71]] : [[.12, 0], [.095, .5]], 5); },
  /** half the leaves, larger, one face each */ plant(b, [k]) { let s = 7 + k * 13; const r = () => { s = (s * 16807) % 2147483647; return s / 2147483647; }; for (let i = 0; i < 35; i++) { const a = r() * 6.28, h = r() * (k === 1 ? .42 : .26), R = (k === 2 ? .2 : .13) * Math.sqrt(r()) * (1 - h * .6), l = .045 + r() * .04, y = .02 + (k === 2 ? -h * .9 : h); b.at(Math.cos(a) * R, y, Math.sin(a) * R, a + r(), () => { b.poly([[-l * .45, 0, 0], [0, -l, .01], [l * .45, 0, 0], [0, l, .02]]); }, -.7 + r() * 1.2); } },
  modillion(b) { b.slab([[0, .1], [.3, .02], [1, .5], [1.06, 1], [0, 1]], -.45, .45, false); },
};
const shades = new Map<string, Mesh>();
export function shadeMesh(name: string): Mesh { let m = shades.get(name); if (m) return m; const [k, ...a] = name.split(':'), n = a.map(Number), R = k.endsWith('R'), c = R ? k.slice(0, -1) : k, b = new Outline(); b.use('iron'); b.dirt = () => 1; (SHADES[c] ?? PARTS[c])(b, n); b.mat = [...b.bufs.keys()][0]; m = b.finish()[0] ?? { material: 'iron', position: new Float32Array(0), normal: new Float32Array(0), uv: new Float32Array(0), color: new Uint8Array(0), index: new Uint32Array(0) } as Mesh; const full = partMesh(name); if (m.index.length >= full.index.length) m = full; else if (R) for (let i = 0; i < m.position.length; i += 3) m.position[i] *= -1; shades.set(name, m); return m; }
const q5 = (v: number, s: number) => Math.max(s, Math.round(v / s) * s);
/** put a part whose name holds its size: nearest standard size, then scaled to fit exactly */
export function fit(b: B, kind: string, pre: string, mat: Mat, w: number, h: number, x: number, y: number, z: number, yaw: number, tint: V3, a?: number, qw = 10, qh = 25, /** last number of the name: see leaf and shutter */ how = 0) {
  const W = q5(w * 100, qw), H = q5(h * 100, qh); b.put(`${kind}:${pre}${pre ? ':' : ''}${W}:${H}${how ? ':' + how : ''}`, mat, x, y, z, yaw, [w * 100 / W, h * 100 / H, 1], tint, a);
}
/** Archimedean scroll from the outside in */
export function scroll(cx: number, cy: number, r0: number, r1: number, a0: number, turns: number, n = 16): P2[] { return Array.from({ length: n + 1 }, (_, i) => { const t = i / n, a = a0 + turns * Math.PI * 2 * t, r = r0 + (r1 - r0) * Math.pow(t, 0.8); return [cx + Math.cos(a) * r, cy + Math.sin(a) * r] as P2; }); }
const ring = (x: number, y: number, r: number, n = 12): P2[] => Array.from({ length: n }, (_, i) => [x + Math.cos(i / n * 6.2832) * r, y + Math.sin(i / n * 6.2832) * r] as P2);
const mir = (p: P2[], w: number): P2[] => p.map(([x, y]) => [w - x, y] as P2).reverse();

export const RAILS = 7;
/** one unit of railing, w x h metres, from x=0, y=0; the handrail is not included */
function rail(b: B, [k, W, H]: number[]) {
  const w = W / 100, h = H / 100, c = w / 2, T = 0.014, D = 0.014, bar = (p: P2[], t = T, d = D, cl = false) => b.bar(p, t, d, -d / 2, cl, false, true);
  const lo = 0.07, hi = h - 0.02; bar([[0, lo], [w, lo]], 0.022, 0.018);
  const both = (p: P2[], t = T * 0.8, d = D * 0.8) => { bar(p, t, d); bar(mir(p, w), t, d); };
  if (k === 0) { // plain bars with a row of rings
    const n = Math.max(3, Math.round(w / 0.11)), y1 = hi - 0.11; bar([[0, y1], [w, y1]], 0.018, 0.016); bar([[0, hi], [w, hi]], 0.018, 0.016);
    for (let i = 0; i < n; i++) { const x = (i + 0.5) * w / n; bar([[x, 0], [x, y1]]); bar(ring(x, (y1 + hi) / 2, 0.046, 10), 0.01, 0.012, true); }
  } else if (k === 1) { // Restoration: lozenges with a rosette
    const y0 = lo + 0.12, y1 = hi - 0.12; bar([[0, y0], [w, y0]], 0.014); bar([[0, y1], [w, y1]], 0.014); bar([[0, hi], [w, hi]], 0.02, 0.018); bar([[0, 0], [0, hi]], 0.02, 0.018);
    bar([[0, y0], [c, (y0 + y1) / 2], [0, y1]]); bar([[w, y0], [c, (y0 + y1) / 2], [w, y1]]); bar([[c, y0], [c, y1]]); bar(ring(c, (y0 + y1) / 2, 0.05), 0.02, 0.026, true); b.at(c, (y0 + y1) / 2, 0, 0, () => b.box(-0.02, -0.02, -0.016, 0.02, 0.02, 0.016, 0.008, ''));
    const n = Math.max(2, Math.round(w / 0.12)); for (let i = 0; i < n; i++) { const x = (i + 0.5) * w / n; bar(ring(x, (y1 + hi) / 2, 0.045, 10), 0.01, 0.012, true); bar(ring(x, (y0 + lo) / 2, 0.045, 10), 0.01, 0.012, true); }
  } else if (k === 2) { // Second Empire casting: dense paired scrolls, palmette, border
    const y1 = hi - 0.13; bar([[0, y1], [w, y1]], 0.02, 0.02); bar([[0, hi], [w, hi]], 0.02, 0.02); bar([[0, 0], [0, hi]], 0.024, 0.022);
    const m = (lo + y1) / 2, r = Math.min(c * 0.46, (y1 - lo) * 0.24);
    both(scroll(c - r * 0.98, m + r * 0.95, r * 0.95, r * 0.18, -Math.PI / 2, 1.4, 9), 0.022, 0.02); both(scroll(c - r * 0.98, m - r * 0.95, r * 0.95, r * 0.18, Math.PI / 2, -1.4, 9), 0.022, 0.02);
    for (const s of [1, -1]) { for (const a of [-0.7, 0, 0.7]) { const L = (y1 - lo) * 0.2 * (1 - Math.abs(a) * 0.35), x = c + Math.sin(a) * L, y = m + s * Math.cos(a) * L; bar([[c, m], [(c + x) / 2 + Math.sin(a) * 0.012, (m + y) / 2], [x, y]], 0.016, 0.02); } bar([[c, m + s * (y1 - lo) * 0.2], [c, s > 0 ? y1 : lo]], 0.012); }
    bar(ring(c, m, 0.036), 0.022, 0.032, true);
    both([[c * 0.06, lo], [c * 0.2, lo + 0.08], [c * 0.1, m - 0.05], [c * 0.02, m]], 0.014); both([[c * 0.02, m], [c * 0.1, m + 0.05], [c * 0.2, y1 - 0.08], [c * 0.06, y1]], 0.014);
    const n = Math.max(3, Math.round(w / 0.09)); for (let i = 0; i < n; i++) { const x = (i + 0.5) * w / n; bar([[x - 0.028, y1 + 0.015], [x, hi - 0.012], [x + 0.028, y1 + 0.015]], 0.01, 0.014); }
  } else if (k === 3) { // eighteenth-century wrought work: standing S scrolls
    bar([[0, hi], [w, hi]], 0.02, 0.018); bar([[0, 0], [0, hi]], 0.02, 0.018); const m = (lo + hi) / 2, r = Math.min(c * 0.5, (hi - lo) * 0.26);
    const a = scroll(c - r * 0.55, hi - r - 0.02, r, r * 0.16, Math.PI * 0.95, -1.35, 20), d = scroll(c - r * 0.55, lo + r + 0.02, r, r * 0.16, -Math.PI * 0.95, 1.35, 20);
    both(a, 0.016, 0.02); both(d, 0.016, 0.02); both([a[0], [c - r * 1.35, m], d[0]], 0.016, 0.02); bar([[c, lo], [c, hi]], 0.012); bar(ring(c, m, 0.05), 0.016, 0.022, true);
  } else if (k === 4) { // Directory arrows and circles
    const n = Math.max(2, Math.round(w / 0.16)), y1 = hi - 0.02; bar([[0, y1], [w, y1]], 0.02, 0.018); bar([[0, lo + 0.13], [w, lo + 0.13]], 0.014);
    for (let i = 0; i < n; i++) { const x = (i + 0.5) * w / n; bar([[x, 0], [x, y1]], 0.013); bar([[x - 0.03, y1 - 0.16], [x, y1 - 0.06], [x + 0.03, y1 - 0.16]], 0.012); bar(ring(x + w / n / 2, lo + 0.065, 0.055, 10), 0.01, 0.012, true); if (i < n) bar([[x, lo + 0.13], [x + w / n / 2, lo + 0.3], [x + w / n, lo + 0.13]].filter((p) => p[0] <= w + 1e-6) as P2[], 0.011); }
  } else if (k === 5) { // late cast panel: gothic-ish loops
    const n = Math.max(2, Math.round(w / 0.14)), s = w / n, y1 = hi - 0.1; bar([[0, y1], [w, y1]], 0.016); bar([[0, hi], [w, hi]], 0.02, 0.018);
    for (let i = 0; i < n; i++) { const x = i * s; bar([[x, 0], [x, hi]], 0.014); bar([[x, y1 - 0.17], [x + s * 0.12, y1 - 0.08], [x + s / 2, y1 - 0.01], [x + s * 0.88, y1 - 0.08], [x + s, y1 - 0.17]], 0.012); const v = lo + (y1 - lo) * 0.3; bar(scroll(x + s / 2, v + 0.03, s * 0.36, 0.01, -Math.PI / 2, 1.4, 14), 0.011); bar([[x + s / 2, v + s * 0.36 + 0.04], [x + s / 2, y1 - 0.08]], 0.011); bar(ring(x + s / 2, (y1 + hi) / 2, 0.034, 8), 0.01, 0.012, true); }
  } else { // far version: bars as plain strips
    const n = Math.max(3, Math.round(w / 0.12)); bar([[0, hi], [w, hi]], 0.03, 0.02); for (let i = 0; i < n; i++) { const x = (i + 0.5) * w / n; b.quad([x - 0.012, lo, 0], [x + 0.012, lo, 0], [x + 0.012, hi, 0], [x - 0.012, hi, 0]); b.quad([x + 0.012, lo, 0], [x - 0.012, lo, 0], [x - 0.012, hi, 0], [x + 0.012, hi, 0]); }
  }
}
const PARTS: Record<string, (b: B, n: number[]) => void> = {
  rail,
  /** casement leaf: rows, w, h (cm). Hinge at x=0, room side -z. how: 1 = without chamfers, 2 = shut, so no shadow of its own */
  leaf(b, [rows, W, H, how = 0]) {
    b.use('paintedWood'); b.sharp = !!(how & 1); const w = W / 100, h = H / 100, s = 0.052, z0 = -0.045, bot = 0.16, bead = 0.012;
    b.box(0, 0, z0, s, h, 0, 0.006, ''); b.box(w - s, 0, z0, w, h, 0, 0.006, ''); b.box(s, h - 0.06, z0, w - s, h, 0, 0.004, 'lr'); b.box(s, 0, z0, w - s, bot, 0, 0.004, 'lr'); b.box(s + 0.03, 0.035, 0, w - s - 0.03, bot - 0.03, 0.007, 0.005);
    b.sweep([[0.002, 0], [0.034, 0.004], [0.036, 0.016], [0.016, 0.05], [0.0, 0.062]], 0, w, { y: 0.004 }); // weather bar
    const g0 = bot, g1 = h - 0.06; for (let i = 1; i < rows; i++) { const y = g0 + (g1 - g0) * i / rows; b.box(s, y - 0.013, -0.036, w - s, y + 0.013, -0.004, bead * 0.6, 'lr'); }
  },
  /** louvred shutter leaf, hinge at x=0, faces +z. how: 1 = without chamfers, 2 = shut: its back is towards the pane and left out, 4 = open and flat on the wall: its front is left out, since an open leaf shows its back to the street */
  shutter(b, [W, H, how = 0]) {
    b.use('paintedWood'); b.sharp = !!(how & 1); const w = W / 100, h = H / 100, s = 0.065, t = 0.034, mid = h * 0.42;
    b.box(0, 0, 0, s, h, t, 0.004, ''); b.box(w - s, 0, 0, w, h, t, 0.004, ''); for (const [y, k] of [[0, 0.11], [mid, 0.09], [h - 0.08, 0.08]]) b.box(s, y, 0, w - s, y + k, t, 0.004, 'lr');
    for (const [a, c] of [[0.11, mid], [mid + 0.09, h - 0.08]]) { const n = Math.round((c - a) / 0.043), p = (c - a) / n; for (let i = 0; i < n; i++) { const y = a + i * p; if (!(how & 4)) { const N: V3 = [0, 0.55, 0.83], e = 0.5, q = [b.v([s, y - 0.004, t - 0.003], N, undefined, 1), b.v([w - s, y - 0.004, t - 0.003], N, undefined, 1)]; b.use('paintedWood', [e * 0.2, e * 0.2, e * 0.2]); q.push(b.v([w - s, y + p * 0.98, 0.004], N, undefined, 0.1), b.v([s, y + p * 0.98, 0.004], N, undefined, 0.1)); b.use('paintedWood', [0.8, 0.8, 0.8]); b.tri(q[0], q[1], q[2]); b.tri(q[0], q[2], q[3]); } if (how & 4) b.use('paintedWood', [0.8, 0.8, 0.8]); else b.poly([[s, y - 0.004, t - 0.003], [s, y - 0.012, t - 0.007], [w - s, y - 0.012, t - 0.007], [w - s, y - 0.004, t - 0.003]], undefined, 0.9); if (how & 2) continue; const n: V3 = [0, -0.55, -0.83], k = [b.v([w - s, y - 0.012, t - 0.007], n, undefined, 0.12), b.v([s, y - 0.012, t - 0.007], n, undefined, 0.12), b.v([s, y + p * 0.72, 0.002], n, undefined, 0.85), b.v([w - s, y + p * 0.72, 0.002], n, undefined, 0.85)]; b.tri(k[0], k[1], k[2]); b.tri(k[0], k[2], k[3]); b.poly([[w - s, y + p * 0.72, 0.002], [s, y + p * 0.72, 0.002], [s, y + p * 0.98, 0.004], [w - s, y + p * 0.98, 0.004]], undefined, 1); } }
  },
  /** iron or wooden shutters folded in the reveal: a pack of narrow leaves seen edge on */
  folded(b, [H]) { b.use('paintedWood'); const h = H / 100; for (let i = 0; i < 3; i++) { const x = i * 0.02; b.box(x, 0.01, -0.19, x + 0.012, h, -0.006 * i, 0.003, ''); } const n = Math.round(h / 0.09); for (let i = 0; i < n; i++) b.quad([0.062, 0.05 + i * 0.09, -0.035], [0.062, 0.05 + i * 0.09, -0.17], [0.05, 0.12 + i * 0.09, -0.17], [0.05, 0.12 + i * 0.09, -0.035]); },
  /** chimney pot (mitron) */
  pot(b, [k]) { b.use('terracotta'); if (k === 3) { b.lathe([[0.125, 0], [0.105, 0.5], [0.06, 0.47]], 6); return; } /* never nearer than the height of a house */ b.lathe(k === 0 ? [[0.13, 0], [0.13, 0.04], [0.1, 0.07], [0.09, 0.42], [0.11, 0.46], [0.085, 0.5], [0.075, 0.35]] : k === 1 ? [[0.12, 0], [0.115, 0.28], [0.13, 0.32], [0.1, 0.35], [0.09, 0.2]] : [[0.11, 0], [0.1, 0.62], [0.12, 0.68], [0.09, 0.71], [0.085, 0.5]], 8); },
  /** sheet-iron cowl */
  cowl(b, [k]) { b.use('zinc'); if (k === 1) { b.lathe([[0.09, 0], [0.09, 1.02]], 5); b.at(0, 1.1, 0, 0, () => b.lathe([[0.17, 0], [0, 0.1]], 5)); return; } b.lathe([[0.1, 0], [0.085, 0.06], [0.085, 0.95], [0.1, 0.96], [0.1, 0.99], [0.08, 1]], 8); b.at(0, 1.12, 0, 0, () => b.lathe([[0.17, 0], [0.16, 0.01], [0.0, 0.1]], 8)); for (const a of [0, 2.1, 4.2]) b.rod([Math.cos(a) * 0.085, 0.95, Math.sin(a) * 0.085], [Math.cos(a) * 0.14, 1.13, Math.sin(a) * 0.14], 0.007, 3); },
  /** stone console: 1 m unit box scaled: width x 1, drop y 1, depth z 1. profile S scroll */
  console(b) {
    b.use('limestone'); const o: P2[] = [[0, 0]]; const S = (pts: P2[]) => o.push(...pts);
    S([[0.1, 0.0], [0.17, 0.05], [0.2, 0.14], [0.17, 0.24], [0.2, 0.36], [0.33, 0.47], [0.52, 0.52], [0.68, 0.5], [0.78, 0.53], [0.9, 0.6], [0.97, 0.7], [0.97, 0.8], [0.93, 0.88], [1, 0.9], [1, 1], [0, 1]]); b.slab(o, -0.5, 0.5, false);
    const c: P2[] = o.slice(1, -3).map(([z, y]) => [z + 0.045, y - 0.012]); b.slab([[0, 0.02], ...c, [0, 0.9]], -0.2, 0.2, false); // raised centre leaf
    for (const s of [-1, 1]) { b.at(s * 0.5, 0.71, 0.77, s * Math.PI / 2, () => b.lathe([[0.17, 0]], 3)); }
    for (const s of [-1, 1]) b.at(s * 0.5, 0.7, 0.76, 0, () => { const g = scroll(0, 0, 0.16, 0.03, 0, 1.6, 18); for (let i = 0; i < g.length - 1; i++) { const p = g[i], q = g[i + 1]; const A: V3 = [0, p[1], p[0]], C: V3 = [0, q[1], q[0]], k = 0.86, t = s * 0.06; const v: V3[] = [[t, A[1], A[2]], [t, C[1], C[2]], [t, C[1] * k, C[2] * k], [t, A[1] * k, A[2] * k]]; b.poly(s > 0 ? v.reverse() : v); b.poly(s > 0 ? [[0, A[1], A[2]], [t, A[1], A[2]], [t, C[1], C[2]], [0, C[1], C[2]]] : [[0, C[1], C[2]], [t, C[1], C[2]], [t, A[1], A[2]], [0, A[1], A[2]]]); } });
  },
  /** modillion under a cornice: unit box */
  modillion(b) { b.use('limestone'); b.slab([[0, 0.12], [0.12, 0], [0.3, 0.02], [0.42, 0.2], [0.7, 0.36], [0.92, 0.42], [1, 0.55], [1, 0.8], [0, 0.8]], -0.42, 0.42, false); b.box(-0.5, 0.8, 0, 0.5, 1, 1.06, 0.03); },
  baluster(b) { b.use('limestone'); b.lathe([[0.075, 0], [0.075, 0.05], [0.05, 0.07], [0.06, 0.12], [0.085, 0.22], [0.08, 0.3], [0.045, 0.45], [0.038, 0.54], [0.055, 0.57], [0.045, 0.6], [0.07, 0.64], [0.07, 0.7]], 10); },
  flowerpot(b) { b.use('terracotta'); b.lathe([[0.06, 0], [0.085, 0.13], [0.095, 0.13], [0.095, 0.165], [0.08, 0.165], [0.075, 0.14], [0, 0.14]], 10); },
  /** leaves and small flowers: k = shape */
  plant(b, [k]) { b.use('canvas'); let s = 7 + k * 13; const r: Rand = () => { s = (s * 16807) % 2147483647; return s / 2147483647; }; for (let i = 0; i < 70; i++) { const a = r() * 6.28, h = r() * (k === 1 ? 0.42 : 0.26), R = (k === 2 ? 0.2 : 0.13) * Math.sqrt(r()) * (1 - h * 0.6), x = Math.cos(a) * R, z = Math.sin(a) * R, l = 0.03 + r() * 0.035, y = (k === 2 ? -h * 0.9 : h), fl = r() < 0.09; b.tint = fl ? [0.5, 0.13, 0.12] : [0.09 + r() * 0.06, 0.17 + r() * 0.1, 0.05]; b.at(x, 0.02 + y, z, a + r(), () => { b.poly([[-l * 0.45, 0, 0], [0, -l, 0.01], [l * 0.45, 0, 0], [0, l, 0.02]]); b.poly([[0, l, 0.02], [l * 0.45, 0, 0], [0, -l, 0.01], [-l * 0.45, 0, 0]]); }, -0.7 + r() * 1.2); } },
  /** wicker and wire bird cage, hangs from the origin */
  cage(b) { b.use('iron'); const R = 0.13; for (const y of [-0.36, -0.22, -0.1]) b.bar(ring(0, 0, 0.001), 0.001, 0.001); for (let i = 0; i < 14; i++) { const a = i / 14 * 6.283, c = Math.cos(a) * R, s = Math.sin(a) * R; b.rod([c, -0.38, s], [c, -0.14, s], 0.0025, 3); b.rod([c, -0.14, s], [c * 0.15, -0.04, s * 0.15], 0.0025, 3); } b.lathe([[R + 0.01, -0.4], [R + 0.01, -0.37], [0, -0.37]], 14); b.rod([0, -0.04, 0], [0, 0, 0], 0.004, 4); },
  // goods for shop windows, standing on y=0
  bottle(b) { b.use('glass'); b.lathe([[0.037, 0], [0.038, 0.18], [0.03, 0.21], [0.014, 0.24], [0.014, 0.3], [0, 0.3]], 8); },
  jar(b) { b.use('plaster'); b.lathe([[0.05, 0], [0.065, 0.05], [0.06, 0.14], [0.045, 0.16], [0.05, 0.18], [0, 0.19]], 10); },
  carton(b) { b.use('paintedWood'); b.box(-0.09, 0, -0.06, 0.09, 0.12, 0.06, 0.004, ''); },
  loaf(b) { b.use('plaster'); b.at(0, 0.045, 0, 0, () => b.lathe([[0, -0.24], [0.03, -0.22], [0.05, -0.12], [0.052, 0.12], [0.03, 0.22], [0, 0.24]], 9), Math.PI / 2); },
  round(b) { b.use('plaster'); b.lathe([[0.1, 0], [0.13, 0.03], [0.12, 0.07], [0.07, 0.1], [0, 0.11]], 12); },
  /** cloth wound on a flat board: a soft oval with a few flat places, its layers to be seen at both ends (by shade only: the colour comes from outside), the last turn a little loose */
  bolt(b) { b.use('canvas'); const n = 16, H = 0.755, S = (k: number, q: number): [number, number] => { const a = k / n * 6.2832, e = 1 + 0.045 * Math.sin(a * 2 + 1) + 0.03 * Math.sin(a * 5), c = Math.cos(a), s = Math.sin(a); return [Math.sign(c) * Math.abs(c) ** 0.72 * 0.06 * q * e, Math.sign(s) * Math.abs(s) ** 0.85 * 0.052 * q * e]; };
    for (let k = 0; k < n; k++) { const p = S(k, 1), q = S(k + 1, 1), K = 0.8 + 0.18 * Math.sin(k * 2.3); b.quad([q[0], 0, q[1]], [p[0], 0, p[1]], [p[0], H, p[1]], [q[0], H, q[1]], [[(k + 1) * 0.022, 0], [k * 0.022, 0], [k * 0.022, H], [(k + 1) * 0.022, H]], K); for (const y of [0, H]) for (let u = 0; u < 5; u++) { const o = 1 - u * 0.2, i = Math.max(0.02, o - 0.2), d = (u % 2 ? -0.005 : 0.002) * (y ? 1 : -1), A = S(k, o), B = S(k + 1, o), C = S(k + 1, i), D = S(k, i), v = [[A[0], y + d, A[1]], [B[0], y + d, B[1]], [C[0], y - d, C[1]], [D[0], y - d, D[1]]] as [number, number, number][]; b.poly(y ? v.reverse() : v, undefined, u % 2 ? 0.3 : 0.92); } }
    /* the loose end hangs along one side; +z is down when it lies in a stack (pavement.ts) */ b.poly([[0.059, H - 0.004, -0.02], [0.059, 0.006, -0.02], [0.066, 0.016, 0.05], [0.066, H - 0.012, 0.05]], undefined, 0.88); b.poly([[0.066, H - 0.012, 0.05], [0.066, 0.016, 0.05], [0.059, 0.006, -0.02], [0.059, H - 0.004, -0.02]], undefined, 0.6); },
  /** a frock coat on a stand */
  coat(b) { b.use('canvas'); b.lathe([[0.16, 0], [0.16, 0.02], [0.02, 0.04], [0.02, 0.5], [0.21, 0.5], [0.2, 0.62], [0.145, 0.98], [0.18, 1.22], [0.2, 1.34], [0.17, 1.42], [0.07, 1.47], [0.05, 1.53], [0, 1.54]], 12); for (const s of [-1, 1]) b.rod([s * 0.19, 1.36, 0], [s * 0.25, 0.78, 0.05], 0.05, 6); },
  hat(b) { b.use('canvas'); b.lathe([[0.05, 0], [0.05, 0.02], [0.012, 0.03], [0.012, 0.25], [0.15, 0.25], [0.155, 0.258], [0.09, 0.262], [0.088, 0.3], [0.092, 0.38], [0, 0.385]], 14); },
  ham(b) { b.use('plaster'); b.lathe([[0, -0.42], [0.06, -0.4], [0.1, -0.3], [0.08, -0.16], [0.025, -0.05], [0.012, 0], [0, 0]], 9); },
};
