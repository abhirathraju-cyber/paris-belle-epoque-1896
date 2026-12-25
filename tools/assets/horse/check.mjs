// Foot slip and ground contact measured on the packed horses with three's own animation player.  node tools/assets/horse/check.mjs
import { readFileSync } from 'node:fs'; import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js'; import { MeshoptDecoder } from 'three/examples/jsm/libs/meshopt_decoder.module.js'; import { AnimationMixer, Vector3 } from 'three'
globalThis.self = globalThis; const l = new GLTFLoader(); l.setMeshoptDecoder(MeshoptDecoder); const td = { walk: { HL: 0, FL: .25, HR: .5, FR: .75, d: 15 / 24 }, trot: { HL: 0, FR: 0, HR: .5, FL: .5, d: 10 / 24 } }
for (const [k, sc] of [['percheron', 1.035], ['cab', .985]]) {
  const b = readFileSync(new URL(`../../../public/models/horse_${k}.glb`, import.meta.url)), g = await l.parseAsync(b.buffer.slice(b.byteOffset, b.byteOffset + b.length), ''), s = g.scene, M = new AnimationMixer(s); s.updateMatrixWorld(true)
  const toe = {}; for (const leg of ['FL', 'FR', 'HL', 'HR']) { const n = s.getObjectByName('foot' + leg), p = n.getWorldPosition(new Vector3()); toe[leg] = n.worldToLocal(new Vector3(p.x, 0, -(leg[0] === 'F' ? .628 : -.534) * sc)) }
  for (const c of g.animations.filter(a => td[a.name])) {
    const a = M.clipAction(c); M.stopAllAction(); a.play(); const N = 480, stride = c.userData.stride, r = {}
    for (const leg in toe) { let z0, slip = 0, lo = 9; for (let i = 0; i <= N; i++) { const u = i / N, ph = (td[c.name][leg] + u) % 1; M.setTime(ph * c.duration); s.updateMatrixWorld(true); const p = s.getObjectByName('foot' + leg).localToWorld(toe[leg].clone()); lo = Math.min(lo, p.y); if (u <= td[c.name].d) { const z = p.z - u * stride; z0 ??= z; slip = Math.max(slip, Math.abs(z - z0)) } } r[leg] = `slip ${(slip * 1e3).toFixed(1)} low ${(lo * 1e3).toFixed(1)} mm` }
    console.log(k, c.name, 'stride', stride, 'm, clip', c.duration, 's', r)
  }
  const kinds = new Set(); s.traverse(o => o.geometry && Object.keys(o.geometry.attributes).forEach(x => kinds.add(x))); console.log([...kinds].join(' '), g.animations.map(a => a.name))
}
