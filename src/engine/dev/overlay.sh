#!/bin/bash
# Real still over our render, half and half, to check camera geometry: overlay.sh out.jpg real.jpg "t=..&cam=..&car=.."  (left: real, middle: ours, right: blend)
set -e; cd "$(dirname "$0")/../../.."; b=$(mktemp -d); node tools/shot.mjs "$b/b.png" "$3&ui=0&labels=0" --size 1280x720 --timeout 60
ffmpeg -v error -y -i "$2" -i "$b/b.png" -filter_complex "[0]scale=1280:720,split[a][a2];[1]scale=1280:720,format=yuvj420p,split[c][c2];[a2]format=yuvj420p[a3];[a3][c2]blend=all_expr='A*0.5+B*0.5'[m];[a][c][m]hstack=inputs=3" -q:v 2 "$1"; rm -r "$b"
