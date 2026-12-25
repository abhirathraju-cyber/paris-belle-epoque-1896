/**
 * Whole map or small map, in the public build of the whole map only (tools/full.sh, which sets VITE_M3=1): the small one for computers with less than 8 GB by the browser's own word,
 * for a week after a page has died of the whole one (src/render/rescue.ts), and for whoever asks for it on the title card (?map=small; ?map=full asks for the whole one).
 */
const KEY = 'paris-1896-map', here = typeof location !== 'undefined', asked = here ? new URLSearchParams(location.search).get('map') : null;
const until = (): number => { try { return +(localStorage.getItem(KEY) ?? 0) || 0; } catch { return 0; } };
if (asked === 'full') try { localStorage.removeItem(KEY); } catch { /* storage may be blocked */ }
export const SMALL: boolean = here && asked !== 'full' && (asked === 'small' || (navigator as any).deviceMemory < 8 || until() > Date.now());
/** the small map for a week; false if that cannot be remembered */
export const takeSmall = (): boolean => { try { localStorage.setItem(KEY, String(Date.now() + 7 * 864e5)); return true; } catch { return false; } };
