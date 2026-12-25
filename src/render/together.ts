// @ts-nocheck
/** A person's skin, hair and clothes change together or not at all.
 *  The library builds a shader when a thing is first drawn with it, and until then the thing is left out (still.ts). When somebody was given the light of a room part by part, or all at once but unprepared,
 *  his skin, which has the heaviest shader, was missing for seconds: a coat and a cap walked about (churches, 24 Dec 2026).
 *
 *  const ready = tailor(scene); if (ready(pairs)) for (const [mesh, material] of pairs) mesh.material = material
 *
 *  ready() asks for what is not there yet and says true when every one of the pairs can be drawn. Call it again, a few times a second, until it does; till then everybody keeps on what he has. */
import { parade } from './still.ts'
/** one order after the other: parade() does not wait for what another call has begun */ let line = Promise.resolve();
export function tailor(scene) {
  const sent = new Map(), key = ([o, m]) => o.geometry.uuid + [m].flat().map(q => q.uuid).join();
  return pairs => {
    const fresh = pairs.filter(p => !sent.has(key(p))), keys = fresh.map(key); let all = true; for (const p of pairs) if (sent.get(key(p)) !== true) { all = false; break; }
    if (fresh.length) { for (const k of keys) sent.set(k, false); const done = () => { for (const k of keys) sent.set(k, true); }; line = line.then(() => parade(scene, fresh.map(([o, m]) => Object.create(o, { material: { value: m } })))).then(done, done); }
    return all;
  };
}
/** every mesh of a figure that has not the wanted material yet, with the one it should have. as: material -> material, itself if it is right already */
export const parts = (body, as) => { const l = []; body.traverse(o => { if (!o.isMesh || !o.material) return; const m = Array.isArray(o.material) ? o.material.map(as) : as(o.material); if ([m].flat().some((q, i) => q !== [o.material].flat()[i])) l.push([o, m]); }); return l; };
