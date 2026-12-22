#!/bin/bash
# Shared stills, one per second, decoded once in hardware: research/video/stills/<video>/<second, 4 digits>.jpg (1280x720)
cd "$(dirname "$0")/../research/video"
for f in ${@:-race2026_tsn_extended quali2026_highlights q2026_verstappen_helmet f1academy2026_onboard race2026_radio_rewind stand_pg1_views walk_full_track walk_oversteer drone_sphere drone_fpv}; do
  [ -f stills/$f/.done ] && continue; mkdir -p stills/$f
  nice -n 5 ffmpeg -v error -y -hwaccel videotoolbox -threads 2 -i $f.mp4 -vf "fps=1:round=down:start_time=0,scale=1280:720" -start_number 0 -q:v 4 stills/$f/%04d.jpg && touch stills/$f/.done && echo "$f $(ls stills/$f | wc -l | tr -d ' ')"
done; echo STILLS_DONE
