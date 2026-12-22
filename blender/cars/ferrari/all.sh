#!/bin/sh
# artwork, build, bake, build again (the glb carries the roughness map of the bake), validate.  "paint" skips the first build
cd "$(dirname "$0")" && uv run -q --with fonttools --with numpy --with pillow python make_livery.py && cd ../../.. || exit 1
b() { tools/bl blender/cars/ferrari/build.py 2>&1 | grep -E '^\[export\]|Error|Traceback'; }
[ "$1" = paint ] || b
uv run -q --with numpy --with pillow python blender/lib/f1base/livery.py bake blender/cars/ferrari/livery blender/cars/ferrari/out/atlas.npz 2>&1 | tail -1
b; node blender/lib/f1base/validate.mjs ferrari | tail -2
