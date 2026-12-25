/** Where on the ride one can be set down: the ways of the loop and of new areas. Pure numbers, tested in tools/play/where.test.ts. */
import { LOOP, MORE, SQ, unsq, type XZ } from '../world/loop.ts';
export interface Spot { x: number; z: number; /** heading along the way */ turn: number; /** metres moved from where one pointed */ off: number }
const ways = (): XZ[][] => [[...LOOP, LOOP[0]], ...MORE.map(m => m.way)];
/** the point of a way nearest to p, heading whichever way is nearer to `ahead` */
export function toWay(p: XZ, ahead = 0): Spot { let best = 1e9, o: Spot = { x: p[0], z: p[1], turn: 0, off: 0 }; for (const w of ways()) for (let i = 1; i < w.length; i++) { const [ax, az] = w[i - 1], ux = w[i][0] - ax, uz = w[i][1] - az, t = Math.max(0, Math.min(1, ((p[0] - ax) * ux + (p[1] - az) * uz) / (ux * ux + uz * uz || 1))), x = ax + ux * t, z = az + uz * t, d = Math.hypot(p[0] - x, p[1] - z); if (d < best) { best = d; let turn = Math.atan2(-ux, -uz); if (Math.cos(turn - ahead) < 0) turn += Math.PI; o = { x, z, turn: Math.atan2(Math.sin(turn), Math.cos(turn)), off: d }; } } return o; }
/** the very point if one can ride there, else the nearest way. good: may a rider stand on this ground (no wall, no house)? */
export function setDown(p: XZ, good: (x: number, z: number) => boolean, ahead = 0): Spot { const w = toWay(p, ahead), [u, v] = unsq(p), open = Math.hypot(p[0] + 4, p[1]) < 60 || (u > 4 && v > 4 && u < SQ.w - 4 && v < SQ.h - 9); if ((open || w.off < 6) && good(p[0], p[1])) return { ...w, x: p[0], z: p[1], off: 0 }; return w; }
