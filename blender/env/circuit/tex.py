"""Small tiling textures: concrete, fence wire, kerbs. Run: ./run.sh tex.py -> build/*.png"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from draw import *
rng = np.random.default_rng(7); B = HERE+'/build/'
def noise(n, k):   # tiling value noise
    a = rng.normal(size=(n, n)); f = np.fft.fftfreq(n)[:, None]**2+np.fft.fftfreq(n)[None]**2; a = np.real(np.fft.ifft2(np.fft.fft2(a)*np.exp(-f*(k*np.pi)**2*2))); return (a-a.mean())/a.std()
n = 512; c = .245+.016*noise(n, 40)+.012*noise(n, 10)+.010*noise(n, 1.2); im = np.repeat(np.clip(c, .05, .6)[..., None], 3, 2)*np.array([1.02, 1., .95]); im = np.clip(im, 0, 1)**(1/2.2); I = Image.fromarray((im*255).astype(np.uint8)); d = ImageDraw.Draw(I)
for _ in range(26): x, y, r = rng.integers(0, n, 2).tolist()+[int(rng.integers(1, 4))]; d.ellipse([x-r, y-r, x+r, y+r], fill=(98, 96, 92))
I.save(B+'concrete.png')
# fence: 1 m x 1 m of diamond mesh, 12 x 7 rhombi of 83 x 143 mm, 4 mm wire; wires hook into each other where they meet, lit from above
n = 1024; S = 2; a = np.zeros((n*S, n*S)); g = np.full((n*S, n*S), .9); Y, X = np.meshgrid((np.arange(n*S)+.5)/(n*S), (np.arange(n*S)+.5)/(n*S), indexing='ij'); u, v = X*12, Y*7; hw = .0021
for sg in (1, -1):   # the two directions; distance to the nearest line of u +- v = integer, in metres
    q = u+sg*v; d = (q-np.floor(q+.5))/math.hypot(12, 7); m = np.clip((hw-np.abs(d))*n*S+.5, 0, 1); lit = .62+.38*np.sqrt(np.clip(1-(d/hw)**2, 0, 1))-.20*np.clip(d/hw, -1, 1)*sg; g = np.where(m > a, lit, g); a = np.maximum(a, m)
U2, V2 = np.round(u*2), np.round(v*2); r2 = np.hypot((u-U2/2)/12, (v-V2/2)/7); kn = np.clip((.0042-r2)*n*S+.5, 0, 1)*((U2+V2) % 2 == 0)*(U2 % 1 == 0); g = np.where(kn > .5, .95, g); a = np.maximum(a, kn)
box = lambda z: z.reshape(n, S, n, S).mean((1, 3)); A8 = box(a); G8 = box(g*a)/np.maximum(A8, 1e-6); G8 = np.where(A8 > .02, G8, .85); rgb = np.repeat(np.clip(G8*.44, 0, 1)[..., None]**(1/2.2), 3, 2); print('fence mean coverage', round(float(A8.mean()), 3))
Image.fromarray(np.dstack([rgb*255, A8*255]).round().astype(np.uint8), 'RGBA').save(B+'fence.png')
# coil wire that laces the mesh to the cables: one turn per tile across, 256 x 64
h_, w_ = 128, 512; Y, X = np.meshgrid((np.arange(h_)+.5)/h_, (np.arange(w_)+.5)/w_, indexing='ij'); a = np.zeros((h_, w_)); g = np.full((h_, w_), .9)
for tn in range(2):   # two turns a tile; the front half of each turn is bright, the back half darker
    for front in (0, 1):
        ph = np.arcsin(np.clip((Y-.5)/.42, -1, 1))/np.pi+.5; cx = (tn+(ph*.5 if front else 1-ph*.5))/2; d = np.abs((X-cx+.5) % 1-.5); m = np.clip((.030-d)*w_/2+.5, 0, 1)*(np.abs(Y-.5) < .46); g = np.where(m > .4, .95 if front else .5, g); a = np.maximum(a, m)
sm = lambda z: z.reshape(h_//2, 2, w_//2, 2).mean((1, 3)); rgb = np.repeat(np.clip(sm(g)*.44, 0, 1)[..., None]**(1/2.2), 3, 2); print('coil coverage', round(float(a.mean()), 3)); Image.fromarray(np.dstack([rgb*255, sm(a)*255]).round().astype(np.uint8), 'RGBA').save(B+'coil.png')
# kerb: 8 blocks of 2.1 m, 0.8 m wide; red and white with card symbols in turn
def sym(im, k, cx, cy, r, c):
    e = lambda x, y, q: ell(x, y, q); S = 4; m = Image.new('L', (int(r*2.6)*S, int(r*2.6)*S), 0); d = ImageDraw.Draw(m); o = m.width/2; R = r*S; el = lambda x, y, q: d.ellipse([o+(x-q)*R, o+(y-q)*R, o+(x+q)*R, o+(y+q)*R], fill=255); pg = lambda *p: d.polygon([(o+x*R, o+y*R) for x, y in p], fill=255)
    if k == 'heart': el(-.42, -.25, .46); el(.42, -.25, .46); pg((-.84, -.05), (.84, -.05), (0, .95))
    if k == 'diamond': pg((0, -1), (.72, 0), (0, 1), (-.72, 0))
    if k == 'club': el(0, -.45, .42); el(-.45, .2, .42); el(.45, .2, .42); pg((-.12, 0), (.12, 0), (.3, .95), (-.3, .95))
    if k == 'spade': el(-.42, .2, .44); el(.42, .2, .44); pg((-.82, .05), (.82, .05), (0, -.98)); pg((-.1, .1), (.1, .1), (.3, .95), (-.3, .95))
    m = m.resize((m.width//S, m.height//S), Image.LANCZOS).rotate(90); im.paste(Image.new('RGB', m.size, c), (int(cx-m.width/2), int(cy-m.height/2)), m)
RED, WHT, BLK = (178, 20, 26), (228, 226, 220), (24, 24, 26)
for name, s_ in (('kerb', True), ('kerbplain', False)):
    bw, h = 256, 100; im = flat(WHT, bw*8, h); d = ImageDraw.Draw(im)
    for i in range(8):
        d.rectangle([i*bw, 0, (i+1)*bw-1, h], fill=RED if i % 2 == 0 else WHT); d.line([(i*bw, 0), (i*bw, h)], fill=(120, 110, 104), width=2)
        if s_ and i % 1 == 0: k, c = [('heart', WHT), ('club', BLK), ('diamond', WHT), ('spade', BLK)][i % 4]; sym(im, k, (i+.5)*bw, h/2, h*.36, c)
        for q in (.12, .88): d.ellipse([(i+q)*bw-3, h*.5-3, (i+q)*bw+3, h*.5+3], fill=(70, 66, 62))
    a = np.asarray(im).astype(float); g = np.repeat(noise(512, 6), 4, 1)[:h*4:4]; a *= 1+.05*g[:h, :bw*8, None]; Image.fromarray(a.clip(0, 255).astype(np.uint8)).save(B+name+'.png')
