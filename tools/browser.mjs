// The browser for all tests: Chrome for Testing, an app of its own in .tools/browsers (not in git), so that a test never catches clicks on links. Never launch your everyday Google Chrome (channel: 'chrome').
// To fetch it again: PLAYWRIGHT_BROWSERS_PATH="$PWD/.tools/browsers" npx playwright install --no-shell chromium
import { existsSync, readdirSync } from 'node:fs'; import { fileURLToPath } from 'node:url';
const root = fileURLToPath(new URL('../.tools/browsers/', import.meta.url)); const dir = existsSync(root) ? readdirSync(root).filter(d => /^chromium-\d+$/.test(d)).sort().at(-1) : null;
export const CHROME = process.env.CHROME_AT ?? `${root}${dir}/chrome-mac-arm64/Google Chrome for Testing.app/Contents/MacOS/Google Chrome for Testing`;
if (!dir || !existsSync(CHROME)) throw new Error('Chrome for Testing is missing: see tools/browser.mjs');
