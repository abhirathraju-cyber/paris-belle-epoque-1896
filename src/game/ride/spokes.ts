// @ts-nocheck
/** Spokes are 2 mm of wire, far thinner than a dot of the picture. While the wheel turns they can only sparkle, so from walking pace on they give way to what the eye sees then: a thin veil, denser towards the hub and when looked at along the wheel. */
import { DoubleSide, Matrix4, Mesh, MeshStandardNodeMaterial, RingGeometry, BufferGeometry, BufferAttribute, Vector3 } from 'three/webgpu'; import { cameraPosition, float, normalWorldGeometry, positionLocal, positionWorld, uniform, vec4 } from 'three/tsl'; import { white } from '../../world/assets.ts';
const COUNT = { wheelF: 32, wheelR: 40 }, WIRE = .002, IN = .024, OUT = .300;
/** takes the long wires out of the parts of the wheels (they become parts of their own, of one shared material) and returns that material's meshes and the veils */
export function spokes(bike, parts, part) {
  bike.updateMatrixWorld(true); const wires = [], veils = [], made = new Map(), v = new Vector3(), M = new Matrix4();
  for (const key of ['wheelF', 'wheelR']) { const w = part(key); if (!w) continue; const back = w.matrixWorld.clone().invert();
    for (const q of [...parts]) { if (!/steel/.test(q.material.name) || !q.geometry.index) continue; let p = q.parent; while (p && p !== w) p = p.parent; if (!p) continue; M.multiplyMatrices(back, q.matrixWorld);
      const a = q.geometry.attributes, x = q.geometry.index, R = new Float32Array(a.position.count); for (let i = 0; i < R.length; i++) { v.fromBufferAttribute(a.position, i).applyMatrix4(M); R[i] = Math.hypot(v.y, v.z); }
      const keep = [], long = []; for (let i = 0; i < x.count; i += 3) { const t = [x.getX(i), x.getX(i + 1), x.getX(i + 2)], r = t.map(k => R[k]); (Math.max(...r) - Math.min(...r) > .1 ? long : keep).push(...t); } if (!long.length) continue;
      const at = new Map(), I = long.map(k => { if (!at.has(k)) at.set(k, at.size); return at.get(k); }), g = new BufferGeometry(); for (const n in a) { const s = a[n], A = new Float32Array(at.size * s.itemSize); for (const [from, to] of at) for (let c = 0; c < s.itemSize; c++) A[to * s.itemSize + c] = s.getComponent(from, c); g.setAttribute(n, new BufferAttribute(A, s.itemSize)); } g.setIndex(I);
      q.geometry = q.geometry.clone(); q.geometry.setIndex(keep); if (!made.has(q.material)) { const m = q.material.clone(); m.name = 'steel-wire'; made.set(q.material, m); }
      const s = new Mesh(g, made.get(q.material)); s.name = 'wire'; s.position.copy(q.position); s.quaternion.copy(q.quaternion); s.scale.copy(q.scale); s.castShadow = false; s.receiveShadow = true; s.frustumCulled = false; q.parent.add(s); wires.push(s); }
    const m = new MeshStandardNodeMaterial({ side: DoubleSide, transparent: true, depthWrite: false }), show = uniform(0), r = positionLocal.xy.length().max(.02), thick = float(COUNT[key] * WIRE).div(r.mul(6.2832)), along = normalWorldGeometry.dot(cameraPosition.sub(positionWorld).normalize()).abs().max(.06);
    m.name = 'wheel-veil'; m.colorNode = vec4(.30, .295, .28, 1); m.roughnessNode = float(.5); m.metalnessNode = float(.35); m.opacityNode = thick.div(along).negate().exp().oneMinus().mul(show); const d = new Mesh(white(new RingGeometry(IN, OUT, 48, 1)), m); d.rotation.y = Math.PI / 2; d.name = 'veil'; d.frustumCulled = false; d.castShadow = false; d.receiveShadow = true; w.add(d); d.userData.show = show; veils.push(d); }
  return { wires, veils };
}
