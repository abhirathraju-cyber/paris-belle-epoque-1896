/** Is this the game (true), or a fixed view for photographs? The published page is always the game; while building, ask with ?play. */
const P = new URLSearchParams(location.search); export const PLAY = P.has('play') || import.meta.env.PROD && !P.has('view');
