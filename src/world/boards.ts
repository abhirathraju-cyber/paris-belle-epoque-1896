// @ts-nocheck
/**
 * Advertising boards on the square: tall paper-covered leaves leaning together, standing by the refuges or pushed about on handcarts. Form and size from the photochrom of about 1890-1900
 * (reference/place-bastille/1890-place-de-la-bastille-paris-france-ca-1890-1900.jpg), where one names Dufayel. The other bills, the small print, colours and exact spots are inferred.
 */
import { BoxGeometry, BufferAttribute, CanvasTexture, Group, Matrix4, Mesh, MeshStandardNodeMaterial, SRGBColorSpace } from 'three/webgpu'; import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js'; import { texture, uv, vec4 } from 'three/tsl';
import { letters } from '../kit/letters.ts'; import { white } from './assets.ts'; import { material } from '../render/materials.ts';
const W = 512, H = 1024, rnd = n => { const s = Math.sin(n * 57.3 + 4.1) * 43758.5453; return s - Math.floor(s); };
/** line: words, share of the height, face, colour */
const BILLS = [
  { paper: '#b89680', ink: '#231a17', lines: [['SALLE DES FÊTES', .035, 'sans'], ['GRANDS MAGASINS', .062, 'slab'], ['DUFAYEL', .16, 'slab', '#1a1312'], ['ENTRÉE LIBRE', .04, 'sans'], ['MEUBLES', .1, 'latin', '#6e1a14'], ['LITERIE CHAUFFAGE', .045, 'sans'], ['VENTE À CRÉDIT', .075, 'slab'], ['BOULEVARD BARBÈS', .05, 'sans']] },
  { paper: '#c4bba2', ink: '#1d2430', lines: [['CIRQUE D’HIVER', .1, 'latin', '#7c1c17'], ['TOUS LES SOIRS', .045, 'sans'], ['À 8 HEURES 30', .045, 'sans'], ['CLOWNS', .13, 'slab'], ['ÉCUYÈRES', .1, 'latin', '#7c1c17'], ['CHEVAUX DRESSÉS', .05, 'sans'], ['MATINÉE', .08, 'slab'], ['JEUDI ET DIMANCHE', .045, 'sans']] },
  { paper: '#b3a877', ink: '#1c1a16', lines: [['CHEMINS DE FER', .06, 'sans'], ['DE L’EST', .085, 'slab'], ['DIMANCHES', .11, 'latin', '#232a4a'], ['ET FÊTES', .085, 'latin', '#232a4a'], ['TRAINS', .11, 'slab'], ['DE PLAISIR', .085, 'slab'], ['PRIX TRÈS RÉDUITS', .045, 'sans'], ['BORDS DE LA MARNE', .055, 'sans']] }];
function sheet() {
  const c = document.createElement('canvas'); c.width = W * BILLS.length; c.height = H; const g = c.getContext('2d');
  BILLS.forEach((b, k) => { const x0 = k * W; g.save(); g.beginPath(); g.rect(x0, 0, W, H); g.clip(); g.fillStyle = b.paper; g.fillRect(x0, 0, W, H);
    g.strokeStyle = b.ink; g.lineWidth = 5; g.strokeRect(x0 + 22, 22, W - 44, H - 44); g.lineWidth = 2; g.strokeRect(x0 + 32, 32, W - 64, H - 64);
    const sum = b.lines.reduce((s, l) => s + l[1], 0), gap = (.9 - sum) / (b.lines.length); let y = H * (.05 + gap / 2); for (const [t, h, f, ink] of b.lines) { const l = letters(t, f), s = h * H, sx = Math.min((W - 92) / l.w, s * 1.15); y += h * H; g.fillStyle = ink ?? b.ink; for (const p of l.polys) { g.beginPath(); p.forEach(([u, v], i) => g[i ? 'lineTo' : 'moveTo'](x0 + W / 2 + (u - l.w / 2) * sx, y - v * s)); g.fill(); } y += gap * H; }
    /* seams of the pasted sheets, wrinkles, rain runs, torn corners showing older paper */ for (const v of [.34, .67]) { g.fillStyle = 'rgba(40,30,20,.35)'; g.fillRect(x0, H * v, W, 2); g.fillStyle = 'rgba(255,245,220,.18)'; g.fillRect(x0, H * v + 2, W, 3); }
    for (let i = 0; i < 90; i++) { const x = x0 + rnd(i + k * 91) * W, y = rnd(i + 200 + k) * H, a = rnd(i + 9) * 6.3, l = 15 + rnd(i + 33) * 90; g.strokeStyle = i % 2 ? 'rgba(255,248,225,.14)' : 'rgba(35,25,15,.16)'; g.lineWidth = 1 + rnd(i) * 2.4; g.beginPath(); g.moveTo(x, y); g.quadraticCurveTo(x + Math.cos(a) * l * .5 + 8, y + Math.sin(a) * l * .5, x + Math.cos(a) * l, y + Math.sin(a) * l); g.stroke(); }
    for (let i = 0; i < 60; i++) { const x = x0 + rnd(i + 400 + k) * W, w = 1.5 + rnd(i + 7) * 5, y = rnd(i + 80 + k) * H * .7, l = H * (.1 + rnd(i) * .5), q = g.createLinearGradient(0, y, 0, y + l); q.addColorStop(0, 'rgba(60,45,28,.2)'); q.addColorStop(1, 'rgba(60,45,28,0)'); g.fillStyle = q; g.fillRect(x, y, w, l); }
    for (let i = 0; i < 3; i++) { const r = false, cx = x0 + (r ? rnd(i + k * 3) * W : i % 2 ? W : 0), cy = r ? H * rnd(i + k * 7 + 3) : i > 1 ? 0 : H, s = 22 + rnd(i + k * 5) * 46; g.fillStyle = ['#8d8468', '#7b7a72', '#9d9276'][i % 3]; g.beginPath(); for (let j = 0; j < 11; j++) { const a = j / 11 * 6.3, d = s * (.55 + rnd(j + i * 13 + k) * .7); g[j ? 'lineTo' : 'moveTo'](cx + Math.cos(a) * d, cy + Math.sin(a) * d * 1.3); } g.fill(); }
    const m = g.createLinearGradient(0, H * .8, 0, H); m.addColorStop(0, 'rgba(50,40,28,0)'); m.addColorStop(1, 'rgba(50,40,28,.42)'); g.fillStyle = m; g.fillRect(x0, H * .8, W, H * .2); g.restore(); });
  const t = new CanvasTexture(c); t.colorSpace = SRGBColorSpace; t.anisotropy = 8; return t;
}
let paper = null; const bill = () => { if (!paper) { paper = new MeshStandardNodeMaterial(); paper.name = 'bill'; paper.colorNode = vec4(texture(sheet(), uv()).rgb.mul(.72), 1); paper.roughnessNode = undefined; paper.roughness = .82; paper.metalness = 0; } return paper; };
/** two leaves, w wide and h high, standing from y0, the feet `spread` apart; bills a and b outwards along +x and -x */
export function board(a: number, b: number, w = 1.25, h = 2.5, y0 = .12, spread = 1.05) {
  const leg = Math.min(y0, .14), lean = Math.atan2(spread / 2 - .05, h), wood = [], prints = [], G = new Group(); G.name = 'board';
  const bar = (sx, sy, sz, x, y, z, m) => { const g = new BoxGeometry(sx, sy, sz).toNonIndexed(); g.translate(x, y, z); g.applyMatrix4(m); wood.push(g); };
  for (const s of [1, -1]) { const m = new Matrix4().makeTranslation(s * spread / 2, y0, 0).multiply(new Matrix4().makeRotationZ(s * lean));
    bar(.022, h, w, 0, h / 2, 0, m); for (const z of [-1, 1]) bar(.055, h + leg * 1.02, .06, -s * .03, h / 2 - leg / 2, z * (w / 2 - .05), m); for (const y of [.12, h - .12, h * .5]) bar(.05, .06, w, -s * .03, y, 0, m);
    const k = s > 0 ? a : b, g = new BoxGeometry(.004, h - .05, w - .05).toNonIndexed(), u = g.attributes.uv; g.translate(s * .014, h / 2, 0); g.applyMatrix4(m); for (let i = 0; i < u.count; i++) u.setX(i, (k + .006 + u.getX(i) * .988) / BILLS.length); prints.push(g); }
  const I = new Matrix4(); for (const z of [-1, 1]) bar(spread * .62, .05, .035, 0, y0 + h * .38, z * (w / 2 - .06), I);
  const mesh = (l, m) => { const q = new Mesh(mergeGeometries(l), m); white(q.geometry); if (m.name !== 'bill') { const c = q.geometry.attributes.color; for (let i = 0; i < c.count; i++) c.setXYZW(i, .2, .2, .19, .6); } q.castShadow = q.receiveShadow = true; G.add(q); }; mesh(wood, material('oak')); mesh(prints, bill()); return G;
}
