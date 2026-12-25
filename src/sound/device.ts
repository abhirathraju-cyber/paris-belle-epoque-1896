/**
 * The browser's sound device. Opening it halts the page for 0.2 s, on a busy computer for seconds, so main.ts does it first of all, while the first files are on their way.
 * It is silent, and most browsers keep it asleep, until the first key or click (sound/index.ts).
 */
let c: AudioContext | null = null;
export const device = () => (c ??= new AudioContext({ latencyHint: 'interactive' }));
