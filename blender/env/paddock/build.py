"""Builds the pit side of the main straight in Blender: tools/bl blender/env/paddock/build.py  (then publish.sh)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
from dims import *
import gear
rng = np.random.default_rng(7)
material('M_PadFlat'); material('M_PadArt', map=f'{B}/art.png'); material('M_PadConcrete', map=f'{B}/concrete.png'); material('M_PadPanel', map=f'{B}/panel.png')
material('M_PadArt2', map=f'{B}/art2.png'); material('M_PadShadow', map=f'{B}/shadow.png', alpha='BLEND', shadow=True)
material('M_Concrete_Pit', unlit=False, map=f'{B}/concrete.png', emap=f'{B}/floorlight.png', base=(.246, .238, .250), strength=2.2, rough=.75)
material('M_Fence_Pit', map=f'{B}/mesh.png', alpha='BLEND', double=True)
TEAMS = json.load(open(f'{HERE}/teams.json')); BOX = [(b['team'], *uv([b['x'], -b['z']]).tolist()) for b in TR['pit']['boxes']]
GAPS = [(a[1] + b[1]) / 2 for a, b in zip(BOX, BOX[1:])]; ZONE = {b[0]: (a, c) for b, a, c in zip(BOX, [BOX[0][1] - 10.2, *GAPS], [*GAPS, BOX[-1][1] + 10.2])}
P = 'M_PadPanel'; C = 'M_PadConcrete'; FL = 'M_PadFlat'
KC, KP = 1 / .60, 1 / .88   # mean of the concrete and panel pictures
WHITE = np.array([.40, .41, .43]); PIL = shown(82, 78, 70) * KC; GE = U1 - 3.2   # GE: glass and lounge end 3.2 m short of the north end

def tile(s): return lambda a, b, P: P[:, [0, 2]] / s

# ------------------------------------------------------------------ parapet with raised sections
def parapet(low, top):
    """Breakpoints (u, height) of the fascia's upper edge: narrow and wide raised sections, 25.6 m repeat."""
    pts = [(U0, low)]
    for k in range(-1, 13):
        for c, half in ((N0 + BAY * k, 1.15), (N0 + BAY * (k + .5), 3.55)):
            for du, h in ((-half - .95, low), (-half, top), (half, top), (half + .95, low)):
                if U0 + .1 < c + du < U1 - .1: pts.append((c + du, h))
    pts.append((U1, pts[-1][1])); return pts
def lows(low, top):
    p = parapet(low, top); return [(a[0], b[0]) for a, b in zip(p, p[1:]) if a[1] == low and b[1] == low and b[0] - a[0] > 1]

def fascia(bottom, low, top, face, v=VF):
    """White front band following the parapet line. face(u, w) gives its light."""
    pts = parapet(low, top)
    for (a, ha), (b, hb) in zip(pts, pts[1:]):
        n = max(1, int(np.ceil((b - a) / .8))); us = np.linspace(a, b, n + 1); hs = np.linspace(ha, hb, n + 1); rows = 5
        t = np.linspace(0, 1, rows + 1); PP = np.array([[u, v, bottom + (h - bottom) * q] for q in t for u, h in zip(us, hs)]); r = (np.arange(rows)[:, None] * (n + 1) + np.arange(n)[None]).ravel()
        add(P, PP, np.concatenate([np.stack([r, r + 1, r + n + 2], 1), np.stack([r, r + n + 2, r + n + 1], 1)]), PP[:, [0, 2]] / 4.88, face(PP[:, 0], PP[:, 2]))
        for q, z in ((0, 0),):
            quad(FL, (a, v, ha), (b, v, hb), (b, v + .16, hb), (a, v + .16, ha), WHITE * .7); quad(FL, (b, v + .16, bottom + .8), (a, v + .16, bottom + .8), (a, v + .16, ha), (b, v + .16, hb), WHITE * .25)

def rail(u0, u1, v, w, h=1.07, step=1.55, col=None, fine=True):
    """Steel railing: posts, hand rail, lower rail and thin verticals."""
    c = grey(.050) if col is None else col; n = max(1, round((u1 - u0) / step)); us = np.linspace(u0, u1, n + 1)
    beam(FL, (u0, v, w + h), (u1, v, w + h), .05, .05, c * 1.5); beam(FL, (u0, v, w + .1), (u1, v, w + .1), .035, .035, c)
    for u in us: beam(FL, (u, v, w), (u, v, w + h), .045, .05, c)
    if fine:
        m = int((u1 - u0) / .13); uu = np.linspace(u0, u1, m + 1); PP = np.concatenate([[(u - .009, v, w + .1), (u + .009, v, w + .1), (u + .009, v, w + h), (u - .009, v, w + h)] for u in uu]); k = np.arange(m + 1)[:, None] * 4; add(FL, PP, np.concatenate([k + [0, 1, 2], k + [0, 2, 3]]), None, c * .8)

# ------------------------------------------------------------------ level 2 and 3
def lampwash(u, w):
    """Level 2 band: bright pools under the flood bars, dim behind the lamps (measured 0.10 to over 7)."""
    d = (((u - N0 + LAMP) % (2 * LAMP)) - LAMP) / 1.75; y = np.clip((w - A2) / (L2 - A2), 0, 2); g = np.exp(-(d / (.55 + .5 * (1 - np.minimum(y, 1)))) ** 2) * np.exp(-((y - .45) / .30) ** 2)
    a = .058 + 2.6 * g ** 1.5; a = np.where(w > L2 - .1, .050, a) * KP; return a[:, None] * np.array([1.02, 1., .97])
fascia(A2, L2, T2, lampwash)
def face3(u, w): k = (.20 + .12 * np.exp(-((w - T3) / .8) ** 2) + .34 * np.exp(-((w - A3) / .75) ** 2)) * (1 + .10 * np.sin(u * .9) * np.sin(u * .23 + w)) * KP; return k[:, None] * (WHITE / WHITE[1])
fascia(A3, L3, T3, face3)

def storey(floor, soffit, sof_light, dim):
    """Terrace floor, glass front with mullions and lit lounge behind it, panel band, ceiling with downlights."""
    grid(C, (U0, VF + .16, floor), (U1 - U0, 0, 0), (0, VG - VF - .16, 0), 60, 1, grey(.05), lambda s, t, P: P[:, [0, 1]] / 5)
    h1 = soffit - .62; n = round((GE - U0) / 8.); us = np.linspace(U0, GE, n + 1)
    for i in range(n): art(None, (us[i], VG + .55, floor), (us[i + 1], VG + .55, floor), (us[i + 1], VG + .55, h1), (us[i], VG + .55, h1), dim * (.16 + .30 * rng.random() ** 2), rect(f'lounge{rng.integers(0, 2)}', rng.random() < .5))
    m = round((GE - U0) / 1.6); uu = np.linspace(U0, GE, m + 1); c = grey(.035)
    for i, u in enumerate(uu): beam(FL, (u, VG, floor), (u, VG, h1), .07 if i % 4 else .13, .14, c)
    for z, b in ((floor + .05, .1), (h1 - .72, .06), (h1, .1)): beam(FL, (U0, VG, z), (GE, VG, z), .12, b, c * 1.2)
    for k in range(int((U1 - U0) / BAY) + 1):
        for o in (3.2, 14.4): u = U0 + 2 + BAY * k + o; (u < U1 - 3) and [beam(FL, (u + d, VG - .05, floor), (u + d, VG - .05, floor + 2.3), .08, .1, grey(.06)) for d in (0, 1.05)] and beam(FL, (u, VG - .05, floor + 2.3), (u + 1.05, VG - .05, floor + 2.3), .1, .08, grey(.06))
    grid(P, (U0, VG - .08, h1), (GE - U0, 0, 0), (0, 0, soffit - h1), 40, 1, np.array([.036, .034, .031]), lambda s, t, P: P[:, [0, 2]] / 4.88)
    grid(FL, (U0, VG, soffit), (U1 - U0, 0, 0), (0, VF - VG, 0), 60, 2, lambda s, t, P: sof_light(t)[:, None] * np.array([1., .95, .82]))
storey(F2, A3, lambda t: .035 + .11 * t ** 2, 1.9); storey(F3, AR, lambda t: .035 + .06 * t ** 3, .55)
for lo, f, t in ((L2, F2, T2), (L3, F3, T3)):
    ls = lows(lo, t); e = [U0] + [x for s in ls for x in s] + [U1]
    for a, b in ls: rail(a, b, VF + .08, lo, 1.07); rail(a, b, VF + 1.45, f, 1.07, fine=False); quad(FL, (a, VF + 1.4, lo - .1), (b, VF + 1.4, lo - .1), (b, VF + 1.4, f), (a, VF + 1.4, f), grey(.08)); quad(FL, (a, VF + .16, lo - .1), (b, VF + .16, lo - .1), (b, VF + 1.4, lo - .1), (a, VF + 1.4, lo - .1), grey(.09))
    edge = sorted([U0] + [x for s in ls for x in s] + [U1])
    for a, b in zip(edge, edge[1:]):
        if not any(abs(a - s[0]) < 1e-6 for s in ls) and b - a > .5: rail(a + .07, b - .07, VF + .092, t - .02 if b - a > 2 else lo, 1.0)
# LED band on level 3: DHL, gap, Heineken 0.0, gap, DHL fastest pit stop, DHL (positions measured at 103.8 / 109.7 / 165.6 / 168.7)
LV, LW0, LW1 = VF - .10, 9.35, 10.45
def led(name, a, b, lum, v=LV, w0=LW0, w1=LW1): art(name, (a, v, w0), (b, v, w0), (b, v, w1), (a, v, w1), lum)
box(FL, (U0 + .3, LV + .01, LW0 - .06), (U1 - .1, VF, LW1 + .06), grey(.02), 'ftdlr')
us = np.linspace(U0 + .4, 103.8, 21); [led('dhl', a, b, .56) for a, b in zip(us, us[1:])]
us = np.linspace(109.7, 165.6, 7); [led('heineken', a, b, .66) for a, b in zip(us, us[1:])]
led('dhl_fast', 168.7, 176.6, .56); us = np.linspace(176.6, U1 - .15, 21); [led('dhl', a, b, .56) for a, b in zip(us, us[1:])]
box(FL, (136.3, VF - .06, A3 + .02), (164.1, VF, LW0 - .08), grey(.016), 'ftdlr'); led('partners', 142.6, 152.0, .55, VF - .07, A3 + .20, LW0 - .26)

# lamps under level 2: red sign, moving head, red sign, white flood panel, every 1.6 m (order seen in tsn 381.5 and radio 520.5)
LD = gear.cube(.5, .22, .4, .22, .6); PER = 2 * LAMP
for i, u in enumerate(np.arange(N0 - 4 * LAMP, U1 - .8, PER)):
    def P_(o, x, w): U0 + .6 < x < U1 - .5 and gear.stamp(o, (x, 20.55, w), math.pi, LD, None, 1., 0)
    P_(gear.flood(), u, 4.98); P_(gear.redlamp(), u + 1.6, 4.80); P_(gear.mover(.25 + 1.5 * (i % 5 == 1)), u + 3.2, 4.84); P_(gear.redlamp(), u + 4.8, 4.80)
gear.podium()

# ------------------------------------------------------------------ roof edge, deck
def scall(a, b, name): art(name, (a, VF, AR), (b, VF, AR), (b, VF + .10, TR_), (a, VF + .10, TR_), 5.)
SC = 6.35; n = round((U1 - U0) / SC); us = np.linspace(U0, U1, n + 1)
for a, b in zip(us, us[1:]): scall(a, b, 'scallop_dhl' if 103 < (a + b) / 2 < 164 else 'scallop')
for i, u in enumerate(np.arange(U0 + 1.4, U1, 3.55)):   # orange lamps along the top edge
    beam(FL, (u, VF - .05, TR_ + .05), (u, VF - .05, TR_ + .2), .05, .05, grey(.03)); box(FL, (u - .19, VF - .17, TR_ + .16), (u + .19, VF + .05, TR_ + .52), np.array([1.7, .16, .02])); [quad(FL, (u - .14, VF - .175, z), (u + .14, VF - .175, z), (u + .14, VF - .175, z + .12), (u - .14, VF - .175, z + .12), np.array([5.2, 1.9, .10])) for z in (TR_ + .20, TR_ + .35)]
for u in us[:-1]: x = u + SC * .42; box(FL, (x - .35, VF - .45, TR_ - .06), (x + .35, VF - .2, TR_ + .02), grey(.05), 'fblrt'); quad(FL, (x - .33, VF - .2, TR_ - .065), (x + .33, VF - .2, TR_ - .065), (x + .33, VF - .43, TR_ - .065), (x - .33, VF - .43, TR_ - .065), np.array([7.5, 8., 9.])); beam(FL, (x, VF - .3, TR_), (x, VF + .1, TR_), .07, .07, grey(.2))
for v, st in ((22.0, 1.6), (23.3, 3.2)):
    for z, s in ((AR, 1.), (A3, .8), (A2, .7)): [disc(FL, (u, v, z - .012), (0, 0, -1), .06, np.array([2.6, 2.4, 2.1]) * s, 6) for u in np.arange(U0 + .8, U1, st * 2 / 1.2)]
plate(C, [(U0, VF + .1), (U1, VF + .1), (U1, VR), (U0, VR)], DECK - .1, DECK, grey(.035), None, lambda P: P[:, :2] / 6.)
quad(FL, (U1, VF + .26, DECK), (U0, VF + .26, DECK), (U0, VF + .1, TR_), (U1, VF + .1, TR_), grey(.06)); rail(U0, U1, VF + .5, TR_ - .35, 1.1, 2.0, grey(.07), fine=False)
# rear and end walls, plain for now
for a, b in ((A2, AR),): quad(P, (U0, VR, 0), (U0, VF, 0), (U0, VF, TR_), (U0, VR, TR_), grey(.10), [[0, 0], [7, 0], [7, 3.4], [0, 3.4]]); quad(P, (U1, VR, 0), (U0, VR, 0), (U0, VR, TR_), (U1, VR, TR_), grey(.05), [[0, 0], [62, 0], [62, 3.4], [0, 3.4]])
VE = 42.8   # the end terraces stop at the dark stair block
quad(FL, (GE, VD, 0), (GE, VE, 0), (GE, VE, A2), (GE, VD, A2), grey(.10)); quad(FL, (GE, VE, A2 - .03), (U1, VE, A2 - .03), (U1, VF, A2 - .03), (GE, VF, A2 - .03), grey(.08))
for x in range(5): y = VD + 1 + x * 3.8; quad(FL, (GE + .02, y, .1), (GE + .02, y + 2.9, .1), (GE + .02, y + 2.9, 3.1), (GE + .02, y, 3.1), np.array([.09, .075, .05]))
box(P, (GE - 1, VE, 0), (U1 + .4, VR + .3, TR_ + .6), grey(.026), 'fblrt', dict(f=.7, r=1., b=.5), tile=4.88)
for w0, wt, fl, sf, nm in ((A2, T2, F2, A3, None), (8.95, 10.95, F3, AR, 'heineken'), (AR, TR_, None, None, 'heineken')):
    x = U1 + .05; quad(P, (x, VF, w0), (x, VE, w0), (x, VE, wt), (x, VF, wt), np.array([.21, .20, .185]) * KP if nm is None else grey(.02), [[0, 0], [4.4, 0], [4.4, .35], [0, .35]])
    if nm: art(nm, (x + .06, VF + .15, w0 + .12), (x + .06, VE - 1.5, w0 + .12), (x + .06, VE - 1.5, wt - .12), (x + .06, VF + .15, wt - .12), .55)
    if fl:
        quad(C, (GE, VG, fl), (U1, VG, fl), (U1, VE, fl), (GE, VE, fl), grey(.06)); quad(FL, (GE, VE, sf), (U1, VE, sf), (U1, VG, sf), (GE, VG, sf), np.array([.06, .057, .05]))
        for k in range(2): y0, y1 = VG + k * (VE - VG) / 2, VG + (k + 1) * (VE - VG) / 2; art('lounge0', (GE - .5, y0, fl), (GE - .5, y1, fl), (GE - .5, y1, sf - .1), (GE - .5, y0, sf - .1), .4, rect(f'lounge{k}'))
        for y in np.arange(VG, VE, 1.6): beam(FL, (GE, y, fl), (GE, y, sf), .1, .07, grey(.04))
        beam(FL, (U1 - .1, VF, wt + .95), (U1 - .1, VE, wt + .95), .05, .05, grey(.2)); [beam(FL, (U1 - .1, y, wt), (U1 - .1, y, wt + .95), .045, .045, grey(.12)) for y in np.arange(VF, VE, 1.5)]
        quad(FL, (U1 - .12, VE, fl), (U1 - .12, VF, fl), (U1 - .12, VF, wt), (U1 - .12, VE, wt), grey(.06))
# south end: the same three white bands, glass between
for w0, wt in ((A2, T2), (A3, T3), (AR, TR_)): quad(P, (U0 - .05, VR, w0), (U0 - .05, VF, w0), (U0 - .05, VF, wt), (U0 - .05, VR, wt), np.array([.12, .118, .115]) * KP, [[0, 0], [6.9, 0], [6.9, .35], [0, .35]])
for fl, sf in ((0, A2), (T2, A3), (T3, AR)): [art('lounge1', (U0 - .02, VR - 7.6 * k, fl), (U0 - .02, VR - 7.6 * (k + 1), fl), (U0 - .02, VR - 7.6 * (k + 1), sf), (U0 - .02, VR - 7.6 * k, sf), .22, rect(f'lounge{k % 2}')) for k in range(4)]; [beam(FL, (U0 - .06, y, fl), (U0 - .06, y, sf), .1, .07, grey(.04)) for y in np.arange(VG, VR, 1.6)]

# ------------------------------------------------------------------ ground floor: pillars, lintel, garages
PILL = sorted(u for k in range(-1, 13) for u in (N0 + BAY * k, N0 + BAY * k + 9.35, N0 + BAY * k + 16.25) if U0 + 1 < u < U1 - 1); HD = 2.95; GV = 32.5
def con(lo, hi, col=PIL, faces='flr', dark=.12): box(C, lo, hi, col, faces, tile=5., dark=dark)
edges = [U0] + [x for u in PILL for x in (u - .9, u + .9)] + [U1]
for a, b in zip(edges[::2], edges[1::2]): con((edges[edges.index(a)], VD, HD), (b, VD + .5, A2), PIL * .75, 'fd', 0)
for u in PILL: con((u - .9, VD, 0), (u + .9, VD + .7, A2))
con((U0, VD, 0), (U0 + .5, VD + .7, A2)); con((U1 - .5, VD, 0), (U1, VD + .7, A2))
grid(C, (U0, VD, A2), (U1 - U0, 0, 0), (0, VF - VD, 0), 80, 2, lambda s, t, P: (.09 + .05 * t)[:, None] * KC * np.array([1., .96, .88]), lambda s, t, P: P[:, :2] / 5.)
def cabinet(u0, u1, v, h, c, drawers=5, top=None):
    """Tool cabinet with drawer lines, front towards the track."""
    box(FL, (u0, v, .08), (u1, v + .62, h), c, 'flrt'); [quad(FL, (u0 + .04, v - .006, z), (u1 - .04, v - .006, z), (u1 - .04, v - .006, z + .018), (u0 + .04, v - .006, z + .018), c * .25) for z in np.linspace(.2, h - .12, drawers)]
    box(FL, (u0 - .02, v - .03, h), (u1 + .02, v + .64, h + .035), grey(.05) if top is None else top, 'flrt')
TY = np.array([.012, .012, .013]); BAND = [np.array([.45, .02, .02]), np.array([.50, .35, .02]), np.array([.42, .42, .42])]
def tyre(c, ax, w=.34, r=.355, band=0, wrap=None):
    """Tyre lying (ax = up) or standing; simple tread, coloured ring, dark rim."""
    c, ax = np.asarray(c, float), np.asarray(ax, float); col = TY * 2.2 if wrap is None else wrap; tube(FL, [c - ax * w / 2, c - ax * w * .42, c + ax * w * .42, c + ax * w / 2], [r * .93, r, r, r * .93], col, 14)
    for s in (-1, 1): p = c + ax * s * w * .5; disc(FL, p, ax * s, r * .93, col * .8, 14, r0=r * .64); disc(FL, p, ax * s, r * .64, grey(.04), 14); wrap is None and disc(FL, p + ax * s * .004, ax * s, r * .80, BAND[band], 14, r0=r * .73)
def tyre_trolley(u, v, c, band, wrap=False):
    """Trolley with blanketed or bare tyres in two stacks."""
    box(FL, (u - .85, v - .42, .14), (u + .85, v + .42, .20), grey(.12), 'flrt'); [beam(FL, (u + s * .84, v + q * .4, .14), (u + s * .84, v + q * .4, 1.25), .04, .04, grey(.22)) for s in (-1, 1) for q in (-1, 1)]; [beam(FL, (u + s * .84, v - .4, 1.25), (u + s * .84, v + .4, 1.25), .04, .04, grey(.22)) for s in (-1, 1)]
    for s in (-1, 1):
        for k in range(3): tyre((u + s * .41, v, .39 + k * .37), (0, 0, 1), .355, .36, band, c * .8 if wrap else None)
def garage(team, a, b, m):
    """Two-car garage as seen in qualifying (Ferrari, 222 and 234 s): coloured walls, black ceiling with light strips, light box with the numbers. The crew waits at v 23.7-26.5."""
    t = TEAMS[team]; H = 3.4; f = srgb(*t['wall']); wl = .30 * min(1., .30 / max(f @ [.21, .72, .07], .05)); f = f / max(f.max(), .25)
    grid(FL, (a, VD, .012), (b - a, 0, 0), (0, GV - VD, 0), 10, 8, lambda s, q, P: (.24 * (1 - q) ** 1.5 + .12 + .03 * np.sin(q * 11) * np.sin(s * 21))[:, None] * (.75 + .35 * f))
    for x, y in ((a, m), (m, b)): art(f'wall_{team}', (x, GV, 0), (y, GV, 0), (y, GV, H), (x, GV, H), wl)
    for s, x in ((1, a), (-1, b)): p0, p1 = (VD + .5, GV) if s > 0 else (GV, VD + .5); art(f'wall_{team}', (x, p0, 0), (x, p1, 0), (x, p1, H), (x, p0, H), wl); y0, y1 = (25.0, 27.0) if s > 0 else (27.0, 25.0); box(FL, (min(x, x + s * .06), 25.0, 1.25), (max(x, x + s * .06), 27.0, 2.45), grey(.012), 'fbrtd' if s > 0 else 'fbltd'); [art(('scr_timing', 'scr_tv', 'scr_data', 'scr_tv')[k], *[(x + s * .066, y0 + (y1 - y0) * (p + .02), 1.29 + .58 * (k // 2) + z) for p, z in ((k % 2 * .5, 0), (k % 2 * .5 + .46, 0), (k % 2 * .5 + .46, .54), (k % 2 * .5, .54))], .9) for k in range(4)]
    quad(FL, (a, GV, H), (b, GV, H), (b, VD + .5, H), (a, VD + .5, H), grey(.012))
    for c in ((a + m) / 2, (m + b) / 2):
        for x in (c - 2.2, c + 2.2): box(FL, (x - .05, 24.8, H - .10), (x + .05, 31.6, H - .02), grey(.03), 'fblr'); quad(FL, (x - .045, 31.6, H - .105), (x + .045, 31.6, H - .105), (x + .045, 24.8, H - .105), (x - .045, 24.8, H - .105), grey(5.))
        for y in (26.6, 28.6, 30.6): quad(FL, (c - 1.3, y + .05, H - .06), (c + 1.3, y + .05, H - .06), (c + 1.3, y - .05, H - .06), (c - 1.3, y - .05, H - .06), grey(4.))
        q = [(c - 1.75, 2.98), (c - 1.45, 2.46), (c + 1.45, 2.46), (c + 1.75, 2.98)]; box(FL, (c - 1.75, 27.02, 2.44), (c + 1.75, 27.12, 3.0), grey(.05), 'blrtd'); art(f'lbox_{team}', (c - 1.75, 27.0, 2.44), (c + 1.75, 27.0, 2.44), (c + 1.75, 27.0, 3.0), (c - 1.75, 27.0, 3.0), 1.1)
    c0 = gear.TINTS[team]
    for k in range(int((b - a - 1) / 1.3)): gear.put(gear.cabinet(1.2, 1.0, k % 3 == 1), a + 1.1 + 1.3 * k, 31.9, math.pi, tint=c0)
    for x, s in ((a + .55, 0), (b - .55, 1)): gear.put(gear.rack(False, s, 2, 4), x, 29.6)
for t, u, v in BOX:
    with chunk('main/garage' + str(int(u // 100))): garage(t, *ZONE[t], u)
    with chunk('gear/' + str(int(u // 60))): gear.teambox(t, u, v, *ZONE[t], PILL)
gear.bands(ZONE)
with chunk('gear/1'): gear.floor([b for b in BOX if b[1] < 1e9])
for a, b in zip(edges[::2], edges[1::2]): gear.shutter(a, b)
for a, b, kind in ((U0, 10.95, 'photo'), (10.95, ZONE['mclaren'][0], 'photo'), (ZONE['cadillac'][1], U1, 'sc')):   # organisers' and FIA rooms
    c = dict(photo=grey(.045), fia=np.array([.03, .06, .20]), sc=grey(.22))[kind]
    quad(FL, (a, GV, 0), (b, GV, 0), (b, GV, 3.5), (a, GV, 3.5), c); quad(FL, (a, VD, .012), (b, VD, .012), (b, GV, .012), (a, GV, .012), grey(.14)); quad(FL, (a, GV, 3.5), (b, GV, 3.5), (b, VD, 3.5), (a, VD, 3.5), grey(.06)); quad(FL, (a, VD, 0), (a, GV, 0), (a, GV, 3.5), (a, VD, 3.5), c * .8); quad(FL, (b, GV, 0), (b, VD, 0), (b, VD, 3.5), (b, GV, 3.5), c * .8)
[art('lvgp_band', (a, VD - .034, 3.06), (min(a + 13.6, ZONE['mclaren'][0]), VD - .034, 3.06), (min(a + 13.6, ZONE['mclaren'][0]), VD - .034, 3.86), (a, VD - .034, 3.86), .34) for a in (-11, 2.6, 16.2, 29.8)]

# ------------------------------------------------------------------ ground in front: concrete, paint
pit = uv(np.stack([TR['pit']['x'], -np.array(TR['pit']['z'])], 1)); s = (pit[:, 0] > -33) & (pit[:, 0] < 312) & (pit[:, 1] < 60); q = pit[s]; i = np.argmax(q[:, 0]); q = q[(np.arange(len(q)) <= i)]
d = np.gradient(q, axis=0); d /= np.hypot(*d.T)[:, None]; edge = q + np.stack([-d[:, 1], d[:, 0]], 1) * 3.09; edge = edge[(edge[:, 1] < VD - .2) & (edge[:, 0] > -26)]
for a, b in zip(edge[:-1], edge[1:]):
    vs = np.linspace(0, 1, 5); p0 = np.stack([np.full(5, a[0]), a[1] + (VD - a[1]) * vs], 1); p1 = np.stack([np.full(5, b[0]), b[1] + (VD - b[1]) * vs], 1); PP = np.concatenate([np.stack([p0, p1], 1).reshape(-1, 2), ]); PP = np.c_[PP, np.full(len(PP), .012)]; k = np.arange(4)[:, None] * 2
    add('M_Concrete_Pit', PP, np.concatenate([k + [0, 1, 3], k + [0, 3, 2]]), PP[:, :2] / 8., np.interp(PP[:, 1], [15, 18, 19.5, 20.5, 21.5, 23.4], [1, .96, .84, .80, .66, .58])[:, None] * (1 + .045 * np.sin(PP[:, 0] * .83 + PP[:, 1] * .6) + .04 * np.sin(PP[:, 0] * .31 - PP[:, 1] * 1.1 + 1.7) + .03 * np.sin(PP[:, 0] * 2.1 + 2.))[:, None] * np.ones(3), np.stack([(PP[:, 0] - FU0) / (FU1 - FU0), (PP[:, 1] - FV0) / (FV1 - FV0)], 1))
G = .02
def paint(a, b, v0, v1, col, w=G): n = max(1, int((b - a) / 12)); us = np.linspace(a, b, n + 1); [quad(FL, (x, v0, w), (y, v0, w), (y, v1, w), (x, v1, w), col) for x, y in zip(us, us[1:])]
LW = grey(.42); SB = 23.4   # start of the green and blue strip, measured from tsn 383.5
paint(-9, 283, 10.10, 10.20, grey(.38)); paint(-16, 283, 13.52, 13.62, LW); paint(-16, SB, 13.62, 14.90, grey(.115), .0185); paint(-9, 283, 14.90, 15.0, grey(.62))
us = SB + 6.165 * np.arange(43)                           # 6.165 m a piece: counted 9 pieces to u 78.6 in tsn 383.5, 21 to 152.8 and 22 to 159.1 in radio 520.5
for i, (a, b) in enumerate(zip(us, us[1:])): art('aramco_b' if i % 2 else 'aramco_g', (a, 13.62, G), (b, 13.62, G), (b, 14.90, G), (a, 14.90, G), .44)
[quad(FL, (-.42 + .42 * j, 10.2 + .332 * k, G), (.42 * j, 10.2 + .332 * k, G), (.42 * j, 10.2 + .332 * (k + 1), G), (-.42 + .42 * j, 10.2 + .332 * (k + 1), G), grey(.34 if (j + k) % 2 else .085)) for j in range(2) for k in range(10)]   # start and finish line across the pit lane
with chunk('gear/0'): gear.entry(); gear.forecourt()

# ------------------------------------------------------------------ pit wall, fence, team stands
S0, S1 = -16., 281.; us = np.arange(S0, S1 + 1e-6, 2.75 / 2)
us[-1] = S1
def wallstrip(mat, off0, w0, off1, w1, col, uvf=None):
    for a, b in zip(us, us[1:]): quad(mat, (a, wallv(a) + off0, w0), (b, wallv(b) + off0, w0), (b, wallv(b) + off1, w1), (a, wallv(a) + off1, w1), col, None if uvf is None else uvf(a, b))
WH = 1.40; FO = -.15; HK = 10.6;   # height and face measured in three solved frames (radio 520.5, tsn 383.5 and 47): foot at v 7.45, board 1.4 m tall
cu = lambda a, b: np.array([[a, 0], [b, 0], [b, WH], [a, WH]]) / 5.
wallstrip(C, FO, 0, FO, WH, grey(.30), cu); wallstrip(C, FO, WH, .45, WH, grey(.34), cu)
for a, b in zip(us, us[1:]): quad(C, (b, wallv(b) + .45, 0), (a, wallv(a) + .45, 0), (a, wallv(a) + .45, WH), (b, wallv(b) + .45, WH), grey(.30), cu(a, b))
for e, s in ((S0, 1), (S1, -1)): v = wallv(e); quad(C, *[(e, v + x, z) for x, z in (((.45, 0), (FO, 0), (FO, WH), (.45, WH)) if s > 0 else ((FO, 0), (.45, 0), (.45, WH), (FO, WH)))], grey(.25), cu(0, .45))
n = round((S1 - S0) / HK); hu = np.linspace(S0, S1, n + 1)
for c0 in np.arange(173.30 - 12.55 * 16, S1, 12.55):   # sponsor boards on the track side, 12.55 m repeat with a star at u 179.95 (measured in radio 520.5 and 516.5, tsn 383.5 and 47), following the wall
    for k in range(5):
        x, y = c0 + 12.55 * k / 5, c0 + 12.55 * (k + 1) / 5; p, q = max(x, S0), min(y, S1)
        if q > p: art('hk_wall', (p, wallv(p) + FO - .02, .03), (q, wallv(q) + FO - .02, .03), (q, wallv(q) + FO - .02, WH - .02), (p, wallv(p) + FO - .02, WH - .02), .85, sub('hk_wall', (p - c0) / 12.55, (q - c0) / 12.55))
FH = 2.76   # measured in radio 520.5: posts every 2.80 m (one stands at u 177.38), four pipes half a metre apart up to 2.75 m, nothing between them
WT = [('ferrari', 'williams', 'racingbulls')]
for k, a in enumerate(np.arange(177.38 - 2.8 * 69, S1 - .1, 2.8)):
    b = min(a + 2.8, S1); va, vb = wallv(a) + .22, wallv(b) + .22; m_ = (a + b) / 2; P_ = grey(.30)
    beam(FL, (a, va, WH), (a, va, FH), .07, .07, P_); k % 7 == 3 and box(FL, (a - .10, va + .08, FH - .75), (a + .10, va + .24, FH - .40), grey(.20))
    if k % 7 == 5: beam(FL, (a + .10, va, WH), (a + .10, va, FH), .05, .05, P_ * .8); beam(FL, (a + 1.0, va + .01, WH), (a + 1.0, va + .01, FH), .06, .05, P_ * .9)   # gate for the marshals
    for z in (1.76, 2.26, FH - .02): beam(FL, (a, va + .01, z), (b, vb + .01, z), .038, .038, P_ * (1.1 if z > FH - .1 else .95))
    if k % 9 != 4: quad('M_Fence_Pit', (a, va - .02, WH), (b, vb - .02, WH), (b, vb - .02, FH), (a, va - .02, FH), grey(.34), np.array([[a, 0], [b, 0], [b, FH - WH], [a, FH - WH]]) / .4)   # fine mesh, seen in tsn 47; from above it all but vanishes
box(C, (S0 + 1, 8.05, 0), (S1 - 1, 9.95, .14), grey(.16), 'fbtlr', tile=5.)
STAND = gear.spots({t: u for t, u, v in BOX})
for t, u, h in STAND:
    with chunk('gear/' + str(int(u // 60))): gear.stand(t, u, h)
with chunk('gear/wall'): gear.wallside(STAND, S0, S1)
# FIA start stand (seen at the start line, on the wall), green Heineken panels, pit exit board and light
a, b, y0, y1, w0, w1, w2 = 98.4, 100.8, 7.9, 9.9, 2.52, 3.65, 5.1   # measured in tsn 47 and 40: floor 2.5 m up, blue parapet to 3.65 m, open frame with a flat truss roof
[beam(FL, (x, y, .02), (x, y, w2), .07, .07, grey(.30)) for x in (a, b) for y in (y0 + .04, y1 - .04)]; box(FL, (a, y0, w0), (b, y1, w0 + .10), grey(.12)); box(FL, (a - .1, y0 - .1, w2 + .26), (b + .1, y1 + .1, w2 + .32), grey(.10))
for z in (w2, w2 + .24): [beam(FL, p, q, .045, .045, grey(.34)) for p, q in (((a, y0, z), (b, y0, z)), ((a, y1, z), (b, y1, z)), ((a, y0, z), (a, y1, z)), ((b, y0, z), (b, y1, z)))]
for k in range(5):
    for y in (y0, y1): x = a + (b - a) * k / 5; d = (b - a) / 5; beam(FL, (x, y, w2 + .24 * (k % 2)), (x + d, y, w2 + .24 * ((k + 1) % 2)), .03, .03, grey(.30))
    for x in (a, b): y = y0 + (y1 - y0) * k / 5; d = (y1 - y0) / 5; beam(FL, (x, y, w2 + .24 * (k % 2)), (x, y + d, w2 + .24 * ((k + 1) % 2)), .03, .03, grey(.30))
for y, s_ in ((y0, 1), (y1, -1)): p, q = (a, b) if s_ > 0 else (b, a); art('fia2', (p, y - s_ * .03, w0), (q, y - s_ * .03, w0), (q, y - s_ * .03, w1), (p, y - s_ * .03, w1), .62)
for x, s_ in ((a, 1), (b, -1)): p, q = (y0 + 1.42, y0) if s_ > 0 else (y0, y0 + 1.42); art('fia_door', (x - s_ * .03, p, w0), (x - s_ * .03, q, w0), (x - s_ * .03, q, w1), (x - s_ * .03, p, w1), .50)
box(FL, (a + .05, y0 + .05, w1 - .02), (b - .05, y0 + .30, w1 + .02), grey(.10)); box(FL, (b - .75, y0 + .08, w1 + .02), (b - .25, y0 + .26, w1 + .34), grey(.04)); box(FL, (a + .3, y1 - .35, w1), (a + .62, y1 - .12, w1 + .42), grey(.45)); box(FL, (b - .8, y1 - .35, w1), (b - .5, y1 - .12, w1 + .36), grey(.45))
gear.staff('marshal', 'official', 'lean', [(100.1, 8.45, w0 + .10, .25, -1)]); gear.staff('marshal', 'official', 'stand', [(99.1, 9.35, w0 + .10, .5, -1)])
for u in (88.4, 130.5, 191., 251.5):   # upright panels stand across the wall and face along the lap (tsn 47, 383.5, radio 520.5), about 0.56 m wide
    y = wallv(u) - .10
    for e in (1, -1): p, q = (y, y + .56) if e > 0 else (y + .56, y); art('hk_panel', (u + e * .03, p, WH + .08), (u + e * .03, q, WH + .08), (u + e * .03, q, 3.15), (u + e * .03, p, 3.15), .5)
    beam(FL, (u, y + .28, WH), (u, y + .28, 3.1), .04, .04, grey(.2))
with chunk('gear/wall'):   # green lamps on the wall for the start, one box per place, lit only round the start (tsn 40 to 52): places read against the sponsor boards
    material('M_StartGreen')
    for i, u in enumerate((90.8, 83.5, 72.4, 64.2, 55.6, 47.4, 37.1, 28.0, 19.6, 9.9, .2, -9.1)):
        y = wallv(u) + .02; c = np.array([.42, .20, .05]) if i == 4 else grey(.42)
        box(FL, (u - .16, y - .20, WH), (u + .16, y + .24, WH + .34), c, 'fblrt'); [disc(FL, (u + e * .165, y + x, WH + .15), (e, 0, 0), .055, grey(.012), 10) for x in (-.09, .13) for e in (-1, 1)]
        box(FL, (u - .05, y - .03, WH + .34), (u + .05, y + .07, WH + .40), grey(.03)); [disc('M_StartGreen', (u + e * .06, y + .02, WH + .47), (e, 0, 0), .085, np.array([.02, .16, .05]), 14) for e in (-1, 1)]; box('M_StartGreen', (u - .055, y - .06, WH + .40), (u + .055, y + .10, WH + .54), np.array([.02, .16, .05]), 'fblrt')
        beam(FL, (u - .05, y + .38, WH), (u - .05, y + .38, WH + .95), .035, .035, grey(.03))
with chunk('main'):   # lattice mast on the ledge: lines of sight of tsn 47 and 383.5 cross at u 76.8, v 8.1; 0.8 m wide, top not seen (18 m is estimated)
    mu, mv, h, H = 76.8, 8.25, .40, 18.
    for sx in (-1, 1):
        for sy in (-1, 1): beam(FL, (mu + sx * h, mv + sy * h, .14), (mu + sx * h, mv + sy * h, H), .06, .06, grey(.24))
    for k in range(20):
        z, z1 = .5 + k * .87, .5 + (k + 1) * .87
        for (x0, y0_), (x1, y1_) in (((-h, -h), (h, -h)), ((h, -h), (h, h)), ((h, h), (-h, h)), ((-h, h), (-h, -h))):
            for p, q in (((x0, y0_, z), (x1, y1_, z)), ((x0, y0_, z), (x1, y1_, z1)), ((x1, y1_, z), (x0, y0_, z1))): beam(FL, (mu + p[0], mv + p[1], p[2]), (mu + q[0], mv + q[1], q[2]), .03, .03, grey(.20))
pu = 279.6; box(FL, (pu - .2, 8.0, 0), (pu + .2, 8.5, 5.0), grey(.012), 'fblrt'); box(FL, (pu - .16, 8.52, 3.35), (pu + .16, 12.92, 4.85), np.array([.02, .35, 1.6]), 'fblrtd')
for s_ in (-1, 1): x = pu + s_ * .17; p, q = (8.61, 12.83) if s_ > 0 else (12.83, 8.61); art('tag', (x, p, 3.43), (x, q, 3.43), (x, q, 4.77), (x, p, 4.77), 1.4)
box(FL, (pu - .25, 8.55, 1.75), (pu + .25, 8.85, 2.3), grey(.012)); [disc(FL, (pu + e * .26, 8.70, 2.02), (e, 0, 0), .14, np.array([.05, 5., .8]), 14) for e in (-1, 1)]
box(FL, (280.2, 7.62, 0), (281.08, 8.9, 1.5), grey(.02), 'fblrt'); art('qatar', (281.11, 7.62, .02), (281.11, 8.9, .02), (281.11, 8.9, 1.5), (281.11, 7.62, 1.5), .7)
# ------------------------------------------------------------------ roof: F1 logo canopy, screens, blocks
SCR = []
with chunk('main'):
    DK = DECK; H0, H1 = DK + 4.3, DK + 6.0; RB = np.array([.0095, .0062, .0088])   # red by day (2024 aerial); at night in 2026 its front reads like the sky behind it, so unlit
    def inset(ring, d):
        r = np.asarray(ring, float); r = r if np.sum(r[:, 0] * np.roll(r[:, 1], -1) - np.roll(r[:, 0], -1) * r[:, 1]) > 0 else r[::-1]; a, b = np.roll(r, 1, 0), np.roll(r, -1, 0); e1, e2 = r - a, b - r; e1 /= np.hypot(*e1.T)[:, None]; e2 /= np.hypot(*e2.T)[:, None]; n1, n2 = np.stack([-e1[:, 1], e1[:, 0]], 1), np.stack([-e2[:, 1], e2[:, 0]], 1); m = n1 + n2; return r + m * (d / np.maximum((m * n1).sum(1), .25))[:, None]
    A_ = [(-9.5, 22.8), (10.7, 22.8), (25.3, 37.0), (28.4, 39.8), (31.6, 41.5), (36., 42.3), (99.6, 42.3), (111.6, 54.3), (44.7, 54.3), (36., 54.0), (29.4, 52.6), (23.5, 49.8), (17.6, 45.2)]
    B_ = [(13.4, 22.8), (32.5, 22.8), (36.6, 27.0), (39.4, 28.7), (43., 29.2), (86.2, 29.2), (98.4, 41.2), (38., 41.2), (34., 40.4), (30.9, 38.4)]
    C_ = [(83.1, 22.8), (101.7, 22.8), (133., 54.3), (114.3, 54.3)]
    for ring in (A_, B_, C_):
        inner = inset(ring, 1.35); r = np.asarray(ring, float); r = r if np.sum(r[:, 0] * np.roll(r[:, 1], -1) - np.roll(r[:, 0], -1) * r[:, 1]) > 0 else r[::-1]
        plate(FL, ring, H0, H1, RB, (FL, RB * .9), None, RB * .8, holes=[inner]); plate(FL, inner, H0 + .3, H1 - .05, grey(.008), None, None, grey(.007))
        for (a, b) in zip(r, np.roll(r, -1, 0)):
            n = max(1, int(np.hypot(*(b - a)) / 9))
            for k in range(n): x = a + (b - a) * (k + .5) / n; d_ = (b - a) / np.hypot(*(b - a)); x = x + np.array([-d_[1], d_[0]]) * .8; box(FL, (x[0] - .22, x[1] - .22, DK), (x[0] + .22, x[1] + .22, H0), grey(.012), 'fblr')
    for a, b, nm in ((23.6, 38.4, 'scr_tv'), (135.6, 148.3, 'ledwall'), (228.7, 241.2, 'scr_f1')):
        box(FL, (a - 1.2 * (nm == 'scr_tv'), 25.2 - 2.9 * (nm == 'scr_tv'), DK + 2.6), (b + 1.2 * (nm == 'scr_tv'), 25.8 - 2.9 * (nm == 'scr_tv'), DK + 9.7), np.array([.5, .02, .03]) if nm == 'scr_tv' else grey(.012)); SCR.append((nm, a, b)); [box(FL, (x - .25, 22.5 if nm == 'scr_tv' else 25.3, DK), (x + .25, 22.8 if nm == 'scr_tv' else 25.7, DK + 2.6), grey(.02), 'fblr') for x in (a + 1.5, (a + b) / 2, b - 1.5)]
    for lo, hi, c in (((-9.2, 44.6), (.6, 54.6), .012), ((273.4, 43.0), (290.6, 54.6), .012)): box(FL, (*lo, DK), (*hi, DK + 5.), grey(c) * 1.2, 'fblrt')
    for lo, hi, h, c in (((104, 45), (119, 54), 3.4, .10), ((160, 43), (180, 53), 4.4, .10), ((239, 42), (271, 53), 4.2, .10)): box(P, (*lo, DK), (*hi, DK + h), grey(c), 'fblrt', tile=4.88)
    for lo, hi in (((124.7, 30.6), (166, 52)), ((179.3, 31), (199.7, 42)), ((215.7, 41.5), (238, 52))):
        for a, b in (((lo[0], lo[1]), (hi[0], lo[1])), ((hi[0], lo[1]), (hi[0], hi[1])), ((lo[0], hi[1]), (lo[0], lo[1]))): box(P, (min(a[0], b[0]), min(a[1], b[1]), DK), (max(a[0], b[0]) + .1, max(a[1], b[1]) + .1, DK + 3.1), grey(.09), 'fblrt', tile=4.88)

for nm, a, b in SCR: y_ = 25.18 - 2.9 * (nm == 'scr_tv'); art(nm, (a + .1, y_, DECK + 2.7), (b - .1, y_, DECK + 2.7), (b - .1, y_, DECK + 9.6), (a + .1, y_, DECK + 9.6), 1.5)

# ------------------------------------------------------------------ zones for the crowd
def pt(u, v, w): q = world(np.array([u, v, w])); return [round(float(q[0]), 3), round(float(q[2]), 3), round(float(-q[1]), 3)]
face = round(yaw_world(0, -1), 5); Z = []
for lv, lo, f, t in ((2, L2, F2, T2), (3, L3, F3, T3)):
    for i, (a, b) in enumerate(lows(lo, t)): Z.append(dict(id=f'pit-l{lv}-front-{i}', kind='terrace', density=1.9, polygon=[pt(a + .3, VF + .35, lo - .1), pt(b - .3, VF + .35, lo - .1), pt(b - .3, VF + 1.25, lo - .1), pt(a + .3, VF + 1.25, lo - .1)], yaw=face))
    us = np.linspace(U0 + .5, U1 - .5, 13)
    for i, (a, b) in enumerate(zip(us, us[1:])): Z.append(dict(id=f'pit-l{lv}-main-{i}', kind='terrace', density=1.5, polygon=[pt(a, VF + 1.6, f), pt(b, VF + 1.6, f), pt(b, VG - .35, f), pt(a, VG - .35, f)], yaw=face))
    a = [x for s in lows(lo, t) for x in s]; e = [U0 + .3, *a, U1 - .3]
    for i in range(0, len(e), 2):
        if e[i + 1] - e[i] > 2.2: Z.append(dict(id=f'pit-l{lv}-raised-{i // 2}', kind='terrace', density=1.9, polygon=[pt(e[i] + .2, VF + .4, f), pt(e[i + 1] - .2, VF + .4, f), pt(e[i + 1] - .2, VF + 1.5, f), pt(e[i] + .2, VF + 1.5, f)], yaw=face))
for lv, f in ((2, F2), (3, F3)): Z.append(dict(id=f'pit-l{lv}-north', kind='terrace', density=1.5, polygon=[pt(U1 - .4, VG, f), pt(U1 - .4, VE - .5, f), pt(U1 - 2.2, VE - .5, f), pt(U1 - 2.2, VG, f)], yaw=round(yaw_world(1, 0), 5)))
us = np.linspace(U0 + 1, U1 - 1, 11)
for i, (a, b) in enumerate(zip(us, us[1:])): Z.append(dict(id=f'pit-roof-{i}', kind='terrace', density=.8, polygon=[pt(a, VF + .8, DECK), pt(b, VF + .8, DECK), pt(b, VF + 2.6, DECK), pt(a, VF + 2.6, DECK)], yaw=face))
for z in Z: z['light'] = .027 if 'main' in z['id'] else .05 if 'north' in z['id'] else .02 if 'roof' in z['id'] else .044   # share of the track light, from the TV frame
for i, (a, b) in enumerate(((11.9, 16.95), (18.8, 26.3), (28.1, 35.6), (37.5, 42.5))): Z.append(dict(id=f'pit-l1-guests-{i}', kind='terrace', density=1.6, polygon=[pt(a, 24.3, 0), pt(b, 24.3, 0), pt(b, 26.8, 0), pt(a, 26.8, 0)], yaw=face, light=.10))
for i, g in enumerate(gear.STAFF):
    q = [pt(u, v, w) + [round(yaw_world(du, dv), 4)] for u, v, w, du, dv in g['pts']]; Z.append(dict(id=f"pit-{g['role']}-{i}", **{k: x for k, x in g.items() if k != 'pts'}, points=q, light=.9))
OUT = f'{B}/preview'; TRACK = f'{B}/track_staff.json'; Z += json.load(open(TRACK)) if os.path.exists(TRACK) else []
json.dump(dict(version=1, zones=Z), open(f'{OUT}/paddock_zones.json', 'w'), separators=(',', ':')); print(len(Z), 'zones')
tot = sum(write_glb(f'{B}/paddock_{c}.glb', c) for c in sorted({k[0].split('/')[0] for k in SCENE})); print('total', tot)
to_blender()
