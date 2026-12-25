#!/bin/bash
# Everything for the trees, in order: leaf pictures, wood and leaf placements, atlas and placement file, packed wood. "geo" keeps the leaf pictures.
cd "$(dirname "$0")/../../.." || exit 1; D=tools/assets/street; PY=python3; NODE=node; mkdir -p artifacts/street/trees raw/street/trees
[ "$1" ] || { $PY $D/trees_tex.py; $D/run.sh trees_cells.py; }
$D/run.sh trees.py | grep "NODE\|SAY\|rror"; $PY $D/trees_pack.py
for t in plane_a plane_b plane_c chestnut_a; do $NODE tools/pack-glb.mjs artifacts/street/trees/$t.glb public/models/trees_$t.glb --pos 13 --uv 11 --nrm 7 | head -1; done
