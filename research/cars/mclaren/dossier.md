# McLaren MCL40, Las Vegas 2026

Norris #1 (P2), Piastri #81 (P3, from 17th). Mercedes power unit. Frame: mm, x rearward from the front axle, y to the car's left, z up. All numbers with tags: `spec.json`
(written by `blender/cars/mclaren/shape.py`). Photos: `photos/photos.csv`. Measuring tools: `tools/`.

## How it was measured
The cameras of 8 photos were solved together from wheel rings, tyre edges and 12 body points: S1 `es_side_R_81`, S2 `br_side_R_1_race`, S3 `lv_side_L_81`, S4 `qa_side_R_1`,
T1 `ad_top_81`, T2 `lv_overhead_race_flaps_open`, F1 `lv_front_81`, V7 `lv_front_grid_1`. Fit error 6.6 mm rms at wheelbase 3250. Outlines were then read from the photos on a mm grid.
Tag count: 48 scaled (photo and error named), 5 measured (regulation or published), 75 estimated.
Added on 22 December, evening: points seen in both `ad_top_81` and `es_side_R_81` were triangulated to correct the cockpit side, engine cover and tail. The rays of the points used pass within 1 to 15 mm of each other; points that missed by more were ignored. Scripts: `tools/tri1.py`, `tri2.py`, `tri3.py`, and `halo.py` for the marks on the halo.

Second round, close views: the T-camera of the race video (`race2026_top10_onboards` at 304.1 s, car 81) was solved from the tyres, mirrors, nose, vanishing point and both edges of the halo tube.
Halo plate, mirrors, mirror blades, cockpit hood, steering wheel top and the cockpit-side lettering were then placed with it. The frame alone leaves the lens position open by about 90 mm along the car
(fit cost nearly flat); the front of the camera housing in S1 and the intake lip, which the frame does not show, were used to choose. Mean error on the halo tube 11 px at 1920 wide.

What the photos fix: side outline of nose, chassis top, fin, rear endplate; plan outline of chassis, sidepod, floor edge and front footplate; mirrors; T-camera; wheel rings; flap positions.
What was never measured: cross-sections of the bodywork between those outlines, all wing sections and chords, the lower floor-board slats, halo plan shape, every suspension pickup,
exhaust and crash structure, floor underside and diffuser, front flap open angle (-22 deg).

## Findings
- **Wheelbase 3250**, 150 below the maximum. Reported as about 3250 (Autosport, RacingNews365); my free fit gives 3265. Length about 5290.
- **Rear flap flips over.** Closed: leading edge (3766, 868), trailing edge (3864, 932). Open: lies flat from x 3800 to 3925 at z about 880 with the ETIHAD side up. The trailing edge goes
  up, over and forward, 139 +-5 deg, about an axis at wheelbase + 589, z 888 (+-12). Seen in T2 (open) and T1, S2 (closed). Working principle: The Race.
- **Front wing** (new in Sao Paulo): 3 elements, only the top one moves.
- **Las Vegas upgrades** declared to the FIA: new floor board and floor edge, modified rear floor furniture. Photos show the new board on Norris from FP3 on. Piastri keeps the previous one
  (separate front strip, rear sail with a vertical slot). Each car now has its own board: Piastri's from `lv_side_L_81`, Norris's from `br_side_R_1_race` and `qa_side_R_1`.
  Both boards are in the model file; the livery image of each car hides the other one.
- **Push-rod** front and rear. **T-camera**: #1 fluorescent yellow with black ends, #81 black (race video, `video_both_front.jpg`).
- Flap actuator: a solid black teardrop pod on the centre of the rear mainplane, round nose forward, an orange drop on each flank, linked to the flap. Outline from S2 and S4 (top at 1029 to 1036 mm in both), widths from T2.
  An earlier version of the model had an open hoop here; the photos show no hole. "Beam wing" is only a brace; the rules allow none.
- Parked, the body sits about 22 mm higher over the wheels than at speed.

## Livery as raced
No Las Vegas special. Papaya over anthracite; teal (allwyn) airbox, mirrors and cockpit bands. Partners changed during the season, so positions come from Las Vegas photos; places those do not
show come from Qatar, Sao Paulo and Abu Dhabi and are marked in `blender/cars/mclaren/livery/_draw.py`. Differences found: airbox reads "allwyn" in Las Vegas, "all win" in Qatar and Sao Paulo;
front mainplane JACK DANIEL'S in Las Vegas, DEWALT in Abu Dhabi; lower flank intel in Las Vegas, CISCO in Qatar.
Wheels: rainbow ring (Gemini) 407 mm front, 395 mm rear, fluorescent yellow ring 124 to 170 mm around the nut.
Helmets: Norris gloss black with gold filigree, gold "1" on top. Piastri dark silver and black, rainbow star on top. Both: OKX chequer, Monster, teal visor strip.

## Ten things that make it recognisable
Papaya nose and shoulders over black; teal airbox; rainbow wheel rings with a yellow centre; black wave of the engine cover with Gemini star and Mastercard circles; Mastercard circles
across the front flaps; short car with wide pods running to a sharp tail; orange tail flash; squared orange fin tip; orange-over-black rear endplates; flap that flips and shows ETIHAD.

## Sources
- mclaren.com: Las Vegas race, qualifying and practice reports, "How the MCL40 has evolved", technical specification page
- FIA: https://www.fia.com/system/files/decision-document/2026_las_vegas_grand_prix_-_car_presentation_submissions.pdf (page 2). Its car drawing is generic and was not used.
- autosport.com 10845890 (wheelbase), 10872158 (Sao Paulo front wing); racingnews365.com (wheelbase)
- the-race.com: "McLaren 2027 F1 front wing breaks cover in Brazil", "How each active F1 rear wing concept works"
- Autosport / Motorsport Images galleries; official F1 race video in `research/video/`

## Uncertain
Floor underside and diffuser; rear suspension pickups; chassis underside; front flap angle; lower edge of the front endplate; lower half of the rear endplates in y.
