"""Helmets of the Las Vegas weekend -> helmet_87.png, helmet_51.png (azimuth/elevation maps that livery.py bakes).
uv run --with numpy --with pillow --with shapely --with fonttools python helmets.py   Two panels per helmet, k = 880/360 units per degree:
wrap (x = (az+180)k, y = (90-el)k) and crown (seen from above, centre (1060,220), visor at the bottom, driver's left at the right). Sources: photos 10-14 (51: Rafael Camara), 04, 10, 20 (87: Oliver Bearman)."""
import json, math, os, subprocess, tempfile, warnings
warnings.filterwarnings('ignore')
import numpy as np
from PIL import Image
import art as A
from art import W, K, R, path, text, mark, haas, gr
k = 880/360; S = 4; OW, OH = 3600, 1500; SPLIT = 28.; CX, CY = 1060, 220
wx = lambda az: (az+180)*k; wy = lambda el: (90-el)*k
def crown(az, el, body): r = wy(el); t = math.radians(az); return f'<g transform="translate({CX+r*math.sin(t):.1f} {CY+r*math.cos(t):.1f}) rotate({-az:.1f})">{body}</g>'
def wrap(az, el, body, rot=0): return f'<g transform="translate({wx(az):.1f} {wy(el):.1f}) rotate({rot})">{body}</g>'
def both(pts, fill, extra=''):                                                 # wrap polygon in (az, el), on both sides, drawn in both panels
    o = ''
    for s in (1, -1):
        q = [(s*a, e) for a, e in dense(pts)]; o += f'<path clip-path="url(#cw)" fill="{fill}" {extra} d="M' + ' '.join(f'{wx(a):.1f},{wy(e):.1f}' for a, e in q) + 'Z"/>'; o += f'<path clip-path="url(#cc)" fill="{fill}" {extra} d="M' + ' '.join(f'{CX+wy(e)*math.sin(math.radians(a)):.1f},{CY+wy(e)*math.cos(math.radians(a)):.1f}' for a, e in q) + 'Z"/>'
    return o
def dense(P): return [(a+(c-a)*i/12, b+(d-b)*i/12) for (a, b), (c, d) in zip(P, P[1:]+P[:1]) for i in range(12)]
def band(pts, w, fill):                                                        # stripe of half width w degrees along a line in (az, el)
    p = np.array(pts, float); t = np.gradient(p, axis=0); n = np.column_stack([-t[:, 1], t[:, 0]]); n /= np.linalg.norm(n, axis=1, keepdims=True); return both([tuple(q) for q in np.vstack([p+n*w, (p-n*w)[::-1]])], fill)
def toyota(h, col): return gr(-h*1.15, 0, h) + text('TOYOTA', 'avnd', h*.98, -h*.33, w=h*1.75, h=h*.25, fill=col) + text('GAZOO', 'avnd', h*.9, 0, w=h*1.6, h=h*.25, fill=col) + text('Racing', 'avnd', h*.86, h*.33, w=h*1.5, h=h*.25, fill=col)
def visor(strip, ink): return f'<path d="M264 181L293 176H587L616 181L621 230L592 268H288L259 230Z" fill="#0b0c0f"/><path d="M256 155H624L617 185H263Z" fill="{strip}"/>' + text('Haas Automation Inc.', 'helv', 440, 170, w=104, h=9.5, fill=ink) + ''.join(mark('singha', 440+(67 if s > 0 else -103), 169, w=11, col=ink) + text('SINGHA', 'opt', 440+(89 if s > 0 else -81), 169, w=30, h=7.5, fill=ink) + text('VELLAMO', 'avnm', 440+s*132, 169, w=30, h=5.5, fill=ink) for s in (1, -1))
Hh = path('M-10 7H-5L4-9H8L4-2H8L12-9H16L9 7H5L8 0H4L0 7H-5L-3 3H-10Z', 'INK')
def roundel(r, ring, bg, ink): return f'<circle r="{r}" fill="{bg}" stroke="{ring}" stroke-width="{r*.14:.1f}"/><g transform="translate({-r*.13:.1f} {r*.05:.1f}) scale({r/14:.2f})">{Hh.replace("INK", ink)}</g>'


def camara():
    G, Y, N, Au = '#39c23a', '#f0e02a', '#1c2a63', '#c9a55c'; X = '#d3141d'; o = [f'<rect width="1240" height="440" fill="{X}"/>']; c = lambda P: 'M' + ' '.join(f'{CX+x},{CY+y}' for x, y in P)
    cr = [(-92, -34), (0, -66), (92, -34), (106, 22), (84, 72), (52, 92), (40, 112), (0, 126), (-40, 112), (-52, 92), (-84, 72), (-106, 22)]; o.append(f'<path d="{c(cr)}Z" fill="{W}" stroke="{Au}" stroke-width="2.4"/>')
    o.append('<defs><linearGradient id="a" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#e02a35"/><stop offset="1" stop-color="#f6c9cb" stop-opacity=".25"/></linearGradient></defs>')
    for s in (1, -1):
        for x0, x1, w in ((34, 26, 9), (62, 48, 8), (86, 74, 7)): o.append(f'<path d="M{CX+s*x0} {CY-44+abs(x0)*.22:.1f}L{CX+s*(x0+w)} {CY-42+abs(x0)*.22:.1f}L{CX+s*x1} {CY+58}Z" fill="url(#a)"/>')
    for w, col, d in ((5, G, 6), (3, Y, 2.2), (3, N, -.6)): o.append(f'<path d="{c([(-46, 84+d), (-40, 112+d), (0, 126+d), (40, 112+d), (46, 84+d)])}" fill="none" stroke="{col}" stroke-width="{w}" stroke-linejoin="round"/>')
    o.append(f'<g transform="translate({CX} {CY-22}) rotate(180)"><rect x="-21" y="-19" width="42" height="38" fill="{X}"/>' + path('M-9-6Q-8-14 1-14Q10-14 11-7L8-6Q8-11 1-11Q-5-11-6-6Q-2-3 3-4L10-6 11-4Q5 0-1-1Q-7-2-9-6ZM-2 1H0V5H-2ZM2 0H4V5H2Z', W) + text('bradesco', 'avnh', 0, 11, w=34, h=6, fill=W) + '</g>')
    o.append(f'<g transform="translate({CX} {CY-96}) rotate(180)">' + haas(0, 0, 120, 30, fill=W) + '</g>')
    o.append(wrap(0, 31, f'<rect x="-15" y="-9" width="30" height="17" fill="{W}"/><g transform="scale(.95)">{Hh.replace("INK", X)}</g>')); o.append(crown(0, 31, f'<rect x="-15" y="-9" width="30" height="17" fill="{W}"/><g transform="scale(.95)">{Hh.replace("INK", X)}</g>'))
    o += [band([(76, 25), (92, 31), (112, 39), (134, 48)], 1.7, W), band([(80, 6), (96, 9), (118, 17), (140, 26)], 1.7, W), band([(52, 52), (72, 50), (96, 53), (120, 60)], .5, Au)]
    o += [both([(44, -46), (52, -27), (70, -20), (96, -10), (122, 2), (140, 10), (180, 14), (180, -14), (140, -14), (112, -22), (84, -32), (66, -38), (58, -46)], W), both([(158, 30), (142, 25), (140, 14), (132, -2), (140, -16), (180, -16), (180, 30)], W), band([(158, 30), (142, 25), (140, 14), (132, -2), (140, -16)], 1.3, G), band([(160, 27.6), (144.4, 22.8), (142.4, 14), (134.4, -2), (142.4, -16)], .7, Y)]
    o += [both([(0, -33), (30, -31), (46, -26), (52, -46), (56, -60), (0, -60)], W), band([(0, -34), (30, -32), (44, -27), (47, -16)], 1.6, G), band([(0, -36.6), (30, -34.6), (46, -29.4), (50, -16)], 1., Y), band([(0, -38.6), (30, -36.6), (48, -31), (52.5, -16)], .8, N)]
    o += [wrap(s*24, -24, '<rect x="-17" y="-3.6" width="34" height="7.2" rx="3" fill="#0c0c0e"/>', rot=-s*5) for s in (1, -1)]; o.append(wrap(0, -24, mark('hic', 0, -2, w=22, col=W) + text('Your Trading Edge', 'avnm', 0, 6, w=22, h=2.4, fill=W)))
    for s in (1, -1):
        o.append(crown(s*62, 41, f'<rect x="-38" y="-9.6" width="37" height="19.2" fill="{W}"/>' + toyota(17, W))); o.append(wrap(s*106, 18, roundel(21, W, X, W))); o.append(wrap(s*78, -26, mark('orion', 0, -3, w=62) + text('INSURANCE', 'avnd', 2, 6, w=52, h=3.4, track=.4), rot=-s*15)); o.append(wrap(s*92, -35, text('RAFA CAMARA', 'avnh', 0, 0, w=68, h=7, fill=W, slant=.2), rot=-s*15)); o.append(wrap(s*142, -2, f'<ellipse rx="14" ry="8" fill="{X}" stroke="{W}" stroke-width="1.5"/>' + text('BELL', 'avnh', 0, 0, w=18, h=7, fill=W)))
        o.append(wrap(s*30, -44, toyota(12, K))); o.append(wrap(s*30, -52, mark('playngo', 0, 0, w=30)))
    o.append(visor(X, W)); o.append('<rect y="352" width="880" height="16" fill="#17181a"/>'); return o


def bearman():
    Ag, D, Lt = '#969ba1', '#17191c', '#e6e8ea'; B = '#1f3f86'; o = ['<defs><linearGradient id="s" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#9ca1a7"/><stop offset=".55" stop-color="#949aa0"/><stop offset="1" stop-color="#7b8087"/></linearGradient></defs><rect width="880" height="440" fill="url(#s)"/>', f'<rect x="880" width="360" height="440" fill="{Ag}"/>']
    # fine black ornament on the front of the crown (drawn after photo 20; the original pattern is finer)
    q = ''.join(f'<path d="M{CX+s*4} {CY+62}C{CX+s*30} {CY+56} {CX+s*44} {CY+74} {CX+s*36} {CY+90}C{CX+s*30} {CY+102} {CX+s*14} {CY+98} {CX+s*18} {CY+86}C{CX+s*20} {CY+80} {CX+s*28} {CY+82} {CX+s*26} {CY+88}M{CX+s*6} {CY+48}C{CX+s*26} {CY+30} {CX+s*58} {CY+36} {CX+s*62} {CY+58}C{CX+s*64} {CY+74} {CX+s*46} {CY+74} {CX+s*50} {CY+62}M{CX+s*40} {CY+112}C{CX+s*58} {CY+104} {CX+s*74} {CY+88} {CX+s*78} {CY+66}" />' for s in (1, -1)); o.append(f'<g fill="none" stroke="{D}" stroke-width="2.6" stroke-linecap="round">{q}</g><path d="M{CX} {CY+40}l9 14-9 14-9-14zM{CX} {CY+74}l6 10-6 10-6-10z" fill="{D}"/>')
    o.append(f'<g transform="translate({CX} {CY-84}) rotate(180)">' + haas(0, 0, 124, 32, fill=D) + '</g>')
    o.append(f'<g transform="translate({CX-52} {CY-30})"><circle r="19" fill="{Lt}" stroke="{B}" stroke-width="3"/><circle r="12.5" fill="none" stroke="{B}" stroke-width="1.6"/>' + ''.join(f'<path transform="rotate({i*30})" d="M-1.7-18H1.7V-13H-1.7Z" fill="{B}"/>' for i in range(12)) + f'<path d="M-6 6V-3L-3-6-1-2 2-7 6-3V6Z" fill="{B}"/></g>')
    fr = f'<rect x="-15" y="-13" width="30" height="25" fill="{D}"/><g transform="translate(0 -4) scale(.85)">{Hh.replace("INK", Lt)}</g>' + haas(0, 7.4, 25, 6, fill=Lt); o += [wrap(0, 34, fr), crown(0, 34, fr)]
    o += [both([(76, 24), (98, 32), (124, 40), (150, 44), (150, 41), (124, 35), (100, 26), (82, 17)], D), both([(60, -30), (84, -22), (110, -10), (136, 2), (180, 8), (180, -20), (136, -22), (100, -30), (72, -40)], '#d7dade'), both([(86, 4), (104, -2), (126, 8), (150, 14), (180, 16), (180, 8), (136, 2), (110, -10), (92, -12)], D)]
    for s in (1, -1):
        o.append(crown(s*60, 43, gr(-20, 0, 17) + text('TOYOTA', 'avnd', 17, -5.6, w=30, h=4.2, fill='#3a3d42') + text('GAZOO', 'avnd', 15.6, 0, w=27, h=4.2, fill='#3a3d42') + text('Racing', 'avnd', 15, 5.6, w=26, h=4.2, fill='#b3262d'))); o.append(wrap(s*106, 18, roundel(20, D, Lt, D))); o.append(wrap(s*84, -28, mark('orion', 0, 0, w=62), rot=-s*13)); o.append(wrap(s*148, -6, text('87', 'avnh', 0, 0, w=30, h=20, fill=D)))
        o.append(wrap(s*30, -44, toyota(12, K))); o.append(wrap(s*24, -24, '<rect x="-17" y="-3.6" width="34" height="7.2" rx="3" fill="#0c0c0e"/>', rot=-s*5))
    o.append(wrap(0, -24, mark('hic', 0, -2, w=22) + text('Your Trading Edge', 'avnm', 0, 6, w=22, h=2.4))); o.append(visor(Lt, K)); o.append('<rect y="352" width="880" height="16" fill="#17181a"/>'); return o


for n, f in ((51, camara), (87, bearman)):
    svg = os.path.join(A.HERE, f'_helmet_{n}.svg'); open(svg, 'w').write('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1240 440" width="1240mm" height="440mm"><clipPath id="cw"><rect width="880" height="440"/></clipPath><clipPath id="cc"><rect x="882" width="358" height="440"/></clipPath>' + '\n'.join(f()) + '</svg>')
    with tempfile.TemporaryDirectory() as t:
        png = t + '/h.png'; json.dump([dict(svg=svg, png=png, width=1240*S, height=440*S)], open(t+'/j.json', 'w')); subprocess.run(['node', os.path.join(A.HERE, '..', '..', '..', 'lib', 'f1base', 'svg2png.mjs'), t+'/j.json'], check=True); a = np.asarray(Image.open(png).convert('RGBA')).astype('f4')
    az, el = np.meshgrid((np.arange(OW)+.5)/OW*360-180, 90-(np.arange(OH)+.5)/OH*150); r = (90-el)*k; t = np.radians(az)
    x = np.where(el > SPLIT, CX + r*np.sin(t), (az+180)*k)*S - .5; y = np.where(el > SPLIT, CY + r*np.cos(t), r)*S - .5; x = np.clip(x, 0, a.shape[1]-1.01); y = np.clip(y, 0, a.shape[0]-1.01); i, j = y.astype(int), x.astype(int); f0, g = (y-i)[..., None], (x-j)[..., None]
    p = (a[i, j]*(1-g) + a[i, j+1]*g)*(1-f0) + (a[i+1, j]*(1-g) + a[i+1, j+1]*g)*f0; Image.fromarray((p+.5).astype('u1'), 'RGBA').save(os.path.join(A.HERE, f'helmet_{n}.png')); print('helmet', n)
