/** The echoes of the bigger map and the sounds made by arithmetic, worked out away from the picture. */
import { echoes, make } from './trades.ts';
self.onmessage = (e: MessageEvent) => { const send = (o: any, b: ArrayBufferLike[]) => (self as any).postMessage(o, b); for (const q of echoes(e.data.rate)) send(q, [q.l.buffer, q.r.buffer]); for (const m of make()) send({ made: m }, [m.x.buffer]); send({ done: true }, []); };
