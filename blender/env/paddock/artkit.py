"""Drawing helpers for the picture sheets: fonts, sheared text, vector logos (drawn by hand from outlines in art/), shelf packing."""
import json, math, os, re, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
from fontTools.svgLib.path import parse_path
from fontTools.pens.recordingPen import DecomposingRecordingPen
HERE = os.path.dirname(os.path.abspath(__file__))
SUP = '/System/Library/Fonts/Supplemental/'
FN = dict(black=(SUP + 'Arial Black.ttf', 0), bold=(SUP + 'Arial Bold.ttf', 0), reg=(SUP + 'Arial.ttf', 0), din=(SUP + 'DIN Condensed Bold.ttf', 0), rock=(SUP + 'Rockwell.ttc', 2), clar=(SUP + 'SuperClarendon.ttc', 7), round=(SUP + 'Arial Rounded Bold.ttf', 0), ave=('/System/Library/Fonts/Avenir Next.ttc', 2), aveh=('/System/Library/Fonts/Avenir Next.ttc', 8), helv=('/System/Library/Fonts/HelveticaNeue.ttc', 1), cond=('/System/Library/Fonts/HelveticaNeue.ttc', 9), didot=(SUP + 'Didot.ttc', 2), futura=(SUP + 'Futura.ttc', 0), narrow=(SUP + 'Arial Narrow Bold.ttf', 0), script=(SUP + 'SnellRoundhand.ttc', 2))
def font(n, s): return ImageFont.truetype(FN[n][0], int(s), index=FN[n][1])

class Sheet:
    """Shelf packing with a border copied from the image edge, so that mip levels do not bleed."""
    def __init__(s, w, h): s.A, s.R, s.c, s.W, s.H = Image.new('RGB', (w, h), (0, 0, 0)), {}, [0, 0, 0], w, h
    def place(s, name, im, pad=4):
        w, h = im.size; x, y, hh = s.c
        if x + w + 2 * pad > s.W: x, y, hh = 0, y + hh, 0
        if y + h + 2 * pad > s.H: sys.exit(f'sheet full at {name}')
        im = im.convert('RGB'); s.A.paste(im.resize((w + 2 * pad, h + 2 * pad)), (x, y)); s.A.paste(im, (x + pad, y + pad)); s.R[name] = [x + pad, y + pad, w, h]; s.c = [x + w + 2 * pad, y, max(hh, h + 2 * pad)]
    def later(s, name, im): s.q = getattr(s, 'q', []); s.q.append((name, im))   # packed by height when saving
    def save(s, stem):
        for n, im in sorted(getattr(s, 'q', []), key=lambda x: -x[1].size[1]): s.place(n, im)
        s.A.save(f'{HERE}/build/{stem}.png'); json.dump(dict(size=[s.W, s.H], r=s.R), open(f'{HERE}/build/{stem}.json', 'w')); print(stem, 'used to y =', s.c[1] + s.c[2], 'of', s.H)

def flat(c, w, h): return Image.new('RGB', (w, h), c)
def text(im, s, f, size, xy, fill, anchor='mm', shear=0., sx=1., track=0, stroke=0, sfill=None, rot=0):
    """Text with optional shear (italic), horizontal scale and letter spacing."""
    ft = font(f, size * 2); d0 = ImageDraw.Draw(Image.new('L', (4, 4))); wd = sum(d0.textlength(c, font=ft) + track * 2 for c in s) - track * 2 if track else d0.textlength(s, font=ft)
    asc, desc = ft.getmetrics(); L = Image.new('L', (int(wd + size * 2), asc + desc + 8), 0); S = L.copy(); d, ds = ImageDraw.Draw(L), ImageDraw.Draw(S); x = size
    for c in (s if track else [s]):
        d.text((x, 4), c, font=ft, fill=255)
        if stroke: ds.text((x, 4), c, font=ft, fill=255, stroke_width=stroke * 2)
        x += d0.textlength(c, font=ft) + track * 2
    b = L.getbbox(); 
    if not b: return
    ext = int(abs(shear) * (b[3] - b[1])) + stroke * 2 + 4; b = (b[0] - ext, b[1] - stroke * 2, b[2] + ext, b[3] + stroke * 2)
    def out(m):
        m = m.crop(b); w, h = m.size
        if shear: m = m.transform((w, h), Image.AFFINE, (1, shear, -shear * h / 2, 0, 1, 0), Image.BICUBIC)
        m = m.resize((max(1, int(w * sx / 2)), max(1, h // 2)), Image.LANCZOS)
        return m.rotate(rot, Image.BICUBIC, expand=True) if rot else m
    m = out(L); w, h = m.size; X, Y = xy; X -= dict(l=0, m=w / 2, r=w)[anchor[0]]; Y -= dict(t=0, m=h / 2, b=h)[anchor[1]]
    if stroke: im.paste(Image.new('RGB', m.size, sfill), (int(X), int(Y)), out(S))
    im.paste(Image.new('RGB', m.size, fill), (int(X), int(Y)), m)

def contours(name):
    s = open(f'{HERE}/art/{name}.svg').read(); vb = [float(v) for v in re.search(r'viewBox="([^"]+)"', s)[1].split()]; pen = DecomposingRecordingPen(None)
    for p in re.findall(r'<path[^>]*\bd="([^"]+)"', s): parse_path(p, pen)
    cs, c = [], []
    for op, a in pen.value:
        if op == 'moveTo':
            if len(c) > 2: cs.append(c)
            c = [a[0]]
        elif op == 'lineTo': c.append(a[0])
        elif op in ('curveTo', 'qCurveTo'):
            p = np.array([c[-1], *a], float); n = len(p) - 1
            for t in np.linspace(0, 1, 9)[1:]: c.append(tuple(sum(math.comb(n, i) * (1 - t) ** (n - i) * t ** i * p[i] for i in range(n + 1))))
    if len(c) > 2: cs.append(c)
    return cs, vb
def logo(im, name, xy, h, fill, shear=0.):
    """Vector logo (even-odd fill) scaled to a height of its own outline, centred on xy."""
    cs, _ = contours(name); P = np.concatenate(cs); lo, hi = P.min(0), P.max(0); k = h / (hi[1] - lo[1]); w = int((hi[0] - lo[0]) * k) + 2; M = Image.new('L', (w * 4, int(h + 2) * 4), 0)
    for c in cs:
        m = Image.new('L', M.size, 0); ImageDraw.Draw(m).polygon([((x - lo[0]) * k * 4 + 4, (y - lo[1]) * k * 4 + 4) for x, y in c], fill=255); M = ImageChops.difference(M, m)
    M = M.resize((w, int(h + 2)), Image.LANCZOS); im.paste(Image.new('RGB', M.size, fill), (int(xy[0] - w / 2), int(xy[1] - h / 2)), M); return w
def poly(im, pts, fill, s=4):
    x0, y0 = np.floor(np.min(pts, 0)).astype(int) - 1; x1, y1 = np.ceil(np.max(pts, 0)).astype(int) + 1; m = Image.new('L', ((x1 - x0) * s, (y1 - y0) * s), 0)
    ImageDraw.Draw(m).polygon([((x - x0) * s, (y - y0) * s) for x, y in pts], fill=255); m = m.resize((x1 - x0, y1 - y0), Image.LANCZOS); im.paste(Image.new('RGB', m.size, fill), (int(x0), int(y0)), m)
def star(im, cx, cy, r, fill, edge=None, e=0):
    p = lambda q: [(cx + (q if i % 2 == 0 else q * .42) * math.sin(i * math.pi / 5), cy - (q if i % 2 == 0 else q * .42) * math.cos(i * math.pi / 5)) for i in range(10)]
    if edge: poly(im, p(r + e * 2.6), edge)
    poly(im, p(r), fill)

