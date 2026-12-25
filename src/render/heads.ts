// @ts-nocheck
/** Materials of the better heads (tools/assets/people/heads.py, docs/PEOPLE.md): skin from one whole photograph, eyes behind a clear cornea, single hairs. person() in people.ts calls them by the name in the file.
 *  Vertex alpha = how open the place is, worked out by rays with hat and collar on. */
import { AddEquation, CustomBlending, DoubleSide, MeshPhysicalNodeMaterial, OneFactor, OneMinusSrcAlphaFactor } from 'three/webgpu';
import { cameraPosition, float, mix, normalMap, normalView, normalWorld, normalWorldGeometry, positionViewDirection, positionWorld, smoothstep, vec2, vec3, vec4, vertexColor } from 'three/tsl';
import { env } from './materials.ts';
/** Light that has gone through a thin place, an ear, a nostril, the ends of hair, and comes out on the side turned away. It is added where the sun's light arrives, after the shadow has been taken off it:
 *  as a glow of its own it also burned in shaded streets. m.glow: colour and strength for a full sun, a function of n.l */
class Thin extends MeshPhysicalNodeMaterial {
  glow = null; reach = null;
  setupLightingModel(builder) { const l = super.setupLightingModel(builder), direct = l.direct, glow = this.glow, reach = this.reach;
    if (glow) l.direct = function (d, b) { direct.call(this, d, b); if (!d.lightNode?.light?.castShadow) return; const nl = normalView.dot(d.lightDirection), soft = nl.add(reach).div(reach.add(1)).max(0).sub(nl.max(0)).max(0); d.reflectedLight.directDiffuse.addAssign(glow.mul(d.lightColor).mul(soft)); };
    return l; }
}
/** person() makes a plain material: it becomes a Thin one here, so that its copies (rider, rooms) are Thin too */
const thin = (m, glow, reach) => { Object.setPrototypeOf(m, Thin.prototype); m.glow = glow; m.reach = reach;
  /* the far side of an ear lies in the ear's own shadow: there the sun is asked for 5 cm nearer to it. That is past an ear, but not past a head, a cap or a house */
  m.receivedShadowPositionNode = positionWorld.add(env.sunDir.mul(smoothstep(.10, -.05, normalWorldGeometry.dot(env.sunDir)).mul(.05))); };
export const FINE = {
  skinhdf(m, T) {
    const C = T('c', true).rgb, R = T('r'), open = vertexColor(0).a, shut = open.mul(R.r).oneMinus();
    // shade on skin is never grey: what light reaches a hollow has bounced off flesh first
    const alb = C.mul(vertexColor(0).rgb).mul(vec3(1).sub(shut.mul(vec3(.05, .17, .20)))); m.colorNode = vec4(alb, 1); m.normalNode = normalMap(T('n'), vec2(1)); /* the hollows count once: to the power of 1.5 a pale face under a cap came out as dark as his coat */ m.aoNode = open.pow(.8).mul(R.r); m.ior = 1.4;
    m.roughnessNode = R.g; m.specularIntensityNode = open.mul(R.r).mul(.95); /* a thin film of oil over the rougher skin */ m.clearcoatNode = open.mul(R.r).mul(smoothstep(.56, .40, R.g)).mul(.28); m.clearcoatRoughnessNode = float(.30); thin(m, alb.mul(vec3(1, .30, .15)).mul(open).mul(.028), R.b.mul(.45).add(.18));
  },
  eyehd(m, T) { const open = vertexColor(0).a; m.colorNode = vec4(T('c', true).rgb, 1); m.aoNode = open; m.roughnessNode = float(.35); m.specularIntensityNode = open.mul(.5); },
  /** the clear shell, the tears and the shade of the lids in one draw: colour red = how much it shines (added), alpha = how much it darkens what lies behind */
  cornea(m) {
    const v = vertexColor(0); m.colorNode = vec3(0); m.opacityNode = v.a; m.roughnessNode = float(.07); m.ior = 1.376; m.aoNode = v.r; m.specularIntensityNode = v.r;
    // the bright gap of sky between the roofs, small and sharp, always up and to one side of whoever looks: the picture of the sky we reflect is too coarse to show it, and without it an eye is dead
    const see = cameraPosition.sub(positionWorld).normalize(), side = vec3(see.z, 0, see.x.negate()), sky = see.add(side.mul(.50)).add(vec3(0, .20, 0)).normalize(), back = normalWorld.mul(normalWorld.dot(see).mul(2)).sub(see), day = env.sunCol.dot(vec3(.3, .5, .2)).mul(.9).add(env.gas.mul(.30)).add(.03);
    m.emissiveNode = vec3(1, .97, .92).mul(smoothstep(.93, .985, back.dot(sky))).mul(day).mul(v.r);
    m.transparent = true; m.depthWrite = false; m.blending = CustomBlending; m.blendEquation = AddEquation; m.blendSrc = OneFactor; m.blendDst = OneMinusSrcAlphaFactor;
  },
  hairhd(m) {
    const v = vertexColor(0), open = v.a, back = positionViewDirection.dot(normalView).abs().oneMinus();
    m.colorNode = vec4(v.rgb.mul(mix(.30, 1, open)).mul(HAIR), 1); m.aoNode = open; m.roughnessNode = float(.46); m.specularIntensityNode = open.mul(.26); m.side = DoubleSide; thin(m, v.rgb.mul(back).mul(open).mul(.034), float(.5));
  },
};
/** strands stand closer than the cards of the middle model */ const HAIR = .42;
