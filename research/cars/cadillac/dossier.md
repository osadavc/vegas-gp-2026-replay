# Cadillac MAC-26, Las Vegas 2026 (Perez 11, Bottas 77)

Numbers with tags and sources: `spec.json`. Photos with sources: `photos/photos.csv`. Artwork: `blender/cars/cadillac/livery/` (built by `make_livery.py`).

## The car as raced
- Chassis MAC-26, Ferrari 067/6 power unit. White car with a one-off Las Vegas livery: a "translucent" circuit-board glow in magenta, violet, blue and amber. Revealed 17 Nov 2026; the normal livery was back in Qatar.
- The FIA sheet for Las Vegas says "No updates for this event" for Cadillac. Last updates: Miami, Canada, Austria (large), Madrid (flap winglet, diffuser fin), Austin.
- **The livery is symmetric.** The asymmetric launch livery was dropped mid-season for a symmetric white one (Austria by most sources, Belgium by one). Left/right differences are small: JIM BEAM on the halo's right arm against 3M and FRONTIERAS on the left, and a round battery sticker on the left of the chassis top. Lettering reads correctly on both sides, so the TWG diamond is at the rear on the left side and at the front on the right side.
- T-camera: black on Perez (race lap 19), fluorescent yellow with black ends on Bottas.

## Do not copy the reveal images
The reveal shows a render model that differs from the race car: nose 85 mm shorter, another front suspension, no cooling slot in the engine cover, five fin steps instead of three, printed wheel rings with green discs, 720 mm tyres. Shapes come from race photos; the reveal is used for artwork detail.

## How the numbers were found
Tags in `spec.json`: 3 measured (regulations), 56 scaled (calibrated photos of the real car), 51 estimated.
1. Pure-side telephoto of the race car (Abu Dhabi, `late_season_side_left_21491.jpg`), solved as a camera: silhouette and side marks. About 12 mm. Points behind the wheels and front endplate are not visible and are tagged estimated.
2. Two Las Vegas track photos of the race car (`race_11_left_high.jpg`, `race_11_rear34_left.jpg`), solved as cameras: panel layout and top marks. About 20 mm.
3. Team 1:1 CAD floor mat photo (`floor_plan_mat.jpg`): the launch car, about 12 mm (it reads the tyres 12 mm per side too wide). Used as scaled only for things that do not change in a season (wheelbase, survival cell, wing spans). Floor, sidepod, nose and engine cover plans from it are tagged estimated.
4. Six reveal images solved together: a model up to 50 mm different from the race car, so its values are tagged estimated.
5. Perez's T-camera (`race2026_top10_onboards`, 221.5 s), solved as a camera: 7 px rms at 1080p. Together with photo 2 it gives the mirrors, the mirror arm, the winglet behind the mirror, the halo marks and the cockpit marks in three dimensions, about 10 to 20 mm. Parts seen on both sides of the car in photo 2 (front wing ends) are solved from the mirrored pair.
6. Race broadcast stills, judged by eye: rear view, driver camera, Perez's stopped car at Turn 14.
The side outlines were projected back onto the side photo and sit on the real edges.
Ride height: the side photo shows the car squatting at speed, so heights read from it are 20 to 26 mm low. The model lifts them by 23.4 mm + 0.002 x, fitted to eleven regulation heights (rms miss 21.7 mm before, 6.3 mm after). `spec.json` keeps the values as read.
Solved photo cameras for the app preview: `measure/cameras.json` (keys high, rear34, side, park, tcam11).

## Things to know when modelling
- Tyre section read from photos: 364 mm front, 437 mm rear. The model uses the shared library tyre (340 and 426) so all cars match.
- Front suspension is pullrod (The Race, PlanetF1 and `race_77_front34.jpg`). Rear: The Race says pushrod after studying photos, PlanetF1's table says pullrod. Pushrod is used.
- Rear flap: conventional type. The leading edge lifts, the hinge is near the trailing edge (x 4005, z 900), driven by one shark-fin pod on the mainplane.
- From behind (`race_11_rear_direct.jpg`): two black channels run back between the white sidepod tails and the engine cover, one exhaust sits in a black central opening, and the endplates taper inwards below the wing. The flap fades red to white to navy through halftone dots, red on the car's left.
- Mirrors: deep D in plan, thin black rim, one broad carbon arm to the chassis and a flat carbon winglet behind. The flat plate and strut on the reveal car are gone.
- Front wing: the main element curls up about 90 mm at its outer end and meets the endplate just below the plate's front corner. Element 3 is almost plain pearl; element 1 carries the stars.
- The halo is white from the front and black on top, with a thin white edge outside the black as far as x 1450. The top-deck louvre panels are blanked in Las Vegas.
- Wheels: plain matte white ring. Front: closed dark dish with a thin yellow-green ring. Rear: open centre with visible spokes. Red hub, yellow nut.

## Uncertain
- Open flap angle: no photo of the open flap found, so the shared default is used.
- Never measured: floor underside, diffuser, inboard suspension points, wing sections, body cross-sections, sidepod plan width on the race car.
- Sidepod undercut depth is read from shading. Floor edge, diffuser and floor-board inner faces are only partly visible.
- Steering wheel: only its lights are visible in the T-camera view. No clear photo found.
- The FIA Austria sheet has a "Beam Wing" line for Cadillac, but the rules allow no beam wing. It is read as the small lower winglets.
- Artwork: the circuit graphic follows the real layout, colours and density, but not every trace. TWG, Core Scientific and the crest are drawn from photos; other marks use the closest installed font. Bottas's travel stickers are simplified.

## Sources
- Car and livery: formula1.com reveal set and trackside photo 2306131639; cadillacf1team.com (/2026-las-vegas, qualifying and race reports); coolhunting.com/culture/a-look-inside-the-cadillac-f1-teams-vegas-livery/; autoevolution; racingnews365
- FIA: https://www.fia.com/system/files/decision-document/2026_las_vegas_grand_prix_-_car_presentation_submissions.pdf and https://www.fia.com/system/files/decision-document/2026_austrian_grand_prix_-_car_presentation_submissions.pdf
- Technical: https://www.the-race.com/formula-1/what-cadillacs-2026-f1-car-has-revealed-gary-anderson/ ; https://www.the-race.com/formula-1/how-each-active-f1-rear-wing-concept-works-gary-anderson-explains/ ; https://www.planetf1.com/f1-tech/push-rod-vs-pull-rod-how-f1-teams-are-shaping-2026-suspension-strategies ; f1technical.net thread 32463; Wikipedia "Cadillac MAC-26"
- Helmets: helmetarchive.com, plus the driver camera and T-camera stills
- Video: `quali2026_highlights` 89-97 s; `race2026_tsn_extended` 356-372 s; `race2026_top10_onboards` 219-236 s
