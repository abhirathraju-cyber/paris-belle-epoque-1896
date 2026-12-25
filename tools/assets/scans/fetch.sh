#!/bin/bash
# fetch.sh <pose>... : HSRD-100 scans (Digital Reality Lab, CC BY 4.0) into raw/people/hsrd/scan (not in git). LOD=0 fetches the fine scan (300 MB) into lod0
# the carter: fetch.sh HSR0023-Body-017 HSR0161-Body-015; LOD=0 fetch.sh HSR0023-Body-017; facecol.py both; make.sh carter. Also reads artifacts/people/raw/{clips,near-workman}.glb, made by tools/assets/people
L=${LOD:-1}; D="$(dirname "$0")/../../../raw/people/hsrd/$([ "$L" = 0 ] && echo lod0 || echo scan)"; mkdir -p "$D"; cd "$D" || exit 1
for p in "$@"; do [ -d "$p" ] && continue; curl -sfL -A "asset-fetch/1.0" -o "$p.zip" "https://huggingface.co/datasets/digitalrealitylab/HSRD-100/resolve/main/data/${p%%-*}/$p/scans/$p-Scan-LOD$L.zip" && unzip -qn "$p.zip" -d "$p"; ls "$p"; done
