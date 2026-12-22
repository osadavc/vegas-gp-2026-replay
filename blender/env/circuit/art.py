"""Single panels that hang over or beside the track: build/art.png + art.json (own drawings). Run: ./run.sh art.py"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from boards import *
from PIL import ImageFilter
import math
def fia(w, h):
    im = flat((10, 16, 34), w, h); c = (190, 198, 214)
    for x in (.40, .60): ell(im, w*x, h*.5, h*.36, h*.36, c, max(3, h//60))
    for x in (.40, .60): ell(im, w*x, h*.5, h*.32, h*.32, (64, 76, 104), max(2, h//110))
    fit(im, 'FIA', 'black', (w*.26, w*.74, h*.5, h*.30), c); return im
def dist(n):
    def f(w, h):
        im = flat((236, 236, 232), w, h); k = len(n)
        for i, c in enumerate(n): fit(im, c, 'black', (w*.14, w*.86, h*(i+.5)/3+(3-k)*h/6, h*.27), (14, 14, 16))
        return im
    return f
def lvs(w, h): im = flat((10, 9, 9), w, h); fit(im, 'LOUIS VUITTON', 'futura', (w*.10, w*.90, h*.5, h*.52), (236, 214, 190)); return im
def neon(w, h):
    im = flat((3, 3, 8), w, h); P_ = [(.04, .62), (.04, .10), (.52, .10), (.58, .03), (.98, .03)]; Q = [(.04, .62), (.20, .93), (.33, .76)]; L_ = Image.new('L', im.size, 0); d = ImageDraw.Draw(L_); [d.line([(x*w, y*h+4) for x, y in q], fill=255, width=max(5, h//45), joint='curve') for q in (P_, Q)]
    g = np.asarray(L_.filter(ImageFilter.GaussianBlur(h/22))).astype(float)/255*2.2; k = np.asarray(L_).astype(float)/255; a = np.asarray(im).astype(float)+g[..., None]*np.array([22, 16, 235])+k[..., None]*np.array([150, 165, 255]); im = Image.fromarray(a.clip(0, 255).astype(np.uint8)); w_ = (238, 236, 228)
    poly(im, [(w*.10, h*.24), (w*.33, h*.24), (w*.33, h*.55), (w*.215, h*.78), (w*.10, h*.55)], w_); fit(im, 'TAG', 'black', (w*.12, w*.31, h*.36, h*.15), (20, 110, 70)); fit(im, 'HEUER', 'black', (w*.12, w*.31, h*.53, h*.12), (190, 20, 30))
    r = h*.21; ell(im, w*.48, h*.44, r, r, w_); ell(im, w*.48, h*.44, r*.9, r*.9, (30, 30, 34), 3); [poly(im, [(w*.48+math.cos(a)*r*.72, h*.44+math.sin(a)*r*.72), (w*.48+math.cos(a+.09)*r*.86, h*.44+math.sin(a+.09)*r*.86), (w*.48+math.cos(a-.09)*r*.86, h*.44+math.sin(a-.09)*r*.86)], (30, 30, 34)) for a in np.arange(12)*math.pi/6]
    d = ImageDraw.Draw(im); d.line([(w*.48-r*.4, h*.44-r*.25), (w*.48, h*.44), (w*.48+r*.5, h*.44-r*.4)], fill=(30, 30, 34), width=5); ell(im, w*.42, h*.80, h*.12, h*.12, w_)
    d.rectangle([w*.70, h*.13, w*.90, h*.30], fill=(232, 24, 40)); d.rectangle([w*.70, h*.30, w*.90, h*.97], fill=w_); [fit(im, t, 'black', (w*.72, w*.88, h*y, h*.12), (24, 24, 28)) for t, y in (('LAS', .42), ('VEGAS', .58), ('GP', .76))]; return im
def hled(w, h): return heineken(w, h, (16, 108, 50), (16, 64, 142))   # purer green and blue on the LED beams than on the printed boards
def qbox(w, h): im = flat((150, 8, 100), w, h); fit(im, 'QATAR', 'georgia', (w*.12, w*.88, h*.40, h*.20)); fit(im, 'AIRWAYS', 'georgia', (w*.12, w*.88, h*.64, h*.17)); return im
def three(name, bg, fn): return lambda w, h: (lambda im: ([im.paste(fn(int(w/3), h), (int(i*w/3), 0)) for i in range(3)], im)[1])(flat(bg, w, h))
def marsh(w, h):
    im = flat((186, 218, 224), w, h); bar(im, w/3, 2*w/3, (24, 44, 92)); [fit(im, 'M', 'ave', (w*(k-.035), w*(k+.035), h*.5, h*.46), (24, 60, 128)) for k in (1/6, 5/6)]; fit(im, 'MARSH', 'ave', (w*.39, w*.61, h*.5, h*.48)); return im
def rocketb(w, h): im = flat((196, 12, 40), w, h); fit(im, 'Rocket Mortgage', 'ave', (w*.40, w*.88, h*.42, h*.26)); ell(im, w*.365, h*.42, h*.105, h*.105, W, int(h*.035)); return im
def mgm(w, h): im = flat((4, 4, 6), w, h); fit(im, 'MGM', 'black', (w*.26, w*.74, h*.38, h*.40)); fit(im, 'REWARDS', 'bold', (w*.26, w*.74, h*.74, h*.18)); return im
def tmob(w, h):
    im = flat(MAG, w, h); u = w/2
    for k in (0, 1): tlogo(im, u*(k+.06), u*(k+.20), h*.5, h*.62); fit(im, 'Mobile', 'clar', (u*(k+.24), u*(k+.66), h*.5, h*.48)); bar(im, u*(k+.78), u*(k+.90), W, h*.26, h*.74)
    return im
def santa(w, h): im = flat((236, 60, 14), w, h); t = t_santander(int(h*8.5*1.0*PX/PH), h); im.paste(t.resize((int(w*.52), h)), (int(w*.06), 0)); return im
def pwcb(w, h): im = flat((8, 8, 10), w, h); u = w/6; [fit(im, 'pwc', 'georgia', (u*(k+.26), u*(k+.74), h*.58, h*.34)) for k in range(6)]; return im
def slackb(w, h): im = flat((58, 8, 104), w, h); im.paste(t_salesforce(int(w*.86), h), (int(w*.07), 0)); q = np.asarray(im).copy(); m = (np.abs(q.astype(int)-np.array([104, 18, 164])).sum(2) < 40); q[m] = (58, 8, 104); return Image.fromarray(q)
def qatarb(w, h): im = flat((146, 8, 52), w, h); fit(im, 'QATAR AIRWAYS', 'georgia', (w*.10, w*.62, h*.5, h*.40)); return im
def qatarw(w, h): im = flat((96, 14, 44), w, h); fit(im, 'QATAR AIRWAYS', 'georgia', (w*.12, w*.76, h*.46, h*.26), (206, 176, 184)); return im
def mono(w, h): g = (212, 172, 96); im = flat((22, 26, 66), w, h); fit(im, 'L', 'georgia', (w*.34, w*.56, h*.58, h*.44), g, .12); fit(im, 'V', 'georgia', (w*.42, w*.70, h*.44, h*.44), g); return im
def poster(w, h):
    im = flat((0, 122, 54), w, h); star(im, w*.5, h*.20, w*.15, (222, 34, 44), W, 5); fit(im, 'Heineken', 'black' if 'clar' not in globals() else 'clar', (w*.09, w*.91, h*.43, h*.10)); poly(im, [(w*.22, h*.50), (w*.96, h*.50), (w*.78, h*.72), (w*.04, h*.72)], (0, 92, 186)); fit(im, '0.0', 'round', (w*.34, w*.66, h*.61, h*.12)); d = ImageDraw.Draw(im); d.line([(w*.18, h*.61), (w*.31, h*.61)], fill=W, width=5); d.line([(w*.69, h*.61), (w*.82, h*.61)], fill=W, width=5); return im
def vert(t, bg, fg, f):
    def g(w, h): im = flat(bg, h, w); fit(im, t, f, (h*.08, h*.92, w*.5, w*.52), fg); return im.rotate(90, expand=True)
    return g
def lvb(w, h):
    im = flat((10, 10, 14), w, h); u = w/3; [fit(im, 'LOUIS VUITTON', 'futura', (u*(k+.13), u*(k+.87), h*.52, h*.34)) for k in range(3)]; d = ImageDraw.Draw(im)
    for x in range(4, w-4, 11): [d.rectangle([x, y, x+5, y+4], fill=W) for y in (5, h-10)]
    return im
def vcr(w, h): im = flat((16, 44, 176), w, h); cx, cy, r = w/2, h*.24, w*.34; hx = lambda k: [(cx+k*r*math.cos(t), cy+k*r*math.sin(t)) for t in [math.pi/6+i*math.pi/3 for i in range(6)]]; poly(im, hx(1), W); poly(im, hx(.82), (16, 44, 176)); ell(im, cx, cy-r*.1, r*.5, r*.36, W); q = Image.new('RGB', (int(h*.52), w), (16, 44, 176)); fit(q, 'crypto.com', 'tahoma', (4, h*.50, w*.5, w*.34)); im.paste(q.rotate(90, expand=True), (0, int(h*.43))); return im
def pzbox(w, h): im = flat((12, 12, 14), w, h); fit(im, 'P ZERO', 'boldit', (w*.12, w*.88, h*.5, h*.22), (250, 212, 0)); return im
MORE = dict(lvb=(1340, 104, lvb), vcr=(170, 500, vcr), marshb=(1340, 125, marsh), rocketb=(1340, 241, rocketb), mgmb=(1340, 154, three('mgm', (4, 4, 6), mgm)), tmobb=(1340, 158, tmob), santab=(1340, 169, santa), pwcb=(1340, 143, pwcb), slackb=(1340, 167, slackb), qatarb=(1340, 158, qatarb), qatarw=(1340, 315, qatarw), lvw=(1340, 375, three('lv', (22, 26, 66), mono)), poster=(700, 924, poster), vpir=(170, 500, vert('PIRELLI', (250, 212, 0), (214, 20, 28), 'black')), vpz=(170, 500, vert('P ZERO', (14, 14, 16), (250, 212, 0), 'boldit')), pzbox=(420, 262, pzbox))
ITEMS = dict(hled=(2000, 217, hled), lvs=(1100, 188, lvs), fia=(520, 366, fia), d200=(200, 600, dist('200')), d150=(200, 600, dist('150')), d100=(200, 600, dist('100')), d50=(200, 600, dist('50')), qbox=(300, 260, qbox))
ITEMS.update(MORE); ITEMS = dict(sorted(ITEMS.items(), key=lambda q: -q[1][1]))
def make():
    S, Hh = 4096, 2048; A = Image.new('RGB', (S, Hh), (0, 0, 0)); R = {}; pad = 6; x = y = sh = 0
    for n, (w, h, f) in ITEMS.items():
        if x+w+2*pad > S: x = 0; y += sh; sh = 0
        im = f(w, h).convert('RGB'); A.paste(im.resize((w+2*pad, h+2*pad)), (x, y)); A.paste(im, (x+pad, y+pad)); R[n] = [x+pad, y+pad, w, h]; x += w+2*pad; sh = max(sh, h+2*pad)
    assert y+sh <= Hh, y+sh; A.save(HERE+'/build/art.png'); json.dump(dict(size=[S, Hh], r=R), open(HERE+'/build/art.json', 'w')); print('art', y+sh, 'of', Hh)
if __name__ == '__main__': make()
