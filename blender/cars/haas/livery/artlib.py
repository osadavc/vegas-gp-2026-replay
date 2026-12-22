"""Vector art helpers for the Red Bull livery. Art = list of (fill, shapely geometry, opacity) with v UP; everything is outlined, so no fonts are needed to use the SVGs."""
import numpy as np
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union, transform
from shapely import affinity as AF
from fontTools.ttLib import TTFont, TTCollection
from fontTools.pens.recordingPen import DecomposingRecordingPen
SUP='/System/Library/Fonts/Supplemental/'; SYS='/System/Library/Fonts/'
FONTS=dict(futura=(SUP+'Futura.ttc','Bold'),futcond=(SUP+'Futura.ttc','Condensed ExtraBold'),arialblk=(SUP+'Arial Black.ttf',None),arialb=(SUP+'Arial Bold.ttf',None),
 round=(SUP+'Arial Rounded Bold.ttf',None),opt=(SYS+'Optima.ttc','Bold'),avn=(SYS+'Avenir Next.ttc','Bold'),avnh=(SYS+'Avenir Next.ttc','Heavy'),avnm=(SYS+'Avenir Next.ttc','Medium'),avnd=(SYS+'Avenir Next.ttc','Demi Bold'),
 helv=(SYS+'HelveticaNeue.ttc','Bold'),helvm=(SYS+'HelveticaNeue.ttc','Medium'),bask=(SUP+'Baskerville.ttc','SemiBold'),rock=(SUP+'Rockwell.ttc','Bold'),snell=(SUP+'SnellRoundhand.ttc','Black'),brush=(SUP+'Brush Script.ttf',None),
 din=(SUP+'DIN Condensed Bold.ttf',None),avc=(SYS+'Avenir Next Condensed.ttc','Bold'))
_f={}
def font(k):
    if k in _f: return _f[k]
    p,sub=FONTS[k]
    if p.endswith('.ttc'):
        c=TTCollection(p); names=[f['name'].getDebugName(17) or f['name'].getDebugName(2) or '' for f in c.fonts]
        i=next((i for i,n in enumerate(names) if n==sub),None)
        if i is None: i=next((i for i,n in enumerate(names) if sub.split()[0].lower() in n.lower()),0)
        F=c.fonts[i]
    else: F=TTFont(p)
    u=F['head'].unitsPerEm; cap=getattr(F['OS/2'],'sCapHeight',0) or .71*u
    _f[k]=(F.getGlyphSet(),F.getBestCmap(),u,cap/u); return _f[k]
def _bez(P,n=8):
    t=np.linspace(0,1,n+1)[1:,None]; P=[np.array(p,float) for p in P]
    return (1-t)**2*P[0]+2*t*(1-t)*P[1]+t*t*P[2] if len(P)==3 else (1-t)**3*P[0]+3*t*(1-t)**2*P[1]+3*t*t*(1-t)*P[2]+t**3*P[3]
def _rings(gs,g):
    pen=DecomposingRecordingPen(gs); gs[g].draw(pen); out=[]; cur=[]
    for op,a in pen.value:
        if op=='moveTo': cur=[a[0]]
        elif op=='lineTo': cur.append(a[0])
        elif op=='qCurveTo':
            pts=list(a)
            if pts[-1] is None: pts=pts[:-1]; pts.append(pts[0]); cur=cur or [pts[-1]]
            for i in range(len(pts)-1):
                c=pts[i]; e=pts[i+1] if i==len(pts)-2 else ((pts[i][0]+pts[i+1][0])/2,(pts[i][1]+pts[i+1][1])/2)
                cur+=[tuple(q) for q in _bez([cur[-1],c,e])]
        elif op=='curveTo': cur+=[tuple(q) for q in _bez([cur[-1],*a])]
        elif op in('closePath','endPath'):
            if len(cur)>2: out.append(cur)
            cur=[]
    return out
def xor(rings):
    g=Polygon()
    for r in rings: g=g.symmetric_difference(Polygon(r).buffer(0))
    return g
def text(s,k,h=1.,track=0.,slant=0.,wide=1.):
    """Text outline with cap height h, baseline on v=0, from u=0."""
    gs,cm,u,cap=font(k); x=0; gg=[]
    for ch in s:
        g=cm.get(ord(ch))
        if g is None: x+=.3*u; continue
        r=_rings(gs,g)
        if r: gg.append(AF.translate(xor(r),x,0))
        x+=gs[g].width+track*u
    G=unary_union(gg) if gg else Polygon(); s0=h/(cap*u); G=AF.scale(G,s0*wide,s0,origin=(0,0))
    return AF.skew(G,xs=slant,origin=(0,0)) if slant else G
def _pill(x0,x1,r=.415,open_=False,n=16):
    L=[(x0+r+r*np.cos(t),.5+r*np.sin(t)) for t in np.linspace(np.pi/2,3*np.pi/2,n)]
    if open_: return [(x1,.5+r)]+L+[(x1,.5-r)]
    return L+[(x1-r+r*np.cos(t),.5+r*np.sin(t)) for t in np.linspace(-np.pi/2,np.pi/2,n)]+[L[0]]
def oracle(sw=.17):
    """ORACLE wordmark, 1 high, 8.68 wide, drawn from its geometry (monoline strokes)."""
    c=sw/2; B=box(0,0,99,1); S=lambda P,j=2:LineString(P).buffer(c,cap_style=2,join_style=j,mitre_limit=4); g=[S(_pill(c,1.62-c),1)]
    x=1.76; b=np.linspace(np.pi/2,-np.pi/2,14)
    g+=[S([(x+c,0),(x+c,1-c),(x+1.0,1-c)]+[(x+1.0+.27*np.cos(t),1-c-.27+.27*np.sin(t)) for t in b]+[(x+.42,1-c-.54)]),S([(x+.44,.44),(x+1.30,-.1)]).intersection(B)]
    x=3.10; g+=[S([(x-.02,-.1),(x+.68,1-c),(x+1.40,-.1)],1).intersection(B),S([(x+.56,.25),(x+1.14,.25)])]
    x=4.52; g.append(S(_pill(x+c,x+1.42,open_=True)))
    x=6.02; g.append(S([(x+c,1),(x+c,c),(x+1.18,c)],1).intersection(B))
    x=7.26; g+=[S(_pill(x+c,x+1.42,open_=True)),S([(x+c,.5),(x+1.36,.5)])]
    return unary_union([q.buffer(0) for q in g])
def crv(P,closed=True,n=6):
    P=np.array(P,float); N=len(P); out=[]
    for i in range(N if closed else N-1):
        p0,p1,p2,p3=(P[(i-1)%N],P[i],P[(i+1)%N],P[(i+2)%N]) if closed else (P[max(i-1,0)],P[i],P[i+1],P[min(i+2,N-1)])
        for t in np.linspace(0,1,n,endpoint=False): out.append(.5*(2*p1+(p2-p0)*t+(2*p0-5*p1+4*p2-p3)*t*t+(3*p1-p0-3*p2+p3)*t**3))
    if not closed: out.append(P[-1])
    return np.array(out)
def poly(P): return Polygon(P).buffer(0)
def smooth(P,n=6): return Polygon(crv(P,n=n)).buffer(0)
def ellipse(cx,cy,a,b): return AF.scale(Point(cx,cy).buffer(1,quad_segs=24),a,b)
class Art(list):
    def __add__(s,o): return Art(list(s)+list(o))
    def add(s,fill,g,op=1.):
        if g is not None and not g.is_empty: s.append((fill,g,op))
        return s
    def bounds(s): b=np.array([g.bounds for _,g,_ in s]); return b[:,0].min(),b[:,1].min(),b[:,2].max(),b[:,3].max()
    def map(s,f):
        a,b,c,d=s.bounds(); st=max(c-a,d-b)/200 or 1; return Art((k,transform(lambda x,y,z=None:f(np.asarray(x,float),np.asarray(y,float)),g.segmentize(st)).buffer(0),o) for k,g,o in s)
    def place(s,x0,y0,x1,y1):
        """stretch to a box; x0 > x1 is NOT a mirror, use to()"""
        a,b,c,d=s.bounds(); return s.map(lambda x,y:((x-a)/(c-a)*(x1-x0)+x0,(y-b)/(d-b)*(y1-y0)+y0))
    def at(s,cx,cy,w=None,h=None,rot=0):
        """centre on (cx, cy) at width w or height h, keeping proportions"""
        a,b,c,d=s.bounds(); k=(w/(c-a)) if w else h/(d-b); kh=(h/(d-b)) if (w and h) else k; t=np.radians(rot); C,S=np.cos(t),np.sin(t)
        def f(x,y): X=(x-(a+c)/2)*k; Y=(y-(b+d)/2)*kh; return cx+C*X-S*Y,cy+S*X+C*Y
        return s.map(f)
    def along(s,base,h,lean=1.):
        """bend along a baseline polyline [(u,v)..]; the art's height becomes h, its width the baseline length"""
        a,b,c,d=s.bounds(); P=crv(base,False,20); L=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))]; T=np.gradient(P,axis=0); T/=np.hypot(*T.T)[:,None]
        def f(x,y):
            t=(x-a)/(c-a)*L[-1]; v=(y-b)/(d-b)*h; px,py=np.interp(t,L,P[:,0]),np.interp(t,L,P[:,1]); tx,ty=np.interp(t,L,T[:,0]),np.interp(t,L,T[:,1]); return px-ty*v*lean,py+tx*v
        return s.map(f)
    def clip(s,G): return Art((c,g.intersection(G),o) for c,g,o in s if not g.intersection(G).is_empty)
    def off(s,dx,dy): return Art((c,AF.translate(g,dx,dy),o) for c,g,o in s)
def _path(g,dp):
    d=[]
    for q in getattr(g,'geoms',[g]):
        if q.geom_type!='Polygon' or q.is_empty: continue
        for r in [q.exterior,*q.interiors]: d.append('M'+' '.join(f'{x:.{dp}f},{y:.{dp}f}' for x,y in list(r.coords)[:-1])+'Z')
    return ''.join(d)
def svg(fn,layers,view,note,dp=1,tol=.12):
    """layers = [(name, Art, driver or None)], v up; view = (u0, v0, u1, v1); SVG y = -v."""
    u0,v0,u1,v1=view; o=[f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{u0} {-v1} {u1-u0} {v1-v0}" width="{u1-u0}" height="{v1-v0}">',f'<!-- {note} -->']
    for name,A,drv in layers:
        o.append(f'<g id="{name}"'+(f' data-driver="{drv}"' if drv else '')+'>')
        for c,g,op in A:
            d=_path(transform(lambda x,y,z=None:(x,-np.asarray(y)),g.simplify(tol)),dp)
            if d: o.append(f'<path fill="{c}"'+(f' fill-opacity="{op}"' if op<1 else '')+f' fill-rule="evenodd" d="{d}"/>')
        o.append('</g>')
    o.append('</svg>'); open(fn,'w').write('\n'.join(o))
