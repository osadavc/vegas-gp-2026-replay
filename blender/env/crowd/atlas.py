"""Paint public/models/env/crowd_detail.webp (clothing + faces) and crowd_flags.webp.
uv run --with numpy --with pillow python blender/env/crowd/atlas.py

crowd_detail: 8 columns x 3 rows of 128 x 192 cells. Row 0 torso fronts, row 1 torso backs, row 2 faces.
  R shade (0.5 = unchanged), G accent-colour mask (faces: hair-coloured brows and beard), B white mask (faces: eye whites). Lanyards are drawn in the shader.
crowd_flags: 8 x 4 cells of 128 x 80, plain colours. Generic designs: no team or sponsor logos.
"""
import os, numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
root = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../..')); out = os.path.join(root, 'public/models/env')
W, H, SS = 128, 192, 4
rng = np.random.default_rng(3)
def font(px):
    for p in ('/System/Library/Fonts/Supplemental/Arial Black.ttf', '/System/Library/Fonts/Supplemental/Arial Bold.ttf'):
        if os.path.exists(p): return ImageFont.truetype(p, px)
    return ImageFont.load_default(px)
def fbm(w, h, cells, seed):
    r = np.random.default_rng(seed); a = np.zeros((h, w))
    for i, (cx, cy) in enumerate(cells): a += np.asarray(Image.fromarray(r.random((cy, cx)).astype('f4')).resize((w, h), Image.BICUBIC)) / (i + 1)
    return (a - a.mean()) / (a.std() + 1e-6)
class Cell:
    def __init__(s): s.m = {k: Image.new('L', (W * SS, H * SS), 0) for k in ('dark', 'light', 'accent', 'white', 'lany')}; s.d = {k: ImageDraw.Draw(v) for k, v in s.m.items()}
    def _p(s, pts): return [(x * W * SS, (1 - y) * H * SS) for x, y in pts]
    def line(s, k, pts, w=.01, v=255): s.d[k].line(s._p(pts), fill=v, width=max(1, int(w * W * SS)), joint='curve')
    def poly(s, k, pts, v=255): s.d[k].polygon(s._p(pts), fill=v)
    def rect(s, k, x0, y0, x1, y1, v=255): s.poly(k, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], v)
    def oval(s, k, x, y, rx, ry, v=255): a, b = s._p([(x - rx, y + ry), (x + rx, y - ry)]); s.d[k].ellipse([a, b], fill=v)
    def text(s, k, x, y, t, size, v=255): a = s._p([(x, y)])[0]; s.d[k].text(a, t, fill=v, font=font(int(size * H * SS)), anchor='mm')
    def blur(s, k, r): s.m[k] = s.m[k].filter(ImageFilter.GaussianBlur(r * SS)); s.d[k] = ImageDraw.Draw(s.m[k])
    def out(s, folds, seed):
        f = lambda k: np.asarray(s.m[k].resize((W, H), Image.LANCZOS)).astype(float) / 255
        sh = .5 + folds * (.055 * fbm(W, H, [(4, 7), (7, 16), (12, 30)], seed)) - .42 * f('dark') + .30 * f('light')
        return np.stack([np.clip(sh, 0.03, 1), f('accent'), f('white'), f('lany')], -1)
def lanyard(c, x=.0):
    c.line('lany', [(.40, .93), (.46 + x, .60), (.50 + x, .52)], .035); c.line('lany', [(.60, .93), (.54 + x, .60), (.50 + x, .52)], .035); c.rect('lany', .44 + x, .40, .56 + x, .52); return c
def zipper(c, y0=.05, y1=.95): c.line('dark', [(.5, y0), (.5, y1)], .022); c.line('light', [(.52, y0), (.52, y1)], .008)
def hem(c): c.line('dark', [(0, .055), (1, .055)], .02)
fronts, backs = [], []
# 0 plain zip jacket
c = lanyard(Cell()); zipper(c); hem(c); [c.line('dark', p, .014) for p in ([(.22, .30), (.30, .14)], [(.78, .30), (.70, .14)])]; c.line('dark', [(.40, .92), (.5, .84), (.60, .92)], .02); fronts.append(c.out(1, 1))
c = Cell(); hem(c); c.line('dark', [(.1, .74), (.9, .74)], .008); backs.append(c.out(1, 2))
# 1 hoodie
c = lanyard(Cell()); hem(c); c.line('dark', [(.24, .10), (.30, .30), (.70, .30), (.76, .10)], .014); c.line('white', [(.45, .90), (.44, .70)], .014, 170); c.line('white', [(.55, .90), (.565, .68)], .014, 170); c.line('dark', [(.33, .92), (.5, .80), (.67, .92)], .03); fronts.append(c.out(1.1, 3))
c = Cell(); hem(c); c.text('white', .5, .60, 'VEGAS', .105, 200); backs.append(c.out(1.1, 4))
# 2 team shirt: accent sides, white blocks
c = lanyard(Cell()); c.poly('accent', [(0, 0), (.20, 0), (.27, .45), (.10, 1), (0, 1)]); c.poly('accent', [(1, 0), (.80, 0), (.73, .45), (.90, 1), (1, 1)]); c.rect('white', .33, .60, .67, .66, 220); c.rect('white', .60, .74, .70, .79, 220); c.rect('white', .40, .50, .60, .535, 160); c.line('dark', [(.42, .94), (.5, .86), (.58, .94)], .02); fronts.append(c.out(.8, 5))
c = Cell(); c.poly('accent', [(0, 0), (.20, 0), (.27, .45), (.10, 1), (0, 1)]); c.poly('accent', [(1, 0), (.80, 0), (.73, .45), (.90, 1), (1, 1)]); c.rect('white', .28, .74, .72, .80, 230); c.rect('white', .36, .62, .64, .665, 160); backs.append(c.out(.8, 6))
# 3 team jacket: accent yoke, zip, big back mark
c = lanyard(Cell()); c.poly('accent', [(0, .70), (.5, .60), (1, .70), (1, 1), (0, 1)]); zipper(c); hem(c); c.rect('white', .60, .66, .74, .71, 230); c.rect('white', .24, .67, .34, .71, 200); fronts.append(c.out(.9, 7))
c = Cell(); c.poly('accent', [(0, .78), (.5, .70), (1, .78), (1, 1), (0, 1)]); hem(c); c.rect('white', .22, .54, .78, .63, 235); c.rect('white', .34, .46, .66, .49, 160); backs.append(c.out(.9, 8))
# 4 puffer: horizontal baffles
def puffer(c):
    for y in np.linspace(.09, .90, 8): c.line('dark', [(0, y), (.25, y + .008), (.5, y), (.75, y + .008), (1, y)], .03)
    for y in np.linspace(.09, .90, 8) + .045: c.line('light', [(0, y), (1, y)], .045, 150)
    c.blur('dark', .8); c.blur('light', 2); return c
c = puffer(Cell()); zipper(c); fronts.append(c.out(.6, 9)); backs.append(puffer(Cell()).out(.6, 10))
# 5 shirt with a big chest graphic
c = lanyard(Cell()); c.oval('accent', .5, .62, .22, .145); c.text('white', .5, .625, '26', .17); fronts.append(c.out(.9, 11))
c = Cell(); c.text('accent', .5, .55, '26', .34); backs.append(c.out(.9, 12))
# 6 open jacket over a light shirt
c = lanyard(Cell()); c.poly('white', [(.38, 0), (.62, 0), (.60, .95), (.40, .95)], 215); c.line('dark', [(.375, 0), (.395, .95)], .04); c.line('dark', [(.625, 0), (.605, .95)], .04); c.line('dark', [(.20, .30), (.28, .14)], .012); fronts.append(c.out(1, 13))
c = Cell(); hem(c); c.line('dark', [(.5, .05), (.5, .9)], .008); backs.append(c.out(1, 14))
# 7 hi-vis vest: reflective bands
def vest(c):
    for y in (.26, .44): c.rect('white', 0, y, 1, y + .055)
    for x in (.24, .70): c.rect('white', x, .44, x + .065, 1)
    return c
c = vest(Cell()); zipper(c); fronts.append(c.out(.8, 15)); c = vest(Cell()); c.rect('dark', .30, .62, .70, .76, 90); backs.append(c.out(.8, 16))

faces = []
for i in range(8):
    c = Cell(); ey, ex, my = .545, .194, .295
    dk = Cell()  # soft shading, blurred separately
    for x in (-1, 1):
        dk.oval('dark', .5 + x * ex, ey + .02, .13, .055, 150); dk.oval('dark', .5 + x * .10, .40, .035, .03, 110); dk.oval('light', .5 + x * .24, .43, .10, .05, 120); dk.oval('dark', .5 + x * .46, .35, .10, .3, 120)
    dk.oval('light', .5, .47, .045, .10, 150); dk.oval('dark', .5, .235, .14, .022, 120); dk.oval('dark', .5, .06, .4, .08, 190); dk.oval('light', .5, .72, .22, .07, 80); dk.blur('dark', 3.2); dk.blur('light', 4)
    c.m['dark'] = dk.m['dark'].copy(); c.m['light'] = dk.m['light']; c.d['dark'] = ImageDraw.Draw(c.m['dark'])
    smile = [0, .02, .03, .0, .025, .01, .03, .015][i]; openm = i in (2, 6)
    for x in (-1, 1):
        c.oval('white', .5 + x * ex, ey, .062, .017, 105); c.oval('dark', .5 + x * ex, ey, .034, .024, 255); c.line('dark', [(.5 + x * (ex - .08), ey + .012), (.5 + x * ex, ey + .030), (.5 + x * (ex + .08), ey + .008)], .022, 230)
        c.line('accent', [(.5 + x * .085, ey + .075), (.5 + x * .20, ey + .095), (.5 + x * .30, ey + .070)], .032, 190 if i % 2 else 235)
    if openm: c.oval('dark', .5, my - .01, .10, .040, 255); c.rect('white', .43, my + .008, .57, my + .024, 210)
    else: c.line('dark', [(.5 - .12, my + smile), (.5, my - .004), (.5 + .12, my + smile)], .020, 210); c.line('dark', [(.5 - .08, my - .025), (.5, my - .034), (.5 + .08, my - .025)], .016, 60)
    if i in (1, 4, 6):  # beards
        b = Cell(); b.poly('accent', [(.10, .52), (.20, .40), (.36, .345), (.5, .36), (.64, .345), (.80, .40), (.90, .52), (.86, .20), (.66, .05), (.34, .05), (.14, .20)], 235 if i != 1 else 120); b.oval('accent', .5, my, .11, .032, 0); b.blur('accent', 1.6)
        c.m['accent'] = Image.fromarray(np.maximum(np.asarray(c.m['accent']), np.asarray(b.m['accent'])))
    if i in (3, 7):  # glasses
        for x in (-1, 1):
            r = [(.5 + x * ex + .13 * np.cos(t), ey - .005 + .062 * np.sin(t)) for t in np.linspace(0, 6.3, 24)]; c.line('dark', r, .02, 255)
        c.line('dark', [(.43, ey + .01), (.57, ey + .01)], .02, 255); c.line('dark', [(0, ey + .02), (.18, ey + .01)], .02, 255); c.line('dark', [(1, ey + .02), (.82, ey + .01)], .02, 255)
    faces.append(c.out(.25, 40 + i))
atlas = np.concatenate([np.concatenate(r, 1) for r in (fronts, backs, faces)], 0)
Image.fromarray((atlas[..., :3] * 255 + .5).clip(0, 255).astype('u1'), 'RGB').save(os.path.join(out, 'crowd_detail.webp'), lossless=True, exact=True)
prev = atlas.copy(); base = np.array([.25, .3, .6]); acc = np.array([.95, .45, .1]); rgb = base[None, None] * (prev[..., :1] * 2); rgb = rgb * (1 - prev[..., 1:2]) + acc * prev[..., 1:2]; rgb = rgb * (1 - prev[..., 2:3]) + prev[..., 2:3]; Image.fromarray((rgb.clip(0, 1) * 255).astype('u1')).save(os.environ.get('PREVIEW', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'detail_preview.png')))

# ---- flags
FW, FH = 128, 80
team = dict(mclaren=('#ff8000', '#14161a'), redbull=('#1b2a5c', '#e2203a'), mercedes=('#00c2ad', '#101316'), ferrari=('#dc0000', '#ffd400'), astonmartin=('#00665e', '#cedc00'), williams=('#1868db', '#ffffff'), alpine=('#0093cc', '#ff87bc'), racingbulls=('#f4f6ff', '#2a4bdc'), audi=('#bb0a30', '#c9ced3'), haas=('#f2f3f5', '#e6002b'), cadillac=('#d9dbe0', '#15171b'))
flags = []
def F(): i = Image.new('RGB', (FW * 4, FH * 4), '#ffffff'); return i, ImageDraw.Draw(i)
w, h = FW * 4, FH * 4
for k, (a, b) in team.items():
    i, d = F(); d.rectangle([0, 0, w, h], fill=a); s = len(flags) % 3
    if s == 0: d.polygon([(w * .55, 0), (w * .75, 0), (w * .45, h), (w * .25, h)], fill=b); d.polygon([(w * .82, 0), (w * .88, 0), (w * .58, h), (w * .52, h)], fill=b)
    elif s == 1: d.rectangle([0, h * .68, w, h], fill=b); d.ellipse([w * .36, h * .12, w * .64, h * .57], fill=b)
    else: d.polygon([(0, 0), (w * .38, h * .5), (0, h)], fill=b); d.rectangle([w * .45, h * .42, w, h * .58], fill=b)
    flags.append(i)
def bars(cols, vertical): 
    i, d = F(); n = len(cols)
    for k, c in enumerate(cols): d.rectangle([w * k / n, 0, w * (k + 1) / n, h] if vertical else [0, h * k / n, w, h * (k + 1) / n], fill=c)
    return i
flags += [bars(['#ae1c28', '#ffffff', '#21468b'], 0), bars(['#009246', '#ffffff', '#ce2b37'], 1), bars(['#0055a4', '#ffffff', '#ef4135'], 1), bars(['#111111', '#dd0000', '#ffce00'], 0), bars(['#ed2939', '#ffffff', '#ed2939'], 0)]
i = bars(['#aa151b', '#f1bf00', '#f1bf00', '#aa151b'], 0); flags.append(i)
i = bars(['#006847', '#ffffff', '#ce1126'], 1); ImageDraw.Draw(i).ellipse([w * .45, h * .40, w * .55, h * .58], fill='#7a5a2a'); flags.append(i)
def union(d, x0, y0, w, h):
    d.rectangle([x0, y0, x0 + w, y0 + h], fill='#012169')
    for c, t in (('#ffffff', .16), ('#c8102e', .06)): d.line([(x0, y0), (x0 + w, y0 + h)], fill=c, width=int(h * t)); d.line([(x0, y0 + h), (x0 + w, y0)], fill=c, width=int(h * t))
    for c, t in (('#ffffff', .30), ('#c8102e', .18)): d.rectangle([x0 + w / 2 - h * t / 2, y0, x0 + w / 2 + h * t / 2, y0 + h], fill=c); d.rectangle([x0, y0 + h / 2 - h * t / 2, x0 + w, y0 + h / 2 + h * t / 2], fill=c)
i, d = F(); union(d, 0, 0, w, h); flags.append(i)
i, d = F()
for k in range(13): d.rectangle([0, h * k / 13, w, h * (k + 1) / 13], fill='#b22234' if k % 2 == 0 else '#ffffff')
d.rectangle([0, 0, w * .4, h * 7 / 13], fill='#3c3b6e')
for a in range(5):
    for b in range(6): d.ellipse([w * (.03 + b * .062), h * (.04 + a * .1), w * (.03 + b * .062) + 9, h * (.04 + a * .1) + 9], fill='#ffffff')
flags.append(i); flags.append(i.copy())
i, d = F(); d.rectangle([0, 0, w, h], fill='#012169'); i2, d2 = F(); union(d2, 0, 0, w, h); i.paste(i2.resize((w // 2, h // 2)), (0, 0))
for x, y, r in ((.25, .78, 20), (.75, .2, 12), (.65, .45, 12), (.85, .42, 12), (.75, .8, 12)): d.ellipse([w * x - r, h * y - r, w * x + r, h * y + r], fill='#ffffff')
flags.append(i)
i, d = F(); d.rectangle([0, 0, w, h], fill='#ffffff'); d.rectangle([0, 0, w * .26, h], fill='#d80621'); d.rectangle([w * .74, 0, w, h], fill='#d80621'); d.polygon([(w * .5, h * .18), (w * .56, h * .36), (w * .64, h * .34), (w * .60, h * .62), (w * .5, h * .70), (w * .40, h * .62), (w * .36, h * .34), (w * .44, h * .36)], fill='#d80621'); flags.append(i)
i, d = F(); d.rectangle([0, 0, w, h], fill='#ffffff'); d.rectangle([0, h / 2, w, h], fill='#dc143c'); flags.append(i)  # Monaco, bottom red
i, d = F(); d.rectangle([0, 0, w, h], fill='#009b3a'); d.polygon([(w * .5, h * .08), (w * .93, h * .5), (w * .5, h * .92), (w * .07, h * .5)], fill='#fedf00'); d.ellipse([w * .37, h * .30, w * .63, h * .70], fill='#002776'); flags.append(i)
i, d = F()
for a in range(8):
    for b in range(5): d.rectangle([w * a / 8, h * b / 5, w * (a + 1) / 8, h * (b + 1) / 5], fill='#101010' if (a + b) % 2 else '#f6f6f6')
flags.append(i)  # chequered
i, d = F(); d.rectangle([0, 0, w, h], fill='#ffd000'); flags.append(i)  # marshal yellow
i, d = F(); d.rectangle([0, 0, w, h], fill='#00a651'); flags.append(i)
i, d = F(); d.rectangle([0, 0, w, h], fill='#e4002b'); flags.append(i)
while len(flags) < 32: flags.append(flags[len(flags) % 11].copy())
print('flags', len(flags))
sheet = Image.new('RGB', (FW * 8, FH * 4))
for k, f in enumerate(flags[:32]): sheet.paste(f.resize((FW, FH), Image.LANCZOS), (k % 8 * FW, k // 8 * FH))
sheet.save(os.path.join(out, 'crowd_flags.webp'), quality=88)
