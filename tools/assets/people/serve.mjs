// Static server for the viewer: node tools/assets/people/serve.mjs [port]; no Vite, so it never shares a cache or lock with the game.
import http from 'node:http'; import { createReadStream, statSync } from 'node:fs'; import { join, extname, normalize } from 'node:path';
const root = join(import.meta.dirname, '../../..'), T = { '.html': 'text/html', '.js': 'text/javascript', '.mjs': 'text/javascript', '.webp': 'image/webp', '.glb': 'model/gltf-binary', '.json': 'application/json', '.wasm': 'application/wasm', '.jpg': 'image/jpeg' };
http.createServer((q, s) => { const p = normalize(decodeURIComponent(new URL(q.url, 'http://x').pathname));
  for (const b of ['public', '.']) { const f = join(root, b, p); try { if (!f.startsWith(root) || !statSync(f).isFile()) continue; s.writeHead(200, { 'content-type': T[extname(f)] ?? 'application/octet-stream', 'cache-control': 'no-store' }); return createReadStream(f).pipe(s); } catch { } }
  s.writeHead(404); s.end(); }).listen(+(process.argv[2] ?? 5231), '127.0.0.1');
