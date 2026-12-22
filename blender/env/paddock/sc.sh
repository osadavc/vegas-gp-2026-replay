#!/bin/bash
# Safety car (into build/preview; ./publish.sh --live publishes it): paint -> Blender -> compress. ./sc.sh [shape]  (shape: after changing the body, measures the surface again for the paint)
set -e; cd "$(dirname "$0")"; R=../../..; [ "$1" = shape ] && $R/tools/bl sc_build.py -- maps 2>&1 | grep -E 'maps|Error|line'; ./run.sh sc_art.py; $R/tools/bl sc_build.py 2>&1 | grep -E "size|tris|Error|error|line|Traceback" ; NODE_PATH=$R/node_modules node optimise.mjs build/safetycar.glb build/preview/safetycar.glb
