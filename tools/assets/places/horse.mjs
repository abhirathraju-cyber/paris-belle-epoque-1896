// Our own cab horse stopped in its walk, then posed by its bones like the king's horse (neck arched, head drawn in, near foreleg forward), as a plain mesh for the statue: node tools/assets/places/horse.mjs clip second out.obj
import { readFileSync, writeFileSync } from 'fs'; import { AnimationMixer, Quaternion, Vector3 } from 'three'; import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js'; import { MeshoptDecoder } from 'three/examples/jsm/libs/meshopt_decoder.module.js';
globalThis.self = globalThis; const [, , clip, t, out] = process.argv, b = readFileSync('public/models/horse_cab.glb'), L = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder), g = await L.parseAsync(b.buffer.slice(b.byteOffset, b.byteOffset + b.length), '');
const m = new AnimationMixer(g.scene); m.clipAction(g.animations.find(a => a.name === clip)).play(); m.setTime(+t); g.scene.updateMatrixWorld(true);
const V = new Vector3(), lines = []; let n = 1, bones = {};
g.scene.traverse(o => { if (o.isSkinnedMesh && !Object.keys(bones).length) for (const q of o.skeleton.bones) bones[q.name] = q; });
const at = k => bones[k].getWorldPosition(new Vector3());
/** turn a bone in the world; everything below it follows */
const turn = (k, q) => { const o = bones[k], w = o.getWorldQuaternion(new Quaternion()), p = o.parent.getWorldQuaternion(new Quaternion()); o.quaternion.copy(p.invert().multiply(q).multiply(w)); g.scene.updateMatrixWorld(true); };
const nod = (k, deg) => turn(k, new Quaternion().setFromAxisAngle(new Vector3(-1, 0, 0), deg * Math.PI / 180));
const aim = (k, child, y, z) => turn(k, new Quaternion().setFromUnitVectors(at(child).sub(at(k)).normalize(), new Vector3(0, y, z).normalize()));
nod('neck1', 6); nod('neck2', 30); nod('head', 22);
// the raised leg is the right one here; the mesh is mirrored at the end
aim('humerusR', 'forearmR', -.7, -.25); aim('forearmR', 'cannonFR', -.62, -.78); aim('cannonFR', 'footFR', -1, .04); nod('footFR', -8);
aim('humerusL', 'forearmL', -.8, .1); aim('forearmL', 'cannonFL', -1, .0); aim('cannonFL', 'footFL', -1, .05); nod('footFL', -88); // the off foreleg bears the weight
for (const k of ['neck1', 'neck2', 'head', 'forearmL', 'footFL', 'footFR', 'footHL', 'footHR', 'tail1']) console.log(k, at(k).toArray().map(v => v.toFixed(2)).join(' '));
const f4 = v => v.toFixed(4);
g.scene.traverse(o => {
  if (!o.isSkinnedMesh || !/^(horse|coat)/.test(o.material.name)) return; let top = o; while (top.parent && !/^horse/.test(top.name)) top = top.parent; if (/lod/.test(o.name + top.name + (o.parent?.name ?? ''))) return;
  const G = o.geometry, p = G.attributes.position; o.skeleton.update(); lines.push('o ' + o.material.name);
  for (let i = 0; i < p.count; i++) { o.getVertexPosition(i, V).applyMatrix4(o.matrixWorld); lines.push(['v', f4(-V.x), f4(V.y), f4(V.z)].join(' ')); }
  for (let i = 0; i < G.index.count; i += 3) lines.push(['f', G.index.getX(i) + n, G.index.getX(i + 2) + n, G.index.getX(i + 1) + n].join(' ')); n += p.count;
}); writeFileSync(out, lines.join('\n') + '\n'); writeFileSync(out + '.json', JSON.stringify(Object.fromEntries(Object.keys(bones).map(k => { const p = at(k); return [k.replace(/[LR]$/, q => q === 'L' ? 'R' : 'L'), [-p.x, p.y, p.z]]; }))));
