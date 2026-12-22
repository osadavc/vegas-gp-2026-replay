#!/bin/zsh
cd /private/tmp/claude-501/s/322996098258/scratchpad/haas; node dump.mjs /Users/osadavc/Documents/Projects/randoms/f1-explore/blender/cars/haas/out/haas_lod0.glb g.bin g.json; NUMBA_NUM_THREADS=2 uv run -q --with numpy --with numba --with pillow python g.py $@
