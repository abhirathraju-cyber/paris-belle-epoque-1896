/** The way in to every place one can walk into (game/rooms/places.ts): no goods, carts or stalls are put there. */
import { FALL } from '../game/rooms/places.ts';
const doors = Object.values(FALL as Record<string, any>).filter(d => d.street || d.floor > -1 && d.floor < 3).map(d => { const s = d.street; /* a street door is given by the way one walks in */ return s ? { x: s.x, z: s.z, nx: Math.sin(s.turn), nz: Math.cos(s.turn), w: 1 } : { x: d.x, z: d.z, nx: d.nx, nz: d.nz, w: Math.min(d.w, 3) }; });
/** is a point before such a door, up to 2.6 m out? more: metres added on every side, for large things */
export const mouth = (x: number, z: number, more = 0) => doors.some(d => { const a = x - d.x, b = z - d.z, out = a * d.nx + b * d.nz; return Math.abs(a * d.nz - b * d.nx) < d.w / 2 + .35 + more && out > -.6 && out < 2.6 + more; });
