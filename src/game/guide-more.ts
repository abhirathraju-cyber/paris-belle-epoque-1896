/** The guidebook's pages for the bigger map. Loaded with the M3 switch only (src/world/areas.ts), so that none of it is in the public build. */
import type { Entry } from './guide.ts';
const more: Entry[] = [
  { head: 'The river', name: 'Quai des Célestins, way down to the water', at: [-664, 86] },
  { head: 'The river', name: 'Booksellers on the parapet', at: [-997, -98] },
  { head: 'The river', name: 'Pont Marie', at: [-839, -11] },
  { head: 'The river', name: 'Arsenal basin, below the Bastille', at: [-44, 86] },
  { head: 'Churches', name: 'Saint-Paul–Saint-Louis', at: [-551, -194], hours: [7, 20], room: 'paul' },
  { head: 'Churches', name: 'Sainte-Élisabeth', at: [-603, -1435.5], hours: [7, 20], room: 'elisabeth' },
  { head: 'Churches', name: 'Saint-Gervais', at: [-1093, -293], hours: [6, 20], room: 'gervais' },
  { head: 'Shops and houses', name: 'Market of the Blancs-Manteaux', at: [-782, -571], hours: [6, 19], room: 'market' },
  { head: 'Shops and houses', name: 'Market of the Enfants-Rouges', at: [-511, -1107], hours: [6, 19] },
  { head: 'Shops and houses', name: 'Court of the Hôtel de Saint-Aignan', at: [-982, -873], hours: [7, 19], room: 'court' },
  { head: 'Shops and houses', name: 'Wine bar, Rue des Rosiers', at: [-734, -471.5], hours: [5.5, 23.5], room: 'winebar' },
  { head: 'Shops and houses', name: 'Wine and coal, Rue des Rosiers', at: [-684.5, -435.5], hours: [5.5, 21.5], room: 'bougnat' },
  { head: 'Shops and houses', name: 'Wash-house, Rue des Rosiers', at: [-661, -416], hours: [5, 19.5], room: 'lavoir' },
  { head: 'Shops and houses', name: 'Eating house, Rue Vieille-du-Temple', at: [-903.6, -375.3], hours: [5.5, 21], room: 'cremerie' },
  { head: 'Shops and houses', name: 'Grand Café, Rue de Rivoli', at: [-1271.8, -495.5], hours: [8, 24], room: 'grandcafe' },
  { head: 'Shops and houses', name: 'Barber, Rue des Rosiers', at: [-817.5, -530], hours: [7.5, 20.6], room: 'barber' },
  { head: 'Shops and houses', name: 'Second-hand dealer, Rue des Rosiers', at: [-742, -476.5], hours: [7.4, 19.6], room: 'dealer' },
  { head: 'Shops and houses', name: 'Toy maker, Rue Pastourelle', at: [-615.5, -1003.6], hours: [7, 21], room: 'toys' },
  { head: 'Shops and houses', name: 'Old clothes, Carreau du Temple', at: [-551, -1292.5], hours: [7.6, 18.2], room: 'carreau' }];
/** the water, some 16 m off the quay, for the river's name on the map: many places, as the name goes where there is room */ export const SEINE: [number, number][] = [[-634, 172], [-650, 140], [-675, 124], [-720, 98], [-760, 75], [-800, 52], [-845, 22], [-900, -8], [-960, -42], [-1010, -72], [-1080, -112], [-1160, -162], [-1260, -230]];
/** French names for them */ export const FR: Record<string, string> = { 'Eating house, Rue Vieille-du-Temple': 'Crèmerie, rue Vieille-du-Temple', 'Grand Café, Rue de Rivoli': 'Grand Café, rue de Rivoli', 'Wash-house, Rue des Rosiers': 'Lavoir, rue des Rosiers', 'Wine and coal, Rue des Rosiers': 'Vins et charbons, rue des Rosiers', 'The river': 'La Seine', 'Quai des Célestins, way down to the water': 'Quai des Célestins, descente vers l’eau', 'Booksellers on the parapet': 'Bouquinistes sur le parapet', 'Arsenal basin, below the Bastille': 'Bassin de l’Arsenal, sous la Bastille', 'Market of the Blancs-Manteaux': 'Marché des Blancs-Manteaux', 'Market of the Enfants-Rouges': 'Marché des Enfants-Rouges', 'Wine bar, Rue des Rosiers': 'Débit de vin, rue des Rosiers', 'Barber, Rue des Rosiers': 'Barbier, rue des Rosiers', 'Second-hand dealer, Rue des Rosiers': 'Brocanteur, rue des Rosiers', 'Court of the Hôtel de Saint-Aignan': 'Cour de l’hôtel de Saint-Aignan', 'Toy maker, Rue Pastourelle': 'Fabricant de jouets, rue Pastourelle', 'Old clothes, Carreau du Temple': 'Fripes, Carreau du Temple', 'Ask the way to the river': 'Demander le chemin de la Seine' };
export default more;
