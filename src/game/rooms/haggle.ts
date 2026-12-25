/** Bargaining, as numbers only. Prices in centimes; nobody counts in anything smaller than a sou. ask: what is said first; floor: what the seller will really take. */
export const sou = (c: number) => Math.max(5, Math.round(c / 5) * 5);
export type Step = { /** what the seller wants now */ price: number; /** what one may offer instead, if there is still anything to offer */ offer: number | null; round: 0 | 1 | 2 };
export const begin = (ask: number): Step => ({ price: ask, offer: sou(ask * .5), round: 0 });
/** the answer to an offer: sold, or a new price */
export function answer(s: Step, floor: number): { sold: number } | Step {
  const o = s.offer!; if (o >= floor) return { sold: o };
  const price = Math.min(s.price - 5, Math.max(floor, sou(s.price * .55 + floor * .45))); if (price <= floor) return { price: floor, offer: null, round: 2 };
  const offer = sou((o + price) / 2); return s.round === 0 && offer < price ? { price, offer, round: 1 } : { price, offer: null, round: 2 };
}
/** he walks off: called back once, if he had offered something and there is still something to give way */
export const callBack = (s: Step, floor: number) => s.round > 0 && s.price > floor ? floor : null;
