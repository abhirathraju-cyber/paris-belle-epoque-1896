/** What a quality level (render/stage.ts) may save around the rider. These are the figures of High; the lighter levels write their own over them before anything is built. */
export const detail = {
  /** people with their closest look: shown within so many metres, made ready from so many metres, until so many, at most so many at once */ near: { show: 10, get: 24, lose: 36, most: 26 },
  /** metres to which houses are built in full, and with their plainer ornament */ houses: [30, 105],
  /** pixels along a side, as a share of High's: with fewer, scattered things take their plainer forms sooner */ size: 1,
  /** metres to which the sun's shadows reach */ sun: 240,
};
