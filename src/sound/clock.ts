/** Bells and cries by the hour. What is known and what is inferred: docs/SOURCES.md, "Sound". Hours in Paris Mean Time; one game hour is two real minutes, so there are no quarters. */
export interface Church { name: string; x: number; z: number; /** hours early or late */ off: number; rate: number; /** seconds between strokes */ gap: number; bell: 'bell_hour' | 'bell_far'; level: number }
export const CHURCHES: Church[] = [
  { name: 'Saint-Paul–Saint-Louis', x: -570, z: -178, off: 0, rate: 1, gap: 2.3, bell: 'bell_hour', level: 1 },
  { name: 'Saint-Denis-du-Saint-Sacrement', x: -323, z: -801, off: .018, rate: 1.19, gap: 2.05, bell: 'bell_far', level: .6 },
  { name: 'Saint-Gervais', x: -1068, z: -277, off: .035, rate: .89, gap: 2.65, bell: 'bell_far', level: .75 },
  { name: 'Notre-Dame', x: -1436, z: 11, off: .055, rate: .62, gap: 3.1, bell: 'bell_hour', level: 1.25 },
];
export interface Stroke { church: Church; bell: 'bell_hour' | 'bell_half' | 'bell_far'; /** real seconds from now */ wait: number; soft: number }
export class Bells {
  private t = NaN;
  jump() { this.t = NaN; }
  /** call often with the hour; rate = game hours to a real second */
  update(t: number, rate: number): Stroke[] {
    const was = this.t; this.t = t; const out: Stroke[] = []; if (!(was === was)) return out; const step = (t - was + 24) % 24; if (step > .2 || step === 0) return out; const passed = (h: number) => { const q = (h - was + 24) % 24; return q > 0 && q <= step; };
    for (const c of CHURCHES) { for (let h = 1; h <= 24; h++) if (passed((h + c.off) % 24)) { const n = (h + 11) % 12 + 1; for (let i = 0; i < n; i++) out.push({ church: c, bell: c.bell, wait: i * c.gap, soft: 1 }); } }
    const paul = CHURCHES[0]; for (let h = 0; h < 24; h++) if (passed(h + .5)) out.push({ church: paul, bell: 'bell_half', wait: 0, soft: .8 });
    /* the angelus: three times three strokes, before the hour is struck */ for (const h of [5.83, 11.78, 18.83]) if (passed(h)) for (let i = 0; i < 9; i++) out.push({ church: paul, bell: 'bell_half', wait: i * 1.9 + Math.floor(i / 3) * 3.2, soft: .62 }); void rate; return out;
  }
}
/** street cries: file number in the bank `cries`, hours at which each is heard */
export const CRIES: { fr: string; from: number; to: number }[] = [
  { fr: 'Du mouron pour les p’tits oiseaux !', from: 6.5, to: 11 }, { fr: 'À la tendresse, la verduresse !', from: 6, to: 10.5 }, /* the old-clothes man: a wordless call */ { fr: '', from: 8, to: 17 }, { fr: 'V’là l’vitrier !', from: 8, to: 17.5 },
  { fr: 'Couteaux, ciseaux, à repasser !', from: 8.5, to: 17 }, /* the cooper, wordless too */ { fr: '', from: 9, to: 16 }, { fr: 'Voilà le plaisir, mesdames, voilà le plaisir !', from: 14, to: 19 }, { fr: 'Demandez la Presse, édition du soir !', from: 16.5, to: 21 },
];
