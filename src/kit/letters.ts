/**
 * Our own drawn capitals, so no font file is needed: one skeleton per letter, thickened into three sign-writer's faces seen on Paris shopfronts of 1893-96
 * (docs/FACADE.md): 'sans' plain block, 'latin' with wedge serifs, 'slab' Egyptian. Cap height 1, baseline 0. Pure.
 */
import type { P2 } from './types.ts';
export type Face = 'sans' | 'latin' | 'slab';
type S = { p: P2[]; /** which ends carry a serif */ s: string };
const A = (cx: number, cy: number, rx: number, ry: number, a: number, b: number, n = 14): P2[] => Array.from({ length: n + 1 }, (_, i) => { const t = (a + (b - a) * i / n) * Math.PI / 180; return [cx + Math.cos(t) * rx, cy + Math.sin(t) * ry] as P2; });
const L = (s: string, ...p: P2[]): S => ({ p, s }), C = (...p: P2[]): S => ({ p, s: '' }), stem = L('ab', [0, 0], [0, 1]), stemR = L('ab', [1, 0], [1, 1]);
const bowl = (y0: number, y1: number, x = 0.5): S => C([0, y1], [x, y1], ...A(x, (y0 + y1) / 2, 1 - x, (y1 - y0) / 2, 80, -80, 10), [x, y0], [0, y0]);
/** width, strokes; x runs 0..1 between the outer centre lines */
const G: Record<string, [number, S[]]> = {
  A: [0.76, [L('a', [0, 0], [0.5, 1]), L('a', [1, 0], [0.5, 1]), C([0.17, 0.32], [0.83, 0.32])]], B: [0.62, [stem, bowl(0.52, 1, 0.5), bowl(0, 0.52, 0.55)]], C: [0.7, [C(...A(0.54, 0.5, 0.54, 0.5, 42, 318, 22))]], D: [0.7, [stem, bowl(0, 1, 0.4)]],
  E: [0.56, [stem, L('b', [0, 1], [1, 1]), C([0, 0.52], [0.8, 0.52]), L('b', [0, 0], [1, 0])]], F: [0.54, [stem, L('b', [0, 1], [1, 1]), C([0, 0.5], [0.8, 0.5])]], G: [0.74, [C(...A(0.54, 0.5, 0.54, 0.5, 42, 325, 22)), C([1, 0.06], [1, 0.44]), C([0.6, 0.44], [1, 0.44])]], H: [0.7, [stem, stemR, C([0, 0.52], [1, 0.52])]], I: [0, [stem]],
  J: [0.48, [L('a', [1, 1], [1, 0.3], ...A(0.5, 0.3, 0.5, 0.3, -20, -165, 10))]], K: [0.68, [stem, L('b', [0.02, 0.36], [0.94, 1]), L('b', [0.34, 0.58], [1, 0])]], L: [0.54, [stem, L('b', [0, 0], [1, 0])]], M: [0.88, [stem, stemR, C([0, 1], [0.5, 0.12]), C([1, 1], [0.5, 0.12])]], N: [0.72, [stem, stemR, C([0, 1], [1, 0])]],
  O: [0.78, [C(...A(0.5, 0.5, 0.5, 0.5, 0, 360, 32))]], P: [0.6, [stem, bowl(0.44, 1, 0.5)]], Q: [0.78, [C(...A(0.5, 0.5, 0.5, 0.5, 0, 360, 32)), C([0.56, 0.26], [1, -0.04])]], R: [0.68, [stem, bowl(0.48, 1, 0.46), L('b', [0.44, 0.48], [0.98, 0])]], S: [0.6, [C(...A(0.5, 0.755, 0.45, 0.245, 28, 235, 14), ...A(0.5, 0.25, 0.5, 0.25, 60, -152, 14))]],
  T: [0.64, [L('a', [0.5, 0], [0.5, 1]), L('ab', [0, 1], [1, 1])]], U: [0.7, [L('ab', [0, 1], [0, 0.34], ...A(0.5, 0.34, 0.5, 0.34, 195, 345, 14), [1, 0.34], [1, 1])]], V: [0.74, [L('a', [0, 1], [0.5, 0]), L('a', [1, 1], [0.5, 0])]], W: [1.06, [L('a', [0, 1], [0.26, 0]), C([0.5, 0.96], [0.26, 0]), C([0.5, 0.96], [0.74, 0]), L('a', [1, 1], [0.74, 0])]], X: [0.72, [L('ab', [0, 0], [1, 1]), L('ab', [0, 1], [1, 0])]], Y: [0.72, [L('a', [0.5, 0], [0.5, 0.45]), L('a', [0, 1], [0.5, 0.42]), L('a', [1, 1], [0.5, 0.42])]], Z: [0.62, [L('a', [0, 1], [1, 1]), C([0, 0], [1, 1]), L('b', [0, 0], [1, 0])]],
  '&': [0.78, [C([1, 0], [0.27, 0.66], [0.2, 0.82], [0.29, 0.96], [0.44, 1], [0.6, 0.95], [0.66, 0.82], [0.58, 0.68], [0.2, 0.45], [0.05, 0.27], [0.11, 0.09], [0.33, 0], [0.56, 0.03], [0.78, 0.2], [0.95, 0.45])]],
  0: [0.6, [C(...A(0.5, 0.5, 0.5, 0.5, 0, 360, 28))]], 1: [0.3, [L('a', [0.8, 0], [0.8, 1]), C([0.8, 0.98], [0, 0.72])]], 2: [0.58, [C(...A(0.5, 0.72, 0.48, 0.28, 165, -30, 14), [0, 0]), L('b', [0, 0], [1, 0])]], 3: [0.58, [C(...A(0.48, 0.76, 0.44, 0.24, 150, -75, 12)), C(...A(0.48, 0.27, 0.52, 0.27, 80, -155, 14))]], 4: [0.62, [L('a', [0.76, 0], [0.76, 1]), C([0.76, 1], [0, 0.28]), C([0, 0.28], [1, 0.28])]], 5: [0.58, [C([0.1, 1], [0.92, 1]), C([0.14, 1], [0.06, 0.5]), C(...A(0.46, 0.32, 0.54, 0.32, 140, -155, 16))]], 6: [0.6, [C(...A(0.5, 0.3, 0.5, 0.3, 0, 360, 22)), C(...A(0.72, 0.3, 0.72, 0.7, 180, 95, 10))]], 7: [0.56, [L('a', [0, 1], [1, 1]), C([1, 1], [0.35, 0])]], 8: [0.58, [C(...A(0.5, 0.76, 0.42, 0.24, 0, 360, 22)), C(...A(0.5, 0.27, 0.5, 0.27, 0, 360, 22))]], 9: [0.6, [C(...A(0.5, 0.7, 0.5, 0.3, 0, 360, 22)), C(...A(0.28, 0.7, 0.72, 0.7, 0, -85, 10))]],
  '-': [0.34, [C([0, 0.44], [1, 0.44])]], '.': [0.02, [C([0, 0], [0, 0.09])]], ',': [0.02, [C([0, 0.1], [-0.02, -0.12])]], '’': [0.02, [C([0, 1], [-0.02, 0.78])]], '°': [0.26, [C(...A(0.5, 0.86, 0.5, 0.13, 0, 360, 14))]], ':': [0.02, [C([0, 0.14], [0, 0.26]), C([0, 0.6], [0, 0.72])]],
};
const ACC: Record<string, [string, P2[][]]> = { É: ['E', [[[0.42, 1.09], [0.72, 1.27]]]], È: ['E', [[[0.6, 1.09], [0.3, 1.27]]]], Ê: ['E', [[[0.24, 1.09], [0.5, 1.25]], [[0.76, 1.09], [0.5, 1.25]]]], Ë: ['E', [[[0.28, 1.12], [0.28, 1.24]], [[0.72, 1.12], [0.72, 1.24]]]], À: ['A', [[[0.6, 1.09], [0.32, 1.27]]]], Â: ['A', [[[0.28, 1.09], [0.5, 1.25]], [[0.72, 1.09], [0.5, 1.25]]]], Ô: ['O', [[[0.28, 1.09], [0.5, 1.25]], [[0.72, 1.09], [0.5, 1.25]]]], Î: ['I', [[[-0.2, 1.09], [0, 1.25]], [[0.2, 1.09], [0, 1.25]]]], Û: ['U', [[[0.24, 1.09], [0.5, 1.25]], [[0.76, 1.09], [0.5, 1.25]]]], Ç: ['C', [[[0.55, -0.02], [0.45, -0.2]]]] };
/** thick, thin, gap between letters, width factor */
const FACE: Record<Face, [number, number, number, number]> = { sans: [0.19, 0.165, 0.13, 0.92], latin: [0.2, 0.1, 0.25, 0.94], slab: [0.21, 0.13, 0.27, 0.92] };

/** one stroke as polygons; X maps the skeleton's x to the letter, T thick, H thin */
function ribbon(s: S, X: (u: number) => number, T: number, H: number, face: Face, out: P2[][]) {
  const n = s.p.length, Y = (v: number) => (v < 0 || v > 1 ? v : H / 2 + v * (1 - H)), q = s.p.map(([u, v]) => [X(u), Y(v)] as P2);
  if (n === 2) { // straight: ends cut level on the base and cap lines
    let [a, b] = q; const dx = b[0] - a[0], dy = b[1] - a[1], l = Math.hypot(dx, dy) || 1, k = Math.abs(dy) / l;
    if (k > 0.35) { const lift = (p: P2, v: number): P2 => { const y = v === 0 ? 0 : v === 1 ? 1 : p[1]; return [p[0], y]; }; a = lift(a, s.p[0][1]); b = lift(b, s.p[1][1]); const w = T / 2 / Math.max(0.55, k) * (k < 0.98 ? 0.92 : 1); out.push([[a[0] - w, a[1]], [a[0] + w, a[1]], [b[0] + w, b[1]], [b[0] - w, b[1]]]); }
    else { const e = T * 0.5, d = Math.sign(dx) || 1, free = (i: number) => (s.p[i][0] === 0 || s.p[i][0] === 1 ? e : 0); a = [a[0] - d * free(0), a[1]]; b = [b[0] + d * free(1), b[1]]; out.push([[a[0], a[1] - H / 2], [b[0], b[1] - H / 2], [b[0], b[1] + H / 2], [a[0], a[1] + H / 2]]); }
  } else { // curve: thickness follows the direction, thick where it runs upright
    const closed = Math.hypot(q[0][0] - q[n - 1][0], q[0][1] - q[n - 1][1]) < 1e-3; if (s.s.includes('a')) q[0][1] = s.p[0][1] ? 1 : 0; if (s.s.includes('b')) q[n - 1][1] = s.p[n - 1][1] ? 1 : 0;
    const side = q.map((p, i) => { const a = i ? q[i - 1] : closed ? q[n - 2] : p, b = i < n - 1 ? q[i + 1] : closed ? q[1] : p, dx = b[0] - a[0], dy = b[1] - a[1], l = Math.hypot(dx, dy) || 1, w = (H + (T - H) * Math.abs(dy) / l) / 2; return [-dy / l * w, dx / l * w] as P2; });
    for (let i = 0; i + 1 < n; i++) { const a = q[i], b = q[i + 1], u = side[i], v = side[i + 1]; if (Math.hypot(b[0] - a[0], b[1] - a[1]) < 1e-5) continue; out.push([[a[0] - u[0], a[1] - u[1]], [b[0] - v[0], b[1] - v[1]], [b[0] + v[0], b[1] + v[1]], [a[0] + u[0], a[1] + u[1]]]); }
  }
  if (face === 'sans') return; for (const [c, i, j] of [['a', 0, 1], ['b', n - 1, n - 2]] as const) { if (!s.s.includes(c)) continue; const p = q[i], o = q[j], up = s.p[i][1] > 0.5 ? 1 : -1, x = p[0];
    if (Math.abs(p[1] - o[1]) > Math.abs(p[0] - o[0]) * 0.8) { const y = up > 0 ? 1 : 0, h = face === 'slab' ? H * 0.95 : T * 0.8, g = T * (face === 'slab' ? 0.5 : 0.55), w = T / 2; out.push(face === 'slab' ? [[x - w - g, y], [x + w + g, y], [x + w + g, y - up * h], [x - w - g, y - up * h]] : [[x - w - g, y], [x + w + g, y], [x + w + g * 0.9, y - up * h * 0.16], [x + w * 0.9, y - up * h], [x - w * 0.9, y - up * h], [x - w - g * 0.9, y - up * h * 0.16]]); }
    else { const d = Math.sign(p[0] - o[0]), e = x + d * T * 0.5, h = T * 1.1; out.push([[e, up > 0 ? 1 : 0], [e, (up > 0 ? 1 : 0) - up * (H + h)], [e - d * T * (face === 'slab' ? 0.55 : 0.18), (up > 0 ? 1 : 0) - up * (H + h)], [e - d * T * 0.62, (up > 0 ? 1 : 0) - up * H]]); } }
}
/** the line set as polygons (all turning the same way), width in cap heights */
export function letters(text: string, face: Face = 'sans', wide = 1): { polys: P2[][]; w: number } {
  const [T, H, gap, wf] = FACE[face], polys: P2[][] = []; let x = 0, first = true;
  for (const ch0 of text) {
    if (ch0 === ' ') { x += 0.34 * wide; continue; } const small = /[a-zàâçéèêëîôû]/.test(ch0), k = small ? 0.74 : 1, ch = ch0 === '\'' ? '’' : ch0.toUpperCase(), acc = ACC[ch], g = G[acc ? acc[0] : ch]; if (!g) { x += 0.3; continue; }
    if (!first) x += gap * wide; first = false; const W = g[0] * wf * wide, out: P2[][] = [], X = (u: number) => T / 2 + u * W, at = x; for (const s of g[1]) ribbon(s, X, T, H, face, out);
    for (const l of acc?.[1] ?? []) { const [a, b] = l, w = T * 0.4; out.push([[X(a[0]) - w, a[1]], [X(a[0]) + w, a[1]], [X(b[0]) + w, b[1]], [X(b[0]) - w, b[1]]]); }
    for (const p of out) { const q = p.map(([a, b]) => [at + a * k, b * k] as P2); let s = 0; q.forEach((a, i) => { const c = q[(i + 1) % q.length]; s += a[0] * c[1] - c[0] * a[1]; }); polys.push(s < 0 ? q.reverse() : q); } x += (W + T) * k;
  }
  return { polys, w: Math.max(x, 0.1) };
}
