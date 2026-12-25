// @ts-nocheck
/** A man of the street takes his hat off: his closest level loses the hat and gets the crown of his head (raw/m3/near-<name>-hair.glb, tools/assets/people), some 0.3 MB instead of a whole second man of 2 MB.
 *  Only the closest level: farther off, and until that level has come, he still wears his hat, and so does his shadow. */
import { BufferAttribute } from 'three/webgpu'; import { person, undress } from '../../render/people.ts'; import { white } from '../../world/assets.ts'; import { load } from '../../world/files.ts'; import { FIGURES } from './temple.ts';
/** parts of _look that go with a hat (people.ts hides the same four when it puts on another); another hat is a mesh of its own, named _hat */ const HAT = [7, 8, 9, 10];
const parts = A => { const l = A._look, out = new Uint8Array(l.count); for (let i = 0; i < l.count; i++) out[i] = Math.round(l.getX(i) * 255); return out; };
/** the triangles that are not hat, as a geometry of its own; null if there is no hat in it, false if nothing is left */
export function bared(g) { if (!g.attributes._look || !g.index) return null; const p = parts(g.attributes), x = g.index.array, n = g.index.count, I = new x.constructor(n); let o = 0; for (let i = 0; i < n; i += 3) if (!HAT.includes(p[x[i]])) { I[o++] = x[i]; I[o++] = x[i + 1]; I[o++] = x[i + 2]; } if (o === n) return null; if (!o) return false; const q = g.clone(); q.userData = {}; q.setIndex(new BufferAttribute(I.slice(0, o), 1)); return q; }
/** name: 'customer', 'gentleman', 'oldworkman' or 'workman'; look: the number the actor was made with */
export async function uncover(a, name, look = 0) {
  const src = (await load(FIGURES + 'near-' + name + '-hair')).scene;
  const off = list => { let dyes = null; a.root.traverse(q => (dyes ??= q.userData.dyes)); const tint = dyes?.[look % dyes.length]?.tint;
    for (let i = list.length - 1; i >= 0; i--) { const m = list[i], q = /_hat$/.test(m.name) ? false : bared(m.geometry); if (q === null) continue; const was = m.geometry; if (q) m.geometry = q; else { m.removeFromParent(); list.splice(i, 1); } undress(was); }
    const c = src.clone(true); c.traverse(o => { if (!o.isMesh) return; white(o.geometry); if (tint) { const A = o.geometry.attributes, p = parts(A), C = A.color, out = new Float32Array(C.count * 4); for (let i = 0; i < C.count; i++) { const t = tint[p[i]] ?? [1, 1, 1]; out.set([Math.min(1, C.getX(i) * t[0]), Math.min(1, C.getY(i) * t[1]), Math.min(1, C.getZ(i) * t[2]), C.itemSize > 3 ? C.getW(i) : 1], i * 4); } o.geometry = o.geometry.clone(); o.geometry.setAttribute('color', new BufferAttribute(out, 4)); } o.material = person(o.material.name); o.frustumCulled = false; o.receiveShadow = true; o.visible = false; list.push(o); }); const head = a.bone('head'); head.add(c); for (const old of head.children.filter(k => k !== c && k.userData.crown)) old.removeFromParent(); c.userData.crown = true; };
  const then = a.closer; a.closer = l => { off(l); then?.(l); }; a.uncovered = off; return a;
}
