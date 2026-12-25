#!/bin/bash
# shots.sh out.jpg cols width -- glb node[:az:el:dist:x,y,z] ...   one preview per node, two at a time, on one sheet
cd "$(dirname "$0")/../../.."; true
o=$1 c=$2 w=$3 g=$5; shift 5; d=artifacts/street/_s_$$; mkdir -p $d; i=100; l=()
for s in "$@"; do IFS=: read n a e r t <<<"$s"; i=$((i+1)); f=$d/$i-$n.jpg; l+=($f)
 tools/assets/street/run.sh look.py $g $f --nodes $n --az ${a:-30} --el ${e:-14} --dist ${r:-0} --at "$t" --spp 40 --size ${w}x$w $X | grep -v "^RENDER" &
 (( (i % 2) == 0 )) && wait; done; wait; node tools/sheet.mjs $o $c $w ${l[@]}; rm -r $d
