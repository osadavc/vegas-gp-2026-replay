# Track width and wall positions: how each part was found

All values are wall foot to wall foot, in metres. `public/data/track.json` is built by `data/scripts/geo/build_track.py`; the readings are in `data/scripts/geo/survey.py`.

| Part (s, m) | Width min / median / max | Source | Tag | Error |
|---|---|---|---|---|
| Pit straight, 6179 to 281 | 16.6 / 16.9 / 16.9 | FIA 2026 pit drawing | measured | 0.1 |
| Turn 1 run-off, 285 to 370 | up to 47 right of the centreline | run-off area in the FIA pit drawing (2,797 m2) | measured | 0.5 |
| Pit entry and exit walls | pit lane centre + 2.3 | FIA pit drawing; before s = 6110 the onboard | measured / scaled | 0.5 / 1 |
| Koval, 775 to 1520 | 10.3 / 11.1 / 12.0 | overhead strip from the 2026 pole lap | scaled | 0.6 |
| T5 to T7, 1640 to 1995 | 11.7 / 12.7 / 14.0 | same | scaled | 0.7 |
| Sands, 2300 to 3085 | 12.0 / 13.0 / 15.3 | same | scaled | 0.7 |
| Strip, 3300 to 5110 | 11.1 / 12.3 / 15.4 | same | scaled | 0.7 |
| Harmon, 5375 to 5960 | 11.2 / 12.0 / 16.6 | same | scaled | 0.7 |
| Corners | FIA 15 m band + gap from painted edge to wall | gap read on the same strip | scaled | 1 |
| Run-offs outside T3, T4, T5, T12, T14 | - | not visible from the onboard | estimated | 3 or more |

**Method.** Each onboard frame was projected on the ground (camera height 1.083 m from the known lane pitch of 3.38 m, horizon fitted per frame) and joined into one strip, 5 cm per pixel. Wall feet were read by eye on a 1 m grid every 15 to 50 m. An automatic trace was tried first and dropped: it was 1 m too wide at bright boards and 0.5 m too narrow at dark ones.

**Position across the road.** The FIA centreline is taken as the midpoint between the walls on the straights. Checked once (Koval, s = 825: 0.3 m); elsewhere assumed, about 1 m. The position along the lap is about 8 m.

## Independent check: width of a car ahead (1.90 m)

| Place | Frame | Car ruler | This file |
|---|---|---|---|
| Pit straight | qualifying highlights 350.5 s (line to pit wall) | 15.4 | 15.05 |
| Koval, about s = 1430 | TSN 741.5 s and onboards 402.0 s | 11.7 and 12.2 | 11.5 |
| Sands, about s = 2330 | onboards 216.0 s | 12.7 (12.2 with the fitted horizon) | 12.8 |
| Strip south, about s = 4350 | onboards 300.0 s | 11.3 | 11.5 |
| Strip north, s = 4845 | race highlights 91.0 s | 14.4 to 14.7 | 14.5 |
| Harmon, about s = 5580 | onboards 141.0 s | 11.7 | 11.6 |

Koval is the weakest: one of its two readings is 0.7 m wider than this file.

## Straight pieces (22 December)

On the straights read from the onboard strip the half-widths are now a few long straight pieces (4 on Koval, 2 before Turn 7, 2 and 1 on Sands, 8 on the Strip, 3 on Harmon) instead of a curve through every reading, because the readings (25 m apart, 0.6 m error) made the walls ripple. No wall moved more than 0.60 m from its reading (rms 0.17 m). Corners, Turns 10 and 11, and the FIA-measured pit straight did not change. Method: data/scripts/geo/straighten.py.
