# Turn 17 exit: shelved on 2026-12-23, how to do the swap later

Why: the overview map (our centreline) lies up to 8 m left of the real road between s 6016 and 6205. Today road and cars fit each other, so nothing looks broken. Track and race data must change in the same moment; `track_t17.json` alone would put cars into the pit wall.

Ready
- `track_t17.json`: edges, walls and grid (centreline and s unchanged). Made by `T17=1 ... data/scripts/geo/build_track.py` (without T17=1 the script makes the live version).
- `race/`: grid and notes of race-data. The moved race files are NOT made yet. Rule: d_new = d_old + (widthLeft_new(s) - 7.5) for cars on the track, s 6010 to 6206; cars in the pit entry lane stay.
- `blender/env/circuit/build.py`: switches itself to the new pit wall nose, entry paint, kerb and arch when the draft track holds the new Turn 17 (flag T17N). This branch has NEVER been built or looked at.
- `circuit/`: the edge solution (ba17.*), checks and measurements. The scripts still name the old scratch folder in their paths.
- Paddock needs nothing. City needs one rebuild after the new track.json is live (blender/env/city: ./run.sh build.py, then ./publish.sh).

Steps
1. race-data makes the moved race files; check with circuit/chk17.py (no car within 1.05 m of a wall).
2. Copy track_t17.json to data/geo/track_draft.json, run data/scripts/geo/lights.py and stands.py, build and look at the parts.
3. Save the live files, then in one step: blender/env/circuit/publish.sh --data road walls rig fix, plus the race files. Then the city rebuild.
4. src/engine/camera/places.ts: t17 to s 6130, h 1.5 (tv-cameras). Leave the fence open for a lens there, 1.3 to 1.7 m above the road, 2 m either side (not built yet).
5. src/engine/dev/outside.mjs must give 0; look at stills 47, 435, 479 to 481 and t=1909&car=1&cam=tv.

Accuracy
- Left edge s 6036 to 6145: solved from 15 pole-lap frames, both ends within 0.25 m. From s 6145: detailed FIA pit drawing. Between s 6020 and 6145 only the pole lap and the stills cover the edges.
- Right wall s 6040 to 6145: estimated (road 15.0 to 15.3 m wide); one solved TV camera supports it near s 6130.
- Grid slots 14, 18 and 22 seen in the pole lap (0.3 m); 15, 17, 19 and 21 estimated.
- Pit entry arch: right end x 145.2, z 111.3; left end x 128.4, z 94.4; top about 7 m; +-2 m.
