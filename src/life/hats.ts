// @ts-nocheck
/** What the player wears on his head, and what people make of it. The hatter (src/game/rooms) sets g.player.hat: cap (also when nothing is set), straw, bowler or top, and emits 'headwear' when he changes it and 'hat-off' when it blows away.
 *  That a hat was read as a sign of a man's place is well known; who says what here is ours (docs/SOURCES.md). It goes by trade and manners, never by where somebody comes from. */
import { at, pick, rnd, turnTo } from './fig.ts';
const WORK = /workman|carter|stallholder|marketwoman|laundress/, SMART = /^(gentleman|doctor)$/, DESK = /^(customer|student|waiter)$/;
const SAY = {
  cap: [[WORK, [['Salut, camarade !', 'Hello, comrade!'], at(4, 18, ['Ça roule ?', 'Rolling along?']), ['T’as pas du feu, mon vieux ?', 'Got a light, old man?'], ['Fais attention aux pavés, mon gars.', 'Mind the cobbles, lad.']]]],
  straw: [[/student|customer|midinette/, [at(6, 19, ['Un canotier ! On va à Joinville ?', 'A boater! Off to Joinville?'], true), ['Il vous va bien, ce canotier.', 'That boater suits you.']]]],
  bowler: [[/customer|waiter|stallholder/, [at(4, 18.5, ['Bonjour, monsieur. À votre service.', 'Good day, sir. At your service.']), at(18.5, 28, ['Bonsoir, monsieur.', 'Good evening, sir.'])]]],
  top: [[/cabman/, [['Voiture, bourgeois ?', 'Cab, guv’nor?'], ['Une voiture, monsieur ? C’est plus digne.', 'A cab, sir? It’s more dignified.']]], [/schoolboy/, [['Oh ! Le tuyau de poêle !', 'Oh! Look at the stovepipe!'], ['Monsieur va à la noce ?', 'Is the gentleman off to a wedding?']]], [SMART, [at(4, 18.5, ['Monsieur, mes hommages.', 'My compliments, sir.']), at(18.5, 28, ['Bonsoir, cher monsieur.', 'Good evening, my dear sir.'])]], [WORK, [['Faites place, voilà un monsieur !', 'Make way, here comes a gentleman!'], ['Monsieur s’est perdu ?', 'Has the gentleman lost his way?']]]] };
const FAST = [['À bicyclette en haut-de-forme !', 'On a bicycle in a top hat!'], ['Tenez votre chapeau, monsieur !', 'Hold on to your hat, sir!'], ['Où est l’enterrement ?', 'Where’s the funeral?']], OFF = [['Votre chapeau, monsieur !', 'Your hat, sir!'], ['Eh ! Le chapeau ! Il s’envole !', 'Hey! The hat! It’s flying off!'], ['Attrapez-le !', 'Catch it!']], NEW = { cap: [['Tiens, une casquette. On se met au travail ?', 'Well, a cap. Off to work, are we?']], straw: [['Un canotier ! C’est dimanche ?', 'A boater! Is it Sunday?']], bowler: [['Joli melon, monsieur.', 'A fine bowler, sir.']], top: [['Quelle élégance !', 'How elegant!'], ['Il a fait un héritage, celui-là ?', 'Has that one come into money?']] };
/** tip: does this person lift his hat to such a hat? */
export const lifts = (hat, f) => hat === 'top' ? SMART.test(f.file) || DESK.test(f.file) : hat === 'bowler' ? DESK.test(f.file) : false;
export default function (L) {
  const { g } = L, P = g.player, eye = { x: 0, y: 0, z: 0 }, hat = () => P.hat ?? 'cap'; let next = 6, beat = 0, laugh = 0;
  const near = r => L.figs.filter(f => f.out && !f.flat && !f.keep && !f.sure && !(f.mood > 0) && !(f.hurt > L.t) && (f.hatted ?? -1) < L.t && Math.hypot(f.x - P.x, f.z - P.z) < r).sort((a, b) => a.d - b.d);
  const look = (f, secs) => { eye.x = P.x; eye.z = P.z; eye.y = g.y(P.x, P.z) + 1.55; f.regard(eye); f.looked = L.t + secs; f.hatted = L.t + 90; };
  const tip = f => { if (f.woman || f.child || f.pose || f.way || f.follow || f.role === 'fixed') return; f.face = turnTo(f.x, f.z, P.x, P.z); f.pose = 'tip_hat'; f.a.play('tip_hat', .2, 0); f.clip = 'tip_hat'; f.unpose = L.t + 2.3; };
  g.on('headwear', () => { if (P.room) return; const l = near(8); for (const f of l.slice(0, 4)) look(f, 2 + rnd() * 2); if (l[0]) L.shout(l[0], ...pick(NEW[hat()] ?? NEW.cap)); next = 12; });
  g.on('hat-off', e => { const l = near(14); for (const f of l.slice(0, 5)) { const q = { x: e.x, y: g.y(e.x, e.z) + .2, z: e.z }; f.regard(q); f.looked = L.t + 3; } if (l[0]) L.shout(l[0], ...pick(OFF)); });
  return { hat, lifts: f => lifts(hat(), f), update(dt) { next -= dt; laugh -= dt; if ((beat -= dt) > 0 || P.room || P.mode === 'none') return; beat = .4; const h = hat(), v = Math.hypot(L.pvx, L.pvz);
    if (h === 'top' && P.mode === 'ride' && v > 5 && laugh <= 0) { const f = near(9)[0]; if (f) { laugh = 25 + rnd() * 20; look(f, 2.5); L.shout(f, ...pick(FAST)); } return; }
    if (next > 0 || v > 3.5) return; for (const f of near(5.5)) { const set = SAY[h]?.find(([who]) => who.test(f.file)); if (!set) continue; look(f, 2.4); if (lifts(h, f)) tip(f); f.say(...pick(set[1])); next = 14 + rnd() * 22; return; } } };
}
