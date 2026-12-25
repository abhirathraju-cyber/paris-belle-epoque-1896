// @ts-nocheck  TSL nodes
/**
 * Steadying and enlarging the picture over time, after three.js' TAAUNode (MIT licence), whose jitter, targets and re-projection are used as they are. Changed here, because the library's crumbled round everything that moved:
 * - Each pixel counts, in the alpha of the history, how much picture it has gathered. A newly uncovered one learns fast (1, 1/2, 1/3 ...); the library gave its first jagged frame 97.5 % for a second.
 * - Newly uncovered pixels start from a soft mean of their neighbours, not from one jagged sample.
 * - The history is read with a sharp curve (Catmull-Rom in five reads); read straight, it was blurred again in every frame and the setts melted.
 * - Old colour may escape the neighbourhood test (thin lines) only where the picture stands still, and on the rider only while the light stays the same.
 */
import { exposure } from './exposure.ts';
import TAAUNode from 'three/addons/tsl/display/TAAUNode.js';
import { clipAABB, sampleCurrentDepth, flickerReduction } from 'three/addons/tsl/utils/TAAUtils.js';
import { convertToTexture, context, float, Fn, ivec2, luminance, mix, OnAfterRenderPipeline, OnBeforeRenderPipeline, safeHalfFloat, smoothstep, uniform, uv, vec2, vec3, vec4 } from 'three/tsl'; import { Vector2, Vector3, Vector4 } from 'three/webgpu';

/** the brightest a point may be, as a multiple of white after exposure. The sun or a lamp mirrored in a glass near the eye reaches the end of the number range (65504) in a point or two, and the glow made a white flash over the whole picture of that. Colour is kept, only the strength is held */
const TOP = 120, tame = c => { const top = float(TOP).div(exposure.max(1e-3)), m = c.r.max(c.g).max(c.b); return vec4(c.rgb.mul(top.div(m.max(top))), c.a); };
/** frames remembered when the picture stands still, and at full speed */ const STILL = 40, MOVING = 14;

/** Who rides: he is nearly always in the picture and stands still in it while lamps go by. The game puts his group here (game/ride/rig.ts) */ export const rider = { group: null };
const _at = new Vector3();

class Steady extends TAAUNode {
  /** the middle of him as the camera sees it, and 1 while he is there; what a step to the side is on the screen at one metre */ him = uniform(new Vector4()); lens = uniform(new Vector2(1, 1));
  updateBefore(frame) { const g = rider.group, c = this.camera, p = c.projectionMatrix.elements; if (g?.visible) { g.getWorldPosition(_at); _at.y += .95; _at.applyMatrix4(c.matrixWorldInverse); this.him.value.set(_at.x, _at.y, _at.z, 1); } else this.him.value.w = 0; this.lens.value.set(1 / p[0], 1 / p[5]); return super.updateBefore(frame); }
  setup(builder) {
    this.depthNode.build(builder); this.velocityNode.build(builder); this.beautyNode.build(builder);
    if (builder.renderPipeline && !builder.context.renderPipelineState.viewOffsetOwner) { builder.context.renderPipelineState.viewOffsetOwner = this;
      OnBeforeRenderPipeline(() => { const t = (this.beautyNode.isRTTNode ? this.beautyNode.renderTarget : this.beautyNode.passNode.renderTarget).texture; this.setViewOffset(t.width, t.height); }); OnAfterRenderPipeline(() => { this.clearViewOffset(); }); }
    const H = this._historyTextureNode;
    const resolve = Fn(() => {
      const at = uv(), size = this.beautyNode.size(), sizeF = vec2(size), outF = vec2(H.size()), p = at.mul(sizeF), tapF = p.sub(vec2(.5).add(this._jitterOffset)).round(), tap0 = ivec2(tapF);
      const D = sampleCurrentDepth(this.depthNode, tapF, this._cameraNearFar), near = D.get('closestDepth'), far = D.get('farthestDepth');
      const was = this._reprojection.getHistoryUV(at, D.get('closestPositionTexel')).toConst(), wasDepth = this._reprojection.getPreviousDepth(was, this._cameraNearFar);
      const inside = was.greaterThanEqual(0).all().and(was.lessThanEqual(1).all()), edge = far.sub(near).greaterThan(this.edgeDepthDiff), uncovered = near.sub(wasDepth).greaterThan(this.depthThreshold);
      const known = inside.and(edge.or(uncovered.not())).toConst(), shift = at.sub(was).mul(outF).length().toConst();
      /* the present picture: a sharp and a soft mean of nine samples */
      const scale = outF.div(sizeF).min(1.99).toConst(), sharp = vec4(0).toVar(), sw = float(0).toVar(), soft = vec4(0).toVar(), gw = float(0).toVar(), m1 = vec4(0).toVar(), m2 = vec4(0).toVar(); let mid, lo, hi;
      for (const [x, y] of [[0, 0], [-1, -1], [0, -1], [1, -1], [-1, 0], [1, 0], [-1, 1], [0, 1], [1, 1]]) {
        const tap = tap0.add(ivec2(x, y)), d = p.sub(vec2(tap).add(vec2(.5).add(this._jitterOffset))).toConst(), e = d.mul(scale), d2 = e.dot(e), taper = d2.mul(.25).oneMinus().max(0), w = d2.oneMinus().mul(taper.pow2()).mul(taper).toConst(), g = d.dot(d).mul(-1.1).exp().toConst();
        const c = tame(safeHalfFloat(this.beautyNode.load(tap.clamp(ivec2(0), ivec2(size).sub(1))))).toConst(); if (!mid) mid = lo = hi = c; else { lo = lo.min(c); hi = hi.max(c); }
        sharp.addAssign(c.mul(w)); sw.addAssign(w); /* one glint must not light up the whole soft mean */ const k = g.div(luminance(c.rgb).add(1)); soft.addAssign(c.mul(k)); gw.addAssign(k); m1.addAssign(c); m2.addAssign(c.pow2()); }
      const covered = sw.greaterThan(1e-5), crisp = covered.select(sharp.div(sw.max(1e-5)).clamp(lo, hi), mid), mean = m1.div(9), fast = shift.div(this.maxVelocityLength).saturate();
      const spread = m2.div(9).sub(mean.pow2()).max(0).sqrt().mul(mix(.5, 1, fast.oneMinus().pow2())), a = mean.sub(spread), b = mean.add(spread);
      /* the history */
      const age = known.select(safeHalfFloat(H.sample(was)).a, 0).toConst();
      const q = was.mul(outF), c1 = q.sub(.5).floor().add(.5).toConst(), f = q.sub(c1).toConst(), w0 = f.mul(f.mul(f.mul(-.5).add(1)).sub(.5)), w1 = f.mul(f).mul(f.mul(1.5).sub(2.5)).add(1), w2 = f.mul(f.mul(f.mul(-1.5).add(2)).add(.5)), w3 = f.mul(f).mul(f.mul(.5).sub(.5)), w12 = w1.add(w2).toConst();
      const t0 = c1.sub(1).div(outF), t3 = c1.add(2).div(outF), t12 = c1.add(w2.div(w12)).div(outF), get = (x, y) => safeHalfFloat(H.sample(vec2(x, y))).rgb;
      const k0 = w12.x.mul(w0.y), k1 = w0.x.mul(w12.y), k2 = w12.x.mul(w12.y), k3 = w3.x.mul(w12.y), k4 = w12.x.mul(w3.y);
      const cr = get(t12.x, t0.y).mul(k0).add(get(t0.x, t12.y).mul(k1)).add(get(t12.x, t12.y).mul(k2)).add(get(t3.x, t12.y).mul(k3)).add(get(t12.x, t3.y).mul(k4)).div(k0.add(k1).add(k2).add(k3).add(k4)).max(0);
      const old = vec4(cr, 1).toConst(), clipped = clipAABB(mean.clamp(a, b), old, a, b);
      const lum = luminance(mean.rgb).max(1e-4), thin = luminance(crisp.rgb).sub(lum).abs().div(lum).smoothstep(0, .2), stands = near.sub(wasDepth).abs().lessThanEqual(this.depthThreshold).and(inside).select(smoothstep(1.5, .3, shift), 0);
      /* nor, on the rider, where the light changes: a lamp he passed, or that passed him, left single points of the old light on his coat, a scatter of specks. The five reads of the history, spread over four points each way, tell how bright it was here. Only within a metre or so of him: leaves and thin lines are calmer with the old colour */
      const around = luminance(get(t12.x, t0.y).add(get(t0.x, t12.y)).add(get(t12.x, t12.y)).add(get(t3.x, t12.y)).add(get(t12.x, t3.y)).div(5)), away = this._cameraNearFar.x.div(near.oneMinus().max(1e-5)), here = vec3(at.x.mul(2).sub(1).mul(this.lens.x).mul(away), at.y.mul(-2).add(1).mul(this.lens.y).mul(away), away.negate());
      const on = smoothstep(1.3, 1.1, here.sub(this.him.xyz).length()).mul(this.him.w), same = mix(float(1), smoothstep(.35, .12, around.sub(lum).abs().div(around.max(lum))), on);
      const past = mix(clipped, old, thin.mul(stands).mul(same));
      /* how much of the present picture */
      const share = covered.select(sw.mul(scale.x.mul(scale.y)), 0).clamp(0, 2), most = mix(float(STILL), float(MOVING), smoothstep(.5, 10, shift)), held = age.min(most).toConst(), young = smoothstep(5, 1, held).toConst();
      const now = mix(crisp, soft.div(gw.max(1e-5)), young), part = known.select(mix(share, share.max(.6), young).div(held.add(share).max(.6)).add(fast).saturate(), 1);
      return vec4(flickerReduction(now, past, part).rgb, known.select(held.add(share.max(.25)), 1));
    });
    const shared = context(builder.getSharedContext()); this._resolveMaterial.contextNode = shared; this._resolveMaterial.fragmentNode = resolve(); this._seedMaterial.contextNode = shared; this._seedMaterial.fragmentNode = this.beautyNode.sample(uv());
    return this._textureNode;
  }
}
export const steadied = (beauty, depth, velocity, camera) => new Steady(convertToTexture(beauty), depth, velocity, camera);
