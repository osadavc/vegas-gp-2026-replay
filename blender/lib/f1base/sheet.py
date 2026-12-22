"""Contact sheet: uv run --with pillow python blender/lib/f1base/sheet.py out.jpg [--cols 2] [--width 2000] img1 img2 ..."""
import sys, os
from PIL import Image, ImageDraw
def main():
    a = sys.argv[1:]; cols, W = 2, 2000
    for k in ('--cols', '--width'):
        if k in a: i = a.index(k); v = int(a[i+1]); del a[i:i+2]; cols, W = (v, W) if k == '--cols' else (cols, v)
    out, fs = a[0], a[1:]; cw = W//cols; ims = [Image.open(f).convert('RGB') for f in fs]; ims = [i.resize((cw, round(i.height*cw/i.width)), Image.LANCZOS) for i in ims]; rows = [ims[i:i+cols] for i in range(0, len(ims), cols)]
    S = Image.new('RGB', (W, sum(max(i.height for i in r) for r in rows)), (30, 30, 34)); y = 0; k = 0; d = ImageDraw.Draw(S)
    for r in rows:
        for j, i in enumerate(r): S.paste(i, (j*cw, y)); d.text((j*cw+8, y+6), os.path.splitext(os.path.basename(fs[k]))[0], fill=(255, 210, 60)); k += 1
        y += max(i.height for i in r)
    S.save(out, quality=90)
if __name__ == '__main__': main()
