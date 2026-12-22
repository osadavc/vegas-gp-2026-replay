"""Vector helpers and sponsor marks for the Cadillac MAC-26 livery. All text becomes paths.
Local mark space: x right, y DOWN, origin top-left, size given by the caller in mm."""
import math, random
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.boundsPen import BoundsPen
SF='/System/Library/Fonts/'; SU=SF+'Supplemental/'
def _pick(path,want):
    if path.endswith('.ttf'): return TTFont(path)
    n=0
    while True:
        try: f=TTFont(path,fontNumber=n)
        except Exception: raise SystemExit('font face not found: '+path+' '+want)
        if f['name'].getDebugName(4)==want: return f
        n+=1
FACES={'didone':(SU+'Bodoni 72.ttc','Bodoni 72 Bold'),'hel':(SF+'HelveticaNeue.ttc','Helvetica Neue Bold'),'helm':(SF+'HelveticaNeue.ttc','Helvetica Neue Medium'),'helblk':(SF+'HelveticaNeue.ttc','Helvetica Neue Condensed Black'),
'optima':(SF+'Optima.ttc','Optima Bold'),'avr':(SF+'Avenir Next.ttc','Avenir Next Regular'),'avm':(SF+'Avenir Next.ttc','Avenir Next Medium'),'avd':(SF+'Avenir Next.ttc','Avenir Next Demi Bold'),'avb':(SF+'Avenir Next.ttc','Avenir Next Bold'),'avc':(SF+'Avenir Next Condensed.ttc','Avenir Next Condensed Medium'),
'rock':(SU+'Rockwell.ttc','Rockwell-Bold'),'copper':(SU+'Copperplate.ttc','Copperplate Bold'),'snell':(SU+'SnellRoundhand.ttc','Snell Roundhand Bold'),'fut':(SU+'Futura.ttc','Futura Medium'),'dinc':(SU+'DIN Condensed Bold.ttf',''),'sign':(SU+'SignPainter.ttc','SignPainter-HouseScript Semibold'),'round':(SU+'Arial Rounded Bold.ttf','')}
_C={}
def face(k):
    if k not in _C:
        f=_pick(*FACES[k]); _C[k]=(f,f.getGlyphSet(),f.getBestCmap())
    return _C[k]
def glyphs(k,s,track=0):
    f,gs,cm=face(k); x=0; out=[]
    for c in s:
        g=cm.get(ord(c),'.notdef'); out.append((g,x)); x+=gs[g].width+track*f['head'].unitsPerEm
    return f,gs,out
def path(k,s,track=0,t=(1,0,0,1,0,0),each=None):
    f,gs,L=glyphs(k,s,track); p=SVGPathPen(gs,ntos=lambda v:('%.2f'%v).rstrip('0').rstrip('.'))
    for g,x in L:
        a=(1,0,0,1,x,0)
        q=TransformPen(p,t)
        if each: gs[g].draw(TransformPen(q,each(x,gs[g].width)))
        else: gs[g].draw(TransformPen(q,a))
    return p.getCommands()
def bounds(k,s,track=0):
    f,gs,L=glyphs(k,s,track); b=BoundsPen(gs)
    for g,x in L: gs[g].draw(TransformPen(b,(1,0,0,1,x,0)))
    return b.bounds
def text(k,s,w,h,fill='#0b0b0d',track=0,shear=0,x=0,y=0,extra=''):
    """Text fitted exactly to the box w x h (mm) at x, y (top-left)."""
    x0,y0,x1,y1=bounds(k,s,track); W=x1-x0+shear*(y1-y0); sx=w/W; sy=h/(y1-y0)
    t=(sx,0,shear*sx,-sy,x-x0*sx-shear*y0*sx,y+y1*sy)
    return f'<path d="{path(k,s,track,t)}" fill="{fill}" {extra}/>'
def arch(k,s,w,h,rise,fill,track=0.02,x=0,y=0):
    """Arched lettering (Jim Beam): centre letters taller, baseline curved."""
    x0,y0,x1,y1=bounds(k,s,track); sx=w/(x1-x0); H=y1-y0; sy=(h-rise)/H
    def each(gx,gw):
        u=((gx+gw/2-x0)/(x1-x0)-.5)*2; lift=rise*(1-u*u); slope=-2*u*rise*2/w*sx
        return (1,slope/sy*1.0,0,1,gx,(lift/sy)-slope/sy*(gw/2))
    f,gs,L=glyphs(k,s,track); t=(sx,0,0,-sy,x-x0*sx,y+h+y0*sy)
    return f'<path d="{path(k,s,track,t,each)}" fill="{fill}"/>'
def g(inner,t='',a=''): return f'<g{" transform=%r"%t if t else ""}{" "+a if a else ""}>{inner}</g>'.replace("'",'"')
def poly(p,fill,extra=''): return '<polygon points="'+' '.join('%.1f,%.1f'%q for q in p)+f'" fill="{fill}" {extra}/>'
def line(p,stroke,w,extra=''): return '<polyline points="'+' '.join('%.1f,%.1f'%q for q in p)+f'" fill="none" stroke="{stroke}" stroke-width="{w:.2f}" {extra}/>'

K='#0b0b0d'
def crest(w,h,ink=K):
    """Cadillac crest outline and plaid; traced from the fin crest in reveal_graphic_detail.jpg (461 x 177 px)."""
    sx,sy=w/461,h/177; P=lambda q:[((x-121)*sx,(y-142)*sy) for x,y in q]
    o=line(P([(140,148),(563,150),(540,204),(531,262),(520,273),(350,312),(194,269),(177,258),(168,205),(140,148)]),ink,11*min(sx,sy)*1.15,'stroke-linejoin="miter"')
    R=[(178,165,172,6),(178,171,38,14),(340,171,10,14),(354,166,66,26),(422,174,112,12),(182,204,40,18),(222,204,128,6),(340,210,10,12),(354,206,66,8),(424,197,100,26),(187,227,94,28),(285,234,66,10),(354,228,164,5),(480,233,36,13),(354,241,126,6),(195,266,86,7),(285,258,66,12)]
    o+=''.join(f'<rect x="{(x-121)*sx:.1f}" y="{(y-142)*sy:.1f}" width="{a*sx:.1f}" height="{b*sy:.1f}" fill="{ink}"/>' for x,y,a,b in R)
    return o+poly(P([(285,270),(350,270),(350,301),(285,286)]),ink)+poly(P([(354,272),(506,268),(506,262),(354,266)]),ink)+poly(P([(354,300),(354,292),(470,268),(500,268)]),ink)
# TWG AI wordmark, traced from the calibrated pure-side photo (late_season_side_left_21491.jpg) with race_11_left_high.jpg for the curves.
# Trace space: 0.5 mm per unit on the sidepod, x = 1550 + u/2, z = 570 - v/2. The mark sits rotated 13.2 degrees there.
TWG_P=('M105,45L330,95L272,425C272,437 280,447 290,454L138,417C152,414 161,409 165,396L222,74C168,62 110,90 62,157Z'
 'M362,102L552,147C525,145 511,155 515,182L562,383L650,270L655,284L492,498L401,160C395,135 385,112 362,102Z'
 'M598,158L785,205C757,203 746,215 750,245L784,415L824,362L828,384L712,547L650,270L640,212C636,186 622,168 598,158Z'
 'M1155,292L1168,385C1142,318 1085,268 1015,268C985,270 968,302 955,352C940,420 930,490 928,530C930,570 945,592 965,598C1000,607 1030,603 1043,598L1068,482C1070,466 1064,452 1052,443L1200,472C1181,476 1172,482 1168,496L1142,598C1090,612 1010,615 960,600C880,580 820,530 820,432C820,400 827,376 838,350C868,290 920,254 985,258C1040,262 1085,281 1118,292Z')
AI_P=('M1285,318L1550,375L1622,478L1365,678L1215,390Z' 'M1303,343L1255,400L1275,432L1318,385L1382,485L1328,532L1350,567L1539,410L1542,398Z' 'M1350,385L1410,460L1475,410Z' 'M1565,435L1358,598L1378,632L1583,465Z')
def _fit(d,w,h,ink,rule=''):
    """Turn a trace level (rotate -13.2 degrees) and fit its true bounds to the box w x h."""
    import re
    c,s=math.cos(math.radians(-13.2)),math.sin(math.radians(-13.2)); q=[(x*c-y*s,x*s+y*c) for x,y in ((float(a),float(b)) for a,b in re.findall(r'(-?[\d.]+),(-?[\d.]+)',d))]
    x0,x1,y0,y1=min(p[0] for p in q),max(p[0] for p in q),min(p[1] for p in q),max(p[1] for p in q)
    return f'<path d="{d}" fill="{ink}"{rule} transform="translate({-x0*w/(x1-x0):.3f} {-y0*h/(y1-y0):.3f}) scale({w/(x1-x0):.5f} {h/(y1-y0):.5f}) rotate(-13.2)"/>'
def twg(w,h,ink=K): return _fit(TWG_P,w,h,ink)
def diamond(w,h,ink=K,gem=None):
    """TWG AI diamond, box w x h. gem = stroke colour for the nose version (yellow strokes on black)."""
    return (poly([(w*.14,h*.08),(w*.84,h*.08),(w*.95,h*.4),(w*.5,h*.93),(w*.06,h*.36)],gem) if gem else '')+_fit(AI_P,w,h,ink,' fill-rule="evenodd"')
def twgai(w,h,ink=K,gem=None): return twg(w*.735,h,ink)+g(diamond(w*.24,h*.93,ink,gem),f'translate({w*.757:.1f} {h*.02:.1f})')
def twg_side(ink=K): return f'<path d="{TWG_P}" fill="{ink}"/><path d="{AI_P}" fill="{ink}" fill-rule="evenodd"/>'
# Core Scientific: squared techno lettering drawn as strokes (unit box 0..1), hexagon with split sides
_CS={'C':(1,['1,0 .12,0 0,.16 0,.84 .12,1 1,1']),'O':(1,['.12,0 .88,0 1,.16 1,.84 .88,1 .12,1 0,.84 0,.16 .12,0']),'R':(1,['0,1 0,0 .88,0 1,.14 1,.46 .88,.62 0,.62','.55,.62 1,1']),'E':(1,['1,0 0,0 0,1 1,1','0,.5 .92,.5']),
'S':(1,['1,0 .1,0 0,.13 0,.38 .1,.5 .9,.5 1,.62 1,.87 .9,1 0,1']),'I':(.01,['0,0 0,1']),'N':(1,['0,1 0,0 1,1 1,0']),'T':(1,['0,0 1,0','.5,0 .5,1']),'F':(1,['1,0 0,0 0,1','0,.5 .92,.5']),' ':(.35,[])}
def core(w,h,ink=K,paper='#eef0f5'):
    s=w/1392; o=''; sw=32*s; P=lambda q:' '.join(f'{x*s:.2f},{y*s:.2f}' for x,y in q)
    o+=f'<polyline points="{P([(16,94),(70,13),(176,13),(224,94)])}" fill="none" stroke="{ink}" stroke-width="{sw:.2f}"/><polyline points="{P([(16,112),(70,190),(176,190),(224,112)])}" fill="none" stroke="{ink}" stroke-width="{sw:.2f}"/>'
    c=lambda r:[(120+r*math.cos(math.radians(60*k+30)),101+r*math.sin(math.radians(60*k+30))) for k in range(6)]
    o+=poly([(x*s,y*s) for x,y in c(46)],ink)+''.join(line([(120*s,101*s),(c(48)[k][0]*s,c(48)[k][1]*s)],paper,7*s) for k in (0,2,4))
    x=278.; t=19.; lw=60; gap=28; word='CORE SCIENTIFIC'; k=(1392-278)/sum(lw*_CS[ch][0]+gap for ch in word)
    for ch in word:
        a,pp=_CS[ch]
        for q in pp: o+='<polyline points="'+' '.join(f'{(x+7+float(u.split(",")[0])*lw*k)*s:.2f},{(68+float(u.split(",")[1])*55)*s:.2f}' for u in q.split())+f'" fill="none" stroke="{ink}" stroke-width="{t*s:.2f}"/>'
        x+=(lw*a+gap)*k
    return o
def frontieras(w,h,ink=K,paper='#eef0f5'):
    d=h; r=d/2
    m=f'<circle cx="{r:.1f}" cy="{r:.1f}" r="{r:.1f}" fill="{ink}"/>'+line([(d*.24,d*.36),(d*.36,d*.27),(d*.74,d*.27)],paper,d*.1)+line([(d*.40,d*.52),(d*.68,d*.52)],paper,d*.1)+line([(d*.40,d*.30),(d*.40,d*.80)],paper,d*.1)
    return m+text('optima','FRONTIERAS',w-d*1.22,h*.62,ink,.03,x=d*1.22,y=h*.19)
def ifs(w,h,ink=K):
    r=h*.5; o=''
    for i in range(24):
        a=math.radians(i*15); b=a+.55
        p=[(r+r*math.cos(a-.085),r+r*math.sin(a-.085)),(r+r*math.cos(a+.085),r+r*math.sin(a+.085)),(r+r*.36*math.cos(b+.07),r+r*.36*math.sin(b+.07)),(r+r*.36*math.cos(b-.07),r+r*.36*math.sin(b-.07))]
        o+=poly(p,ink)
    return o+text('hel','IFS',w-h*1.12,h*.92,ink,-.01,x=h*1.12,y=h*.04)
def threeM(w,h,ink=K): return text('helblk','3M',w,h,ink,-.03,extra=f'stroke="{ink}" stroke-width="{h*.03:.2f}"')
_JB = [('J',34,.60),('I',15,.45),('M',37,.45),(None,7,0),('B',33,.58),('E',24,.45),('A',29,.45),('M',38,.45)]      # letter, width, height / block height: read from the floor board in race_11_rear34_left.jpg
def jimbeam(w,h,ink='#ffffff',rosette=True,paper=K):
    """Heavy slab letters on an arch, tall J and B, with the ribbon rosette under it."""
    H=h*.52 if rosette else h; k=w/sum(q[1] for q in _JB); x=0; t=''; rise=H*(.34 if rosette else .2)
    for ch,lw,lh in _JB:
        if ch:
            lh=lh*H*(1 if rosette else 1.28); u=((x+lw*k/2)/w-.5)*2; sl=-2*u*rise*2/w; y=H-rise*(1-u*u)+(H*.05 if ch=='J' else 0)
            t+=g(text('rock',ch,lw*k-1.2*k,lh,ink,extra=f'stroke="{ink}" stroke-width="{H*.018:.2f}"'),f'matrix(1 {-sl:.4f} 0 1 {x:.2f} {y-lh+sl*lw*k/2:.2f})')
        x+=lw*k
    if not rosette: return t
    r=min(.17*w,.205*h); cx,cy=w/2,h*.65; o=''.join(f'<circle cx="{cx+r*.86*math.cos(i*math.pi/7):.1f}" cy="{cy+r*.86*math.sin(i*math.pi/7):.1f}" r="{r*.24:.1f}" fill="{ink}"/>' for i in range(14))
    o+=poly([(cx-r*.75,cy+r*.7),(cx-r*.1,cy+r*.9),(cx-r*.3,cy+r*1.7),(cx-r*.52,cy+r*1.38),(cx-r*.9,cy+r*1.5)],ink)+poly([(cx+r*.75,cy+r*.7),(cx+r*.1,cy+r*.9),(cx+r*.3,cy+r*1.7),(cx+r*.52,cy+r*1.38),(cx+r*.9,cy+r*1.5)],ink)
    o+=f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r*.92:.1f}" fill="{ink}"/>'+''.join(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r*q:.1f}" fill="none" stroke="{paper}" stroke-width="{r*z:.2f}"{e}/>' for q,z,e in ((.84,.045,''),(.68,.09,f' stroke-dasharray="{r*.1:.2f} {r*.07:.2f}"'),(.5,.045,'')))
    return t+o+text('rock','B',r*.42,r*.52,paper,x=cx-r*.21,y=cy-r*.26)
def claro(w,h,ink='#ffffff'):
    s=h*.085
    return text('round','Clar',w*.60,h*.72,ink,x=0,y=h*.28)+f'<circle cx="{w*.725:.1f}" cy="{h*.735:.1f}" r="{h*.215:.1f}" fill="none" stroke="{ink}" stroke-width="{h*.115:.1f}"/>'+line([(w*.70,h*.36),(w*.68,0)],ink,s)+line([(w*.79,h*.42),(w*.89,h*.10)],ink,s)+line([(w*.86,h*.62),(w,h*.60)],ink,s)
def script(w,h,fill,extra=''): return text('snell','Cadillac',w,h,fill,-.02,extra=extra)
def fia(w,ink='#ffffff',paper='#15171a'):
    h=w*.62; o=f'<ellipse cx="{w/2}" cy="{h/2}" rx="{w/2-w*.02}" ry="{h/2-w*.02}" fill="none" stroke="{ink}" stroke-width="{w*.035:.1f}" stroke-dasharray="{w*.03:.1f} {w*.012:.1f}"/><ellipse cx="{w/2}" cy="{h/2}" rx="{w*.42}" ry="{h*.4}" fill="none" stroke="{ink}" stroke-width="{w*.012:.1f}"/>'
    return o+text('hel','FIA',w*.72,h*.42,ink,x=w*.14,y=h*.29,shear=.12,extra=f'stroke="{paper}" stroke-width="{w*.012:.1f}"')
def gm(s,ink='#ffffff'): return f'<rect x="{s*.05:.1f}" y="{s*.05:.1f}" width="{s*.9:.1f}" height="{s*.9:.1f}" rx="{s*.18:.1f}" fill="none" stroke="{ink}" stroke-width="{s*.08:.1f}"/>'+text('avd','gm',s*.62,s*.34,ink,x=s*.19,y=s*.3)+f'<rect x="{s*.45:.1f}" y="{s*.72:.1f}" width="{s*.36:.1f}" height="{s*.06:.1f}" fill="{ink}"/>'
def twggm(w,h,ink='#ffffff',paper='#15171a'):
    a=w*.42; return f'<rect width="{a:.1f}" height="{h*.72:.1f}" fill="{ink}"/>'+text('didone','TWG',a*.8,h*.42,paper,x=a*.1,y=h*.15)+text('avd','MOTORSPORTS',a,h*.15,ink,x=0,y=h*.84)+f'<rect x="{w*.51:.1f}" y="0" width="{h*.04:.1f}" height="{h*.95:.1f}" fill="{ink}"/>'+g(gm(h,ink),f'translate({w-h:.1f} 0)')
def pirelli(w,h,ink=K):
    return f'<path d="M0 0H{w*.965:.1f}Q{w:.1f} {h*.02:.1f} {w:.1f} {h*.17:.1f}T{w*.965:.1f} {h*.33:.1f}H{w*.115:.1f}V{h:.1f}H0Z" fill="{ink}"/><rect x="{w*.115:.1f}" y="{h*.13:.1f}" width="{w*.84:.1f}" height="{h*.08:.1f}" rx="{h*.03:.1f}" fill="#eef0f5"/>'+text('rock','IRELLI',w*.84,h*.58,ink,.05,x=w*.145,y=h*.42)
def gainbridge(w,h,ink=K): return poly([(0,0),(h*.55,0),(h*1.15,h*.5),(h*.55,h),(0,h),(h*.5,h*.5)],ink)+text('avc','GAINBRIDGE',w-h*1.5,h,ink,.05,x=h*1.5)
def tenneco(w,h,ink=K): return text('hel','TEN',w*.44,h,ink,.02,.22)+text('helm','NECO',w*.57,h,ink,.02,.22,x=w*.43)
def tommy(w,h):
    b=h*.23; n='#14204a'; r=f'<rect width="{w}" height="{h}" fill="#ffffff"/><rect x="{w/2}" y="{b:.1f}" width="{w/2}" height="{h-2*b:.1f}" fill="#e2131a"/><rect width="{w}" height="{b:.1f}" fill="{n}"/><rect y="{h-b:.1f}" width="{w}" height="{b:.1f}" fill="{n}"/>'
    return r+text('fut','TOMMY',w*.86,b*.55,'#ffffff',.35,x=w*.07,y=b*.22)+text('fut','HILFIGER',w*.88,b*.55,'#ffffff',.22,x=w*.06,y=h-b*.77)
def ecircle(w,h,c='#d3121f'): return f'<ellipse cx="{w/2}" cy="{h/2}" rx="{w*.46:.1f}" ry="{h*.46:.1f}" fill="none" stroke="{c}" stroke-width="{h*.06:.1f}"/>'+text('hel','E',w*.34,h*.52,c,shear=.15,x=w*.31,y=h*.24)
def telcel(w,h,ink=K): return text('avd','telcel',w,h,ink,.0,.22)
def cadillac(w,h,ink=K): return text('avr','CADILLAC',w,h,ink,.30)
def sticker(d):
    """Round battery isolator and fire sticker, from the high race photo: white left, red top right, yellow bottom."""
    rect = lambda x, y, w, h, c: f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" fill="{c}"/>'
    r = d/2; P = lambda t, q=1: (r + r*q*math.cos(math.radians(t)), r + r*q*math.sin(math.radians(t))); c = (r*.96, r*.98); sec = lambda a, b, col: poly([c] + [P(t) for t in range(a, b+1, 4)], col)
    return f'<circle cx="{r}" cy="{r}" r="{r}" fill="#f4f5f6"/>' + sec(-128, 0, '#e3151c') + sec(0, 120, '#ffd800') + f'<circle cx="{r*.56}" cy="{r}" r="{r*.27}" fill="#1c1d20"/><circle cx="{r*1.12}" cy="{r*.74}" r="{r*.19}" fill="#eaf2ff"/><circle cx="{r*1.12}" cy="{r*.74}" r="{r*.12}" fill="#2f7fe0"/><circle cx="{r*1.18}" cy="{r*1.26}" r="{r*.17}" fill="#1c1d20"/>' + rect(r*1.54, r*.66, r*.3, r*.09, '#fff') + rect(r*1.645, r*.55, r*.09, r*.31, '#fff') + text('avb', 'N', r*.2, r*.22, '#d2141c', x=r*.42, y=r*.5) + poly([(r*.72, r*1.62), (r*1.04, r*1.62), (r*.88, r*1.34)], 'none', f'stroke="#1c1d20" stroke-width="{r*.05:.1f}"') + f'<circle cx="{r}" cy="{r}" r="{r}" fill="none" stroke="#5c6068" stroke-width="1"/>'

def star(cx,cy,r,fill='#ffffff',rot=-90): return poly([(cx+(r if i%2==0 else r*.4)*math.cos(math.radians(rot+36*i)),cy+(r if i%2==0 else r*.4)*math.sin(math.radians(rot+36*i))) for i in range(10)],fill)

# ---------- iridescent circuit graphic ----------
GRAD='<radialGradient id="b_%s"><stop offset="0" stop-color="%s" stop-opacity="1"/><stop offset=".45" stop-color="%s" stop-opacity=".62"/><stop offset="1" stop-color="%s" stop-opacity="0"/></radialGradient>'
COL={'mag':'#e0218a','pink':'#f58fc8','vio':'#7a3fd0','blue':'#3a63d8','cyan':'#5cc6e8','amb':'#ffb84a','yel':'#f3ee5a','wht':'#ffffff','ink':'#2a1c4a','ice':'#d3e2f0','haze':'#93a3b6'}
DEFS=''.join(GRAD%(k,c,c,c) for k,c in COL.items())
def blob(c,x,y,rx,ry,o=1,rot=0): return f'<ellipse cx="{x:.1f}" cy="{y:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" fill="url(#b_{c})" opacity="{o:.2f}"{f" transform=%srotate({rot:.1f} {x:.1f} {y:.1f})%s"%(chr(34),chr(34)) if rot else ""}/>'
def circuit(w,h,seed,axis=.5,density=1.0,unit=5.5,palette='full',flare=True):
    """Graphic in a w x h box, flowing along x (mm). Read from reveal_graphic_detail.jpg and race_11_left_high.jpg: grey-blue haze,
    two rows of magenta blocks with fine dark lines either side of a white light streak, blue chips above, dense light buses at
    5.5 mm pitch with 45-degree bends, prism arcs at the front, amber glints, violet tail. Everything fades out at the box edge."""
    R=random.Random(seed); u=unit; o=[]; ay=h*axis; K=.45 if palette=='soft' else 1; area=w*h/(1290*470)*density
    def env(x,y,p=1.3): return max(0,1-(abs(x/w-.52)/.5)**2.2)*max(0,1-(abs(y-ay)/(h*.56))**2)**p
    o.append(blob('haze',w*.5,ay-h*.18,w*.52,h*.42,.55*K)+blob('ice',w*.5,ay,w*.56,h*.56,.8))
    o.append(blob('vio',w*.80,ay+h*.02,w*.24,h*.24,.75*K)+blob('blue',w*.88,ay+h*.05,w*.14,h*.12,.5*K)+blob('pink',w*.42,ay+h*.10,w*.34,h*.30,.95*K)+blob('mag',w*.52,ay-h*.10,w*.30,h*.12,.7*K)+blob('blue',w*.42,ay-h*.24,w*.17,h*.13,.55*K)+blob('vio',w*.46,ay-h*.16,w*.26,h*.15,.5*K)+blob('amb',w*.13,ay+h*.06,w*.10,h*.13,.55*K)+blob('yel',w*.28,ay+h*.26,w*.13,h*.07,.55*K)+blob('amb',w*.56,ay-h*.20,w*.10,h*.05,.6*K)+blob('yel',w*.62,ay+h*.18,w*.10,h*.05,.5*K))
    rect=lambda x,y,a,b,c,op: o.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{a:.1f}" height="{b:.1f}" fill="{c}" opacity="{op:.2f}"/>') if op>.05 else None
    for band,th,op in ((-.135,.085,.95),(-.06,.05,.7),(.075,.06,.65),(.155,.09,.85)):     # rows of blocks
        for row in range(max(1,int(h*th/(u*1.1)))):
            y=ay+h*(band-th/2)+row*u*1.1; x=w*R.uniform(.16,.26)
            while x<w*.86:
                a=u*R.choice([1,2,3,5,8,13]); e=env(x+a/2,y,.7)*op*K
                if R.random()<.72: rect(x,y,a,u*R.choice([.5,.9,1.05,1.05]),R.choices(['#e0218a','#f03fa0','#f58fc8','#8a1a6a','#4a1240','#7a3fd0','#ffd9ee'],[6,4,4,2.2,1.6,2,2])[0],e*R.uniform(.5,1))
                x+=a+u*R.choice([0,.3,.3,1,4])
    for _ in range(int(60*area)):                                                          # blue and ink chips above the core
        x,y=w*R.gauss(.42,.11),ay-h*abs(R.gauss(.20,.07)); rect(x,y,u*R.uniform(1,9),u*R.choice([.4,.6,1,2]),R.choice(['#3a63d8','#5a86e8','#2b2c62','#7a3fd0','#8fb4f0']),env(x,y)*R.uniform(.35,.8)*K)
    for _ in range(int(150*area)):                                                         # fine dark lines and ticks
        x,y=w*R.uniform(.14,.84),ay+h*R.gauss(0,.13); rect(x,y,u*R.uniform(4,26),u*.16,R.choice(['#2a1030','#4a1240','#2b2c62']),env(x,y)*.75*K)
    for _ in range(int(70*area)):
        x,y=w*R.uniform(.2,.8),ay+h*R.gauss(0,.13)
        for i in range(R.randint(3,9)): rect(x+i*u*.55,y,u*.2,u*R.uniform(.7,1.6),R.choice(['#2a1030','#ffffff']),env(x,y)*.7*K)
    for _ in range(int(18*area)):                                                          # soft white sheets inside the streak
        x,y=w*R.uniform(.15,.8),ay+h*R.gauss(.02,.05); o.append(blob('wht',x,y,w*R.uniform(.08,.26),u*R.uniform(.6,2.6),env(x,y)*.95))
    o.append(blob('wht',w*.52,ay+h*.02,w*.40,h*.055,1)+blob('wht',w*.30,ay+h*.03,w*.24,h*.035,.9))
    for _ in range(int(175*area)):                                                         # buses
        x,y=w*R.uniform(.02,.88),ay+h*R.gauss(0,.27)
        if not 0<y<h: continue
        e=env(x+u*8,y,.6)
        if e<.12: continue
        n=R.choice([1,2,3,4,5,7]); st=u*R.choice([.62,.8,1]); sg=1 if y<ay else -1; sg=sg if R.random()<.6 else -sg; seg=[u*R.uniform(3,16),u*R.uniform(1.5,7),u*R.uniform(2,12),u*R.uniform(1.5,5),u*R.uniform(3,20)]
        c=R.choices(['#ffffff','#efe2ff','#d4e4ff','#ffd9ee','#a893e6','#7f8fd8'],[8,2,2,2,1.6,1])[0]; back=R.random()<.45
        for i in range(n):
            yy=y+i*st; k=i*st*.414*sg; q=[(x+u*R.uniform(0,2),yy),(x+seg[0]-k,yy),(x+seg[0]+seg[1]-k,yy+sg*seg[1])]; q.append((x+seg[0]+seg[1]+seg[2]+(k if back else 0),q[-1][1]))
            if back: q+=[(q[-1][0]+seg[3],q[-1][1]-sg*seg[3]),(q[-1][0]+seg[3]+seg[4],q[-1][1]-sg*seg[3])]
            o.append(line(q,c,u*.24,f'opacity="{min(1,e*1.5):.2f}"'))
            if R.random()<.3: o.append(f'<circle cx="{q[-1][0]+u*.4:.1f}" cy="{q[-1][1]:.1f}" r="{u*.36:.2f}" fill="none" stroke="{c}" stroke-width="{u*.2:.2f}" opacity="{min(1,e*1.3):.2f}"/>')
    for _ in range(int(34*area)):                                                          # long thin streaks
        x,y=w*R.uniform(.15,.9),ay+h*R.gauss(0,.16); o.append(blob('wht',x,y,w*R.uniform(.05,.2),u*R.uniform(.2,.5),env(x,y,.5)))
    if flare:
        for x0,y0,x1,y1,x2,y2 in ((.10,-.04,.16,.18,.33,.36),(.17,.02,.22,.18,.32,.27),(.36,-.44,.40,-.36,.36,-.28)):
            for j,c in enumerate(('#ff6a5a','#ffb84a','#f6f07a','#9be8b0','#8ab4ff')):
                d=j*u*.75; o.append(f'<path d="M{w*x0+d:.1f} {ay+h*y0:.1f}Q{w*x1+d:.1f} {ay+h*y1:.1f} {w*x2+d:.1f} {ay+h*y2:.1f}" fill="none" stroke="{c}" stroke-width="{u*.85:.2f}" opacity=".30"/>')
    return ''.join(o)
