#!/bin/bash
# run.sh look|bake [samples] [size]   build the inside of the Temple du Marais, headless
cd "$(dirname "$0")/../../.." || exit 1
/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup --python-exit-code 1 --python tools/assets/temple/build.py -- "$@" 2>&1 </dev/null | grep --line-buffered -E "NODE|EXPORT|Error|error|Traceback|File \"|^ +\w" | grep -v "tbbmalloc\|INFO"
