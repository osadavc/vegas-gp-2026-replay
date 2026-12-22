"""Second LED atlas, for the bright race-week screens: own drawings only (timing board, race picture, lap map, event signs, light columns). Run: ./run.sh showart.py"""
import json, math, subprocess, os, numpy as np
from PIL import Image, ImageDraw, ImageFilter
import atlas; from atlas import *
ART = {}
def art(name, w, h): return lambda f: ART.__setitem__(name, (w, h, f)) or f
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../..'))
TEAMS = ['#5c86c9', '#27f4d2', '#ff8000', '#e8002d', '#5c86c9', '#e8002d', '#ff8000', '#27f4d2', '#0093cc', '#6692ff', '#1868db', '#0093cc', '#229971', '#dee1e2', '#6692ff', '#ff3a1d', '#1868db', '#dee1e2', '#b8c0c8', '#229971', '#ff3a1d', '#b8c0c8']
def board(im, x, y, w, h, seed=1):
    """Running order as seen from far away: 22 rows with a team colour and white marks. No names, so it can never be wrong."""
    d = ImageDraw.Draw(im); g = np.random.default_rng(seed); d.rectangle([x, y, x + w, y + h], fill='#0b0b14'); d.rectangle([x, y, x + w, y + h * .07], fill='#e10600'); r = h * .93 / 22
    for i, c in enumerate(TEAMS): yy = y + h * .07 + i * r; d.rectangle([x, yy + 1, x + w, yy + r - 2], fill='#d9dcec' if i % 5 else '#ffffff'); d.rectangle([x + w * .30, yy + 1, x + w * .44, yy + r - 2], fill=c); d.rectangle([x + 2, yy + 2, x + w * .16, yy + r - 3], fill='#8d92aa'); d.rectangle([x + w * .52, yy + r * .3, x + w * (.72 + .2 * g.random()), yy + r * .68], fill='#39405c')
def car(d, x, y, s, c, c2='#ffffff'):
    """A racing car from the side, about 5.4 units long."""
    p = lambda q: [(x + a * s, y - b * s) for a, b in q]
    d.polygon(p([(-2.6, .3), (2.7, .28), (2.9, .38), (1.6, .62), (.7, .70), (.35, 1.0), (-.2, 1.05), (-1.6, .78), (-2.5, .72)]), fill=c); d.polygon(p([(-2.75, .95), (-2.15, .95), (-2.2, .55), (-2.7, .55)]), fill=c2); d.polygon(p([(2.2, .12), (3.0, .12), (3.0, .3), (2.3, .34)]), fill=c2); d.rectangle([x - .9 * s, y - .72 * s, x + .2 * s, y - .5 * s], fill=c2)
    for a in (-1.75, 1.75): d.ellipse([x + (a - .36) * s, y - .72 * s, x + (a + .36) * s, y], fill='#101014'); d.ellipse([x + (a - .16) * s, y - .52 * s, x + (a + .16) * s, y - .2 * s], fill='#5a5a62')
def live(w, h):
    """What a big screen shows while no live picture is wired to it: a floodlit street seen by a long lens, cars coming, soft as from far away."""
    S = 2; W_, H_ = w * S, h * S; g = np.random.default_rng(8); im = Image.new('RGB', (W_, H_), '#0b0a14'); d = ImageDraw.Draw(im); X, Y = lambda a: a * W_, lambda a: a * H_
    for i in range(70): x, y, r = g.uniform(0, W_), g.uniform(0, Y(.26)), g.uniform(2, 9); d.ellipse([x - r, y - r, x + r, y + r], fill=['#ffd9a0', '#ff4fb0', '#8f6bff', '#ffffff', '#ff5a3a'][int(g.integers(5))])
    d.polygon([(0, Y(.36)), (X(.50), Y(.30)), (X(.62), Y(.30)), (W_, Y(.44)), (W_, H_), (0, H_)], fill='#a9a7b0'); d.polygon([(X(.18), H_), (X(.52), Y(.30)), (X(.58), Y(.30)), (X(.86), H_)], fill='#bdbac2')
    d.polygon([(0, Y(.12)), (X(.50), Y(.24)), (X(.50), Y(.31)), (0, Y(.42))], fill='#6d7078'); d.polygon([(0, Y(.40)), (X(.50), Y(.29)), (X(.50), Y(.315)), (0, Y(.52))], fill='#e2147c'); d.polygon([(W_, Y(.10)), (X(.62), Y(.23)), (X(.62), Y(.30)), (W_, Y(.44))], fill='#83868f'); d.polygon([(W_, Y(.42)), (X(.62), Y(.29)), (X(.62), Y(.31)), (W_, Y(.55))], fill='#f4f4fa')
    for i in range(16): t = (i / 16) ** 1.7; x, y, r = X(.56 - .52 * t), Y(.22 - .20 * t), 3 + 13 * t; d.ellipse([x - r * 1.5, y - r, x + r * 1.5, y + r], fill='#ffffff')
    d.line([(X(.30), H_), (X(.535), Y(.31))], fill='#f6d92c', width=9); d.line([(X(.95), H_), (X(.60), Y(.31))], fill='#ffffff', width=9)
    def front(cx, cy, s, c, c2):                              # a car from the front: tyres, wing, nose, halo
        q = lambda a, b: (X(cx) + a * s, Y(cy) - b * s)
        d.ellipse([*q(-1.35, .05), *q(1.35, -.22)], fill='#55545c')
        for a in (-1, 1): d.rounded_rectangle([*q(min(a * 1.0, a * .66), .74), *q(max(a * 1.0, a * .66), 0)], radius=.1 * s, fill='#15151a'); d.line([q(a * .66, .42), q(a * .2, .50)], fill='#24242c', width=max(2, int(.05 * s)))
        d.polygon([q(-.62, .62), q(-.34, .95), q(.34, .95), q(.62, .62), q(.5, .16), q(-.5, .16)], fill=c); d.polygon([q(-.14, .22), q(.14, .22), q(.25, .92), q(-.25, .92)], fill=c2); d.polygon([q(-1.0, .20), q(1.0, .20), q(.95, .05), q(-.95, .05)], fill=c); d.rectangle([*q(-1.0, .12), *q(1.0, .06)], fill=c2); d.rectangle([*q(-.52, 1.22), *q(.52, 1.08)], fill=c); d.ellipse([*q(-.17, 1.06), *q(.17, .78)], fill='#ffe14d')
        for a in (-.9, .9): d.ellipse([q(a - .05, .30)[0], q(a, .34)[1], q(a + .05, .3)[0], q(a, .24)[1]], fill='#ffffff')
    front(.565, .40, 38, '#2fd3b8', '#1a1a20'); front(.545, .50, 62, '#ff7d0c', '#20242c'); front(.47, .80, 168, '#22305e', '#e8162c')
    d.rectangle([X(.70), Y(.86), X(.97), Y(.945)], fill='#12121c'); d.rectangle([X(.70), Y(.86), X(.715), Y(.945)], fill='#e10600'); d.rectangle([X(.73), Y(.885), X(.86), Y(.92)], fill='#ffffff'); d.rectangle([X(.90), Y(.885), X(.955), Y(.92)], fill='#ffcf2e')
    return im.filter(ImageFilter.GaussianBlur(5)).resize((w, h), Image.LANCZOS)
@art('tv_a', 416, 234)
def _(w, h): im = live(int(w * .78), h); o = Image.new('RGB', (w, h), '#08080f'); o.paste(im, (w - im.width, 0)); board(o, 6, 8, w * .21, h - 16); return o
@art('rows', 176, 468)
def _(w, h): im = Image.new('RGB', (w, h), '#08080f'); board(im, 5, 6, w - 10, h - 12); return im
@art('lines', 580, 120)
def _(w, h):
    im = grad(w, h, ['#ffffff', '#e8ecff', '#d5dcff']); d = ImageDraw.Draw(im); g = np.random.default_rng(5); d.rectangle([0, 0, w, 14], fill='#4a4f66'); d.rectangle([0, h - 12, w, h], fill='#4a4f66')
    for i in range(7): x = 14 + i * (w - 20) / 7; d.rectangle([x, 26, x + 62, h - 24], fill='#8790b4' if i % 3 else '#c8186e'); [d.rectangle([x + 6, 34 + j * 13, x + 6 + g.uniform(20, 48), 40 + j * 13], fill='#ffffff') for j in range(4)]
    return im
@art('tv_b', 832, 468)
def _(w, h):
    im = grad(w, h, ['#1a0a4a', '#5a1fc0', '#ff4fb0'], 60); T = json.load(open(f'{ROOT}/public/data/track.json')); x, z = np.array(T['x']), np.array(T['z']); k = (h - 70) / max(np.ptp(z), 1); px = w * .30 + (z - z.mean()) * k * -1.0; py = h * .5 - (x - x.mean()) * k * -1.0; k = min((w * .62) / np.ptp(z), (h - 110) / np.ptp(x))
    P = [(w * .60 + (a - z.mean()) * k, h * .56 - (b - x.mean()) * k) for a, b in zip(z[::6], x[::6])]; d = ImageDraw.Draw(im); d.line(P + P[:1], fill='#ffffff', width=13, joint='curve'); d.line(P[:60], fill='#ffe14d', width=13); put(im, 'LAS VEGAS', 'futurac', 58, (w * .60, 40), width=w * .5); board(im, 14, 14, w * .20, h - 28, 2); return im
@art('tv_c', 640, 360)
def _(w, h):
    im = grad(w, h, ['#ffffff', '#dfe6ff', '#aebcff', '#5a4bd8'], 70); d = ImageDraw.Draw(im); d.polygon([(0, h), (w * .42, h * .42), (w * .58, h * .42), (w, h)], fill='#7d8094'); [d.polygon([(w * .5 - 3 * q, h * (.42 + .58 * q ** 2)), (w * .5 + 3 * q, h * (.42 + .58 * q ** 2)), (w * .5 + 5 * q, h * (.42 + .58 * (q + .06) ** 2)), (w * .5 - 5 * q, h * (.42 + .58 * (q + .06) ** 2))], fill='#ffffff') for q in np.arange(.2, 1, .14)]
    d.polygon([(0, h), (0, h * .52), (w * .42, h * .42)], fill='#e0218a'); d.polygon([(w, h), (w, h * .52), (w * .58, h * .42)], fill='#1b5fe0'); car(d, w * .5, h * .72, 26, '#e8002d', '#ffffff'); return im
@art('turn4', 512, 160)
def _(w, h):
    im = grad(w, h, ['#ff1020', '#e00018', '#a00010'], 90); d = ImageDraw.Draw(im); put(im, 'TURN4', 'futurac', 150, (w * .60, h * .52), '#fff2f0', width=w * .66); d.polygon([(40, 34), (112, 34), (112, 92), (76, 128), (40, 92)], outline='#ffffff', width=9); d.rectangle([62, 54, 90, 82], fill='#ffffff'); return im
@art('turn4_b', 256, 256)
def _(w, h): im = grad(w, h, ['#ff4a1a', '#ff1430', '#c00060']); d = ImageDraw.Draw(im); [d.ellipse([a, b, a + c, b + c * 1.3], fill=q) for a, b, c, q in ((20, 40, 90, '#ffb08a'), (120, 90, 110, '#ffe6da'), (60, 150, 80, '#ff8a5a'))]; put(im, 'PARTY', 'futurac', 80, (w / 2, 216), width=w * .8); return im.filter(ImageFilter.GaussianBlur(1))
def column(w, h, cols, waves, seed):
    y, x = np.mgrid[0:h, 0:w]; g = np.random.default_rng(seed); v = sum(np.sin(y / h * f * 6.283 + x / w * q * 3 + p) for f, q, p in zip(g.uniform(1.5, 7, waves), g.uniform(-2, 2, waves), g.uniform(0, 6, waves))) / waves; t = np.clip(.5 + .9 * v, 0, 1)[..., None]; a, b = [np.array(rgb(c), float) for c in cols[:2]]; return Image.fromarray((a * (1 - t) + b * t).clip(0, 255).astype(np.uint8))
@art('col_lilac', 96, 640)
def _(w, h): return column(w, h, ('#9a7bff', '#ffffff'), 3, 1)
@art('col_magenta', 96, 640)
def _(w, h): return column(w, h, ('#ff1fae', '#ffd0f2'), 3, 2)
@art('col_ice', 96, 640)
def _(w, h): return column(w, h, ('#c9e4ff', '#ffffff'), 2, 3)
@art('mobile', 640, 208)
def _(w, h):
    im = Image.new('RGB', (w, h), '#e20084'); d = ImageDraw.Draw(im); x, y = 96, 40; d.rectangle([x - 58, y, x + 58, y + 30], fill='#ffffff'); d.rectangle([x - 14, y, x + 14, y + 118], fill='#ffffff'); d.rectangle([x - 34, y + 106, x + 34, y + 128], fill='#ffffff'); [d.rectangle([x + q - 13, y + 58, x + q + 13, y + 84], fill='#ffffff') for q in (-45, 45)]; put(im, 'Mobile', 'helv', 128, (w * .64, h * .5), width=w * .56); return im
@art('violet', 256, 320)
def _(w, h): im = grad(w, h, ['#ffd8ff', '#e04bff', '#8a14ff']); rays(im, (w // 2, h), '#ffffff', 20, .25); return im
@art('drive', 384, 256)
def _(w, h): im = grad(w, h, ['#fff4fb', '#ffc4e2', '#ff5fae'], 40); d = ImageDraw.Draw(im); car(d, w * .5, h * .62, 48, '#d81b60', '#ffffff'); put(im, 'LIGHTS OUT', 'futurac', 58, (w / 2, 46), '#7a0040', width=w * .86); put(im, 'THIS WEEK', 'futurac', 40, (w / 2, 222), '#ffffff', width=w * .6); return im
@art('fire', 192, 256)
def _(w, h):
    y, x = np.mgrid[0:h, 0:w]; n = noise(h, w, 4, np.random.default_rng(5)); t = np.clip((y / h) * 1.2 - .2 + (n - .5) * 1.4, 0, 1)[..., None]; a = np.where(t < .5, np.array([40, 2, 6]) * (1 - 2 * t) + np.array([255, 70, 10]) * 2 * t, np.array([255, 70, 10]) * (2 - 2 * t) + np.array([255, 232, 120]) * (2 * t - 1)); return Image.fromarray(a.astype(np.uint8))
@art('luxe', 224, 512)
def _(w, h): im = grad(w, h, ['#ffffff', '#f6efff', '#ead2ff', '#c08bff']); d = ImageDraw.Draw(im); d.ellipse([w * .16, 60, w * .84, 60 + w * .68], outline='#6a3bd0', width=10); put(im, 'RACE', 'didot', 76, (w / 2, 300), '#2a1050'); put(im, 'NIGHT', 'didot', 70, (w / 2, 372), '#2a1050'); return im
@art('concert', 384, 256)
def _(w, h):
    im = grad(w, h, ['#22005a', '#a010ff', '#ff5ad8']); rays(im, (int(w * .3), -20), '#ff9df0', 26, .35); rays(im, (int(w * .75), -20), '#8fd0ff', 26, .30); d = ImageDraw.Draw(im); g = np.random.default_rng(6)
    for x in np.arange(0, w, 15): r = g.uniform(8, 13); y = h - g.uniform(14, 44); d.ellipse([x - r, y - r, x + r, y + r], fill='#12002a'); d.rectangle([x - r * 1.3, y + r * .7, x + r * 1.3, h], fill='#12002a')
    return im
@art('palace', 288, 128)
def _(w, h): im = grad(w, h, ['#ff2a3a', '#d8001c']); put(im, 'CAESARS', 'trajan' if 'trajan' in FN else 'didot', 58, (w / 2, 40), '#fff6ea', width=w * .86); put(im, 'PALACE', 'trajan' if 'trajan' in FN else 'didot', 58, (w / 2, 92), '#fff6ea', width=w * .8); return im
@art('winner', 416, 208)
def _(w, h): im = grad(w, h, ['#fff7d0', '#ffc02a', '#ff7a00'], 90); dots(im, '#ffffff', 50, 7, 4); put(im, 'JACKPOT', 'impact', 120, (w / 2, h * .42), '#8f0020', width=w * .86); put(im, 'SLOTS  \u2022  TABLES  \u2022  SPORTS', 'futura', 34, (w / 2, h * .82), '#5a1000', width=w * .86); return im
@art('ribbon', 640, 48)
def _(w, h): im = grad(w, h, ['#ff2d87', '#ffd400', '#00c8ff', '#8a2bff', '#ff2d87'], 0); stripes(im, ['#ffffff'], 30, .18, 14); return im
if __name__ == '__main__':
    W, H = 2048, 1536; items = sorted(ART.items(), key=lambda k: -k[1][1]); im = Image.new('RGB', (W, H)); R = {}; free = [(0, 0, W, H)]
    for n, (w, h, f) in items:                                     # simple guillotine packing
        k = next(i for i, (x, y, a, b) in enumerate(sorted(free, key=lambda q: (q[1], q[0]))) if a >= w + 6 and b >= h + 6); free.sort(key=lambda q: (q[1], q[0])); x, y, a, b = free.pop(k); p = f(w, h); q = Image.new('RGB', (w + 6, h + 6)); q.paste(p.resize((w + 6, h + 6)), (0, 0)); q.paste(p, (3, 3)); im.paste(q, (x, y)); R[n] = [(x + 3) / W, 1 - (y + 3 + h) / H, (x + 3 + w) / W, 1 - (y + 3) / H, w / h]
        free += [(x + w + 6, y, a - w - 6, h + 6), (x, y + h + 6, a, b - h - 6)]
    live(576, 324).save(f'{TEX}/live.png'); subprocess.run(['cwebp', '-quiet', '-q', '84', '-m', '6', '-sharp_yuv', f'{TEX}/live.png', '-o', f'{TEX}/live.webp'], check=True)
    im.save(f'{TEX}/show.png'); subprocess.run(['cwebp', '-quiet', '-q', '84', '-m', '6', '-sharp_yuv', f'{TEX}/show.png', '-o', f'{TEX}/show.webp'], check=True); json.dump(R, open(f'{TEX}/show.json', 'w')); print(len(R), 'pictures', os.path.getsize(f'{TEX}/show.webp') // 1000, 'kB')
