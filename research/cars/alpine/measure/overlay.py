"""overlay.py out.jpg photo_dir cam x0,y0,x1,y1 scale : draws spec.json curves on a photo through its solved camera."""
import sys,os,json,numpy as np
from PIL import Image,ImageDraw
from cam import get,H
A=json.load(open(os.path.join(H,'..','spec.json'))); v=lambda d:d['value']
out,d,c=sys.argv[1:4]; x0,y0,x1,y1=map(int,sys.argv[4].split(',')); s=float(sys.argv[5])
cam=get(c); im=Image.open(os.path.join(d,json.load(open(os.path.join(H,'cams.json')))[c]['file'])).convert('RGB').crop((x0,y0,x1,y1)).resize((int((x1-x0)*s),int((y1-y0)*s)),3); D=ImageDraw.Draw(im)
def L(P,col,close=False):
    q=[tuple(p) for p in (cam.proj(np.array(P,float))-[x0,y0])*s]; D.line(q+(q[:1] if close else []),fill=col,width=2)
sg=1 if '_L_' in c else -1
at=lambda P,y:[[a,y,b] for a,b in P]
T=v(A['top_profile']); L(at(T[:17],0),'yellow'); L(at(T[17:],0),'yellow'); L(at(v(A['bottom_profile']),0),'orange')
L(at(v(A['engine_cover']['cover_edge']),15*sg),'lime')
sp=A['sidepod']; pl=v(sp['plan_outer']); Y=lambda x:np.interp(x,[p[0] for p in pl],[p[1] for p in pl])
for S in ([1,-1] if 'front' in c or 'rear' in c else [sg]):
    for k,col,f in(('side_upper','cyan',.93),('side_lower','cyan',.95),('front_edge','cyan',1)): L([[a,S*Y(a)*f,b] for a,b in v(sp[k])],col)
    fw=A['front_wing']; ep=v(fw['endplate']); L(at(ep['outline_xz'],660*S),'lime',True)
    rw=A['rear_wing']; ep=v(rw['endplate']); zz=lambda z:np.interp(z,[480,740],[360,575]); L([[a,S*zz(b),b] for a,b in ep['outline_xz']],'red',True); L([[a,S*zz(b),b] for a,b in ep['pink_panel_xz']],'white',True)
    L([[a,S*min(300,max(0,(a-1000)*1.2)),b] for a,b in v(A['halo']['top_edge'])],'magenta'); L([[a,S*min(300,max(0,(a-1000)*1.2)),b] for a,b in v(A['halo']['bottom_edge'])],'magenta')
    m=v(A['mirrors']['body']); L([[1050,S*m['y'][i],m['z'][j]] for i,j in((0,0),(1,0),(1,1),(0,1))],'orange',True)
    xe=lambda y:np.interp(y,[0,675],[-1255,-1010]); L([[xe(y),S*y,z] for y,z in v(fw['mainplane_leading_edge_z'])],'yellow'); L([[xe(y)+480,S*y,z] for y,z in v(fw['top_flap_trailing_edge_z'])],'cyan')
    L([[-700,S*y,v(fw['diveplane'])['z'][0]] for y in v(fw['diveplane'])['y']],'red')
    L([[3600,S*y,z] for y,z in v(rw['mainplane'])['leading_edge_z']],'yellow')
    if 'front' in c or 'rear' in c:
        n=v(A['nose']['half_width']); L([[x,S*y,np.interp(x,[p[0] for p in T],[p[1] for p in T])] for x,y in v(A['pink_top_half_width'])],'black')
r=v(A['rear_light']); th=np.linspace(0,6.283,40); L([[4135,49*np.cos(a),315+53*np.sin(a)] for a in th],'lime')
o=v(A['airbox']['opening']); L([[1782,o['half_width']*np.sign(np.cos(a))*abs(np.cos(a))**.6,(o['z_top']+o['z_bottom'])/2+(o['z_top']-o['z_bottom'])/2*np.sign(np.sin(a))*abs(np.sin(a))**.6] for a in th],'yellow')
tc=v(A['airbox']['tcam']); L([[1940,a*tc['half_span'],tc['z'][b]] for a,b in((-1,0),(1,0),(1,1),(-1,1))],'red',True)
im.save(out,quality=90); print(out,im.size)
