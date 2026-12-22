"""Draws the flat art of the pit building (LED bands, boards, garage walls, ground lettering, screens) into one atlas.
Run: ./run.sh atlas.py  ->  build/art.png, build/art.json (pixel rectangles), build/{concrete,panel,mesh}.png"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from artkit import *
import math
W = H = 4096; SH = Sheet(W, H); place = SH.place

GRN, BLU, RED = (16, 138, 76), (18, 112, 192), (228, 44, 60)
def heineken(w, h, grn=GRN, blu=BLU):
    """One repeat of the Heineken 0.0 band: green with the name, red star on the border, blue with 0.0, slanted end."""
    im = flat(grn, w, h); s = h; x1, x2 = int(w * .53), int(w * .90)
    poly(im, [(x1, 0), (x2 + s * .28, 0), (x2 - s * .28, h), (x1, h)], blu)
    text(im, 'Heineken', 'clar', s * .68, (w * .035, h * .46), (255, 255, 255), 'lm', sx=(w * .405) / max(1, ImageDraw.Draw(im).textlength('Heineken', font=font('clar', s * .68))))
    text(im, '®', 'reg', s * .16, (w * .452, h * .17), (255, 255, 255)); star(im, x1, h * .53, h * .50, RED, (255, 255, 255), h * .02)
    c = w * .735; text(im, '0.0', 'cond', s * .80, (c, h * .42), (255, 255, 255), sx=.95)
    for sg in (-1, 1): poly(im, [(c + sg * s * .62, h * .36), (c + sg * s * .62, h * .47), (c + sg * s * 1.05, h * .435)], (255, 255, 255))
    text(im, 'ALCOHOL FREE', 'bold', s * .135, (c, h * .89), (255, 255, 255)); return im
place('heineken', heineken(2048, 242)); 
def hkwall(w, h):
    """The board on the pit wall: larger letters that reach the star, seen in tsn 47."""
    im = heineken(w, h); D_ = ImageDraw.Draw(im); D_.rectangle((0, 0, int(w * .474), h), fill=GRN); star(im, int(w * .53), h * .52, h * .52, RED, (255, 255, 255), h * .02)
    text(im, 'Heineken', 'clar', h * .86, (w * .035, h * .50), (255, 255, 255), 'lm', sx=(w * .432) / max(1, D_.textlength('Heineken', font=font('clar', h * .86)))); text(im, '®', 'reg', h * .15, (w * .470, h * .15), (255, 255, 255)); return im
place('hk_wall', hkwall(2520, 242))

YEL, DRED = (255, 196, 0), (205, 10, 30)
def dhl(w, h, yel=YEL):
    im = flat(yel, w, h); logo(im, 'dhl', (w * .5, h * .5), h * .30, DRED); return im
def dhlword(im, x, y, h, fill):
    text(im, 'DHL', 'black', h * 1.25, (x, y), fill, shear=.30, sx=1.12)
def dhlunit(w, h):
    im = flat(YEL, w, h); dhlword(im, w * .5, h * .5, h * .72, DRED)
    for sg in (-1, 1):
        for k in range(3): y = h * (.40 + k * .1); x = w * .5 + sg * h * 1.62; ImageDraw.Draw(im).line([(x - sg * h * .20, y), (x + sg * h * .28, y)], fill=DRED, width=max(1, int(h * .045)))
    return im
place('dhl', dhlunit(770, 148))
im = flat(YEL, 1070, 148); ImageDraw.Draw(im).rectangle([40, 14, 300, 134], fill=(150, 14, 24)); text(im, '1.99s', 'black', 78, (170, 74), YEL); dhlword(im, 440, 42, 44, DRED); text(im, 'FASTEST PIT STOP 2026', 'bold', 34, (326, 108), (120, 20, 20), 'lm', sx=min(1., 350 / ImageDraw.Draw(im).textlength('FASTEST PIT STOP 2026', font=font('bold', 34)))); [ImageDraw.Draw(im).line([(734, 52 + 20 * k), (796, 52 + 20 * k)], fill=DRED, width=8) for k in range(3)]; dhlword(im, 930, 74, 80, DRED); place('dhl_fast', im)
im = flat((14, 15, 17), 2040, 80); xs = 60
logo(im, 'f1', (100, 40), 34, (225, 40, 40)); rng = np.random.default_rng(2); d = ImageDraw.Draw(im)   # small partner marks: too small to read in the footage, drawn as plain shapes
for x in range(260, 2000, 150):
    w_ = int(rng.integers(44, 96)); [d.rounded_rectangle([x + k * 11, 32 + int(rng.integers(0, 6)), x + k * 11 + 7, 50], 2, fill=(205, 205, 205)) for k in range(w_ // 11)]
place('partners', im)
# Louver scallops: lamps at the top edge light the roof fascia downwards (light only, multiplied by the vertex colour)
def scallop(w, h, base=None):
    x = (np.arange(w) + .5) / w; y = (np.arange(h) + .5) / h; X, Y = np.meshgrid(x, y); c = .42; half = .10 + .33 * np.sqrt(np.clip(Y, 0, 1)); d = (X - c) / half
    e = np.clip((1.02 - np.abs(d)) / .10, 0, 1); I = e * (np.exp(-Y * 2.1) * 1.0 + .05); soft = .006 + .012 * np.exp(-((X - c) / .5) ** 2) * (1 - Y * .5); return np.clip(I + soft, 0, 1)
S = scallop(512, 208); k = S[..., None] ** (1 / 2.2); place('scallop', Image.fromarray((k * np.array([232, 240, 255])).clip(0, 255).astype(np.uint8)))
art = flat((255, 226, 20), 512, 208); dhlword(art, 330, 150, 76, (120, 20, 30)); a = np.asarray(art).astype(float) / 255; Y = np.linspace(0, 1, 208)[:, None, None]; mix = np.clip((Y - .46) / .16, 0, 1); lin = S[..., None] * (1 - mix) * np.array([.80, .88, 1.]) + mix * (.012 + .10 * S[..., None]) * a ** 2.2; place('scallop_dhl', Image.fromarray((lin.clip(0, 1) ** (1 / 2.2) * 255).astype(np.uint8)))

# ---- ground lettering
for n, c in (('aramco_g', (112, 176, 126)), ('aramco_b', (92, 142, 188))):
    im = flat(c, 1200, 200); text(im, 'aramco', 'aveh', 180, (600, 92), (245, 248, 245), sx=1.25); place(n, im)
im = flat((236, 236, 232), 480, 96); d = ImageDraw.Draw(im)
for i in range(20):
    for j in range(4):
        if (i + j) % 2: d.rectangle([i * 24, j * 24, i * 24 + 23, j * 24 + 23], fill=(22, 22, 24))
place('chequer', im)
im = flat((20, 20, 22), 400, 400); d = ImageDraw.Draw(im); d.ellipse([12, 12, 388, 388], outline=(230, 230, 230), width=9); text(im, 'VEGAS,', 'din', 128, (200, 150), (245, 245, 245)); text(im, 'BABY!', 'din', 128, (200, 262), (245, 245, 245)); place('vegasbaby', im)
im = flat((158, 24, 26), 1200, 36); [text(im, 'NO PARKING  FIRE LANE', 'bold', 26, (300 + 600 * i, 18), (235, 225, 225)) for i in range(2)]; place('firelane', im)

# ---- FIA, organisers and screens
def fia(im, cx, cy, h, c):
    d = ImageDraw.Draw(im); d.ellipse([cx - h * .62, cy - h * .5, cx + h * .62, cy + h * .5], outline=c, width=max(2, int(h * .035))); d.ellipse([cx - h * .30, cy - h * .5, cx + h * .30, cy + h * .5], outline=c, width=max(1, int(h * .02))); text(im, 'FIA', 'black', h * .42, (cx, cy), c, sx=1.15)
im = flat((8, 74, 134), 640, 200); fia(im, 120, 100, 150, (245, 245, 250)); fia(im, 340, 100, 150, (245, 245, 250)); fia(im, 545, 100, 150, (120, 170, 220)); place('fia', im)
im = flat((10, 28, 74), 480, 288); fia(im, 240, 130, 150, (238, 240, 250)); text(im, 'FEDERATION INTERNATIONALE DE L’AUTOMOBILE', 'bold', 15, (240, 236), (220, 225, 240)); place('fia_door', im)
im = flat((9, 8, 11), 1600, 120); d = ImageDraw.Draw(im)   # band over the forecourt openings: big cropped F1 marks in red and orange, then neon script (tsn 381.5)
for k, (x, c) in enumerate(((60, (196, 44, 14)), (330, (226, 78, 20)), (600, (150, 26, 14)))): logo(im, 'f1', (x + 90, 66), 112, c); logo(im, 'f1', (x + 215, 40), 34, (90, 16, 10))
for k, x in enumerate((1010, 1390)):
    for q in range(14): t_ = q * .5; d.line([(x - 90 + 13 * q, 96 - 70 * abs(math.sin(t_ + k))), (x - 60 + 13 * q, 40 + 60 * abs(math.cos(t_)))], fill=(150, 160, 10) if q % 3 else (214, 224, 30), width=5)
    text(im, 'Las Vegas', 'script', 74, (x, 58), (228, 240, 40), shear=.12, stroke=2, sfill=(228, 240, 40))
place('lvgp_band', im)
def led_wall(w, h, seed=0):
    X, Y = np.meshgrid(np.linspace(0, 1, w), np.linspace(0, 1, h)); a = np.stack([.35 + .5 * np.sin(3 * X + 2 * Y + seed), .05 + .10 * X, .30 + .4 * np.cos(2 * X - 3 * Y + seed)], 2).clip(0, 1); return Image.fromarray((a * 255).astype(np.uint8))
im = led_wall(640, 360, .6); logo(im, 'f1', (320, 110), 84, (255, 255, 255)); text(im, 'LAS VEGAS', 'aveh', 70, (320, 220), (255, 255, 255), shear=.15); text(im, 'GRAND PRIX 2026', 'aveh', 40, (320, 290), (255, 255, 255), shear=.15); place('ledwall', im)
def tower(w, h):
    im = flat((14, 14, 18), w, h); d = ImageDraw.Draw(im); names = 'VER HAM ANT RUS HAD LEC NOR PIA GAS COL SAI HUL'.split(); cs = [(54, 113, 198), (232, 0, 32), (39, 244, 210), (39, 244, 210), (54, 113, 198), (232, 0, 32), (255, 128, 0), (255, 128, 0), (255, 135, 188), (255, 135, 188), (100, 196, 255), (230, 40, 30)]
    for i, (n, c) in enumerate(zip(names, cs)): y = 26 + i * (h - 34) / 12; d.rectangle([14, y, 20, y + 18], fill=c); text(im, f'{i + 1}', 'bold', 15, (36, y + 9), (230, 230, 230)); text(im, n, 'bold', 16, (54, y + 9), (240, 240, 240), 'lm'); text(im, f'+{i * 1.7:.1f}', 'reg', 14, (w - 14, y + 9), (180, 190, 190), 'rm')
    return im
place('scr_timing', tower(190, 288))
im = flat((22, 26, 34), 480, 288); d = ImageDraw.Draw(im); d.polygon([(0, 288), (200, 120), (280, 120), (480, 288)], fill=(96, 92, 88)); d.polygon([(0, 200), (200, 118), (0, 60)], fill=(18, 110, 60)); d.polygon([(480, 200), (280, 118), (480, 40)], fill=(60, 60, 74)); d.rectangle([222, 150, 262, 176], fill=(220, 40, 30)); d.rectangle([0, 0, 480, 26], fill=(8, 8, 10)); logo(im, 'f1', (40, 13), 12, (255, 255, 255)); place('scr_tv', im)
im = flat((8, 12, 20), 480, 288); d = ImageDraw.Draw(im); rng = np.random.default_rng(4)
for k, c in enumerate([(60, 220, 120), (90, 170, 255), (255, 190, 60), (240, 80, 90)]): y = 40 + k * 64; v = np.cumsum(rng.normal(size=120)) * 3; v -= v.mean(); d.line([(10 + i * 3.9, y + max(-26, min(26, q))) for i, q in enumerate(v)], fill=c, width=2); d.line([(8, y + 32), (472, y + 32)], fill=(40, 48, 60))
place('scr_data', im)
im = flat((225, 20, 40), 480, 288); im.paste(led_wall(480, 288, 2.2)); logo(im, 'f1', (240, 144), 90, (255, 255, 255)); place('scr_f1', im)
im = flat((6, 6, 8), 512, 160); text(im, 'TAG', 'black', 44, (420, 60), (255, 255, 255)); text(im, 'HEUER', 'black', 30, (420, 104), (255, 255, 255)); [text(im, '●', 'bold', 40, (40 + 40 * i, 80), (230, 30, 30)) for i in range(3)]; ImageDraw.Draw(im).ellipse([210, 40, 290, 120], fill=(235, 235, 235)); place('tag', im)
im = flat((104, 14, 72), 320, 256); text(im, 'QATAR', 'ave', 62, (160, 100), (240, 230, 240)); text(im, 'AIRWAYS', 'ave', 44, (160, 160), (240, 230, 240)); place('qatar', im)
im = flat(GRN, 128, 400); star(im, 64, 120, 34, RED, (255, 255, 255), 2); text(im, 'Heineken', 'clar', 26, (64, 190), (255, 255, 255)); place('hk_panel', im)
im = flat(BLU, 480, 220); text(im, '0.0', 'cond', 150, (240, 92), (255, 255, 255)); text(im, 'ALCOHOL FREE', 'bold', 30, (240, 192), (255, 255, 255)); place('hk_zero', im)
im = flat((244, 244, 244), 400, 80); logo(im, 'f1', (200, 40), 40, (225, 6, 0)); place('f1_white', im)

# ---- teams: garage wall art, boom sign, small logo
TEAMS = json.load(open(f'{HERE}/teams.json'))
def mark(im, t, xy, h, c=None, wmax=400):
    """Team name or symbol drawn from open logo outlines where one exists, otherwise set as type."""
    c = c or tuple(t['ink'])
    if t.get('logo'):
        P = np.concatenate(contours(t['logo'])[0]); r = np.ptp(P[:, 0]) / np.ptp(P[:, 1]); return logo(im, t['logo'], xy, min(h * t.get('lk', 1.), wmax / r), c)
    L = ImageDraw.Draw(im).textlength(t['word'], font=font(t.get('font', 'aveh'), h)); text(im, t['word'], t.get('font', 'aveh'), h, xy, c, shear=t.get('shear', 0.), sx=min(1., wmax / L))
def noise(im, a=6, s=3):
    n = np.random.default_rng(s).normal(size=(im.size[1] // 8 + 1, im.size[0] // 8 + 1)); n = np.asarray(Image.fromarray((n * 40 + 128).clip(0, 255).astype(np.uint8)).resize(im.size, Image.BICUBIC)).astype(float) - 128
    return Image.fromarray((np.asarray(im).astype(float) + n[..., None] * a / 40).clip(0, 255).astype(np.uint8))
for k, t in TEAMS.items():
    w, h = 1000, 352; im = flat(tuple(t['wall']), w, h); d = ImageDraw.Draw(im); a, b = tuple(t['a']), tuple(t['b'])
    d.rectangle([0, 0, w, 40], fill=a); d.rectangle([0, h - 40, w, h], fill=b); poly(im, [(w * .56, 40), (w * .70, 40), (w * .60, h - 40), (w * .46, h - 40)], a); poly(im, [(w * .72, 40), (w * .745, 40), (w * .645, h - 40), (w * .62, h - 40)], b)
    mark(im, t, (w * .24, h * .48), 96, tuple(t['wallink']))
    for i, s in enumerate(t['sponsors']):
        x, y = w * .82 + (i % 2) * 90 - 45 + 20, 92 + (i // 2) * 62
        if os.path.exists(f'{HERE}/art/{s}.svg'): logo(im, s, (x, y), 60, tuple(t['wallink']))
        else: text(im, s, 'bold', 24, (x, y), tuple(t['wallink']), sx=min(1., 84 / (len(s) * 13.5)))
    for x in range(0, w, 125): d.line([(x, 40), (x, h - 40)], fill=tuple(int(v * .82) for v in t['wall']), width=2)
    place(f'wall_{k}', im)
for k, t in TEAMS.items():
    im = flat(tuple(t['boom']), 1000, 88); [text(im, t['title'], 'aveh', 46, (x, 44), tuple(t['boomink'])) for x in (270, 760)]; place(f'sign_{k}', im)
for k, t in TEAMS.items():
    im = flat(tuple(t['a']), 240, 160); mark(im, t, (120, 80), 60 if t.get('logo') else 40, tuple(t['ink']), 200); place(f'logo_{k}', im)

# ---- hospitality lounge behind the glass (dim, warm lamps, silhouettes of people and tables)
for v in range(2):
    rng = np.random.default_rng(11 + v); im = flat((24, 20, 18), 1000, 300); d = ImageDraw.Draw(im)
    for y in range(300): d.line([(0, y), (1000, y)], fill=tuple(int(q * (.7 + .5 * math.exp(-((y - 60) / 70) ** 2))) for q in (30, 25, 21)))
    for i in range(5): x = 60 + i * 210 + rng.integers(-20, 20); d.rectangle([x, 70, x + 90, 128], fill=tuple(int(q) for q in rng.choice([(70, 30, 24), (30, 56, 92), (26, 78, 48), (84, 74, 60)])))
    im = im.filter(ImageFilter.GaussianBlur(2)); d = ImageDraw.Draw(im)
    for i in range(16): x = rng.integers(0, 1000); y = rng.integers(8, 52); r = rng.integers(3, 8); d.ellipse([x - r, y - r / 2, x + r, y + r / 2], fill=(255, 214, 160))
    for i in range(70): x = rng.integers(-10, 1000); q = rng.uniform(.8, 1.15); y = 300 - 172 * q; c = tuple(int(z * rng.uniform(.5, 1.6)) for z in ((16, 15, 17), (30, 24, 22), (44, 20, 20), (24, 28, 40))[rng.integers(0, 4)]); d.rounded_rectangle([x, y + 26, x + 38 * q, 320], 12, fill=c); d.ellipse([x + 9 * q, y, x + 29 * q, y + 26 * q], fill=(66, 48, 40))
    place(f'lounge{v}', im.filter(ImageFilter.GaussianBlur(1.2)))
place('white', flat((255, 255, 255), 24, 24)); place('dark', flat((20, 20, 22), 24, 24))
SH.save('art')

# ---- tiling maps
def tnoise(n, octs, seed):
    rng = np.random.default_rng(seed); o = np.zeros((n, n))
    for k, a in octs: g = rng.normal(size=(k, k)); g = np.pad(g, 2, mode='wrap'); z = np.asarray(Image.fromarray(g.astype(np.float32)).resize(((k + 4) * n // k, (k + 4) * n // k), Image.BICUBIC)); s = 2 * n // k; o += a * z[s:s + n, s:s + n]
    return o
n = 1024; g = tnoise(n, [(4, .5), (8, .6), (32, .5), (128, .6), (512, .8)], 5); base = 205 + g * 9; rng = np.random.default_rng(3)
im = Image.fromarray(np.stack([base * 1.0, base * .985, base * .955], 2).clip(0, 255).astype(np.uint8)); d = ImageDraw.Draw(im)
for i in range(420): x, y, r = rng.integers(0, n), rng.integers(0, n), rng.uniform(.5, 2.4); q = int(rng.integers(120, 178)); d.ellipse([x - r, y - r, x + r, y + r], fill=(q, q, q - 4))
im.save(f'{HERE}/build/concrete.png')
n = 512; g = tnoise(n, [(4, .6), (16, .4), (128, .3)], 8); base = 240 + g * 4; a = np.stack([base, base * .992, base * .975], 2)
for i in range(4): a[:, i * 128:i * 128 + 2] *= .45; a[:, i * 128 + 2:i * 128 + 4] *= .85; a[:, i * 128 + 4:i * 128 + 128] *= [.985, 1.0, .975, .995][i]
Image.fromarray(a.clip(0, 255).astype(np.uint8)).save(f'{HERE}/build/panel.png')
n = 256; im = Image.new('RGBA', (n * 4, n * 4), (200, 203, 206, 26)); d = ImageDraw.Draw(im)   # welded debris mesh, 50 x 50 mm (tile 0.4 m), blended
for i in range(8): d.line([(i * 128 + 64, 0), (i * 128 + 64, n * 4)], fill=(225, 228, 230, 235), width=17); d.line([(0, i * 128 + 64), (n * 4, i * 128 + 64)], fill=(190, 194, 198, 235), width=17)
im.resize((n, n), Image.LANCZOS).save(f'{HERE}/build/mesh.png')
# floor light in front of the garages (emissive map of M_Concrete_Pit); 1.0 in the map = 1.4 scene-linear
from dims import *
w, h = 2048, 64; uu = FU0 + (np.arange(w) + .5) / w * (FU1 - FU0); vv = FV1 - (np.arange(h) + .5) / h * (FV1 - FV0); X, Y = np.meshgrid(uu, vv); f = np.clip(floor_light(X, Y) - .20, 0, 1.4); k_ = np.clip((30 - X) / 20, 0, 1); f = (f + .34 * k_ * k_ * (3 - 2 * k_)) / 2.2   # the pavement before the first box is the brightest place of the lane (tsn 381.5: 205 to 220)
f = f[..., None] * np.array([1.02, .985, 1.04]); Image.fromarray((np.where(f <= .0031308, f * 12.92, 1.055 * np.maximum(f, 1e-6) ** (1 / 2.4) - .055).clip(0, 1) * 255).astype(np.uint8)).save(f'{HERE}/build/floorlight.png')
