/**
 * Rue de Rivoli from the Rue Pavée to the square of the Hôtel de Ville, and the square, front by front. Same shape as src/world/areas/rosiers.ts; loaded with the M3 switch only.
 *   A  seen in a picture of the time     W  written source     I  invented for the game
 * Units run from left to right as one stands in the street and looks at the house. House numbers: today's up to 16 (national address base), beyond that counted on, so good to a few houses only.
 * We have found no picture of the shops of this stretch: the houses are those of the street cut through here in the 1850s, and the trades and names below are ours. The barracks, the town hall and the square follow pictures (docs/SOURCES.md).
 * The Bazar: in 1896 a row of old houses bought one after another (1878 to 1901, French Wikipedia). Its name still trades, so the boards say GRAND BAZAR.
 */
import type { Edge, RGB, StoreyTweak, Trade, Unit } from '../../kit/types.ts'; import type { Front } from './rosiers.ts';
const OX: RGB = [.085, .018, .014], GREEN: RGB = [.018, .04, .028], BROWN: RGB = [.05, .03, .02], BLACK: RGB = [.028, .027, .026], BLUE: RGB = [.02, .03, .055], OCHRE: RGB = [.24, .15, .055], PALE: RGB = [.3, .3, .28];
const shop = (trade: Trade, name: string, paint: RGB, awning = 0): Unit => ({ kind: 'shop', trade, name, paint, awning }), tall = (trade: Trade, name: string, paint: RGB, awning = 0): Unit => ({ ...shop(trade, name, paint, awning), entresol: true, gilt: true }), cafe = (name: string, paint: RGB): Unit => ({ kind: 'cafe', trade: 'wine', name, paint, awning: 1.8 }), door: Unit = { kind: 'door' }, porte: Unit = { kind: 'porte' }, win: Unit = { kind: 'window' };
const I = 'I' as const, why = '', arcade: Unit = { kind: 'arch', trade: 'tailor', paint: GREEN, awning: 1.8, stripe: null };
/** even numbers, the north side, going west */
export const NORTH: Front[] = [
  { no: '10', id: '750091808', units: [shop('chemist', 'PHARMACIE', GREEN), shop('draper', 'BLANC ET LINGERIE', BLUE, 1.5), porte, shop('watch', 'HORLOGERIE', BLACK), cafe('CAFE', BROWN)], sure: I, why },
  { no: '12', id: '750074854', units: [shop('tobacco', 'TABAC', OX, 1.2), porte, shop('hatter', 'CHAPELLERIE', BLACK, 1.3)], sure: I, why },
  { no: '14', id: '750112907', units: [shop('tailor', 'CHAUSSURES', BROWN, 1.5), porte, shop('bakery', 'PATISSERIE', OCHRE, 1.6), shop('watch', 'BIJOUTERIE', BLACK)], sure: I, why },
  { no: '16', id: '750060588', units: [tall('draper', 'NOUVEAUTES', BLACK, 1.7), porte, shop('draper', 'RUBANS ET DENTELLES', BLUE, 1.4), shop('grocer', 'COMESTIBLES', GREEN, 1.5)], sure: I, why },
  { no: '18', id: '750115469', units: [cafe('CAFE RESTAURANT', OX), porte, shop('tailor', 'PARAPLUIES ET CANNES', BLACK), shop('books', 'PAPETERIE', GREEN)], sure: I, why },
  { no: '20', id: '750051637', units: [shop('furniture', 'LITERIE', BROWN, 1.4), porte, shop('wine', 'VINS FINS', OX), shop('laundry', 'TEINTURERIE', BLUE)], sure: I, why },
  { no: '22', id: '750123145', units: [shop('tailor', 'CHEMISERIE', BLACK, 1.5), door, shop('draper', 'CORSETS', BLUE, 1.2), shop('hatter', 'MODES', BROWN)], sure: I, why },
  { no: '24', id: '750001684', units: [shop('grocer', 'EPICERIE CENTRALE', GREEN, 1.7), door, shop('butcher', 'CHARCUTERIE', OX, 1.4)], sure: I, why },
  { no: '26', id: '750083387', units: [shop('ironmonger', 'ARTICLES DE MENAGE', BLACK, 1.5), door, cafe('AU BON ACCUEIL', OX)], sure: I, why },
  { no: '28', id: '750028016', units: [cafe('BRASSERIE', BROWN), door, shop('watch', 'OPTICIEN', BLACK)], sure: I, why },
  { no: '30', id: '750108466', units: [tall('tailor', 'VETEMENTS POUR HOMMES', BLACK, 1.6), porte, shop('tailor', 'CHAUSSURES', BROWN, 1.4), shop('chemist', 'HERBORISTERIE', GREEN)], sure: I, why },
  { no: '32', id: '750098046', units: [shop('bakery', 'BOULANGERIE', OCHRE, 1.5), door, shop('draper', 'MERCERIE', BLUE, 1.2), shop('books', 'LIBRAIRIE', GREEN)], sure: I, why },
  { no: '34', id: '750016926', units: [shop('furniture', 'TAPIS ET RIDEAUX', BROWN, 1.6), door, shop('tailor', 'GANTERIE', BLACK)], sure: I, why },
  { no: '36', id: '750105412', units: [shop('tobacco', 'TABAC', OX), door, cafe('VINS ET CAFE', OX)], sure: I, why },
  { no: '38', id: '750053763', units: [cafe('CAFE', BROWN), door], sure: I, why },
  { no: '40', id: '750015855', units: [shop('watch', 'BIJOUTERIE', BLACK), door, shop('draper', 'BONNETERIE', BLUE, 1.3)], sure: I, why },
  { no: '42', id: '750002703', units: [shop('tailor', 'CORDONNERIE', BROWN, 1.2), porte, shop('grocer', 'THES ET CAFES', GREEN)], sure: I, why },
  { no: '44', id: '750123457', units: [shop('ironmonger', 'COUTELLERIE', BLACK), door, shop('hatter', 'CHAPELLERIE', BLACK, 1.3)], sure: I, why },
  { no: '46', id: '750095959', units: [shop('chemist', 'PHARMACIE', GREEN), door, shop('laundry', 'BLANC', BLUE)], sure: I, why },
  { no: '48', id: '750050543', units: [cafe('CAFE DE LA MAIRIE', OX)], sure: I, why: 'corner by the Rue du Bourg-Tibourg, across from the town hall of the 4th arrondissement' },
  { no: '50', id: '750034139', units: [cafe('CAFE DES OMNIBUS', BROWN), door, shop('tobacco', 'TABAC', OX)], sure: I, why: 'the office of the omnibuses R and T and of the tram Louvre - Charenton was in the Rue du Bourg-Tibourg beside it (Baedeker 1896); the name of the cafe is ours' },
  { no: '52', id: '750068586', units: [shop('grocer', 'COMESTIBLES', GREEN, 1.7), porte, tall('draper', 'SOIERIES', BLACK, 1.5), shop('tailor', 'CHAUSSURES', BROWN)], sure: I, why },
  { no: '54', id: '750108021', units: [tall('furniture', 'AMEUBLEMENTS', BROWN, 1.5), porte, tall('furniture', 'MEUBLES ET LITERIE', BROWN, 1.5)], sure: I, why: 'house of about 1890' },
  { no: '56', id: '750108500', units: [shop('draper', 'TOILES ET COUTILS', BLUE, 1.5), porte, shop('ironmonger', 'LAMPES ET PETROLE', BLACK), shop('watch', 'HORLOGERIE', BLACK)], sure: I, why },
  { no: '58', id: '750113374', units: [cafe('BRASSERIE', OX), door, cafe('BIERE ET BILLARDS', OX)], sure: I, why: 'corner of the Rue des Archives' },
  /* the Bazar, seven of its houses on the Rue de Rivoli, all under one name */
  { no: '60', id: '7501193751', units: [tall('ironmonger', 'QUINCAILLERIE', GREEN, 1.7), tall('ironmonger', 'OUTILLAGE', GREEN, 1.7), tall('ironmonger', 'SERRURERIE', GREEN, 1.7)], signs: [{ at: 'wall', text: 'QUINCAILLERIE  OUTILLAGE' }], sure: 'W', why: 'bought-up houses of the Bazar; how they were divided and which counter was where is ours' },
  { no: 'Bazar, second', id: '7501193752', units: [tall('grocer', 'ARTICLES DE MENAGE', GREEN, 1.7), tall('ironmonger', 'BATTERIE DE CUISINE', GREEN, 1.7), door], signs: [{ at: 'wall', text: 'ENTREE LIBRE' }], sure: 'W', why: 'as above' },
  { no: 'Bazar, third', id: '7501193753', units: [tall('ironmonger', 'PORCELAINES', GREEN, 1.7), tall('ironmonger', 'ECLAIRAGE', GREEN, 1.7), tall('ironmonger', 'CHAUFFAGE', GREEN, 1.7)], signs: [{ at: 'wall', text: 'GRAND BAZAR' }], sure: 'W', why: 'as above' },
  { no: 'Bazar, fourth', id: '7501193754', units: [arcade, { ...arcade }, { ...arcade }], signs: [{ at: 'wall', text: 'GRAND BAZAR DE LA RUE DE RIVOLI' }], sure: 'W', why: 'as above; that the main door was here is ours' },
  { no: 'Bazar, fifth', id: '7501193755', units: [tall('books', 'JOUETS ET JEUX', GREEN, 1.7), tall('tailor', 'ARTICLES DE VOYAGE', GREEN, 1.7), tall('hatter', 'BIMBELOTERIE', GREEN, 1.7)], signs: [{ at: 'wall', text: 'GRAND BAZAR' }], sure: 'W', why: 'as above' },
  { no: 'Bazar, sixth', id: '7501193756', units: [door, tall('draper', 'MERCERIE', GREEN, 1.7), tall('draper', 'BONNETERIE', GREEN, 1.7)], signs: [{ at: 'wall', text: 'PRIX FIXE' }], sure: 'W', why: 'as above' },
  { no: 'Bazar, seventh', id: '7501193757', units: [tall('furniture', 'AMEUBLEMENT', GREEN, 1.7), tall('furniture', 'LITS ET SOMMIERS', GREEN, 1.7), tall('furniture', 'VANNERIE', GREEN, 1.7)], signs: [{ at: 'wall', text: 'AMEUBLEMENT  LITERIE' }], sure: 'W', why: 'as above; corner of the Rue du Temple' },
  { no: '64', id: '750009431', units: [shop('wine', 'VINS ET LIQUEURS', OX, 1.4), door, shop('bakery', 'BOULANGERIE', OCHRE, 1.5), shop('tailor', 'CHAUSSURES', BROWN)], sure: I, why },
  { no: '66', id: '750119295', units: [tall('tailor', 'CONFECTIONS POUR DAMES', BLACK, 1.6), shop('hatter', 'FLEURS ET PLUMES', BLUE, 1.3), porte, shop('watch', 'BIJOUTERIE', BLACK), shop('books', 'CARTES ET PLANS', GREEN)], sure: I, why },
  { no: '68', id: '750068570', units: [{ ...cafe('GRAND CAFE', BROWN), /* a room to walk into (game/rooms) */ open: true, hours: [8, 24], room: true, doorAt: .5, doorW: 1.05, gilt: true }, door], sure: I, why: 'corner of the Rue du Renard, facing the square' },
  { no: '70', id: '750055301', units: [shop('furniture', 'MEUBLES', BROWN, 1.4), porte, shop('grocer', 'EPICERIE', GREEN, 1.5), shop('wine', 'VINS', OX)], sure: I, why },
  { no: '72', id: '750086067', units: [shop('tailor', 'TAILLEUR', BLACK), door, shop('chemist', 'PHARMACIE', GREEN)], sure: I, why },
];
/** odd numbers, the south side, going west */
export const SOUTH: Front[] = [
  { no: '1', id: '750071034', units: [cafe('GRAND CAFE', BROWN), shop('tobacco', 'TABAC', OX), porte, shop('tailor', 'CHEMISERIE', BLACK, 1.4), shop('draper', 'LAINES ET COTONS', BLUE, 1.4), shop('watch', 'HORLOGERIE', BLACK)], sure: I, why: 'the narrow end of the block between the Rue de Rivoli and the Rue François-Miron' },
  { no: '3', id: '750100415', units: [shop('bakery', 'BOULANGERIE', OCHRE, 1.5), door, shop('grocer', 'BEURRE ET OEUFS', PALE, 1.4)], sure: I, why },
  { no: '5', id: '750085859', units: [shop('ironmonger', 'POELES ET FOURNEAUX', BLACK), door, shop('draper', 'BLANC', BLUE, 1.4)], sure: I, why },
  { no: '7', id: '750112350', units: [tall('tailor', 'HABILLEMENTS', BLACK, 1.6), porte, shop('hatter', 'CASQUETTES', BROWN)], sure: I, why: 'house of 1857' },
  { no: '11', id: '750041269', units: [shop('wine', 'VINS', OX), door, shop('butcher', 'BOUCHERIE', OX, 1.2)], sure: I, why },
  { no: '13', id: '750059368', units: [shop('furniture', 'EBENISTERIE', BROWN, 1.4), porte, shop('books', 'PAPIERS PEINTS', GREEN), cafe('VINS ET CAFE', OX)], sure: I, why: 'corner of the Rue Tiron' },
  { no: '15', id: '750066096', units: [cafe('CAFE', OX), door, shop('chemist', 'DROGUERIE', GREEN)], sure: I, why },
  { no: '17', id: '750042992', units: [shop('draper', 'TISSUS', BLACK, 1.5), porte, shop('tailor', 'CHAUSSURES', BROWN)], sure: I, why },
  { no: '19', id: '750111314', units: [shop('grocer', 'EPICERIE', GREEN, 1.4), door], sure: I, why },
  { no: '21', id: '750008066', units: [door, shop('laundry', 'TEINTURERIE', BLUE), shop('watch', 'OPTICIEN', BLACK)], sure: I, why },
  { no: '25', id: '750048646', units: [shop('bakery', 'PATISSERIE', OCHRE, 1.5), shop('tailor', 'GANTERIE', BLACK), porte, shop('books', 'LIBRAIRIE', GREEN), cafe('CAFE DU PONT', BROWN)], sure: I, why: 'corner of the Rue du Pont-Louis-Philippe' },
];
/** the two office buildings west of the square, either side of the Avenue Victoria */ const office: Unit[] = [win, win, win, porte, win, win, win];
export const SQUARE: Front[] = [
  { no: 'offices, north', id: '750000849', units: office, sure: I, why: 'the building stands today; that it held offices of the city in 1896 is inferred' },
  { no: 'corner of the Rue de Rivoli', id: '750002252', units: [cafe('CAFE RESTAURANT', BROWN)], sure: I, why: 'house of about 1890' },
  { no: 'offices, south', id: '7500256171', units: office, sure: I, why: 'gone; drawn as the twin of the northern one' },
];
/** the other street of a corner house */
export const SIDE: Record<string, string> = { 750050543: 'RUE DU BOURG TIBOURG', 750034139: 'RUE DU BOURG TIBOURG', 750113374: 'RUE DES ARCHIVES', 7501193751: 'RUE DES ARCHIVES', 7501193757: 'RUE DU TEMPLE', 750068570: 'RUE DU RENARD', 750055301: 'RUE DU RENARD', 750053763: 'RUE VIEILLE DU TEMPLE', 750105412: 'RUE VIEILLE DU TEMPLE', 750059368: 'RUE TIRON', 750066096: 'RUE TIRON', 750048646: 'RUE DU PONT LOUIS PHILIPPE', 750002252: 'PLACE DE L HOTEL DE VILLE' };
const flat: StoreyTweak = { shutters: 'none', balcony: 'none' }, round: Unit = { kind: 'window', round: true, bars: true }, gate: Unit = { kind: 'porte', round: true, yard: false }, bar: Unit = { kind: 'window', bars: true }, many = (u: Unit, n: number) => Array.from({ length: n }, () => ({ ...u }));
const bureau = (L: number): Partial<Edge> => { const n = Math.max(1, Math.round(L / 3.9)), m = (n - 1) / 2; return { units: Array.from({ length: n }, (_, i) => n > 9 && Math.abs(i - m) < 1.2 ? { ...gate, w: 2.6 } : { kind: 'window' as const, round: true }), bays: n }; };
/** public buildings: every side the same, whichever street it is on */
export const EVERY: Record<string, (L: number, at: number[]) => Partial<Edge>> = {
  750032309: L => { const n = Math.round(L / 6); return L < 12 ? { units: [{ kind: 'blank' }] } : L < 24 ? { units: many({ ...gate, w: L / 3 - .3 }, 3), bays: 3 } : { units: many({ ...round, w: L / n - .12 }, n), bays: n }; },
  7500935181: (L, at) => { const n = Math.max(1, Math.round(L / 3.2)); return L > 35 && at[0] < -975 ? { units: [...many(bar, 5), { kind: 'blank', w: 15 }, ...many(bar, 5)], clear: [L / 2 - 7.6, L / 2 + 7.6], bays: n, plate: 'PLACE BAUDOYER' } : { units: many(bar, n), bays: n }; },
  /* the offices: a round-headed window under each bay, three gates in the middle of a long side */ 750000849: L => bureau(L), 7500256171: L => bureau(L),
  7500351781: L => ({ units: many(win, Math.round(L / 4.4)), bays: Math.round(L / 4.4) }),
};
const STONE = { type: 'haussmann' as const, wall: 'limestoneAshlar' as const }, /* tall rooms on the first floor with balconies and gables, flat columns through two storeys, deep reveals, slate with arched dormers */ annex = { ...STONE, tint: [.68, .65, .57] as RGB, soot: .8, life: .15, height: 20.7, groundH: 5.6, floors: 4, rail: 0, dormer: 'arched' as const, roofMat: 'slate' as const, roof: 'mansard' as const, chimneys: 7, storeys: [{ shutters: 'none' as const, balcony: 'single' as const, wh: 3.1, w: 1.4, depth: .45, hood: 'pediment' as const, surround: 'moulded' as const, course: 'band' as const, pilasters: true }, { ...flat, wh: 2.4, w: 1.35, depth: .42, hood: 'shelf' as const, surround: 'moulded' as const, pilasters: true }, { ...flat, wh: 1.9, w: 1.3, depth: .4, surround: 'band' as const, course: 'main' as const }, { ...flat, wh: 1.5, w: 1.2, depth: .34, surround: 'band' as const, attic: true }] };
export const LOOK: Record<string, any> = {
  750032309: { ...STONE, great: 'caserne', tint: [.47, .455, .41], soot: 1.1, life: 0, height: 18.6, groundH: 6.6, floors: 2, rail: 0, dormer: 'arched', storeys: [{ ...flat, h: 6, wh: 3.3, w: 1.5, head: 'flat', hood: 'shelf', surround: 'moulded', course: 'none', pilasters: true }, { ...flat, h: 5, wh: 2.2, w: 1.45, head: 'flat', hood: 'none', surround: 'band', course: 'main', pilasters: true }] },
  7500935181: { ...STONE, great: 'mairie', tint: [.62, .6, .54], soot: .85, life: 0, height: 17.6, groundH: 3.9, floors: 3, rail: 0, dormer: 'arched', storeys: [{ ...flat, h: 3.2, wh: 1.75, w: 1.15, head: 'flat', hood: 'none', surround: 'band', course: 'none' }, { ...flat, h: 5.4, wh: 3, w: 1.3, head: 'flat', hood: 'none', surround: 'moulded', course: 'none', pilasters: true }, { ...flat, h: 4.2, wh: 1.7, w: 1.2, head: 'flat', hood: 'none', surround: 'band', course: 'main', pilasters: true }] },
  750000849: annex, 7500256171: annex, 7500351781: { ...STONE, tint: [.66, .64, .58], soot: .8, life: 0, groundH: 5.4, floors: 2, rail: 0, storeys: [{ ...flat, wh: 3.4 }, { ...flat, wh: 2.4, course: 'main' }] },
  /* the Bazar's houses keep the faces they had: no two alike */
  7501193751: { type: 'haussmann', tint: [.66, .63, .56], soot: .95, gilt: true, life: .2 }, 7501193752: { type: 'restoration', wall: 'plaster', tint: [.76, .73, .65], soot: .9, gilt: true, life: .3 }, 7501193753: { type: 'old', wall: 'plaster', tint: [.62, .59, .52], soot: 1, gilt: true, life: .3 }, 7501193754: { type: 'haussmann', tint: [.72, .69, .61], soot: .85, gilt: true, life: 0, groundH: 5.6 }, 7501193755: { type: 'restoration', wall: 'plaster', tint: [.82, .79, .71], soot: .75, gilt: true, life: .3 }, 7501193756: { type: 'old', wall: 'plaster', tint: [.7, .67, .59], soot: .95, gilt: true, life: .3 }, 7501193757: { type: 'haussmann', tint: [.6, .575, .51], soot: 1, gilt: true, life: .2 },
};
/* the other houses: dressed stone, one line of eaves; soot differs from house to house */
for (const f of [...NORTH, ...SOUTH]) if (!LOOK[f.id]) { const k = Math.sin(+f.id.slice(-5) * 7.31) * .5 + .5; LOOK[f.id] = { type: 'haussmann', tint: [.56 + k * .2, .54 + k * .19, .48 + k * .17], soot: 1.05 - k * .3, life: .5 + k * .8 }; }
/** the back streets of the Bazar */ const back = (id: string, units: Unit[]): Front => ({ no: 'behind the Bazar', id, units, sure: I, why });
export const TEMPLE: Front[] = [back('75011937511', [door, shop('laundry', 'LIVRAISONS', GREEN)]), back('75011937512', [porte, shop('ironmonger', 'GRAND BAZAR', GREEN)]), back('75011937513', [shop('wine', 'VINS', OX), door])], ARCHIVES: Front[] = [back('75011937521', [shop('grocer', 'FRUITERIE', GREEN, 1), door]), back('75011937522', [shop('ironmonger', 'GRAND BAZAR', GREEN), porte])];
