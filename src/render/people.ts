// @ts-nocheck
/** Materials of people, after tools/assets/people/materials.js, and dress(): colours and hats of one person among many (docs/PEOPLE.md).
 *  Photographic sets with uv from the top. Vertex colour = dye, alpha = how open the place is. */
import { BufferAttribute, BufferGeometry, DoubleSide, SkinnedMesh, MeshPhysicalNodeMaterial, RepeatWrapping, SRGBColorSpace, Texture, TextureLoader, Vector3 } from 'three/webgpu';
import { abs, attribute, float, fract, fwidth, max, mix, normalMap, normalWorld, positionGeometry, smoothstep, step, texture, uv, vec2, vec3, vec4, vertexColor } from 'three/tsl';
import { env, waitFor } from './materials.ts'; import { FINE } from './heads.ts'; import { scanned } from './scans.ts'; import { picture } from '../world/files.ts';

const FOLD = 1.25; const L = new TextureLoader(), got = new Map(), made = new Map();
const tex = (set, k, srgb = false) => {
  const id = set + k;
  if (!got.has(id)) got.set(id, (() => {
    const t = new Texture(), path = `people-${set}/${k}.webp`; t.name = path; // a small picture first, the full one after the scene shows (src/world/files.ts)
    waitFor(picture(t, path).then(done => done || L.loadAsync('/tex/' + path).then(l => { t.image = l.image; t.dispose(); t.needsUpdate = true; })).catch(() => console.warn('no people texture', id)));
    t.flipY = false; if (srgb) t.colorSpace = SRGBColorSpace; t.wrapS = t.wrapT = RepeatWrapping; t.anisotropy = 8; return t;
  })());
  return got.get(id);
};
const blot = () => { if (!got.has('blot')) { const t = new Texture(); t.name = 'grunge.webp'; waitFor(L.loadAsync('/tex/grunge.half.webp').then(l => { t.image = l.image; t.needsUpdate = true; }).catch(() => console.warn('no grunge'))); t.flipY = false; t.wrapS = t.wrapT = RepeatWrapping; t.anisotropy = 4; got.set('blot', t); } return got.get('blot'); };
/** how strongly the threads show */ const WEAVE = { cloth_wool: 1.9, cloth_cotton: 1.8, cloth_tweed: 1.25, cloth_velvet: 1.2, cloth_knit: 1.2 };
const STRAND = .34;
/** Pictures that belong to one person (skin, folds) are looked up by his name when he is drawn. Built into the material, every person had a shader of his own, letter for letter the same as the others', and it was written while riding, 5 to 15 ms each time. */
const own = (who, set, k, srgb, at) => { const n = texture(tex(set(who), k(who), srgb), at); n.mergeable = false; return n.onObjectUpdate(({ material }) => { const w = material?.userData.who; return w ? tex(set(w), k(w), srgb) : undefined; }); }, kinds = new Map();
/** name@who: cloth of one person, with the folds simulated for it in public/tex/people-drape/<who>.webp (normal x, y; hollows in blue), on the second uv */
export function person(name0: string) {
  const full = name0.replace(/\.\d+$/, ''), [plain, marks] = full.split('#'), [name, who] = plain.split('@'); if (made.has(full)) return made.get(full);
  if (name === 'scan') { const q = scanned(who); made.set(full, q); return q; }
  const kind = who && name + '#' + (marks ?? ''), like = kind && kinds.get(kind); if (like) { const m = like.clone(); m.name = 'person-' + name; m.userData.who = who; made.set(full, m); return m; }
  const m = new MeshPhysicalNodeMaterial(); m.name = 'person-' + name; made.set(full, m); if (who) { m.userData.who = who; kinds.set(kind, m); }
  const vc = vertexColor(0), ao = vc.a, T = (s, k, c = false) => who && s === who ? own(who, w => w, () => k, c, uv()) : texture(tex(s, k, c), uv()); m.metalnessNode = float(0);
  if (name === 'skin') {
    // the sky fills everything in: shade in the sockets, under the nose and round the ears goes into the colour too, and turns red as blood does
    const c = T('skin', 'c', true), r = T('skin', 'r'), shut = ao.mul(r.r).oneMinus().clamp(0, 1), alb = c.rgb.mul(vc.rgb).mul(vec3(1).sub(shut.mul(vec3(.42, .50, .53))));
    m.colorNode = vec4(alb, 1); m.normalNode = normalMap(T('skin', 'n'), vec2(1)); m.aoNode = r.r.mul(ao).pow(1.25); m.roughnessNode = r.g.add(.04); m.specularIntensityNode = float(.55).mul(ao); m.ior = 1.4;
    const nl = normalWorld.dot(env.sunDir), wrap = nl.add(.32).div(1.32).max(0).sub(nl.max(0)); m.emissiveNode = alb.mul(env.sunCol).mul(vec3(1, .3, .16)).mul(wrap).mul(ao).mul(.06);
  } else if (name === 'skinhd') {
    // a close-up person's own skin: r = cavity, roughness (forehead, nose and lips shine more), thinness. Light goes round the edge of the shade and comes out red
    const s = who, c = T(s, 'c', true), r = T(s, 'r'), shut = ao.mul(r.r).oneMinus().clamp(0, 1), alb = c.rgb.mul(vc.rgb).mul(vec3(1).sub(shut.mul(vec3(.26, .40, .42))));
    m.colorNode = vec4(alb, 1); m.normalNode = normalMap(T(s, 'n'), vec2(1)); m.aoNode = ao.mul(r.r); m.roughnessNode = r.g; m.specularIntensityNode = r.r.mul(ao).mul(.9); m.ior = 1.4;
    const nl = normalWorld.dot(env.sunDir), k = r.b, soft = nl.add(k.mul(.5).add(.12)).max(0).div(k.mul(.5).add(1.12)).sub(nl.max(0)).max(0); m.emissiveNode = alb.mul(env.sunCol).mul(vec3(1, .32, .18)).mul(soft).mul(ao).mul(k.mul(.16).add(.05));
  } else if (FINE[name]) { FINE[name](m, (k, srgb) => T(name === 'eyehd' ? 'eyes' : who, name === 'eyehd' ? who : k, srgb));
  } else if (name === 'hairstrand') {
    // STRAND: the cards of the middle model lose most of their light in the gaps between them; strands of the same dye are held down to match at the 12 m change
    m.colorNode = vec4(vc.rgb.mul(mix(.35, 1, ao)).mul(STRAND), 1); m.aoNode = ao; m.roughnessNode = float(.55); m.specularIntensityNode = float(.3); m.side = DoubleSide;
  } else if (name === 'eyewet') { m.colorNode = vec4(vc.rgb.mul(ao.mul(.5).add(.5)), 1); m.roughnessNode = float(.3); m.specularIntensityNode = float(.35);
  } else if (name === 'eye') {
    m.colorNode = vec4(T('eye', 'c', true).rgb.mul(vc.rgb).mul(ao.mul(.65).add(.35)).mul(.95), 1); m.roughnessNode = float(.12); m.clearcoatNode = float(.7); m.clearcoatRoughnessNode = float(.05); m.aoNode = ao.mul(.6).add(.3);
  } else if (name === 'hair') {
    const c = T('hair', 'c', true); m.colorNode = vec4(c.rgb.mul(vc.rgb).mul(mix(.4, 1, ao)), 1); m.opacityNode = c.a; m.alphaTestNode = float(.35); m.normalNode = normalMap(T('hair', 'n'), vec2(.8)); m.aoNode = ao; m.roughnessNode = float(.62); m.specularIntensityNode = float(.3); m.side = DoubleSide;
  } else if (name === 'brass') { m.colorNode = vec4(vc.rgb, 1); m.metalnessNode = float(1); m.roughnessNode = float(.38); m.aoNode = ao;
  } else if (name === 'horn') { m.colorNode = vec4(vc.rgb, 1); m.roughnessNode = float(.55); m.aoNode = ao;
  } else if (name === 'newsprint') { m.colorNode = vec4(T('newsprint', 'c', true).rgb.mul(vc.rgb), 1); m.roughnessNode = float(.85); m.specularIntensityNode = float(.2);
  } else if (name === 'glassware' || name === 'glass') { m.colorNode = vec4(vc.rgb.mul(.06), 1); m.roughnessNode = float(.04); m.transparent = true; m.opacityNode = float(.22); m.depthWrite = false; m.side = DoubleSide;
  } else if (name === 'beer' || name === 'liquid') { m.colorNode = vec4(vc.rgb, 1); m.roughnessNode = float(.08);
  } else if (name === 'china') { m.colorNode = vec4(vc.rgb, 1); m.roughnessNode = float(.18);
  } else {
    const woven = name.startsWith('cloth'), r = T(name, 'r'), n = T(name, 'n'); let c = T(name, 'c', true).rgb; m.side = DoubleSide; let shade = mix(woven ? .6 : .42, 1, ao), nn = n, wear = float(0), rub = float(0);
    // cloth is never one even tone: the threads show, thicker yarns run through it (the same weave three times larger, turned), and it is rubbed pale where it is worn. No free blotches: they read as washed denim
    if (woven) {
      const q = uv(), broad = texture(tex(name, 'c', true), q).bias(2.3).rgb, slub = texture(tex(name, 'c', true), vec2(q.y, q.x).mul(vec2(.37, .29)).add(.37)), g = texture(blot(), q.mul(.45)).g.sub(.52);
      const yarn = slub.r.sub(slub.bias(4).r); c = vec3(.8).add(broad.sub(.8).mul(.16)).add(c.sub(broad).mul(WEAVE[name] ?? 1.7)).mul(yarn.mul(name === 'cloth_velvet' ? 0 : /wool|cloth$|serge|tweed/.test(name) ? .3 : .55).add(g.mul(.10)).add(1)).clamp(.12, 1.2);
      // rubbed where a body rubs: elbows, knees and seat (places in the rest pose, the same for everybody)
      const P = positionGeometry, at = (x, y, z, r) => vec3(P.x.abs(), P.y, P.z).sub(vec3(x, y, z)).length().div(r).oneMinus().clamp(0, 1); rub = at(.26, 1.17, .045, .10).add(at(.12, .53, -.06, .12)).add(at(.08, .90, .11, .13)).mul(.8).mul(g.mul(1.6).add(1).clamp(.4, 1.3));
    }
    // checks and stripes of one colouring, on the parts it names (#part:check,part:stripe); they melt into their mean tone before they can flicker
    for (const mark of (marks ?? '').split(',').filter(Boolean)) {
      const [part, kind] = mark.split(':'), on = step(abs(attribute('_look', 'vec4').x.mul(255).sub(+part)), .5), q = uv().mul(.256), P = kind === 'stripe' ? .011 : .025, w = max(fwidth(q.x), fwidth(q.y)).div(P), clear = smoothstep(.5, .12, w);
      const band = (x, a) => { const t = fract(x.div(P)).sub(.5).abs(); return smoothstep(a, a.sub(.05), t); };
      if (kind === 'stripe') { const d = band(q.x, float(.13)); c = c.mul(mix(1, mix(.87, mix(1.02, .46, d), clear), on)); }
      else { const d = band(q.x, float(.25)).add(band(q.y, float(.25))).mul(.5), line = max(band(q.x.add(P / 2), float(.07)), band(q.y.add(P / 2), float(.07))); const t = mix(vec3(1.10), vec3(.66), d).mul(mix(vec3(1), vec3(1.25, .80, .62), line.mul(.45))); c = c.mul(mix(vec3(1), mix(vec3(.88), t, clear), on)); }
    }
    if (who) { const f = own(who, () => 'drape', w => w, false, uv(1)); nn = vec3(n.xy.sub(.5).mul(woven ? 1.15 : .7).add(f.xy.sub(.5).mul(FOLD)).add(.5), n.z); shade = shade.mul(mix(.58, 1.09, smoothstep(.12, .85, f.z))); if (woven) wear = smoothstep(.74, .97, f.z); }
    wear = wear.mul(.28).add(rub).clamp(0, 1);
    // edges and ridges are rubbed paler
    const alb = c.mul(vc.rgb).mul(shade); m.colorNode = vec4(woven ? alb.add(wear.mul(.10).mul(alb.add(.02))) : alb, 1); m.normalNode = normalMap(nn, vec2(1)); m.aoNode = r.r.mul(ao); m.roughnessNode = name === 'silk' ? max(r.g, .42) : woven ? max(r.g, .9) : r.g;
    if (name === 'silk' || name === 'straw' || name === 'leather') m.specularIntensityNode = float(name === 'leather' ? .5 : .3);
    // matt: no gloss, only the light caught by loose fibres where the cloth turns away
    if (woven) { m.specularIntensityNode = float(.03); m.sheenNode = vc.rgb.mul(.05).add(name === 'cloth_velvet' ? .02 : .002); m.sheenRoughnessNode = float(.95); }
  }
  return m;
}

/** Four other faces for every file, made by moving the skin and hair of the head: jaw and cheekbones wider or narrower, longer or shorter below the eyes, another nose.
 *  w jaw width, l length, c cheekbones, n nose width, p how far the nose stands out (m) */
const FACES = [null, { w: -.09, l: .075, c: .035, n: -.12, p: .004 }, { w: .085, l: -.045, c: -.01, n: .17, p: -.002 }, { w: -.03, l: .03, c: .06, n: .10, p: .003 }, { w: .05, l: .06, c: -.035, n: -.05, p: .005 }];
const ramp = (x, a, b) => { const t = Math.max(0, Math.min(1, (x - a) / (b - a))); return t * t * (3 - 2 * t); };
function reshape(A, f, skeleton) {
  const at = n => skeleton.bones.findIndex(b => b.name === n), h = at('head'), e = [at('eye_l'), at('eye_r')]; if (h < 0 || e[0] < 0) return null;
  const inv = skeleton.boneInverses[h], fwd = inv.clone().invert(), m = inv.elements, src = raw(A.position), E = new Vector3(), v = new Vector3(), n = A.position.count, out = new Float32Array(n * 3);
  for (const i of e) E.add(v.set(0, 0, 0).applyMatrix4(skeleton.boneInverses[i].clone().invert()).applyMatrix4(inv)); E.multiplyScalar(.5);
  for (let i = 0; i < n; i++) {
    const j = src.o + i * src.s, X = src.a[j] * src.k, Y = src.a[j + 1] * src.k, Z = src.a[j + 2] * src.k; v.set(m[0] * X + m[4] * Y + m[8] * Z + m[12] - E.x, m[1] * X + m[5] * Y + m[9] * Z + m[13] - E.y, m[2] * X + m[6] * Y + m[10] * Z + m[14] - E.z); const t = -v.y, front = 1 - ramp(v.z, .06, .13);
    if (t > -.05 && t < .18 && Math.abs(v.x) < .11 && v.z < .13) {
      const low = 1 - ramp(t, .125, .175), nose = Math.exp(-((v.x / .017) ** 2)) * ramp(t, .008, .035) * (1 - ramp(t, .046, .06)) * (1 - ramp(v.z, -.02, .0));
      v.x *= 1 + front * (f.w * ramp(t, .015, .085) * low + f.c * Math.exp(-(((t - .032) / .026) ** 2))) + f.n * nose; v.y -= f.l * .11 * ramp(t, .0, .10) * low * front; v.z -= f.p * nose;
    } else { out[i * 3] = X; out[i * 3 + 1] = Y; out[i * 3 + 2] = Z; continue; }
    v.add(E).applyMatrix4(fwd); out[i * 3] = v.x; out[i * 3 + 1] = v.y; out[i * 3 + 2] = v.z;
  }
  return new BufferAttribute(out, 3);
}
/** the plain numbers of an attribute: array, step, start and what one unit is worth */
const raw = a => { const arr = (a.data ?? a).array; return { a: arr, s: a.data?.stride ?? a.itemSize, o: a.offset ?? 0, k: a.normalized ? { Uint8Array: 1 / 255, Int8Array: 1 / 127, Uint16Array: 1 / 65535, Int16Array: 1 / 32767 }[arr.constructor.name] ?? 1 : 1 }; };
const dyed = new Map();
/** the same geometry with other colours, and without the hidden parts */
function recolour(g, dye, hide, key, face = null, skeleton = null) {
  key = g.uuid + key; { const q = dyed.get(key); if (q) { q.userData.worn++; const i = idle.indexOf(q); if (i >= 0) idle.splice(i, 1); return q; } }
  const A = g.attributes, look = A._look, n = A.position.count, out = new BufferGeometry(), own = new Set(), lk = raw(look), lu = lk.k * 255, part = i => Math.round(lk.a[lk.o + i * lk.s] * lu);
  for (const k in A) out.setAttribute(k, A[k]); out.setIndex(g.index); const light = g.userData.light; out.setDrawRange(g.drawRange.start, g.drawRange.count); out.boundingBox = g.boundingBox; out.boundingSphere = g.boundingSphere;
  /* the corners of a changed face are thrown away once the chip has them (once, still.ts); whoever has to move them (world/speak.ts) can have them made once more */ let again = null;
  if (face) { const P = reshape(A, face, skeleton); if (P) { out.setAttribute('position', P); own.add('position'); again = () => reshape(A, face, skeleton)?.array; } }
  if (dye.tint) {
    /* 16 bits a channel: half the bytes of floats, and no steps in dark cloth */
    const C = new Uint16Array(n * 4), q = raw(A.color), T = new Float64Array(768).fill(1); for (const p in dye.tint) for (let c = 0; c < 3; c++) T[+p * 3 + c] = dye.tint[p]?.[c] ?? 1; for (let i = 0; i < n; i++) { const t = part(i) * 3, j = q.o + i * q.s; for (let c = 0; c < 3; c++) C[i * 4 + c] = Math.min(1, q.a[j + c] * q.k * T[t + c]) * 65535 + .5; C[i * 4 + 3] = (A.color.itemSize > 3 ? q.a[j + 3] * q.k : 1) * 65535 + .5; }
    out.setAttribute('color', new BufferAttribute(C, 4, true)); own.add('color');
  }
  let lit = light; if (hide?.length) { const x = g.index.array, N = g.index.count, I = new x.constructor(N), off = new Uint8Array(256); for (const p of hide) off[p] = 1; let o = 0, full = 0; for (let i = 0; i < N; i += 3) { if (light && i === light[0]) full = o; if (!off[part(x[i])]) { I[o++] = x[i]; I[o++] = x[i + 1]; I[o++] = x[i + 2]; } } out.setIndex(new BufferAttribute(I.slice(0, o), 1)); own.add('index'); if (light) { out.setDrawRange(0, full); lit = [full, o - full]; } }
  out.userData = { key, own, worn: 1, light: lit, again }; dyed.set(key, out); return out;
}
/** A mesh made by dress() is no longer worn. What only it had goes when the last wearer has gone; numbers shared with the file stay. A few are kept in case he turns round. */
const idle = [], KEEP = 12;
export function undress(g: any) { if (g.userData.was) { /* a mouth that has spoken (world/speak.ts): only the corners are its own */ const was = g.userData.was; for (const k in g.attributes) if (k !== 'position') g.deleteAttribute(k); g.index = null; g.dispose(); g = was; } const u = g.userData; if (!u.own || --u.worn > 0) return; idle.push(g); while (idle.length > KEEP) { const q = idle.shift(); dyed.delete(q.userData.key); for (const k in q.attributes) if (!q.userData.own.has(k)) q.deleteAttribute(k); if (!q.userData.own.has('index')) q.index = null; q.dispose(); } }
/** the plainer levels have been joined into the crowd: their own copies are not needed again */
export const forgetPlain = () => dyed.clear();
/** how many different looks a person file has */
export const looks = (gltf: any) => { let n = 1; gltf.scene.traverse(q => { if (q.userData.dyes) n = q.userData.dyes.length * q.userData.variants.length; }); return n; };
/** Dress one person. Call it on the cloned scene BEFORE its parts are sorted and joined. look: any whole number; 0 = as made.
 *  Colours change with every number, hats and beards once the colours have gone round. All three levels of detail change together.
 *  pause: while the game runs, awaited whenever the work has taken 3 ms of a frame; hats then join unseen. */
export async function dress(root: any, gltf: any, look = 0, pause: any = null) { let t0 = performance.now();
  let ex; const parts = []; root.traverse(q => { if (q.userData.dyes) ex ??= q.userData; if (q.isMesh && q.geometry.attributes._look) parts.push(q); }); if (!ex || (!look && !ex.dyes[0].tint)) return root;
  const nd = ex.dyes.length, dye = ex.dyes[look % nd], v = ex.variants[Math.floor(look / nd + (look % nd) * .5) % ex.variants.length]; const holders = [];
  const fi = (look + 2 * Math.floor(look / nd)) % FACES.length;
  for (const q of parts) { const head = /^(skin|hair|cornea)/.test(q.material.name); q.geometry = recolour(q.geometry, dye, v.hide, dye.name + '/' + v.name + (head ? '/' + fi : ''), head ? FACES[fi] : null, q.skeleton); if (!holders.includes(q.parent)) holders.push(q.parent); if (pause && performance.now() - t0 > 3) { await pause(); t0 = performance.now(); }
    if (dye.pattern && /^cloth/.test(q.material.name) && !/_(mid|far)/.test(q.parent.name + q.name)) { q.material = q.material.clone(); q.material.name = q.material.name.replace(/\.\d+$/, '') + '#' + Object.entries(dye.pattern).map(([k, v]) => k + ':' + v).join(','); } }
  if (v.meshes) for (const h of holders) {
    const l = /_far/.test(h.name) ? 2 : /_mid/.test(h.name) ? 1 : 0, f = parts.find(q => q.parent === h), src = await gltf.parser.getDependency('mesh', v.meshes[l]);
    src.traverse(q => { if (!q.isMesh) return; const s = new SkinnedMesh(q.geometry, q.material); s.name = h.name + '_hat'; if (pause) s.visible = false; h.add(s); s.position.copy(f.position); s.quaternion.copy(f.quaternion); s.scale.copy(f.scale); s.bind(f.skeleton, f.bindMatrix); });
  }
  return root;
}
