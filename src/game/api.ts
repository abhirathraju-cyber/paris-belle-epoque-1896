/** What every part of the game shares. Read our working notes first. Metres, seconds, radians; +x east, -z north; a figure with turn 0 looks to -z. Hours in Paris Mean Time. */
import type { Object3D } from 'three/webgpu';
export type Mode = 'ride' | 'foot' | 'sit' | 'none';
export interface Player { mode: Mode; x: number; y: number; z: number; /** heading */ turn: number; /** metres a second */ v: number; /** the figure drawn */ body: Object3D | null; /** the parked or ridden bicycle */ bike: { x: number; z: number; turn: number; ridden: boolean; lamp: boolean }; /** name of the room the player is in */ room: string | null;
  /** 0 sober to 1; set by drinks, fades */ tipsy: number }
/** Something the one key E does here. Nearest live spot wins. */
export interface Spot { x: number; z: number; /** reach, metres */ r: number; /** height above ground if not 0; spots more than 1.5 m above or below are ignored */ y?: number; label: () => string | null; act: () => void; /** higher first when several are in reach */ rank?: number; /** modes it works in; default foot */ modes?: Mode[] }
/** circle or wall the player and walkers cannot pass; `on` lets doors open */
export type Solid = { x: number; z: number; r: number; on?: () => boolean } | { a: [number, number]; b: [number, number]; on?: () => boolean };
export interface Line { fr: string; en: string; /** where it comes from; none = the player */ at?: Object3D | { x: number; y?: number; z: number }; who?: string; secs?: number; voice?: string; /** said to the player about what he is doing: shown at once, before what passers-by say */ first?: boolean }
export interface Choice { label: string; /** small second text, such as a price */ note?: string; act: () => void; off?: boolean }
export type Events = {
  /** every game minute */ minute: { t: number }; mode: { from: Mode; to: Mode }; bell: { x: number; z: number }; bump: { x: number; z: number; v: number; what: 'wall' | 'person' | 'vehicle' | 'kerb' }; fall: { x: number; z: number }; hop: {}; skid: { x: number; z: number };
  lamp: { x: number; z: number; on: boolean }; door: { name: string; open: boolean; x: number; z: number }; coin: { n: number; x: number; z: number }; buy: { item: string; price: number }; drink: { item: string }; match: {}; hat: {}; quality: { name: string }; scene: { name: string; stage: 'begin' | 'end' };
  /** any noise the sound part should make; names in our working notes */ noise: { name: string; x: number; y?: number; z: number; gain?: number } };
export interface Sound { /** one-shot at a place */ play(name: string, at?: { x: number; y?: number; z: number }, gain?: number): void; /** a loop fixed to an object or place; returns its stop */ loop(name: string, at: Object3D | { x: number; y?: number; z: number }, gain?: number): (gain?: number) => void }
/** Each part is a function: it gets the game, builds itself, and returns what it wants called. */
export interface Part { name: string; /** every frame, real seconds, already capped at .1 */ update?(dt: number): void; /** once when the hour is jumped by the menu */ jump?(t: number): void }
export interface Game {
  S: any; player: Player; /** hour, 0 to 24 */ readonly t: number; /** game hours per real second; 48 minutes a day is 1/120 */ rate: number; /** multiplies the rate while sitting or asleep */ haste: number; setHour(t: number): void; readonly wet: number;
  /** ground height, pavements included */ y(x: number, z: number): number;
  spot(s: Spot): () => void; solid(s: Solid | Solid[]): () => void; /** push a circle out of solids: returns the corrected place and whether it touched */ clear(x: number, z: number, r: number, skip?: Solid): { x: number; z: number; hit: Solid | null };
  /** subtitle, and voice if there is one */ say(l: Line): void; /** a small menu; closes on a choice or Escape */ choose(title: string, list: Choice[], onClose?: () => void): void; /** short hint that fades */ hint(text: string): void;
  /** centimes; pay() takes them if there are enough */ purse: number; pay(n: number): boolean; bag: Map<string, number>; give(item: string, n?: number): void;
  on<K extends keyof Events>(k: K, f: (e: Events[K]) => void): () => void; emit<K extends keyof Events>(k: K, e: Events[K]): void;
  part(p: Part): void; /** by name, for the few that talk directly */ parts: Record<string, any>; sound: Sound;
  /** while set, places the camera itself (sitting, indoors, photo) and gets mouse look in radians; return false to let the usual camera work */ view: ((dt: number, look: { yaw: number; pitch: number }) => void) | null; look: { yaw: number; pitch: number };
  /** keys: is it down; `tap` true once per press */ key(k: string): boolean; tap(k: string): boolean; readonly paused: boolean; /** a card or a page is open: clocks that run against the player wait */ readonly asking: boolean;
}
