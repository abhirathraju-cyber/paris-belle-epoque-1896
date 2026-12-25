#!/bin/bash
# make.sh <names> : build in Blender, pack to public/models/people-<name>.glb and write the folds to public/tex/people-drape/<name>.webp, one after another
cd "$(dirname "$0")/../../.."; PUB=${PUB:-public}; mkdir -p $PUB/models $PUB/tex/people-drape; export PUB; true; mkdir -p public/tex/people-drape
for n in "$@"; do tools/assets/people/blend.sh $n > /dev/null; grep -E "Error|BUILT|atlas|exit [^0]" artifacts/people/log-$n.txt; grep -q "exit 0" artifacts/people/log-$n.txt || continue
  python3 -c "
import sys, os, numpy as np; from PIL import Image
f, o = 'artifacts/people/raw/drape-$n.npy', '$PUB/tex/people-drape/$n.webp'
if os.path.exists(f): i = Image.fromarray(np.load(f)); i = i.resize((1024, 1024), 3) if i.size[0] > 1024 else i; i.save(o, quality=${Q:-80}, method=6); os.remove(f); print(o, os.path.getsize(o) // 1024, 'KB')"
  # bare-<name>: a man of the near figures with his hat off, all three levels in one file, for the temple. It wears the textures of near-<name> and stays out of public/
  if [ "${n#bare-}" != "$n" ]; then case $n in bare-customer|bare-gentleman|bare-oldworkman|bare-waiter|bare-workman|bare-rider) export NEAR=17000 SKIN=46000;; *) unset SKIN; export NEAR=46000;; esac; mkdir -p raw/m3; d=public/tex/people-drape; [ -f $d/near-${n#bare-}.webp ] && rm -f $d/$n.webp || mv $d/$n.webp $d/near-${n#bare-}.webp; node tools/assets/people/pack.mjs artifacts/people/raw/$n.glb raw/m3/people-$n.glb; continue; fi
  unset SKIN STRANDS COTTON; case $n in lady|bourgeoise|gentleman|customer|workman|marketwoman) export NEAR=24000;; near-rider|near-walker) export NEAR=36000 SKIN=46000;; near-customer|near-gentleman|near-bourgeoise|near-waiter|near-marketwoman|near-oldworkman|near-lady|near-laundress|near-workman|near-porter|near-cabman|near-policeman|near-student|near-doctor|near-grandmother|near-schoolboy|near-schoolgirl) export NEAR=17000 SKIN=46000;; near-oldgentleman) export NEAR=40000 STRANDS=.74;; near-*) export NEAR=46000;; *) export NEAR=19000;; esac      # the six who stand nearest the camera keep more
  o=people-$n; [ "${n#near-}" != "$n" ] && o=$n
  node tools/assets/people/pack.mjs artifacts/people/raw/$n.glb $PUB/models/$o.glb; done
