"""Sponsor boards of the 2026 race, read from the unrolled walls of the pole lap (data/scripts/geo/strip/7_unwrap_walls.py) and TV stills.
TILES: name -> (length of one repeat in metres, painter). Boards are 1.0 m high. The names are stretched along the wall, as on the real boards.
BOARDS: (side, from s, to s, tile). TOP: second, taller boards above the wall: (side, from s, to s, tile, foot height, top height).
Run: ./run.sh boards.py  ->  build/boards.png, build/boards.json"""
import json, math, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from draw import *
PX, PH = 112, 242   # pixels per metre along the wall, pixels for the full height
W = (245, 245, 245); K = (10, 11, 14)
def fit(im, s, f, box, fill=W, shear=0., track=0, anchor='mm'):
    """Text scaled to fill a box (x0, x1, centre y, cap height), stretched along the wall."""
    x0, x1, cy, h = box; ft = font(f, 400); b = ft.getbbox('H'); size = 400*h/(b[3]-b[1]); d = ImageDraw.Draw(im); w = d.textlength(s, font=font(f, size)); sx = (x1-x0)/w; b = font(f, size).getbbox(s)
    asc, desc = font(f, size*2).getmetrics(); cap = font(f, size*2).getbbox('H'); text(im, s, f, size, (0, 0), fill) if False else None
    L = Image.new('L', (int(w*2+size*2), int((asc+desc)+16)), 0); ImageDraw.Draw(L).text((size, 8), s, font=font(f, size*2), fill=255); q = L.getbbox(); L = L.crop((q[0], 0, q[2], L.height))
    if shear: e = int(abs(shear)*L.height)+4; P = Image.new('L', (L.width+2*e, L.height), 0); P.paste(L, (e, 0)); L = P.transform(P.size, Image.AFFINE, (1, shear, -shear*L.height/2, 0, 1, 0), Image.BICUBIC); q = L.getbbox(); L = L.crop((q[0], 0, q[2], L.height))
    m = L.resize((int(x1-x0), L.height//2), Image.LANCZOS); capmid = (8+(cap[1]+cap[3])/2)/2; im.paste(Image.new('RGB', m.size, fill), (int(x0), int(cy-capmid)), m)
def svg(im, name, box, fill=W):
    x0, x1, cy, h = box; cs, _ = contours(name); P = np.concatenate(cs); lo, hi = P.min(0), P.max(0); w = int(x1-x0); h = int(h); M = Image.new('L', (w*2, h*2), 0); a, b = (w*2-2)/(hi[0]-lo[0]), (h*2-2)/(hi[1]-lo[1])
    for c in cs: m = Image.new('L', M.size, 0); ImageDraw.Draw(m).polygon([((x-lo[0])*a+1, (y-lo[1])*b+1) for x, y in c], fill=255); M = ImageChops.difference(M, m)
    M = M.resize((w, h), Image.LANCZOS); im.paste(Image.new('RGB', (w, h), fill), (int(x0), int(cy-h/2)), M)
def bar(im, x0, x1, c, y0=0, y1=None): ImageDraw.Draw(im).rectangle([x0, y0, x1, im.height if y1 is None else y1], fill=c)
def ell(im, cx, cy, rx, ry, c, wd=0): d = ImageDraw.Draw(im); (d.ellipse([cx-rx, cy-ry, cx+rx, cy+ry], outline=c, width=int(wd)) if wd else d.ellipse([cx-rx, cy-ry, cx+rx, cy+ry], fill=c))
M_ = lambda m: m*PX
def t_heineken(w, h): return heineken(int(w*PH/PX), h).resize((w, h), Image.LANCZOS)   # drawn in true proportions, like the pit wall
def t_f1(w, h, c0=(232, 60, 24), c1=(240, 120, 30)):
    g = np.linspace(0, 1, w)[None, :, None]; im = Image.fromarray(np.broadcast_to(np.array(c0)*(1-g)+np.array(c1)*g, (h, w, 3)).astype(np.uint8)); svg(im, 'f1', (w*.12, w*.48, h*.5, h*.46)); fit(im, 'Las Vegas', 'brush', (w*.52, w*.90, h*.5, h*.42)); return im
def t_f1red(w, h): return t_f1(w, h, (214, 16, 20), (228, 26, 22))
def t_f1orange(w, h): return t_f1(w, h, (244, 118, 16), (248, 140, 24))
def t_orange(w, h): return flat((250, 176, 16), w, h)
def t_white(w, h): im = flat((226, 230, 230), w, h); return im
def t_bare(w, h): return flat((92, 92, 94), w, h)   # right wall out of Turn 14: bare grey, no board (pole lap onboard, second 83)
def t_concrete(w, h): return flat((150, 148, 142), w, h)
def t_allwyn(w, h):   # round a in a mint disc, white round lettering on grey-blue (race stills 164 to 166, pole lap f90 to f104)
    c = (62, 116, 150); im = flat(c, w, h); m = (92, 202, 186); cx, cy, rx, ry = w*.135, h*.5, w*.075, h*.38; ell(im, cx, cy, rx, ry, m); ell(im, cx-rx*.08, cy+ry*.04, rx*.50, ry*.50, c); ell(im, cx-rx*.08, cy+ry*.04, rx*.27, ry*.27, m); bar(im, cx+rx*.26, cx+rx*.46, c, int(cy-ry*.44), int(cy+ry*.52))
    fit(im, 'allwyn', 'round', (w*.245, w*.74, h*.5, h*.50)); return im
def t_marshl(w, h): im = flat((150, 184, 196), w, h); fit(im, 'MARSH', 'bold', (w*.22, w*.78, h*.52, h*.42), (62, 82, 102)); return im   # tall light panel on the inside of Turn 3 (stills 580, 618)
def t_violet(w, h):   # panels that stand in the shade of the lamps: violet with faint grey fields
    im = flat((86, 84, 122), w, h); d = ImageDraw.Draw(im); d.rectangle([w*.54, h*.09, w*.95, h*.91], fill=(120, 118, 128)); return im
def t_bareled(w, h):   # light concrete with a trace of violet and the joint of a block
    im = flat((116, 111, 112), w, h); d = ImageDraw.Draw(im); d.rectangle([0, 0, w*.012, h], fill=(74, 72, 74)); d.rectangle([0, h*.93, w, h], fill=(96, 92, 92)); return im
def t_baregrey(w, h):   # near the corner: pale grey-green fields between dark joints (stills 467, 640)
    im = flat((142, 146, 142), w, h); d = ImageDraw.Draw(im); d.rectangle([0, 0, w*.03, h], fill=(84, 88, 86)); d.rectangle([w*.5, 0, w*.52, h], fill=(110, 114, 111)); return im
def t_marsh(w, h):
    im = flat((150, 184, 196), w, h); bar(im, w*.5, w, (18, 32, 62)); fit(im, 'Marsh', 'bold', (w*.10, w*.42, h*.5, h*.40), (16, 34, 74)); fit(im, 'Marsh', 'bold', (w*.60, w*.92, h*.5, h*.40), (150, 190, 205)); return im
def t_globant(w, h): im = flat((16, 17, 18), w, h); fit(im, 'Globant', 'tahoma', (w*.03, w*.86, h*.54, h*.62)); x = w*.90; poly(im, [(x, h*.2), (x+h*.35, h*.2), (x+h*.85, h*.55), (x+h*.35, h*.9), (x, h*.9), (x+h*.45, h*.55)], (190, 225, 20)); return im
def t_rocket(w, h): im = flat((222, 20, 34), w, h); ell(im, w*.065, h*.48, h*.50, h*.28, W, 20); poly(im, [(w*.065, h*.5), (w*.065+h*.34, h*.86), (w*.065+h*.62, h*.86), (w*.065+h*.24, h*.5)], W); fit(im, 'Rocket Mortgage', 'tahoma', (w*.13, w*.86, h*.52, h*.46)); return im
def t_pirelli(w, h):
    im = flat((255, 218, 0), w, h); r = (214, 30, 24); x0, x1 = w*.20, w*.80; d = ImageDraw.Draw(im); y0, y1 = h*.24, h*.80   # stretched P with its long roof
    d.rectangle([x0, y0, x1, y0+h*.095], fill=r); d.rectangle([x0, y0, x0+w*.018, y1], fill=r); d.rectangle([x0, y0+h*.20, x0+w*.075, y0+h*.28], fill=r); d.rectangle([x0+w*.058, y0, x0+w*.075, y0+h*.28], fill=r); fit(im, 'IRELLI', 'bold', (x0+w*.105, x1, h*.62, h*.36), r); return im
def t_pzero(w, h): im = flat((12, 12, 12), w, h); fit(im, 'P ZERO', 'boldit', (w*.1, w*.9, h*.5, h*.62), (250, 214, 0), .18); return im
MAG, NAV = (226, 0, 116), (38, 36, 58)
def tlogo(im, x0, x1, cy, h, c=W):
    w = x1-x0; d = ImageDraw.Draw(im); d.rectangle([x0, cy-h/2, x1, cy-h/2+h*.12], fill=c); d.rectangle([x0, cy-h/2, x0+w*.09, cy-h*.08], fill=c); d.rectangle([x1-w*.09, cy-h/2, x1, cy-h*.08], fill=c); d.rectangle([x0+w*.38, cy-h/2, x0+w*.62, cy+h/2], fill=c); d.rectangle([x0+w*.24, cy+h*.38, x0+w*.76, cy+h/2], fill=c)
    d.rectangle([x0, cy+h*.02, x0+w*.16, cy+h*.16], fill=c); d.rectangle([x1-w*.16, cy+h*.02, x1, cy+h*.16], fill=c)
def t_tmobile(w, h): im = flat(MAG, w, h); bar(im, w*.80, w, NAV); tlogo(im, w*.05, w*.185, h*.5, h*.74); fit(im, 'Mobile', 'clar', (w*.22, w*.645, h*.5, h*.58)); bar(im, w*.69, w*.765, W, h*.18, h*.82); return im   # the logo is the T of the name
def t_tmb(w, h):
    im = flat(MAG, w, h); bar(im, w*.81, w, NAV); tlogo(im, w*.03, w*.13, h*.5, h*.72); fit(im, 'T-MOBILE', 'black', (w*.155, w*.50, h*.33, h*.27)); fit(im, 'FOR BUSINESS', 'black', (w*.155, w*.62, h*.68, h*.27)); bar(im, w*.665, w*.775, W, h*.16, h*.84); tlogo(im, w*.69, w*.75, h*.5, h*.44, MAG); return im
def t_santander(w, h):
    im = flat((236, 60, 14), w, h); x, y = w*.13, h*.52; ell(im, x, y+h*.14, h*.34, h*.13, W); poly(im, [(x-h*.34, y+h*.12), (x-h*.10, y-h*.30), (x+h*.02, y-h*.06), (x+h*.14, y-h*.20), (x+h*.34, y+h*.14)], W); fit(im, 'Santander', 'trebuc', (w*.25, w*.88, h*.54, h*.40)); return im
def t_paramount(w, h):   # every second panel is white with a dark frame; its print is not readable in the footage, so it stays blank
    im = flat((9, 10, 16), w, h); d = ImageDraw.Draw(im); q = w/2; d.rectangle([q*.10, h*.09, q*.90, h*.91], fill=(232, 234, 236)); d.rectangle([q*1.08, 0, q*1.94, h], fill=(24, 110, 226)); fit(im, 'Paramount+', 'brush', (q*1.16, q*1.87, h*.52, h*.42)); return im
def t_aramco(w, h):
    im = flat((0, 150, 64), w, h); bar(im, w*.5, w, (0, 122, 194)); fit(im, 'aramco', 'aveh', (w*.045, w*.455, h*.55, h*.62)); fit(im, 'aramco', 'aveh', (w*.545, w*.955, h*.55, h*.62)); return im
def t_aramcog(w, h): im = flat((0, 150, 64), w, h); fit(im, 'aramco', 'aveh', (w*.16, w*.88, h*.55, h*.60)); return im
def t_tag(w, h): im = flat((14, 14, 18), w, h); d = ImageDraw.Draw(im); poly(im, [(w*.05, h*.2), (w*.17, h*.2), (w*.17, h*.6), (w*.11, h*.86), (w*.05, h*.6)], (222, 222, 226)); fit(im, 'TAG', 'bold', (w*.065, w*.155, h*.38, h*.16), (30, 130, 60)); fit(im, 'HEUER', 'bold', (w*.06, w*.16, h*.60, h*.13), (200, 20, 30)); fit(im, 'TAGHeuer', 'bold', (w*.24, w*.92, h*.5, h*.44)); return im
def t_pwc(w, h):
    im = flat((22, 23, 26), w, h); fit(im, 'pwc', 'georgia', (w*.22, w*.62, h*.66, h*.36)); d = ImageDraw.Draw(im); o = (250, 150, 10); d.rectangle([w*.44, h*.24, w*.60, h*.34], fill=o); d.rectangle([w*.56, h*.15, w*.78, h*.25], fill=o); return im
def t_crypto(w, h):   # lion badge in true proportions, then the stretched name
    im = flat((16, 44, 176), w, h); fit(im, 'crypto.com', 'tahoma', (w*.115, w*.74, h*.50, h*.60)); cx, cy = w*.06, h*.5; q = .26; hexa = lambda k: [(cx+k*h*q*math.cos(a), cy+k*h*.42*math.sin(a)) for a in [math.pi/6+i*math.pi/3 for i in range(6)]]
    poly(im, hexa(1), W); poly(im, hexa(.84), (16, 44, 176)); ell(im, cx, cy-h*.06, h*.13, h*.17, W); poly(im, [(cx-h*.10, cy+h*.02), (cx+h*.10, cy+h*.02), (cx+h*.055, cy+h*.28), (cx-h*.055, cy+h*.28)], W); [ell(im, cx+k*h*.055, cy, h*.02, h*.03, (16, 44, 176)) for k in (-1, 1)]; return im
def t_mgmw(w, h): im = flat((22, 22, 26), w, h); fit(im, 'MGM', 'black', (w*.30, w*.72, h*.38, h*.38)); fit(im, 'REWARDS', 'bold', (w*.30, w*.72, h*.74, h*.17)); return im
def t_archer(w, h):
    im = flat((18, 34, 86), w, h); fit(im, 'ARCHER', 'black', (w*.30, w*.86, h*.5, h*.52), W, .1); x = w*.12
    for k in range(5): poly(im, [(x+(k-2.5)*h*.13, h*.25+abs(k-2)*h*.05), (x+(k-1.65)*h*.13, h*.25+abs(k-2)*h*.05), (x+(k-1.65)*h*.13*.75, h*.66), (x+(k-2.5)*h*.13*.75, h*.66)], W)
    bar(im, x-h*.24, x+h*.24, W, h*.70, h*.77); return im
def slackmark(im, x, y, r):   # four coloured bars and dots, own drawing
    d = ImageDraw.Draw(im); t = r*.36
    for k, c in enumerate(((54, 197, 240), (46, 182, 125), (236, 178, 46), (224, 30, 90))):
        a = k*math.pi/2; u, v = (math.cos(a), math.sin(a)), (-math.sin(a), math.cos(a)); q = lambda p, o: (x+u[0]*p*r+v[0]*o*r, y+u[1]*p*r+v[1]*o*r); m, n = q(-.62, -.24), q(.02, -.24); d.line([m, n], fill=c, width=int(t)); [d.ellipse([e[0]-t/2, e[1]-t/2, e[0]+t/2, e[1]+t/2], fill=c) for e in (m, n, q(-.24, -.68))]
def cloud(im, x, y, h): [ell(im, x+a*h, y+b*h, r*h, r*h, (40, 176, 236)) for a, b, r in ((-.42, .02, .24), (-.12, -.12, .29), (.26, -.10, .27), (.02, .14, .26), (.44, .06, .21))]
def t_salesforce(w, h): im = flat((104, 18, 164), w, h); slackmark(im, w*.115, h*.5, h*.20); fit(im, 'slack', 'ave', (w*.165, w*.415, h*.5, h*.40)); cloud(im, w*.515, h*.5, h*.42); fit(im, 'salesforce', 'ave', (w*.60, w*.94, h*.5, h*.36)); return im
def t_lenovo(w, h): im = flat((40, 22, 70), w, h); bar(im, w*.02, w*.70, (226, 24, 16)); fit(im, 'Lenovo', 'bold', (w*.09, w*.63, h*.52, h*.46)); return im
def t_amex(w, h): im = flat((56, 170, 222), w, h); fit(im, 'AMERICAN EXPRESS', 'black', (w*.08, w*.92, h*.5, h*.34)); return im
def t_caesars(w, h): im = flat((150, 14, 44), w, h); fit(im, 'CAESARS PALACE', 'copper', (w*.05, w*.92, h*.52, h*.46), (246, 238, 232)); return im
def t_openai(w, h):
    im = flat((12, 13, 14), w, h); fit(im, 'OpenAI', 'helv', (w*.24, w*.86, h*.52, h*.50)); return im
def t_blue(w, h):   # south Strip, left: a white word under a tapered red-magenta stroke with a pale line below; the name is not readable in any frame, so only its outline is drawn
    im = flat((40, 78, 206), w, h); d = ImageDraw.Draw(im); x0, x1 = w*.24, w*.74; n = 24
    top = [(x0+(x1-x0)*k/n, h*(.36-.23*math.sin(min(1, k/n*1.15)*math.pi/2)**1.5)) for k in range(n+1)]; low = [(x0+(x1-x0)*k/n, h*(.365-.03*k/n)) for k in range(n+1)]; d.polygon(top+low[::-1], fill=(214, 22, 104))
    d.polygon([(x0+w*.015, h*.40), (x1, h*.375), (x1-w*.012, h*.76), (x0-w*.012, h*.78)], fill=(236, 238, 244))
    for k in range(1, 6): q = x0+(x1-x0)*k/6; d.polygon([(q+w*.004, h*.42), (q+w*.009, h*.42), (q-w*.003, h*.74), (q-w*.008, h*.74)], fill=(176, 188, 226))
    d.polygon([(x0-w*.012, h*.57), (x0+w*.03, h*.575), (x0+w*.03, h*.60), (x0-w*.012, h*.61)], fill=(96, 122, 214)); d.polygon([(x0-w*.01, h*.845), (x1-w*.015, h*.825), (x1-w*.016, h*.875), (x0-w*.011, h*.895)], fill=(150, 170, 234)); return im
def t_dark(w, h): return flat((50, 44, 46), w, h)   # left wall before the last corners: dark in every frame
def t_insight(w, h):
    im = flat((236, 14, 148), w, h); d = ImageDraw.Draw(im); [d.rectangle([w*(.10+.028*i), h*(.62-.12*i), w*(.122+.028*i), h*.72], fill=W) for i in range(3)]; fit(im, 'Insight', 'bold', (w*.21, w*.76, h*.5, h*.42)); return im
def t_msc(w, h):   # compass star with m/sc in the ring, MSC, and CRUISES widely spaced below (race stills 366 to 372)
    im = flat((24, 40, 86), w, h); c = (232, 236, 242); cx, cy, r = w*.165, h*.47, h*.40; ax = w/h/4.6*1.0
    for k in range(16):
        a = k*math.pi/8; q = r*(1. if k % 4 == 0 else .74 if k % 2 == 0 else .60); b = r*.36; da = .11
        poly(im, [(cx+math.cos(a)*q*ax, cy+math.sin(a)*q), (cx+math.cos(a+da)*b*ax, cy+math.sin(a+da)*b), (cx+math.cos(a-da)*b*ax, cy+math.sin(a-da)*b)], c)
    ell(im, cx, cy, r*.50*ax, r*.50, c); ell(im, cx, cy, r*.42*ax, r*.42, (24, 40, 86)); fit(im, 'm', 'bold', (cx-r*.22*ax, cx+r*.22*ax, cy-r*.12, r*.20), c); fit(im, 'sc', 'bold', (cx-r*.22*ax, cx+r*.22*ax, cy+r*.17, r*.20), c)
    fit(im, 'MSC', 'georgia', (w*.35, w*.93, h*.41, h*.42), c)
    for k, ch in enumerate('CRUISES'): fit(im, ch, 'georgia', (w*(.355+k*.0905)-(2 if ch == 'I' else 0), w*(.355+k*.0905)+w*(.012 if ch == 'I' else .036), h*.80, h*.13), c)
    return im
def t_qatar(w, h): im = flat((150, 8, 84), w, h); fit(im, 'QATAR AIRWAYS', 'georgia', (w*.04, w*.88, h*.5, h*.50)); return im
def t_lv(w, h):
    im = flat((34, 26, 56), w, h); g = (206, 164, 104); fit(im, 'LOUIS VUITTON', 'futura', (w*.36, w*.84, h*.5, h*.44), g); fit(im, 'L', 'georgia', (w*.085, w*.115, h*.55, h*.42), g, .1); fit(im, 'V', 'georgia', (w*.095, w*.135, h*.44, h*.42), g); return im
def t_lvg(w, h):   # Harmon, right: 21 m of gold print on navy, then the mark (pole lap 5717 to 5890)
    im = flat((34, 32, 74), w, h); r = np.random.default_rng(4); x0, x1, y0, y1 = int(w*.004), int(w*.785), int(h*.17), int(h*.90); q = h*.182; yy, xx = np.mgrid[0:y1-y0, 0:x1-x0]; chk = ((xx//q).astype(int)+(yy//q).astype(int)) % 2; tone = np.where(chk == 0, 1.06, .86)*(1+.10*np.sin(xx/w*37)+.05*np.sin(xx/w*91+2)); a = np.array([188, 148, 98])[None, None]*tone[..., None]; a = np.where((np.abs((xx % (q*2))-q) < 3)[..., None], a*.92, a)
    im.paste(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)), (x0, y0)); g = (214, 176, 116); fit(im, 'L', 'georgia', (w*.870, w*.892, h*.56, h*.44), g, .1); fit(im, 'V', 'georgia', (w*.878, w*.908, h*.44, h*.44), g); return im
def t_gatorade(w, h): im = flat((244, 92, 10), w, h); fit(im, 'GATORADE', 'black', (w*.12, w*.88, h*.5, h*.46), W, .06); return im
def t_wynn(w, h): im = flat((16, 17, 20), w, h); fit(im, 'Wynn', 'script', (w*.12, w*.86, h*.50, h*.44)); bar(im, w*.70, w*.96, W, h*.60, h*.63); return im
def t_atlassian(w, h): im = flat((24, 60, 170), w, h); svg(im, 'atlassian', (w*.08, w*.145, h*.5, h*.52)); fit(im, 'ATLASSIAN', 'aveh', (w*.17, w*.90, h*.52, h*.46)); return im
TILES = dict(heineken=(10.0, t_heineken), f1=(9.0, t_f1), f1red=(9.0, t_f1red), f1orange=(9.0, t_f1orange), orange=(3.0, t_orange), white=(3.0, t_white), bare=(3.0, t_bare), allwyn=(12.0, t_allwyn), marsh=(16.0, t_marsh), globant=(15.5, t_globant), rocket=(28.0, t_rocket), pirelli=(14.6, t_pirelli), pzero=(16.0, t_pzero), tmobile=(13.5, t_tmobile), tmb=(18.0, t_tmb),
             santander=(8.5, t_santander), paramount=(7.0, t_paramount), aramco=(12.5, t_aramco), aramcog=(12.0, t_aramcog), tag=(6.6, t_tag), pwc=(6.6, t_pwc), crypto=(15.0, t_crypto), archer=(16.6, t_archer), salesforce=(7.6, t_salesforce), lenovo=(9.3, t_lenovo), amex=(20.5, t_amex), caesars=(30.0, t_caesars), openai=(15.0, t_openai), blue=(12.0, t_blue), marshl=(5.6, t_marshl), allwynh=(5.5, lambda w, h: t_allwyn(2*w, h).crop((0, 0, w, h))), allwynh2=(5.5, lambda w, h: t_allwyn(2*w, h).crop((w, 0, 2*w, h))), violet=(6.0, t_violet), bareled=(4.0, t_bareled), baregrey=(4.0, t_baregrey), dark=(3.0, t_dark), insight=(9.8, t_insight), msc=(4.6, t_msc),
             qatar=(22.5, t_qatar), lv=(27.0, t_lv), lvg=(26.6, t_lvg), gatorade=(9.0, t_gatorade), mgmw=(5.2, t_mgmw), wynn=(9.3, t_wynn), atlassian=(30.0, t_atlassian))
BOARDS = [("L", 281, 418, "heineken"), ("L", 418, 429.6, "f1red"), ("L", 429.6, 516.1, "allwyns"), ("L", 516.1, 520.1, "allwyns1"), ("L", 545, 590, "f1"), ("L", 590, 716, "marsh"), ("L", 716, 764, "f1red"), ("L", 764, 1112, "globant"), ("L", 1112, 1121, "f1"), ("L", 1121, 1541, "pirelli"), ("L", 1541, 1559, "f1red"), ("L", 1559, 1662, "tmobile"), ("L", 1662, 1813, "tmb"), ("L", 1813, 1822, "f1orange"), ("L", 1822, 1914, "santander"), ("L", 1914, 1922, "f1orange"), ("L", 1922, 2036, "paramount"), ("L", 2036, 2047, "f1orange"), ("L", 2047, 2058, "aramco"), ("L", 2058, 2064, "f1red"),
          ("L", 2064, 2100.5, "tag"), ("L", 2100.5, 2102.5, "orange"), ("L", 2102.5, 2160, "aramco"), ("L", 2160, 2187, "f1red"), ("L", 2187, 2212, "aramco"), ("L", 2212, 2245, "f1red"), ("L", 2245, 2665, "crypto"), ("L", 2665, 2668, "orange"), ("L", 2668, 2676, "f1"), ("L", 2676, 2805, "archer"), ("L", 2805, 2814, "f1"), ("L", 2814, 3048, "salesforce"), ("L", 3048, 3060, "f1red"), ("L", 3060, 3192, "wynn"), ("L", 3192, 3214, "white"), ("L", 3214, 3262, "f1red"), ("L", 3262, 3497, "lenovo"), ("L", 3497, 3500, "orange"), ("L", 3500, 3561, "lenovo"),
          ("L", 3561, 3581, "f1orange"), ("L", 3581, 3954, "amex"), ("L", 3954, 4012, "f1orange"), ("L", 4012, 4196, "caesars"), ("L", 4196, 4217, "f1orange"), ("L", 4217, 4510, "openai"), ("L", 4510, 4513, "orange"), ("L", 4513, 4520, "f1"), ("L", 4520, 4848, "blue"), ("L", 4848, 4859, "f1red"), ("L", 4859, 4861, "orange"), ("L", 4861, 5156, "insight"), ("L", 5156, 5168, "f1"), ("L", 5168, 5172, "orange"), ("L", 5172, 5302, "msc"), ("L", 5302, 5318, "f1orange"), ("L", 5318, 5345, "white"), ("L", 5345, 5349, "f1red"),
          ("L", 5349, 5503, "qatar"), ("L", 5503, 5506, "orange"), ("L", 5506, 5711, "qatar"), ("L", 5711, 5714, "orange"), ("L", 5714, 6112, "dark"), ("L", 6112, 6179, "heineken"),
          ("R", 6052, 6105, "heineken"), ("R", 6105, 6111, "f1red"), ("R", 6111, 6195, "heineken"), ("R", 0, 384, "heineken"), ("R", 384, 396.5, "f1red"), ("R", 396.5, 409.3, "allwyn"), ("R", 409.3, 411, "orange"), ("R", 411, 562, "allwyns"), ("R", 562, 742, "marsh"), ("R", 742, 1122, "rocket"), ("R", 1122, 1131, "f1"), ("R", 1131, 1561, "pirelli"), ("R", 1561, 1578, "f1red"), ("R", 1578, 1866, "tmb"), ("R", 1866, 1879, "f1red"), ("R", 1879, 1881, "orange"), ("R", 1881, 1951, "santander"), ("R", 1951, 2039, "paramount"), ("R", 2039, 2050, "f1red"),
          ("R", 2050, 2085, "tag"), ("R", 2085, 2132, "aramco"), ("R", 2132, 2147, "f1red"), ("R", 2147, 2236, "pwc"), ("R", 2236, 2246, "f1red"), ("R", 2246, 2588, "crypto"), ("R", 2588, 2595, "f1orange"), ("R", 2595, 2800, "archer"), ("R", 2800, 2831, "f1red"), ("R", 2831, 3022, "salesforce"), ("R", 3022, 3036, "f1red"), ("R", 3036, 3098, "gatorade"), ("R", 3098, 3103, "f1orange"), ("R", 3103, 3262, "wynn"), ("R", 3262, 3295, "f1"), ("R", 3295, 3588, "lenovo"), ("R", 3588, 3957, "amex"), ("R", 3957, 3966, "f1red"),
          ("R", 3966, 4203, "atlassian"), ("R", 4203, 4219, "f1red"), ("R", 4219, 4505, "caesars"), ("R", 4505, 4520, "f1red"), ("R", 4520, 5166, "paramount"), ("R", 5166, 5178, "f1red"), ("R", 5178, 5235, "msc"), ("R", 5235, 5245, "f1red"), ("R", 5245, 5266, "bare"), ("R", 5266, 5296, "f1orange"), ("R", 5296, 6046, "lv"), ("R", 6046, 6052, "f1red")]
TOP = [("L", 545, 590, "f1", 1.0, 2.1), ("L", 610, 700, "marsh", 1.0, 2.1), ("R", 1505, 1536, "pzero", 1.0, 3.0), ("R", 1536, 1562, "pirelli", 1.0, 3.0), ("L", 2047, 2058, "aramcog", 1.0, 3.2), ("L", 2079, 2098, "tag", 1.0, 3.1), ("L", 2134, 2160, "aramco", 1.0, 2.1), ("L", 2190, 2214, "aramco", 1.0, 2.6), ("L", 2603, 2633, "crypto", 1.0, 2.6), ("L", 2691, 2720, "archer", 1.0, 2.6), ("R", 3070, 3094, "gatorade", 1.0, 2.8)]
import os as _o, sys as _s; _s.path.insert(0, _o.path.join(_o.path.dirname(_o.path.abspath(__file__)), '../../../data/scripts/geo')); from stripfix import fr as _f   # board ends above are strip distances; true ones from here on
BOARDS = [(d, _f(a), _f(b), t) for d, a, b, t in BOARDS]
# south Strip, right wall, true distances: blue and white far up, dull violet, bare light concrete (race still 90, solved: 4545 / 4622 / 4706), lit Paramount panels from where the lamps change sides (pole lap 4985; stills 467, 640: up to the end pad at 5128)
_i = next(k for k, q in enumerate(BOARDS) if q[0] == "R" and q[3] == "paramount" and q[1] > 4000); _a, _b = BOARDS[_i][1:3]
BOARDS[_i:_i+1] = [("R", _a, 4622., "paramount"), ("R", 4622., 4706., "violet"), ("R", 4706., 4985., "bareled"), ("R", 4985., 5128., "paramount"), ("R", 5128., _b, "baregrey")]
# Harmon, right wall, true distances: gold panels with the mark (panel ends 5773, 5799, 5853 in the pole lap), lettering, duller panels, then bare wall from 5990 to the red board (race still 479)
_i = next(k for k, q in enumerate(BOARDS) if q[0] == "R" and q[3] == "lv"); _a, _b = BOARDS[_i][1:3]
BOARDS[_i:_i+1] = [("R", _a, 5724.8, "lv"), ("R", 5724.8, 5884.4, "lvg"), ("R", 5884.4, 5911.4, "lv"), ("R", 5911.4, 5991.2, "lvg"), ("R", 5991.2, _b, "bareled")]; TOP = [(d, _f(a), _f(b), *r) for d, a, b, *r in TOP]
if __name__ == "__main__":
    S = 4096; A = Image.new('RGB', (S, S), (0, 0, 0)); R = {}; pad = 6; x = y = 0; h = PH; items = sorted(TILES.items(), key=lambda kv: -kv[1][0]); left = [(n, l, f) for n, (l, f) in items]
    while left:   # fill shelves with the longest tile that still fits
        k = next((i for i, (n, l, f) in enumerate(left) if x+int(l*PX)+2*pad <= S), None)
        if k is None: x = 0; y += h+2*pad; continue
        n, l, f = left.pop(k); w = int(l*PX); im = f(w, h).convert('RGB'); assert y+h+2*pad <= S, 'atlas full'; A.paste(im.resize((w+2*pad, h+2*pad)), (x, y)); A.paste(im, (x+pad, y+pad)); R[n] = [x+pad, y+pad, w, h]; x += w+2*pad
    A.save(HERE+'/build/boards.png'); json.dump(dict(size=[S, S], r=R, len={n: v[0] for n, v in TILES.items()}), open(HERE+'/build/boards.json', 'w')); print('used', y+h, 'of', S)
    for sd in "LR":
        b = sorted((a, c) for s_, a, c, _ in BOARDS if s_ == sd); print(sd, 'gaps or overlaps:', [(b[i][1], b[i+1][0]) for i in range(len(b)-1) if b[i][1] != b[i+1][0]])
