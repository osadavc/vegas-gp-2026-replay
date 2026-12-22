# Mercedes W17 in the Las Vegas 2026 specification

Cars: George Russell 63, Kimi Antonelli 12. All numbers with their tags are in `spec.json`; pictures and links are in `photos/photos.csv`; the camera fits are in `measure/`.
Frame: x rearward from the front axle, y left, z up, in mm.

## How the car was measured
Pinhole cameras were fitted to eight pictures by using the regulation tyres (705 x 280, 710 x 375) and a 3400 mm wheelbase as the ruler. Remaining error, in picture pixels (rms):
`lv_01` right side 1.0, `zan_01` right side 0.6, `suz_01` left side 1.6, `launch_02` plan 1.4, `lv_20` plan 2.8, `launch_01` side 2.7, `lv_02` left side 4.0, `launch_03` front 9.6.
In practice: about 8 mm along the car, 5 mm in height, 15 mm in plan, 25 mm for anything that only the front view shows.
The onboard camera (`q2026_antonelli_onboard`, 60 s) was fitted as well: lens at x 1866, y 93 (left of centre), z 1061, pitch -17.4, vertical field 50.1 degrees. Error 4.8 px at 1280 wide when lens distortion and an off-centre picture are allowed, so it is good for placing artwork, not for measuring.
The app has a plain camera without those two, so its best lens is a little different: x 1878, y 95, z 1069, pitch -17.0, field 50.2 degrees, error 15.4 px (the library default gave 27.8). Features were read in the frame at 60 s; the halo sits in the same place, within 1 px, in the frames at 19 and 40 s.
Wheelbase check (`measure/wbt.py`): five side views were refitted with it set from 3200 to 3450. 3250 fits 2.8 to 4.1 times worse than 3400; wheel spacing against tyre height gives 3337 to 3448.

## Published figures
| Item | Value | Source |
|---|---|---|
| Wheelbase | 3400 mm maximum | 2026 technical regulations (`research/cars/regs/regs2026.md`) |
| Width / height | 1900 / 970 mm | mercedesamgf1.com car page |
| Length | under 5505 mm (we read 5400) | mercedesamgf1.com; photographs |
| Suspension | push-rod front and rear | mercedesamgf1.com |
| Wheels, brakes | OZ, Brembo | mercedesamgf1.com |

## Shape
- Nose: narrow round tip at x -1244, long flat silver top, black flanks. Three-element front wing; only the rearmost element moves. Endplates lean outwards at the top and stand on a wide S-shaped footplate.
- Sidepods: upper lip well ahead of the opening, steep ramp down to a teal edge, broad shoulder beside the driver, ten small louvres on the shoulder, narrow spine.
- Engine cover: long plain fin that ends at x 3264. Teal-lipped airbox with a T-camera on a wide foot.
- Floor board: tall front post and an open window above the Signify panel, two slats under it.
- Rear wing: spoon main plane, two-part moving flap, twin pillars, actuator pod on the centreline above the main plane.
- Active aero: the rear flap opens like the 2011-2025 DRS, with the leading edge lifting. Hinge line at about x wheelbase + 640, z 912; opening about 32 degrees. Front flap about 19 degrees. The direction is certain (video, `rw_open_closed`), the angles and hinge line are estimates.

## Las Vegas specification
FIA car presentation submissions for the event list: winglet devices removed from the rear wing, trimmed rear mirror stay, rear corner winglets, narrower rear exit of the engine cover. No new floor was declared.

## Livery
Gloss black, metallic satin silver (nose top, cockpit sides, pod ramp slashes), Petronas teal. How to recognise it:
1. silver nose top bounded by a thin teal line;
2. teal band sweeping down the sidepod with white PETRONAS under it;
3. five leaning silver slashes on the black pod shoulder;
4. field of white three-pointed stars on the engine cover;
5. long plain black fin without a number;
6. teal lip on the airbox;
7. outlined black race number on the silver nose;
8. teal mirrors;
9. CROWDSTRIKE rear wing with a pod above the main plane;
10. black T-camera for 63, yellow for 12.

Onboard view: teal front edge on the halo, CROWDSTRIKE then Snapdragon behind it, INEOS on both sides, Marriott Bonvoy on the left tube, Vercel on the right tube, TeamViewer on both silver cockpit sides, Signify on the black cockpit rim, nu on the carbon mirror fairings.
Helmets: Russell has a white crown disc with blue Muse, a blue ring and a white SOLERA ring. Antonelli has a black crown disc with blue and white Muse, and a white ring between thin red lines. Russell wears a teal suit, Antonelli a white one.

## What is uncertain
- Never measured: underfloor, diffuser, hidden suspension points, wing section thickness and camber, inlet interiors, brake ducts.
- Suspension arm positions are judged from front and plan views (about 25 mm).
- Colours were matched by eye to night video and photographs. No paint codes were found. The teal is set against the onboard video in the app; still photographs show it bluer.
- The G42 marks on the cockpit shoulder sit about 25 mm further out than in `lv_13`, so that each lies on one surface. The headrest pad is 40 mm wide by estimate.
- Same-angle comparisons are in `compare/`. `front34_lv13` and `rear34_lv09` use cameras fitted to 7.9 and 4.0 px at 1100 wide.
- Backs of both helmets and all small print are approximate.
- The mirror and floor-board shapes are the least certain visible parts (15 to 25 mm).

## Other sources read
FIA submissions: https://www.fia.com/system/files/decision-document/2026_las_vegas_grand_prix_-_car_presentation_submissions.pdf. Background reading: formula1.com, the-race.com, gpblog.com, racingnews365.com (October upgrades), planetf1.com and hypebeast.com (helmets), es.motorsport.com, Wikimedia Commons.
One Autosport gallery page refused automated access (HTTP 403); that site was not used further.
