# Red Bull Racing RB22, Las Vegas 2026 (Verstappen 3, Hadjar 6)

Frame: design frame, mm. x rearward from the front axle, y left, z up from the ground. Numbers: `spec.json`. Photos: `photos.csv`. Method: `measure/`.

## How far to trust the numbers

| Tag | Values | Meaning |
|---|---|---|
| measured | 1 | a rule or published figure |
| scaled | 16 | every number read from a solved photo, with photo and error |
| estimated | 83 | the rest; in 40 of these some points were read (`read` says which), the others filled by eye |

- Eight Las Vegas photos were solved together as cameras (`ba.py`). Landmark errors (1 sigma): x 14-48, y 3-19, z 5-27, except the tail end of the engine cover, whose height is barely constrained (195).
- The solve was started from assumed values, some tight. The rear endplate y 572 and front footplate y 897 came from the rule limits, so the photos agree with them but do not prove them. The wheelbase, 3395, started from 3390 +-15 and is not independent either. No published wheelbase was found.
- Wheelbase test (`wheelbase_test.json`): with no assumption the photos give 3414.6 +-4.7, the same from starts at 3250, 3390 and 3500; leaving out one photo at a time moves it between 3407 and 3484. The legal maximum is 3400, so the solve reads long and cannot settle the value. 3395 stays an estimate.
- Side photo pitch: the cover and fin top line read 9-18 above the rule line and parallel to it, so heights and lettering from that photo are turned back by 0-17 (x 1000 to 3245). This assumes the car sits on the rule line there.
- Rear wing: built 10 lower than first read, because its lip stood above the 935 rule height.
- Front wing: leading edge and footplate front edge traced in two photos (`m9.py`), z +-8. The mainplane is set nose-up enough to hide its upper face from the front, as in the photo; that angle is a fit by eye.
- A value read from one photo needs an assumed depth. Those errors leave out the assumption.
- `audit.py` compares the built surface with the points read. Median distance: engine cover 4-7 mm, right sidepod 6-8, left sidepod 20 (max 51), engine cover flank 11 (max 29), shoulder crest 18 (max 30), nose half width 16 (max 28). The left sidepod reads 20-40 mm wider than the right; the car is taken as symmetric and follows the right side, which has three photos.
- The nose top line and the spine were entered from the readings, so their near-zero distances show a faithful build, not accuracy.

**Never measured:** underfloor, keel, plank, diffuser and fences; rear suspension; floor plan width (set inside the rule limit); undercut depth and the bodywork behind x 2620; wing chords, angles and sections, and the second front wing element; suspension arm x positions; ducts, cockpit interior and seat; ride height; wheel dish (blade count and depths by eye); front footplate behind its front edge; underside of the nose. The clear deflectors on both helmets are seen in photos but not built.

## Car

- Chassis RB22, power unit Red Bull Ford DM01. No special Las Vegas livery (GPFans NL).
- Las Vegas update: front wing dive-plane lowered and shortened. Azerbaijan: new floor, diffuser, sidepod split line, cooling louvres, mirrors and a halo vane; the last large package, so Baku photos show the Las Vegas body. Singapore: front wing endplate and flaps, larger rear wheel exit duct. Austin: extra vane on the footplate, for evaluation. Source: FIA car presentation documents.
- The outer shoulder of the sidepod is a sharp crest. It stays wide (y 620-680) while it falls to the floor at x 2614. Inside it runs a deep gully, and the wall carrying "Red Bull" stands in that gully, visible down to z 354. Both sides of the car show this in separate photos.
- The nose tip is blunt, about 250 wide, yellow down to z 256-270 with a black chin below. The halo carries mirror stays, and a flat shelf closes the body beside the cockpit.
- Rain light (qualifying photo): flat neon plate with a round opening, a ring of small clear lights on black, dark middle. The size, 130 x 164, is by eye.
- Halo and helmet place the cockpit datum at xc 1690. The library default is 1780.
- Front suspension: push-rod, seen head-on. Rear: push-rod according to press reports only.

## Moving wings

- Rear flap: rolls over its trailing edge about a line at x 3964, z 927. Opens by 150 +-10 degrees. One axis explains both the closed photos and the open overhead photo. Press figures range from 110 to 160.
- Front flap: the VISA element drops about 25 +-8 degrees. Seen in the qualifying video, with a rough angle.

## Drivers

- T-camera: black on 3, neon yellow on 6 (qualifying video).
- Verstappen's helmet: blue glitter, silver lion on the crown, Red Bull on yellow side discs, white Mobil 1 patches either side of ORACLE.
- Hadjar's helmet: yellow-lime crown with a dark speckled 6 that reads upright from behind, silver line and purple band around it, graphite glitter sides.
- Hadjar's front wing collapsed around lap 26 and he pitted for a nose. Result: 14th on the road, 0.1 s ahead of Lawson, then a 10 second penalty after the race for slowing too much behind the safety car, so 15th in the final result (`race.json`).
- Lawson drove car 6 at the Dutch GP, so those two photos are used for shape only.

## Livery

- Deep metallic blue with small darker diamonds, yellow nose and airbox, red bull with a white outline, bare carbon below. Colours were sampled from photos by eye under floodlights: yellow and blue shift with exposure between photos and broadcast.
- The hind legs of the bull below z 690 are hidden by the rear tyre in every photo and are drawn by estimate.
- Esso logos on the August and October photos are not on the Las Vegas car.

## Recognise it by

Yellow nose tip; red bull over blue and yellow; ORACLE down the sidepod; red "Red Bull" with a white outline; wide shoulder falling to the floor; flip-over rear flap with Gate and ORACLE; Mobil 1 on blue endplates; neon yellow rear light frame; black wheels with Gate rings and neon hubs; wavy front wing with rolled footplates.

## Sources

- FIA car presentation documents 2026: [Las Vegas](https://www.fia.com/system/files/decision-document/2026_las_vegas_grand_prix_-_car_presentation_submissions.pdf), [Austin](https://www.fia.com/system/files/decision-document/2026_united_states_grand_prix_-_car_presentation_submissions.pdf), [Singapore](https://www.fia.com/system/files/decision-document/2026_singapore_grand_prix_-_car_presentation_submissions.pdf), [Azerbaijan](https://www.fia.com/system/files/decision-document/2026_azerbaijan_grand_prix_-_car_presentation_submissions.pdf). Their car drawing is generic and was not used.
- Video: [qualifying highlights](https://www.youtube.com/watch?v=jiBlTDJ-mFw), [top 10 onboards](https://www.youtube.com/watch?v=AEPr1TWEKhw), [Verstappen helmet camera](https://www.youtube.com/watch?v=z9M-aOK32BU), [TSN extended highlights](https://www.youtube.com/watch?v=PAvR4CCvbPg), [race highlights](https://www.youtube.com/watch?v=Vyk_6bNm7lo), [radio rewind](https://www.youtube.com/watch?v=eRZpErDPLa4).
- Photos: 29, listed in `photos.csv`. Rules: `research/cars/regs/regs2026.json`.
- Not used because the sites refused automated access: autosport.com, motorsport.com, scuderiafans.com, racer.com and others.
