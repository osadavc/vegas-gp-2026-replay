"""Draws the wheel face, the button caps and the glove patch: uv run --with numpy --with pillow python blender/cars/mclaren/tex/_make.py"""
import os, sys
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, '..'), os.path.join(HERE, '..', '..', '..', 'lib', 'f1base')]
import layout as LY, textures, wheel_layout as W
textures.wheel(W.LAYOUT, HERE)
for f in ('display.webp', 'shift.webp'): os.remove(f'{HERE}/{f}')                                    # the library's own are used
k = 7; im = Image.open(f'{HERE}/wheel_face.webp').convert('RGB'); w, h = im.size; v0, v1 = W.TOP['v']; S = 4; bw, bh = w*S, round((v1-v0)*h)*S; b = Image.new('RGB', (bw, bh), '#15171a'); d = ImageDraw.Draw(b)
X = lambda p: (p/300+.5)*bw; Y = lambda t: (1-t/44)*bh; r = 13.2*bw/300                                # t: mm from the driver's edge towards the front
ly = Image.new('RGBA', b.size, (0, 0, 0, 0)); e = ImageDraw.Draw(ly); a = (X(-9.2)-r, X(9.2)-r); e.ellipse([a[0], Y(20)-r, a[0]+2*r, Y(20)+r], fill='#e0322a'); e.ellipse([a[1], Y(20)-r, a[1]+2*r, Y(20)+r], fill='#f4a11d')
m1, m2 = Image.new('L', b.size, 0), Image.new('L', b.size, 0); ImageDraw.Draw(m1).ellipse([a[0], Y(20)-r, a[0]+2*r, Y(20)+r], fill=255); ImageDraw.Draw(m2).ellipse([a[1], Y(20)-r, a[1]+2*r, Y(20)+r], fill=255)
from PIL import ImageChops
b.paste(ly, (0, 0), ly); b.paste('#ee6a22', (0, 0), ImageChops.multiply(m1, m2)); f = ImageFont.truetype('/System/Library/Fonts/HelveticaNeue.ttc', round(11*bw/300), index=1)
for p in (-62, 62): d.text((X(p), Y(20)), 'priceless', font=f, fill='#e9ebee', anchor='mm')
y0 = round((1-v1)*h); im.paste('#15171a', (0, max(0, y0-10), w, y0+bh//S+10)); im.paste(b.resize((w, bh//S), Image.LANCZOS), (0, y0)); im.save(f'{HERE}/wheel_face.webp', quality=92)
# back of the glove: a large star drawn as an orange outline on black (T-camera frame at 273.1 s), in the row that the library calls 'alpinestars'
n = LY.GLOVE_LABELS; w, h = 1152, 384; im = Image.new('RGB', (w, h*len(n)), '#101012'); y = n.index('alpinestars')*h; d = ImageDraw.Draw(im); d.rectangle([0, y, w, y+h], fill='#0c0c0e')
star = [(.10, .60), (.38, .50), (.50, .10), (.60, .42), (.90, .34), (.66, .60), (.76, .92), (.50, .72), (.24, .90), (.36, .66)]; P = [(w*x, y+h*q) for x, q in star]; d.line(P+P[:2], fill='#ff7a20', width=20, joint='curve')
c = [sum(q)/len(P) for q in zip(*P)]; Q = [(c[0]+(x-c[0])*.62, c[1]+(q-c[1])*.62) for x, q in P]; d.line(Q+Q[:2], fill='#ff7a20', width=9, joint='curve')
im.resize((w//3, h*len(n)//3), Image.LANCZOS).save(f'{HERE}/gloves.webp', quality=92)
