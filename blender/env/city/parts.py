"""Shared building parts on top of kit.py: materials, towers, light lines, signs, LED walls, arcades."""
from kit import *
import atlas
from textures import TEX, lin
from PIL import Image
T = f'{TEX}/'
TRIM, NEON, LED = 'M_Trim', 'M_Neon', 'M_Led'
material(TRIM, unlit=True); material('M_Dark', unlit=True)
FAC = ['caesars', 'cream', 'paris', 'bellagio', 'bronze', 'flamingo', 'ribs', 'palazzo', 'venetian', 'guitar_plain', 'guitar_lines', 'mirage', 'shell', 'cosmo', 'aria', 'vdara', 'ti', 'harrahs', 'linq', 'mgm', 'condo', 'office', 'apartments', 'garage', 'shops']
for f in FAC: material('M_Fac_' + f, unlit=True, map=T + f + '.webp')
material('M_Blank', unlit=True, map=T + 'blank.webp'); material('M_Roof', unlit=True, map=T + 'roof.webp')
for n in (NEON, 'M_Neon_Chase', 'M_Neon_Flicker'): material(n, emap=T + 'neon.png', strength=8., base=(0, 0, 0), rough=1., bake=False, vcol=False, nearest=True)
material(LED, emap=T + 'led.webp', strength=4.0, base=(0, 0, 0), rough=1., bake=False, vcol=False)
SHOW = 'M_LedShow'; material(SHOW, emap=T + 'show.webp', strength=5., base=(0, 0, 0), rough=1., bake=False, vcol=False); ART = json.load(open(T + 'show.json'))   # race-week screens (showart.py)
ADS = json.load(open(T + 'led.json')); _led = np.asarray(Image.open(T + 'led.png').convert('RGB')).astype(float) / 255
_show = np.asarray(Image.open(T + 'show.png').convert('RGB')).astype(float) / 255
def adcol(n): im = _show if n in ART else _led; u0, v0, u1, v1, _ = (ART if n in ART else ADS)[n]; H, W = im.shape[:2]; p = im[int((1 - v1) * H):int((1 - v0) * H), int(u0 * W):int(u1 * W)] ** 2.2; return p.reshape(-1, 3).mean(0)
U = atlas.nuv
CREAM, WHITE, DARK, STONE, BLACK = (.60, .53, .41), (.72, .72, .72), (.030, .030, .034), (.42, .38, .32), (.012, .012, .014)
GOLD = np.array([1., .47, .12]); AMBER = np.array([1., .38, .07]); WARMW = np.array([1., .72, .42]); PINK = np.array([1., .42, .70]); PURPLE = np.array([.50, .20, 1.])
K = lambda c, s=1.: (lambda h, H: np.broadcast_to(np.asarray(c, float) * s, (len(h), 3)))
def Zone(x, y):
    if y > 1500: return 'n'
    if x > -350: return 'sphere' if y > 700 else 'se_far'
    if y > 700: return 'w' if x < -770 else 'e'
    if y > -230: return 'sw' if x < -770 else 'se'
    return 's'

def outward(ring): e = np.roll(ring, -1, 0) - ring; L = np.hypot(*e.T); return np.stack([e[:, 1], -e[:, 0]], 1) / np.maximum(L, 1e-9)[:, None], L
def edge(ring, d, minL=0.):
    """Index of the wall that faces direction d best, weighted by its length."""
    n, L = outward(ring); d = np.asarray(d, float) / np.hypot(*d); s = np.clip(n @ d, 0, 1) ** 3 * np.sqrt(L) * (L >= minL); return int(s.argmax())
def onwall(ring, d, z, t=.5, out=.4, minL=0.): k = edge(ring, d, minL); return on_edge(ring[k], ring[(k + 1) % len(ring)], z, t, out)
def band(ring, z, h, color, level, out=.3, mat=NEON, only=None, closed=True):
    """Thin light line around a building."""
    r = offset(ring, out) if closed else offset_open(ring, out); n = len(r); ks = range(n if closed else n - 1) if only is None else only
    for k in ks:
        a, b = r[k], r[(k + 1) % n]
        if np.hypot(*(b - a)) < .3: continue
        add(mat, [[*a, z], [*b, z], [*b, z + h], [*a, z + h]], [[0, 1, 2], [0, 2, 3]], np.broadcast_to(U(color, level), (4, 2)), (0, 0, 1))
def letters(pl, s, font='futurab', size=5., color='white', level=.3, depth=.5, d0=.2, track=0., align='c', mat=NEON, side=DARK, y=0., x=0., outline=None, **k):
    p = text(s, font, size, track, align, **k); p = shapely.affinity.translate(p, x, y); flat(mat, pl, p, depth, d0, U(color, level), side=(TRIM, (0, 0), side) if depth else None)
    if outline: flat(mat, pl, p.buffer(size * .05).difference(p.buffer(size * .015)), .05, d0 + depth, U(*outline))
    b = p.bounds; c = pl.at((b[0] + b[2]) / 2, (b[1] + b[3]) / 2, 2.5); lamp(*c, np.array(atlas.NEON[color]), level * 8 * p.area * .35, size)
    return p
def piers(ring, z0, z1, step, color='gold', out=.25, w=.34):
    """Vertical light on the piers of a hotel tower: bright at the foot, fading upwards, and again under the cornice."""
    n, L = outward(ring); H = z1 - z0
    for k in range(len(ring)):
        if L[k] < step * .8: continue
        pl, l = on_edge(ring[k], ring[(k + 1) % len(ring)], z0, .5, out); m = max(1, round(l / step))
        for x in (np.arange(m + 1) / m - .5) * (l - 1.):
            for a, b, lv in ((0, 9, .20), (9, 20, .11), (20, 36, .03), (H - 34, H - 22, .03), (H - 22, H - 9.6, .11)): flat(NEON, pl, shapely.box(x - w / 2, a, x + w / 2, b), 0, 0, U(color, lv))
def rail(pl, w, z, n=6, h=1.2, col=DARK):
    """Steel frame that carries roof letters."""
    for x in np.linspace(-w / 2, w / 2, n): beam(TRIM, pl.at(x, z - h, .1), pl.at(x, z, .1), .15, col=col); beam(TRIM, pl.at(x, z - h, -2.5), pl.at(x, z, .1), .12, col=col)
    beam(TRIM, pl.at(-w / 2, z, .1), pl.at(w / 2, z, .1), .2, col=col)
def screen(pl, w, h, name, frame=.45, depth=1.2, col=DARK, glow=1., cover=True, back=True, x=0., y=0.):
    """LED wall centred on the plane; the picture is cropped (not stretched) to the wall's shape."""
    u0, v0, u1, v1, a = (ART if name in ART else ADS)[name]; r = w / h
    if cover:
        if r > a: m = (v1 - v0) * (1 - a / r) / 2; v0, v1 = v0 + m, v1 - m
        else: m = (u1 - u0) * (1 - r / a) / 2; u0, u1 = u0 + m, u1 - m
    q = np.array([[x - w / 2, y - h / 2], [x + w / 2, y - h / 2], [x + w / 2, y + h / 2], [x - w / 2, y + h / 2]]); add(SHOW if name in ART else LED, pl.at(q[:, 0], q[:, 1], np.full(4, depth + .05)), [[0, 1, 2], [0, 2, 3]], [[u0, v0], [u1, v0], [u1, v1], [u0, v1]], pl.n)
    if back: flat(TRIM, pl, shapely.box(x - w / 2 - frame, y - h / 2 - frame, x + w / 2 + frame, y + h / 2 + frame), depth, 0, col=col, side=(TRIM, (0, 0), col))
    if glow: lamp(*pl.at(x, y, depth + 3), adcol(name), glow * 1.1 * w * h, max(w, h) * .45)
ROOFGLOW = np.array([.050, .046, .050])   # equipment lamps and sky light on tower roofs
def tower(ring, H, tile, bay=4.2, fl=3.2, glow=None, z0=None, seed=0, crown=((0, 0), (.5, .0), (.5, 1.4), (0, 1.4)), trim=CREAM, roof=True, col=(1, 1, 1), rows=None, top=None, sink=3., cglow=None, skip=()):
    """Extruded tower with a facade tile, a crown profile (outward, height) and a roof."""
    ring = np.asarray(ring, float); z0 = float(np.min(ground(ring[:, 0], ring[:, 1]))) if z0 is None else z0; z1 = z0 + H
    n = len(ring)
    if skip:
        for k in range(n):
            if k not in skip: wall('M_Fac_' + tile, ring[[k, (k + 1) % n]], z0 - sink, z1, bay, fl, glow=glow, seed=seed + k, closed=False, col=col, zfoot=z0, rows=rows)
    else: wall('M_Fac_' + tile, ring, z0 - sink, z1, bay, fl, glow=glow, seed=seed, col=col, zfoot=z0, rows=rows)
    if crown: loft(TRIM, ring, [(o, z1 + z) for o, z in crown], trim, glow=cglow)
    zt = z1 + (crown[-1][1] - 1. if crown else 0)
    if roof: cap('M_Roof', Polygon(ring), zt, (.45, .45, .45), uv=lambda v: v / 32, glow=ROOFGLOW)
    if top:
        p = Polygon(ring).buffer(-top[0], join_style=2)
        for g in (p.geoms if hasattr(p, 'geoms') else [p]):
            if g.area > 40: r = ccw(g, .5); loft(TRIM, r, [(0, zt), (0, zt + top[1])], top[2] if len(top) > 2 else STONE); cap('M_Roof', Polygon(r), zt + top[1], (.4, .4, .4), uv=lambda v: v / 32, glow=ROOFGLOW)
    return ring, z0, z1
def arcade(pl, w, h, n, z=0., rise=.5, pier=.28, col=CREAM, glow=None, back='gold', blevel=.03, depth=.8, pointed=False, mat=TRIM, inner=None):
    """Row of arches cut in a wall panel, warm light behind."""
    s = w / n; g = shapely.box(-w / 2, z, w / 2, z + h); hs = []
    for i in range(n):
        x = -w / 2 + (i + .5) * s; r = min(s * (1 - pier) / 2, h * .55); a = np.linspace(0, math.pi, 9); top = z + h - r * (1.35 if pointed else 1.12) - .06 * h
        arc = [(x + r * math.cos(t), top + r * (math.sin(t) ** (.8 if pointed else 1)) * (1.25 if pointed else 1)) for t in a]; hs.append(Polygon([(x - r, z), (x + r, z)] + arc).buffer(0))
    flat(mat, pl, g.difference(unary_union(hs)), depth, 0, col=col, side=(mat, (0, 0), tuple(np.array(col) * .6)), glow=glow)
    if inner is not None: add('M_Fac_shops', pl.at([-w / 2, w / 2, w / 2, -w / 2], [z, z, z + h, z + h], np.full(4, -.6)), [[0, 1, 2], [0, 2, 3]], [[0, 0], [n / 16., 0], [n / 16., .20], [0, .20]], pl.n)
    elif back: flat(NEON, pl, unary_union(hs), 0, -.6, U(back, blevel))
def columns(pl, xs, h, r, z=0., d=.9, col=CREAM, glow=None, seg=10):
    for x in xs: c = pl.at(x, z, d); lathe(TRIM, c, [(r * 1.35, 0), (r * 1.35, r * .5), (r, r * .8), (r * .98, h * .5), (r * .85, h - r * 1.4), (r * 1.4, h - r * .6), (r * 1.4, h)], seg, col, glow=glow)
def gable(pl, w, h, z, col=CREAM, depth=1.2, glow=None, d0=0.): flat(TRIM, pl, Polygon([(-w / 2, z), (w / 2, z), (0, z + h)]), depth, d0, col=col, side=(TRIM, (0, 0), col), glow=glow)
def rect(cx, cy, l, w, yaw=0.): c, s = math.cos(yaw), math.sin(yaw); return np.array([[-l / 2, -w / 2], [l / 2, -w / 2], [l / 2, w / 2], [-l / 2, w / 2]]) @ np.array([[c, s], [-s, c]]) + (cx, cy)
def poly(key): p = osm_poly(key); return p
REL = {}
def relief(e, zg, z1, sh, col, glow, seed, kind=None):
    """Facade depth for walls beside the circuit: canopy with downlights, then one of five upper-wall treatments."""
    pl, L = on_edge(e[0], e[1], zg, .5, 0.); c = tuple(np.array(col) * 1.05); dk = tuple(np.array(col) * .5); H = z1 - zg; b = sh + .5 if sh else .6; kind = seed % 5 if kind is None else kind; g = np.random.default_rng(seed); up = lambda s, r=2.6: (lambda h, HH: (np.exp(-np.maximum(h - b, 0) / r) * s)[:, None] * WARMW); tn = [(1., .72, .42), (1., .80, .58), (.75, .85, 1.), (1., .62, .30)][seed % 4]; up = lambda s, r=2.6: (lambda h, HH: (np.exp(-np.maximum(h - b, 0) / r) * s)[:, None] * np.array(tn))
    if sh and L > 6:
        flat(TRIM, pl, shapely.box(-L / 2 + .3, sh - .35, L / 2 - .3, sh + .15), 1.7, 0, col=dk, side=(TRIM, (0, 0), dk)); n = max(1, int(L / 3.2))
        for x in (np.arange(n) + .5) / n * L - L / 2: q = pl.at([x - .16, x + .16, x + .16, x - .16], [sh - .37] * 4, [.9, .9, 1.25, 1.25]); add(NEON, q, [[0, 1, 2], [0, 2, 3], [0, 2, 1], [0, 3, 2]], np.broadcast_to(U('warm', .5), (4, 2)), (0, 0, -1))
        for x in np.arange(-L / 2 + 2, L / 2, 9.): lamp(*pl.at(x, sh - 1.2, 1.4), WARMW, 5, 1.2)
    if H - b < 2.5: return
    if kind == 0:                                              # pilasters, tall recessed panels, uplights
        n = max(1, round(L / 6.2)); w = L / n
        for i in range(n + 1): x = -L / 2 + i * w; x = np.clip(x, -L / 2 + .45, L / 2 - .45); flat(TRIM, pl, shapely.box(x - .45, 0 if not sh else sh, x + .45, H - .9), .38, 0, col=c, side=(TRIM, (0, 0), c), glow=up(.55))
        for i in range(n): x = -L / 2 + (i + .5) * w; flat(TRIM, pl, shapely.box(x - w * .30, b + .7, x + w * .30, H - 1.7), 0, .06, col=dk, glow=up(.22)); flat(TRIM, pl, shapely.box(x - w * .34, b + .4, x + w * .34, H - 1.4).difference(shapely.box(x - w * .30, b + .7, x + w * .30, H - 1.7)), .16, 0, col=c, side=(TRIM, (0, 0), dk), glow=up(.4))
        flat(TRIM, pl, shapely.box(-L / 2, H - 1.3, L / 2, H - .85), .45, 0, col=c, side=(TRIM, (0, 0), dk))
    elif kind == 1:                                            # vertical fins in front of a dark screen, light line below
        flat(TRIM, pl, shapely.box(-L / 2 + .4, b, L / 2 - .4, H - .8), 0, .05, col=dk)
        for x in np.arange(-L / 2 + .8, L / 2 - .5, 1.7): beam(TRIM, pl.at(x, b, .32), pl.at(x, H - .7, .32), .16, .5, col=c, glow=tuple(np.array(tn) * .12))
        flat(NEON, pl, shapely.box(-L / 2 + .4, b - .02, L / 2 - .4, b + .10), 0, .62, U(['warm', 'magenta', 'cyan', 'gold'][seed % 4], .11))
    elif kind == 2:                                            # framed posters and a row of small windows
        n = max(1, int(L / 9.5)); w = L / n
        for i in range(n):
            x = -L / 2 + (i + .5) * w; h = min(H - b - 1.6, 4.6); y = b + .6 + h / 2; flat(TRIM, pl, shapely.box(x - w * .36, y - h / 2 - .2, x + w * .36, y + h / 2 + .2), .25, 0, col=DARK, side=(TRIM, (0, 0), DARK))
            if g.random() < .5: screen(pl, w * .70, h, ['gp_wide', 'race_fans', 'abstract_a', 'abstract_b', 'blvd', 'miracle', 'exchange'][int(g.integers(7))], x=x, y=y, depth=.28, frame=.05, back=False, glow=.5)
            else: flat(TRIM, pl, shapely.box(x - w * .33, y - h / 2, x + w * .33, y + h / 2), 0, .27, col=dk, glow=up(.5, 2))
        flat(TRIM, pl, shapely.box(-L / 2, H - 1.2, L / 2, H - .8), .3, 0, col=c, side=(TRIM, (0, 0), dk))
    elif kind == 3:                                            # glass front with mullions
        flat('M_Fac_office', pl, shapely.box(-L / 2 + .3, b, L / 2 - .3, H - .9), 0, .06, uvmap=lambda v: np.stack([(v[:, 0] / 3.2 + seed) / 16, v[:, 1] / 3.4 / 16], 1), col=(1, 1, 1))
        for x in np.arange(-L / 2 + .3, L / 2, 3.2): beam(TRIM, pl.at(x, b, .12), pl.at(x, H - .9, .12), .10, .2, col=(.30, .31, .33))
        for y in np.arange(b, H - .8, 3.4): beam(TRIM, pl.at(-L / 2 + .3, y, .12), pl.at(L / 2 - .3, y, .12), .2, .14, col=(.30, .31, .33))
    else:                                                      # arched blind arcade
        n = max(1, round(L / 5.2)); h = min(H - b - 1.2, 5.6); arcade(pl, L - .4, h, n, b, pier=.26, col=c, glow=up(.42), back=None, depth=.35); flat(TRIM, pl, shapely.box(-L / 2, b + h + .1, L / 2, b + h + .5), .5, 0, col=c, side=(TRIM, (0, 0), dk))
def podium(key, H, style='trim', shop=True, col=CREAM, glow=None, near=95., crown=((0, 0), (.6, 0), (.6, 1.1), (0, 1.1)), z0=None, tol=.8, roofcol=.55, cut=None, seed=1, sh=5.2, far='M_Blank', aerial=True, clip=True, name=None):
    """Low casino building: shop fronts where it faces the circuit, plain walls elsewhere, real roof from the aerial photo."""
    p = osm_poly(key) if isinstance(key, str) else key; p = p.difference(CORRIDOR.buffer(1.0)) if clip else p; p = p.difference(cut) if cut is not None else p
    if glow is not None: gl0 = glow; glow = lambda h, HH: gl0(h, HH) * .36
    for g in (p.geoms if hasattr(p, 'geoms') else [p]):
        if g.area < 30: continue
        ring = ccw(g, tol); zb = float(np.min(ground(ring[:, 0], ring[:, 1]))) if z0 is None else z0; z1 = float(np.median(ground(ring[:, 0], ring[:, 1]))) + H; n = len(ring); nr, L = outward(ring)
        mid = (ring + np.roll(ring, -1, 0)) / 2; d, _, w, _ = track(mid[:, 0], mid[:, 1]); q = np.stack([TX, TY], 1)[TREE.query(mid)[1]] - mid; f = (q * nr).sum(1) / np.maximum(np.hypot(*q.T), 1)
        for k in range(n):
            if L[k] < .2: continue
            e = ring[[k, (k + 1) % n]]; ez = float(np.min(ground(e[:, 0], e[:, 1]))); s = shop and d[k] - w[k] < near and f[k] > .25
            if s: wall('M_Fac_shops', e, ez - .5, ez + sh, 4.6, sh, (16, 4), closed=False, seed=seed + k, rows=2); band(e, ez + sh * .84, .18, ['warm', 'magenta', 'gold', 'cyan', 'white'][(k * 7 + seed) % 5], .11, .25, closed=False, only=[0])
            if (s or (d[k] - w[k] < 75 and f[k] > .15)) and L[k] > 4 and z1 - ez > 5.5: relief(e, ez, z1, sh if s else 0., col, glow, seed + k, REL.get(key if isinstance(key, str) else name))
            wall(far if not s or style == 'trim' else 'M_Fac_' + style, e, ez + sh if s else zb - 2, z1, 8. if far == 'M_Blank' else 4., 4., (4, 4) if style == 'trim' or not s else (16, 16), closed=False, seed=seed, glow=glow if s or glow is None else (lambda h, HH: glow(h, HH) * .35), col=col, zfoot=ez, fit=False, vfit=False)
        if name or isinstance(key, str): ROOFS[name or key] = z1 + (crown[-1][1] - .6 if crown else 0)
        if crown: loft(TRIM, ring, [(o, z1 + z) for o, z in crown], tuple(np.array(col) * .9))
        with use('ground' if aerial else None): cap('M_Aerial' if aerial else 'M_Roof', g.simplify(tol), z1 + (crown[-1][1] - .6 if crown else 0), (roofcol,) * 3, uv=aerial_uv if aerial else (lambda v: v / 32))
    return p
# ground and roof picture: window of the public-domain NAIP aerial, light baked per pixel (aerial.py), stored at 4x so dark values keep precision
GX0, GY0, GX1, GY1 = -1540., -1110., 1250., 2640.
def aerial_uv(v): return np.clip(np.stack([(v[:, 0] - GX0) / (GX1 - GX0), (v[:, 1] - GY0) / (GY1 - GY0)], 1), .001, .999)
material('M_Aerial', unlit=True, map=T + 'aerial.webp', base=(.25, .25, .25), bake=False, vcol=False)

# ---------------------------------------------------------------- landmark registry and small helpers
DONE, HERO = set(), []             # OSM keys that the generic builder skips; landmark functions
def used(*k): DONE.update(k)
def hero(*keys):
    def w(f): used(*keys); HERO.append(f); return f
    return w
def have(k): return (k[0], int(k[1:])) in WAY
def R(k, t=.6): return ccw(osm_poly(k), t)
def tint(c, s, reach=30., top=.3, base=.3):
    """Wall wash of one colour: strongest at the foot, some at the cornice, base in between."""
    c = np.asarray(c, float); return lambda h, H: (base * .5 + (1.15 - base * .5) * np.exp(-np.maximum(h, 0) / (reach * .8)) + top * 1.5 * np.exp(-np.maximum(H - h, 0) / (reach * .3)))[:, None] * c * s
def gold(s, reach=30., top=.5, base=.35): return tint(GOLD, s, reach, top, base)
OLIVE = np.array([1., .56, .17])   # warm white floods on beige stone, as the 2026 aerials show it
def at(x, y, chunk='hero'): return use(chunk, Zone(x, y))
def named(s, **kw): return [f'{k[0]}{k[1]}' for k, e in WAY.items() if s in e.get('tags', {}).get('name', '') and all(q in e['tags'] for q in kw)]
ROOFS = {}                         # OSM key -> roof height, for the roof equipment
LAKE = {}                          # filled by heroes_s.lake(): poly, z
