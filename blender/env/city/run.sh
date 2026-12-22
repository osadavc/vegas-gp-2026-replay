#!/bin/bash
# run.sh <script.py> [args]: one heavy job at a time, few threads
export OMP_NUM_THREADS=3 VECLIB_MAXIMUM_THREADS=3 OPENBLAS_NUM_THREADS=3
cd "$(dirname "$0")"; exec python3 -I ../../../tools/slot.py heavy 3 uv run -q --with numpy --with scipy --with shapely --with mapbox-earcut --with fonttools --with pillow python "$@"
