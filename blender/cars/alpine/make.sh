#!/bin/bash
# make.sh [lods] [bake size] : build, paint, bake, build again. Everything goes to out/. Default: all LODs, 4096 px.
set -euo pipefail; cd "$(dirname "$0")/../../.."; L=blender/cars/alpine/out/make.log; : > $L
run() { "$@" >> $L 2>&1 || { grep -A25 -E 'Traceback|Error' $L | tail -30; exit 1; }; }
run tools/bl blender/cars/alpine/build.py -- 0
run uv run --quiet --with numpy --with fonttools python blender/cars/alpine/paint.py
run uv run --quiet --with numpy --with pillow python blender/lib/f1base/livery.py bake blender/cars/alpine/livery blender/cars/alpine/out/atlas.npz --size "${2:-4096}"
run tools/bl blender/cars/alpine/build.py -- "${1:-0,1,2}"
grep -E 'export\]|livery\].*MB|used' $L
