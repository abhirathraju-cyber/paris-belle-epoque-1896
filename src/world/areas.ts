import { SMALL } from './small.ts';
/**
 * The one switch for everything of the bigger map (M3). On only on the dev server with ?m3 in the address; the public build has `DEV` false, so whatever hangs on M3 is cut out of it.
 * Every file that imports M3 code or data must spell the first half out itself, or the file lands in dist (tested with a build):
 *   const x = import.meta.env.VITE_M3 && M3 ? (await import('./areas/x.ts')).default : null
 * Never put M3 files in public/, which is copied whole into dist. 
 */
export const M3: boolean = !!import.meta.env.VITE_M3 && !SMALL;

/** The inside of the Temple du Marais: a switch of its own, since it stands on today's map (docs/TEMPLE.md). On the dev server with ?m3 or ?temple. In a build only with VITE_TEMPLE=1 set, after `tools/assets/temple/public.sh on` has put its files into public/. As with M3 the condition must be spelled out where the `import()` is: (import.meta.env.VITE_M3 || import.meta.env.VITE_TEMPLE) && TEMPLE */
export const TEMPLE: boolean = !!import.meta.env.VITE_TEMPLE || M3 || import.meta.env.VITE_M3 && typeof location !== 'undefined' && new URLSearchParams(location.search).has('temple');

/** Finds, the map from above and the rest of the play side (src/game/play.ts). They work on today's map, so they have a switch of their own: on the dev server with ?m3 or ?play=more; in a build only with VITE_PLAY=1 set. Spell the condition out where the `import()` is: (import.meta.env.VITE_M3 || import.meta.env.VITE_PLAY) && PLAY */
export const PLAY: boolean = !!import.meta.env.VITE_PLAY || M3 || import.meta.env.VITE_M3 && typeof location !== 'undefined' && new URLSearchParams(location.search).get('play') === 'more';

/**
 * The side streets inside the brief's boundary (docs/M3.md, seventh stretch): some 145 more ways on the bigger map. On the dev server with ?m3&streets; in a build of the whole map only with VITE_STREETS=1 as well. Off, the map is made from areas/rosiers.json and net.json as before; on, from areas/streets.json and streets-net.json.
 * Spell the condition out where the `import()` is, and with MODE, not with DEV, since tools/full.sh opens every DEV: (import.meta.env.VITE_STREETS || import.meta.env.MODE === 'development') && STREETS
 */
export const STREETS: boolean = M3 && (!!import.meta.env.VITE_STREETS || import.meta.env.MODE === 'development' && new URLSearchParams(location.search).has('streets'));
