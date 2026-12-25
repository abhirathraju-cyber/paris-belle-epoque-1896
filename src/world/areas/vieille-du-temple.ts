/**
 * Rue Vieille-du-Temple in 1896, Rue de Rivoli to Rue des Francs-Bourgeois, front by front. Same shape as src/world/areas/rosiers.ts; loaded with the M3 switch only.
 *   A  the trade or gate is in a picture (reference/rue-vieille-du-temple, reference/rue-des-francs-bourgeois, reference/rue-des-rosiers)     W  written source     I  invented for the game
 * Units run from left to right as one stands in the street and looks at the house. House numbers: national address base, today's; matched by tools/m3/numbers.ts.
 * Written source for houses: French Wikipedia, "Rue Vieille-du-Temple" (read 23 Dec 2026); it gives almost no trades of the 1890s, so most shops are invented. Real people's names on the boards are left out.
 * Three corner houses stand in the lists of the Rue des Rosiers too (750085077, 750005194, 750044069): the units here are for this street's side only.
 */
import type { RGB, Trade, Unit } from '../../kit/types.ts'; import type { Front } from './rosiers.ts';
const OX: RGB = [.085, .018, .014], GREEN: RGB = [.018, .04, .028], BROWN: RGB = [.05, .03, .02], BLACK: RGB = [.028, .027, .026], BLUE: RGB = [.02, .03, .055], OCHRE: RGB = [.24, .15, .055], PALE: RGB = [.3, .3, .28];
const shop = (trade: Trade, name: string, paint: RGB, awning = 0): Unit => ({ kind: 'shop', trade, name, paint, awning }), cafe = (name: string, paint: RGB): Unit => ({ kind: 'cafe', trade: 'wine', name, paint }), door: Unit = { kind: 'door' }, porte: Unit = { kind: 'porte' }, arch: Unit = { ...porte, round: true, rustic: true }, win: Unit = { kind: 'window' }, blank: Unit = { kind: 'blank' };
/** odd numbers: the west side, from the Rue de Rivoli north */
export const WEST: Front[] = [
  { no: '9', id: '750053763', units: [cafe('CAFE', BROWN), shop('tobacco', 'TABAC', OX), door, shop('wine', 'VINS', OX)], sure: 'I', why: 'house of 1880 on the corner of the Rue de Rivoli' },
  { no: '11', id: '750098578', units: [shop('butcher', 'BOUCHERIE', OX), door], sure: 'I', why: '' },
  { no: '13', id: '750030494', units: [shop('grocer', 'FRUITERIE', GREEN, 1.2), door], sure: 'I', why: 'corner of the Rue du Roi-de-Sicile' },
  { no: '15', id: '750121377', units: [shop('grocer', 'EPICERIE', GREEN), porte, shop('laundry', 'BLANCHISSERIE', BLUE), shop('draper', 'MERCERIE', BLUE)], signs: [{ at: 'doorway', text: 'ATELIERS AU FOND DE LA COUR' }], sure: 'W', why: 'Hotel de Vibraye: the mansion is certain, its use in 1896 and the shops are not', look: 'long 17th-century front under tiles, tall carriage gate; kept plain and sooty' },
  { no: '17', id: '750103976', units: [shop('laundry', 'TEINTURERIE', BLUE), door, shop('tailor', 'CORDONNERIE', BROWN)], sure: 'I', why: 'a lithographer is given here "since 1896", but we could not confirm that the press was at this address then, so it is left out' },
  { no: '19', id: '750039977', units: [shop('bakery', 'BOULANGERIE', OCHRE), door, shop('grocer', 'CREMERIE', PALE)], sure: 'I', why: '' },
  { no: '21', id: '750068577', units: [shop('tailor', 'TAILLEUR', BLACK), porte, shop('ironmonger', 'QUINCAILLERIE', BLACK)], sure: 'I', why: '' },
  { no: '23', id: '750078955', units: [shop('tailor', 'COIFFEUR', BLUE)], signs: [{ at: 'hung', text: 'COIFFEUR' }], sure: 'I', why: 'very narrow front' },
  { no: '25', id: '750036178', units: [shop('furniture', 'MEUBLES', BROWN), porte, shop('hatter', 'CASQUETTES', BLUE)], sure: 'I', why: '' },
  { no: '27', id: '750118323', units: [shop('wine', 'VINS ET CHARBONS', OX), door, shop('grocer', 'FRUITERIE', GREEN, 1.2)], sure: 'I', why: '' },
  { no: '29', id: '750077733', units: [shop('furniture', 'EBENISTERIE', BROWN), porte, shop('draper', 'BONNETERIE', BLUE), shop('laundry', 'BLANCHISSERIE', BLUE)], sure: 'I', why: 'house of about 1650' },
  { no: '31', id: '750022294', units: [shop('chemist', 'PHARMACIE', GREEN), door, shop('grocer', 'EPICERIE', GREEN)], sure: 'I', why: 'corner of the Rue Sainte-Croix-de-la-Bretonnerie' },
  { no: '33-35', id: '750096697', units: [cafe('CAFE', BROWN), door, shop('grocer', 'FRUITERIE', GREEN, 1.2)], sure: 'I', why: 'corner of the Rue Sainte-Croix-de-la-Bretonnerie; one house on our map, two numbers' },
  { no: '37', id: '750042470', units: [shop('watch', 'HORLOGERIE', BROWN)], sure: 'I', why: 'narrow house of about 1610' },
  { no: '39', id: '750045454', units: [shop('tailor', 'CORDONNERIE', BROWN), door], sure: 'I', why: '' },
  { no: '41', id: '750056592', units: [shop('draper', 'TISSUS', BLACK, 1.2), door, shop('laundry', 'BLANCHISSERIE', BLUE)], sure: 'I', why: 'runs through to the Rue des Guillemites' },
  { no: 'between 41 and 43', id: '750110122', units: [shop('ironmonger', 'FERBLANTIER', BLACK), porte], sure: 'I', why: 'a one-storey front on our map' },
  { no: '43', id: '750058926', units: [arch], sure: 'A', why: 'mouth of the Passage des Singes, which leads to 6 Rue des Guillemites: pictured from inside in 1911. That it is at this very number is inferred', look: 'low round vault under the house, setts running through it, a handcart parked in the yard behind' },
  { no: '45', id: '750015529', units: [shop('draper', 'MERCERIE', BLUE), door, shop('hatter', 'CHAPELLERIE', BLACK)], sure: 'W', why: 'front of about 1730; the shops are invented' },
  { no: '47', id: '750117544', units: [win, win, door, arch, door, shop('grocer', 'CAFES', GREEN), win], signs: [{ at: 'board', text: 'CAFES GROS DETAIL' }, { at: 'glass', text: 'CAFES' }, { at: 'glass', text: 'VINS ET LIQUEURS' }, { at: 'doorway', text: 'PIQURES ET PLISSES A LA MACHINE' }], sure: 'A', why: 'Hotel Amelot de Bisseuil, called des Ambassadeurs de Hollande; Atget, two pictures without a date, about 1900: a coffee dealer to the right of the gate, workshops in the court', look: 'great gate: channelled stone, deep round arch with two seated Fames and a shield, carved oak doors with medallions and a Medusa head, 47 on a stone tablet; crowned gas lantern on a post at its right; a wing one floor high with mansard on each side' },
  { no: '49', id: '750086358', units: [shop('laundry', 'BLANCHISSERIE', BLUE), door], sure: 'I', why: '' },
  { no: '51', id: '750122173', units: [shop('wine', 'VINS', OX), door], sure: 'I', why: 'corner of the Rue des Blancs-Manteaux' },
  /* one modern block today; cut into old plots by tools/m3/stretch.ts */
  { no: '53', id: '7500060523', units: [shop('books', 'PAPETERIE', BROWN), door, shop('draper', 'TISSUS', BLUE, 1.2)], sure: 'I', why: 'corner of the Rue des Blancs-Manteaux; house and shops are ours' },
  { no: '55', id: '7500060527', units: [shop('laundry', 'BLANCHISSERIE', BLUE), door, shop('grocer', 'CREMERIE', GREEN, .9)], sure: 'I', why: 'house and shops are ours' },
  { no: '57', id: '7500060522', units: [shop('furniture', 'MEUBLES', BROWN), porte, shop('ironmonger', 'QUINCAILLERIE', BLACK)], sure: 'I', why: 'house and shops are ours' },
  { no: '61', id: '7500060521', units: [shop('tailor', 'CORDONNERIE', BROWN), door, shop('wine', 'VINS', BLACK)], sure: 'I', why: 'corner of the Rue des Francs-Bourgeois: a tall dark glazed front, seen from the side in a picture of about 1900; the trade is ours' },
];
/** even numbers: the east side, from the Rue de Rivoli north */
export const EAST: Front[] = [
  { no: '10', id: '750105412', units: [shop('tobacco', 'TABAC', OX), door, shop('hatter', 'CHAPELLERIE', BLACK)], sure: 'I', why: 'corner of the Rue de Rivoli; the house is ours' },
  { no: '12', id: '750122304', units: [/* a small eating house to walk into (game/rooms/cremerie.ts) */ { ...shop('grocer', 'CREMERIE', PALE), room: true, open: true, hours: [5.5, 21], doorW: 1.05, doorAt: .5, gilt: true }, door], sure: 'I', why: '' },
  { no: '14', id: '750033403', units: [shop('bakery', 'BOULANGERIE', OCHRE), porte, shop('butcher', 'CHARCUTERIE', OCHRE)], sure: 'I', why: 'corner of the Rue du Roi-de-Sicile' },
  { no: '16', id: '750107532', units: [cafe('CAFE', BROWN), porte, shop('draper', 'MERCERIE', BLUE), shop('grocer', 'FRUITERIE', GREEN, 1.2)], sure: 'I', why: 'corner of the Rue du Roi-de-Sicile' },
  { no: '18', id: '750029612', units: [shop('ironmonger', 'SERRURERIE', BLACK), door], sure: 'I', why: '' },
  { no: '20-22', id: '750041899', units: [shop('grocer', 'EPICERIE', GREEN), arch, shop('tailor', 'TAILLEUR', BLACK)], sure: 'W', why: 'the Impasse de l\'Hotel-d\'Argenson opens at no. 20; the shops are invented', look: 'dark way in with guard stones, a lantern over it' },
  { no: '24', id: '750014775', units: [shop('draper', 'TISSUS', BLACK, 1.2), porte, shop('chemist', 'PHARMACIE', GREEN), shop('draper', 'BONNETERIE', BLUE)], sure: 'I', why: '' },
  { no: '26', id: '750045129', units: [shop('tailor', 'COIFFEUR', BLUE), porte, shop('bakery', 'PATISSERIE', OCHRE)], sure: 'W', why: 'built after the Hotel d\'Effiat was pulled down in 1882 to open the Rue du Tresor; the shops are invented', look: 'cleaner and paler than its neighbours (our inference from the date)' },
  { no: '28', id: '750032594', units: [shop('watch', 'HORLOGERIE', BROWN), porte, shop('laundry', 'TEINTURERIE', BLUE)], sure: 'W', why: 'the other corner of the Rue du Tresor, same date; the shops are invented', look: 'as no. 26' },
  { no: '30', id: '750015681', units: [shop('grocer', 'BEURRE ET OEUFS', GREEN, 1), door, shop('wine', 'VINS', OX), shop('laundry', 'BLANCHISSERIE', BLUE)], sure: 'I', why: '' },
  { no: '32', id: '750121312', units: [shop('tailor', 'CORDONNERIE', BROWN), door, shop('hatter', 'CASQUETTES', BLUE)], sure: 'I', why: '' },
  { no: '34', id: '750056436', units: [shop('butcher', 'BOUCHERIE', OX), door], sure: 'I', why: '' },
  { no: 'between 34 and 36', id: '750044343', units: [shop('grocer', 'FRUITERIE', GREEN, 1.2)], sure: 'I', why: '' },
  { no: '36', id: '750085077', units: [cafe('CAFE', BROWN), door, shop('furniture', 'EBENISTERIE', BROWN), porte, shop('grocer', 'EPICERIE', GREEN)], sure: 'I', why: 'the same house is 31 Rue des Rosiers' },
  { no: '38', id: '750042480', units: [shop('wine', 'VINS', OX)], sure: 'I', why: '' },
  { no: '40', id: '750005194', units: [shop('grocer', 'FRUITERIE', GREEN, 1.2)], sure: 'A', why: 'corner of the Rue des Rosiers, dark wooden fronts and baskets in Atget\'s picture of 1910; the trade is ours' },
  { no: '42', id: '750044069', units: [shop('tailor', 'COIFFEUR', BLUE), door, shop('wine', 'VINS', OX)], signs: [{ at: 'hung', text: 'COIFFEUR' }], sure: 'A', why: 'the barber on the corner of the Rue des Rosiers, 1910; the wine shop is invented' },
  { no: '44', id: '750062000', units: [shop('draper', 'MERCERIE', BLUE), porte, shop('tailor', 'TAILLEUR', BLACK), shop('furniture', 'MEUBLES', BROWN)], sure: 'W', why: 'house built in 1732; the shops are invented' },
  { no: '46', id: '750053373', units: [shop('grocer', 'BEURRE ET OEUFS', GREEN, 1), door, shop('wine', 'VINS ET CHARBONS', OX)], sure: 'A', why: 'corner of the Rue du Marche-des-Blancs-Manteaux: one edge of its dark shop front, with a big R on it, is seen beside no. 47; the trade is ours' },
  { no: '48', id: '750123180', units: [win, win, win, win, arch, arch, arch, win, win, win, win, blank, blank], signs: [{ at: 'wall', text: 'MARCHE DES BLANCS MANTEAUX' }], sure: 'W', why: 'market of the Blancs-Manteaux: hall of 1813 to 1819 (sources differ)', look: 'one tall storey of cut stone with round-headed openings and iron gates; baskets, carts and buyers in the morning' },
  { no: '54', id: '750036252', units: [shop('grocer', 'EPICERIES ET VINS', GREEN), door, shop('wine', 'VINS', OX)], signs: [{ at: 'board', text: 'EPICERIES ET VINS' }, { at: 'glass', text: 'MAISON FONDEE EN 1672' }], sure: 'A', why: 'the turret house (Hotel Herouet), corner of 44 Rue des Francs-Bourgeois: a grocer and wine merchant in a drawing of 1887; about 1900 the same front still sells wine at 50 centimes and has goods in the window. The last figure of the founding year is hard to read', look: 'late Gothic stone corner turret from the first floor up, eight-sided, blind tracery, slate spire; mullioned windows; two gabled stone dormers; steep roof with a bare gable to the side; shop front black, gas lantern on a bracket' },
  { no: '50', id: '7501239513', units: [shop('books', 'PAPETERIE', BROWN), door, shop('ironmonger', 'QUINCAILLERIE', BLACK)], sure: 'I', why: 'the old Hotel de Noirat stood on these three plots until 1939; plots, fronts and shops are ours' },
  { no: '52', id: '7501239512', units: [shop('laundry', 'TEINTURERIE', BLUE), arch, shop('furniture', 'MEUBLES', BROWN)], sure: 'W', why: 'gate of the Hotel de Noirat, pulled down in 1939; the shops are ours' },
  { no: '52 bis', id: '7501239511', units: [shop('wine', 'VINS ET LIQUEURS', OX), door], sure: 'I', why: 'corner of the Rue des Francs-Bourgeois; ours' },
];
/** the other street of a corner house */
export const SIDE: Record<string, string> = { '750105412': 'RUE DE RIVOLI', '750053763': 'RUE DE RIVOLI', '750098578': 'RUE DE RIVOLI', '750033403': 'RUE DU ROI DE SICILE', '750107532': 'RUE DU ROI DE SICILE', '750030494': 'RUE DU ROI DE SICILE', '750121377': 'RUE DU ROI DE SICILE', '750029612': 'RUE DU ROI DE SICILE', '750014775': 'RUE DU TRESOR', '750045129': 'RUE DU TRESOR', '750032594': 'RUE DU TRESOR', '750022294': 'RUE STE CROIX DE LA BRETONNERIE', '750096697': 'RUE STE CROIX DE LA BRETONNERIE', '750085077': 'RUE DES ROSIERS', '750005194': 'RUE DES ROSIERS', '750044069': 'RUE DES ROSIERS', '750056592': 'RUE DES GUILLEMITES', '750053373': 'RUE DU MARCHE DES BLANCS MANTEAUX', '750122173': 'RUE DES BLANCS MANTEAUX', '7500060521': 'RUE DES FRANCS BOURGEOIS', '7500060523': 'RUE DES BLANCS MANTEAUX', '7501239511': 'RUE DES FRANCS BOURGEOIS', '750036252': 'RUE DES FRANCS BOURGEOIS' };
