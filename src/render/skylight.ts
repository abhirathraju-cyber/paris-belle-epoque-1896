// @ts-nocheck  TSL nodes: the shipped types reject much valid shader code
/** Light from the sky as one custom light: mirror light from the sky panorama everywhere, dimmed by how much sky the probes say is open; soft light from probes inside their volume and from the plain sky outside it. */
import { Light, LightingNode, type Renderer } from 'three/webgpu';
import { If, float, luminance, mix, normalView, normalWorld, pmremTexture, positionViewDirection, reflect, roughness, cameraViewMatrix, smoothstep, transformDirection, uniform, vec3, vec4 } from 'three/tsl';
import { skyTexture } from './atmosphere.ts';
export class SkyFill extends Light { isSkyFill = true; type = 'SkyFill'; intensity = 1; }
export const inProbes = uniform(1);
/** how much more of the night sky's light the eye makes out once used to the dark: 0 by day */ export const nightEye = uniform(0);
/** 0 while probes take their first picture: they see the sky itself, so surfaces must not be lit by it twice */ export const openFill = uniform(1);
class SkyFillNode extends (LightingNode as any) {
  static get type() { return 'SkyFillNode'; }
  light: any; constructor(light: any) { super(); this.light = light; }
  setup(b: any) {
    const r = reflect((positionViewDirection as any).negate(), normalView), rw = (transformDirection as any)(mix(r, normalView, (roughness as any).mul(roughness).mul(roughness)), (cameraViewMatrix as any).inverse?.() ?? cameraViewMatrix);
    const dirW = (r as any).transformDirection ? vec3(vec4(mix(r, normalView, (roughness as any).pow(4)).normalize(), 0).mul(cameraViewMatrix as any).xyz) : rw;
    const spec = (pmremTexture as any)(skyTexture, dirW.normalize(), roughness);
    const flat = (pmremTexture as any)(skyTexture, normalWorld, float(1)).rgb.mul(Math.PI);
    // low mirror rays meet the houses opposite, not the bright rim of the sky
    const up = dirW.normalize().y, town = flat.mul(.075), seen = mix(town, spec.rgb, (normalWorld as any).y.abs().smoothstep(.6, .95).max(smoothstep(float(.03).sub((roughness as any).mul(.3)), float(.24).add((roughness as any).mul(.2)), up)));
    const c = b.context;
    if (c.lightProbeIrradiance) { const within = (c.lightProbePriority as any).greaterThan(-1e9), open = float(1).toVar(), irr = flat.mul(nightEye).toVar();
      If(within, () => { open.assign((luminance as any)(c.lightProbeIrradiance).div((luminance as any)(flat).max(1e-5)).mul(1.15).clamp(.04, 1)); }).Else(() => { irr.assign(flat.mul(.62)); });
      c.radiance.addAssign(seen.mul(open)); c.irradiance.addAssign(irr.mul(openFill));
    } else { c.radiance.addAssign(seen.mul(.7)); c.irradiance.addAssign(flat.mul(.62).mul(openFill)); }
  }
}
export function registerSky(r: Renderer) { (SkyFill as any).registerNode ? (SkyFill as any).registerNode(SkyFillNode) : (r as any).library.addLight(SkyFillNode, SkyFill); }
