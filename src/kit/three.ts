// @ts-nocheck
/** Kit output -> three.js. Merges any number of buildings into one mesh per material and one InstancedMesh per part, so draws stay low. Browser only (paints the sign sheet on a canvas). */
import { BufferAttribute, BufferGeometry, CanvasTexture, Color, Group, InstancedBufferAttribute, InstancedMesh, Matrix4, Mesh, MeshStandardNodeMaterial, SRGBColorSpace, type Material } from 'three/webgpu';
import { paintSign, signKey, signPx } from './signpaint.ts';
import { partMesh } from './parts.ts';
import { sootUV } from './sootsheet.ts';
import type { Built, SignQuad } from './types.ts';

const geo = (p, n, t, c, i) => { const g = new BufferGeometry(); g.setAttribute('position', new BufferAttribute(p, 3)); g.setAttribute('normal', new BufferAttribute(n, 3)); g.setAttribute('uv', new BufferAttribute(t, 2)); if (c) g.setAttribute('color', new BufferAttribute(c, 4, true)); g.setIndex(new BufferAttribute(i, 1)); return g; };
const cat = (C, l) => { const o = new C(l.reduce((s, a) => s + a.length, 0)); let k = 0; for (const a of l) { o.set(a, k); k += a.length; } return o; };
const catI = (l, n) => { const o = new Uint32Array(l.reduce((s, a) => s + a.length, 0)); let k = 0, b = 0; l.forEach((a, j) => { for (let i = 0; i < a.length; i++) o[k++] = a[i] + b; b += n[j] / 3; }); return o; };

export interface Options { material: (name: string) => Material; /** glass with a room behind (attributes room, drape) */ window: Material; shadows?: boolean; signs?: SignSheet }
export function toThree(list: Built[], o: Options): Group {
  const g = new Group(), mats = new Map(), parts = new Map(), sheet = o.signs ?? new SignSheet(list.flatMap((b) => b.signs)), sh = o.shadows ?? true;
  for (const b of list) { for (const m of b.meshes) { const uv = m.material === 'sign' ? sheet.map(m.uv, b.signs) : m.uv; if (!mats.has(m.material)) mats.set(m.material, []); mats.get(m.material).push({ ...m, uv, soot: m.soil && sootUV(m.soil, b.soots) }); } for (const q of b.instances) { const k = q.part + '|' + q.material; if (!parts.has(k)) parts.set(k, []); parts.get(k).push(q); } }
  for (const [k, l] of mats) { const x = geo(cat(Float32Array, l.map((m) => m.position)), cat(Float32Array, l.map((m) => m.normal)), cat(Float32Array, l.map((m) => m.uv)), cat(Uint8Array, l.map((m) => m.color)), catI(l.map((m) => m.index), l.map((m) => m.position.length))); const soot = l.every((m) => m.soot); if (soot) x.setAttribute('soot', new BufferAttribute(cat(Float32Array, l.map((m) => m.soot)), 2)); const M = new Mesh(x, k === 'sign' ? sheet.material() : o.material(soot ? k + '_sooted' : k)); M.name = k; M.castShadow = sh && k !== 'glass'; M.receiveShadow = true; if (k === 'glass') M.renderOrder = 5; g.add(M); }
  for (const [k, l] of parts) { const [part, mat] = k.split('|'), p = partMesh(part), m = cat(Float32Array, l.map((q) => q.matrices)), t = cat(Float32Array, l.map((q) => q.tints)), n = m.length / 16, x = geo(p.position, p.normal, p.uv, p.color, p.index), M = new InstancedMesh(x, o.material(mat), n); M.name = part; M.instanceMatrix = new InstancedBufferAttribute(m, 16); const rgb = new Float32Array(n * 3); for (let i = 0; i < n; i++) { const s = 0.45 + 0.55 * t[i * 4 + 3]; rgb[i * 3] = t[i * 4] * s; rgb[i * 3 + 1] = t[i * 4 + 1] * s; rgb[i * 3 + 2] = t[i * 4 + 2] * s; } M.instanceColor = new InstancedBufferAttribute(rgb, 3); M.castShadow = sh; M.receiveShadow = true; M.computeBoundingSphere(); g.add(M); }
  const r = list.map((b) => b.rooms).filter(Boolean); if (r.length) { const x = geo(cat(Float32Array, r.map((q) => q.position)), cat(Float32Array, r.map((q) => q.normal)), cat(Float32Array, r.map((q) => q.uv)), null, catI(r.map((q) => q.index), r.map((q) => q.position.length))); x.setAttribute('room', new BufferAttribute(cat(Float32Array, r.map((q) => q.room)), 4)); x.setAttribute('drape', new BufferAttribute(cat(Float32Array, r.map((q) => q.drape)), 4)); const M = new Mesh(x, o.window); M.name = 'window'; M.castShadow = sh; M.receiveShadow = true; g.add(M); }
  return g;
}
/** letters painted on one canvas: shop fascias, street plates, wall adverts */
export class SignSheet {
  size = 4096; canvas; at = new Map(); tex; mat;
  constructor(signs: SignQuad[]) {
    const S = this.size, c = this.canvas = document.createElement('canvas'); c.width = c.height = S; const x = c.getContext('2d'); x.fillStyle = '#222'; x.fillRect(0, 0, S, S); const todo = new Map(); for (const q of signs) todo.set(this.key(q), q);
    const px = signPx; let X = 2, Y = 2, H = 0;
    for (const q of [...todo.values()].sort((a, b) => px(b)[1] - px(a)[1])) { const [w, h] = px(q); if (X + w + 4 > S) { X = 2; Y += H + 4; H = 0; } if (Y + h > S) { console.warn('sign sheet full', q.text); this.at.set(this.key(q), [0, 0, 1 / S, 1 / S]); continue; } this.paint(x, q, X, Y, w, h); this.at.set(this.key(q), [X / S, 1 - (Y + h) / S, w / S, h / S]); X += w + 4; H = Math.max(H, h); }
  }
  key(q) { return signKey(q); }
  map(uv, signs) { const o = uv.slice(); for (const q of signs) { const a = this.at.get(this.key(q)); if (a) for (let i = q.vertex; i < q.vertex + q.count; i++) { o[i * 2] = a[0] + uv[i * 2] * a[2]; o[i * 2 + 1] = a[1] + uv[i * 2 + 1] * a[3]; } } return o; }
  material() { if (this.mat) return this.mat; const t = this.tex = new CanvasTexture(this.canvas); t.colorSpace = SRGBColorSpace; t.anisotropy = 8; const m = this.mat = new MeshStandardNodeMaterial({ map: t, color: 0xd2cec4, roughness: 0.72 }); m.name = 'sign'; return m; }
  paint(c, q, x, y, w, h) { paintSign(c, q, x, y, w, h); }
}
