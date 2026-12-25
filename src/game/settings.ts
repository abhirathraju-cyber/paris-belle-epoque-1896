/** What the player has set: language, sound, reading, motion, keys. Kept in this browser as paris-1896-settings (index.html reads its language and motion before anything else is there). Subtitles, picture and the one sound level are older and stay in the game's own save. */
import { keep } from './keep.ts';
export type Size = 0 | 1 | 2 | 3; export type Press = 'hold' | 'press';
export const FIRST = {
  lang: 'auto' as 'auto' | 'en' | 'fr',
  /** share of each group of sounds, 0 to 1 */ mix: { voices: 1, music: 1, street: 1, own: 1 },
  /** subtitles and other text: 0 to 3 */ cap: 0 as Size, capBack: 'none' as 'none' | 'shade' | 'black', text: 0 as Size, contrast: false, /** sounds written on the screen */ cues: false,
  calm: 'auto' as 'auto' | 'on' | 'off', sway: 1, /** degrees more or less than the camera's own */ fov: 0,
  help: false, pedal: 'hold' as Press, fast: 'hold' as Press, use: 'hold' as Press, look: 1, flip: false, left: false, shake: true, /** the small round map, and does north stay up on it? */ mini: true, north: false,
  /** the key an action has instead of its own: { KeyB: 'KeyN' } */ keys: {} as Record<string, string>,
};
export type Settings = typeof FIRST;
const copy = (): Settings => structuredClone(FIRST);
/** only what has the right shape is believed */ function sound(v: any): Settings { const o: any = copy(); if (v && typeof v === 'object') for (const k in o) { const a = o[k], b = v[k]; if (typeof b !== typeof a || b === null || Array.isArray(b)) continue; if (typeof a === 'object') { for (const q in b) if (k === 'keys' ? typeof b[q] === 'string' : typeof b[q] === 'number' && Number.isFinite(b[q]) && q in a) o[k][q] = b[q]; } else if (typeof a !== 'number' || Number.isFinite(b)) o[k] = b; }
  o.cap = Math.max(0, Math.min(3, Math.round(o.cap))); o.text = Math.max(0, Math.min(3, Math.round(o.text))); o.fov = Math.max(-10, Math.min(20, o.fov)); o.sway = Math.max(0, Math.min(1, o.sway)); o.look = Math.max(.3, Math.min(3, o.look)); return o; }
const kept = keep<any>('settings', null); export const settings: Settings = sound(kept.value);
const ears = new Set<() => void>(); /** called after every change */ export const changed = (f: () => void) => { ears.add(f); f(); };
const tell = () => { if (typeof window !== 'undefined') (window as any).__calm = settings.calm; for (const f of ears) f(); };
export function set<K extends keyof Settings>(k: K, v: Settings[K]) { settings[k] = v; kept.value = settings; kept.save(); tell(); }
export function reset() { Object.assign(settings, copy()); kept.value = settings; kept.save(); tell(); }
/** no flights, no swaying: asked for here, or by the computer (index.html answers matchMedia with the setting, so the older parts obey too) */ export const calm = () => settings.calm === 'on' || settings.calm === 'auto' && matchMedia('(prefers-reduced-motion:reduce)').matches;
/** how much the camera rolls, shakes and rushes */ export const sway = () => calm() ? 0 : settings.sway;
