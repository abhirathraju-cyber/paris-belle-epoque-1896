// @ts-nocheck
/** The Hôtel de Ville (tools/assets/hdv), unfinished: raw/m3/hdv.glb, dev server only. Caller: `import.meta.env.VITE_M3 && M3 ? await (await import('./hoteldeville.ts')).hotelDeVille() : null`.
 * Origin: the middle of the plan, on the ground, main front to -Z. One draw a material; statues, capitals, balusters... as instances; one plain far form. */
import { Group, InstancedMesh, LOD, Matrix4 } from 'three/webgpu'; import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js'; import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js'; import { material } from '../render/materials.ts'; import { dress } from './assets.ts';
/** where it stands in the world */ export const PLACE = { x: -1215.7, z: -372.3, turn: 1.2134 };
/** the gas lanterns on the four lamp pedestals before the front, model metres; for lamps() */ export const LAMPS = [-22.6, -13.8, 13.8, 22.6].map(u => ({ at: [-u, 5.4, -50.7], r: 22, power: 1.6 }));
/** middle of the dial */ const DIAL = [0, 22.65, -43.95];
export async function hotelDeVille(url = '/raw/m3/hdv.glb', far = 340) {
  const g = await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).loadAsync(url), near = new Group(), out = new LOD(); let hands = null;
  g.scene.traverse(o => { if (o.isMesh && o.geometry.attributes._room) { o.geometry.setAttribute('room', o.geometry.attributes._room); o.geometry.deleteAttribute('_room'); } }); dress(g.scene);
  for (const n of [...g.scene.children]) { if (n.name === 'far') continue; const at = n.userData.at; if (!at) { near.add(n); continue; }
    n.updateMatrixWorld(true); n.traverse(o => { if (!o.isMesh) return; const k = at.length / 12, m = new InstancedMesh(o.geometry, o.material, k); for (let i = 0; i < k; i++) { const a = at.slice(i * 12, i * 12 + 12); m.setMatrixAt(i, new Matrix4().set(a[0], a[3], a[6], a[9], a[1], a[4], a[7], a[10], a[2], a[5], a[8], a[11], 0, 0, 0, 1)); } m.castShadow = m.receiveShadow = true; m.name = n.name; m.computeBoundingSphere(); near.add(m); if (n.name === 'hand') hands = m; }); }
  out.addLevel(near, 0); out.addLevel(g.scene.getObjectByName('far'), far, .05); out.name = 'hoteldeville'; const T = new Matrix4(), S = new Matrix4();
  /** turns the hands of the clock: t in hours */ out.userData.hour = t => { if (!hands) return; [[t / 12, 1, .62, .10], [t % 1, .75, .95, .12]].forEach(([f, w, l, z], i) => hands.setMatrixAt(i, T.makeRotationZ(-f * Math.PI * 2).multiply(S.makeScale(w, l, 1)).premultiply(new Matrix4().makeRotationY(Math.PI)).setPosition(DIAL[0], DIAL[1], DIAL[2] - z))); hands.instanceMatrix.needsUpdate = true; };
  return out;
}
