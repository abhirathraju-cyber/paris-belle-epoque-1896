// Look-development page: npx vite --port 5231; /tools/assets/people/view.html; drive it with tools/drive.mjs through window.V
import * as THREE from 'three/webgpu';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
import { SkyMesh } from 'three/addons/objects/SkyMesh.js';
import * as SK from 'three/addons/utils/SkeletonUtils.js';
import { make, sunDir, sunCol } from './materials.js';
const R = new THREE.WebGPURenderer({ antialias: true }); await R.init(); R.setSize(innerWidth, innerHeight); document.body.append(R.domElement);
R.toneMapping = THREE.ACESFilmicToneMapping; R.shadowMap.enabled = true; R.shadowMap.type = THREE.PCFShadowMap;
const S = new THREE.Scene(), cam = new THREE.PerspectiveCamera(30, innerWidth / innerHeight, .05, 200);
const sun = new THREE.DirectionalLight(0xffffff, 3); sun.castShadow = true; sun.shadow.mapSize.set(4096, 4096); sun.shadow.bias = -.0002; sun.shadow.normalBias = .006; S.add(sun, sun.target);
const ground = new THREE.Mesh(new THREE.PlaneGeometry(60, 60).rotateX(-Math.PI / 2), new THREE.MeshStandardNodeMaterial({ color: 0x77716a, roughness: .95 })); ground.receiveShadow = true; S.add(ground);
const wall = new THREE.Mesh(new THREE.PlaneGeometry(60, 9), new THREE.MeshStandardNodeMaterial({ color: 0xa39a8c, roughness: 1, side: 2 })); wall.position.set(0, 4.5, 4); wall.receiveShadow = true; S.add(wall);
const L = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder), mats = {}, A = {}; let clips = {};
const pm = new THREE.PMREMGenerator(R);
const V = window.V = {
  A, S, THREE, cam, err: [],
  async light(k = 'noon') {
    const [el, az, I, col, ex, tur] = { noon: [52, -35, 4.2, 0xfff1dc, .62, 3], evening: [14, -60, 3.4, 0xffc890, .85, 4], shade: [50, 160, 0, 0xffffff, 1.2, 6], side: [30, -80, 4.2, 0xffe9cc, .62, 3] }[k];
    const d = new THREE.Vector3().setFromSphericalCoords(1, THREE.MathUtils.degToRad(90 - el), THREE.MathUtils.degToRad(180 + az));
    sun.position.copy(d).multiplyScalar(20); sun.intensity = I; sun.color.set(col); sunDir.value.copy(d); sunCol.value.set(col).multiplyScalar(I);
    const c = sun.shadow.camera; c.left = c.bottom = -4; c.right = c.top = 4; c.near = 1; c.far = 40; c.updateProjectionMatrix();
    const s2 = new THREE.Scene(), sky = new SkyMesh(); sky.scale.setScalar(1000); sky.turbidity && (sky.turbidity.value = tur); sky.rayleigh.value = .5; sky.mieCoefficient.value = .003; sky.mieDirectionalG.value = .7; sky.sunPosition.value.copy(d); sky.showSunDisc && (sky.showSunDisc.value = 0); s2.add(sky);
    const g = new THREE.Mesh(new THREE.CircleGeometry(900, 32).rotateX(-Math.PI / 2), new THREE.MeshBasicNodeMaterial({ color: 0x4a4540 })); g.position.y = -2; s2.add(g);
    const w = new THREE.Mesh(new THREE.BoxGeometry(30, 18, 2), new THREE.MeshBasicNodeMaterial({ color: 0x6b6357 })); w.position.set(0, 7, 14); s2.add(w);
    S.environment = pm.fromScene(s2, 0, .1, 2000).texture; S.environmentIntensity = V.env ?? .32; S.background = new THREE.Color(0x9fb0c0); R.toneMappingExposure = ex; return V.draw();
  },
  async load(file, { x = 0, z = 0, ry = 0, scale, lod = 0, as } = {}) {
    const g = await L.loadAsync(file + '?' + Date.now()), o = g.scene; o.traverse(m => { if (m.isMesh) { m.material = mats[m.material.name] ??= make(m.material.name); m.castShadow = m.receiveShadow = true; m.frustumCulled = false; } });
    const lods = []; o.traverse(n => { if (n.userData.lod !== undefined) lods.push(n); }); lods.forEach(n => n.visible = n.userData.lod === lod);
    const ex = lods[0]?.userData ?? {}; o.position.set(x, 0, z); o.rotation.y = ry; o.scale.setScalar(scale ?? ex.scale ?? 1); S.add(o);
    const h = A[as ?? file] = { o, g, lods, ex, mix: new THREE.AnimationMixer(o) }; for (const c of g.animations) clips[c.name] = c; return ex;
  },
  lod(n, l) { A[n].lods.forEach(q => q.visible = q.userData.lod === l); },
  pose(n, clip, t) { const h = A[n]; h.mix.stopAllAction(); if (clip) { h.mix.clipAction(clips[clip]).play(); h.mix.setTime(t); } else h.o.traverse(b => b.isBone && b.quaternion.identity()); },
  async clips(f) { const g = await L.loadAsync(f + '?' + Date.now()); for (const c of g.animations) { c.userData = {}; clips[c.name] = c; } return Object.fromEntries(g.animations.map(c => [c.name, c.duration])); },
  async hang(n, file) { const g = await L.loadAsync(file + '?' + Date.now()), o = g.scene; let h; o.traverse(m => { if (m.userData.hold) h = m.userData.hold; if (m.isMesh) { m.material = mats[m.material.name] ??= make(m.material.name); m.castShadow = true; } }); o.position.fromArray(h.position); o.quaternion.fromArray(h.quaternion); A[n].o.getObjectByName(h.bone).add(o); return h; },
  dur(c) { return clips[c].duration; },
  bone(n, b, x, y, z) { A[n].o.getObjectByName(b).rotation.set(x, y, z); },
  view(px, py, pz, tx, ty, tz, fov = 30) { cam.position.set(px, py, pz); cam.lookAt(tx, ty, tz); cam.fov = fov; cam.updateProjectionMatrix(); return V.draw(); },
  clear() { for (const k in A) { S.remove(A[k].o); delete A[k]; } },
  async draw() { for (let i = 0; i < 2; i++) { R.render(S, cam); await new Promise(r => requestAnimationFrame(r)); } return 1; },
};
await V.light('noon'); V.ready = true;
