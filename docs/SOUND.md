# The sound of the race

**Rule:** measure, don't invent. No recording of an F1 car is in the site. The engines are built live from the race data and from levels measured in real 2026 recordings.

## Engines (`src/audio/vegas.worklet.js`, tables in `public/audio/engine.json`)
| What | From |
|---|---|
| Revs, gear and every gear change of all 21 cars | the race's own telemetry, cleaned in `data/scripts/audio/drive.py` (0 s delay fits the onboards best) |
| Level of engine lines 1 to 96 at each rev range, on and off the throttle, per team | ten official onboard clips of this race, matched to car and second (`align.py`, `orders.py`, `tables.py`) |
| Sound from outside | trackside recordings of 2026 cars at Spa, Shanghai and Bahrain (`outside.py`) |
| Gear changes | measured: a clean step in revs, about 1 dB of level, no bang |
| Start | telemetry: about 4,000 rpm, up to about 12,000 for 8 to 10 s, down to 5,000 to 7,000 at the launch |

**Estimated:** Aston Martin (Honda) has no clip of its own and gets the average car. Williams borrows from the other Mercedes engines, Cadillac from the Ferrari ones, Racing Bulls (too little material) from Red Bull. How sound spreads round a car, tyre and plank scraping, and the level of other cars heard from a cockpit are set by hand.

## 3D
Each car writes into its own line of air; each ear reads it where the sound had left the car. Falling pitch, delay and ground reflection follow from that. Head model: time and level difference between the ears. Ears are at the camera; aboard they use the onboard tables; helicopter and map listen from above the road behind the car. A slow fader evens out part of the loudness, as on TV.

## Everything else (`src/audio/scene.ts`)
| Sound | Recording, all public domain on archive.org | Changes |
|---|---|---|
| Cheering | `aporee_56023_64048`, Roman Kurochkin, Dinamo stadium, Tbilisi | looped, rain drops lowered, treble raised |
| Talking crowd | `CrowdTalkingLoudlyD.D.TeoliJr.`, D. D. Teoli Jr. | looped |
| Wheel guns | `aporee_18693_21699`, Maciej Janasik, tyre shop, Poznan | cut, 24 to 49 % faster |
| Fireworks | `aporee_51753_59116`, New Year 2021, Lisbon | cut |
| Car off its jacks | made in code | |
| Team radio | 16 real messages, played from Formula 1's own server (`public/audio/radio.json`), so they need internet | |

Cuts are made by `data/scripts/audio/sounds.py`. Wheel guns follow the crew's timing in the picture; inside a stop that timing is estimated.

## Checks
`uv run --with numpy --with scipy python data/scripts/audio/compare.py` renders our sound for all 24 onboard clips and measures both the same way. 2026-12-23, middle values: revs 82 rpm apart, engine lines 1.2 dB, spectrum 1.4 dB. These are the clips the tables were measured from, so this shows a faithful rebuild, not a test on unseen cars.
`bun data/scripts/audio/render.ts out.wav <second> <length> inside:<car>|beside:<car>:<metres>` plays any moment without a browser.
