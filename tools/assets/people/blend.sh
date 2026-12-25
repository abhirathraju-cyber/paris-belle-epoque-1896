#!/bin/bash
# blend.sh <names> : build people in Blender, log to artifacts/people/log-<first>.txt
cd "$(dirname "$0")/../../.."; mkdir -p artifacts/people; PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 /Applications/Blender.app/Contents/MacOS/Blender -b -t 4 --factory-startup --python-exit-code 1 --python tools/assets/people/build.py -- "$@" > artifacts/people/log-$1.txt 2>&1; echo "exit $?" >> artifacts/people/log-$1.txt; tail -4 artifacts/people/log-$1.txt
