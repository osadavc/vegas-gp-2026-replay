"""Photo and matching render, side by side plus an edge overlay.   uv run --with pillow python compare.py out.jpg <photo> x0,y0,x1,y1 <render> [gamma] [--stack]"""
import sys
from PIL import Image, ImageFilter
out, ph, cr, re = sys.argv[1:5]; g = float(sys.argv[5]) if len(sys.argv) > 5 and not sys.argv[5].startswith('--') else 1.
b = Image.open(re).convert('RGB'); x0, y0, x1, y1 = [float(v) for v in cr.split(',')]; a = Image.open(ph).convert('RGB').crop((int(x0), int(y0), int(x1), int(y1))).resize(b.size, Image.LANCZOS).point(lambda v: int((v/255)**g*255))
e = b.convert('L').filter(ImageFilter.GaussianBlur(1)).filter(ImageFilter.FIND_EDGES).point(lambda v: 255 if v > 22 else 0); o = a.copy(); o.paste(Image.new('RGB', a.size, (60, 255, 90)), (0, 0), e)
P = [a, b] if '--pair' in sys.argv else [a, b, o]; v = '--stack' in sys.argv; S = Image.new('RGB', (b.width, b.height*len(P)+8*(len(P)-1)) if v else (b.width*len(P)+8*(len(P)-1), b.height))
for i, q in enumerate(P): S.paste(q, (0, i*(b.height+8)) if v else (i*(b.width+8), 0))
S.save(out, quality=90); print(S.size)
