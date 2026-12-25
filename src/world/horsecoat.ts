// @ts-nocheck  TSL nodes: the shipped types reject much valid shader code
/** The horse's coat and mane. Short hair lying flat is satin: a broad soft light along the back and the round of the quarters is what shows the muscle under it.
 *  Vertex colour: rgb = the coat, a = how open. Model space: y up from the ground, metres. */
import { DoubleSide, MeshPhysicalNodeMaterial, type Material } from 'three/webgpu';
import { float, luminance, mix, mx_noise_float, mx_noise_vec3, mx_worley_noise_vec2, normalMap, positionGeometry, smoothstep, texture, uv, vec2, vec3, vec4, vertexColor } from 'three/tsl';
import { env, tex } from '../render/materials.ts';
let coat: any, mane: any;
function makeCoat() {
  const m = new MeshPhysicalNodeMaterial(), vc = vertexColor(0), p = positionGeometry, u = uv().div(.4), C = texture(tex('horse/c.webp', true, [186, 186, 186, 255])).sample(u), R = texture(tex('horse/r.webp', false, [255, 150, 128, 255])).sample(u);
  // hair by hair light and dark, and one slow change over the body: nothing in between, that reads as felt
  const hair = luminance(C.rgb).div(.47).mul(.6).add(.4), slow = mx_noise_float(p.mul(3.1)).mul(.10), low = smoothstep(.42, .04, p.y), warm = vc.r.div(vc.b.max(.004)), light = luminance(vc.rgb);
  // dapples: pale spots in a dark net, 8 to 10 cm, in every point of the picture; painted on the corners of the mesh each was a polygon. Where the coat's blue stands above its red the model asks for them (tools/assets/horse/horse.py), and the blue is taken back
  const dappled = smoothstep(1.10, .98, vc.r.div(vc.b.max(.004))).mul(smoothstep(.60, .85, p.y)), cell = mx_worley_noise_vec2(p.add(mx_noise_vec3(p.mul(11)).mul(.028)).mul(9.5)), spot = smoothstep(.78, .12, cell.x).mul(smoothstep(-.06, .42, cell.y.sub(cell.x)));
  const own = vec3(vc.rg, mix(vc.b, vc.r.mul(.89), dappled)).mul(mix(float(1), mix(float(.62), float(1.5), spot), dappled.mul(mx_noise_float(p.mul(vec3(3, 5, 4)).add(7)).mul(.8).add(.62).clamp(.12, 1)).mul(smoothstep(1.95, 1.35, p.y).mul(.6).add(.4))));
  // the flecks of a flea-bitten grey: single hairs' breadth, thickest on neck and shoulder
  const flea = smoothstep(1.2, 1.27, warm).mul(smoothstep(.16, .26, light)), fleck = smoothstep(.36, .55, mx_noise_float(p.mul(vec3(92, 80, 70)))).mul(mx_noise_float(p.mul(4)).mul(.8).add(.6).clamp(0, 1)).mul(flea).mul(.6);
  const base = mix(own.mul(.8).mul(hair).mul(slow.add(1)).mul(vec3(1, 1, .93)), vec3(.10, .055, .035), fleck);
  const dust = low.mul(mx_noise_float(p.mul(9)).mul(.5).add(.6)).mul(.34), wet = env.wet.mul(.45);
  m.colorNode = vec4(mix(base, vec3(.20, .175, .145), dust).mul(float(1).sub(wet)), 1);
  m.normalNode = normalMap(texture(tex('horse/n.webp', false, [128, 128, 255, 255])).sample(u), vec2(.55));
  // clean dark coats shine more than woolly greys
  m.roughnessNode = mix(float(.47), float(.55), smoothstep(.08, .3, light)).add(R.g.sub(.55).mul(.4)).add(dust.mul(1.1)).sub(wet.mul(.25)).clamp(.24, .95);
  m.metalnessNode = float(0); m.aoNode = vc.a.pow(1.35); m.specularIntensityNode = mix(float(.75), float(.65), smoothstep(.08, .3, light)).mul(vc.a); m.name = 'horse'; return m;
}
function makeMane() {
  const m = new MeshPhysicalNodeMaterial(), vc = vertexColor(0), st = mx_noise_float(vec3(uv().x.mul(180), uv().y.mul(6), 0)).mul(.45).add(.95);
  m.side = DoubleSide; m.colorNode = vec4(vc.rgb.mul(st), 1); m.roughnessNode = float(.58); m.specularIntensityNode = float(.45); m.metalnessNode = float(0); m.aoNode = vc.a; m.name = 'hair'; return m;
}
/** the horse's own surface for a part of its model; every other part (leather, brass, eye) keeps the city's */
export const groomed = (m: Material): Material => m.name === 'horse' ? (coat ??= makeCoat()) : m.name === 'hair' ? (mane ??= makeMane()) : m;
