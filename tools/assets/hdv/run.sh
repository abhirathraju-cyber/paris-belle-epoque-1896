#!/bin/bash
# run.sh [carve]   build the Hôtel de Ville into raw/m3/hdv.glb. "carve" also makes the statues and ornaments anew.
set -eo pipefail; cd "$(dirname "$0")"; R="$(cd ../../.. && pwd)"; W=$R/raw/hdv; PY=python3; true
[ "$1" = carve ] && mkdir -p $W/parts && $PY parts.py $W/parts && node thin.mjs $W/parts
$PY build.py $W/parts $W | grep -E "npz|merged"
/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -t 4 --python-exit-code 1 --python shade.py -- $W/near.npz $W/near_s.npz 16 2>&1 </dev/null | grep -E "Error|Traceback|body.limestone.C"
$PY join.py $W $W/hdv_big.glb
cd $R && node tools/pack-glb.mjs raw/hdv/hdv_big.glb raw/m3/hdv.glb --pos 13 --nrm 8 --uv 9 && ls -l raw/m3/hdv.glb
