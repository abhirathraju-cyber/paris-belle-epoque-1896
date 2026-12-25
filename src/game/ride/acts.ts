/** Things done with the whole body, as a few places in time: getting on and off, falling and getting up, hat, lamp, jog. Frames: 'bike' = the bicycle's (on its left is -x), 'self' = the person's own. */
import type { Pose } from './rig.ts';
export type Key = [number, Partial<Pose>];
const mix = (p0: number[], p1: number[], p2: number[], p3: number[], t: number[], s: number) => p1.map((_, i) => { // cubic through uneven times
  const [t0, t1, t2, t3] = t, d = t2 - t1, m1 = t1 === t0 ? 0 : (p2[i] - p0[i]) / (t2 - t0) * d, m2 = t3 === t2 ? 0 : (p3[i] - p1[i]) / (t3 - t1) * d, s2 = s * s, s3 = s2 * s; return (2 * s3 - 3 * s2 + 1) * p1[i] + (s3 - 2 * s2 + s) * m1 + (3 * s2 - 2 * s3) * p2[i] + (s3 - s2) * m2; });
const FULL = { p: [0, .965, 0], pr: [0, 0, 0], sp: [0, 0, 0], hd: [0, 0, 0], hl: [-.24, .93, -.03], hr: [.24, .93, -.03], gl: [0], gr: [0], fl: [-.11, .094, .01, 0, .12], fr: [.11, .094, .01, 0, -.12] };
export const STAND: Pose = FULL;
/** what a key leaves out stays as the key before it */ export const fill = (keys: Key[]): Key[] => { let was: any = FULL; return keys.map(([t, p]) => { was = { ...was, ...p }; return [t, was]; }); };
export function at(keys: Key[], t: number): Pose { let i = 0; while (i < keys.length - 2 && keys[i + 1][0] <= t) i++; const a = keys[Math.max(0, i - 1)], b = keys[i], c = keys[i + 1] ?? b, d = keys[i + 2] ?? c, s = Math.max(0, Math.min(1, (t - b[0]) / (c[0] - b[0] || 1))), o: any = {}; for (const k in b[1]) o[k] = mix((a[1] as any)[k], (b[1] as any)[k], (c[1] as any)[k], (d[1] as any)[k], [a[0], b[0], c[0], d[0]], s); return o; }
const GL = [-.236, 1.155, -.05], GR = [.236, 1.155, -.05];
/** off to the left: weight on the left pedal, the right leg back and over the wheel, down beside the bicycle. Ends standing at x -.5 */
export const OFF = fill([[0, { p: [0, 1.0, .33], pr: [.2, 0, 0], sp: [.25, 0, 0], hl: GL, hr: GR, gl: [1], gr: [1], fl: [-.14, .24, .15, .1], fr: [.14, .55, .10, .1] }],
  [.32, { p: [-.07, 1.14, .24], pr: [.42, 0, .05], sp: [.3, 0, 0], hd: [-.25, 0, 0], fr: [.2, .62, .62, .7] }],
  [.58, { p: [-.13, 1.15, .18], pr: [.62, .12, .10], sp: [.22, 0, 0], hd: [-.35, 0, 0], fr: [.12, 1.02, .98, 1.1] }], [.64, { gr: [1] }],
  [.82, { p: [-.24, 1.08, .16], pr: [.42, .08, .02], fr: [-.36, .82, .86, .8], hr: [.12, 1.06, .12], gr: [0] }],
  [1.08, { p: [-.38, .95, .13], pr: [.14, 0, -.04], sp: [.16, 0, 0], hd: [.05, 0, 0], fr: [-.42, .11, .22, .1], fl: [-.17, .24, .15, .1], hr: [-.02, 1.0, .30] }],
  [1.34, { p: [-.49, .955, .17], pr: [.08, -.28, 0], sp: [.12, -.2, 0], fl: [-.50, .30, .20, .4], fr: [-.46, .094, .25] }],
  [1.58, { p: [-.53, .965, .19], pr: [.02, -.36, 0], sp: [.08, -.28, 0], hd: [.12, .1, 0], fl: [-.64, .094, .13, 0, .0] }], [1.95, { hr: [-.05, .98, .30] }]]);          // the left hand keeps its grip until he has both feet down
export const OFF_T = 1.95;
/** a limb that swings as he runs. phase 0..1 of a whole stride, v metres a second */
export function jog(ph: number, v: number): Pose {
  const stride = 1.05 + v * .33, duty = .36, reach = stride * duty, /* the ankle as high as the sole asks for: over the heel, flat, over the ball */ up = (f: number) => .094 * Math.cos(f) + Math.max(-.055 * Math.sin(f), .128 * Math.sin(f)), /* and as far forward, so that the ball stays on its spot while the heel rises */ on = (f: number) => f > 0 ? -.128 + .128 * Math.cos(f) - .094 * Math.sin(f) : 0, leg = (q: number, s: number) => { q -= Math.floor(q); if (q < duty) { const u = q / duty, f = -.12 + 1.38 * Math.max(0, u - .4) ** 1.4; return [s * .055, up(f), -reach * .44 + reach * u + on(f), f, 0]; } const u = (q - duty) / (1 - duty), e = u * u * (3 - 2 * u), f = .675 * (1 - e) * (1 - .1 * u) - .12; return [s * .055, up(f) + .36 * Math.sin(Math.PI * Math.min(1, u * 1.08) ** .85) * (1 - u * .25), reach * .56 - reach * e - .10 * Math.sin(Math.PI * u) + on(f), f, 0]; };
  const sw = Math.cos((ph - .02) * 6.2832), bob = -.028 * Math.cos((ph * 2 - duty) * 6.2832), arm = (s: number, k: number) => [s * (.23 - .07 * Math.max(0, k)), 1.10 + .13 * Math.max(0, k), -.16 - .25 * k];
  return { p: [.012 * Math.cos((ph - duty / 2) * 6.2832), .925 + bob, 0], pr: [.13, -.10 * sw, 0], sp: [.08, .24 * sw, 0], hd: [-.12, -.12 * sw, 0], fr: leg(ph, 1), fl: leg(ph + .5, -1), hr: arm(1, -sw), hl: arm(-1, sw) };
}
/** the fall, told in the person's own frame laid along the road: over sideways, sits up surprised, on his knees, up, brushes down, cap back on. Marks: 1.55 sees the cap, 2.55 has it, 4.3 on again */
export const FALL = fill([[0, { p: [0, .98, .1], pr: [.4, 0, 0], sp: [.3, 0, 0], hl: [-.3, 1.0, -.3], hr: [.3, 1.0, -.3], fl: [-.18, .3, .1, .2], fr: [.18, .4, .1, .2] }],
  [.28, { p: [-.18, .72, -.1], pr: [.65, .1, .55], sp: [.35, 0, .2], hd: [-.4, 0, 0], hl: [-.55, .35, -.55], hr: [.05, .85, -.7], fl: [-.12, .2, .45, .8], fr: [.25, .45, .45, .8] }],
  [.55, { p: [-.4, .28, -.2], pr: [.55, .3, 1.15], sp: [.2, 0, .1], hd: [-.35, 0, -.3], hl: [-.85, .06, -.65], hr: [-.35, .5, -.85], fl: [.05, .12, .5, .9], fr: [.15, .4, .4, .8] }],
  [.85, { p: [-.48, .16, -.25], pr: [.1, .7, 1.05], hl: [-1.05, .05, -.45], hr: [-.55, .3, -.75], fl: [.2, .1, .15, .6], fr: [.12, .42, .1, .5] }],
  [1.3, { p: [-.45, .13, -.2], pr: [-.45, .5, .1], sp: [.35, 0, 0], hd: [0, 0, 0], hl: [-.82, .06, .12], hr: [-.12, .06, .15], fl: [-.62, .1, -.92, -.35, .3], fr: [-.18, .1, -.78, -.3, -.2] }],
  [1.75, { p: [-.45, .13, -.2], pr: [-.35, .5, 0], sp: [.45, .2, 0], hd: [.05, .7, 0], hl: [-.8, .06, .1], hr: [-.42, .95, -.42] }],
  [2.1, { hd: [.05, -.8, .1], hr: [-.4, 1.0, -.44], sp: [.4, -.2, 0] }],
  [2.55, { p: [-.42, .42, -.3], pr: [.75, 0, 0], sp: [.45, 0, 0], hd: [-.2, 0, 0], hl: [-.7, .08, -.75], hr: [-.15, .08, -.85], fl: [-.52, .12, -.35, .2], fr: [-.25, .12, .15, 1.3] }],
  [3.0, { p: [-.42, .80, -.35], pr: [.6, 0, 0], sp: [.4, 0, 0], hl: [-.62, .62, -.6], hr: [-.18, .55, -.65], fl: [-.54, .094, -.38], fr: [-.28, .14, -.1, .5] }],
  [3.4, { p: [-.42, .95, -.36], pr: [.12, 0, 0], sp: [.15, 0, 0], hd: [.35, 0, 0], hl: [-.62, .95, -.48], hr: [-.2, .95, -.5], fr: [-.31, .094, -.36] }],
  [3.65, { sp: [.45, 0, 0], pr: [.25, 0, 0], hl: [-.58, .72, -.62], hr: [-.26, .72, -.62] }], [3.85, { hl: [-.6, .92, -.56], hr: [-.24, .92, -.58] }], [4.05, { hl: [-.56, .66, -.62], hr: [-.28, .66, -.62] }],
  [4.3, { p: [-.42, .965, -.36], pr: [0, 0, 0], sp: [.05, 0, 0], hd: [.12, 0, 0], hl: [-.62, .95, -.42], hr: [-.28, 1.60, -.56] }], [4.5, { hr: [-.30, 1.64, -.54], hd: [.18, 0, 0] }], [4.75, { hr: [-.2, 1.1, -.5], hd: [.2, -.3, 0] }],
  [5.1, { p: [-.38, .74, -.22], pr: [.85, -.3, 0], sp: [.4, 0, 0], hd: [-.1, 0, 0], hl: [-.12, .50, -.62], hr: [.10, .48, -.22], fl: [-.60, .094, -.42], fr: [-.36, .10, .06, .3] }],
  [5.65, { p: [-.50, .955, .06], pr: [.06, 0, 0], sp: [.08, 0, 0], hd: [.12, -.2, 0], hl: [-.34, 1.08, .02], hr: [-.05, .98, .30], fl: [-.63, .094, .0, 0, .12], fr: [-.42, .094, .16] }]]);
export const FALL_T = 5.65;
/** the cap lifted and put back; right arm only */ export const HAT_T = 1.5;
export const hatHand = (t: number): [number, number[]] => { const k = Math.min(1, t / .32) * Math.min(1, (HAT_T - t) / .3), l = Math.max(0, Math.min(1, (t - .32) / .22)) * Math.max(0, Math.min(1, (1.15 - t) / .22)); return [k * k * (3 - 2 * k), [.17 + .05 * l, 1.64 + .05 * l, -.17 - .12 * l]]; };
