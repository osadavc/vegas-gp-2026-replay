#!/bin/bash
# compare.sh <outdir> <mode> <cams> [extra shot.py args] : build LOD0, render through the photo cameras. Stops at the first failure, so old pictures are never compared.
set -euo pipefail; cd "$(dirname "$0")/../../.."; o="$1"; m="$2"; c="$3"; shift 3; mkdir -p "$o"; for i in ${c//,/ }; do rm -f "$o/${i}_$m.jpg"; done
if [ -z "${NOBUILD:-}" ]; then tools/bl blender/cars/alpine/build.py -- 0 > "$o/build.log" 2>&1 || { grep -A25 Traceback "$o/build.log"; exit 1; }; grep 'export\]' "$o/build.log"; fi
tools/bl blender/cars/alpine/shot.py -- blender/cars/alpine/out/alpine_lod0.glb "$o" --cams "$c" --mode "$m" "$@" > "$o/shot.log" 2>&1 || { grep -A25 Traceback "$o/shot.log"; exit 1; }
