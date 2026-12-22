#!/bin/sh
# Full rebuild into blender/cars/astonmartin/out (never the live folder): geometry, livery bake, geometry again with the livery, checks.
# Publish afterwards with: python3 tools/publish_car.py astonmartin
set -e; cd "$(dirname "$0")/../../.."; C=blender/cars/astonmartin
python3 $C/spec_data.py
tools/bl $C/build.py -- 0
uv run --with numpy --with pillow python blender/lib/f1base/livery.py bake $C/livery $C/out/atlas.npz --out $C/out "$@"
tools/bl $C/build.py
node blender/lib/f1base/validate.mjs astonmartin --dir $C/out
