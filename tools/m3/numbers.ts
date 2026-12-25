/** House numbers of a street from the Base Adresse Nationale (open licence), matched to the houses of raw/m3/world. Numbers are today's; checked against Atget's numbered pictures for the Rue des Rosiers.
 *   npx tsx tools/m3/numbers.ts "rue des rosiers" a1-rosiers 56 */
import { readFileSync, writeFileSync } from 'node:fs'; import { wgsToLocal } from '../../src/world/origin.ts';
const [, , street, areaId, last] = process.argv, A = JSON.parse(readFileSync(`raw/m3/world/${areaId}.json`, 'utf8')), out: any[] = [];
const seg = (p: number[], a: number[], b: number[]) => { const x = b[0] - a[0], z = b[1] - a[1], t = Math.max(0, Math.min(1, ((p[0] - a[0]) * x + (p[1] - a[1]) * z) / (x * x + z * z || 1))); return Math.hypot(p[0] - a[0] - x * t, p[1] - a[1] - z * t); };
const seen = new Set<string>(); for (let n = 1; n <= +last; n++) {
  const r = await fetch(`https://api-adresse.data.gouv.fr/search/?q=${encodeURIComponent(`${n} ${street}`)}&citycode=75104&type=housenumber&limit=3`, { headers: { 'User-Agent': 'paris-refs/1.0' } }); if (!r.ok) { console.log(n, r.status); continue; }
  for (const f of ((await r.json()) as any).features) { const q = f.properties; if (seen.has(q.label) || parseInt(q.housenumber) !== n || q.street?.toLowerCase() !== street) continue; seen.add(q.label); const p = wgsToLocal(f.geometry.coordinates[0], f.geometry.coordinates[1]); let best = 1e9, id = ''; for (const b of A.buildings) for (const e of b.fronts) { const d = seg(p, e.a, e.b); if (e.street?.toLowerCase() === street && d < best) { best = d; id = b.id; } } out.push({ no: q.housenumber, at: p.map(v => Math.round(v * 10) / 10), house: id, off: Math.round(best * 10) / 10 }); }
  await new Promise(k => setTimeout(k, 60));
}
writeFileSync(`raw/m3/world/numbers-${street.replace(/\W+/g, '-')}.json`, JSON.stringify(out, null, 1)); for (const o of out) console.log(o.no, o.house, o.off, o.at.join(','));
