#!/bin/bash
# make.sh <name> [paint|face] : build, paint, join and pack one dressed scan. "paint" starts at the pictures, "face" at the joining (looks.py)
cd "$(dirname "$0")/../../.."; true; PY=python3; export PYTHONDONTWRITEBYTECODE=1
[ -n "$2" ] || tools/assets/scans/run.sh $1.py | grep -v Unwrap
[ "$2" = face ] || $PY tools/assets/scans/paint_$1.py
$PY tools/assets/scans/join.py $1; node tools/assets/scans/pack.mjs artifacts/scans/$1.glb public/models/people-s-$1.glb ${NEAR:-56000} head=1.35 hand=1.1 hat=1.7 moustache=1.3 waistcoat=.75 jersey=.6 boots=.8 kerchief=1.3 leg=1.1 sleeve=1.1 blouse=.6 shawl=.9 scarf=1.3 scarfends=.8 skirt=.75 apron=.9 sash=.8 bodice=.7 hair=1.1 bun=1.1 collar=.8 leg=1. peak=1. shirt=.7 legtop=.5 neck=.4 yoke=.6 belt=.5 | tail -${LOG:-1}
