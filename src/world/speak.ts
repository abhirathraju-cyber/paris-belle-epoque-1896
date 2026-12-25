import { BufferAttribute, BufferGeometry, Matrix4, Vector3 } from 'three/webgpu'; import { parade } from '../render/still.ts'
/** A small movement of the lower jaw for somebody who speaks, on the closest level only (figures whose heads come from the bank: tools/assets/people/near.py).
 *  The corners are read again from the file where the chip alone still has them: without that a changed face (look 1 and up) was nothing at all after his first word, eyes and hair in the air.
 *  The mesh changes to its movable corners when their shaders are there, not before.
 *  How far each point goes with the jaw is baked in `_look.y` of skin and hair, as .45 for all the way. Nothing is done until the first word.
 *
 *  const mouth = speak(a.root); every frame, after the clip and the gaze: mouth.update(dt, talking) */
export function speak(root: any) {
  type Part = { m: any; g: any; at: any; i: Uint32Array; w: Float32Array; p: Float32Array }
  let parts: Part[] | null = null, ready = false, tries = 0, open = 0, last = -1, t = Math.random() * 9, hush = 0
  const v = new Vector3(), e = new Vector3()
  const find = () => {
    const out: Part[] = []
    root.traverse((m: any) => {
      if (!m.isSkinnedMesh || !/skinhd|hairstrand|hairhd/.test(m.material?.name ?? '')) return
      const old = m.geometry, look = old.attributes._look, at0 = old.attributes.position; if (!look) return; if (old.userData.part) { out.push(old.userData.part); return } // he has spoken before, for another part of the game
      const made = at0.array?.length === 0 ? old.userData.again?.() : null, was = made ? new BufferAttribute(made, 3) : at0; if (was.array?.length === 0) return
      const s = m.skeleton, at = (n: string) => s.bones.findIndex((b: any) => b.name === n), h = at('head'), l = at('eye_l'), r = at('eye_r'); if (h < 0 || l < 0 || r < 0) return
      const I: number[] = []; for (let i = 0; i < look.count; i++) if (look.getY(i) > .01) I.push(i); if (!I.length) return
      // the head's own space, in metres, with its middle between the eyes
      const to = s.boneInverses[h] as Matrix4, back = to.clone().invert(), c = new Vector3()
      for (const k of [l, r]) c.add(e.set(0, 0, 0).applyMatrix4(s.boneInverses[k].clone().invert()).applyMatrix4(to)); c.multiplyScalar(.5)
      const g = new BufferGeometry(), pos = new BufferAttribute(new Float32Array(was.count * 3), 3); for (let i = 0; i < was.count; i++) pos.setXYZ(i, was.getX(i), was.getY(i), was.getZ(i)); for (const n in m.geometry.attributes) g.setAttribute(n, n === 'position' ? pos : m.geometry.attributes[n]); g.setIndex(old.index); g.setDrawRange(old.drawRange.start, old.drawRange.count); g.userData = { was: old, light: old.userData.light }; g.boundingSphere = m.geometry.boundingSphere; g.boundingBox = m.geometry.boundingBox; g.name = m.geometry.name
      const p = new Float32Array(I.length * 3); I.forEach((i, k) => v.fromBufferAttribute(was, i).applyMatrix4(to).sub(c).toArray(p, k * 3))
      out.push(g.userData.part = { m, g, at: { pos, back, c }, i: Uint32Array.from(I), w: Float32Array.from(I, i => Math.min(1, look.getY(i) / .45)), p })
    })
    if (!out.length) return null
    let scene = root; while (scene.parent) scene = scene.parent; ready = false
    parade(scene, out.map(q => Object.create(q.m, { geometry: { value: q.g } }))).then(() => { if (parts !== out) return; for (const q of out) if (q.m.parent) q.m.geometry = q.g; ready = true })
    return out
  }
  /** a: how far the jaw is turned down, in radians */
  const pose = (a: number) => {
    // the joint lies in front of the ear: 28 mm below and 78 mm behind the eyes
    const hy = -.028, hz = .078
    for (const q of parts!) {
      for (let k = 0; k < q.i.length; k++) { const s = a * q.w[k], c = Math.cos(s), n = Math.sin(s), y = q.p[k * 3 + 1] - hy, z = q.p[k * 3 + 2] - hz; v.set(q.p[k * 3], hy + y * c + z * n, hz + z * c - y * n).add(q.at.c).applyMatrix4(q.at.back); q.at.pos.setXYZ(q.i[k], v.x, v.y, v.z) }
      q.at.pos.needsUpdate = true
    }
  }
  return {
    update(dt: number, on: boolean) {
      if (!on && open < .002 && last <= 0) return
      if (parts && parts.some(q => !q.m.parent)) { parts = null; tries = 0 } // his closest level was taken away meanwhile
      if (!parts) { if (tries++ % 30 || !(parts = find())) return }
      if (!ready) return
      // syllables: four or five a second, none alike, with a breath now and then
      t += dt; hush -= dt; if (hush < -1.6 - Math.random() * 2.5) hush = .25 + Math.random() * .4
      const beat = Math.max(0, Math.sin(t * 27) * .6 + Math.sin(t * 17.3 + 1) * .5 + .15), want = on && hush < 0 ? .012 + .062 * beat : 0
      open += (want - open) * Math.min(1, dt * 22); if (Math.abs(open - last) > .0012 || (!on && last > 0)) { last = open < .002 ? 0 : open; pose(last) }
    },
    /** hold the mouth open by hand, 0 to 1 (pictures) */
    hold(k: number) { if (parts ??= find()) pose(last = k * .09) },
  }
}
