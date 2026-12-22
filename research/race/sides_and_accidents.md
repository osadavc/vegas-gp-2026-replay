# Passing sides and accident paths from video: state on 2026-12-23 (third round)

Used by the build: `data/scripts/race/moments.json` (sides), `incidents.py` (accident paths), `seen.json` (places across the road, deleted laps), `effects_seen.json` (sparks, smoke, lock-ups, dust), `onboard_line.json` and `corner_line.json` (pole-lap line on the straights and in the corners).
Rebuild: `uv run data/scripts/race/build.py`, test: `uv run data/scripts/race/check.py`. Set `RACE_OUT=<folder>` to build without touching `public/data`.

## How to read the footage
Source: TSN highlights, stills in `research/video/stills/race2026_tsn_extended/<second>.jpg`.
Head-on camera: screen left = the driver's right (d negative). Second cars have a yellow T-camera, first cars a black one.

| Video second | Race time t (s) | | Video second | Race time t (s) |
|---|---|---|---|---|
| 112-118 | 180 | | 711 (replay) | 4037.9 |
| 312 | 1664 (lap 17) | | 745 | 4994.6 |
| 354 on | replay of 1791-1797 | | 766 | 5142 |
| 550 | 3099 | | 784 | 5160 |
| 593 | 3611 | | 818 | 5221 |
| 652 | 3902 | | 841 | 5243 |

## Done
- All three race videos read second by second: sides of 74 passes, places across the road at the start and on laps 1, 3, 8 and 12, effects. Tables below.
- Paths, scaled from video: Russell (lap 48, turn 5), Antonelli beside him, Hamilton and Leclerc (lap 38, turns 7-8), Pérez and Câmara (lap 18, turn 14), Lindblad (lap 20).
- Hamilton and Leclerc (redone from Leclerc's own camera, Onboards 386-394.5, race t = video + 3648.85, +-0.1 s): at t 4037.85 Leclerc's right front wheel touches Hamilton's left rear wheel. Hamilton's wheels, helmet and roll hoop fitted with our car model give his place next to Leclerc (+-0.3 m, +-5 degrees). Six boards on the wall agree with Leclerc's measured distance within about 3 m. Hamilton's stop at s 2110 agrees with the raw feed. Gasly and then Colapinto (yellow T-camera, Onboards 393-394.5) go by on Leclerc's right.
- Lindblad: his own camera shows that he rolls forward to the left wall after the spin. The earlier short reverse was wrong and is gone.
  Stopping place s 5555: Antonelli's camera (Onboards 89.6 to 91.2) closes on him at 103 to 91 km/h, which with Antonelli's own speed puts him at s 5552, +-7 m.
- Pérez and Câmara (redone against the new wall): Pérez's camera at TSN 366.4, 367.3 and 369.0 fitted to the MSC wall. He stops at x -736.1, z 130.5, heading 50 degrees (0 = +Z, 90 = +X), nose at the wall, +-2 m. The end of his telemetry (-727.4, 127.3) is 5.7 m clear of the wall, which still 369 rules out. Câmara is placed from his wheels in the same pictures.
- Distance along the lap, s 3428 to the finish: every car was up to 13.5 m short, because added-up wheel speed falls behind there (`AHEAD` in `build.py`). Three independent signs: the aerial photo and FIA drawing (research/track/track.md), the raw position feed of 19 cars (+12 m at turn 14 at any speed), and the slowest point of turn 14 (9 m before the tightest point; 4 to 9 m after it in comparable corners).
  Accuracy about 3 m at turns 14 and 15, about 5 m on the Strip and after turn 16.
- Lead changes on the road need 3.5 m now. Hadjar's on lap 9 (2.7 m, not in the official feed) is gone.

## Open
1. Passes that no video shows: the side is an estimate (inside of the next corner). That rule is no better than chance. Nine simple rules got 29 to 41 of 70 known sides; nearest-place rules and regressions (corner, distance to it, normal line, last corner), tested on laps left out, got 30 to 38. None is used.
2. Câmara, t 1822-1840: his wheels turned 209 m, the drawn path is 140 m. Wheelspin is assumed. How he turned round and drove away is not shown anywhere: estimated.
3. Lap 50, Hamilton and Russell (TSN 864-868.5, race t = video + 4404.1): nobody passes. Russell closes up to 6.9 m between the car centres, on Hamilton's right, and drops back in the last corner, where Sainz passes him on the left. Our data has the order right; the places across the road are not fitted to it (readings in data/geo/pending/race/t17_note.json).
4. Hamilton, t 4040.5-4049.8: how he turned round and drove away is not shown: estimated.
5. Hadjar's release, t 1912-1916: race control noted an unsafe release. The data has him level with Russell in a lane that is one car wide, so he is drawn a few metres back. No footage found.
6. Which side and how far for the deleted laps, except Hamilton on lap 12.

## Evidence tables
Written by `data/scripts/race/evidence.py`; edit the JSON files, not this part. Video seconds: TSN or t = race2026_tsn_extended, Onboards or o = race2026_top10_onboards, r = race2026_radio_rewind.

### Passes
| Lap | t (s) | Pass | Place | Attacker is | Apart in the replay | How sure | Source |
|---|---|---|---|---|---|---|---|
| 1 | 5.7 | HAD on NOR | turn 1 | left | not level in the data | sure | TSN, second 53-55: into turn 1 Hadjar is on the inside of Norris |
| 1 | 10.5 | HAD on LIN | turn 1 | left | 4.2 m | sure | TSN, second 53-55: Hadjar on the inside, Lindblad towards the outside |
| 1 | 17.0 | HAD on NOR | turn 4 | left | not level in the data | sure | TSN, second 63-77: Hadjar on Norris's left from turn 4 to turn 5 |
| 1 | 28.0 | HAD on NOR | turn 5 | left | 3.0 m | sure | TSN, second 63-77: Hadjar on Norris's left from turn 4 to turn 5 |
| 1 | 84.3 | HAD on NOR | 309 m before turn 14 | right | 2.3 m | sure | TSN, second 89-93: Hadjar passes on the Strip on Norris's right |
| 1 | 87.5 | GAS on COL | turn 14 | left | not level in the data | sure | TSN, second 95-98: into turn 14 Gasly is on the inside of Colapinto |
| 1 | 88.0 | HAM on LEC | 617 m before turn 14 | right | 2.3 m | sure | TSN, second 98-101: into turn 14 Leclerc (number 16) is inside and ahead, Hamilton on his right |
| 2 | 105.0 | GAS on COL | 101 m after turn 17 | inside | 2.3 m | as reported | planetf1.com race report: Gasly passes Colapinto on the inside |
| 2 | 180.0 | RUS on VER | 565 m before turn 14 | left | 2.3 m | sure | TSN, second 114-118: Russell on the inside before turn 14 |
| 2 | 199.7 | VER on RUS | 115 m before turn 17 | right | 2.8 m | sure | TSN, second 133 and the formula1.com race report: Verstappen goes around the outside of turn 17 |
| 3 | 299.7 | HAD on RUS | 117 m before turn 17 | left | 2.4 m | sure | TSN, second 150-152 and the formula1.com race report: Hadjar on the inside before turn 17 |
| 8 | 775.0 | HAD on VER | 579 m before turn 14 | right | 2.3 m | sure | TSN, second 176-180: Hadjar on the outside before turn 14 |
| 8 | 782.6 | VER on HAD | turn 14 | left | 2.7 m | sure | TSN, second 180-188: Verstappen takes the inside of turn 14 |
| 9 | 801.0 | HAD on VER | turn 1 | right | 2.3 m | sure | TSN, second 194-202: Hadjar on the outside from turn 17 to turn 2 |
| 9 | 801.0 | GAS on LIN | 187 m before turn 1 | right | 2.3 m | sure | TSN, second 199-204: before turn 1 Lindblad is on Gasly's left |
| 10 | 972.6 | RUS on VER | 598 m before turn 14 | right | 2.3 m | sure | Radio rewind, second 224-227: Russell passes on the Strip on Verstappen's right |
| 10 | 975.6 | GAS on HAD | 399 m before turn 14 | right | 2.3 m | sure | Radio rewind, second 227-231: Gasly passes on the Strip on Hadjar's right |
| 10 | 990.6 | VER on RUS | 276 m before turn 17 | left | 2.3 m | sure | Radio rewind, second 238-242: Verstappen passes before turn 17 on the inside |
| 11 | 999.6 | HAD on GAS | 147 m before turn 1 | right | 2.3 m | sure | Radio rewind, second 246-248: before turn 1 Gasly is on Hadjar's left |
| 12 | 1103.0 | HAM on NOR | 92 m before turn 1 | right | 2.3 m | sure | TSN, second 221-225: Hamilton on the outside of turn 1, then inside turn 3 |
| 12 | 1123.3 | HAM on NOR | turn 5 | right | 2.4 m | sure | TSN, second 241-245: Hamilton on the inside of turn 5 |
| 12 | 1127.4 | LEC on NOR | 57 m before turn 6 | right | 5.2 m | sure | TSN, second 247-253: Norris is on the left of both Ferraris |
| 12 | 1136.0 | HAM on LEC | turn 9 | left | 2.9 m | sure | TSN, second 247-253: Leclerc is the car on the right of the three |
| 12 | 1178.0 | COL on NOR | 184 m before turn 14 | left | 2.5 m | sure | Onboards, second 282-286 and 320: three abreast on the Strip: Colapinto left, Norris in the middle, Piastri right |
| 12 | 1178.5 | PIA on NOR | 155 m before turn 14 | right | 2.3 m | sure | Onboards, second 301-306 and 319-325: three abreast on the Strip: Colapinto left, Norris in the middle, Piastri right |
| 12 | 1179.0 | COL on PIA | 277 m before turn 14 | left | 4.6 m | sure | Onboards, second 281-286 and 307-311: three abreast on the Strip: Colapinto left, Norris in the middle, Piastri right |
| 14 | 1377.0 | HAM on LEC | 230 m before turn 14 | left | 2.3 m | sure | Radio rewind, second 363-367: Hamilton passes on the Strip on Leclerc's left |
| 16 | 1497.0 | LEC on HAM | 86 m before turn 3 | right | 2.3 m | sure | Radio rewind, second 382-385: turns 1 and 2: Leclerc's wheel is on Hamilton's right |
| 17 | 1665.7 | RUS on VER | 185 m before turn 14 | right | 2.3 m | sure | TSN, second 310-316: Russell on the outside before turn 14, Verstappen on the inside |
| 18 | 1759.8 | RUS on VER | 462 m before turn 14 | right | 2.3 m | sure | Onboards, second 434-436: Russell passes on the Strip on Verstappen's right |
| 18 | 1780.6 | VER on RUS | 127 m after turn 17 | right | 2.3 m | sure | Onboards, second 457-460 and 486: Verstappen goes around the outside of turn 17 and is on Russell's right along the pits |
| 18 | 1786.7 | PER on CAM | 182 m before turn 14 | left | 4.5 m | sure | TSN, second 356-364 and the stewards' decision: Perez on the inside |
| 19 | 1803.2 | HAD on RUS | 154 m before turn 5 | right | 2.3 m | sure | TSN, second 340-346: Hadjar on the inside of turn 5 |
| 26 | 2860.0 | GAS on HAD | turn 6 | left | 2.3 m | sure | Onboards, second 27-31: Gasly passes between turns 6 and 7 on Hadjar's left |
| 26 | 2870.7 | ANT on HAD | 66 m after turn 9 | left | 4.8 m | sure | TSN, second 524-532: Antonelli and Norris are on Hadjar's left |
| 26 | 2872.3 | NOR on HAD | 82 m after turn 9 | left | 2.3 m | sure | TSN, second 528-532: Antonelli and Norris are on Hadjar's left |
| 26 | 2878.0 | ANT on NOR | turn 10 | left | 2.3 m | sure | TSN, second 531-533: after turn 9 Norris is behind Antonelli's right side |
| 28 | 3100.1 | RUS on VER | 490 m before turn 14 | right | 2.3 m | sure | TSN, second 550-552: Russell on the outside before turn 14 |
| 28 | 3106.1 | NOR on ANT | 129 m before turn 14 | left | 2.3 m | sure | TSN, second 550-554: Norris on the inside before turn 14 |
| 28 | 3108.0 | COL on PIA | 366 m before turn 14 | left | 2.3 m | sure | TSN, second 550-554: Colapinto on the inside before turn 14 |
| 28 | 3110.0 | LEC on ANT | turn 14 | right | 2.5 m | fairly | TSN, second 552-556: into turn 14 Leclerc is behind Antonelli's right side |
| 29 | 3125.1 | VER on RUS | turn 1 | left | 2.3 m | sure | TSN, second 563-573: Verstappen attacks on the inside of turn 1, Russell stays ahead |
| 29 | 3126.0 | NOR on ANT | 123 m before turn 1 | left | 2.3 m | sure | TSN, second 570-572: before turn 1 Norris is on Antonelli's left |
| 29 | 3131.3 | VER on RUS | turn 3 | left | 2.6 m | sure | TSN, second 575-577: Verstappen passes on Russell's left after turn 2 |
| 34 | 3610.8 | PIA on GAS | turn 17 | right | 2.4 m | sure | TSN, second 593-595: Piastri on Gasly's right on the pit straight |
| 34 | 3613.0 | RUS on VER | 172 m after turn 17 | right | 2.3 m | sure | TSN, second 591-597: Russell on the outside of turn 1 |
| 34 | 3619.0 | NOR on RUS | turn 2 | left | 2.3 m | sure | TSN, second 603 (Russell's onboard): Norris passes on Russell's left before turn 3 |
| 34 | 3690.0 | NOR on VER | 573 m before turn 14 | right | 2.3 m | sure | Onboards, second 97-100: Norris passes on the Strip on Verstappen's right |
| 34 | 3702.5 | VER on NOR | 357 m before turn 17 | left | 2.3 m | sure | Onboards, second 139-142: Verstappen passes after turn 16 on Norris's left |
| 35 | 3714.0 | HAM on GAS | 189 m before turn 1 | left | 2.3 m | sure | TSN, second 609: Hamilton on the inside of turn 1 |
| 35 | 3718.6 | PIA on ANT | turn 3 | left | 2.4 m | sure | TSN, second 614-617: Piastri on Antonelli's left after turn 2 |
| 35 | 3785.8 | ANT on PIA | 510 m before turn 14 | left | 2.3 m | sure | Radio rewind, second 751-755: on the Strip Antonelli is on Piastri's left |
| 35 | 3789.0 | RUS on NOR | 269 m before turn 14 | left | 2.3 m | sure | Radio rewind, second 751-756: into turn 14 Russell is on the inside of Norris |
| 36 | 3887.0 | ANT on NOR | 289 m before turn 14 | left | 2.3 m | sure | TSN, second 636-638: Antonelli on the inside before turn 14 |
| 36 | 3891.0 | HAM on PIA | turn 14 | left | 2.4 m | sure | TSN, second 637-640: before turn 14 Hamilton is on Piastri's left |
| 37 | 3903.0 | RUS on VER | 88 m after turn 17 | right | 2.3 m | sure | TSN, second 652-656: Russell on the outside from turn 17 to the line |
| 37 | 3904.0 | LEC on HAM | turn 17 | left | 2.5 m | sure | TSN, second 656: Leclerc on the left of Hamilton on the pit straight |
| 37 | 3907.5 | ANT on NOR | 194 m before turn 1 | left | not level in the data | sure | Onboards, second 266-269: before turn 1 Antonelli is on Norris's left |
| 37 | 3910.0 | PIA on NOR | turn 2 | left | 2.3 m | sure | TSN, second 656: Piastri on Norris's left into turn 1 |
| 37 | 3923.0 | VER on RUS | 397 m before turn 5 | left | 2.3 m | sure | TSN, second 673-675: Verstappen passes on Koval Lane, Russell is on his right |
| 38 | 4028.0 | HAM on PIA | 80 m before turn 5 | right | 2.3 m | sure | TSN, second 691-693: Hamilton on the inside of turn 5 |
| 38 | 4040.3 | GAS on LEC | turn 8 | right | 10.6 m | sure | Onboards, second 392: after the Ferraris touch, Gasly (black T-camera) is already past Leclerc and in front of him on the right, on the inside of turn 8 |
| 38 | 4041.5 | COL on LEC | turn 9 | right | 5.8 m | sure | Onboards, seconds 393-394.5: Colapinto (yellow T-camera) beside Leclerc on his right after turn 8 |
| 39 | 4171.8 | ANT on VER | 591 m after turn 13 | left | 2.3 m | sure | Radio rewind, second 827-831: Antonelli passes on the Strip on Verstappen's left |
| 44 | 4583.0 | VER on ANT | 150 m after turn 17 | right | 2.3 m | sure | Radio rewind, second 857-863: Verstappen is on Antonelli's right through turn 17 and along the pits |
| 48 | 4993.7 | RUS on ANT | turn 5 | right | 7.5 m | sure | TSN, second 740-745: Russell dives to the inside of turn 5 |
| 48 | 5008.2 | HAM on RUS | 89 m after turn 5 | left | 3.2 m | sure | Onboards, second 354: after turn 5 a Ferrari passes on Russell's left |
| 49 | 5142.9 | ANT on VER | 403 m before turn 14 | right | 2.3 m | sure | TSN, second 766: Antonelli looks to the outside before turn 14 |
| 49 | 5147.0 | NOR on PIA | 287 m before turn 14 | left | 2.3 m | sure | TSN, second 768-770: Norris on the inside before turn 14 |
| 49 | 5160.8 | NOR on ANT | 136 m before turn 17 | right | 2.6 m | sure | TSN, second 782-785: Norris on the outside before turn 17 |
| 49 | 5162.9 | PIA on ANT | turn 17 | right | 2.4 m | sure | TSN, second 785-788: Piastri also passes on the right |
| 50 | 5221.7 | GAS on ANT | turn 12 | left | 2.9 m | sure | TSN, second 816-822: Gasly on the inside of turn 12 |
| 50 | 5246.0 | ANT on GAS | 90 m before turn 14 | left | 2.3 m | sure | TSN, second 835-841: Antonelli on the inside before turn 14 |
| 50 | 5271.4 | SAI on RUS | 41 m after turn 17 | left | 2.8 m | sure | TSN, second 867-869 (Russell's onboard) and the Williams race report: Sainz on the inside of the last corner |

### Places across the road, read by eye (about 1 m)
| Car | Lap, first t (s) | Metres left (+) or right (-) of the middle, at t | Video second |
|---|---|---|---|
| COL | 38, 4042.2 | -1.2 at 4042.2, +0.0 at 4042.8, +0.4 at 4043.3 | o 393.3-394.5 |
| VER | 1, 2.2 | -4.0 at 2.2, -2.4 at 3.2, +0.6 at 4.2, -2.0 at 5.2, -3.3 at 6.2, +3.4 at 7.2, +5.2 at 8.2 | t 50-57 |
| RUS | 1, 2.2 | +0.8 at 2.2, +1.2 at 3.2, +0.6 at 4.2, -1.6 at 5.2, -4.6 at 6.2, -1.5 at 7.2, +1.2 at 8.2, +0.6 at 9.2, -0.8 at 11.2, +5.0 at 13.2 | t 50-61 |
| NOR | 1, 2.2 | -4.3 at 2.2, -3.8 at 3.2, -1.9 at 4.2, -2.5 at 5.2, -4.5 at 6.2, -3.1 at 7.2, +1.0 at 8.2, -0.3 at 9.2, -2.0 at 11.2, +1.5 at 13.2, -4.6 at 14.2 | t 50-62 |
| HAD | 1, 2.2 | +1.6 at 2.2, +1.9 at 3.2, +3.6 at 4.2, +2.3 at 5.2, +0.7 at 6.2, +0.7 at 7.2, +5.2 at 8.2, +5.5 at 9.2, +5.0 at 11.2, +4.4 at 13.2, +0.3 at 14.2 | t 50-62 |
| LIN | 1, 2.2 | -4.1 at 2.2, -4.2 at 3.2, -3.5 at 4.2, -3.7 at 5.2, -4.8 at 6.2, -5.1 at 7.2, -0.6 at 8.2, -0.5 at 9.2, +1.7 at 11.2 | t 50-59 |
| GAS | 1, 5.2 | +5.4 at 5.2, +4.4 at 6.2, +3.4 at 7.2, +5.1 at 8.2, +3.6 at 9.2 | t 53-57 |
| COL | 1, 4.2 | -1.2 at 4.2, -0.6 at 5.2, -2.9 at 6.2, -4.1 at 7.2, -0.4 at 8.2, -0.3 at 9.2 | t 52-57 |
| ANT | 1, 5.2 | +3.6 at 5.2, +3.0 at 6.2, +0.7 at 7.2, +1.8 at 8.2, +0.9 at 9.2 | t 53-57 |
| LEC | 1, 7.2 | -1.7 at 7.2, -1.4 at 8.2, -1.0 at 9.2 | t 55-57 |
| HAM | 1, 7.2 | -5.5 at 7.2, -4.1 at 8.2, -3.3 at 9.2 | t 55-57 |
| HUL | 1, 7.2 | -1.2 at 7.2, +0.7 at 8.2, +4.8 at 9.2 | t 55-57 |
| BOR | 1, 7.2 | -3.5 at 7.2, -0.6 at 8.2 | t 55-56 |
| PIA | 1, 8.2 | -5.6 at 8.2, -4.5 at 9.2 | t 56-57 |
| VER | 1, 83.9 | -4.8 at 83.9, -5.4 at 85.9 | t 91-94 |
| RUS | 1, 83.9 | -2.7 at 83.9, -3.2 at 85.9, -5.4 at 87.7 | t 91-95 |
| HAD | 1, 83.9 | -4.0 at 83.9, -4.2 at 85.9, -2.7 at 87.7 | t 91-95 |
| NOR | 1, 83.9 | -0.5 at 83.9, -0.7 at 85.9, -3.4 at 87.7 | t 91-95 |
| LIN | 1, 85.9 | -3.2 at 85.9, -4.8 at 87.7 | t 93-95 |
| GAS | 1, 86.9 | -0.4 at 86.9, -0.6 at 87.9 | t 95 |
| COL | 1, 86.9 | -3.0 at 86.9, -3.2 at 87.9 | t 95 |
| LEC | 1, 90.6 | -2.6 at 90.6, -3.2 at 91.6 | t 98-99 |
| HAM | 1, 90.6 | -6.0 at 90.6, -6.0 at 91.6 | t 98-99 |
| HUL | 1, 90.6 | -3.4 at 90.6, -4.2 at 91.6 | t 98-99 |
| SAI | 1, 90.6 | +0.4 at 90.6, -0.8 at 91.6 | t 98-99 |
| RUS | 4, 303.2 | -5.8 at 303.2, -6.2 at 305.0 | t 155-158 |
| HAD | 4, 303.2 | -3.0 at 303.2, -2.6 at 305.0 | t 155-158 |
| VER | 8, 779.5 | -1.9 at 779.5, -1.3 at 781.6 | t 176-180 |
| HAD | 8, 779.5 | -5.3 at 779.5, -5.2 at 781.6 | t 176-180 |
| HAM | 12, 1130.0 | -0.6 at 1130.0, -0.4 at 1131.6, +1.6 at 1132.9, -8.9 at 1134.3, -7.7 at 1135.3, -5.6 at 1136.6 | t 255-263 |
| NOR | 12, 1130.0 | +2.0 at 1130.0, +2.2 at 1131.6, +4.4 at 1132.9, -5.6 at 1134.6, -4.6 at 1135.8, -1.0 at 1137.4 | t 255-263 |
| LEC | 12, 1130.0 | -3.0 at 1130.0, -2.8 at 1131.6, +5.0 at 1133.6, -2.0 at 1135.0, -6.6 at 1136.4 | t 255-263 |

### Off the road: laps deleted by race control
| Lap | Car | Corner | Drawn off the road to the |
|---|---|---|---|
| 12 | HAM | turn 8 | right (seen, TSN 261-263) |
| 8 | HUL | turn 14 | right (estimated) |
| 31 | HAD | turn 14 | right (estimated) |
| 34 | HUL | turn 1 | right (estimated) |
| 39 | STR | turn 17 | left (estimated) |
| 46 | RUS | turn 8 | right (estimated) |
| 46 | SAI | turn 8 | right (estimated) |
| 50 | CAM | turn 14 | right (estimated) |

### Sparks, smoke, lock-ups and dust seen
| Car | What | t (s) | Source |
|---|---|---|---|
| NOR | sparks | 26.2 to 27.2 | t 74 |
| NOR | sparks | 298.6 to 299.6 | t 155, behind Hadjar, car read from the order |
| HAD | sparks | 796.4 to 797.4 | t 199 |
| VER | sparks | 796.2 to 797.2 | t 199 |
| HAM | sparks | 1117.6 to 1118.6 | t 251 |
| COL | sparks | 1177.5 to 1178.6 | o 320 |
| PER | sparks | 1788.0 to 1789.0 | t 339 |
| ALO | sparks | 1788.0 to 1789.0 | t 339 |
| CAM | smoke | 1794.0 to 1795.4 | t 361-362 |
| CAM | dust | 1796.1 to 1797.0 | t 367.3-368 (his tail at the wall) |
| RUS | sparks | 2826.0 to 2827.0 | t 484 |
| HAD | sparks | 2843.0 to 2845.4 | t 505 |
| HAD | sparks | 2857.6 to 2887.0 | t 517-533 and o 37-47, broken front wing dragging on the road |
| GAS | sparks | 2870.2 to 2871.2 | t 531 |
| NOR | sparks | 3103.6 to 3104.6 | t 547 |
| VER | sparks | 3121.0 to 3123.0 | t 567-569 |
| RUS | sparks | 3609.9 to 3611.0 | t 592, Verstappen and Russell level, read as Russell |
| RUS | sparks | 3899.6 to 3900.6 | t 647 |
| HAM | sparks | 4021.4 to 4022.6 | t 690, one of the two Ferraris |
| NOR | sparks | 5161.4 to 5162.8 | t 785-786, one of the two McLarens |
| GAS | sparks | 5243.8 to 5244.8 | t 836-841, Gasly or Antonelli |
| LIN | smoke | 2047.8 to 2050.6 | t 436-440, o 60-64 and 88-90 |
| HAM | smoke | 4038.7 to 4041.0 | t 712-716, o 389.8-391, o 418-421 |
| RUS | lockup | 4994.5 to 4996.9 | t 745-747 |
| VER | dust | 3.0 to 6.0 | t 52-54 |
| RUS | dust | 3.0 to 6.0 | t 52-54 |
| NOR | dust | 3.0 to 6.0 | t 52-54 |
| HAD | dust | 3.0 to 6.0 | t 52-54 |
| VER | dust | 3123.0 to 3126.4 | t 569-572 |
| NOR | dust | 3123.4 to 3126.6 | t 569-572 |
| VER | dust | 3611.2 to 3615.0 | t 593-597 |
| RUS | dust | 3611.2 to 3615.0 | t 593-597 |
| NOR | dust | 5163.2 to 5165.4 | t 787-789 |
| PIA | dust | 5163.2 to 5165.4 | t 787-789 |
