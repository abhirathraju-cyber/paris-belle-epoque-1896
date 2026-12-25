// @ts-nocheck
/** The sentry at the barracks, Rue des Francs-Bourgeois 12, day and night, rifle at his side. Only rosiers.ts loads this, on the dev server: his model lies in raw/m3 (tools/assets/life/garde.sh).
 *  Dress after Atget, "Gardes républicains devant le Palais de Justice", 1898-1900; colours, and that the house had a sentry in 1896, are inferred (docs/SOURCES.md). */
import { AnimationClip, BufferAttribute, BufferGeometry, Group, Mesh } from 'three/webgpu'; import { actor } from '../world/actors.ts'; import { material } from '../render/materials.ts'; import { B } from '../kit/mesh.ts'; import { pick, rnd } from './fig.ts';
const LINES = [['Circulez, s’il vous plaît.', 'Move along, please.'], ['On ne stationne pas devant la porte.', 'No stopping in front of the gate.'], ['Le vélo, pas ici.', 'Not here with the bicycle.']];
/** a rifle standing on its butt, muzzle up, 1.31 m with the bayonet off; stock to the front. After the picture, too small there to tell the model */
function rifle() {
  const b = new B(); b.world(); const rod = (p, q, r, m, c, n = 8) => { b.use(m, c); b.rod(p, q, r, n); }, WOOD = [.11, .06, .032], STEEL = [.16, .16, .17];
  b.use('oak', WOOD); b.box(-.017, 0, -.055, .017, .02, .062, .004, ''); for (const [y0, y1, z0, z1] of [[.012, .13, -.05, .052], [.13, .25, -.036, .044], [.25, .34, -.018, .032]]) b.box(-.017, y0, z0, .017, y1, z1, .006, ''); b.box(-.018, .34, -.024, .018, .60, .024, .006, '');
  rod([0, .6, .002], [0, 1.18, .004], .0155, 'oak', WOOD, 10); rod([0, .58, -.016], [0, 1.31, -.006], .0088, 'iron', STEEL, 10); rod([0, .4, -.022], [0, .58, -.018], .0145, 'iron', STEEL, 10); rod([.012, .43, -.016], [.062, .415, -.01], .006, 'iron', STEEL); rod([.062, .415, -.01], [.07, .413, -.009], .011, 'iron', STEEL);
  for (const y of [.84, 1.12]) rod([0, y, .001], [0, y + .016, .001], .0185, 'iron', STEEL, 10); for (const [p, q] of [[[0, .36, .024], [0, .37, .052]], [[0, .37, .052], [0, .43, .052]], [[0, .43, .052], [0, .44, .024]]]) rod(p, q, .0035, 'iron', STEEL, 5); rod([0, .16, .05], [0, .5, .062], .005, 'leather', [.05, .03, .02], 5); rod([0, .5, .062], [0, .84, .02], .005, 'leather', [.05, .03, .02], 5);
  const G = new Group(); for (const m of b.finish()) { const g = new BufferGeometry(); for (const [k, a, n] of [['position', m.position, 3], ['normal', m.normal, 3], ['uv', m.uv, 2]]) g.setAttribute(k, new BufferAttribute(a, n)); g.setAttribute('color', new BufferAttribute(m.color, 4, true)); g.setIndex(new BufferAttribute(m.index, 1)); const q = new Mesh(g, material(m.material)); q.castShadow = q.receiveShadow = true; G.add(q); } return G;
}
export async function sentry(L, x, z, turn, { file = '../../raw/m3/people-garde', lines = LINES } = {}) {
  const { g, S } = L, a = await actor(file, { person: true, clips: 'people-clips', look: 0, far: [12, 40] }), G = new Group(), y = g.y(x, z); G.name = 'sentry'; a.managed = true; G.add(a.group); a.put(x, z, turn, y); S.scene.add(G);
  /* right hand on the rifle from one clip, left arm hanging from another: a sentry has no hand in his pocket */
  a.play('idle_a', 0); a.play('stand_cane', 0); const arm = n => /(clavicle|upperarm|lowerarm|hand|thumb|index|middle|ring|pinky)\w*_l\b/.test(n), P = a.clip('stand_cane').getClip(), I = a.clip('idle_a').getClip();
  const c = new AnimationClip('sentry', P.duration, [...P.tracks.filter(t => !arm(t.name)), ...I.tracks.filter(t => arm(t.name))]); a.mixer.stopAllAction(); a.mixer.clipAction(c).play();
  const gun = rifle(); gun.position.set(.330 * a.size, 0, -.215 * a.size); gun.rotation.set(.052, 0, .087); a.group.add(gun); g.solid?.({ x, z, r: .32 });
  let said = 6; return { a, x, z, update(dt) { const d = Math.hypot(L.px - x, L.pz - z); a.group.visible = d < 170; if (d < 9) a.regard({ x: L.px, y: 1.5, z: L.pz }); else a.regard(null); if (d < 4.5 && Math.hypot(L.pvx, L.pvz) < .4) { if ((said -= dt) < 0) { said = 25 + rnd() * 20; const [fr, en] = pick(lines); g.say({ fr, en, at: { x, y: 1.75, z }, voice: 'man' }); } } else said = Math.max(said, 4); } };
}
