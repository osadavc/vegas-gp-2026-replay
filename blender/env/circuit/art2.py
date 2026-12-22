"""Signs on the fence and prints for the TV side of the beams: build/art2.png + art2.json (own drawings after the TSN frames 90, 405, 409, 505, 640, 850). Run: ./run.sh art2.py"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from art import *
GR, RD = (22, 138, 74), (206, 26, 36)
def arrow(im, x, y, s, c, flip=1): poly(im, [(x-s*flip, y), (x-s*.25*flip, y-s*.62), (x-s*.25*flip, y-s*.24), (x+s*flip, y-s*.24), (x+s*flip, y+s*.24), (x-s*.25*flip, y+s*.24), (x-s*.25*flip, y+s*.62)], c)
def man(im, x, y, s, c):   # running man of an exit sign
    d = ImageDraw.Draw(im); w = max(3, int(s*.17)); ell(im, x+s*.16, y-s*.80, s*.15, s*.15, c); J = lambda *p: d.line([(x+a*s, y+b*s) for a, b in p], fill=c, width=w, joint='curve'); J((.08, -.58), (-.06, -.05)); J((-.06, -.05), (.28, .22), (.16, .66)); J((-.06, -.05), (-.24, .36), (-.62, .44)); J((.05, -.50), (.36, -.28), (.58, -.40)); J((.05, -.50), (-.34, -.42), (-.44, -.12))
def ext(im, x, y, s, c):   # fire extinguisher
    d = ImageDraw.Draw(im); d.rounded_rectangle([x-s*.20, y-s*.35, x+s*.20, y+s*.62], radius=int(s*.09), fill=c); d.rectangle([x-s*.08, y-s*.55, x+s*.08, y-s*.35], fill=c); d.line([(x-s*.28, y-s*.60), (x+s*.24, y-s*.60)], fill=c, width=max(3, int(s*.11))); d.line([(x+s*.10, y-s*.50), (x+s*.36, y-s*.30), (x+s*.34, y+s*.14)], fill=c, width=max(3, int(s*.07)), joint='curve')
def exit_(w, h):
    im = flat((236, 238, 236), w, h); man(im, w*.52, h*.150, w*.36, GR); fit(im, 'EXIT', 'black', (w*.16, w*.84, h*.315, h*.075), GR); arrow(im, w*.5, h*.425, w*.26, GR); ext(im, w*.48, h*.625, w*.36, RD); fit(im, 'FIRE', 'black', (w*.16, w*.84, h*.80, h*.075), RD); arrow(im, w*.5, h*.915, w*.26, RD); return im
def fire(w, h): im = flat((236, 238, 236), w, h); bar(im, 0, w, RD, h*.52); ext(im, w*.5, h*.25, w*.42, RD); fit(im, 'FIRE', 'black', (w*.14, w*.86, h*.68, h*.13)); fit(im, 'POINT', 'black', (w*.12, w*.88, h*.86, h*.11)); return im
def num(n, bg, fg):
    def f(w, h):
        im = flat(bg, w, h); k = len(n)
        for i, c in enumerate(n): x0, x1 = {'I': (.36, .64), '1': (.28, .70)}.get(c, (.16, .84)); fit(im, c, 'black', (w*x0, w*x1, h*(i+.5)/k if k == 3 else h*(i+1)/3, h*.25), fg)
        return im
    return f
def small(w, h): im = flat((226, 228, 226), w, h); d = ImageDraw.Draw(im); d.rectangle([4, 4, w-5, h-5], outline=(120, 122, 122), width=2); ell(im, w*.5, h*.34, w*.22, w*.22, RD, 7); d.line([(w*.35, h*.44), (w*.65, h*.24)], fill=RD, width=6); [d.rectangle([w*.2, h*y, w*.8, h*y+4], fill=(90, 92, 94)) for y in (.66, .75, .84)]; return im
def upright(t, bg, fg, f, m=.10, k=.40, sh=0.):
    def g(w, h): im = flat(bg, h, w); fit(im, t, f, (h*m, h*(1-m), w*.5, w*k), fg, sh); return im.rotate(90, expand=True)
    return g
def rocketv(w, h): im = flat((176, 24, 44), h, w); fit(im, 'Rocket Mortgage', 'ave', (h*.20, h*.90, w*.5, w*.40)); ell(im, h*.135, w*.5, w*.15, w*.15, W, max(4, int(w*.05))); return im.rotate(90, expand=True)
def rocketh(w, h): im = flat((170, 26, 44), w, h); fit(im, 'Rocket Mortgage', 'ave', (w*.22, w*.94, h*.5, h*.24)); ell(im, w*.135, h*.5, h*.11, h*.11, W, max(4, int(h*.04))); return im
def openaih(w, h): im = flat((38, 42, 42), w, h); fit(im, 'OpenAI', 'ave', (w*.20, w*.80, h*.52, h*.52), (232, 234, 232)); return im
def hexm(im, cx, cy, r, bg):   # hexagon ring with a small mask-like mark
    hx = lambda k: [(cx+k*r*math.cos(t), cy+k*r*math.sin(t)) for t in [math.pi/6+i*math.pi/3 for i in range(6)]]; poly(im, hx(1), W); poly(im, hx(.82), bg); poly(im, [(cx-r*.42, cy-r*.36), (cx+r*.42, cy-r*.36), (cx+r*.52, cy-r*.02), (cx+r*.22, cy+r*.30), (cx, cy+r*.44), (cx-r*.22, cy+r*.30), (cx-r*.52, cy-r*.02)], W); poly(im, [(cx-r*.20, cy-r*.16), (cx+r*.20, cy-r*.16), (cx+r*.12, cy+r*.12), (cx-r*.12, cy+r*.12)], bg)
def cryptov(w, h): c = (28, 40, 98); im = flat(c, w, h); hexm(im, w*.5, h*.27, w*.24, c); return im
def cryptob(w, h): c = (34, 44, 104); im = flat(c, w, h); hexm(im, w*.17, h*.5, h*.40, c); fit(im, 'crypto.com', 'tahoma', (w*.27, w*.92, h*.50, h*.56)); return im
def tmobv(w, h): im = flat(MAG, w, h); bar(im, w*.12, w*.88, W, h*.05, h*.05+w*.76); tlogo(im, w*.28, w*.72, h*.05+w*.38, w*.46, MAG); t = flat(MAG, int(h*.52), w); fit(t, 'Mobile', 'clar', (4, h*.50, w*.5, w*.52)); im.paste(t.rotate(90, expand=True), (0, int(h*.42))); return im
def lvv(w, h): c, g = (30, 32, 84), (204, 168, 96); im = flat(c, w, h); bar(im, 0, w, (24, 26, 72), 0, h*.04); fit(im, 'L', 'georgia', (w*.24, w*.60, h*.47, h*.12), g, .12); fit(im, 'V', 'georgia', (w*.40, w*.82, h*.43, h*.12), g); return im
def globb(w, h): im = flat((58, 60, 58), w, h); fit(im, 'Globant', 'tahoma', (w*.09, w*.78, h*.54, h*.62)); x = w*.83; poly(im, [(x, h*.24), (x+h*.24, h*.24), (x+h*.56, h*.52), (x+h*.24, h*.80), (x, h*.80), (x+h*.30, h*.52)], (176, 206, 60)); return im
def hitech(w, h):
    im = flat((26, 28, 26), w, h); cx, cy, r = w*.80, h*.92, h*.86; ell(im, cx, cy, r, r, (12, 12, 13)); ell(im, cx, cy, r*.98, r*.98, (60, 62, 60), 6); ell(im, cx, cy, r*.70, r*.70, (150, 152, 150), 10); ell(im, cx, cy, r*.62, r*.62, (40, 42, 42)); d = ImageDraw.Draw(im)
    for i in range(20): a = i*math.pi/10; [d.line([(cx+math.cos(a+o)*r*.10, cy+math.sin(a+o)*r*.10), (cx+math.cos(a+o*.35)*r*.66, cy+math.sin(a+o*.35)*r*.66)], fill=(146, 148, 146), width=6) for o in (-.12, .12)]
    ell(im, cx, cy, r*.12, r*.12, (96, 98, 96)); fit(im, 'HIGH-TECH TIRES', 'bold', (w*.10, w*.62, h*.34, h*.25)); fit(im, 'FOR YOUR CAR', 'bold', (w*.10, w*.55, h*.70, h*.25)); q = r*.84; d.arc([cx-q, cy-q, cx+q, cy+q], 200, 330, fill=(236, 196, 24), width=12); return im
def heib(w, h): return heineken(w, h, (34, 122, 62), (42, 92, 178))
OR, RO, DG = (226, 92, 22), (206, 44, 26), (52, 54, 58); DK = (16, 16, 18)
def openais(w, h): im = flat((38, 42, 42), w, h); fit(im, 'OpenAI', 'ave', (w*.12, w*.88, h*.5, h*.22), (232, 234, 232)); return im
def f1v(w, h): im = flat((24, 25, 28), h, w); svg(im, 'f1', (h*.24, h*.76, w*.5, w*.30), (224, 52, 30)); return im.rotate(90, expand=True)   # black banner with the red mark on its side (stills 467, 640, 769)
def panel(w, h): im = flat((92, 140, 150), w, h); fit(im, 'FIA', 'bold', (w*.34, w*.66, h*.27, h*.20), (226, 232, 232)); bar(im, w*.23, w*.77, (8, 8, 9), int(h*.55), int(h*.86)); return im   # housing of a marshal light panel; the lit window is drawn by the engine
def hexit(w, h):   # back of the distance boards on the start straight: green, EXIT sign, 0.0 on blue (still 47)
    g, b = (34, 122, 62), (42, 92, 178); im = flat(g, w, h); e = flat((236, 238, 236), int(w*.80), int(h*.41)); q = e.width; man(e, q*.52, e.height*.30, q*.36, GR); fit(e, 'EXIT', 'black', (q*.14, q*.86, e.height*.63, e.height*.15), GR); arrow(e, q*.5, e.height*.85, q*.24, GR); im.paste(e, (0, int(h*.12))); poly(im, [(0, h*.56), (w*.78, h*.56), (w*.62, h*.635), (0, h*.635)], b); fit(im, '0.0', 'bold', (w*.18, w*.50, h*.597, h*.032)); return im
I2 = dict(hexit=(200, 600, hexit), sopenai=(450, 346, openais), vf1=(160, 490, f1v), panel=(380, 296, panel),exit=(220, 680, exit_), fire=(200, 440, fire), d100b=(200, 600, num('100', (96, 176, 226), W)), d200=(200, 600, num('200', (232, 233, 230), DK)), d150=(200, 600, num('150', (232, 233, 230), DK)), d50=(200, 600, num('50', (232, 233, 230), DK)), d250=(200, 600, num('250', (232, 233, 230), DK)),
 r150=(200, 600, num('150', RO, W)), r100=(200, 600, num('100', RO, W)), r50=(200, 600, num('50', RO, W)), pit=(200, 600, num('PIT', OR, W)), sm=(200, 420, lambda w, h: (lambda im: (fit(im, 'S', 'black', (w*.2, w*.8, h*.28, h*.34), DG), fit(im, 'M', 'black', (w*.12, w*.88, h*.72, h*.34), DG), im)[2])(flat((226, 228, 226), w, h))), small=(150, 196, small),
 vrocket=(230, 700, rocketv), hrocket=(700, 350, rocketh), hopenai=(620, 150, openaih), vopenai=(200, 560, upright('OpenAI', (44, 48, 48), (232, 234, 232), 'ave', .10, .56)), vcrypto=(300, 680, cryptov), vtmob=(200, 560, tmobv), vlv=(230, 640, lvv), vpirelli=(230, 640, upright('PIRELLI', (240, 212, 20), (206, 24, 30), 'black', .10, .46)), vpzero=(230, 640, upright('P ZERO', (22, 23, 22), (236, 208, 30), 'boldit', .12, .42, .18)),
 cryptob=(2000, 262, cryptob), globb=(1800, 236, globb), heib=(2000, 258, heib), hitech=(2000, 372, hitech))
def make2():
    S, H = 4096, 2048; it = sorted(I2.items(), key=lambda q: -q[1][1]); A = Image.new('RGB', (S, H)); R = {}; pad = 8; x = y = sh = 0
    for n, (w, h, f) in it:
        if x+w+2*pad > S: x = 0; y += sh; sh = 0
        im = f(w, h).convert('RGB'); A.paste(im.resize((w+2*pad, h+2*pad)), (x, y)); A.paste(im, (x+pad, y+pad)); R[n] = [x+pad, y+pad, w, h]; x += w+2*pad; sh = max(sh, h+2*pad)
    assert y+sh <= H, y+sh; A.save(HERE+'/build/art2.png'); json.dump(dict(size=[S, H], r=R), open(HERE+'/build/art2.json', 'w')); print('art2', y+sh, 'of', H)
if __name__ == '__main__': make2()
