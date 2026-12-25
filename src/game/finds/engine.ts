/** Finds: small things to notice. This file is pure: it gets a picture of the moment and says which Find has just been made. Tested in Node by tools/play/finds.test.ts. */
export type XZ = [number, number];
export type When =
  /** stand still */ | { do: 'stop'; secs: number } | { do: 'ring' } | { do: 'hat' } | { do: 'lamp' } | { do: 'eat' }
  /** look at a point: the middle of the picture within so many degrees of it */ | { do: 'look'; to: [number, number, number]; within: number; secs: number }
  | { do: 'trick'; name: 'Wheelie' | 'Balance' | 'Back wheel' | 'No hands' | 'Skid'; secs: number } | { do: 'buy'; item: string } | { do: 'drink'; item: string } | { do: 'sit'; secs: number };
/** What happens when it is made, out of what the streets already have */
export interface Stage { /** a passer-by says this; with nobody near, nobody does */ say?: { fr: string; en: string }; /** the nearest people turn, with this gesture */ gather?: 'point' | 'clap' | 'laugh' | 'idle_a'; /** they turn to this point; else to the rider */ at?: [number, number, number]; /** one of the scenes of src/life/scenes.ts */ scene?: string; crumbs?: true; noise?: string[]; /** some of them hurry off towards this */ run?: XZ; lamplighter?: true }
export interface Find {
  id: string; street: string; title: string; riddle: string; /** the dry line, shown when it is made */ line: string; /** what is known, for the journal */ fact?: string; /** where that comes from; see "Finds" in docs/SOURCES.md */ src?: string; /** made up for the game */ invented?: true;
  /** what regulars say about it over a glass, in turn: where and when, not the answer */ talk?: [string, string][];
  /** one point, or the points of a line along a street */ at: XZ[]; r: number; when: When; /** only between these hours; the second may be past 24 */ hours?: [number, number]; /** only in the first minutes of a quarter of an hour */ quarter?: true; /** true: only in rain; false: only when dry */ wet?: boolean; foot?: true; stage: Stage }
export interface Moment { x: number; z: number; v: number; mode: 'ride' | 'foot' | 'sit' | 'none'; room: string | null; t: number; wet: boolean; eye: [number, number, number]; /** unit vector */ dir: [number, number, number]; trick: string; held: number }
export interface Event { k: 'ring' | 'hat' | 'lamp' | 'eat' | 'buy' | 'drink'; item?: string; on?: boolean }
export const gap = (p: XZ, l: XZ[]): number => { if (l.length === 1) return Math.hypot(p[0] - l[0][0], p[1] - l[0][1]); let d = 1e9; for (let i = 1; i < l.length; i++) { const [ax, az] = l[i - 1], ux = l[i][0] - ax, uz = l[i][1] - az, t = Math.max(0, Math.min(1, ((p[0] - ax) * ux + (p[1] - az) * uz) / (ux * ux + uz * uz || 1))); d = Math.min(d, Math.hypot(p[0] - ax - ux * t, p[1] - az - uz * t)); } return d; };
export const inHours = (t: number, h?: [number, number]) => !h || (t >= h[0] && t < h[1]) || (t + 24 >= h[0] && t + 24 < h[1]);
export const angle = (m: Moment, to: [number, number, number]) => { const x = to[0] - m.eye[0], y = to[1] - m.eye[1], z = to[2] - m.eye[2], l = Math.hypot(x, y, z) || 1; return Math.acos(Math.max(-1, Math.min(1, (x * m.dir[0] + y * m.dir[1] + z * m.dir[2]) / l))) * 180 / Math.PI; };
export function engine(finds: Find[], kept: string[] = []) {
  const known = new Set(finds.map(f => f.id)), /** also those of streets that are not loaded now: they are kept */ found = new Set(kept), held = new Map<string, number>();
  const here = (f: Find, m: Moment) => gap([m.x, m.z], f.at) <= f.r && inHours(m.t, f.hours) && (f.wet === undefined || f.wet === m.wet) && (!f.quarter || (m.t * 60) % 15 < 2.5) && (!f.foot || m.mode === 'foot') && m.mode !== 'none';
  /** is it being done now? Things that take time are counted */
  const does = (f: Find, m: Moment, e: Event[]): boolean | 'now' => { const w = f.when, still = Math.abs(m.v) < .35; switch (w.do) {
    case 'stop': return still && !m.room && m.mode !== 'sit'; case 'sit': return m.mode === 'sit'; case 'look': return !m.room && angle(m, w.to) <= w.within; case 'trick': return m.trick === w.name;
    case 'buy': case 'drink': return e.some(q => q.k === w.do && q.item === w.item) && 'now'; case 'lamp': return e.some(q => q.k === 'lamp' && q.on) && 'now'; default: return e.some(q => q.k === w.do) && 'now'; } };
  return { finds, found, get count() { let n = 0; for (const i of found) if (known.has(i)) n++; return n; }, /** seconds counted so far */ held,
    step(dt: number, m: Moment, e: Event[] = []): Find | null { for (const f of finds) { if (found.has(f.id)) continue; if (!here(f, m)) { held.delete(f.id); continue; } const d = does(f, m, e); if (!d) { held.delete(f.id); continue; } const secs = 'secs' in f.when ? f.when.secs : 0, n = (held.get(f.id) ?? 0) + dt; if (d !== 'now' && n < secs) { held.set(f.id, n); continue; } held.delete(f.id); found.add(f.id); return f; } return null; } };
}
