/** What a stranger wants to know, as in the back of an old guidebook: which doors open, and when. The map (map.ts) lists it and writes it over the places. Hours are those the rooms themselves keep (src/game/rooms); tools/play/guide.test.ts compares them. */
import type { XZ } from '../world/loop.ts';
export type Head = 'The river' | 'Churches' | 'Shops and houses';
/** at: where one stands to go in; hours: none means at any time; room: the file in rooms/ that keeps the hours */
export interface Entry { head: Head; name: string; at: XZ; hours?: [number, number]; room?: string }
export const NEAR: Entry[] = [
  { head: 'Churches', name: 'Temple du Marais', at: [-214, -39], hours: [8, 21], room: 'temple-door' },
  { head: 'Shops and houses', name: 'Café Au Canon', at: [-71, -4] },
  { head: 'Shops and houses', name: 'Bakery', at: [-231.5, -64] },
  { head: 'Shops and houses', name: 'Tobacconist', at: [-291.5, -63] },
  { head: 'Shops and houses', name: 'Bicycle workshop', at: [-272, -80.5], hours: [7, 20], room: 'cycles' },
  { head: 'Shops and houses', name: 'Hatter and tailor', at: [-262.5, -76.5], hours: [8, 20], room: 'hatter' },
  { head: 'Shops and houses', name: 'Dairy', at: [-276.5, -57], hours: [6, 21], room: 'dairy' },
  { head: 'Shops and houses', name: 'Cabinet-maker', at: [-9.6, -164.0], hours: [6.5, 19.5], room: 'joiner' },
  { head: 'Shops and houses', name: 'Pharmacy', at: [-285, -85.5], hours: [7, 22], room: 'pharmacy' },
  { head: 'Shops and houses', name: 'Prints and books', at: [-279.5, -83.5], hours: [9, 19.5], room: 'prints' },
  { head: 'Shops and houses', name: 'Your room', at: [-273, -56.5] }];
export const HEADS: Head[] = ['The river', 'Churches', 'Shops and houses'];
/** to the half hour, as a card on a door says it */ export const clock = (h: number) => { const n = Math.round(h * 2) / 2; return Math.floor(n) + (n % 1 ? '.30' : ''); };
export const open = (e: Entry, t: number) => !e.hours || t >= e.hours[0] && t < e.hours[1];
/** what stands behind the name */ export const says = (e: Entry, t: number) => !e.hours ? '' : open(e, t) ? `${clock(e.hours[0])} to ${clock(e.hours[1])}` : `shut, opens at ${clock(e.hours[0])}`;
