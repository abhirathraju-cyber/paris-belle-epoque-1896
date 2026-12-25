// @ts-nocheck
/** One file per build of horse, many horses: coat, side of the mane, proportions, carriage of the head and ears, all as data.
 *  import { dressHorse } from '../../tools/assets/horse/looks.js'; dressHorse(await actor('horse_percheron'), 'iron') */
import { BufferAttribute, BufferGeometry, Quaternion, Vector3 } from 'three/webgpu';
/** coat: null = the file's own colours. mirror: mane falls to the left (L and R nodes change sides). size: across, up, along.
 *  neck, head: thickness and size against the file. up: head carried higher (radians, + up). ears: how far back they lie. lively: 0 tired to 1 */
export const LOOKS = {
  // heavy greys for the omnibus and wagons
  dapple: { coat: null, size: [1.06, .985, 1], neck: 1.06, head: 1, up: .05, ears: .05, lively: .8 },
  white: { coat: 'white', mirror: true, size: [1.0, 1.015, 1.0], neck: .94, head: 1.05, up: -.17, ears: .30, lively: .4 },
  iron: { coat: 'iron', size: [1.10, .955, .99], neck: 1.14, head: .96, up: .17, ears: -.05, lively: 1 },
  flea: { coat: 'flea', mirror: true, size: [1.03, .975, 1.0], neck: 1.0, head: 1.04, up: -.08, ears: .22, lively: .5 },
  // cab horses
  bay: { coat: null, size: [.97, 1, 1], neck: 1, head: 1, up: -.06, ears: .15, lively: .6 },
  brown: { coat: 'dark', mirror: true, size: [.93, 1.01, 1], neck: .93, head: 1.03, up: -.17, ears: .35, lively: .3 },
  chestnut: { coat: 'chestnut', size: [.95, .975, .99], neck: .97, head: .98, up: .03, ears: .05, lively: .8 },
  old: { coat: 'flea', mirror: true, size: [.91, .99, 1], neck: .9, head: 1.04, up: -.21, ears: .4, lively: .2 },
};
export const TEAM = ['white', 'flea', 'iron'], WAGON = ['dapple', 'flea', 'iron', 'white'], CAB = ['bay', 'old', 'brown', 'chestnut'];
const dyed = new WeakMap(), X = new Vector3(1, 0, 0), Z = new Vector3(0, 0, 1), q = new Quaternion();
export function dye(g, coat) {
  const src = g.getAttribute('_coat_' + coat); if (!src) return g; let m = dyed.get(g); if (!m) dyed.set(g, m = new Map()); if (m.has(coat)) return m.get(coat);
  const o = new BufferGeometry(), c = g.getAttribute('color'), a = new Float32Array(src.count * 4); for (const k in g.attributes) if (!k.startsWith('_coat')) o.setAttribute(k, g.attributes[k]); o.setIndex(g.index); for (const r of g.groups) o.addGroup(r.start, r.count, r.materialIndex); o.boundingBox = g.boundingBox; o.boundingSphere = g.boundingSphere;
  for (let i = 0; i < src.count; i++) { a[i * 4] = src.getX(i); a[i * 4 + 1] = src.getY(i); a[i * 4 + 2] = src.getZ(i); a[i * 4 + 3] = c.getW(i); } o.setAttribute('color', new BufferAttribute(a, 4)); m.set(coat, o); return o;
}
export function dressHorse(h, look, seed = Math.random() * 100) {
  const L = typeof look === 'string' ? LOOKS[look] : look, b = n => h.root.getObjectByName(n); if (L.coat) for (const m of h.byLod.flat()) m.geometry = dye(m.geometry, L.coat);
  h.root.scale.set((L.mirror ? -1 : 1) * L.size[0], L.size[1], L.size[2]); const neck = b('neck1'), head = b('head'), n2 = b('neck2'); neck.scale.x = L.neck; head.scale.set(L.head / L.neck, L.head, L.head);
  // small turns on top of whatever clip is playing; the clip's own value is remembered in case the mixer leaves a still bone alone
  const parts = [neck, n2, head, b('earL'), b('earR')].map(o => ({ o, base: o.quaternion.clone(), wrote: new Quaternion(9, 9, 9, 9) })); let t = seed; const old = h.after;
  const turn = (p, x, z = 0) => { if (!p.o.quaternion.equals(p.wrote)) p.base.copy(p.o.quaternion); p.o.quaternion.copy(p.base); if (x) p.o.quaternion.multiply(q.setFromAxisAngle(X, x)); if (z) p.o.quaternion.multiply(q.setFromAxisAngle(Z, z)); p.wrote.copy(p.o.quaternion); };
  h.after = (dt, dist) => { old?.(dt, dist); if (dist > 60) return; t += dt; const k = L.lively, nod = .035 * k * Math.sin(t * .43) + .02 * Math.sin(t * 1.1 + 2); const flick = s => { const w = Math.sin(t * (.61 + s * .13) + s * 4) * Math.sin(t * .37 + s); return w > .55 ? (w - .55) * 2.1 * k : 0; };
    turn(parts[0], L.up * .55 + nod); turn(parts[1], L.up * .45); turn(parts[2], -L.up * .75 - nod * .6, .03 * k * Math.sin(t * .31)); for (const s of [0, 1]) { const f = flick(s + 1); turn(parts[3 + s], -L.ears - f * .6, (s ? -1 : 1) * f); } };
  h.look = L; return h;
}
