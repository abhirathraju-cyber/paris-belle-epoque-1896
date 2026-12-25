#!/bin/bash
# bash tools/m3/far.sh '?play&m3'   the test in far.ts, bundled as the dev server would
cd "$(dirname "$0")/../.." || exit 2; O=$(mktemp -d); npx esbuild tools/m3/far.ts --bundle --splitting --format=esm --platform=node --outdir="$O" --out-extension:.js=.mjs --define:import.meta.env='{"DEV":true,"MODE":"development"}' --log-level=error && Q="$1" node "$O/far.mjs"; r=$?; rm -rf "$O"; exit $r
