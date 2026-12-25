import { defineConfig } from 'vite';
// the whole map, the churches and the finds; without them only the first quarter is there
for (const k of ['VITE_M3', 'VITE_TEMPLE', 'VITE_PLAY', 'VITE_STREETS']) process.env[k] ??= '1';
export default defineConfig({ base: '/', server: { port: 5196, strictPort: false, hmr: false, watch: { ignored: ['**/reference/**', '**/artifacts/**', '**/raw/**', '**/data/**', '**/reuse/**', '**/tools/**', '**/docs/**'] } }, build: { target: 'es2022', assetsInlineLimit: 0, chunkSizeWarningLimit: 2500, rollupOptions: { input: ['index.html', 'greybox.html'] } } });
