#!/usr/bin/env python3
"""Shared textures. uv run --with numpy --with pillow python blender/lib/f1base/textures.py [tyres] [tiles] [wheel] [gloves]
Tyre walls go to public/textures/tyres/<compound>.webp: 4096x512, u = once round the wheel, v = bead (bottom) .. shoulder (top)."""
import math, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); TEX = os.path.join(HERE, 'tex'); ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..')); os.makedirs(TEX, exist_ok=True)
FD = '/System/Library/Fonts/Supplemental/'; font = lambda n, s: ImageFont.truetype(FD + n, s)
sav = lambda a, p, **k: Image.fromarray((np.clip(a, 0, 1)*255+.5).astype('u1')).save(p, **({'quality': 90} | k))


def normal(h, k):
    gx = (np.roll(h, -1, 1)-np.roll(h, 1, 1))*k; gy = (np.roll(h, -1, 0)-np.roll(h, 1, 0))*k; n = np.stack([-gx, gy, np.ones_like(h)], -1); return n/np.linalg.norm(n, axis=-1, keepdims=True)*.5+.5


def noise(n, m, cells, seed):
    r = np.random.default_rng(seed); g = r.random((cells, cells)); g = np.pad(g, (0, 1), 'wrap'); y = np.arange(n)/n*cells; x = np.arange(m)/m*cells; i, j = y.astype(int), x.astype(int); f, e = (y-i)[:, None], (x-j)[None]; f, e = f*f*(3-2*f), e*e*(3-2*e)
    return (g[np.ix_(i, j)]*(1-e)+g[np.ix_(i, j+1)]*e)*(1-f)+(g[np.ix_(i+1, j)]*(1-e)+g[np.ix_(i+1, j+1)]*e)*f


def tiles():
    # 2x2 twill, 16 tows of 2 mm per 32 mm repeat
    n, t = 512, 16; w = n//t; y, x = np.mgrid[0:n, 0:n]; i, j = x//w, y//w; warp = ((i + j) % 4) < 2; u, v = (x % w + .5)/w*2-1, (y % w + .5)/w*2-1; a, l = np.where(warp, u, v), np.where(warp, v, u); s = np.where(warp, (i+j) % 4, (i+j) % 4 - 2); L = (np.where(warp, -1, 1)*0 + (l + np.where(s == 0, -1, 1)))/2
    fib = np.sin(np.where(warp, x, y)*2*np.pi/4)*.5+.5; h = np.sqrt(np.clip(1-a*a*.92, 0, 1))*.8 + np.sqrt(np.clip(1-L*L*.9, 0, 1))*.4 + fib*.05; c = np.where(warp, .150, .098)*(.80+.26*np.sqrt(np.clip(1-a*a, 0, 1)))*(.95+.10*fib); sav(np.stack([c, c*1.005, c*1.02], -1), f'{TEX}/carbon_col.webp'); sav(normal(h, 2.6), f'{TEX}/carbon_nrm.webp', quality=92)
    # fabric: fine knit
    n = 256; y, x = np.mgrid[0:n, 0:n]; h = np.sin((x+y)*2*np.pi/16)*.5 + np.sin((x-y)*2*np.pi/16)*.5 + noise(n, n, 64, 3)*.4; sav(normal(h, .7), f'{TEX}/fabric_nrm.webp'); c = .86 + .07*h/1.4; sav(np.repeat(c[..., None], 3, -1), f'{TEX}/fabric_col.webp')
    # slick tread: matt rubber, grain bands, fine pick-up
    n = 1024; b = .055 + .016*noise(n, n, 6, 5) + .012*noise(n, n, 48, 6) + .010*noise(n, n, 256, 7); r = np.random.default_rng(8); sp = Image.new('L', (n, n), 0); d = ImageDraw.Draw(sp)
    for _ in range(900): X, Y, s = r.integers(0, n), r.integers(0, n), r.random()*2.4+.6; d.ellipse([X-s, Y-s*2, X+s, Y+s*2], fill=int(r.integers(40, 130)))
    sp = np.asarray(sp.filter(ImageFilter.GaussianBlur(.8)), 'f4')/255; c = b + sp*.05; sav(np.stack([c*1.02, c, c*.985], -1), f'{TEX}/tread_col.webp'); sav(normal(noise(n, n, 256, 7)+noise(n, n, 90, 9)*.8+sp*2, .8), f'{TEX}/tread_nrm.webp')


# ---------------------------------------------------------------- tyre walls
COL = {'soft': '#e4262c', 'medium': '#f7c600', 'hard': '#eef0f2', 'intermediate': '#1fa64a', 'wet': '#1f63d6'}
W, H, SS = 4096, 512, 2


def pirelli(d, x, y, h, col, k=1.):
    """Stretched-P word mark drawn from simple shapes; x, y = left, baseline; returns the width."""
    f = font('Arial Bold.ttf', int(h*.80)); s = h*.80; L = d.textlength; xs = x + h*.50; top = y-h; bar = h*.17
    d.rectangle([x, top, x+h*.19, y+h*.02], fill=col); w = sum(L(c, f) for c in 'IRELLI')*1.0 + 5*h*.045; d.rounded_rectangle([x, top, xs+w, top+bar], radius=bar*.35, fill=col); d.pieslice([x+h*.02, top, x+h*.62, top+h*.62], -90, 90, fill=col); d.pieslice([x+h*.14, top+bar, x+h*.45, top+h*.62-bar], -90, 90, fill=(0, 0, 0, 0)); d.rectangle([x+h*.19, top+bar, x+h*.30, top+h*.62-bar], fill=(0, 0, 0, 0)); d.rectangle([x+h*.1, top+h*.62-bar, x+h*.32, top+h*.62], fill=col); X = xs + h*.17
    for c in 'IRELLI': f2 = font('Arial Bold.ttf', int(h*.92)); d.text((X, y), c, font=f2, fill=col, anchor='ls'); X += L(c, f2)*.98 + h*.03
    return X - x


def wall(name, col):
    w, h = W*SS, H*SS; r = np.random.default_rng(4); v = np.linspace(1, 0, h)[:, None]; base = .046 + .008*noise(h, w, 12, 3) + .006*(noise(h, w, 400, 5)-.5); base = base + .010*np.exp(-((v-.93)/.03)**2)
    for p, a, s in ((.10, .020, .004), (.13, -.012, .004), (.205, .012, .003), (.845, .016, .003), (.90, -.012, .004), (.95, .014, .004)): base = base + a*np.exp(-((v-p)/s)**2)
    x = np.arange(w)/w; base = base + .012*(((x*220) % 1) < .10)[None]*np.exp(-((v-.965)/.012)**2)                                      # wear pins at the shoulder
    im = Image.fromarray((np.clip(np.repeat(base[..., None], 3, -1), 0, 1)*255).astype('u1')).convert('RGBA'); art = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(art); Y = lambda q: h*(1-q); deg = lambda a: (a % 360)/360*w   # angle clockwise from 12 o'clock seen from outside
    def put(txtfn, ang, bw, bh, q): t = Image.new('RGBA', (int(bw), int(bh)), (0, 0, 0, 0)); used = txtfn(ImageDraw.Draw(t)); t = t.crop(t.getbbox()); X = int(deg(ang)-t.width/2); y0 = int(Y(q)-t.height/2); [art.alpha_composite(t, (X+o, y0)) if X+o >= 0 and X+o+t.width <= w else art.paste(t, (X+o, y0), t) for o in (-w, 0, w) if -t.width < X+o < w]; return t.width/w*360
    lh = h*.40; a1 = put(lambda g: pirelli(g, 4, int(lh*1.15), lh, col), 0, w*.4, lh*1.5, .545); wet = name in ('intermediate', 'wet'); label = 'CINTURATO' if wet else 'P ZERO'
    a2 = put(lambda g: g.text((10, lh*1.25), label, font=font('Arial Black.ttf', int(lh*(1.0 if not wet else .86))), fill=col, anchor='ls'), 180, w*.5, lh*1.7, .545)
    tm = font('Arial Bold.ttf', int(lh*.22))
    if not wet: d.text((deg(180+a2/2)+8, Y(.70)), '\u2122', font=tm, fill=col, anchor='lm')
    for c, s in ((0, 1), (180, -1)): pass
    # arcs between the marks: solid block, dashes under a thin line that opens into a chequered band
    for sgn in (1, -1):
        a0 = 180 - sgn*(a2/2 + 8); a9 = 0 + sgn*(a1/2 + 5) if sgn > 0 else 360 - (a1/2 + 5); span = (a9 - a0); d.rectangle([min(deg(a0), deg(a0+span*.035)), Y(.70), max(deg(a0), deg(a0+span*.035)), Y(.40)], fill=col); n = 58
        for i in range(n):
            t = .06 + .92*i/n; q = t + .92/n*.56; xa, xb = sorted((deg(a0+span*t), deg(a0+span*q))); k = max(0, (t-.45)/.55); hh = .052
            for row in range(3):
                if row == 0 or (k > .15*row and (i+row) % 2 == 0) or (k > .5 and (i+row) % 2 == 0): off = .40 + row*hh*1.25; xo = 0 if row == 0 else 0; d.rectangle([xa+xo, Y(off+hh), xb+xo, Y(off)], fill=col)
        m = 160; up = [(deg(a0+span*(.05+.94*i/m)), Y(.66 + .035*math.sin(i/m*math.pi))) for i in range(m+1)]; lo = [(deg(a0+span*(.05+.94*i/m)), Y(.66 + .035*math.sin(i/m*math.pi) - .010 - .030*(1-i/m))) for i in range(m+1)]; d.polygon(up + lo[::-1], fill=col)
        for lo_, sz in ((.80, 13), (.27, 15)):                                    # small moulded lettering
            tx = '305/720-18   P ZERO F1   FOR RACING ONLY   NOT FOR HIGHWAY USE' if lo_ < .5 else 'PIRELLI  MADE IN TURKEY  2026'; t = Image.new('RGBA', (w//3, 60), (0, 0, 0, 0)); ImageDraw.Draw(t).text((4, 44), tx, font=font('Arial Narrow.ttf', sz*SS), fill=(70, 70, 72, 255), anchor='ls'); t = t.crop(t.getbbox()); art.alpha_composite(t, (int(min(max(0, deg(a0+span*.5)-t.width/2), w-t.width)), int(Y(lo_))))
    g = art.filter(ImageFilter.GaussianBlur(.6)); im.alpha_composite(g); o = f'{ROOT}/public/textures/tyres'; os.makedirs(o, exist_ok=True); im.convert('RGB').resize((W, H), Image.LANCZOS).save(f'{o}/{name}.webp', quality=88, method=5); print(name, os.path.getsize(f'{o}/{name}.webp')//1000, 'KB')


def wheel(L=None, out=TEX):
    """Steering wheel face, button caps, default display and shift light row. L: a layout dict, see layout.py."""
    sys.path.insert(0, HERE); import layout as LY; g = lambda n: (L or {}).get(n, getattr(LY, n)); f = g('FACE'); k = 7*2; w, h = int(f[0]*k), int(f[1]*k); im = Image.new('RGB', (w, h), '#0d0e10'); X = lambda p: (p/f[0]+.5)*w; Y = lambda q: (.5-q/f[1])*h; tile = os.path.join(TEX, 'carbon_col.webp')
    if os.path.exists(tile): t = Image.open(tile).convert('RGB').point(lambda v: int(v*.62)).resize((int(24*k),)*2, Image.LANCZOS); [im.paste(t, (i, j)) for i in range(0, w, t.width) for j in range(0, h, t.height)]
    d = ImageDraw.Draw(im); F = lambda mm, n='Arial Bold.ttf': font(n, int(mm*k*.95))
    for p, q, R1, R0, cs in g('ROTARIES'):
        n = len(cs); b = lambda r: [X(p)-r*k, Y(q)-r*k, X(p)+r*k, Y(q)+r*k]; d.ellipse(b(R1+.8), fill='#c9ccd1')
        for i, c in enumerate(cs): d.pieslice(b(R1), -90+i*360/n+1.5, -90+(i+1)*360/n-1.5, fill=c)
        d.ellipse(b(R0+2.6), fill='#0b0c0d')
        for i in range(12): a = math.radians(i*30+15); r = (R1+R0+2.6)/2; d.text((X(p)+math.sin(a)*r*k, Y(q)-math.cos(a)*r*k), str(i+1), font=F(3.1), fill='#fff' if cs[int(i*n/12) % n] not in ('#e9ecef', '#f5c518') else '#111', anchor='mm')
    for p, q, t, s in g('LABELS'): d.text((X(p), Y(q)), t, font=F(s), fill='#d9dce1', anchor='mm')
    for p, q, r, c, t in g('BUTTONS'): d.ellipse([X(p)-(r+3)*k, Y(q)-(r+3)*k, X(p)+(r+3)*k, Y(q)+(r+3)*k], outline='#3a3d42', width=k//3)
    im.resize((w//2, h//2), Image.LANCZOS).save(f'{out}/wheel_face.webp', quality=92); c = 128*2; im = Image.new('RGB', (c*8, c*4), '#101113'); d = ImageDraw.Draw(im)
    for i, (_, _, _, col, t) in enumerate(g('BUTTONS')):
        x, y = i % 8*c, i//8*c; d.rectangle([x, y, x+c, y+c], fill=col); fs = {0: 10, 1: 150, 2: 96, 3: 82}.get(len(t), 62); d.text((x+c/2, y+c/2), t, font=font('Arial Bold.ttf', fs), fill='#111' if col in ('#e9ecef', '#f5c518') else '#fff', anchor='mm')
    for j in range(len(g('ROTARIES'))): i = 24+j; x, y = i % 8*c, i//8*c; d.rectangle([x, y, x+c, y+c], fill='#15171a'); d.rounded_rectangle([x+c*.45, y+c*.08, x+c*.55, y+c*.55], 8, fill='#f4f5f7')
    im.resize((1024, 512), Image.LANCZOS).save(f'{out}/buttons.webp', quality=92); _, _, a, b = g('DISPLAY'); s = 2; W_, H_ = 768*s, int(768*b/a)*s; im = Image.new('RGB', (W_, H_), '#020305'); d = ImageDraw.Draw(im); T = lambda x, y, t, z, c='#dfe9f5', a='mm', n='Arial Bold.ttf': d.text((x*W_, y*H_), t, font=font(n, int(z*H_)), fill=c, anchor=a)
    T(.5, .25, '8', .34); T(.20, .17, '321', .13, '#5fd4e6'); T(.80, .17, '+0.19', .13, '#5fe07a'); T(.18, .44, '+12', .09); T(.18, .64, '+02', .09); T(.74, .44, '+09', .09); T(.74, .66, '+04', .09); T(.90, .40, 'LAP', .05, '#9fb0c2'); T(.90, .60, 'SOC', .05, '#9fb0c2'); d.rectangle([.04*W_, .10*H_, .085*W_, .24*H_], fill='#2a6df4'); d.rectangle([.86*W_, .64*H_, .96*W_, .78*H_], fill='#3ddc50')
    for i in range(4): d.rounded_rectangle([(.04+i*.235)*W_, .84*H_, (.255+i*.235)*W_, .97*H_], 10*s, outline='#33414f', width=2*s); T(.1475+i*.235, .905, ('FL 92', 'FR 94', 'RL 98', 'RR 97')[i], .065, '#8ff0a8')
    im.resize((W_//2, H_//2), Image.LANCZOS).save(f'{out}/display.webp', quality=92); im = Image.new('RGB', (1024, 64), '#000'); d = ImageDraw.Draw(im)
    for i in range(14): x = (i+.5)/14*1024; c = '#ff2a1c' if i < 7 else '#3a5bff'; d.ellipse([x-20, 12, x+20, 52], fill=c); d.ellipse([x-9, 23, x+9, 41], fill='#fff')
    im.save(f'{out}/shift.webp', quality=92)


def gloves():
    """White lettering for the gloves, one row per name in layout.GLOVE_LABELS."""
    sys.path.insert(0, HERE); import layout as LY; n = LY.GLOVE_LABELS; w, h = 1152, 384; im = Image.new('RGB', (w, h*len(n)), '#101012'); d = ImageDraw.Draw(im)
    for i, t in enumerate(n):
        z = 300
        while d.textlength(t, font=font('Arial Bold.ttf', z)) > w*.92: z -= 6
        d.text((w/2, h*(i+.5)), t, font=font('Arial Bold.ttf', z), fill='#eef0f3', anchor='mm')
    im.resize((w//3, h*len(n)//3), Image.LANCZOS).save(f'{TEX}/gloves.webp', quality=92)


if __name__ == '__main__':
    a = sys.argv[1:] or ['tyres', 'tiles', 'wheel', 'gloves']
    if 'tiles' in a: tiles()
    if 'tyres' in a: [wall(k, c) for k, c in COL.items()]
    if 'wheel' in a: wheel()
    if 'gloves' in a: gloves()
