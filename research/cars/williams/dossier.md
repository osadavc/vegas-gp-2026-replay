# Williams FW48, Las Vegas 2026

Atlassian Williams F1 Team, Mercedes power unit. Alexander Albon #23, Carlos Sainz #55. Sainz went from P20 to P8 and finished on mediums. Albon did not start (team race report).
Frame: mm, x rearward from the front axle, y to the car's left, z up from the ground. Numbers with tags: `spec.json`, written by `blender/cars/williams/shape.py`.
Photos: `photos/photos.csv`.

## How it was measured
- Side: `studio_side_left.jpg` (4096 x 5120 original). The wheel centres give 1.614 mm per pixel for a 3400 mm wheelbase. Scaling by the 18-inch rim instead gives 3418 mm, 0.5 % apart.
  Camera about 34 m away, 1.7 m high; points off the wheel plane were corrected for that.
- Plan: `studio_top.jpg`, 1.657 mm per pixel, camera about 17.5 m above.
- These photos show the launch car. The engine cover and fin were then changed to the late-season shape in `qatar55_side_left.jpg` and the Las Vegas photos.
- Expected error: about 10 mm for outlines seen in both views, 20 to 40 mm for suspension points and for heights of parts seen in one view only. This is my judgement, not a computed fit error.

- As raced: seven Las Vegas photos were solved together as cameras (`measure/solve.py`), then the T-camera of car 55 from the race radio video at 10:20 (`measure/tcam.py`).
  Points seen in two or more of them were triangulated. Two independent cameras place the halo lettering within about 5 mm of each other; the sidepod top agrees only to about 15 mm.

Not measured at all: cross-sections of the bodywork between the outlines, wing sections and angles, floor underside, diffuser, brake ducts, inner suspension points.

## Findings
- **Las Vegas specification:** the team declared no updates to the FIA for Las Vegas or for the United States GP. Its last declared package is the one of the Azerbaijan GP (Baku).
- **Declared updates of the season** (FIA documents): Miami floor, sidepod inlet and outer surfaces, engine cover, mirrors, tailpipe bracket; Canada front brake duct scoop, front suspension
  cladding, tailpipe; Monaco front suspension geometry and cladding, tailpipe; Silverstone new front wing with other profiles and endplates; Spa rear brake duct winglets, floor trim, diffuser;
  Baku floor leading edge, body and corner, tail, front brake duct, rear suspension cladding, rear brake duct.
- **Layout:** pull-rod front, push-rod rear. Three-element front wing, three-element rear wing on two pylons with a dark actuator pod on the centreline.
- **Stance:** the studio car stood nose-down: its floor plane was 36 mm above the ground at the front axle and 88 mm at the rear. This is how it was parked, not how it runs. The model uses the common plane of 32 / 52 mm, and every body height read in the studio is lowered by 4 mm (front axle) to 36 mm (rear axle). Afterwards the rear wing top is at 935 (rule 935), the airbox top at 1017 (hoop 1012) and the measured halo top at 894 (standard halo 891).
- **Sidepod:** wide inlet with the top lip ahead, deep undercut, widest at x 1600 to 1800, gone by about x 2840. Concave channel on top, with about six louvres on race day.
- **As raced, from the solved photos:** engine cover and sidepods wider at the rear than on the launch car; front wing with a long mainplane, S-curved endplates and a round hump on the footplate; one tall board
  (ZOOX, KEEPER, BNY inside) where the launch car had several; a flat cockpit shoulder about 65 mm wide that carries the BARCLAYS strip; Sainz's helmet about 65 mm further forward than the common driver position.
- **Halo with its fairing:** from above it is a pointed wishbone. The outer edges run almost straight from the strut (x 977, y 18) through (1066, 79) and (1149, 166) to (1299, 286); the inner edge peaks at x 1177.
  The strut bows forward by about 75 mm at mid height against a straight line and widens into a web that carries a silver A with ATLASSIAN. The thickness of the web is estimated.
- **Beside the headrest:** flat, nearly upright faces at about x 1488, |y| 163 to 246, z 658 to 775, each with an A and ATLASSIAN on black. In the model they begin at |y| 181, because the cockpit opening is not changed.
- **Rods:** a hooked metal pitot rod at about x -160 up to z 735, and a very thin aerial at x 200 up to z 885. The T-camera housing carries three tapered stubs about 35 mm high.
- **Limit of the front photos:** the two front photos disagree sideways by up to 12 px, so depth read from those two alone can be 100 mm wrong. Depths above come from side or overhead views.
- **T-camera view in the race:** lens at x 1865, y +115, z 1089, looking 18.3 degrees down, 54.5 degrees high field of view. The halo carries kraken, Atlassian Williams, kraken, BNY on the upper face and KEEPER,
  Wilkinson Sword, betway, brillio, ZOOX on the face towards the camera.
- **Race and practice differ:** on race day BNY sat further forward on the nose and the betway mark on the left mirror was turned round. The race version is used.
- **T-camera:** #23 black, #55 fluorescent yellow (photos and race video).
- The drawings in the FIA documents are a generic car shared by several teams. The Miami page shows another render that I could not confirm as the FW48. Neither was used for shape.

## Livery as raced
One-off blue chrome livery, announced 16 November 2026, with exposed carbon. It is not the normal gloss blue.
- **Chrome dark blue:** top of nose and chassis from the Gulf logo back, sidepod shoulders, engine cover, dash panel, headrest. **Black and carbon:** nose tip, nose sides, airbox panel, sidepod channel, lower body,
  halo, floor, boards. **Light blue:** BARCLAYS panel, mirrors, back of the rear flap. **White:** KOMATSU panel, front mainplane, lower endplates.
- White keyline with a thin blue inner edge along the nose. Copper ribbed battery band on the airbox. Two-part silver A on the engine cover, without the word ATLASSIAN.
- Wheels in Las Vegas: a rounded white ring (radius 166 to 209 mm) with purple roulette fields and JACKPOT CITY. Inside it a closed black dish, about 24 mm deep with a yellow tag at the front and about 85 mm deep with a few thin ribs at the rear; orange ring around a dark red nut. The studio car had a wider ring, open rims and six pairs of spokes.
- Helmets: Sainz dark navy with white stripes, blue crown with white KOMATSU, red 55 at the back. Albon white and silver with a blue crown, light-blue visor strip.

## Ten things that make it recognisable
See `recognisable` in `spec.json`. In short: chrome blue over black; white KOMATSU and light-blue BARCLAYS sidepods; copper airbox band; big silver A; white front wing with purple kraken; roulette wheel rings; black
nose tip with a white keyline; two-tone endplates; tall fin.

## Uncertain
- Rear flap opening angle: `qatar55_side_left.jpg` shows the open wing. The leading edge lifts to about 60 mm above the endplates and the trailing edge stays, so the hinge is at the rear. The angle, about 50 degrees, is good to about 10 degrees.
- Exact chrome colour: it changes with the reflections, and the photos are night photos.
- The Baku floor. I found no clear photo of its leading edge or underside.
- The script logo on the nose side, and the small round badge on the chassis top, were not identified.
- A small pod on the left of the airbox was seen on #23 only.
- Whether the two helmets are Las Vegas specials.

## Sources
- Las Vegas photos: https://www.williamsf1.com/articles/c7781871-2273-4bed-bd4c-3d2008a794da/in-photos-our-weekend-in-vegas
- Livery release: https://www.williamsf1.com/articles/edc9edf4-813a-4c14-a5d3-2946b9c9f4e8/atlassian-and-williams-f1-team-light-the-way-forward-with-blue-chrome-las-vegas-livery ,
  gallery https://speedcafe.com/f1-news-2026-las-vegas-grand-prix-williams-aston-martin-livery-new-gallery-pictures-updated/
- Race report: https://www.williamsf1.com/articles/f2271f9d-3d1f-4665-9119-07454914b5c6/report-las-vegas-grand-prix-2026
- Studio photos: https://www.williamsf1.com/galleries/f42571a9-1cee-4ca3-bfa5-497725cebe68/fw48-gallery
- FIA car presentation submissions: https://www.fia.com/system/files/decision-document/2026_las_vegas_grand_prix_-_car_presentation_submissions.pdf and the same document of the Miami, Canadian, Monaco, British,
  Belgian, Azerbaijan and United States GPs
- Active rear wing concepts: https://www.the-race.com/formula-1/how-each-active-f1-rear-wing-concept-works-gary-anderson-explains/
- Race video: `research/video/race2026_radio_rewind.mp4` (618 to 621 s, 1005 to 1021 s), `race2026_tsn_extended.mp4` (870 to 877 s)
