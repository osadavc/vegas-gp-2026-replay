#!/bin/bash
# art, geometry, bake, geometry with the baked livery: make.sh [lods] [bake size]
set -eo pipefail; cd "$(dirname "$0")/../../.."; C=blender/cars/racingbulls; L="${1:-0,1,2}"; Z="${2:-4096}"
(cd $C/livery_src; for f in gen helmets; do uv run -q --with fonttools python $f.py 2>&1 | { grep -v created || true; }; done)
tools/bl $C/build.py -- 0 2>&1 | { grep -E "Error|Traceback|line [0-9]|export\]|^size" || true; }
uv run -q --with numpy --with pillow python blender/lib/f1base/livery.py bake $C/livery $C/out/atlas.npz --size $Z 2>&1 | tail -5
[ "$L" = 0 ] || tools/bl $C/build.py -- $L 2>&1 | { grep -E "Error|Traceback|line [0-9]|export\]|^size" || true; }
