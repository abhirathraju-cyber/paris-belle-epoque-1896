// Reference materials for the people GLBs (three/webgpu + TSL). The game may copy or adapt these; docs/PEOPLE.md explains them.
import * as THREE from 'three/webgpu';
import { texture, uv, vertexColor, normalMap, vec2, vec3, vec4, float, uniform, normalView, positionViewDirection, normalWorld, mix, color, attribute, screenCoordinate } from 'three/tsl';
const tl = new THREE.TextureLoader(), cache = {};
const tex = (set, k, srgb, wrap = true) => cache[set + k] ??= (() => { const t = tl.load(`/tex/people-${set}/${k}.webp`); t.flipY = false; if (srgb) t.colorSpace = THREE.SRGBColorSpace; if (wrap) t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 8; return t; })();
export const sunDir = uniform(new THREE.Vector3(0, 1, 0)), sunCol = uniform(new THREE.Color(1, 1, 1)), detail = uniform(1);
const MEAN = .8;
export function make(name) {
  const m = new THREE.MeshPhysicalNodeMaterial(); m.name = name;
  const vc = vertexColor(), ao = vc.a;
  const T = (s, k, c) => texture(tex(s, k, c), uv());
  if (name === 'skin') {
    const c = T('skin', 'c', 1), r = T('skin', 'r');
    const alb = c.rgb.mul(vc.rgb); m.normalNode = normalMap(T('skin', 'n'), vec2(.9)); m.aoNode = r.r.mul(ao);
    m.colorNode = alb; m.roughnessNode = r.g; m.specularIntensityNode = float(.75); m.ior = 1.4;
    // light that enters and leaves elsewhere: wrapped, reddened, more where the flesh is thin
    const nl = normalWorld.dot(sunDir), wrap = nl.add(.32).div(1.32).max(0).sub(nl.max(0)), back = nl.negate().add(.35).max(0).mul(r.b).mul(.5);
    m.emissiveNode = alb.mul(sunCol).mul(vec3(1, .3, .16)).mul(wrap.mul(.62).add(back)).mul(ao).mul(float(1 / Math.PI));
    m.sheenNode = vec3(.05, .04, .035); m.sheenRoughnessNode = float(.45);
  } else if (name === 'eye') {
    m.colorNode = T('eye', 'c', 1).rgb.mul(vc.rgb); m.roughness = .12; m.clearcoat = 1; m.clearcoatRoughness = .03; m.aoNode = ao;
  } else if (name === 'hair') {
    const c = T('hair', 'c', 1); m.colorNode = vec4(c.rgb.mul(vc.rgb), c.a); m.normalNode = normalMap(T('hair', 'n'), vec2(.8)); m.aoNode = ao;
    m.roughness = .5; m.specularIntensity = .5; m.alphaTest = .35; m.alphaToCoverage = true; m.side = THREE.DoubleSide;
  } else if (name === 'brass') { m.colorNode = vc.rgb; m.metalness = 1; m.roughness = .32; m.aoNode = ao; }
  else if (name === 'glassware') { m.colorNode = vc.rgb.mul(.06); m.roughness = .04; m.transparent = true; m.opacity = .22; m.specularIntensity = 1; m.clearcoat = 1; m.depthWrite = false; m.side = THREE.DoubleSide; }
  else if (name === 'beer') { m.colorNode = vc.rgb; m.roughness = .08; m.emissiveNode = vc.rgb.mul(.12); }
  else if (name === 'china') { m.colorNode = vc.rgb; m.roughness = .18; m.clearcoat = .6; m.clearcoatRoughness = .08; }
  else if (name === 'horn') { m.colorNode = vc.rgb; m.roughness = .55; m.aoNode = ao; }
  else {
    const c = T(name, 'c', 1), r = T(name, 'r'); m.colorNode = c.rgb.mul(vc.rgb).mul(mix(.55, 1, ao)); m.normalNode = normalMap(T(name, 'n'), vec2(1)); m.roughnessNode = r.g; m.aoNode = r.r.mul(ao);
    if (name.startsWith('cloth')) { m.specularIntensity = .35; m.sheenNode = vc.rgb.mul(.25).add(name === 'cloth_velvet' ? .05 : .018); m.sheenRoughnessNode = float(.6); }
    if (name === 'silk') { m.specularIntensity = 1; m.anisotropy = .6; }
  }
  return m;
}
