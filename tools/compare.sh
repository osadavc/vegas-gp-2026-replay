#!/bin/bash
# Real frame next to our render: tools/compare.sh out.jpg <video name> <video second> "t=..&cam=..&car=..&ui=0"
set -e; cd "$(dirname "$0")/.."; o="$1"; t=$(mktemp -d); v=$(ls research/video/"$2".mp4 research/video/"$2".webm 2>/dev/null | head -1)
ffmpeg -v error -y -ss "$3" -i "$v" -frames:v 1 -vf scale=1280:720 "$t/a.png"; node tools/shot.mjs "$t/b.png" "$4" --size 1280x720
ffmpeg -v error -y -i "$t/a.png" -i "$t/b.png" -filter_complex vstack -q:v 3 "$o"; rm -r "$t"; echo "$o (top: real, bottom: ours)"
