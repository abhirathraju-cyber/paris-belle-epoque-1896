/** Openings and all that hangs on them: casements, glass, surrounds, sills, guards, persiennes, washing, flowers. */
import { B, clamp, curve, lerp, noise, pick, type Prof, type Rand } from './mesh.ts';
import { fit } from './parts.ts';
import { arc, rise, type Head, type Opening, type Soil } from './wall.ts';
import type { Lod, Mat, P2, RGB, Rooms, V3 } from './types.ts';

export interface Win {
  /** how dark this storey's shutters have gone: 1 fresh paint */ shade?: number;
  w: number; h: number; /** sill above the floor */ sill: number; head: Head; rows: number; depth: number;
  surround: 'none' | 'band' | 'moulded' | 'eared'; sw: number; hood: 'none' | 'shelf' | 'cornice' | 'pediment' | 'arc'; key?: boolean;
  shutters: 'wall' | 'folded' | 'none'; guard: 'none' | 'rail' | 'bar' | 'balcony'; apron?: boolean;
}
export interface Look { rand: Rand; joinery: RGB; shutters: RGB; iron: RGB; dress: Mat; dressTint: RGB; rail: number; life: number; kind?: number; lod: Lod; soil: Soil; /** share of persiennes drawn against the sun */ shut?: number }
export class Panes {
  p: number[] = []; n: number[] = []; t: number[] = []; r: number[] = []; d: number[] = []; i: number[] = [];
  /** quad or polygon in the local frame, all at depth z, belonging to window box x0..x1,y0..y1 */
  add(b: B, pts: V3[], box: [number, number, number, number], room: [number, number], drape: [number, number, number]) {
    const s = this.p.length / 3, [x0, x1, y0, y1] = box, a = pts.map((p) => b.pt(p)), e = [0, 1, 2].map((k) => a[1][k] - a[0][k]), f = [0, 1, 2].map((k) => a[2][k] - a[0][k]), n = [e[1] * f[2] - e[2] * f[1], e[2] * f[0] - e[0] * f[2], e[0] * f[1] - e[1] * f[0]], l = Math.hypot(...n) || 1;
    a.forEach((p, k) => { this.p.push(...p); this.n.push(n[0] / l, n[1] / l, n[2] / l); this.t.push((pts[k][0] - x0) / (x1 - x0), (pts[k][1] - y0) / (y1 - y0)); this.r.push(room[0], x1 - x0, y1 - y0, room[1]); this.d.push(...drape, 0); });
    for (let k = 1; k + 1 < pts.length; k++) this.i.push(s, s + k, s + k + 1);
  }
  finish(): Rooms | null { return this.i.length ? { position: new Float32Array(this.p), normal: new Float32Array(this.n), uv: new Float32Array(this.t), room: new Float32Array(this.r), drape: new Float32Array(this.d), index: new Uint32Array(this.i) } : null; }
}
export const openingOf = (x: number, floor: number, w: Win): Opening => ({ x0: x - w.w / 2, x1: x + w.w / 2, y0: floor + w.sill, y1: floor + w.sill + w.h, head: w.head, depth: w.depth });

/** moulding carried round the sides and head of an opening. prof: [offset outward, proud][] from the arris outwards */
export function architrave(b: B, q: Opening, prof: P2[], foot = q.y0, ear = 0, step = 0.7, /** from afar the front face alone throws the shadow */ far = false) {
  const line = (t: number): P2[] => {
    const x0 = q.x0 - t, x1 = q.x1 + t; if (q.head !== 'flat') { const a = arc(x0, x1, q.y1 + t, q.head); const sy = q.y1 - rise(q.x1 - q.x0, q.head); a[0][1] = Math.max(a[0][1], sy - 0.01); a[a.length - 1][1] = a[0][1]; return [[x0, foot], ...a, [x1, foot]]; }
    if (!ear) return [[x0, foot], [x0, q.y1 + t], [x1, q.y1 + t], [x1, foot]];
    const e = q.y1 - 0.18 - t; return [[x0, foot], [x0, e], [x0 - ear, e], [x0 - ear, q.y1 + t], [x1 + ear, q.y1 + t], [x1 + ear, e], [x1, e], [x1, foot]];
  };
  const L = prof.map(([t]) => line(t));
  for (let k = 0; k + 1 < prof.length; k++) { const face = () => { for (let i = 0; i + 1 < L[k].length; i++) {
    const A = L[k][i], C = L[k][i + 1], E = L[k + 1][i + 1], F = L[k + 1][i], z = prof[k][1], Z = prof[k + 1][1]; if (Math.hypot(C[0] - A[0], C[1] - A[1]) + Math.hypot(E[0] - F[0], E[1] - F[1]) < 1e-4) continue;
    const n = Math.max(1, Math.round(Math.hypot(C[0] - A[0], C[1] - A[1]) / step)), at = (P: P2, Q: P2, t: number, zz: number): V3 => [lerp(P[0], Q[0], t), lerp(P[1], Q[1], t), zz];
    for (let j = 0; j < n; j++) b.quad(at(A, C, j / n, z), at(A, C, (j + 1) / n, z), at(F, E, (j + 1) / n, Z), at(F, E, j / n, Z));
  } }; if (far && k !== 1) b.quiet(face); else face(); }
  for (const s of [0, 1]) { const pts: V3[] = prof.map(([t, z]) => [s ? q.x1 + t : q.x0 - t, foot, z]); if (prof[prof.length - 1][1] > 0) pts.push([s ? q.x1 + prof[prof.length - 1][0] : q.x0 - prof[prof.length - 1][0], foot, 0]); b.poly(s ? pts.reverse() : pts, undefined, 0.5, [0, -1, 0]); }
}
export const SURROUND: Record<string, (w: number) => P2[]> = {
  band: (w) => [[0, -0.012], [0, 0.045], [w, 0.05], [w, 0]],
  moulded: (w) => [[0, -0.012], [0, 0.04], [w * 0.4, 0.043], [w * 0.43, 0.066], [w * 0.68, 0.07], [w * 0.73, 0.1], [w * 0.82, 0.122], [w * 0.95, 0.127], [w, 0.11], [w, 0]],
};
const sillProf = (d: number): Prof => [[0, 0], [d * 0.5, 0], [d * 0.55, 0.02], [d - 0.012, 0.028], [d, 0.04], [d, 0.1], [d - 0.012, 0.112], [0, 0.13]];
const shelf = (d: number, h: number): Prof => [[0, 0], ...curve(0.02, 0.01, d * 0.6, h * 0.45, 'ovolo', 4), [d * 0.86, h * 0.48], [d * 0.86, h * 0.72], ...curve(d * 0.88, h * 0.74, d, h * 0.94, 'cyma', 4), [d, h], [0, h + 0.05]];

/** drop shadows and dirt this window will cause; call before the wall is built */
export function soilOf(s: Soil, q: Opening, w: Win) {
  if (w.sill > 0.05 && w.guard !== 'balcony') s.sill(q.x0 - 0.14, q.x1 + 0.14, q.y0 - 0.13);
  if (w.guard === 'rail' || w.guard === 'bar') for (const x of [q.x0 + 0.04, q.x1 - 0.04]) { const u = s.rand(); if (u < 0.55) s.stain(x + (u - 0.27) * 0.1, q.y0 - 0.12, 0.3 + u * 1.6, 0.35 + u * 0.7, 0.025 + u * 0.03); }
  if (w.shutters === 'wall') for (const x of [q.x0 - w.w / 2, q.x1 + w.w / 2]) { const u = s.rand(); if (u < 0.5) s.stain(x, q.y0 + 0.3, 0.2 + u * 0.9, 0.3 + u * 0.7, 0.025); }
  if (w.hood !== 'none') { const big = w.hood !== 'shelf', e = w.sw + (big ? 0.24 : 0.1), y = q.y1 + w.sw + (big ? 0.22 : 0.02); s.add(q.x0 - e, q.x1 + e, y, big ? 0.36 : 0.2); for (const x of [q.x0 - e, q.x1 + e]) s.run(x, y, big ? 1.6 : 1, 0.8, 0.11); }
}
export function windowAt(b: B, q: Opening, w: Win, look: Look, panes: Panes, floor: number) {
  const { rand: r, lod } = look, W = q.x1 - q.x0, H = q.y1 - q.y0, c = (q.x0 + q.x1) / 2, D = -q.depth, ri = rise(W, q.head), id = r(), kind = look.kind ?? 0;
  // ---- stone: frames and hoods hold the soot and stand dark against the wall, as in the photographs of 1910 and 2024
  const sk = 1 - 0.24 * look.soil.amount, dt: RGB = [look.dressTint[0] * sk, look.dressTint[1] * sk, look.dressTint[2] * sk]; b.use(look.dress, dt);
  if (lod < 2 && w.surround !== 'none') { const p = SURROUND[w.surround === 'band' ? 'band' : 'moulded'](w.sw); architrave(b, q, lod ? [[0, 0], [0, 0.045], [w.sw, 0.09], [w.sw, 0]] : p, w.sill > 0.05 ? q.y0 : floor + 0.12, w.surround === 'eared' && !lod ? 0.055 : 0, lod ? 9 : 0.7, !!lod); }
  const hy = q.y1 + (w.surround === 'none' ? 0.08 : w.sw);
  if (w.key && lod < 2) { const y0 = q.y1 - 0.03, y1 = y0 + w.sw + 0.07, k = 0.065, K = 0.095, z = 0.1, Z = 0.125, e = 0.012; b.poly([[c - k + e, y0 + e, z], [c + k - e, y0 + e, z], [c + K - e, y1, Z], [c - K + e, y1, Z]]); for (const s of [-1, 1]) { const f: V3[] = [[c + s * (k - e), y0 + e, z], [c + s * k, y0 + e, z - e], [c + s * K, y1, Z - e], [c + s * (K - e), y1, Z]], g: V3[] = [[c + s * k, y0, z - e], [c + s * k, y0, 0], [c + s * K, y1, 0], [c + s * K, y1, Z - e]]; b.poly(s > 0 ? f : f.reverse()); b.poly(s > 0 ? g : g.reverse()); } b.poly([[c - k, y0, 0], [c + k, y0, 0], [c + k, y0, z - e], [c - k, y0, z - e]]); b.poly([[c - K, y1, Z], [c + K, y1, Z], [c + K, y1, 0], [c - K, y1, 0]]); }
  if (w.hood !== 'none' && lod < 2) {
    const hx = W / 2 + w.sw + 0.04; if (w.hood === 'shelf') b.sweep(lod ? [[0, 0], [0.2, 0.08], [0.2, 0.13], [0, 0.17]] : shelf(0.2, 0.14), c - hx - 0.06, c + hx + 0.06, { y: hy + 0.01 });
    else {
      b.box(c - hx + 0.05, hy, 0, c + hx - 0.05, hy + 0.2, 0.07, 0.008); b.sweep(lod ? [[0, 0], [0.36, 0.1], [0.36, 0.17], [0, 0.21]] : shelf(0.36, 0.19), c - hx - 0.2, c + hx + 0.2, { y: hy + 0.2 });
      if (!lod) for (const s of [-1, 1]) b.put('console', look.dress, c + s * (hx + 0.06), hy - 0.3, 0, 0, [0.16, 0.52, 0.28], dt);
      if (w.hood === 'pediment' || w.hood === 'arc') {
        const y = hy + 0.41, e = hx + 0.24, R = w.hood === 'arc' ? 0.36 : 0.44, n = w.hood === 'arc' ? 10 : 2, P: P2[] = Array.from({ length: n + 1 }, (_, i) => { const t = -1 + 2 * i / n; return [c + t * e, y + (w.hood === 'arc' ? R * (1 - t * t) : R * (1 - Math.abs(t)))] as P2; });
        b.flat([[c - e, y], ...P.slice(1, -1), [c + e, y]].reverse() as P2[], (p) => [p[0], p[1], 0.07], [0, 0, 1], 0.3);
        for (let i = 0; i < n; i++) { const [ax, ay] = P[i], [bx, by] = P[i + 1], z = 0.39, m = 0.29, k = 0.075, t = 0.16; b.quad([ax, ay + k, z], [bx, by + k, z], [bx, by + t, z], [ax, ay + t, z], undefined, 0.95); b.quad([ax, ay, m], [bx, by, m], [bx, by + k, m], [ax, ay + k, m], undefined, 0.5); b.quad([ax, ay + k, m], [bx, by + k, m], [bx, by + k, z], [ax, ay + k, z], undefined, 0.2); b.quad([ax, ay + t, z], [bx, by + t, z], [bx, by + t, 0], [ax, ay + t, 0], undefined, 0.6); b.quad([ax, ay, 0.07], [bx, by, 0.07], [bx, by, m], [ax, ay, m], undefined, 0.2); }
        for (const s of [-1, 1]) { const v: V3[] = [[c + s * e, y - 0.0, 0], [c + s * e, y, 0.39], [c + s * e, y + 0.16, 0.39], [c + s * e, y + 0.16, 0]]; b.poly(s > 0 ? v.reverse() : v); }
      }
    }
  }
  if (w.sill > 0.05 && w.guard !== 'balcony' && lod < 2) { b.sweep(lod ? [[0, 0], [0.13, 0.02], [0.13, 0.11], [0, 0.13]] : sillProf(0.14), q.x0 - 0.14, q.x1 + 0.14, { y: q.y0 - 0.13 }); b.quad([q.x0, q.y0 + 0.014, 0.02], [q.x1, q.y0 + 0.014, 0.02], [q.x1, q.y0 + 0.03, D], [q.x0, q.y0 + 0.03, D]); }
  // ---- joinery
  const st = lod === 2 ? 3 : r(), openish = lod === 0 && st < 0.17, J = look.joinery, g = r(); const dr = r(), drape: V3 = [dr < 0.16 ? 0 : dr < 0.5 ? 1 : dr < 0.8 ? 2 : dr < 0.92 ? 3 : 4, r(), r()];
  const jk = (lod ? 1.35 : 1) * (0.85 + g * 0.2), jt: RGB = [J[0] * jk, J[1] * jk, J[2] * jk], top = q.y1 - ri, zf = D + 0.075, F = 0.05, hh = H - ri, imp = H > 2.75 || ri > 0.3 ? (ri > 0.3 ? 0 : 0.52) : 0;
  const lh = hh - imp - F - (imp || ri ? 0.03 : F) - 0.02, ly = q.y0 + F * 0.5 + 0.02, lw = W / 2 - F;
  const kindO = kind + 8, box: [number, number, number, number] = [q.x0, q.x1, q.y0, q.y1];
  const how = b.sharp ? 1 : 0;
  if (lod === 0) {
    b.quiet(() => { b.use('paintedWood', jt); b.box(q.x0, q.y0, D, q.x0 + F, top, zf, 0.005, 'lk'); b.box(q.x1 - F, q.y0, D, q.x1, top, zf, 0.005, 'rk'); b.box(q.x0, q.y0, D, q.x1, q.y0 + 0.045, zf + 0.01, 0.005, 'lrk');
    if (ri) { const a = arc(q.x0, q.x1, q.y1, q.head), i2 = arc(q.x0 + F, q.x1 - F, q.y1 - F, q.head); for (let i = 0; i + 1 < a.length; i++) { b.quad([i2[i][0], i2[i][1], zf], [i2[i + 1][0], i2[i + 1][1], zf], [a[i + 1][0], a[i + 1][1], zf], [a[i][0], a[i][1], zf]); b.quad([i2[i][0], i2[i][1], D], [i2[i + 1][0], i2[i + 1][1], D], [i2[i + 1][0], i2[i + 1][1], zf], [i2[i][0], i2[i][1], zf]); } b.box(q.x0, top - 0.03, D, q.x1, top + 0.03, zf + 0.006, 0.006, 'lrk'); if (ri > 0.3) b.box(c - 0.02, top, D, c + 0.02, q.y1 - F, zf - 0.01, 0.004, 'btk'); }
    else { b.box(q.x0, q.y1 - F, D, q.x1, q.y1, zf, 0.005, 'lrtk'); if (imp) { b.box(q.x0, q.y1 - imp - F - 0.03, D, q.x1, q.y1 - imp - F + 0.04, zf + 0.012, 0.008, 'lrk'); b.box(c - 0.02, q.y1 - imp - F, D, c + 0.02, q.y1 - F, zf - 0.012, 0.004, 'btk'); } } });
    const a1 = openish ? 0.35 + r() * 1.15 : 0, a2 = openish && r() < 0.75 ? 0.25 + r() * 1.25 : 0;
    fit(b, 'leaf', String(w.rows), 'paintedWood', lw, lh, q.x0 + F, ly, zf - 0.008, a1, jt, 0.8, 5, 20, how | (a1 ? 0 : 2));
    fit(b, 'leafR', String(w.rows), 'paintedWood', lw, lh, q.x1 - F, ly, zf - 0.008, -a2, jt, 0.8, 5, 20, how | (a2 ? 0 : 2));
    b.use('paintedWood', jt); if (!openish) b.quiet(() => { b.box(c - 0.018, ly, zf - 0.01, c + 0.018, ly + lh, zf + 0.008, 0.006); }); // meeting bead
    const gz = -0.026, gl = (x: number, a: number, s: number) => b.at(x, ly, zf - 0.008, a, () => { const x0 = s > 0 ? 0.04 : -lw + 0.04, x1 = s > 0 ? lw - 0.04 : -0.04; const bx: typeof box = s > 0 ? [-F, W - F, -0.07, H - 0.07] : [-W + F, F, -0.07, H - 0.07]; const rows = w.rows, y0 = 0.15, y1 = lh - 0.05; for (let i = 0; i < rows; i++) { const A = lerp(y0, y1, i / rows), C = lerp(y0, y1, (i + 1) / rows), t = () => (r() - 0.5) * 0.004; panes.add(b, [[x0, A, gz + t()], [x1, A, gz + t()], [x1, C, gz + t()], [x0, C, gz + t()]], bx, [id, kind], drape); } });
    gl(q.x0 + F, a1, 1); gl(q.x1 - F, -a2, -1);
    if (imp) panes.add(b, [[q.x0 + F, q.y1 - imp - F, zf - 0.03], [q.x1 - F, q.y1 - imp - F, zf - 0.03], [q.x1 - F, q.y1 - F, zf - 0.03], [q.x0 + F, q.y1 - F, zf - 0.03]], box, [id, kind], drape);
    if (ri) { const a = arc(q.x0 + F, q.x1 - F, q.y1 - F, q.head); panes.add(b, a.map(([x, y]) => [x, y, zf - 0.03] as V3).reverse(), box, [id, kind], drape); }
    if (openish) panes.add(b, [[q.x0, q.y0, D - 0.01], [q.x1, q.y0, D - 0.01], [q.x1, q.y1, D - 0.01], [q.x0, q.y1, D - 0.01]], box, [id, kindO], [0, 0, 0]);
  } else {
    const z = lod === 1 ? D + 0.03 : 0.012, pts: V3[] = ri ? [[q.x0, q.y0, z], [q.x1, q.y0, z], ...arc(q.x0, q.x1, q.y1, q.head, 6).reverse().map(([x, y]) => [x, y, z] as V3)] : [[q.x0, q.y0, z], [q.x1, q.y0, z], [q.x1, q.y1, z], [q.x0, q.y1, z]]; panes.add(b, pts, box, [id, kind], drape);
    if (lod === 2) { // massing, but with the few lines that make a window read at 100 m: stone frame, sill, shadow of the lintel, sash
      if (w.surround !== 'none' || w.hood !== 'none') { const t = w.sw || 0.14, Z = 0.055; b.use(look.dress, dt); b.quad([q.x0 - t, q.y0, Z], [q.x0, q.y0, Z], [q.x0, q.y1, Z], [q.x0 - t, q.y1, Z]); b.quad([q.x1, q.y0, Z], [q.x1 + t, q.y0, Z], [q.x1 + t, q.y1, Z], [q.x1, q.y1, Z]); b.quad([q.x0 - t, q.y1, Z], [q.x1 + t, q.y1, Z], [q.x1 + t, q.y1 + t, Z], [q.x0 - t, q.y1 + t, Z]); if (w.hood !== 'none') b.box(q.x0 - t - 0.1, q.y1 + t, 0, q.x1 + t + 0.1, q.y1 + t + 0.16, 0.22, 0, 'klr'); }
      b.use(look.dress, look.dressTint); if (w.sill > 0.05) { b.quad([q.x0 - 0.12, q.y0 - 0.13, 0.1], [q.x1 + 0.12, q.y0 - 0.13, 0.1], [q.x1 + 0.12, q.y0, 0.1], [q.x0 - 0.12, q.y0, 0.1], undefined, 0.95); b.quad([q.x0 - 0.1, q.y0 - 0.42, 0.012], [q.x1 + 0.1, q.y0 - 0.42, 0.012], [q.x1 + 0.1, q.y0 - 0.13, 0.012], [q.x0 - 0.1, q.y0 - 0.13, 0.012], undefined, 0.25); }
      const Z = z + 0.02, F2 = 0.07; b.use('paintedWood', [0.02, 0.02, 0.02]); b.quad([q.x0, q.y1 - 0.2, Z + 0.012], [q.x1, q.y1 - 0.2, Z + 0.012], [q.x1, q.y1, Z + 0.012], [q.x0, q.y1, Z + 0.012]); b.use('paintedWood', jt); b.quad([c - F2, q.y0, Z], [c + F2, q.y0, Z], [c + F2, q.y1 - 0.2, Z], [c - F2, q.y1 - 0.2, Z]); b.quad([q.x0, q.y0, Z], [q.x1, q.y0, Z], [q.x1, q.y0 + 0.13, Z], [q.x0, q.y0 + 0.13, Z]); const m = lerp(q.y0, q.y1, 0.62); b.quad([q.x0, m - 0.03, Z], [q.x1, m - 0.03, Z], [q.x1, m + 0.03, Z], [q.x0, m + 0.03, Z]);
    }
    if (lod === 1) b.quiet(() => { b.use('paintedWood', jt); const Z = z + 0.03, bar = (x0: number, y0: number, x1: number, y1: number) => b.quad([x0, y0, Z], [x1, y0, Z], [x1, y1, Z], [x0, y1, Z]); bar(q.x0, q.y0, q.x0 + 0.09, top); bar(q.x1 - 0.09, q.y0, q.x1, top); bar(c - 0.05, q.y0, c + 0.05, top); bar(q.x0, top - 0.08, q.x1, top); bar(q.x0, q.y0, q.x1, q.y0 + 0.14); for (let i = 1; i < w.rows; i++) { const y = lerp(q.y0 + 0.14, top - 0.08, i / w.rows); bar(q.x0, y - 0.017, q.x1, y + 0.017); } });
  }
  // ---- guard
  const gt = look.iron, gz = w.guard === 'rail' ? 0.045 : 0; const gh = clamp(1.0 - w.sill, 0.5, 0.95);
  if (w.guard === 'rail' && lod < 2) { const y = q.y0 + 0.03, u = Math.max(1, Math.round(W / 0.62)), z = gz - 0.09; for (let i = 0; i < u; i++) b.put(`rail:${lod ? 6 : look.rail}:${Math.round(W / u * 10) * 10}:${Math.round(gh * 10) * 10}`, 'iron', q.x0 + W * i / u, y, z, 0, [W / u / (Math.round(W / u * 10) * 10 / 100), gh / (Math.round(gh * 10) / 10), 1], gt, 0.8); b.use('iron', gt); b.box(q.x0 - 0.01, y + gh - 0.02, z - 0.022, q.x1 + 0.01, y + gh + 0.012, z + 0.022, lod ? 0 : 0.008, ''); }
  if (w.guard === 'bar' && lod < 2) { b.use('paintedWood', jt); const y = floor + 0.98; b.box(q.x0, y - 0.03, -0.1, q.x1, y + 0.03, -0.045, 0.012, ''); b.use('iron', gt); b.bar([[q.x0, y - 0.17], [q.x1, y - 0.17]], 0.018, 0.018, -0.08); for (let i = 1; i < 6; i++) b.bar([[lerp(q.x0, q.x1, i / 6), y - 0.17], [lerp(q.x0, q.x1, i / 6), y - 0.03]], 0.014, 0.014, -0.078); }
  // ---- shutters
  /** nothing in front of the opening: shutters flat on the wall, or none */ let clear = w.shutters !== 'folded';
  if (w.shutters === 'wall') {
    const sh = hh, sw = W / 2, u = r(), base = w.surround === 'none' ? 0.012 : lod ? 0.095 : 0.132, sc = look.shutters, storey = w.shade ?? 0.5 + 0.55 * noise(floor * 1.7 + look.soil.seed * 31, 4.4), fade = storey * (0.62 + r() * 0.34) * (r() < 0.08 ? 0.6 : 1), t: RGB = [sc[0] * fade, sc[1] * fade, sc[2] * fade];
    const gone = r() < 0.03, cl = look.shut ?? 0.1, ang = (k: number) => (u < cl ? 0.02 + r() * 0.05 : u < cl + 0.13 ? 0.15 + r() * 0.75 : u < cl + 0.24 ? (r() < 0.6 ? 1.1 + r() * 1.5 : 3.02) : u < cl + 0.3 && k ? 0.03 + r() * 0.3 : 3.09 - r() * r() * 0.55);
    for (const s of [0, 1]) { if (gone && s) continue; const a = ang(s); if (a < 2.4) clear = false; const y = q.y0 + 0.02 - (r() < 0.12 ? 0.015 : 0), roll = (r() - 0.5) * 0.012, z = a < 1.2 ? 0.0 : base;
      if (lod === 0) b.at(s ? q.x1 - 0.004 : q.x0 + 0.004, y, z, s ? a : -a, () => fit(b, s ? 'shutterR' : 'shutter', '', 'paintedWood', sw, sh, 0, 0, 0, 0, t, undefined, 5, 20, how | (a > 2.85 ? 4 : a < 0.1 ? 2 : 0)), 0, roll);
      else if (lod === 1 || a > 2) { b.use('paintedWood', [t[0] * 0.62, t[1] * 0.62, t[2] * 0.62]); const open = a > 1.6, x0 = s ? (open ? q.x1 : c) : open ? q.x0 - sw : q.x0; b.box(x0 + 0.01, y, open ? 0.02 : -0.02, x0 + sw - 0.01, y + sh, open ? 0.13 : 0.03, 0); }
    }
    if (lod === 0) { b.use('iron', gt); for (const s of [-1, 1]) { const x = c + s * (W / 2 + sw + 0.02), y = q.y0 + 0.3; b.box(x - 0.006, y, 0, x + 0.006, y + 0.012, 0.07, 0, ''); } }
  } else if (w.shutters === 'folded' && lod === 0) {
    // a cloth blind let down in the reveal, here and there
    if (r() < 0.12) { const k = 0.3 + r() * 0.5, y1 = q.y1 - ri - 0.03, h = (y1 - q.y0) * k, z = -0.1, n = 8, A: RGB = pick(r, [[0.28, 0.255, 0.2], [0.21, 0.185, 0.14], [0.11, 0.135, 0.115], [0.24, 0.23, 0.2]] as RGB[]); b.use('awning', A); for (let i = 0; i < n; i++) { const X = (j: number) => lerp(q.x0 + 0.05, q.x1 - 0.05, j / n), Z = (j: number, t: number) => z + t * (0.02 + 0.018 * Math.sin(j * 2.3)); b.quad([X(i), y1 - h, Z(i, 1)], [X(i + 1), y1 - h, Z(i + 1, 1)], [X(i + 1), y1, z], [X(i), y1, z], undefined, 0.85); } b.use('oak', [0.3, 0.25, 0.2]); b.box(q.x0 + 0.04, y1 - h - 0.03, z, q.x1 - 0.04, y1 - h + 0.01, z + 0.05, 0.004, ''); }
    const u = r(), tk = 0.55 + 0.25 * r(), t: RGB = [look.shutters[0] * tk, look.shutters[1] * tk, look.shutters[2] * tk], half = u < 0.16; for (const s of [0, 1]) { const S = Math.round(hh / 0.2) * 20; b.put(`folded${s ? 'R' : ''}:${S}`, 'paintedWood', s ? q.x1 - 0.002 : q.x0 + 0.002, q.y0 + 0.02, -0.02, 0, [1, hh / (S / 100), Math.min(1, (q.depth - 0.1) / 0.2)], t, 0.72);
      if (half && r() < 0.7) b.at(s ? q.x1 - 0.06 : q.x0 + 0.06, q.y0 + 0.02, -0.045, (s ? 1 : -1) * (0.15 + r() * 0.7), () => fit(b, s ? 'shutterR' : 'shutter', '', 'paintedWood', W / 2 - 0.07, hh, 0, 0, 0, 0, t, undefined, 5, 20)); }
  }
  // ---- life
  if (lod === 0 && look.life > 0 && w.guard !== 'none') {
    const y = w.guard === 'balcony' ? floor + 0.02 : q.y0 + 0.045, z = w.guard === 'balcony' ? 0.3 : -0.03 - 0.12;
    if (r() < 0.13 * look.life) { const n = 1 + Math.floor(r() * 3.4), x0 = lerp(q.x0 + 0.15, q.x1 - 0.15 - n * 0.2, r()); for (let i = 0; i < n; i++) { const s = 0.8 + r() * 0.5, x = x0 + i * 0.22 + r() * 0.03; b.put('flowerpot', 'terracotta', x, y, z, r() * 6, [s, s, s], [0.8 + r() * 0.2, 0.75, 0.7]); b.put(`plant:${Math.floor(r() * 3)}`, 'canvas', x, y + 0.14 * s, z, r() * 6, [s, s, s], [0.8 + r() * 0.5, 0.8 + r() * 0.5, 0.8 + r() * 0.4], 0.95); } }
    if (r() < 0.07 * look.life && w.guard !== 'balcony') { const x = r() < 0.5 ? q.x0 + 0.18 : q.x1 - 0.18; b.put('cage', 'iron', x, q.y0 + H * 0.72, 0.02, 0, [1.1, 1.1, 1.1], [0.4, 0.32, 0.2]); b.use('iron', gt); b.rod([x, q.y0 + H * 0.72, 0.03], [x, q.y0 + H * 0.72, -q.depth * 0.6], 0.006); }
    if (r() < 0.09 * (look.life - 0.8) && gh > 0.4) { /* over the balcony's rail, or over the window's own rail between open shutters, and never lower than the sill */ if (w.guard === 'balcony') washing(b, r, q.x0 + 0.05, q.x1 - 0.05, floor + 1.03, 0.72); else if (w.guard === 'rail' && clear) washing(b, r, q.x0 + 0.12, q.x1 - 0.12, q.y0 + 0.03 + gh + 0.012, 0.0, gh - 0.06); }
  }
}
/** linen hung over a rail: hanging sheets with folds */
export function washing(b: B, r: Rand, x0: number, x1: number, y: number, z: number, /** longest fall */ most = 9) {
  let x = x0; const cols: RGB[] = [[0.75, 0.74, 0.7], [0.7, 0.7, 0.68], [0.6, 0.63, 0.66], [0.72, 0.69, 0.62], [0.8, 0.78, 0.72], [0.46, 0.5, 0.56]];
  while (x < x1 - 0.2) { const w = Math.min(x1 - x, 0.3 + r() * 0.5), h = Math.min(most, 0.3 + r() * 0.5), n = 10, ph = r() * 9, F = 5 + r() * 5; b.use('awning', pick(r, cols));
    const P = (i: number, j: number): V3 => { const u = i / n, v = j / 6; return [x + w * (u + Math.sin(v * 2 + ph) * 0.02), y + 0.01 - h * v * (1 - 0.05 * Math.sin(u * F + ph)), z + 0.03 + 0.022 * v * Math.sin(u * w * 22 + ph) + 0.01]; };
    for (let j = 0; j < 6; j++) for (let i = 0; i < n; i++) { b.quad(P(i, j + 1), P(i + 1, j + 1), P(i + 1, j), P(i, j), undefined, 0.95); b.quad(P(i + 1, j + 1), P(i, j + 1), P(i, j), P(i + 1, j), undefined, 0.8); }
    b.quad([x, y + 0.012, z + 0.045], [x + w, y + 0.012, z + 0.045], [x + w, y + 0.012, z - 0.06], [x, y + 0.012, z - 0.06], undefined, 1); x += w + 0.04 + r() * 0.2; }
}
