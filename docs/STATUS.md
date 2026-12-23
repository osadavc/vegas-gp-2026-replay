# Status, 2026-12-22 evening: all eleven cars are on the site

All agents have finished; nothing is being built. Restore copy from before the restart: research/paused/2026-12-22. Comparison sheets (real photo and app): shots/compare/car_<team>.jpg.

Changed by the lead while the cars were built:
- Car list: public/models/cars/index.json, written by tools/publish_car.py. Preview of an unpublished car: tools/appshot.mjs <team>.
- Memory: at most heroCars + 3 cars hold full detail (src/engine/cars/field.ts); helmets are released with the livery (car.ts); big pictures go to the graphics card in strips (uploadInStrips in assets.ts).
- Tyre rubber: RUBBER 1.6 in merge.ts, tyre/road 0.30 against 0.28 in the pole lap video. T-camera yellow #e6f000 (real hue about 62).
- Circuit: right wall s 5245-5266 is bare grey (blender/env/circuit/boards.py). boards.py must be run before publish.sh when tiles change.
- App note about the cars: data/scripts/race/events.py and public/data/race.json.

Flicker (z-fighting), fixed after the user saw it:
- City walls, windows and trims shared the same planes (118,000 m2). blender/env/city/separate.py now runs inside build.py: detail 7 cm over base, hidden walls removed, signs kept in front. Old city files: scratchpad work/city_bak.
- Wire fences melt into an even veil before the mesh gets finer than the pixels (option fence in shading.ts). Car lamps have a small depth offset (car.ts).
- Tools: src/engine/dev/zfight.mjs (frozen moment, names the two surfaces; --fallback = browser without reversed depth), coplanar.mjs (whole scene or --cars), still.mjs (camera nailed down, race playing), motion.mjs (also counts normal movement).

Why it feels empty next to the video (measured, not fixed yet): about 79,000 people are there but almost black; the followed car fills 20 % of the TV picture (middle value), broadcast has many far closer shots; pit lane and track edge have few people and vehicles; no haze; no sound.

Checks: all 11 validators pass and live files equal the builds; types clean; 0 of 43,014 car samples outside the walls; playback speeds 0.25 to 16 exact within 1 %; TV view at t=1080 has no frame over 25 ms at normal playback (src/engine/dev/hitch.mjs); 108 fps uncapped in three views; first picture 2 s, everything 8 s (src/engine/dev/stream.mjs). Not tested in a normal browser window.

Known gaps, cars: Alpine cockpit sides too narrow and helmet low; Aston Martin cockpit rim narrow, headrest bulky; Ferrari and Alpine front endplates too flat; Audi front wing slots; Williams front wing too white; Cadillac endplates heavy from behind; Haas rear wing without a Las Vegas photo; McLaren 81 has Norris's floor board; Racing Bulls floor edge; all undersides, open flap angles and hidden suspension estimated.
Known gaps, track: see boards.md; Turn 1 road from above, TAG Heuer sign shape, gold Louis Vuitton panels near s 5820, Turn 7 inside wall, some paint at Turns 3, 4, 16, 17, marshal posts and light panels.
Open: sound, which side each pass happened on, reference photos from motorsport.com's picture server (see research/cars/haas/dossier.md).

## Atmosphere and timing tower (2026-12-22)
Matched to the TSN extended highlights (`research/video/stills/race2026_tsn_extended`).
- Fences (`shading.ts`, `options.fence`): mesh closes up when seen along its length, so telephoto shots show silver walls. Brightness per camera type in `shared.uMood` (`engine.ts` `mood()`).
- Coloured zones (`setZoneGlow` in `engine.ts`): green at the Heineken stands, magenta Turns 5 to 9, violet Turns 11 and 12, pink on the Strip. They light stands, fences and the road; crowd tint is in `crowd/people.ts`.
- Haze: `mMist` in `pipeline.ts`, thin on purpose. A thick haze made everything flat and grey.
- TV shots (`director.ts`): 38 % of passes are tight.
- Running order is a television-style tower (`ui/RunningOrder.tsx`, marks in `ui/badges.tsx`, Saira font). The small picture is drawn by `drawSmall` in `engine.ts` every other frame into the canvas in `src/onboard.ts`; click swaps it with the big picture, O hides it.
- Still missing next to the video: people and vehicles beside the track and in the pit lane, glowing screens and stands in the background, fence mesh detail close up, sound.

## Quality pass, closed 2026-12-23
The user likes the result and wants spending kept low: no new agent round without asking, no one-to-one match with the video, no sound yet.

Final check, done by the lead on a quiet computer, 1600x900, automated Chrome:
- Speed: 76 to 104 fps in eight views; 60 in a TV view just after a jump (small picture on).
- Flicker: with a still camera only the cars' own paths change (Turn 1, 14, the Strip, pit lane, MSC straight).
- `outside.mjs` 43,012 samples, 0 outside. Against the drawn walls (they differ from track.json at Turns 1, 3, 5, 14): nearest 0.23 m.
- Playback speeds 0.25x to 16x right, no page errors, engine not restarted by ten jumps, `tsc` clean, production build works (149 MB).

Fixed in the check:
- Marshals, one security person and a platform stood in front of the drawn wall at Turns 3 and 14: `data/geo/walls_drawn.json` holds where the modelled wall is further out; `staff.py` and `stands.py` use it.
- City ground lay up to 3.5 m onto the track (Turn 14, pit entry): the city now stops wherever the circuit lays asphalt (`city/kit.py`), and the asphalt at Turn 14 reaches the drawn wall (`circuit/build.py`).
- False gaps (+16 to +20 s) in the first seconds: hidden until a car reaches the leader's grid spot (`facts.ts`, `selectors.ts`).

Open, only if the user asks: Haas improved version (`blender/cars/haas/out` unfinished, do not publish), Racing Bulls round, Turn 17 exit (`data/geo/pending/SWAP_T17.md`), sides of passes the video does not show, small signs, sound. The user's open Blender scene holds the car versions from before this pass.



## Sound (2026-12-23)

The 21 starters now use multi-cycle engine sounds rebuilt from onboards and trackside recordings. Gear changes follow cleaned telemetry. TV, chase and onboard views have separate mixes. The replay includes spatial crowd, wheel guns, contact effects, fireworks and streaming radio. M toggles sound. See `docs/SOUND.md` for sources, estimates and listening checks.
