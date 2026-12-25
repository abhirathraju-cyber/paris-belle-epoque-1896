// @ts-nocheck  TSL nodes: the shipped types reject much valid shader code
/**
 * The sky: single scattering through air, haze and ozone, a cheap many-times-scattered term, and lit volumetric clouds, drawn into one panorama
 * whenever the hour or weather changes. Everything else (background, haze on far things, mirror light, probe light) reads that panorama.
 * Radiance units: sunlight above the air = SUN.
 */
import { HalfFloatType, LinearFilter, LinearMipmapLinearFilter, NodeMaterial, QuadMesh, RenderTarget, RepeatWrapping, ClampToEdgeWrapping, Vector3, Color, type Renderer } from 'three/webgpu';
import { Fn as Fn0, If, Loop, abs, acos, asin, atan, clamp, cos, dot, exp, float, fract, hash, max, min, mix, mx_fractal_noise_float, mx_worley_noise_float, normalize, pow, sin, smoothstep, sqrt, texture, uniform, uv, vec2, vec3, vec4, select } from 'three/tsl';

const Fn = Fn0 as any;
export const SUN = 13, MOON = .026;
const RG = 6360e3, RT_ = 6420e3, HR = 8000, HM = 1100;
export const W = 2048, H = 1024;
type V3 = [number, number, number];
const BR: V3 = [5.8e-6, 13.5e-6, 33.1e-6], BO: V3 = [.65e-6, 1.88e-6, .085e-6];

export interface Weather { /** 0 to 1 share of sky with cloud */ cover: number; /** coal haze: 1 a clear day */ haze: number; /** cloud thickness */ dense: number; rain: number; wind: [number, number] }
export const WEATHER: Record<string, Weather> = {
  clear: { cover: .2, haze: 1, dense: .8, rain: 0, wind: [6, 2] }, broken: { cover: .47, haze: 1.1, dense: 1, rain: 0, wind: [8, 2] },
  overcast: { cover: 1.05, haze: 1.8, dense: 1.1, rain: 0, wind: [5, 3] }, shower: { cover: .6, haze: 1.6, dense: 1.9, rain: 1, wind: [9, 3] },
};

/** colour of light that has come through the air from a direction (CPU copy of the shader's march) */
export function transmittance(dir: V3, haze: number): V3 {
  const y = dir[1]; let od = [0, 0, 0]; const b = 2 * (RG + 60) * y, c = (RG + 60) ** 2 - RT_ ** 2, len = (-b + Math.sqrt(b * b - 4 * c)) / 2, n = 48;
  for (let i = 0; i < n; i++) { const a = (i / n) ** 2 * len, e = ((i + 1) / n) ** 2 * len, s = (a + e) / 2, h = Math.sqrt((RG + 60) ** 2 + s * s + 2 * (RG + 60) * y * s) - RG; if (h < -400) return [0, 0, 0];
    const r = Math.exp(-h / HR), m = Math.exp(-h / HM) * 9e-6 * haze, o = Math.max(0, 1 - Math.abs(h - 25e3) / 15e3); for (let k = 0; k < 3; k++) od[k] += (BR[k] * r + m * [1, 1.06, 1.16][k] + BO[k] * o) * (e - a); }
  return od.map(v => Math.exp(-v)) as V3;
}

const u = { sun: uniform(new Vector3(0, 1, 0)), moon: uniform(new Vector3(0, 1, 0)), sunI: uniform(SUN), moonI: uniform(MOON), haze: uniform(1), cover: uniform(.3), dense: uniform(1), off: uniform(new Vector3()), glow: uniform(0) };

const ray = (ro: any, rd: any, r: number) => { const b = dot(ro, rd), c = dot(ro, ro).sub(r * r), d = b.mul(b).sub(c); return vec2(b.negate().sub(sqrt(max(d, 0))), b.negate().add(sqrt(max(d, 0)))).mul(select(d.greaterThan(0), 1, 0)).add(select(d.greaterThan(0), 0, -1)); };
const beta = (h: any) => { const r = exp(h.negate().div(HR)), m = exp(h.negate().div(HM)).mul(9e-6).mul(u.haze), o = max(0, float(1).sub(abs(h.sub(25e3)).div(15e3))).mul(1.25); return { r, m, ext: vec3(...BR).mul(r).add(vec3(1, 1.06, 1.16).mul(m)).add(vec3(...BO).mul(o)) }; };
const toLight = Fn(([p, l]: any) => { const len = ray(p, l, RT_).y, od = vec3(0).toVar();
  Loop({ start: 0, end: 10, type: 'int', name: 'j' } as any, ({ j }: any) => { const a = float(j).div(10), b = float(j).add(1).div(10), s = a.mul(a).add(b.mul(b)).mul(.5).mul(len), ds = b.mul(b).sub(a.mul(a)).mul(len); const h = p.add(l.mul(s)).length().sub(RG); od.addAssign(beta(max(h, 0)).ext.mul(ds)); });
  const b = dot(p, l), under = p.length().mul(p.length()).sub(b.mul(b)); // the earth's shadow, softened
  const shade = select(b.greaterThan(0), float(1), smoothstep(RG - 9000, RG + 1000, sqrt(max(under, 0)))); return exp(od.negate()).mul(shade); });
const phaseR = (c: any) => c.mul(c).add(1).mul(3 / (16 * Math.PI));
const hg = (c: any, g: number) => float((1 - g * g) / (4 * Math.PI)).div(pow(float(1 + g * g).sub(c.mul(2 * g)), 1.5));

const air = Fn(([rd]: any) => { const ro = vec3(0, RG + 60, 0), sum = vec3(0).toVar(), tr = vec3(1).toVar(), g = ray(ro, rd, RG), far = select(g.x.greaterThan(0), g.x, ray(ro, rd, RT_).y).toVar();
  const cs = dot(rd, u.sun), cm = dot(rd, u.moon);
  Loop({ start: 0, end: 28, type: 'int', name: 'i' } as any, ({ i }: any) => { const a = float(i).div(28), b = float(i).add(1).div(28), s0 = a.mul(a).mul(far), s1 = b.mul(b).mul(far), ds = s1.sub(s0), p = ro.add(rd.mul(s0.add(s1).mul(.5))).toVar(), h = p.length().sub(RG).max(0); const q = beta(h), step = exp(q.ext.mul(ds).negate()).toVar();
    const sca = vec3(...BR).mul(q.r), mie = q.m.mul(.92);
    const ls = toLight(p, u.sun).mul(u.sunI).toVar(), lm = toLight(p, u.moon).mul(u.moonI).toVar();
    const one = sca.mul(phaseR(cs)).add(mie.mul(hg(cs, .78).mul(.8).add(hg(cs, .2).mul(.2)))).mul(ls).add(sca.mul(phaseR(cm)).add(mie.mul(hg(cm, .78))).mul(lm));
    const many = sca.add(mie).mul(ls.mul(.4).add(vec3(.8, .96, 1.22).mul(dot(ls, vec3(.2, .4, .4))).mul(.6)).add(lm)).mul(.06).add(sca.mul(vec3(.55, .95, 1.2)).mul(u.sunI).mul(.0045).mul(smoothstep(.1, -.02, u.sun.y)).mul(exp(min(u.sun.y, 0).mul(26)))); // light scattered more than once arrives from everywhere
    const src = one.add(many); sum.addAssign(tr.mul(src).mul(vec3(1).sub(step)).div(max(q.ext, vec3(1e-9)))); tr.mulAssign(step); });
  return vec4(sum, tr.y); });

const BASE = 1100, TOP = 2700;
const density = Fn(([p, fine]: any) => { const h = p.y.sub(BASE).div(TOP - BASE), q = p.add(u.off).toVar();
  const big = mx_fractal_noise_float(q.mul(1 / 5200).mul(vec3(1, .6, 1)), 2, 2, .5, 1).mul(.5).add(.5), w = float(1).sub(mx_worley_noise_float(q.mul(1 / 1500)));
  const cover = u.cover.add(big.sub(.5).mul(.9)), shape = w.mul(.65).add(mx_fractal_noise_float(q.mul(1 / 900), 3, 2.1, .5, 1).mul(.28)).add(.12);
  const prof = smoothstep(0, .08, h).mul(smoothstep(1, .25, h)); const d = shape.add(cover.mul(1.25)).sub(1.05).mul(prof).toVar();
  If(fine.greaterThan(.5).and(d.greaterThan(0)), () => { d.subAssign(float(1).sub(mx_worley_noise_float(q.mul(1 / 260))).mul(.2).mul(float(1).sub(d.mul(2)).clamp(0, 1))); d.subAssign(mx_fractal_noise_float(q.mul(1 / 120), 3, 2.2, .55, 1).mul(.07)); });
  return clamp(d.mul(3.2), 0, 1).mul(u.dense); });
const clouds = Fn(([rd, back, px]: any) => { const col = back.toVar(), see = float(1).toVar();
  If(rd.y.greaterThan(.015), () => { const t0 = float(BASE).div(rd.y), t1 = min(float(TOP).div(rd.y), t0.add(9000)), n = 56, dt = t1.sub(t0).div(n), t = t0.add(dt.mul(hash(px.x.mul(1973).add(px.y.mul(9277))))).toVar(), tr = float(1).toVar(), li = vec3(0).toVar(), cs = dot(rd, u.sun), cm = dot(rd, u.moon);
    const lit = toLight(vec3(0, RG + 1800, 0), u.sun).mul(u.sunI).toVar(), lmo = toLight(vec3(0, RG + 1800, 0), u.moon).mul(u.moonI).toVar(), top0 = air(vec3(0, 1, 0)).rgb.mul(1.25).toVar(), top = mix(top0, vec3(1, .985, .96).mul(dot(top0, vec3(.3, .4, .3)).mul(1.1).add(lit.g.mul(.05))), smoothstep(.55, 1, u.cover)).toVar(), side0 = air(normalize(vec3(rd.x, .12, rd.z))).rgb.toVar(), side = mix(side0, vec3(dot(side0, vec3(.3, .4, .3))), smoothstep(.5, 1, u.cover)).toVar();
    const useMoon = u.sun.y.lessThan(-.1), L = select(useMoon, u.moon, u.sun).toVar(), Li = select(useMoon, lmo, lit).toVar(), c = select(useMoon, cm, cs).toVar();
    const ph = hg(c, .75).mul(.45).add(hg(c, .1).mul(.55)).add(hg(c, -.25).mul(.18)).toVar();
    Loop({ start: 0, end: n, type: 'int', name: 'i' } as any, () => { If(tr.greaterThan(.02), () => { const p = rd.mul(t).toVar(), d = density(p, 1).toVar();
      If(d.greaterThan(.002), () => { const od = float(0).toVar(), s = float(60).toVar(), q = p.toVar(); Loop({ start: 0, end: 5, type: 'int', name: 'k' } as any, () => { q.addAssign(L.mul(s)); od.addAssign(density(q, 0).mul(s)); s.mulAssign(1.9); });
        const e = od.mul(.016), beer = exp(e.negate()).add(exp(e.mul(-.22)).mul(.32)).add(exp(e.mul(-.05)).mul(.08)), h = p.y.sub(BASE).div(TOP - BASE);
        const src = Li.mul(beer).mul(ph).mul(2.1).add(mix(side.mul(.35), top, h.mul(.8).add(.2)).mul(.95)), a = exp(d.mul(dt).mul(-.02)); li.addAssign(tr.mul(src).mul(float(1).sub(a))); tr.mulAssign(a); }); t.addAssign(dt); }); });
    const far = exp(t0.div(-26e3).mul(u.haze.mul(.35).add(.65))); col.assign(mix(back, li.add(back.mul(tr)), far)); see.assign(tr); });
  return vec4(col, see); });

const dirOf = (q: any) => { const a = q.x.sub(.5).mul(2 * Math.PI), e = q.y.sub(.5).mul(Math.PI), c = cos(e); return vec3(cos(a).mul(c), sin(e), sin(a).mul(c)); };
/** panorama coordinate of a world direction */
export const skyUV = (d: any) => vec2(atan(d.z, d.x).div(2 * Math.PI).add(.5), asin(clamp(d.y, -1, 1)).div(Math.PI).add(.5));

const rt = new RenderTarget(W, H, { type: HalfFloatType, depthBuffer: false, generateMipmaps: true, minFilter: LinearMipmapLinearFilter, magFilter: LinearFilter, wrapS: RepeatWrapping, wrapT: ClampToEdgeWrapping });
export const skyTexture = rt.texture; 
export const skyNode = texture(skyTexture);
export const skyLevel = (d: any, level: any) => skyNode.sample(skyUV(d)).level(level);
const mat = new NodeMaterial(); mat.depthTest = mat.depthWrite = false;
mat.fragmentNode = Fn(() => { const q = vec2(uv().x, uv().y.oneMinus()), d = dirOf(vec2(q.x, q.y.oneMinus())).toVar(), up = vec3(d.x, max(d.y, .002), d.z).normalize().toVar(); const a = air(up).rgb.add(vec3(1, .55, .25).mul(u.glow).mul(exp(up.y.mul(-6)))).toVar(), c = clouds(up, a, uv().mul(vec2(W, H)).floor()).toVar();
  // under the horizon: what a wide city sends back up, so probes and mirrors have a floor
  const low = air(vec3(0, 1, 0)).rgb.mul(.35).add(toLight(vec3(0, RG + 60, 0), u.sun).mul(u.sunI).mul(max(u.sun.y, 0)).mul(.05)).toVar(); return vec4(mix(c.rgb, low, smoothstep(0, -.06, d.y)), c.a); })();
const quad = new QuadMesh(mat);

const setSky = (sun: V3, moon: V3, w: Weather, t: number) => {
  u.sun.value.set(...sun); u.moon.value.set(...moon); u.haze.value = w.haze; u.cover.value = w.cover; u.dense.value = w.dense; u.off.value.set(w.wind[0] * t * 220 + 9000, 0, w.wind[1] * t * 220);
  // lamplight of a big town on its own smoke, faint
  u.glow.value = .0022 * Math.min(1, Math.max(0, (-sun[1] - .05) / .15));
};
/** the whole sky at once: for a jump of the clock or the first picture. Costs 0.15 to 0.25 s at one go */
export function paintSky(r: Renderer, sun: V3, moon: V3, w: Weather, t: number) {
  job = next = null; watchMirror(r); setSky(sun, moon, w, t); const old = r.getRenderTarget(); r.setRenderTarget(rt); quad.render(r); r.setRenderTarget(old); (skyTexture as any).needsPMREMUpdate = true;
}

/**
 * The sky of a clock that walks: painted behind the shown one, a strip a frame, then its mirror light (what rough things reflect) a face or two a frame, and both put in place together at the end.
 * The shown sky stays whole until then, so nothing is ever lit by half of the old hour and half of the new.
 */
let job: Generator | null = null, next: (() => void) | null = null, mirror: any = null, back: any = null, mirrorBack: any = null;
/** the library makes the mirror light when a material first asks: remember where it put it */
function watchMirror(r: any) { const g = r.getPMREMGenerator(); if (g.skyWatched) return; g.skyWatched = true; const make = g.fromEquirectangular; g.fromEquirectangular = function (t: any, target: any) { const o = make.call(this, t, target); if (t === skyTexture) mirror = o; return o; }; }
/** rows a frame: under the horizon, and in the clouds, which cost about five times as much */ const LOW = 64, ROWS = 8;
function* paint(r: any): Generator {
  const to = (target: any, go: () => void) => { const old = r.getRenderTarget(), face = r.getActiveCubeFace(), lod = r.getActiveMipmapLevel(), clear = r.autoClear; r.setRenderTarget(target); try { go(); } finally { r.autoClear = clear; r.setRenderTarget(old, face, lod); } };
  if (!back) { back = rt.clone(); back.scissorTest = true; const g = r.getPMREMGenerator(); g._setSize(W / 4); mirrorBack = g._allocateTarget(); }
  // the first half of the rows lies under the horizon, the second is the sky with its clouds
  for (let y = 0, h = LOW; y < H; y += h) { h = y < H / 2 ? LOW : ROWS; back.scissor.set(0, y, W, h); back.texture.mipmapsAutoUpdate = y + h >= H; to(back, () => { r.autoClear = false; quad.render(r); }); yield; }
  const g = r.getPMREMGenerator(), cube = g._cubeMapGenerator; g._setSize(W / 4); cube.fromTexture(back.texture, g._getSourceTarget()); yield;
  /** runs the library's own filter, letting through only the wanted level and faces */
  const part = (lod: number, faces: number[]) => { g._cubeMapGenerator = { render(target: any, l: number, m: any) { if (l !== lod) return; const box = cube._boxMesh; box.material = m; to(target, () => { for (const f of faces) { r.setRenderTarget(target, f, l); r.render(box, cube._cubeCamera.children[f]); } }); } }; try { g._applyPMREM(mirrorBack); } finally { g._cubeMapGenerator = cube; } };
  const levels = mirror.texture.mipmaps.length; for (let l = 0; l < levels; l++) for (let f = 0, n = l === 0 ? 1 : l === 1 ? 3 : 6; f < 6; f += n) { part(l, Array.from({ length: n }, (_, i) => f + i)); yield; }
  const gpu = (t: any) => r.backend.get(t).texture, e = r.backend.device.createCommandEncoder();
  for (const [a, b] of [[back.texture, skyTexture], [mirrorBack.texture, mirror.texture]]) { const A = gpu(a), B = gpu(b); for (let m = 0; m < A.mipLevelCount; m++) e.copyTextureToTexture({ texture: A, mipLevel: m }, { texture: B, mipLevel: m }, [Math.max(1, A.width >> m), Math.max(1, A.height >> m), A.depthOrArrayLayers]); }
  r.backend.device.queue.submit([e.finish()]);
}
/** asks for the sky of this hour; the newest wish waits while one is being painted */
export function walkSky(r: Renderer, sun: V3, moon: V3, w: Weather, t: number) { if (!mirror) return paintSky(r, sun, moon, w, t); next = () => { setSky(sun, moon, w, t); job = paint(r); }; }
/**
 * One whole change behind the title card, from the shown sky to the same sky. The first change needs three pipelines nobody has asked for before; the library makes them on the spot, and in the ride
 * they had to wait behind every shader still in the queue: a freeze of up to 6 s on a first visit. false: no material has asked for the mirror light yet, try again after the next picture.
 */
let rehearsed = false; export function rehearseSky(r: Renderer) { if (rehearsed) return true; if (!mirror) return false; rehearsed = true; for (const _ of paint(r)); return true; }
/** one strip of it: call once a frame */
export function stepSky() { if (!job && next) { const go = next; next = null; go(); } if (job && job.next().done) job = null; }
export const sunColour = (dir: V3, haze: number, out = new Color()) => { const a = transmittance(dir, haze); return out.setRGB(a[0], a[1], a[2]); };
