"""Drawing helpers for the sponsor boards (text, vector logos, stars). Same drawing style as the pit building's atlas.py, so boards on both sides match."""
import math, os, re
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
from fontTools.svgLib.path import parse_path
from fontTools.pens.recordingPen import DecomposingRecordingPen
HERE = os.path.dirname(os.path.abspath(__file__)); SUP = '/System/Library/Fonts/Supplemental/'; SYS = '/System/Library/Fonts/'
FN = dict(black=(SUP+'Arial Black.ttf', 0), bold=(SUP+'Arial Bold.ttf', 0), boldit=(SUP+'Arial Bold Italic.ttf', 0), reg=(SUP+'Arial.ttf', 0), din=(SUP+'DIN Condensed Bold.ttf', 0), rock=(SUP+'Rockwell.ttc', 2), clar=(SUP+'SuperClarendon.ttc', 7), round=(SUP+'Arial Rounded Bold.ttf', 0),
          ave=(SYS+'Avenir Next.ttc', 2), aveh=(SYS+'Avenir Next.ttc', 8), helv=(SYS+'HelveticaNeue.ttc', 1), cond=(SYS+'HelveticaNeue.ttc', 9), futura=(SUP+'Futura.ttc', 0), narrow=(SUP+'Arial Narrow Bold.ttf', 0), script=(SUP+'SnellRoundhand.ttc', 2), copper=(SUP+'Copperplate.ttc', 2),
          tahoma=(SUP+'Tahoma Bold.ttf', 0), trebuc=(SUP+'Trebuchet MS Bold.ttf', 0), georgia=(SUP+'Georgia Bold.ttf', 0), brush=(SUP+'Brush Script.ttf', 0), gill=(SUP+'GillSans.ttc', 1), impact=(SUP+'Impact.ttf', 0), zap=(SUP+'Zapfino.ttf', 0))
def font(n, s): return ImageFont.truetype(FN[n][0], int(s), index=FN[n][1])
def flat(c, w, h): return Image.new('RGB', (int(w), int(h)), c)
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

