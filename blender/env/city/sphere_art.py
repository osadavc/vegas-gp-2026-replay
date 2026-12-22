"""Pictures for the Sphere (engine kind 'picture'): own drawings, 2048 x 1024, u = compass angle from east towards north, v = latitude. Writes public/models/env/city_sphere_*.webp.
helmet: seen in the race cut at 499 to 501 s (white, two red stripes over the crown, blue at the right edge), redrawn by eye; strokes: like the lilac picture in the pole lap at 34 s; the others are invented."""
import math, subprocess, json, os, numpy as np
from PIL import Image, ImageDraw, ImageFilter
from atlas import *
from showart import put, ROOT
OUT = f'{ROOT}/public/models/env'; W, H = 2048, 1024
u, v = np.meshgrid((np.arange(W) + .5) / W, 1 - (np.arange(H) + .5) / H); LO, LA = u * 2 * np.pi, (v - .5) * np.pi; D = np.stack([np.cos(LA) * np.cos(LO), np.cos(LA) * np.sin(LO), np.sin(LA)], 2)
hx = lambda s: np.array([int(s[i:i + 2], 16) for i in (1, 3, 5)], float) / 255
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
def over(c, col, m): return c * (1 - m[..., None]) + (hx(col) if isinstance(col, str) else col) * m[..., None]
def axis(deg, lat=0.): a, b = math.radians(deg), math.radians(lat); return np.array([math.cos(b) * math.cos(a), math.cos(b) * math.sin(a), math.sin(b)])
def save(name, c, q=84):
    im = c if isinstance(c, Image.Image) else Image.fromarray((np.clip(c, 0, 1) * 255 + .5).astype(np.uint8)); p = f'build/tex/sphere_{name}.png'; im.save(p); f = f'{OUT}/city_sphere_{name}.webp'; subprocess.run(['cwebp', '-quiet', '-q', str(q), '-m', '6', '-sharp_yuv', p, '-o', f], check=True)
    a = np.asarray(im.convert('RGB')).astype(float) / 255; k = np.cos(LA) * (LA > -.43); m = ((a ** 2.2) * k[..., None]).sum((0, 1)) / k.sum(); print(name, os.path.getsize(f) // 1000, 'kB, mean linear', m.round(3).tolist()); im.convert('RGB').resize((1024, 512)).save(f'build/tex/sphere_{name}_s.jpg')
def noise2(n, seed): g = np.random.default_rng(seed); a = g.random((n // 2 + 1, n)); a = np.concatenate([a, a[:, :1]], 1); return np.asarray(Image.fromarray((a * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC)).astype(float) / 255
def helmet():
    back = -139.5; n = axis(back + 90); f = axis(back + 180); s = D @ n; c = np.ones((H, W, 3)) * hx('#f3f1fb'); c *= (.84 + .16 * ss(-.5, .6, D[..., 2]))[..., None]
    for lo, hi in ((.045, .165),): m = ss(lo - .004, lo + .004, np.abs(s)) * (1 - ss(hi - .004, hi + .004, np.abs(s))); c = over(c, '#e0102e', m)
    m = 1 - ss(.0, .006, np.abs(np.abs(s) - .195) - .008); c = over(c, '#1b2a6b', m)
    a = np.degrees(np.arctan2(D @ n, D @ f)); la = np.degrees(LA); q = np.maximum(np.abs(a) / 74, 0) ** 3 + (np.abs(la - 4) / 24) ** 3; c = over(c, '#101526', 1 - ss(1.08, 1.16, q + 0 * a)); t = np.clip((la + 20) / 48, 0, 1)[..., None]; vis = hx('#0a2f9c') * (1 - t) + hx('#3fb4ff') * t; vis = vis + .5 * np.exp(-((la - 17 - a * .05) / 3.) ** 2)[..., None]; c = over(c, vis, 1 - ss(.9, .94, q))
    for d in (-1, 1): m = (np.abs(a - d * 112) < 26) * (np.abs(la + 14 - np.abs(a - d * 112) * .35) < 5.); c = over(c, '#1f6fe0', gaussian(m.astype(float), 1.2))
    im = Image.fromarray((np.clip(c, 0, 1) * 255).astype(np.uint8)); u0 = ((back + 180) % 360) / 360 * W; k = W / 360; g = ImageDraw.Draw(im); y = lambda la_: H / 2 - la_ * k; g.rectangle([u0 - 62 * k, y(38), u0 + 62 * k, y(30)], fill='#e0102e'); put(im, 'LAS VEGAS GRAND PRIX', 'futurac', 42, (u0, y(34)), '#ffffff', width=104 * k); save('helmet', im)
def gaussian(m, s): from scipy.ndimage import gaussian_filter; return gaussian_filter(m, s, mode='wrap')
def strokes():
    a = LO * 7 + LA * 9 + .5 * np.sin(LO * 3 + 1) + .35 * np.sin(LA * 8 + LO * 2); w = .5 + .5 * np.sin(a * 2); n = noise2(48, 3) * .5 + noise2(20, 4) * .5; l = ss(.34, .60, w + .5 * (n - .5)); t = (.5 + .5 * np.sin(LO * 2 + LA * 3))[..., None]; c = hx('#1a0f62') * (1 - t) + hx('#3b1696') * t; c = over(c, hx('#a9a2ff') * (1 - t) + hx('#f6efff') * t, l); save('strokes', c, 80)
def vegas():
    y = v[..., None]; st = [(0, '#0a0224'), (.42, '#2a0a66'), (.55, '#d8107e'), (.66, '#ff5a2a'), (.78, '#4a0f8c'), (1, '#08021c')]; c = np.stack([np.interp(v, [q[0] for q in st], [hx(q[1])[k] for q in st]) for k in range(3)], 2); g = np.random.default_rng(4)
    im = Image.fromarray((c * 255).astype(np.uint8)); d = ImageDraw.Draw(im); k = W / 360; Y = lambda la_: H / 2 - la_ * k
    for i in range(260): x, z = g.uniform(0, W), g.uniform(Y(88), Y(34)); r = g.uniform(1, 3.4); d.ellipse([x - r, z - r, x + r, z + r], fill='#ffe9ff')
    d.rectangle([0, Y(-2), W, H], fill='#0d0330')
    for i in range(1, 12): z = Y(-2 - 1.6 * i ** 1.45); d.line([(0, z), (W, z)], fill='#ff2bd0', width=3)
    for i in range(72): x = i * W / 72; d.line([(x, Y(-2)), (x, H)], fill='#a21bff', width=3)
    for j in range(3):
        x = (j + .5) * W / 3; r = 17 * k; d.pieslice([x - r, Y(-2) - r, x + r, Y(-2) + r], 180, 360, fill='#ffd23c')
        for i in range(5): z = Y(-1 + i * 2.6); d.rectangle([x - r, z, x + r, z + 4 + (5 - i) * 2], fill='#e0207c')
        for s in (-1, 1):
            px, b, t = x + s * 31 * k, Y(-2), Y(12 + 3 * s); tr = [(px - s * 16 * q * q, b + (t - b) * q) for q in np.linspace(0, 1, 9)]; [d.line(tr[i:i + 2], fill='#12021f', width=16 - i) for i in range(8)]; cx, cy = tr[-1]
            for q in range(13):                                # fronds: a drooping rib with leaflets on both sides
                a = math.radians(-38 + q * 256 / 12); L = 82 + 10 * math.sin(q * 2.1); R_ = [(cx + math.cos(a) * m * L, cy - math.sin(a) * m * L * .62 + m * m * 40) for m in np.linspace(0, 1, 12)]; d.line(R_, fill='#12021f', width=4, joint='curve')
                for i in range(1, 11): (x0, y0), (x1, y1) = R_[i], R_[i + 1]; n = np.array([y0 - y1, x1 - x0]); n = n / np.hypot(*n); e = 17 * math.sin(math.pi * (i / 11) ** .7) + 3; [d.polygon([(x0 - 2, y0), (x0 + 3, y0), (x0 + (x1 - x0) * 1.6 + n[0] * g_ * e, y0 + (y1 - y0) * 1.6 + n[1] * g_ * e + 5)], fill='#12021f') for g_ in (-1, 1)]
        put(im, 'LAS VEGAS', 'futurac', 150, (x, Y(33)), '#ffffff', width=84 * k); put(im, 'GRAND PRIX 2026', 'futurac', 74, (x, Y(21.5)), '#6df6ff', width=60 * k)
    save('vegas', im)
def eye():
    f = axis(-110, 14); c0 = np.degrees(np.arccos(np.clip(D @ f, -1, 1))); e = np.cross([0, 0, 1.], f); e /= np.linalg.norm(e); b = np.cross(f, e); th = np.arctan2(D @ b, D @ e); g = np.random.default_rng(6); c = np.ones((H, W, 3)) * hx('#f7f1f0'); c *= (1 - .16 * ss(40, 120, c0))[..., None]
    vein = np.zeros((H, W)); 
    for i in range(46): a0 = g.uniform(-np.pi, np.pi); wob = .10 * np.sin(c0 * g.uniform(.03, .07) + g.uniform(0, 6)) + .03 * np.sin(c0 * g.uniform(.12, .25) + g.uniform(0, 6)); dd = np.abs((th - a0 - wob + np.pi) % (2 * np.pi) - np.pi) * np.sin(np.radians(c0)); vein = np.maximum(vein, np.exp(-(dd / .006) ** 2) * ss(52, 100, c0))
    c = over(c, '#d8202a', vein * .8); r = c0 / 33; fib = sum(np.sin(th * m + p + 2 * np.sin(c0 * .3 + p)) / m ** .5 for m, p in zip((37, 61, 97, 143), g.uniform(0, 6, 4))) / 1.2; t = np.clip(r, 0, 1)[..., None]; iris = hx('#ffb52a') * np.exp(-((r - .42) / .13) ** 2)[..., None] + (hx('#19c6e8') * (1 - t) + hx('#0a3fb8') * t) * (.75 + .30 * fib)[..., None]; c = over(c, np.clip(iris, 0, 1), 1 - ss(.97, 1.02, r)); c = over(c, '#071238', np.exp(-((r - 1.) / .05) ** 2)); c = over(c, '#050508', 1 - ss(.36, .40, r))
    h = np.degrees(np.arccos(np.clip(D @ axis(-121, 26), -1, 1))); c = over(c, '#ffffff', 1 - ss(5, 6.5, h)); save('eye', c)
def winner():
    """Only after the flag: the winner of the race data on a chequered ground."""
    r = json.load(open(f'{ROOT}/public/data/race.json')); d0 = min(r['drivers'], key=lambda q: q['finishPosition'] or 99); k = W / 360; Y = lambda la_: H / 2 - la_ * k; q = (np.floor(u * 40) + np.floor(v * 20)) % 2; c = np.where(q[..., None] > .5, .97, .015) * np.ones(3); im = Image.fromarray((c * 255).astype(np.uint8)); d = ImageDraw.Draw(im); d.rectangle([0, Y(34), W, Y(3)], fill='#0b1230'); d.rectangle([0, Y(35.5), W, Y(34)], fill='#ffcf2e'); d.rectangle([0, Y(3), W, Y(1.5)], fill='#e10600')
    for j in range(3): x = (j + .5) * W / 3; put(im, d0['lastName'].upper(), 'futurac', 170, (x, Y(21.5)), '#ffffff', width=86 * k); put(im, 'WINNER  LAS VEGAS 2026', 'futurac', 80, (x, Y(9)), '#ffcf2e', width=80 * k)
    save('winner', im)
if __name__ == '__main__': [f() for f in (helmet, strokes, vegas, eye, winner)]
