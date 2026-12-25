// @ts-nocheck
/** Things that are only out at certain hours: shop goods by day, shutters by night. A place (Matrix4) or a solid with h = [from, to] in hours is there between the two; from > to runs through midnight. Hours are inferred. */
import { stage } from './files.ts';
const out = (h, t) => h[0] < h[1] ? t >= h[0] && t < h[1] : t >= h[0] || t < h[1], AWAY = [1e9, 1e9];
/** lets a Spread follow the clock: things out of their hours count as infinitely far; their solids give way */
export function hours(spread, solids = []) { const was = spread.update.bind(spread), timed = solids.filter(s => s.h).map(s => ({ s, r: s.r })); let then = null;
  spread.update = (x, z, all = false) => { const t = stage()?.state?.t ?? 13; if (then === null || Math.abs(t - then) > .01) { then = t; for (const k of spread.kinds) { let n = false; k.xz0 ??= k.xz; k.places.forEach((m, i) => { if (!m.h) return; if (k.xz === k.xz0) k.xz = k.xz0.slice(); const q = out(m.h, t) ? k.xz0[i] : AWAY; if (k.xz[i] !== q) { k.xz[i] = q; n = true; } }); if (n) k.at = [1e9, 1e9]; } for (const { s, r } of timed) s.r = out(s.h, t) ? r : -9; } was(x, z, all); }; return spread; }
/** when a shop opens and shuts */ export { open } from '../kit/hours.ts';
