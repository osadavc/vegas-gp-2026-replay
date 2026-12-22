# Lead's checks at the end of the quality pass (nothing else running)
1. Speed on a quiet machine: 1600x900 uncapped with panels and small picture, TV / chase / T-cam, at least 70 frames a second. Last busy-machine figures from ui: 44 / 50 / 51 (hidden: 54 / 54 / 48). Hitch test too.
2. Engine restarts: in two test runs the page swapped its 3D engine for a new one (hot reload suspected, not proven). Run the production build for ten minutes of playback with jumps, camera and car changes, and log every dispose: there must be none.
3. Side by side of all entries in research/track/moments.json and benchmarks.json, read at full size.
4. Already seen, must be gone: Turn 12 helicopter shot too wide (t=60&car=3), Turn 3 camera behind a post, white solid fence at Turn 14, dark pink Insight boards, brown slab in the sky at Turn 3, TAG Heuer sign cut off (t=1915&car=3&cam=chase).
5. Pérez and Câmara contact (t about 1794) against stills 360 to 372; parked car at x -727.4, z 127.3.
6. outside.mjs 0, zfight.mjs, still.mjs, coplanar.mjs, rates.mjs, car validators, tsc, production build, page errors.
7. A run in a normal browser window (never done so far).
8. Cars still to start: Racing Bulls. Running: Haas, Cadillac, Ferrari, Alpine, Aston Martin, Audi, Williams, McLaren.
9. Load the final cars into the "Vegas replay cars" scene in Blender again.
10. Done and confirmed by me: TV graphics, small picture (t=4469, 1315), on-board name, complete cockpits after a jump (t=1315, 1667), pit entry floor and people (t=1909).
11. Turn 17 exit (s 6060 to 6185) is being moved by up to 10 m (approved): afterwards look again at t=1909&car=1&cam=tv, tv_turn17, tv_turn17_side, tv_pit_entry_side, the pit entry of all 16 cars at t 1870 to 1960, and outside.mjs.
12. The FIA overview map (source of our centreline) is up to 8 m wrong at Turn 17. The circuit agent checks the rest of the lap against the raw position feed, aerial photo and OSM and reports a table before changing anything.
13. Race data: check.py had 4 failures (BEA t=448, HAM 959, PIA 959 and 3767, CAM 3094, ANT 479, heading wobble); Hamilton and Leclerc contact (t about 4036) and Hamilton on Russell (lap 50) still missing. Pérez crash accepted.

# Since 2026-12-23: wrap up, keep cost low (owner's wish)
Every agent finishes only what is nearly done and stops. Shelved, files kept: Turn 17 exit (data/geo/pending), check of the rest of the lap against the position feed, better rule for sides of passes, Hamilton on Russell in lap 50, Racing Bulls round.
From the list above still do: 1 (speed), 4 (quick look), 6 (one run each), 9 (Blender scene). The rest only if the owner asks.
Cars after the wrap-up: Audi, Aston Martin, Ferrari live (new). HAAS NOT PUBLISHED: blender/cars/haas/out holds an unfinished build (airbox covers a corner of the T-cam, paint faults); do not run publish_car.py haas. Fix list at the end of research/cars/haas/dossier.md.
To look at once in the app: Audi (T-cam and TV, never seen there), Aston Martin mirror glass (z-fight tool flags it, 1.9 % of the still picture blinked, cause not traced).
Crowd finished. After the circuit agent's last publish run blender/env/crowd/staff.py once (staff positions against the new fences and masts), then outside.mjs. The same again if Turn 17 is ever swapped, otherwise people stand on the new road.
Also live (new): Williams, Alpine, Cadillac. Look at: faint pale rectangle on the road behind the car in the chase view (seen with car 77), flicker on Williams, Alpine, Cadillac. If the owner wants more later: INDRA logo missing on the Alpine's right halo leg, Haas build, Racing Bulls round.
