#!/bin/bash
# run.sh <script.py> [args] : Blender without a window
cd "$(dirname "$0")/../../.."; PYTHONDONTWRITEBYTECODE=1 /Applications/Blender.app/Contents/MacOS/Blender -b -t 4 --factory-startup --python-exit-code 1 --python tools/assets/scans/$1 -- "${@:2}" 2>&1 | grep -vE "^(Blender|Read|Info)|^$"
