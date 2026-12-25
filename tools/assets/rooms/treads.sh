#!/bin/bash
# writes src/game/rooms/treads.json and treads-more.json from the buildings' geometry (treads.ts)
cd "$(dirname "$0")/../../.." || exit 1; T=$(mktemp -d); B='globalThis.location={search:"?m3&streets",origin:"http://x",href:"http://x/"};'
node_modules/.bin/esbuild tools/assets/rooms/treads.ts --bundle --platform=node --format=esm --log-level=error --define:import.meta.env='{"DEV":true,"MODE":"development","VITE_STREETS":"1"}' --banner:js="$B" --outfile="$T/treads.mjs" && node "$T/treads.mjs" src/game/rooms; rm -r "$T"
