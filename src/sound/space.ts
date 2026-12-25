/** Distance, direction and rooms: plain sums, adapted from our earlier game Westminster 1895 (src/audio/acoustics.ts). */
export const clamp = (v: number, a = 0, b = 1) => v < a ? a : v > b ? b : v;
export const smooth = (a: number, b: number, v: number) => { const t = clamp((v - a) / (b - a)); return t * t * (3 - 2 * t); };
/** inverse distance beyond `ref`, silent at `max` */
export const fall = (d: number, ref: number, max: number) => d >= max ? 0 : ref / Math.max(ref, d) * Math.min(1, (1 - d / max) * 4);
/** low-pass corner for air, distance and a source behind the head */
export const air = (d: number, behind = 0, haze = 45) => Math.max(450, 17000 / (1 + d / haze) * (1 - .35 * behind));
/** slow wind, 0 to 1, that never comes round again within a ride */
export const gust = (t: number, period: number) => .5 + .5 * (.46 * Math.sin(6.2832 * t / period) + .32 * Math.sin(6.2832 * t / (period * .618) + 1.7) + .22 * Math.sin(6.2832 * t / (period * .367) + 4.1));
export function mulberry(seed: number) { let a = seed >>> 0; return () => { a = (a + 0x6d2b79f5) >>> 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
/** square: the Bastille, late soft returns from far fronts. street: Rue Saint-Antoine. lane: narrow, a dozen strong early ones. close: a square of houses, Place des Vosges. arcade: a low brick vault, dense and bright at once. room: small, furnished */
export type RoomKind = 'square' | 'street' | 'lane' | 'close' | 'arcade' | 'room' | Later;
/** echoes worked out elsewhere: the Temple's hall, and with the bigger map the narrow street, a covered market, the arch of a bridge, the low quay with its one wall */ export type Later = 'hall' | 'narrow' | 'market' | 'vault' | 'port';
export interface Spec { len: number; t60: number; start: number; dark: number; rise: number; rough: number; taps: [number, number][] }
const ROOMS: Record<Exclude<RoomKind, Later>, Spec> = {
  square: { len: 1.1, t60: 1, start: .085, dark: .2, rise: .12, rough: .35, taps: [[128, .5], [205, .42], [290, .3], [380, .18]] },
  street: { len: 1, t60: .95, start: .026, dark: .38, rise: .04, rough: .35, taps: [[29, .95], [50, .75], [74, .5], [101, .42], [150, .26], [205, .16]] },
  lane: { len: .6, t60: .5, start: .007, dark: .34, rise: .012, rough: .12, taps: [[8, 1], [13, .95], [20, .9], [23, .75], [29, .7], [34, .62], [41, .6], [47, .48], [54, .42], [62, .36], [74, .27], [88, .2]] },
  close: { len: 1, t60: .8, start: .06, dark: .18, rise: .12, rough: .5, taps: [[96, .4], [165, .34], [240, .22]] },
  arcade: { len: 1.2, t60: 1.15, start: .006, dark: .45, rise: .015, rough: .1, taps: [[7, .9], [11, 1], [17, .85], [22, .8], [31, .7], [39, .6], [52, .5], [66, .42], [85, .34], [109, .25]] },
  room: { len: .45, t60: .38, start: .004, dark: .4, rise: .008, rough: .08, taps: [[5, 1], [9, .9], [13, .8], [18, .7], [24, .55], [31, .42], [40, .3]] },
};
export function impulse(kind: Exclude<RoomKind, Later>, rate: number, channel: number) { return echo(ROOMS[kind], Object.keys(ROOMS).indexOf(kind) * 100 + 77 + channel * 1000, rate); }
export function echo(spec: Spec, seed: number, rate: number) {
  const { len: seconds, t60, start, dark, rise, taps, rough } = spec, len = Math.round(rate * seconds), h = new Float32Array(len), rnd = mulberry(seed); let lp = 0;
  for (let i = Math.round(start * rate); i < len; i++) { const t = i / rate, k = dark + .3 * Math.exp(-t * 5); lp += k * (rnd() * 2 - 1 - lp); h[i] = lp * Math.exp(-6.91 * t / t60) * Math.min(1, (t - start) / rise); }
  for (const [ms, g] of taps) for (let j = 0; j < 14; j++) { const i = Math.round((ms * (1 + (rnd() - .5) * .07) + j * rough) * rate / 1000); if (i < len) h[i] += g * (rnd() - .5) * 1.6; }
  let e = 0, mean = 0; for (const v of h) mean += v; mean /= len - Math.ceil(start * rate); for (let i = 0; i < len; i++) { h[i] -= i > start * rate ? mean : 0; e += h[i] * h[i]; }
  const g = 1 / Math.sqrt(e), tail = Math.round(rate * .05); for (let i = 0; i < len; i++) h[i] *= g * Math.min(1, (len - 1 - i) / tail); return h;
}
