/** Streets of 1896: names and centre lines, from data/streets.json (public/world/streets.json at run time). */
import type { XZ } from './origin.ts';
export interface Street { name: string; /** metres between the house fronts */ width: number; line: XZ[] }
export async function loadStreets(base = '/world/'): Promise<Street[]> { const r = await fetch(base + 'streets.json'); if (!r.ok) throw new Error(`${r.status} streets.json`); return r.json(); }
/** nearest street to a place, and how far its centre line is */
export function nearestStreet(l: Street[], x: number, z: number): { street: Street | null; d: number } {
  let d = Infinity, street: Street | null = null;
  for (const s of l) for (let i = 1; i < s.line.length; i++) { const [ax, az] = s.line[i - 1], ux = s.line[i][0] - ax, uz = s.line[i][1] - az, t = Math.max(0, Math.min(1, ((x - ax) * ux + (z - az) * uz) / (ux * ux + uz * uz || 1))), e = Math.hypot(x - ax - ux * t, z - az - uz * t); if (e < d) { d = e; street = s; } }
  return { street, d };
}
