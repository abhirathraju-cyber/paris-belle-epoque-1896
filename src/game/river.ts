// @ts-nocheck
/** To the river by word of mouth: a passer-by or a policeman tells the way and points down the right street; early in the first ride somebody mentions it unasked. Loaded with the M3 switch only: on the small map there is no river to send anybody to.
 *  No signposts: we have no source for one in these streets. */
import { keep } from './keep.ts'; import { lineGap, type XZ } from '../world/loop.ts';
/** the streets that lead to the water, from the town down */ export const WAYS: { fr: string; en: string; line: XZ[]; /** how they start, French and English */ by: string; /** where the boulevard ends one turns: the map stops before the bridge */ turn?: XZ }[] = [
  { by: 'le', fr: 'boulevard Henri IV', en: 'the Boulevard Henri IV', line: [[-98.6, 45.1], [-476, 213], [-534, 164], [-600, 109]], turn: [-476, 213] },
  { by: 'la', fr: 'rue Saint-Paul', en: 'the Rue Saint-Paul', line: [[-468.9, -168], [-639.2, 81.8]] },
  { by: 'la', fr: 'rue du Pont-Louis-Philippe', en: 'the Rue du Pont Louis-Philippe', line: [[-917, -354.1], [-940.4, -295], [-1038.8, -142.2]] },
  { by: 'la', fr: 'rue de Lobau', en: 'the Rue de Lobau', line: [[-1120.3, -429.5], [-1180, -279.5], [-1206, -250]] }];
/** the edge of the quays, for "you are there" */ export const BANK: XZ[] = [[-1440, -353], [-1312, -300], [-1236, -245], [-1045, -122], [-852, -13], [-660, 97], [-627, 116], [-609, 171], [-609, 262]];
const FR = ['Une', 'Deux', 'Trois', 'Quatre', 'Cinq', 'Six', 'Sept', 'Huit', 'Neuf', 'Dix'], EN = ['One', 'Two', 'Three', 'Four', 'Five', 'Six', 'Seven', 'Eight', 'Nine', 'Ten'];
const len = (l: XZ[]) => l.slice(1).reduce((s, p, i) => s + Math.hypot(p[0] - l[i][0], p[1] - l[i][1]), 0);
export interface Told { fr: string; en: string; /** where he points */ to: XZ; here: boolean }
export function tell(p: XZ): Told {
  if (lineGap(p, BANK) < 45) { const to = BANK.reduce((a, b) => Math.hypot(a[0] - p[0], a[1] - p[1]) < Math.hypot(b[0] - p[0], b[1] - p[1]) ? a : b); return { fr: 'La Seine ? C’est ce qui est mouillé, monsieur.', en: 'The Seine? It is the wet part, sir.', to, here: true }; }
  const best = WAYS.map(w => { const on = lineGap(p, w.line), end = w.line[w.line.length - 1]; return on < 22 ? { w, on: true, m: Math.hypot(end[0] - p[0], end[1] - p[1]) } : { w, on: false, m: Math.hypot(w.line[0][0] - p[0], w.line[0][1] - p[1]) * 1.2 + len(w.line) }; }).sort((a, b) => a.m - b.m)[0], w = best.w, min = Math.max(1, Math.min(10, Math.round(best.m / 4.5 / 60))), fr = FR[min - 1] + (min > 1 ? ' minutes' : ' minute'), en = EN[min - 1] + (min > 1 ? ' minutes' : ' minute');
  const t = w.turn && Math.hypot(w.turn[0] - p[0], w.turn[1] - p[1]) > 40 && p[0] > w.turn[0], thenF = t ? ', puis à droite' : '', thenE = t ? ', then right' : '';
  return best.on ? { fr: `La Seine ? Tout droit, au bout de la rue${thenF}. ${fr} à bicyclette.`, en: `The Seine? Straight on, to the end of the street${thenE}. ${en} by bicycle.`, to: t ? w.turn : w.line[w.line.length - 1], here: false }
    : { fr: `La Seine ? Par ${w.by} ${w.fr}, jusqu’au bout${thenF}. ${fr} à bicyclette.`, en: `The Seine? By ${w.en}, right to the end${thenE}. ${en} by bicycle.`, to: w.line[0], here: false }; }
/** said unasked at the mouth of the boulevard, or after a while anywhere near the Bastille */ export const EARLY = { fr: 'Il fait meilleur au bord de l’eau. C’est par là, au bout du boulevard Henri IV, à droite.', en: 'It is cooler by the water. That way: at the end of the Boulevard Henri IV, on the right.' }, MOUTH: XZ = [-98.6, 45.1];
export function river(g: any, stage: any) {
  const P = g.player, been = keep<{ seen?: boolean; told?: boolean }>('river', {}), L = () => g.parts.life?.L; let still = 0, rode = 0, beat = 0, who = null, wait = 0;
  /** somebody one can speak to: a policeman always; until he has seen the river, anybody with nothing better to do */ const near = () => { const l = L(); if (!l) return null; let best = null, d = 3; for (const f of l.figs) { if (!f.out || f.lift || f.sill || f.queue || f.flat || !f.a?.group?.visible) continue; if (f.role ? f.role !== 'law' : been.value.seen || f.keep || f.child) continue; const m = Math.hypot(f.x - P.x, f.z - P.z); if (m < d) { d = m; best = f; } } return best; };
  const ask = () => { const f = who; if (!f) return; const t = tell([P.x, P.z]); wait = 9; stage.point(f, t.to); setTimeout(() => { if (f.out) g.say({ fr: t.fr, en: t.en, secs: 4.4, first: true, at: { x: f.x, y: (f.y ?? 0) + 1.6, z: f.z }, voice: f.woman ? 'woman' : 'man' }); }, 700); };
  /* below the bicycle and the way off it, like all talk: rank -1.5 is the errands' */ g.spot({ get x() { return P.x; }, get z() { return P.z; }, r: 1, rank: -1.7, modes: ['foot'], label: () => who && wait <= 0 && still > .5 && !P.room ? 'Ask the way to the river' : null, act: ask });
  return { name: 'river', get seen() { return !!been.value.seen; }, get who() { return who; }, tell, update(dt: number) { if (g.busy) return; wait -= dt; still = Math.abs(P.v) < .4 ? still + dt : 0; if (P.mode === 'ride' && !document.body.classList.contains('opening')) rode += dt; if ((beat -= dt) > 0) return; beat = .25; who = P.mode === 'foot' && !P.room ? near() : null;
    if (!been.value.seen && lineGap([P.x, P.z], BANK) < 25) { been.value = { ...been.value, seen: true }; been.save(); }
    if (!been.value.seen && !been.value.told && !g.parts.errands?.now && P.mode === 'ride' && rode > 12) { const m = Math.hypot(P.x - MOUTH[0], P.z - MOUTH[1]); if ((m < 45 || rode > 70 && m < 260) && /* somebody must be there to say it */ L()?.figs.some(f => f.out && !f.role && !f.keep && !f.flat && Math.hypot(f.x - P.x, f.z - P.z) < 14)) { been.value = { ...been.value, told: true }; been.save(); stage.play({ gather: 'point', at: [MOUTH[0], 1.5, MOUTH[1]], say: EARLY }); } } } };
}
