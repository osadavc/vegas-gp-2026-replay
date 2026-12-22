"""Second and third picture sheet: everything small in the pit lane (art2) and the vehicles and machines beside the track (art3).
Run: ./run.sh atlas2.py -> build/art2.png, art2.json, art3.png, art3.json, shadow.png. All artwork is drawn here; frames were only looked at."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from artkit import *
T = json.load(open(f'{HERE}/teams.json')); S = Sheet(4096, 3072); P = S.later; D = ImageDraw.Draw; W3 = (246, 246, 248)
def fit(im, s, f, h, xy, fill, wmax, anchor='mm', **k): L = D(im).textlength(s, font=font(f, h)); text(im, s, f, h, xy, fill, anchor, sx=min(k.pop('sx', 1.), wmax / max(L, 1)), **k)
def spark(im, x, y, r, c): poly(im, [(x + (r if i % 2 == 0 else r * .22) * math.sin(i * math.pi / 4) * (1 if i % 4 == 0 else .7), y - (r if i % 2 == 0 else r * .22) * math.cos(i * math.pi / 4)) for i in range(8)], c)
def fia(im, cx, cy, h, c): d = D(im); d.ellipse([cx - h * .62, cy - h * .5, cx + h * .62, cy + h * .5], outline=c, width=max(2, int(h * .04))); d.ellipse([cx - h * .30, cy - h * .5, cx + h * .30, cy + h * .5], outline=c, width=max(1, int(h * .02))); text(im, 'FIA', 'black', h * .42, (cx, cy), c, sx=1.15)
def lv_script(im, x, y, h, c): text(im, 'Las Vegas', 'script', h, (x, y), c, shear=.12, stroke=max(1, int(h * .03)), sfill=c, rot=6)
def glow(w, h, spots, base=(8, 8, 10)):
    X, Y = np.meshgrid(np.arange(w), np.arange(h)); a = np.zeros((h, w, 3)) + base
    for x, y, rx, ry, c in spots: a += np.exp(-((X - x) / rx) ** 2 - ((Y - y) / ry) ** 2)[..., None] * np.array(c)
    return Image.fromarray(a.clip(0, 255).astype(np.uint8))
def tlogo(im, t, xy, h, c, wmax=400):
    if t.get('logo'): p = np.concatenate(contours(t['logo'])[0]); r = np.ptp(p[:, 0]) / np.ptp(p[:, 1]); logo(im, t['logo'], xy, min(h * t.get('lk', 1.), wmax / r), c)
    else: fit(im, t['word'], t.get('font', 'aveh'), h * .8, xy, c, wmax)

# red lamp panel under the deck: the F1 mark above its own mirror image, white-hot inside a red edge (qualifying highlights 220 s, close)
im = flat((9, 2, 2), 200, 230); lay = flat((0, 0, 0), 200, 230); logo(lay, 'f1', (100, 74), 46, (255, 255, 255)); low = lay.crop((0, 30, 200, 118)).transpose(Image.ROTATE_180); lay.paste(low, (0, 114))
m = np.asarray(lay.convert('L')).astype(float) / 255; wide = np.asarray(lay.convert('L').filter(ImageFilter.MaxFilter(15)).filter(ImageFilter.GaussianBlur(7))).astype(float) / 255
P('f1lamp', Image.fromarray((np.array([176, 12, 6]) + wide[..., None] * np.array([74, 34, 8]) + m[..., None] * np.array([20, 180, 110])).clip(0, 255).astype(np.uint8)))
P('vent', Image.fromarray(np.broadcast_to(np.where(np.arange(64) % 8 < 5, 26, 90)[:, None, None], (64, 128, 3)).astype(np.uint8)))

# name bands above the garage doors (measured at Ferrari and Red Bull in qualifying; the other nine follow the same pattern: estimated)
NAMES = {3: ('Max', 'VERSTAPPEN'), 6: ('Isack', 'HADJAR'), 1: ('Lando', 'NORRIS'), 81: ('Oscar', 'PIASTRI'), 12: ('Kimi', 'ANTONELLI'), 63: ('George', 'RUSSELL'), 10: ('Pierre', 'GASLY'), 43: ('Franco', 'COLAPINTO'), 44: ('Lewis', 'HAMILTON'), 16: ('Charles', 'LECLERC'), 55: ('Carlos', 'SAINZ'), 23: ('Alex', 'ALBON'), 27: ('Nico', 'HÜLKENBERG'), 5: ('Gabriel', 'BORTOLETO'), 87: ('Oliver', 'BEARMAN'), 51: ('Rafael', 'CÂMARA'), 30: ('Liam', 'LAWSON'), 41: ('Arvid', 'LINDBLAD'), 18: ('Lance', 'STROLL'), 14: ('Fernando', 'ALONSO'), 77: ('Valtteri', 'BOTTAS'), 11: ('Sergio', 'PÉREZ')}
TEAMOF = dict(redbull=(3, 6), mclaren=(1, 81), mercedes=(63, 12), alpine=(10, 43), ferrari=(44, 16), williams=(23, 55), audi=(5, 27), haas=(87, 51), racingbulls=(30, 41), astonmartin=(18, 14), cadillac=(11, 77))
HUE = dict(redbull=(40, 80, 230), mclaren=(255, 120, 0), mercedes=(0, 215, 190), alpine=(255, 110, 190), ferrari=(235, 20, 30), williams=(20, 110, 255), audi=(235, 50, 30), haas=(225, 30, 40), racingbulls=(90, 130, 255), astonmartin=(0, 165, 120), cadillac=(200, 205, 215))
for t, ns in TEAMOF.items():
    c = np.array(HUE[t])
    for n in ns:
        w, h = 1000, 92; rng = np.random.default_rng(n); im = glow(w, h, [(w * .80, h * .5, 170, 60, c * .75), (w * .52, h * .9, 120, 40, c * .35), (30, h * .2, 90, 50, c * .45)]); f, l = NAMES[n]
        for k in range(9): spark(im, rng.uniform(.55, .99) * w, rng.uniform(.12, .9) * h, rng.uniform(7, 24), tuple(int(v) for v in np.minimum(255, c * rng.uniform(.6, 1.25) + 20)))
        text(im, str(n), 'black', 62, (112, 48), W3, 'rm', shear=.2); text(im, f, 'script', 40, (132, 24), W3, 'lm'); fit(im, l, 'aveh', 46, (128, 62), W3, 330, 'lm', sx=1.25); P(f'name_{n}', im)
    w = 640; im = glow(w, 92, [(w * .5, 46, 240, 50, c * .35)]); (logo(im, 'redbull', (w * .5, 46), 64, (235, 60, 60)) if t == 'redbull' else tlogo(im, T[t], (w * .5, 46), 54, W3, 420)); P(f'band_{t}', im)
    im = flat((232, 233, 236), 256, 128); tlogo(im, T[t], (128, 64), 74, tuple(int(v * .8) for v in c) if t not in ('cadillac', 'racingbulls') else (24, 24, 30), 190); P(f'head_{t}', im)
# booms: tip on the left (L) and on the right (R)
BOOM = dict(redbull=((255, 196, 0), (18, 24, 66), [('ORACLE', W3), ('Red Bull', (235, 40, 50)), ('RACING', W3)]), ferrari=((16, 16, 18), (16, 16, 18), [('CEVA', W3), ('LOGISTICS', W3)]), williams=((250, 110, 20), (12, 26, 84), [('ATLASSIAN', W3), ('Williams', W3), ('F1 TEAM', W3)]), mclaren=((30, 28, 28), (255, 128, 0), [('McLaren', (20, 20, 22)), ('Mastercard', (20, 20, 22))]), mercedes=((14, 15, 17), (14, 15, 17), [('PETRONAS', (0, 210, 190)), ('Mercedes', W3)]), alpine=((236, 238, 242), (236, 238, 242), [('BWT', (240, 90, 170)), ('ALPINE', (30, 80, 200)), ('MSC', (24, 40, 110))]), cadillac=((214, 240, 20), (214, 240, 20), [('CADILLAC', (16, 16, 18))]), astonmartin=((190, 220, 40), (2, 70, 58), [('aramco', W3), ('ASTON MARTIN', W3)]), haas=((220, 26, 36), (232, 233, 236), [('TOYOTA', (20, 20, 22)), ('HAAS', (220, 26, 36))]), audi=((235, 50, 24), (36, 37, 40), [('Audi', W3), ('Revolut', W3)]), racingbulls=((20, 20, 23), (20, 20, 23), [('VISA', W3), ('RACING BULLS', W3)]))
for t, (tip, body, ws) in BOOM.items():
    for sd in 'LR':
        im = flat(body, 1200, 76); D(im).rectangle([0, 0, 120, 76] if sd == 'L' else [1080, 0, 1200, 76], fill=tip); x = 190
        items = ws if sd == 'L' else ws[::-1]; wd = [D(im).textlength(s, font=font('aveh', 46)) for s, _ in items]; x = 150 if sd == 'L' else 1050 - sum(wd) - 60 * (len(wd) - 1)
        for (s, c), q in zip(items, wd): text(im, s, 'aveh', 46, (x, 38), c, 'lm'); x += q + 60
        P(f'boom{sd}_{t}', im)
# pit entry: interview wall, mat, boards
im = glow(1800, 420, [(300, 380, 500, 200, (30, 8, 20)), (1500, 60, 500, 220, (10, 14, 30))], (34, 36, 36)); logo(im, 'f1', (300, 170), 84, W3); text(im, 'LAS VEGAS', 'aveh', 62, (300, 262), W3, sx=1.1); text(im, 'GRAND PRIX', 'aveh', 38, (300, 318), W3, sx=1.2); [D(im).line([(120 + 34 * k, 366), (138 + 34 * k, 366)], fill=(230, 30, 50), width=9) for k in range(11)]
text(im, 'ROUND 21', 'aveh', 40, (900, 90), (205, 250, 60), track=6); lv_script(im, 900, 220, 150, (205, 250, 60)); logo(im, 'f1', (1500, 170), 84, W3); text(im, 'LAS VEGAS', 'aveh', 62, (1500, 262), W3, sx=1.1); text(im, 'GRAND PRIX', 'aveh', 38, (1500, 318), W3, sx=1.2); [spark(im, x, y, r, (205, 250, 60)) for x, y, r in ((660, 80, 22), (1160, 330, 30), (1230, 90, 16), (640, 330, 14))]; P('lvwall', im)
def partners(w, h, bg=(10, 14, 40)):
    im = flat(bg, w, h); names = ['MSC', 'QATAR', 'Lenovo', 'aramco', 'LVMH', 'F1', 'PIRELLI', 'aws', 'Heineken', 'DHL', 'salesforce']; k = w / len(names)
    for i, n in enumerate(names):
        x = k * (i + .5)
        if n == 'F1': logo(im, 'f1', (x, h / 2), h * .34, (225, 40, 40))
        else: fit(im, n, dict(LVMH='ave', Heineken='clar', PIRELLI='black').get(n, 'aveh'), h * .36, (x, h / 2), W3, k * .74)
    return im
P('partnerrow', partners(1800, 84))
im = flat((126, 123, 125), 1100, 460); d = D(im); rs = np.random.default_rng(3)   # oval mat, two rows of white letters, faint coloured stars, FIA and series marks at the lower left (tsn 381.5)
for _ in range(60): x, y, r = rs.integers(40, 1060), rs.integers(30, 430), rs.integers(5, 13); [d.line([(x - r * math.cos(t), y - r * math.sin(t) * .67), (x + r * math.cos(t), y + r * math.sin(t) * .67)], fill=[(112, 124, 160), (150, 104, 110), (146, 146, 150)][_ % 3], width=2) for t in (.3, 1.35, 2.4)]
text(im, 'VEGAS,', 'black', 150, (600, 158), W3, sx=1.42); text(im, 'BABY!', 'black', 150, (690, 296), W3, sx=1.42); fia(im, 268, 318, 112, (120, 150, 215)); poly(im, [(110, 250), (170, 225), (228, 250), (228, 292), (170, 318), (110, 292)], (150, 44, 52)); logo(im, 'f1', (170, 272), 26, (120, 118, 120)); text(im, 'LAS VEGAS GRAND PRIX', 'aveh', 30, (640, 400), (176, 177, 180), sx=1.3)
P('oval', im)
im = flat((6, 62, 128), 512, 200); fia(im, 130, 100, 140, W3); fia(im, 384, 100, 140, W3); P('fia2', im)
im = flat((205, 22, 62), 640, 200); logo(im, 'f1', (130, 100), 50, W3); lv_script(im, 440, 104, 74, W3); P('f1lv', im)
im = flat((22, 24, 28), 640, 640); d = D(im); d.rectangle([30, 30, 610, 610], outline=(210, 212, 216), width=10); fia(im, 320, 250, 230, (230, 232, 236)); text(im, 'WEIGHING', 'aveh', 64, (320, 470), (230, 232, 236)); P('weigh', im)
im = flat((52, 54, 57), 1300, 420); text(im, 'TAG', 'black', 150, (60, 210), W3, 'lm'); text(im, 'Heuer', 'black', 150, (430, 210), W3, 'lm'); poly(im, [(1000, 60), (1200, 60), (1200, 270), (1100, 372), (1000, 270)], (225, 226, 228)); poly(im, [(1014, 74), (1186, 74), (1186, 190), (1014, 190)], (10, 120, 70)); poly(im, [(1014, 200), (1186, 200), (1186, 262), (1100, 350), (1014, 262)], (200, 24, 36)); text(im, 'TAG', 'black', 56, (1100, 132), W3); text(im, 'HEUER', 'black', 40, (1100, 232), W3); P('tag2', im)
im = flat((14, 14, 16), 160, 160); poly(im, [(24, 64), (92, 64), (92, 34), (140, 80), (92, 126), (92, 96), (24, 96)], (255, 190, 0)); P('arrow', im)
im = flat((10, 14, 40), 200, 260); poly(im, [(14, 14), (186, 14), (186, 170), (100, 248), (14, 170)], (235, 30, 60)); poly(im, [(24, 24), (176, 24), (176, 164), (100, 234), (24, 164)], (12, 16, 44)); logo(im, 'redbull', (100, 78), 50, (235, 50, 50)); [poly(im, [(60, 130 + 30 * k), (100, 154 + 30 * k), (140, 130 + 30 * k), (140, 142 + 30 * k), (100, 168 + 30 * k), (60, 142 + 30 * k)], W3) for k in range(2)]; P('shield', im)
im = flat((18, 18, 19), 256, 64); text(im, 'PIRELLI', 'black', 26, (128, 24), (240, 190, 20)); text(im, 'TYRE BLANKET', 'bold', 14, (128, 48), (240, 190, 20)); P('blanket', im)
im = flat((192, 16, 34), 900, 90); text(im, 'MOËT & CHANDON', 'didot', 70, (450, 46), W3, sx=1.1); P('moet', im)
a = np.zeros((160, 1400, 3)); X, Y = np.meshgrid(np.arange(1400), np.arange(160)); q = ((X + Y * .6) // 80 + (Y * 1.05 // 54)) % 2; f = np.clip((X - 260) / 60, 0, 1) * np.clip((900 - X) / 60, 0, 1); a += (6, 40, 14); a = a * (1 - f[..., None]) + f[..., None] * np.where(q[..., None], (245, 240, 235), (12, 12, 14)); r = np.clip((X - 960) / 40, 0, 1)[..., None]; a = a * (1 - r) + r * np.array((200, 20, 50)); P('podled', Image.fromarray(a.clip(0, 255).astype(np.uint8)))
im = flat((250, 226, 0), 200, 140); text(im, 'P', 'black', 110, (100, 66), (16, 16, 18)); P('pboard', im)
for t, ns in TEAMOF.items(): im = flat((238, 239, 242), 420, 70); text(im, str(ns[0]), 'black', 50, (76, 36), tuple(int(v * .85) for v in HUE[t]) if t != 'cadillac' else (20, 20, 24), shear=.2); text(im, str(ns[1]), 'black', 50, (344, 36), tuple(int(v * .85) for v in HUE[t]) if t != 'cadillac' else (20, 20, 24), shear=.2); tlogo(im, T[t], (210, 35), 44, (30, 30, 34), 130); P(f'lbox_{t}', im)
im = flat((14, 13, 18), 512, 176); logo(im, 'f1', (256, 42), 34, (238, 44, 60)); text(im, 'LAS VEGAS', 'aveh', 44, (256, 88), W3, sx=1.1); text(im, 'GRAND PRIX', 'aveh', 34, (256, 130), W3, sx=1.1); D(im).polygon([(0, 176), (0, 96), (120, 176)], fill=(170, 24, 84)); D(im).polygon([(512, 0), (512, 90), (400, 0)], fill=(170, 24, 84)); P('lvboard', im)
im = flat((10, 30, 84), 512, 176); fia(im, 82, 88, 118, W3); text(im, 'PARC FERMÉ', 'aveh', 58, (318, 90), W3, sx=.95); P('ferme', im)
for n_, bg, fg, f_, t_ in (('roof_williams', (196, 198, 200), (14, 16, 20), 'aveh', 'Williams'), ('roof_ferrari', (26, 26, 28), (236, 236, 236), 'aveh', 'Ferrari')): im = flat(bg, 360, 96); text(im, t_, f_, 62, (180, 48), fg, shear=.18); P(n_, im)   # words on the stand roofs, seen from above in tsn 393
P('white2', flat((255, 255, 255), 24, 24)); S.save('art2')

# ------------------------------------------------------------------ sheet 3: vehicles
S = Sheet(1024, 1024); P = S.later
im = flat((250, 250, 250), 256, 64); text(im, 'SAFETY', 'black', 50, (128, 32), (205, 20, 30)); P('safety', im)
im = flat((250, 250, 250), 420, 64); text(im, 'AMBULANCE', 'black', 50, (210, 32), (205, 24, 30)); P('ambulance', im)
im = flat((250, 250, 250), 128, 128); [poly(im, [(64 + 54 * math.cos(a - .27), 64 + 54 * math.sin(a - .27)), (64 + 54 * math.cos(a + .27), 64 + 54 * math.sin(a + .27)), (64 - 54 * math.cos(a - .27), 64 - 54 * math.sin(a - .27)), (64 - 54 * math.cos(a + .27), 64 - 54 * math.sin(a + .27))], (20, 70, 180)) for a in (math.pi / 2, math.pi / 6, -math.pi / 6)]; P('star', im)
im = flat((252, 252, 252), 128, 128); d = D(im); d.rectangle([48, 16, 80, 112], fill=(215, 20, 30)); d.rectangle([16, 48, 112, 80], fill=(215, 20, 30)); P('cross', im)
im = flat((250, 184, 0), 256, 64); text(im, 'JCB', 'black', 56, (128, 32), (16, 16, 18), shear=.18, sx=1.2); P('jcb', im)
im = flat((205, 24, 34), 420, 64); text(im, 'FIRE RESCUE', 'black', 44, (210, 32), (250, 250, 250)); P('fire', im)
im = flat((250, 250, 250), 420, 64); text(im, 'MEDICAL CAR', 'black', 44, (210, 32), (205, 24, 34)); P('medcar', im)
im = flat((20, 21, 23), 256, 96); d = D(im); [d.rectangle([10, 10 + 16 * k, 246, 18 + 16 * k], fill=(150, 152, 156)) for k in range(5)]; P('grille', im)
im = flat((26, 28, 32), 256, 128); a = np.asarray(im).astype(float); a += (np.linspace(1, 0, 128)[:, None, None] ** 2) * np.array([70, 74, 84]); a[:, 60:84] += 14; a[:, 150:200] += 10; P('glass', Image.fromarray(a.clip(0, 255).astype(np.uint8)))
im = flat((176, 178, 182), 128, 256); d = D(im); [d.line([(0, y), (128, y)], fill=(112, 114, 118), width=3) for y in range(0, 256, 18)]; P('roller', im)
im = flat((205, 24, 34), 256, 128); [poly(im, [(x, 128), (x + 64, 0), (x + 96, 0), (x + 32, 128)], (246, 226, 30)) for x in range(-128, 256, 64)]; P('chevron', im)
im = flat((238, 238, 236), 256, 128); d = D(im); [d.line([(x, 0), (x, 128)], fill=(196, 197, 196), width=2) for x in range(0, 256, 16)]; P('ribs', im)
im = flat((60, 62, 66), 256, 128); d = D(im); [d.rectangle([14 + 30 * i, 12, 34 + 30 * i, 116], fill=(22, 23, 25)) for i in range(8)]; P('louvre', im)
im = flat((92, 64, 38), 128, 128); d = D(im); [d.line([(0, y), (128, y)], fill=(54, 36, 20), width=3) for y in range(0, 129, 21)]; [d.line([(x, 0), (x, 128)], fill=(120, 86, 52), width=2) for x in (6, 122)]; P('wood', im)
im = flat((24, 25, 27), 160, 96); d = D(im); d.rectangle([2, 2, 157, 93], outline=(168, 170, 174), width=6); d.rectangle([56, 36, 104, 60], fill=(120, 122, 126)); text(im, 'TV', 'black', 22, (30, 24), (210, 210, 212)); P('case', im)
im = flat((250, 250, 250), 128, 96); im.paste(flat((190, 192, 196), 128, 14), (0, 40)); P('plate', im); P('white3', flat((255, 255, 255), 24, 24)); S.save('art3')
n = 64; x = np.linspace(-1, 1, n); s = np.clip(1 - np.abs(x), 0, 1) * 2; s = np.clip(s, 0, 1); s = s * s * (3 - 2 * s); a = (s[:, None] * s[None] * 255).astype(np.uint8); Image.merge('RGBA', [Image.new('L', (n, n), 255)] * 3 + [Image.fromarray(a)]).save(f'{HERE}/build/shadow.png')
