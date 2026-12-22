# Racing Bulls VCARB 03, Las Vegas Grand Prix, 19-21 November 2026

Cars: **30 Liam Lawson** (yellow T-camera) and **41 Arvid Lindblad** (black T-camera). Power unit: Red Bull Ford DM01.
Numbers with their tags: `spec.json`. Photos: `photos/photos.csv`. Fitted cameras: `cams.json` (model in `blender/cars/racingbulls/shot.py`).

## Livery in Las Vegas
- No one-off livery: the season livery, white with navy, Red Bull yellow engine cover and nose, red bulls.
- Las Vegas carried **CONFLUENT** on the sidepod deck and cockpit area. Qatar, one week later, carried "alinma" there. The Qatar side photo is used for shape only.
- T-camera: 30 is yellow with black ends, 41 is black. `docs/CONTRACTS.md` expects black on a team's first car, so the manifest sets it per driver.
- Halo, read from behind: NEFT VODKA, HUGO, VISA, Ford RACING (centre), Cash App, HUGO, NEFT VODKA. Front: XMTRADING, Red Bull, XMTRADING. Outer sides: yugo.com.
- Mirrors: THREATLOCKER with a green, white and red stripe; hahnair on the front.
- 41 numerals: block italic, open "4", plain bar "1". Red with a white outline on the fin, navy on the nose. Only 30 has the kiwi badge and the New Zealand flag.
- Paint: satin gloss. Black areas: satin black or bare carbon.

## Shape
- Wheelbase at the 3400 mm limit; the side photo gives the same within 30 mm.
- Inlet: thin upper lip far forward ("overbite"), swept back in plan, over a deep black undercut. The sidepod slopes to a leaf-shaped point at x 2592, with a black gutter inboard.
- Airbox: raked opening split by two dark V struts. A dark duct block sits on its left side.
- Front wing: three elements. The upper flap was trimmed for Las Vegas, with a scalloped trailing edge. Side plates: white with a navy top, arched footplate, short diveplane, vertical fence.
- Rear wing: two pylons, capsule pod on the centreline, red light strips at the back of the endplates.
- **Rear flap**: flip-over type ("Macarena"). It turns first through a steeper angle and then over, opposite to Ferrari. In qualifying video the open flap lies flat above the endplates (x 3950-4090, z 942-995), black face with the green Cash App square up.

## Helmets
- 30: pink with paler swirls, white crown with a black silver fern and four red stars, black panel with VISA, white 30 at the back.
- 41: Las Vegas one-off, glitter silver crown with navy filigree, orange-red panels, large orange 41 on the crown and at the back, Swedish and Indian flags.

## Race
Lindblad started fifth and retired after spinning behind the safety car. Lawson started from the pit lane and finished 15th.

## Uncertain
- **Rear flap angle.** Press reports give about 160 or about 225 degrees. 132 is solved from the closed and open positions; the sense is from the same reports and video.
- Underfloor, diffuser, brake ducts, inboard suspension points and the lower inlet lip are black in every photo: estimated.
- Colours come from floodlit photos that are partly clipped. Expect errors of a few percent.
- Right-side marks of 41 at Las Vegas were not seen in full and are assumed to match 30.

## Sources
- Photos: Speedcafe, Grande Premio, Velocity News, RaceFans, Dive-Bomb, Helmet Archive, Wikimedia Commons, SomersF1. Exact links are in `photos/photos.csv`.
- Video: `research/video/` (`quali2026_highlights`, `race2026_radio_rewind`), see `docs/VIDEO.md`.
- FIA upgrade list: https://www.fia.com/system/files/decision-document/2026_las_vegas_grand_prix_-_car_presentation_submissions.pdf
- Technical: https://somersf1.substack.com/p/mclaren-mercedes-red-bull-and-racing, https://somersf1.substack.com/p/racing-bulls-pile-on-the-pressure, https://somersf1.substack.com/p/williams-and-racing-bulls-head-to, https://somersf1.substack.com/p/all-the-small-things-mexico-edition, https://somersf1.substack.com/p/racing-bulls-to-join-the-macarena, https://somersf1.substack.com/p/2026-las-vegas-grand-prix-document
- Helmet 41: https://helmetarchive.com/f1/2026/arvid-lindblad-las-vegas/
- Chassis: https://en.wikipedia.org/wiki/Racing_Bulls_VCARB_03

## Corrections made while modelling (22 December)

- Race trim has no black duct beside the airbox. It shows in the Thursday practice photos only, so the model leaves it out.
- The halo carries no CONFLUENT mark (cockpit photo lv_15). VISA, HUGO, NEFT and Cash App run along the arms, not across them.
- Triangulated nose marks (top + left photo, gap 3 to 6 mm): Ford (-1132, 258), front edge of the yellow (-1178, 266), crest (-1218, 219). The front photo alone reads 45 to 65 mm higher; the car was probably pitched up, so it was not used for nose heights.
- Nose camera pods: about 170 x 90 mm at x -352, y +-216, z 442.
- The 132 degree open rear flap, rendered through the camera of the qualifying still (quali highlights, 0:50), lies on the flap in the picture, tips included. The centre pod does not rise above the open flap, so its top is set to z 990 although the Qatar photo reads about 1004.
- Camera `v50` in cams.json is now the same view from a finite 80 m (the first fit had run to a near-infinite distance).
