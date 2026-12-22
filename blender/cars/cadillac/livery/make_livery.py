"""Builds every Cadillac MAC-26 Las Vegas livery SVG in the layout of blender/lib/README.md. 1 unit = 1 mm, design frame.
Run: uv run --with fonttools python make_livery.py [out folder]. Positions come from research/cars/cadillac/spec.json
and the calibrated photos listed in research/cars/cadillac/dossier.md."""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from marks import *
import cover
LIFT = (23.4, .002)   # ride height: photos show the car squatting at speed. z in the car = z drawn here + LIFT[0] + LIFT[1]*x (see build.py)
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.abspath(__file__))
W0, CB, CB2 = '#eef0f5', '#0e0f12', '#111316'
def save(name, vb, body, desc, defs=''):
    x, y, w, h = vb; k = 1 if '_L' in name[:12] else -1; view = name.split('.')[0]
    if view in ('side_L', 'side_R', 'endplates_L', 'endplates_R'): body = f'<g transform="matrix(1 {-k*LIFT[1]} 0 1 0 {-LIFT[0]})">{body}</g>'
    elif view in ('front', 'rear'): body = f'<g transform="translate(0 {-(LIFT[0] + LIFT[1]*(1500 if view == "front" else 4000)):.1f})">{body}</g>'
    open(os.path.join(OUT, name), 'w').write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{x} {y} {w} {h}" width="{w}mm" height="{h}mm"><title>Cadillac MAC-26, Las Vegas 2026: {name}</title><desc>{desc}</desc><defs>{DEFS}{cover.DEFS}{TWILL('wv', '#0c0d10', '#1f2227')}{defs}</defs>{body}</svg>')
TWILL = lambda i, a, b, w=14: f'<pattern id="{i}" width="{w}" height="{w}" patternUnits="userSpaceOnUse"><rect width="{w}" height="{w}" fill="{a}"/><path d="M0 {w/2}L{w/2} 0H{w}L0 {w}ZM{w/2} {w}L{w} {w/2}V{w}Z" fill="{b}"/></pattern>'      # visible carbon weave
def clip(i, p): return f'<clipPath id="{i}"><polygon points="' + ' '.join('%.1f,%.1f' % q for q in p) + '"/></clipPath>'
bold = lambda s, w, c=K: f'<g stroke="{c}" stroke-width="{w}" stroke-linejoin="round">{s}</g>'
G = lambda i, s, a='': f'<g id="{i}" {a}>{s}</g>'

# ------------------------------------------------------------------ side views
WHITE = [(-1310,229),(-1230,236),(-1180,262),(-1101,304),(-962,368),(-778,413),(-655,452),(-502,491),(-425,513),(112,603),(204,625),(311,632),(571,640),(742,644),(945,640),(1160,623),(1369,630),(1492,658),(1545,712),(1640,745),(1808,800),(1811,967),(1823,979),(2028,982),(2249,982),(2328,974),(2470,940),(2627,883),(2785,812),(2943,747),(3100,670),(3202,615),(3363,600),(3363,560),(3100,470),(2900,392),(2746,341),(2561,415),(2339,494),(2224,542),(2057,586),(1900,610),(1406,611),(1206,592),(1099,584),(1000,562),(885,546),(885,520),(416,520),(335,512),(400,562),(202,560),(20,540),(-200,520),(-412,485),(-595,430),(-764,383),(-948,325),(-1209,226)]
LEAF = [(1099,584),(1206,590),(1400,600),(1514,597),(1733,565),(1946,512),(2154,459),(2356,399),(2577,350),(2776,322),(2892,356),(2872,320),(2717,238),(2580,196),(2360,190),(2157,201),(1950,227),(1737,279),(1534,366),(1424,429),(1326,478),(1205,553)]
DECK = [(1406,611),(1900,610),(2057,586),(2224,542),(2339,494),(2561,415),(2746,341),(2892,356),(2776,322),(2577,350),(2356,399),(2154,459),(1946,512),(1733,565),(1514,597)]
LOWER = [(-1209,223),(-948,325),(-764,383),(-595,430),(-412,485),(-200,520),(202,560),(400,562),(335,512),(416,520),(885,520),(885,546),(1099,584),(1205,553),(1326,478),(1424,429),(1534,366),(1737,279),(1950,227),(2157,201),(2360,190),(2580,196),(2717,238),(2872,320),(3000,300),(3060,110),(2813,66),(1430,62),(900,60),(640,165),(576,289),(264,285),(-117,276),(-293,307),(-437,313),(-649,297),(-858,261),(-993,208),(-1101,205),(-1239,167),(-1301,205)]
FIN = [(2265,981),(2474,967),(2474,951),(2671,934),(2671,910),(2929,893),(2930,865),(3244,828),(3292,674),(3350,540),(3202,615),(3100,670),(2943,747),(2785,812),(2627,883),(2470,940),(2328,974)]
BOX = {'L': (-1300, -1200, 5700, 1200), 'R': (-4400, -1200, 5700, 1200)}
BOARD = [(642,467),(1005,468),(1040,425),(1108,381),(1395,240),(1439,170),(642,163)]
SLOT = [(2622,723),(2600,723),(2572,640),(2560,520),(2587,517),(2598,600)]
# left: the traced decal in place. right: the same decal, level, turned to run downhill towards the back; it reads from the back to the front
SIDE_TWG = {False: g(twg_side(), 'matrix(.5 0 0 .5 1550 -570)'), True: g(twg(560, 172), 'matrix(.974 -.2285 .2285 .974 -2400 -385)') + g(diamond(182, 162), 'matrix(.974 -.2285 .2285 .974 -1838 -513)')}
PX = lambda L, f: [(*f(x, y), rx, ry, c, k) for x, y, rx, ry, c, k in L]                      # clouds read from the high race photo, crop pixels to mm
SCRIPT = PX([(120, 780, 80, 20, '8c4a5c', .5), (230, 740, 90, 22, 'b99aa6', .8), (330, 700, 60, 18, '9a6a74', .8), (470, 795, 60, 15, '33103c', .85), (560, 775, 62, 18, 'e01890', 1), (640, 740, 70, 18, 'c8148a', .7), (740, 720, 80, 24, 'd9a0c8', .8), (860, 760, 42, 18, 'c01078', .9), (800, 805, 130, 9, '8a60e8', .7), (960, 790, 90, 18, '9a6a74', .75), (1080, 820, 90, 14, 'e6a6d4', .9), (1100, 806, 80, 6, '6038d8', .6), (1010, 740, 90, 20, '8a90e0', .5)], lambda x, y: (.467*x + 260, -(631 - .573*(y-740) - .017*(x-20) - 24) + 24))
leaf = lambda px, dv: (1550 + (px-120)*.735, -(475 - max(0, min(870, 260+(px-120)*.735) - 260)*.235 - max(0, (px-950)*.735)*.13) + dv*1.15)
POD = [(x, y, rx, ry*1.65, c, k) for x, y, rx, ry, c, k in PX([(880, -58, 230, 14, 'c3cfdb', .8), (1300, 10, 110, 26, 'cdd8e4', .9), (20, 0, 90, 44, 'ffe27a', .85), (30, -20, 80, 24, 'dfe4a0', .7), (140, 25, 46, 34, 'f5a070', .95), (180, -10, 46, 36, 'c8148a', .55), (250, 15, 60, 38, '8a60e8', .75), (300, -30, 80, 24, 'd9a0c8', .9), (420, 5, 62, 44, 'a50f72', .9), (480, 30, 54, 36, '6038d8', .7), (560, -5, 56, 48, 'c01078', 1), (620, -35, 76, 20, '9a6a74', .8), (660, 20, 72, 38, '33103c', .95), (700, 5, 86, 30, 'e01890', 1), (760, 45, 66, 20, 'f045a8', 1), (830, 5, 60, 32, '8a1a50', .95), (900, 15, 46, 32, '33103c', .95), (960, 15, 50, 28, 'c8148a', .95), (1000, -8, 50, 24, '5a2a6a', .9), (1060, -5, 72, 24, '9a50e0', .85), (1085, 22, 66, 20, 'f045a8', .9), (1160, 12, 86, 24, 'e6a6d4', .95), (1210, 28, 90, 12, '8a90e0', .8), (1010, -52, 70, 20, 'ffe27a', .7)], leaf)]
def side(R):
    m = (lambda p: [(-x if R else x, -z) for x, z in p])
    def at(x0, zt, w, h, s, slope=0):       # box from the front end x0 to x0+w; slope = mm down per mm rearward
        return g(s, f'matrix(1 {-slope if R else slope} 0 1 {-(x0+w) if R else x0} {-(zt-slope*w) if R else -zt})')
    def art(x0, zt, w, h, s): return g(s, f'matrix({-1 if R else 1} 0 0 1 {-x0 if R else x0} {-zt})')
    t = 'R' if R else 'L'
    defs = clip('cw'+t, m(WHITE)) + clip('cl'+t, m(LEAF)) + f'<linearGradient id="sc" x1="0" x2="1"><stop offset="0" stop-color="#d9dce8"/><stop offset=".35" stop-color="#f0c4dc"/><stop offset=".7" stop-color="#c9bfe6"/><stop offset="1" stop-color="#ffffff"/></linearGradient>'
    b = G('carbon', f'<rect x="{BOX[t][0]}" y="-1200" width="5700" height="1200" fill="{CB}"/>' + poly(m(LOWER), 'url(#wv)') + poly(m(DECK), CB2))
    up = [(x, z) for x, z in WHITE[:WHITE.index((3363,600))+1]]
    b += G('white', poly(m([(x, z+70) for x, z in up] + [(3420, 640)] + WHITE[len(up)-1:]), W0) + poly(m(LEAF), W0))
    b += G('graphic', f'<g clip-path="url(#cw{t})">' + g(cover.scene(21, SCRIPT, 12, 4., 3), 'scale(-1 1)' if R else '') + '</g>' + f'<g clip-path="url(#cl{t})">' + g(cover.scene(33, POD, 60, 4.2, 14, [(1880, -395, 260, 7), (1720, -470, 200, 6), (2100, -330, 200, 6)]), 'scale(-1 1)' if R else '') + '</g>')
    lines = ''.join(line(m(p), '#8b909c', 2.2) for p in ([(1535,592),(1535,250)], [(100,600),(100,548)], [(310,632),(310,560)]))
    b += G('panel_lines', lines)
    mk = SIDE_TWG[R] + at(1862, 941, 475, 62, frontieras(475, 62), .015)
    mk += at(388, 627, 466, 99, script(466, 99, '#ffffff', 'stroke="#c9a3c4" stroke-width="1.6" paint-order="stroke"')) + at(640, 487, 246, 92, claro(246, 92))
    mk += at(2976, 830, 256, 103, crest(256, 103, '#ffffff')) + at(-502, 430, 150, 93, fia(150))
    b += G('marks', mk)
    save(f'side_{t}.board_{t}.svg', BOX[t], f'<rect x="{BOX[t][0]}" y="-1200" width="5700" height="1200" fill="url(#wv)"/>' + poly(m([(645,336),(668,336),(668,291),(645,291)]), '#8f949b') + at(688, 396, 238, 186, jimbeam(238, 186)) + at(1122, 238, 158, 47, twggm(158, 47)), 'Floor board outer face: bare carbon with white marks.')
    save(f'side_{t}.fin.svg', BOX[t], poly(m([(2200,1050),(3400,1050),(3400,500),(2200,500)]), CB) + at(2976, 830, 256, 103, crest(256, 103, '#ffffff')), 'Shark fin: bare carbon with the white crest.')
    save(f'side_{t}.halo.svg', BOX[t], poly(m([(1522,1000),(1506,827),(1476,782),(1440,560),(1960,560),(1960,1000)]), CB) + poly(m([(690,737),(980,737),(980,560),(690,560)]), CB) + at(875, 774, 72, 28, crest(72, 28, K)), 'Halo: white outside down to x 1450, carbon behind it; carbon shroud with the crest above it at the front foot.')
    save(f'side_{t}.mirror_*.svg', BOX[t], f'<rect x="{BOX[t][0]}" y="-1200" width="5700" height="1200" fill="{W0}"/>', 'Mirror housings: white.')
    save(f'side_{t}.fw_diveplane_*.svg', BOX[t], f'<rect x="{BOX[t][0]}" y="-1200" width="5700" height="1200" fill="{CB}"/>', 'Dive plane: bare carbon.')
    ring = lambda x, z: f'<circle cx="{-x if R else x}" cy="{-z}" r="17" fill="none" stroke="#d9f21a" stroke-width="9"/>'
    b += G('jack_rings', ring(-115, 512) + ring(-80, 330)) + G('warning', poly(m([(1833,962),(1857,962),(1845,985)]), '#f4dc1c'))
    save(f'side_{t}.svg', BOX[t], b, ('Right' if R else 'Left') + ' side. The graphic is mirrored between sides, lettering is not. White: pearl satin; carbon: bare twill.', defs)

# ------------------------------------------------------------------ top view: svg x = x, svg y = y (seen from above: the car's left is at the bottom)
HALF = [(-1298,0),(-1290,45),(-1270,75),(-1235,100),(-1100,112),(-1000,119),(-800,128),(-300,134),(-102,140),(99,156),(310,176),(500,196),(655,216),(900,245),(1020,300),(1114,551),(1164,608),(1289,658),(1414,681),(1615,688),(2040,625),(2290,588),(2415,563),(2540,513),(2665,425),(2790,310),(2892,430)]
WHITE_T = HALF[:15] + [(1020,300),(1114,551),(1164,608),(1289,658),(1414,681),(1615,688),(2040,625),(2290,588),(2415,563),(2540,513),(2665,440),(2800,352),(3000,297),(3200,245),(3363,190)]
DECK_T = [(1549,366),(1629,362),(1701,369),(1779,377),(1879,389),(2063,404),(2295,402),(2530,362),(2791,297),(2871,328),(2858,346),(2646,400),(2409,488),(2175,551),(1942,592),(1854,596),(1773,609),(1695,617),(1623,618),(1549,604)]
NOSE = PX([(420, 215, 170, 46, 'c3cfdb', .95), (620, 520, 200, 44, 'cdd8e4', .95), (1010, 490, 130, 44, 'c3cfdb', .8), (1200, 130, 130, 40, 'cdd8e4', .6), (230, 330, 50, 36, 'd9a0c8', .85), (420, 240, 90, 17, '9a6a74', .85), (300, 280, 46, 12, 'f3c2e2', .8), (330, 330, 62, 26, 'c01078', 1), (560, 300, 90, 32, 'e01890', 1), (690, 290, 40, 42, 'c01078', 1), (520, 345, 115, 17, 'a50f72', .95), (260, 400, 85, 16, '6038d8', .8), (130, 385, 60, 22, '8a90e0', .8), (560, 425, 80, 12, '8a60e8', .65), (240, 455, 48, 14, '3a2030', .85), (500, 430, 90, 18, '4a3050', .8), (470, 300, 28, 24, '33103c', .9), (770, 330, 60, 36, 'c8148a', .7), (860, 250, 60, 26, '9a6a74', .85), (830, 380, 66, 34, 'f0a06a', .6), (980, 240, 44, 18, 'd08a50', .95), (1010, 208, 34, 12, 'ffe27a', .9), (930, 312, 36, 13, '33103c', .95), (900, 330, 46, 10, '2a3a86', .8), (1110, 362, 76, 17, '8c4a5c', .9), (1130, 362, 46, 11, '3a2030', .7), (1340, 350, 76, 10, 'ffe27a', 1), (1440, 215, 32, 14, 'dfe4a0', .85), (700, 222, 95, 11, '8c4a5c', .6), (1090, 440, 100, 20, 'dfe4a0', .35)], lambda x, y: (.467*x + 256, .695*y - 231))
def top():
    sy = lambda p, s: [(x, s*y) for x, y in p]; full = lambda p: p + [(x, -y) for x, y in reversed(p)]
    F = lambda xr, y0, w, s, extra='': g(s, f'matrix(0 1 -1 0 {xr} {y0})', extra)    # reads from the front: up = rearward
    B = lambda xf, y1, s: g(s, f'matrix(0 -1 1 0 {xf} {y1})')                          # reads from the cockpit: up = forward
    defs = clip('ct', full(WHITE_T)); b = G('white', poly(full(WHITE_T), W0)) + G('top_deck_carbon', ''.join(poly(sy(DECK_T, s), CB2) + ''.join(line([(x, s*(329+a)), (x, s*(640-a*.85))], '#3a3f46', 4) for x, a in ((1629,33),(1701,40),(1779,48),(1860,56))) for s in (1, -1)))
    gr = cover.scene(5, NOSE, 30, 4.4, 7, [(560, 62, 160, 5), (470, 42, 150, 4)]) + ''.join(f'<path d="M{a+j*3} {b-j*2}L{a+66+j*3} {b+62-j*2}" stroke="{c}" stroke-width="3.2" opacity=".55"/>' for a, b in ((732,-154),(784,-188)) for j, c in enumerate(('#e8503a','#ff8a3a','#ffd24a','#a8d8b0'))) + '<rect x="396" y="-34" width="166" height="58" rx="24" fill="none" stroke="#1b1c20" stroke-width="5" transform="rotate(-1 479 -8)"/>'
    b += G('graphic', f'<g clip-path="url(#ct)">{gr}</g>')
    b += G('chevron', poly([(636,-1),(706,-164),(718,-168),(664,-1)], '#dcdedd', 'stroke="#a9adb3" stroke-width="1.5"') + poly([(636,-1),(664,-1),(718,150),(703,146)], '#b9bcbd', 'stroke="#9a9ea4" stroke-width="1.5"')) + G('fin', f'<rect x="2265" y="-9" width="1085" height="18" fill="{CB}"/>')
    b += G('cockpit_opening', poly(full([(938,0),(942,46),(950,80),(964,106),(984,136),(1016,170),(1066,196),(1122,207),(1175,193),(1253,176),(1336,170),(1500,163),(1640,155),(1715,112),(1735,0)]), '#0a0b0c') + ''.join(line([(1108, k*224), (1155, k*221), (1239, k*236), (1339, k*252), (1447, k*262), (1500, k*262)], '#4d525b', 2.4) for k in (1, -1)))
    n = F(-1180, -66, 132, crest(132, 50)) + F(-1088, -81, 162, tenneco(162, 27)) + F(-993, -81, 162, gainbridge(162, 20)) + F(-872, -83, 166, pirelli(166, 34)) + F(-750, -93, 186, twgai(186, 46, K, '#f4e01c')) + F(-505, -87, 174, jimbeam(174, 135, K, True, W0)) + F(-178, -90, 180, tommy(180, 112))
    b += G('nose_marks', n)
    b += F(292, -92, 184, text('avb', '11', 184, 184, K, -.02, .0), 'data-driver="11"') + F(292, -98, 196, text('avb', '77', 196, 184, K, -.02, .0), 'data-driver="77"')
    b += G('telcel', bold(B(881, 188, telcel(127, 41)) + B(881, -62, telcel(127, 41)), 2.6)) + G('safety_sticker', g(sticker(92), 'translate(726 58)'))
    b += G('cockpit_side_marks', g(twgai(147, 42), 'translate(1264 -216)') + g(twgai(147, 42), 'translate(1411 216) rotate(180)') + F(1560, -214, 52, jimbeam(52, 42, K, True, W0)) + F(1560, 162, 52, jimbeam(52, 42, K, True, W0)))
    b += F(1784, -52, 104, text('avb', 'S.PEREZ', 104, 19, K, .04), 'data-driver="11"') + F(1784, -56, 112, text('avb', 'V.BOTTAS', 112, 19, K, .04), 'data-driver="77"')
    # CORE SCIENTIFIC, the E mark and the cover graphic are on the angled decals, see skin()
    save('top.svg', (-1300, -1000, 5700, 2000), b, 'Seen from above, nose to the left, car left at the bottom. Nose marks and the number read from the front; telcel reads from the cockpit.', defs)
    h = f'<path d="M1090 0C1090 -200 1225 -321 1420 -321L1448 -321L1468 -345L1960 -345L1960 -215L1420 -215C1290 -215 1145 -150 1145 0C1145 150 1290 215 1420 215L1960 215L1960 345L1468 345L1448 321L1420 321C1225 321 1090 200 1090 0Z" fill="{CB}"/>'
    h += g(jimbeam(114, 33, '#ffffff', False), 'translate(1442 -302) rotate(2)') + g(threeM(85, 42, '#ffffff'), 'translate(1394 305) rotate(182)') + g(frontieras(148, 23, '#ffffff', CB), 'translate(1562 298) rotate(180)')
    save('top.mirror_*.svg', (-1300, -1000, 5700, 2000), f'<rect x="-1300" y="-1000" width="5700" height="2000" fill="{W0}"/>', 'Mirror housings: white.')
    save('top.fw_endplate_*.svg', (-1300, -1000, 5700, 2000), f'<rect x="-1300" y="-1000" width="5700" height="2000" fill="{CB}"/>', 'Upper edge of the front endplates: bare carbon.')
    save('rear.svg', (-1000, -1200, 2000, 1200), ''.join(cover.glow(c, s*y, -z+4, a, b, k) for s in (1, -1) for y, z, a, b, c, k in WASH), 'Soft pink and lilac light on the tail, seen from behind (Turn 14).')
    save('rear.halo.svg', (-1000, -1200, 2000, 1200), f'<rect x="-1000" y="-1200" width="2000" height="1200" fill="{CB}"/>', 'Halo faces that look rearward: gloss carbon (Perez T-camera, race lap 19).')
    save('rear.fin.svg', (-1000, -1200, 2000, 1200), f'<rect x="-1000" y="-1200" width="2000" height="1200" fill="{CB}"/><rect x="-1000" y="-815" width="2000" height="815" fill="{W0}"/>', 'Rear edge of the shark fin: pearl, one line with the keel (Turn 14 rear shot).')
    save('top.halo.svg', (-1300, -1000, 5700, 2000), h, 'Halo top cover: gloss carbon from the front arch rearward; JIM BEAM on the car right, 3M and FRONTIERAS on the left (Perez T-camera, race lap 19).')

# ------------------------------------------------------------------ front and rear
WASH = [(180, 720, 110, 40, 'd9a0c8', .75), (260, 690, 60, 70, 'd9a0c8', .6), (165, 640, 60, 34, 'e860b0', .75), (150, 655, 30, 20, 'c8148a', .5), (212, 604, 76, 34, '9a50e0', .5), (262, 612, 70, 44, 'd9a0c8', .8), (300, 560, 70, 60, 'b99aa6', .6), (205, 560, 60, 24, 'dfe4a0', .5), (240, 580, 120, 70, 'c3cfdb', .7)]
def bottom():
    save('bottom.svg', (-1300, -1000, 5700, 2000), f'<rect x="-1300" y="-1000" width="5700" height="2000" fill="url(#wv)"/>', 'All undersides are bare carbon.')
def front():
    b = ''
    for s in (-1, 1):
        x = 460 if s > 0 else -657
        b += g(ifs(84, 27), f'translate({542 if s > 0 else -626} -722)') + f'<rect x="{637 if s > 0 else -667}" y="-717" width="30" height="16" rx="5" fill="#3a3d43"/><rect x="{640 if s > 0 else -664}" y="-713" width="24" height="7" rx="3" fill="#c9cdd3"/>'
    b = G('mirrors', b) + G('airbox', poly([(-95,-979),(95,-979),(105,-930),(60,-835),(0,-820),(-60,-835),(-105,-930)], W0) + poly([(-82,-968),(82,-968),(90,-930),(50,-845),(0,-834),(-50,-845),(-90,-930)], '#050607') + poly([(-3,-968),(3,-968),(3,-834),(-3,-834)], '#2a2d31'))
    b += G('warning', poly([(-72,-962),(-52,-962),(-62,-978)], '#f4dc1c') + poly([(72,-962),(52,-962),(62,-978)], '#f4dc1c'))
    b += G('cockpit_jimbeam', g(jimbeam(58, 40, K, True, W0), 'translate(-215 -735)') + g(jimbeam(58, 40, K, True, W0), 'translate(157 -735)'))
    lip = ''.join(poly([(s*250,-548),(s*560,-548),(s*610,-522),(s*630,-470),(s*618,-410),(s*720,-392),(s*720,-60),(s*250,-60)], CB) for s in (1, -1)) + poly([(-160,-223.5),(160,-223.5),(160,0),(-160,0)], CB)   # white pod shell outside the inlet; black nose face under a straight edge
    save('front.headrest.svg', (-1000, -1200, 2000, 1200), f'<rect x="-1000" y="-1200" width="2000" height="1200" fill="none"/><rect x="-1000" y="-742" width="2000" height="742" fill="#0a0b0c"/>', 'Inner wall of the collar behind the helmet: black padding.')
    save('front.svg', (-1000, -1200, 2000, 1200), G('below_the_inlets', lip) + b, 'Forward-facing surfaces: mirror housings with IFS and the yellow light, airbox mouth, headrest JIM BEAM, black below the sidepod lips.')
# ------------------------------------------------------------------ wings
# panel corners and stars traced on the high race photo (race_11_left_high.jpg), each at the height of its own element: (x, y)
P1 = [(-1193,118),(-1138,258),(-1098,341),(-1062,470),(-1041,533),(-1017,585),(-832,585),(-838,563),(-868,440),(-903,344),(-954,260),(-974,211),(-992,155)]
P2 = [(-971,150),(-954,213),(-927,291),(-890,374),(-850,450),(-812,530),(-770,606),(-645,606),(-667,531),(-739,418),(-748,366),(-778,317),(-819,219),(-839,155)]
P3 = [(-820,150),(-800,216),(-767,293),(-728,362),(-692,440),(-646,539),(-610,610),(-480,610),(-500,516),(-566,441),(-633,330),(-690,244),(-732,161),(-755,110)]
FWOUT = [(-1262,0),(-1240,107),(-1180,247),(-1140,344),(-1090,480),(-1040,640),(-470,640),(-560,441),(-630,330),(-690,244),(-732,161),(-755,92),(-1000,92),(-1005,0)]
STARS = [(-1100, 209), (-1063, 227), (-1028, 243), (-987, 256), (-1079, 247), (-1042, 262), (-1005, 278), (-1096, 266), (-1058, 281), (-1022, 295), (-985, 310), (-1075, 300), (-1038, 314), (-1001, 329), (-964, 346), (-1053, 333), (-1016, 351), (-979, 368), (-948, 325), (-942, 384), (-958, 402), (-927, 363), (-920, 424)]
WING = [[(-150, 0, 70, 60, 'cdd8e4', .95), (170, 10, 80, 70, 'c3cfdb', .95), (0, -80, 200, 24, 'd9a0c8', .7), (0, 80, 200, 18, 'c3cfdb', .9), (0, 5, 105, 44, '33103c', 1), (-50, -5, 66, 36, '2a3a86', .85), (55, -12, 74, 34, '3a2a4a', 1), (10, 28, 80, 22, '5a2a6a', .95), (30, -40, 90, 18, '4a3050', .9), (-80, 30, 46, 22, '8a5050', .95), (-95, 5, 40, 26, '6038d8', .5), (70, -46, 50, 12, '8a1a50', .8), (70, 58, 56, 14, 'f0a06a', .7), (-60, 62, 50, 12, 'd08a50', .5), (110, 20, 44, 26, '9a6a74', .8)],
        [(0, -52, 220, 16, 'c3cfdb', .95), (150, 0, 80, 60, 'cdd8e4', .8), (-150, 0, 60, 50, 'cdd8e4', .6), (0, 40, 170, 16, 'e6a6d4', .8), (-90, 5, 60, 34, '2a3a86', .9), (-30, -5, 64, 30, '4a3050', .95), (40, 5, 62, 28, '8a1a50', .95), (90, -5, 50, 24, '33103c', .95), (20, -24, 110, 14, '8a90e0', .8), (60, 28, 50, 10, 'c8148a', .6)],
        [(0, 0, 220, 40, 'cdd8e4', .9), (-40, 40, 160, 14, 'd9a0c8', .55), (30, 30, 90, 12, 'b99aa6', .5), (60, -10, 90, 12, 'c3cfdb', .9)]]
def wing_front():
    b = ''; defs = '<pattern id="tw" width="17" height="17" patternUnits="userSpaceOnUse"><rect width="17" height="17" fill="#17191d"/><path d="M0 8.5L8.5 0H17L0 17ZM8.5 17L17 8.5V17Z" fill="#3b3f46"/></pattern>'
    for s, t in ((1, 'L'), (-1, 'R')):
        M = lambda p: [(x, s*y) for x, y in p]; e = poly(M(FWOUT), CB) + poly(M([(-1201,16),(-1200,100),(-1193,112),(-1003,124),(-1006,16)]), 'url(#tw)')
        for i, (p, seed, tone) in enumerate(((P1, 3, 'wing'), (P2, 4, 'wing'), (P3, 6, 'pale'))):
            k = f'fw{i}{t}'; defs += clip(k, M(p)); xs = [v[0] for v in p]; cx, cy = ((-1012, 345), (-862, 350), (-702, 340))[i]; art = g(cover.scene(seed, WING[i], (12, 9, 5)[i], 3.2, 0), f'matrix(.36 {s*.93} -.93 {s*.36} {cx} {s*cy})')      # the graphic runs out along the wing
            e += poly(M(p), W0) + f'<g clip-path="url(#{k})">' + art + '</g>'
        e += ''.join(star(x, s*y, 14, rot=20*s) for x, y in STARS)
        foot = [(-997,690),(-950,895),(-375,900),(-405,830),(-400,790),(-375,745),(-380,680)]; e += poly(M(foot), CB2) + poly(M([(-859,680),(-740,680),(-700,900),(-790,900)]), CB)
        b += G('front_wing_'+t, e)
    save('wing_front.svg', (-1300, -1000, 5700, 2000), b, 'Front wing upper surface in plan. svg x = x, svg y = +y. Element 1 carries white stars on dark clouds, element 3 is almost plain pearl; frames, slots, roots and footplate are bare carbon.', defs)
def wing_rear():
    dots = lambda c, a, z: ''.join(f'<circle cx="{a+(z-a)*u/46:.1f}" cy="{-60+k*6.4+(3.2 if u % 2 else 0):.1f}" r="{2.9*(1-u/46):.2f}" fill="{c}"/>' for u in range(46) for k in range(27) if 2.9*(1-u/46) > .7)
    fade = lambda i, c, a, z: f'<linearGradient id="{i}" gradientUnits="userSpaceOnUse" x1="{a}" x2="{z}" y1="0" y2="0"><stop offset="0" stop-color="{c}"/><stop offset=".45" stop-color="{c}" stop-opacity=".55"/><stop offset="1" stop-color="{c}" stop-opacity="0"/></linearGradient>'
    RED, NAVY = '#c4152c', '#2a1f5c'; dc = clip('uc', [(-560,-60),(560,-60),(530,66),(300,88),(0,100),(-300,88),(-530,66)]) + fade('fr', RED, -400, -262) + fade('fb', NAVY, 372, 226)
    r = '<rect x="-560" y="-60" width="1120" height="230" fill="#0b0c0e"/><g clip-path="url(#uc)">' + f'<rect x="-530" y="-60" width="1060" height="165" fill="{W0}"/><rect x="-560" y="-60" width="298" height="165" fill="url(#fr)"/><rect x="226" y="-60" width="334" height="165" fill="url(#fb)"/>' + dots(RED, -400, -215) + dots(NAVY, 372, 170) + '</g>' + g(text('avm', 'USA', 274, 48, K, .22), 'translate(-137 19)')
    save('rear.rw[12].svg', (-1000, -1200, 2000, 1200), g(r, 'translate(0 -902)'), 'Rear wing seen from behind. Flap: USA on white with halftone fades to red (car left) and navy (car right), black below. Read from the race broadcast, lap 19.', dc)
    f = lambda xr, y0, w, s: g(s, f'matrix(0 1 -1 0 {xr} {y0})')
    save('top.rw[12].svg', (-1300, -1000, 5700, 2000), f'<rect x="3835" y="-538" width="200" height="1076" fill="{W0}"/>' + f(3962, -488, 976, bold(cadillac(976, 90), 7)), 'Rear flap upper face: CADILLAC in black on white, read from the front.')
FWEP = [(-1040,117),(-1019,231),(-930,277),(-829,326),(-738,362),(-487,370),(-426,107),(-1025,87)]; FWW = [(-1019,128),(-1003,216),(-925,259),(-822,309),(-735,343),(-600,352),(-505,350),(-452,128)]
RWEP = [(3575,870),(3612,891),(4120,893),(4159,908),(4160,720),(4121,712),(4078,572),(4042,334),(3763,347),(3719,530),(3579,708)]; RWW = [(3590,862),(3618,879),(4085,880),(4090,770),(4142,765),(4121,700),(4078,572),(3960,555),(3840,530),(3722,528),(3594,706)]
def endplates():
    for R in (False, True):
        defs = ''; s, t = (-1, 'R') if R else (1, 'L'); m = lambda p: [(s*x, -z) for x, z in p]; ox = -4200 if R else 0
        at = lambda x0, zt, w, q: g(q, f'translate({-(x0+w) if R else x0} {-zt})')
        defs += clip('fe'+t, m(FWW)) + clip('re'+t, m(RWW)); a = lambda x0, zt, q: g(q, f'matrix({s} 0 0 1 {s*x0} {-zt})')
        e = poly(m(FWEP), CB) + poly(m(FWW), W0) + f'<g clip-path="url(#fe{t})">' + a(-1040, 330, cover.panel(520, 230, 41, .55, 1., False)) + '</g>' + at(-774, 304, 262, threeM(262, 130))
        r = poly(m(RWEP), CB) + poly(m(RWW), W0) + f'<g clip-path="url(#re{t})">' + a(3580, 800, cover.panel(580, 260, 52, .5, 1.3, False, 'pod')) + '</g>' + at(3708, 848, 302, ifs(302, 110)) + poly(m([(4120,893),(4159,893),(4159,765),(4120,765)]), '#0b0c0e') + f'<rect x="{min(s*4124, s*4146)}" y="-872" width="22" height="42" rx="1.5" fill="#dfe3e8"/>' + ''.join(f'<circle cx="{s*4153}" cy="{-889+k*8.6:.1f}" r="2.7" fill="#eef1f4"/>' for k in range(15)) + ''.join(f'<ellipse cx="{s*x}" cy="{-z}" rx="7" ry="4.5" fill="none" stroke="#5d6166" stroke-width="1.6"/>' for x, z in ((4092, 868), (3640, 862)))
        save(f'endplates_{t}.svg', BOX[t], G('front', e) + G('rear', r), 'Outer faces of the front and rear endplates. White panel with the graphic, bare carbon below; 3M in front, IFS behind.', defs)
    a = g(core(344, 47, '#ffffff', CB), 'translate(482 -280) rotate(3)'); a2 = g(core(344, 47, '#ffffff', CB), 'translate(-826 -262) rotate(-3)')
    save('side_R.fw_endplate_L.svg', BOX['R'], a, 'Inner face of the left front endplate: carbon with a white CORE SCIENTIFIC mark.'); save('side_L.fw_endplate_R.svg', BOX['L'], a2, 'Inner face of the right front endplate.')
def skin():
    """Engine-cover decals, projected at 45 degrees: the frame of the best race photo."""
    def marks(right, mx):
        c = lambda x0, x1, y0, y1, w, h, s: g(s, f'translate({(2*cover.VB[0]+cover.VB[2]-x1) if right else x0} {y0}) scale({(x1-x0)/w:.4f} {(y1-y0)/h:.4f})')     # box in the left frame; stays readable on the right
        return c(-603, 52, 643, 745, 398, 62, core(398, 62)) + c(-126, 54, 366, 536, 112, 104, ecircle(112, 104))
    for t, r in (('L', False), ('R', True)): open(os.path.join(OUT, f'decal_cover_{t}.svg'), 'w').write(cover.svg(r, marks))
MID = 2000 + (cover.VB[0] + cover.VB[2]/2)*cover.MM
SKIN = lambda k: {'file': f'decal_cover_{"L" if k > 0 else "R"}.svg', 'at': [MID, 203*k, round(700.5 + LIFT[0] + LIFT[1]*MID, 1)], 'dir': [0, k*.7071, .7071], 'up': [0, -k*.7071, .7071], 'size': [cover.VB[2]*cover.MM, cover.VB[3]*.5932], 'parts': ['body'], 'depth': 190, 'min_facing': .26}
CONFIG = {'base': W0, 'bias': {'halo': {'top': 2.4, 'front': .8}}, 'drivers': {'11': {'code': 'PER', 'helmet_base': '#07070a'}, '77': {'code': 'BOT', 'helmet_base': '#d3d6d9'}},
 'parts': {'halo': {'base': W0}, 'fin': {'base': CB}, 'board_*': {'base': '#0c0d10'}, 'fw*': {'base': CB}, 'fw_endplate_*': {'base': CB}, 'fw_footplate_*': {'base': CB2}, 'fw_diveplane_*': {'base': CB}, 'rw*': {'base': CB}, 'rw_endplate_*': {'base': CB}, 'mirror_*': {'base': W0},
           'cover': {'base': '#ffffff', 'finish': [.55, 0.]}, 'jack_ring': {'base': '#d9f21a'}, 'nut_cap': {'base': '#e3ea1e'}, 'headrest': {'base': W0, 'general': True}},
 'finish': {CB: [.38, 0.], CB2: [.45, 0.], '#0c0d10': [.42, 0.], W0: [.27, .06]},
 'decals': [SKIN(1), SKIN(-1)]}
if __name__ == '__main__':
    side(False); side(True); top(); bottom(); front(); wing_front(); wing_rear(); endplates(); skin()
    json.dump(CONFIG, open(os.path.join(OUT, 'livery.json'), 'w'), indent=1)
    import helmets; helmets.build(save)
