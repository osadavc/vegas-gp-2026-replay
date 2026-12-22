"""Neon palette, LED-wall atlas (own typographic designs, no copied advertising) and leaf / light-dot textures."""
import json, math, os, subprocess, sys, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from textures import TEX, srgb, lin, noise
S = '/System/Library/Fonts/Supplemental/'
FN = dict(futura=(S + 'Futura.ttc', 2), futurac=(S + 'Futura.ttc', 4), din=(S + 'DIN Condensed Bold.ttf', 0), didot=(S + 'Didot.ttc', 2), snell=(S + 'SnellRoundhand.ttc', 2), impact=(S + 'Impact.ttf', 0), copper=(S + 'Copperplate.ttc', 0), rounded=(S + 'Arial Rounded Bold.ttf', 0), helv=('/System/Library/Fonts/HelveticaNeue.ttc', 1), bodoni=(S + 'Bodoni 72.ttc', 2), signp=(S + 'SignPainter.ttc', 0), avenir=('/System/Library/Fonts/Avenir Next.ttc', 8))
def font(n, s): return ImageFont.truetype(FN[n][0], int(s), index=FN[n][1])

# ---- neon palette: columns = colours, rows = brightness. One draw call for every tube, letter and light line.
NEON = dict(red=(1, .05, .02), orange=(1, .27, .03), amber=(1, .44, .08), gold=(1, .62, .17), warm=(1, .78, .48), white=(.92, .96, 1.), ice=(.55, .85, 1.), cyan=(.05, .75, 1.), blue=(.03, .10, 1.), violet=(.30, .04, 1.), magenta=(1, .03, .62), pink=(1, .22, .50), green=(.04, 1, .16), lime=(.5, 1, .05), black=(.004, .004, .004), rose=(1, .12, .22))
LEVELS = (1., .6, .36, .2, .11, .06, .03, .015)
def palette():
    a = np.array([[srgb(np.array(c) * l) for c in NEON.values()] for l in LEVELS]); im = Image.fromarray((a * 255 + .5).astype(np.uint8)).resize((16 * 8, 8 * 8), 0); im.save(f'{TEX}/neon.png')
def nuv(color, level=1.):
    k = min(range(len(LEVELS)), key=lambda i: abs(math.log(LEVELS[i] / max(level, 1e-3)))); return ((list(NEON).index(color) + .5) / 16, 1 - (k + .5) / 8)

# ---- LED walls
ADS = {}
def ad(name, w, h): return lambda f: ADS.__setitem__(name, (w, h, f)) or f
def rgb(h): return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))
def grad(w, h, stops, ang=90):
    y, x = np.mgrid[0:h, 0:w]; a = math.radians(ang); t = (x / w - .5) * math.cos(a) + (y / h - .5) * math.sin(a) + .5; c = np.array([rgb(s) for s in stops], float); p = np.clip(t, 0, 1) * (len(c) - 1); i = np.clip(p.astype(int), 0, len(c) - 2); f = (p - i)[..., None]
    return Image.fromarray((c[i] * (1 - f) + c[i + 1] * f).astype(np.uint8))
def put(im, s, fn, size, xy, col='#ffffff', anchor='mm', width=None, stroke=0, sc=None):
    f = font(fn, size); d = ImageDraw.Draw(im); width = width or im.width * .92
    if width:
        b = d.textbbox((0, 0), s, font=f); f = font(fn, size * min(1.0 if not sc else 9, width / max(b[2] - b[0], 1)))
    d.text(xy, s, font=f, fill=col, anchor=anchor, stroke_width=stroke, stroke_fill=sc)
def rays(im, c, col, n=24, k=.5):
    w, h = im.size; o = Image.new('L', im.size); d = ImageDraw.Draw(o); R = w + h
    for i in range(n): a = 2 * math.pi * i / n; b = a + math.pi / n; d.polygon([c, (c[0] + R * math.cos(a), c[1] + R * math.sin(a)), (c[0] + R * math.cos(b), c[1] + R * math.sin(b))], fill=int(255 * k))
    im.paste(Image.new('RGB', im.size, col), (0, 0), o)
def checker(im, box, n, a='#ffffff', b='#111111'):
    x0, y0, x1, y1 = box; s = (y1 - y0) / n; d = ImageDraw.Draw(im); m = int((x1 - x0) / s) + 1
    for i in range(m):
        for j in range(n): d.rectangle([x0 + i * s, y0 + j * s, min(x0 + (i + 1) * s, x1), y0 + (j + 1) * s], fill=a if (i + j) % 2 else b)
def stripes(im, cols, ang, k=.35, n=9):
    w, h = im.size; d = ImageDraw.Draw(im); t = math.tan(math.radians(ang)); s = (w + h * abs(t)) / n
    for i in range(n): x = i * s - h * abs(t) * .5; d.polygon([(x, h), (x + s * k, h), (x + s * k + h * t, 0), (x + h * t, 0)], fill=cols[i % len(cols)])
def dots(im, col, n, r, seed=1):
    g = np.random.default_rng(seed); d = ImageDraw.Draw(im)
    for x, y, q in g.random((n, 3)): q = r * (.3 + q); d.ellipse([x * im.width - q, y * im.height - q, x * im.width + q, y * im.height + q], fill=col)

@ad('gp_tall', 192, 640)
def _(w, h):
    im = grad(w, h, ['#12002e', '#5c0a7a', '#ff2d87', '#ff9a3c']); checker(im, (0, h - 70, w, h), 3); put(im, 'LAS', 'futurac', 104, (w / 2, 90)); put(im, 'VEGAS', 'futurac', 84, (w / 2, 180), width=w * .9); put(im, 'GRAND', 'futurac', 74, (w / 2, 300), '#ffe14d', width=w * .9); put(im, 'PRIX', 'futurac', 104, (w / 2, 390), '#ffe14d'); put(im, '2026', 'futurac', 78, (w / 2, 505)); return im
@ad('gp_wide', 512, 256)
def _(w, h):
    im = grad(w, h, ['#ff2d87', '#7a0fb8', '#1b0a4a'], 0); stripes(im, ['#ff5fa2', '#a01ed0'], 30, .25); checker(im, (0, h - 36, w, h), 2); put(im, 'LAS VEGAS', 'futurac', 104, (w / 2, 74)); put(im, 'GRAND PRIX 2026', 'futurac', 78, (w / 2, 164), '#ffe14d', width=w * .9); return im
@ad('race_fans', 512, 192)
def _(w, h): im = grad(w, h, ['#ffffff', '#ffe9f3'], 90); put(im, 'WELCOME', 'futura', 74, (w / 2, 60), '#e6007e', width=w * .9); put(im, 'RACE FANS', 'futura', 74, (w / 2, 134), '#1b0a4a', width=w * .9); return im
@ad('caesars_tall', 208, 624)
def _(w, h):
    im = grad(w, h, ['#1b6fd1', '#58c6f2', '#ffe3b8', '#ff7a45']); d = ImageDraw.Draw(im); d.ellipse([w * .22, 250, w * .78, 250 + w * .56], fill='#fff4d2'); d.polygon([(0, 470), (60, 400), (110, 450), (170, 380), (w, 440), (w, h), (0, h)], fill='#e2543d'); d.polygon([(0, 540), (80, 490), (w, 530), (w, h), (0, h)], fill='#a82a37'); put(im, 'LIVE IN', 'didot', 40, (w / 2, 70)); put(im, 'THE', 'didot', 40, (w / 2, 115)); put(im, 'COLOSSEUM', 'didot', 60, (w / 2, 175), width=w * .9); put(im, 'NOV 21', 'didot', 54, (w / 2, 575)); return im
@ad('caesars_small', 256, 192)
def _(w, h): im = grad(w, h, ['#0ea5b8', '#22d3c5'], 0); ImageDraw.Draw(im).rectangle([0, h - 34, w, h], fill='#3dff4e'); put(im, 'POOL', 'avenir', 64, (w / 2, 62)); put(im, 'OASIS', 'avenir', 58, (w / 2, 118)); return im
@ad('horseshoe', 224, 640)
def _(w, h):
    im = Image.new('RGB', (w, h), '#f4f6ff'); d = ImageDraw.Draw(im); d.arc([w * .22, 60, w * .78, 60 + w * .72], 130, 410, fill='#c8102e', width=26); put(im, 'BIG', 'futurac', 118, (w / 2, 290), '#111111'); put(im, 'WINS', 'futurac', 104, (w / 2, 385), '#111111', width=w * .88); put(im, 'EVERY NIGHT', 'futurac', 40, (w / 2, 460), '#c8102e', width=w * .84); d.rectangle([0, h - 110, w, h], fill='#c8102e'); put(im, 'CASINO', 'futurac', 64, (w / 2, h - 56), width=w * .84); return im
@ad('paris_led', 256, 160)
def _(w, h): im = grad(w, h, ['#06183f', '#1b4fb8']); put(im, 'BON', 'didot', 54, (w / 2, 48), '#ffd36b'); put(im, 'APPETIT', 'didot', 50, (w / 2, 108), width=w * .88); return im
@ad('ph_led', 384, 256)
def _(w, h): im = grad(w, h, ['#c4001d', '#ff4b1f'], 30); rays(im, (w // 2, h), '#ff8a3d', 20, .5); put(im, 'SHOWTIME', 'impact', 92, (w / 2, 88), width=w * .9); put(im, 'TONIGHT 9 PM', 'impact', 50, (w / 2, 178), '#ffe14d', width=w * .75); return im
@ad('miracle', 384, 192)
def _(w, h): im = grad(w, h, ['#3b0a80', '#c0168f'], 0); dots(im, '#ff9ee5', 26, 9, 2); put(im, 'MIRACLE MILE', 'futura', 60, (w / 2, 64), width=w * .88); put(im, 'SHOPS', 'futura', 74, (w / 2, 132), '#ffe14d'); return im
@ad('harmon', 640, 256)
def _(w, h):
    im = grad(w, h, ['#00d0c6', '#0a86d8', '#2a2ad0'], 0); d = ImageDraw.Draw(im)
    for i, c in enumerate(['#ff3b3b', '#ffd400', '#ffffff', '#ff4fa3']): d.rounded_rectangle([20 + i * 156, 24, 156 + i * 156, 150], 14, fill=c)
    for i, (t, c) in enumerate([('BURGERS', '#ffffff'), ('PIZZA', '#c40000'), ('SHAKES', '#0a5ad8'), ('TACOS', '#ffffff')]): put(im, t, 'impact', 60, (88 + i * 156, 88), c, width=118)
    put(im, 'HARMON CORNER', 'futura', 62, (w / 2, 204), width=w * .86); return im
@ad('harmon_v', 176, 448)
def _(w, h): im = grad(w, h, ['#ff5a1f', '#ffb21f', '#ff2d6b']); rays(im, (w // 2, h // 2), '#ffe27a', 16, .55); put(im, 'EAT', 'impact', 110, (w / 2, 120)); put(im, 'SHOP', 'impact', 96, (w / 2, 225), width=w * .86); put(im, 'PLAY', 'impact', 96, (w / 2, 325), width=w * .86); return im
@ad('elara', 224, 512)
def _(w, h):
    im = grad(w, h, ['#1d6fc4', '#7cc7f0', '#f7e3c1']); d = ImageDraw.Draw(im); d.polygon([(0, 330), (50, 260), (96, 310), (150, 230), (w, 320), (w, 400), (0, 400)], fill='#5b6f9a'); d.polygon([(0, 390), (90, 340), (w, 380), (w, h), (0, h)], fill='#1f9bb8'); put(im, 'STAY A', 'futura', 40, (w / 2, 70)); put(im, 'LITTLE', 'futura', 50, (w / 2, 120)); put(im, 'LONGER', 'futura', 46, (w / 2, 174)); return im
@ad('aria', 160, 560)
def _(w, h): im = grad(w, h, ['#10131a', '#1d2b45', '#b8d8ff']); stripes(im, ['#5fa6ff', '#ffffff'], 12, .08, 7); put(im, 'JEWEL', 'futura', 60, (w / 2, 230), width=w * .86); put(im, 'NIGHTCLUB', 'futura', 40, (w / 2, 285), width=w * .86); return im
@ad('parkmgm', 176, 480)
def _(w, h): im = grad(w, h, ['#ff2fb0', '#ff62c9', '#7a1fff']); rays(im, (w // 2, h), '#ffffff', 18, .22); put(im, 'ON', 'avenir', 100, (w / 2, 130)); put(im, 'STAGE', 'avenir', 70, (w / 2, 220), width=w * .88); put(im, 'NOW', 'avenir', 90, (w / 2, 310)); return im
@ad('cosmo', 160, 512)
def _(w, h): im = grad(w, h, ['#20006b', '#8f1dff', '#ff5ad1', '#ffd1f1']); dots(im, '#ffffff', 40, 5, 7); put(im, 'JUST', 'didot', 58, (w / 2, 160)); put(im, 'THE RIGHT', 'didot', 36, (w / 2, 215), width=w * .88); put(im, 'AMOUNT', 'didot', 44, (w / 2, 262), width=w * .88); put(im, 'OF WRONG', 'didot', 44, (w / 2, 312), width=w * .88); return im
@ad('bellagio', 192, 288)
def _(w, h): im = grad(w, h, ['#0b2d4d', '#1f7fa8', '#c7f0f5']); d = ImageDraw.Draw(im); [d.line([(w / 2 + i * 16, h), (w / 2 + i * 22, 130 + abs(i) * 14)], fill='#ffffff', width=5) for i in range(-5, 6)]; put(im, 'O', 'didot', 90, (w / 2, 62), '#ffe9b0'); return im
@ad('vanderpump', 640, 40)
def _(w, h): im = grad(w, h, ['#ff5fa8', '#ffc2dc', '#ff5fa8'], 0); put(im, 'VANDERPUMP HOTEL   \u2022   COCKTAILS   \u2022   ROSE GARDEN', 'didot', 26, (w / 2, 20), '#5a0a30', width=w * .92); return im
@ad('flamingo', 320, 224)
def _(w, h): im = grad(w, h, ['#ff2f92', '#ff86bf', '#ffd0e4']); rays(im, (w // 2, h), '#ffffff', 22, .25); put(im, 'Flamingo', 'snell', 88, (w / 2, 92), width=w * .88); put(im, 'SINCE 1946', 'futura', 32, (w / 2, 168), '#8f0046'); return im
@ad('linq_tall', 176, 624)
def _(w, h):
    im = grad(w, h, ['#fff200', '#ff8a00', '#ff2d6b', '#7a1fff']); d = ImageDraw.Draw(im); d.ellipse([w * .1, 60, w * .9, 60 + w * .8], outline='#ffffff', width=10); [d.line([(w / 2, 60 + w * .4), (w / 2 + w * .4 * math.cos(a), 60 + w * .4 + w * .4 * math.sin(a))], fill='#ffffff', width=3) for a in np.linspace(0, 2 * math.pi, 15)[:-1]]
    put(im, 'RIDE', 'futurac', 80, (w / 2, 280)); put(im, 'THE', 'futurac', 60, (w / 2, 350)); put(im, 'WHEEL', 'futurac', 74, (w / 2, 425), width=w * .88); put(im, 'EAT DRINK', 'futurac', 40, (w / 2, 520), width=w * .88); put(im, 'PLAY', 'futurac', 48, (w / 2, 572)); return im
@ad('harrahs', 352, 224)
def _(w, h): im = grad(w, h, ['#2a0a66', '#7a1fe0', '#2a0a66'], 0); dots(im, '#ffd84d', 30, 6, 9); put(im, 'COMEDY', 'rounded', 80, (w / 2, 74), '#ffd84d', width=w * .86); put(im, 'EVERY NIGHT', 'rounded', 50, (w / 2, 150), width=w * .82); return im
@ad('royale', 256, 192)
def _(w, h): im = grad(w, h, ['#0a3f8f', '#0a86d8']); put(im, '$5', 'impact', 100, (w * .28, 90), '#ffe14d'); put(im, 'BLACKJACK', 'impact', 40, (w * .70, 62), width=w * .46); put(im, 'BEER $3', 'impact', 40, (w * .70, 122), width=w * .44); return im
@ad('venetian', 224, 416)
def _(w, h): im = grad(w, h, ['#3b0b1e', '#a3254a', '#ffb870']); d = ImageDraw.Draw(im); d.pieslice([w * .2, 250, w * .8, 250 + w * .6], 180, 360, fill='#ffe9c4'); put(im, 'GRAND', 'bodoni', 62, (w / 2, 74), width=w * .86); put(im, 'CANAL', 'bodoni', 62, (w / 2, 134), width=w * .86); put(im, 'SHOPPES', 'bodoni', 50, (w / 2, 190), '#ffd9a0', width=w * .86); return im
@ad('ti', 224, 384)
def _(w, h): im = grad(w, h, ['#041b3d', '#0b5aa8', '#ff9e3d']); put(im, 'MYSTERE', 'didot', 60, (w / 2, 90), '#ffd36b', width=w * .88); put(im, 'BY THE SEA', 'didot', 34, (w / 2, 145), width=w * .76); d = ImageDraw.Draw(im); d.polygon([(40, 300), (184, 300), (160, 335), (64, 335)], fill='#3a1a0a'); d.polygon([(110, 200), (110, 290), (60, 290)], fill='#fff2d0'); d.polygon([(118, 210), (118, 290), (170, 290)], fill='#ffd9a0'); return im
@ad('wynn', 224, 384)
def _(w, h): im = grad(w, h, ['#3a1408', '#a34a1c', '#f0b070']); put(im, 'Awakening', 'snell', 60, (w / 2, 120), '#ffe9cf', width=w * .86); put(im, 'THE THEATER', 'didot', 30, (w / 2, 190), width=w * .74); return im
@ad('fashion', 512, 256)
def _(w, h): im = grad(w, h, ['#ffffff', '#ff9ad0', '#ff3f9a'], 0); put(im, 'FASHION SHOW', 'futura', 80, (w / 2, 128), '#1a1a1a', width=w * .88); return im
@ad('hells', 320, 128)
def _(w, h): im = grad(w, h, ['#2b0000', '#ff3b00', '#ffd400']); put(im, "HELL'S KITCHEN", 'impact', 64, (w / 2, 60), '#ffffff', width=w * .88); return im
@ad('blvd', 448, 224)
def _(w, h): im = grad(w, h, ['#ff005c', '#ff7a00', '#ffd400'], 20); stripes(im, ['#ff3f8a', '#ff9d3c'], 24, .3, 7); put(im, 'BLVD', 'avenir', 150, (w / 2, 112), width=w * .8); return im
@ad('abstract_a', 256, 256)
def _(w, h): im = grad(w, h, ['#00e0ff', '#0048ff', '#b400ff'], 45); rays(im, (w // 2, h // 2), '#ffffff', 14, .3); return im
@ad('abstract_b', 256, 256)
def _(w, h): im = grad(w, h, ['#ff005c', '#ff7a00', '#ffe600'], 60); stripes(im, ['#ffffff', '#ff2d87'], 35, .18, 6); return im
@ad('exchange', 384, 128)
def _(w, h): im = grad(w, h, ['#ffcf00', '#ff9a00']); put(im, 'GIFTS  \u2022  SNACKS', 'futura', 44, (w / 2, 42), '#7a0020', width=w * .88); put(im, 'OPEN 24 HOURS', 'futura', 40, (w / 2, 92), '#7a0020', width=w * .8); return im
@ad('mgm', 384, 256)
def _(w, h): im = grad(w, h, ['#063d1d', '#19c257'], 90); put(im, 'FIGHT', 'impact', 100, (w / 2, 80)); put(im, 'NIGHT', 'impact', 100, (w / 2, 178), '#ffe14d'); return im

def led():
    W = 2048; items = sorted(ADS.items(), key=lambda k: -k[1][1]); im = Image.new('RGB', (W, W)); x = y = row = 0; R = {}
    for n, (w, h, f) in items:
        if x + w + 4 > W: x = 0; y += row + 4; row = 0
        a = f(w, h); g = np.asarray(a).astype(float); im.paste(a, (x, y)); R[n] = [x / W, 1 - (y + h) / W, (x + w) / W, 1 - y / W, w / h]; x += w + 4; row = max(row, h)
    H = y + row; print('led atlas used height', H); assert H <= W
    im.save(f'{TEX}/led.png'); subprocess.run(['cwebp', '-quiet', '-q', '86', '-m', '6', '-sharp_yuv', f'{TEX}/led.png', '-o', f'{TEX}/led.webp'], check=True); json.dump(R, open(f'{TEX}/led.json', 'w'))
def palm():
    """Left: one feathered frond seen from above (u along the rib). Right strip: trunk."""
    n = 512; im = Image.new('RGBA', (n, n // 2), (58, 74, 38, 0)); d = ImageDraw.Draw(im); g = np.random.default_rng(4); w = int(n * .86); c = n // 4
    for i in range(150):
        t = i / 150; x = 6 + t * (w - 40); L = (n / 4 - 6) * math.sin(min(1, .25 + t * 1.3) * math.pi * .5) * (1 - max(0, t - .55) ** 1.6 * 2.4)
        for s in (-1, 1): k = g.uniform(.8, 1.05); sh = g.uniform(.6, 1.15); d.line([(x, c), (x + L * .55, c + s * L * .72 * k), (x + L * .74, c + s * L * k)], fill=(int(74 * sh), int(96 * sh), int(46 * sh), 255), width=3)
    d.line([(0, c), (w - 10, c)], fill=(128, 122, 70, 255), width=5)
    t = noise(n // 2, n - w, 16, g); y = np.arange(n // 2)[:, None]; b = .80 + .20 * np.abs(((y / 16) % 1) - .5) * 2; tr = (np.array([118, 98, 76])[None, None] * (b[..., None] * (.7 + .6 * t[..., None]))).clip(0, 255).astype(np.uint8); im.paste(Image.fromarray(tr).convert('RGBA'), (w, 0)); im.save(f'{TEX}/palm.png')
if __name__ == '__main__':
    palette(); led(); palm()
