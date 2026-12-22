#!/bin/bash
# Stills from the footage: tools/frames.sh <video name> <start sec> <end sec> <every sec> <out folder>
# Whole seconds come from the shared set in research/video/stills/; finer steps use quick single-frame seeks at 1080p. Never decode whole videos.
cd "$(dirname "$0")/.."; mkdir -p "$5"; v=research/video/$1.mp4
for t in $(LC_ALL=C seq "$2" "$4" "$3" | head -60); do
  n=$(printf %07.2f "$t"); s=research/video/stills/$1/$(printf %04d "${t%.*}").jpg
  if [ "${t%.*}" = "$t" ] && [ -f "$s" ]; then cp "$s" "$5/$1_$n.jpg"; else ffmpeg -v error -y -threads 2 -ss "$t" -i "$v" -frames:v 1 -q:v 3 "$5/$1_$n.jpg"; fi
done; ls "$5" | wc -l
