"""Facade tiles. RGB = surface colour (or the lit room), ALPHA = 1 where a room is lit, so wall light never dims windows.
Everything is drawn from numbers; no photo or video frame is used as a texture."""
import os, sys, subprocess, numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); TEX = os.path.join(HERE, 'build/tex'); os.makedirs(TEX, exist_ok=True)
LIT = .11    # the 2026 aerial shots show very few lit rooms: hotels are washed gold, windows dark
def srgb(c): c = np.clip(c, 0, 1); return np.where(c <= .0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - .055)
def lin(h): c = np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)]) / 255; return np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)
def ss(a, b, x): t = np.clip((x - a) / (b - a + 1e-9), 0, 1); return t * t * (3 - 2 * t)
def bump(x, a, b, e): return ss(a - e, a + e, x) * (1 - ss(b - e, b + e, x))
def noise(h, w, f, rng, oct=4):
    out = np.zeros((h, w)); amp = 1.; tot = 0
    for o in range(oct):
        n = f * 2 ** o; g = rng.random((n, n)); y = np.arange(h) / h * n; x = np.arange(w) / w * n; i, j = y.astype(int), x.astype(int); a, b = y - i, x - j; a = a * a * (3 - 2 * a); b = b * b * (3 - 2 * b)
        g00 = g[i % n][:, j % n]; g10 = g[(i + 1) % n][:, j % n]; g01 = g[i % n][:, (j + 1) % n]; g11 = g[(i + 1) % n][:, (j + 1) % n]
        out += amp * ((g00 * (1 - a)[:, None] + g10 * a[:, None]) * (1 - b) + (g01 * (1 - a)[:, None] + g11 * a[:, None]) * b); tot += amp; amp *= .55
    return out / tot
WARM = np.array([1, .66, .34]); SOFT = np.array([1, .80, .56]); COOL = np.array([.80, .90, 1.]); TV = np.array([.42, .58, 1.])

class Tile:
    def __init__(s, bays=16, floors=16, px=1024, seed=1, ss_=2):
        s.B, s.L, s.px, s.k = bays, floors, px, ss_; n = px * ss_; s.n = n; s.rng = np.random.default_rng(seed)
        y, x = np.mgrid[0:n, 0:n]; s.X = (x + .5) / n * bays; s.Y = (n - y - .5) / n * floors          # Y grows upwards
        s.i, s.j = np.floor(s.X).astype(int), np.floor(s.Y).astype(int); s.u, s.v = s.X - s.i, s.Y - s.j
        s.ex, s.ey = bays / n, floors / n; s.rgb = np.zeros((n, n, 3)); s.a = np.zeros((n, n))
    def r(s, lo=0., hi=1.): return (lo + (hi - lo) * s.rng.random((s.L, s.B)))[s.j, s.i]
    def fill(s, color, var=.06, f=8): s.rgb[:] = (color if not isinstance(color, str) else lin(color)) * (1 + var * 2 * (noise(s.n, s.n, f, s.rng) - .5))[..., None]
    def put(s, mask, color): m = np.clip(mask, 0, 1)[..., None]; s.rgb = s.rgb * (1 - m) + (lin(color) if isinstance(color, str) else color) * m; s.a *= 1 - m[..., 0]
    def shade(s, mask, k): s.rgb *= (1 - np.clip(mask, 0, 1) * (1 - k))[..., None]
    def rect(s, x0, x1, y0, y1, e=1.): return bump(s.u, x0, x1, e * s.ex) * bump(s.v, y0, y1, e * s.ey)
    def rooms(s, x0, x1, y0, y1, lit=.35, gain=1., glass=(.010, .013, .022), mull=2, warm=.75, reveal=True, sky=.02, group=1, curtain=(.20, .17, .14)):
        """Windows with rooms behind them: some dark, some lit, curtains half open, lamps, the odd television."""
        lit = lit * LIT
        m = s.rect(x0, x1, y0, y1); w = np.clip((s.u - x0) / (x1 - x0), 0, 1); h = np.clip((s.v - y0) / (y1 - y0), 0, 1)
        gi = s.i // group; q = lambda: s.rng.random((s.L, s.B // group + 1))[s.j, gi]
        on = q() < lit; c1, c2, br, op, lx, tint, tv = q(), q(), q(), q(), q(), q(), q()
        dark = np.array(glass) * (1 + 1.2 * h[..., None]) + np.array([.35, .42, .75]) * (sky * h ** 2)[..., None]
        closed = c1 < .55; cw = np.where(closed, 1., .10 + .28 * c2); fold = .82 + .18 * np.sin(w * (x1 - x0) * 90 + c2 * 9)
        curt = ss(cw + .02, cw - .02, w) + ss(1 - cw * .9 - .02, 1 - cw * .9 + .02, w); curt = np.clip(curt, 0, 1)
        dark = dark * (1 - .75 * curt[..., None]) + np.array(curtain) * (curt * fold * .13)[..., None]
        k = np.clip((warm - tint) * 2 + .5, 0, 1)[..., None]; col = SOFT * (1 - k) + WARM * k; col = np.where((tint > .95)[..., None], COOL, col)
        inside = (.35 + .65 * h ** 1.5) * (1 - .35 * np.abs(w - lx)) + 1.6 * np.exp(-((w - lx) ** 2 * 60 + (h - .38) ** 2 * 45)); level = (.16 + 1.0 * br ** 2.0) * gain
        room = col * (level * inside)[..., None]; back = noise(s.n, s.n, 96, s.rng, 2); room *= (.65 + .7 * back)[..., None]
        shut = col * np.array([1, .92, .80]) * (level * .55 * fold * (.6 + .4 * h))[..., None]; lit_rgb = room * (1 - curt[..., None]) + shut * curt[..., None]
        lit_rgb = np.where((on & (tv < .10))[..., None], TV * (.22 * gain * (.5 + .5 * h))[..., None], lit_rgb)
        c = np.where(on[..., None], lit_rgb, dark)
        if mull: f = (np.abs((w * mull) % 1 - .5) > .5 - .035 * mull / 2 / max(x1 - x0, .3)) | (h < .03); c = np.where(f[..., None], np.array(glass) * 1.6, c); on = on & ~f
        s.rgb = s.rgb * (1 - m[..., None]) + c * m[..., None]; s.a = s.a * (1 - m) + m * np.where(on, 1., 0.)
        if reveal: t = .035; s.shade(s.rect(x0, x1, y1 - t, y1), .35); s.shade(s.rect(x0, x0 + t, y0, y1), .55)
        return m
    def save(s, name, q=82):
        k, n = s.k, s.px; f = lambda A: A.reshape(n, k, n, k, -1).mean((1, 3)); rgb, a = f(s.rgb), f(s.a[..., None])
        im = np.concatenate([srgb(rgb), np.clip(a, .02, 1)], 2); p = f'{TEX}/{name}.png'; Image.fromarray((im * 255 + .5).astype(np.uint8)).save(p)
        subprocess.run(['cwebp', '-quiet', '-exact', '-q', str(q), '-alpha_q', '70', '-m', '6', '-sharp_yuv', p, '-o', f'{TEX}/{name}.webp'], check=True); print(name, os.path.getsize(f'{TEX}/{name}.webp') // 1024, 'KB', flush=True)

T = {}
def tile(f): T[f.__name__] = f; return f
@tile
def caesars():
    # cream precast, dark bronze window strips running up between flat piers (Augustus, Octavius, Palace towers)
    t = Tile(16, 16, seed=3); t.fill('#d9cdb6', .05); t.shade(bump(t.v, .96, 1.01, t.ey), .72); t.put(t.rect(.18, .82, -.1, 1.1), '#4a4238'); t.put(t.rect(.18, .82, .0, .20), '#6b5f4e'); t.rooms(.21, .79, .22, .93, lit=.20, gain=.75, mull=2); t.shade(t.rect(.10, .16, -1, 2), .82); return t
@tile
def cream():
    # punched windows in cream stucco (Planet Hollywood and other older towers)
    t = Tile(16, 16, seed=5); t.fill('#dccfb4', .05); t.shade(bump(t.v, .965, 1.01, t.ey), .8); t.put(t.rect(.22, .78, .12, .86), '#c6b698'); t.rooms(.27, .73, .17, .82, lit=.22, gain=.85, mull=2); t.put(t.rect(.20, .80, .10, .135), '#e8dcc4'); return t
@tile
def paris():
    # Haussmann-like: tall windows, stone frames, iron balconies
    t = Tile(16, 16, seed=6); t.fill('#dcc59a', .05); t.shade(bump(t.v, .955, 1.01, t.ey), .7); t.put(t.rect(.26, .74, .05, .90), '#cdb58a'); t.rooms(.31, .69, .08, .86, lit=.24, gain=.8, mull=2, warm=.9)
    rail = t.rect(.24, .76, .05, .27) * (np.abs((t.u * 26) % 1 - .5) > .28); t.put(rail, '#1b1a1a'); t.put(t.rect(.24, .76, .26, .285), '#1b1a1a'); return t
@tile
def bellagio():
    # rooms read as pairs of tall dark panes in warm cream piers with a rose band
    t = Tile(16, 16, seed=8); t.fill('#dcc3a2', .05); t.shade(bump(t.v, .95, 1.01, t.ey), .75); t.put(t.rect(.12, .88, .02, .98), '#c69f80'); t.rooms(.15, .485, .13, .93, lit=.26, gain=.75, mull=1); t.rooms(.515, .85, .13, .93, lit=.26, gain=.75, mull=1); t.put(t.rect(.13, .87, .03, .12), '#a9876c'); return t
@tile
def bronze():
    # Wynn and Encore: copper-brown glass, a cream line at every floor
    t = Tile(16, 16, seed=9); t.fill('#3b2417', .10); t.rooms(.01, .99, .16, 1.0, lit=.30, gain=.62, glass=(.020, .010, .006), mull=2, warm=1., reveal=False, sky=.012, curtain=(.22, .12, .07)); t.put(bump(t.v, -.01, .13, t.ey), '#b59a78'); t.shade(bump(t.v, .13, .17, t.ey), .5); return t
@tile
def flamingo():
    t = Tile(16, 16, seed=11); t.fill('#d6c6b8', .04); t.put(bump(t.v, .30, 1.0, t.ey), '#8f7f76'); t.rooms(.07, .93, .33, .97, lit=.30, gain=.8, mull=3); t.put(t.rect(-.05, .055, -1, 2), '#cdbcae'); t.shade(bump(t.v, .27, .30, t.ey), .6); return t
@tile
def ribs():
    # Horseshoe (the former Bally's): dark glass between concrete ribs
    t = Tile(16, 16, seed=12); t.fill('#8d7a66', .06); t.put(t.rect(.12, 1.0, -1, 2), '#1d1713'); t.rooms(.14, .98, .20, .98, lit=.34, gain=.75, glass=(.012, .010, .010), mull=2); return t
@tile
def palazzo():
    t = Tile(16, 16, seed=14); t.fill('#cdb58d', .05); t.shade(bump(t.v, .95, 1.01, t.ey), .7); t.put(t.rect(.16, .84, -.1, 1.1), '#a08c6c'); t.rooms(.19, .48, .16, .90, lit=.24, gain=.8, mull=1); t.rooms(.52, .81, .16, .90, lit=.24, gain=.8, mull=1); t.put(t.rect(-.01, .035, -1, 2) + t.rect(.965, 1.01, -1, 2), '#dcc8a2'); return t
@tile
def venetian():
    t = Tile(16, 16, seed=15); t.fill('#d6cbb8', .05); t.shade(bump(t.v, .96, 1.01, t.ey), .75); t.put(t.rect(.17, .83, -.1, 1.1), '#a99c88'); t.rooms(.21, .79, .14, .90, lit=.26, gain=.75, mull=2); return t
@tile
def guitar_plain():
    # Hard Rock guitar tower, deep blue panels (glazed, interiors not finished: only a few work lights)
    t = Tile(16, 16, seed=17); t.fill('#0c1f4d', .12); g = t.r(.75, 1.25); t.rgb *= g[..., None]; t.rgb += np.array([.010, .022, .075]) * (t.v ** 2)[..., None]; t.rooms(.03, .97, .05, .97, lit=.05, gain=.5, glass=(.006, .014, .042), mull=2, warm=.2, reveal=False, sky=.05, curtain=(.02, .03, .06)); t.put(bump(t.v, -.01, .025, t.ey), '#1a2f66'); return t
@tile
def guitar_lines():
    t = guitar_plain(); t.put(bump(t.v, -.01, .16, t.ey), '#dfe6f0'); return t
@tile
def mirage():
    # former Mirage tower: new blue-green glass with thin white lines
    t = Tile(16, 16, seed=19); t.fill('#0e3a4e', .08); t.rooms(.02, .98, .14, 1.0, lit=.06, gain=.55, glass=(.006, .022, .032), mull=2, warm=.3, reveal=False, sky=.045, curtain=(.02, .04, .05)); t.put(bump(t.v, -.01, .10, t.ey), '#9fb2ba'); return t
@tile
def shell():
    # floors stripped to the slab: Mirage upper storeys, stadium decks
    t = Tile(16, 16, seed=20); t.fill('#6e685f', .1); d = bump(t.v, .14, .98, t.ey); t.put(d, (.012, .011, .010)); t.put(d * t.rect(.06, .94, .2, .8) * (t.r() < .5), '#2d2a26'); on = t.r() < .10; glow = d * on * np.exp(-((t.u - .5) ** 2 * 6 + (t.v - .9) ** 2 * 8)); t.rgb += np.array([1., .86, .62]) * (glow * .55)[..., None]; t.a = np.maximum(t.a, np.clip(glow * 3, 0, 1)); t.put(t.rect(-.03, .05, -1, 2), '#5d574e'); return t
@tile
def cosmo():
    # dark blue-grey glass behind continuous balconies
    t = Tile(16, 16, seed=22); t.fill('#141a22', .1); t.rooms(.02, .98, .22, .97, lit=.24, gain=.62, glass=(.008, .011, .018), mull=3, warm=.6, reveal=False, sky=.03); t.put(bump(t.v, -.01, .055, t.ey), '#8d949c'); t.put(bump(t.v, .055, .24, t.ey) * .55, (.030, .036, .046)); t.put(t.rect(-.02, .03, -1, 2), '#39414a'); return t
@tile
def aria():
    # stacked glass with horizontal metal sunshades that catch the light
    t = Tile(16, 16, seed=23); t.fill('#1d242b', .08); t.rooms(.02, .98, .12, .98, lit=.30, gain=.72, glass=(.010, .014, .020), mull=3, warm=.5, reveal=False, sky=.035); t.put(bump(t.v, .00, .05, t.ey), '#a7b0b8'); t.put(bump(t.v, .52, .555, t.ey), '#7d868f'); return t
@tile
def vdara():
    t = Tile(16, 16, seed=24); t.fill('#2a3036', .06); t.rooms(.02, .98, .16, 1., lit=.28, gain=.65, mull=2, warm=.5, reveal=False); k = t.r() < .42; t.put(t.rect(.0, .5, .0, .5) * k, '#a9b0b5'); t.put(bump(t.v, -.01, .14, t.ey), '#c2c7ca'); return t
@tile
def ti():
    t = Tile(16, 16, seed=26); t.fill('#a8785a', .05); t.shade(bump(t.v, .96, 1.01, t.ey), .8); t.put(t.rect(.20, .80, .10, .90), '#cdb596'); t.rooms(.26, .74, .16, .84, lit=.26, gain=.85, mull=2); return t
@tile
def harrahs():
    t = Tile(16, 16, seed=27); t.fill('#c9bbab', .05); t.put(t.rect(.14, .86, .0, 1.), '#9d9083'); t.rooms(.18, .82, .20, .92, lit=.30, gain=.8, mull=2); return t
@tile
def linq():
    t = Tile(16, 16, seed=28); t.fill('#cfd3d8', .04); t.put(t.rect(.20, .80, -1, 2), '#6e757e'); t.rooms(.22, .78, .18, .94, lit=.32, gain=.85, mull=2, warm=.55); return t
@tile
def mgm():
    t = Tile(16, 16, seed=29); t.fill('#0c3a26', .08); t.rooms(.02, .98, .20, 1., lit=.24, gain=.55, glass=(.004, .022, .012), mull=2, warm=.7, reveal=False, sky=.02); t.put(bump(t.v, -.01, .16, t.ey), '#1d6a45'); return t
@tile
def condo():
    # residential and time-share towers: balconies and glass
    t = Tile(16, 16, seed=31); t.fill('#a39c92', .05); t.put(t.rect(.06, .94, .10, .96), '#3a3835'); t.rooms(.09, .60, .12, .93, lit=.40, gain=.85, mull=2, warm=.6); t.rooms(.66, .91, .30, .93, lit=.34, gain=.7, mull=1, warm=.6); t.put(t.rect(.05, .62, .08, .30) * .5, (.05, .055, .06)); return t
@tile
def office():
    t = Tile(16, 16, seed=32); t.fill('#4a4f55', .06); t.rooms(.02, .98, .30, .95, lit=.30, gain=.8, mull=2, warm=.1, reveal=False, group=4); return t
@tile
def apartments():
    # two and three storey stucco blocks: porch lights, few windows
    t = Tile(16, 4, seed=33); t.fill('#b59b7c', .10); r = t.r(); t.shade(bump(t.v, .95, 1.01, t.ey), .7); t.rooms(.30, .72, .28, .80, lit=.45, gain=.8, mull=2); s = r < .22; t.put(t.rect(.18, .84, .02, .97) * s, '#3c3127'); t.put(t.rect(.38, .60, .02, .74) * s, '#5e3b28')
    g = np.exp(-(((t.u - .74) * 1.4) ** 2 * 26 + (t.v - .70) ** 2 * 20)) * s; t.rgb += np.array([1., .70, .38]) * (g * .55)[..., None]; t.a = np.maximum(t.a, np.clip(g * 2.5 - .4, 0, 1)); return t
@tile
def garage():
    # open parking decks lit by LED battens
    t = Tile(8, 8, seed=34); t.fill('#a69f94', .07); d = bump(t.v, .34, .95, t.ey); inside = np.array([.62, .68, .70]) * (.07 + .35 * np.exp(-((t.v - .95) * 3.2) ** 2) * (.6 + .4 * np.cos((t.u - .5) * 6.28)))[..., None]
    k = noise(t.n, t.n, 32, t.rng, 2); t.rgb = t.rgb * (1 - d[..., None]) + inside * (.55 + .7 * k)[..., None] * d[..., None]; t.a = np.maximum(t.a, d * .85); t.put(t.rect(.0, .07, .2, 1.), '#8d867c'); lm = t.rect(.36, .64, .895, .925); t.put(lm, (.95, 1., 1.)); t.a = np.maximum(t.a, lm)
    car = bump(t.u, .16 + .08 * t.r(), .72, t.ex) * bump(t.v, .30, .50 + .06 * t.r(), t.ey) * (t.r() < .6); t.put(car * d, np.array([.03, .03, .035])); return t
@tile
def shops():
    # street-level glass fronts: interiors, mullions, fascia; 4 rows of variants
    t = Tile(16, 4, seed=35); t.fill('#5a5148', .05); m = t.rect(.03, .97, .04, .72); k = noise(t.n, t.n, 40, t.rng, 3); hue = t.r(); br = t.r(.2, .8); c = np.where((hue < .5)[..., None], SOFT, np.where((hue < .8)[..., None], np.array([1, .93, .85]), np.array([.95, .55, .85])))
    room = c * (br * (.25 + .95 * k ** 2) * (.55 + .6 * t.v))[..., None]; on = t.r() < .7; col = np.where(on[..., None], room, np.array([.02, .022, .03])); f = (np.abs((t.u * 3) % 1 - .5) > .475) | (np.abs(t.v - .50) < .008); col = np.where(f[..., None], .03, col)
    t.rgb = t.rgb * (1 - m[..., None]) + col * m[..., None]; t.a = m * on * ~f; t.put(t.rect(-.01, 1.01, .75, .93), '#2b2622'); return t
@tile
def blank():
    # tilt-up walls, sheds, service sides: faint panel joints
    t = Tile(4, 4, seed=36); t.fill('#a89c8c', .12, 6); t.shade((np.abs(t.u - .5) > .494) + bump(t.v, .0, .012, t.ey), .6); return t
@tile
def roof():
    t = Tile(4, 4, seed=37); t.fill('#8e877c', .22, 5); j = noise(t.n, t.n, 48, t.rng, 2); t.rgb *= (.85 + .3 * j)[..., None]; return t

if __name__ == '__main__':
    for n in (sys.argv[1:] or T): T[n]().save(n, 78 if n in ('roof', 'blank') else 82)
