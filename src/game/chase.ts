/** How a chase goes, as pure numbers (tested in tools/play/chase.test.ts): he follows while he sees you; out of his sight he looks where he saw you last; long enough out of sight and he gives up. */
export interface Eye { /** nothing between him and you */ seen: boolean; /** metres */ d: number; /** you are off the bicycle */ foot: boolean; /** you have gone in somewhere */ room: boolean }
export type State = 'seen' | 'hidden' | 'relay' | 'lost';
/** seconds out of sight until he gives up */ export const GIVE_UP = 9, /** he has no more breath */ BREATH = 95;
export function chase(relays = 2) {
  let hidden = 0, t = 0, own = 0, left = relays; const c = { /** 0 in sight to 1 lost */ get away() { return Math.min(1, hidden / GIVE_UP); }, get t() { return t; }, state: 'seen' as State,
    /** what now? relay: he is far behind, and a colleague further on takes over, if there is one */ step(dt: number, e: Eye, colleague: boolean): State { t += dt; own += dt; const seen = e.seen && !e.room && e.d < 60; hidden = seen ? Math.max(0, hidden - dt * 3) : hidden + dt * (e.foot || e.room ? 1.6 : 1); if (hidden >= GIVE_UP || t > BREATH) return c.state = 'lost'; if (colleague && left > 0 && own > 7 && e.d > 30) { left--; own = 0; hidden = 0; return c.state = 'relay'; } return c.state = hidden > .7 ? 'hidden' : 'seen'; } };
  return c;
}
/** afterwards they look out for a man on a bicycle. A man on foot is just a man. */
export function wanted() { let left = 0, look = 0; return { get on() { return left > 0; }, set(s: number) { left = s; look = 0; }, step(dt: number, near: boolean, riding: boolean) { left = Math.max(0, left - dt); look = left > 0 && near && riding ? look + dt : Math.max(0, look - dt); if (look > 2.2) { look = 0; left = 0; return true; } return false; } }; }
