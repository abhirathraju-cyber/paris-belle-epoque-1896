/** Works the rooms' echoes out away from the picture: about 5 ms each, twelve of them. */
import { impulse } from './space.ts';
self.onmessage = (e: MessageEvent) => { const { kinds, rate } = e.data as { kinds: Parameters<typeof impulse>[0][]; rate: number }; for (const kind of kinds) { const l = impulse(kind, rate, 0), r = impulse(kind, rate, 1); (self as any).postMessage({ kind, l, r }, [l.buffer, r.buffer]); } };
