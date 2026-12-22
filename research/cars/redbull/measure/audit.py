"""How far is the built geometry from the points that were really read from photos? Writes audit.json; make_spec.py tags values from it.
Kinds: tri = seen in 2+ solved photos (depth solved); plane = one photo, depth ASSUMED (the error then excludes the assumption)."""
import io,sys,contextlib
from meas import *; m=M(); D0=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.join(D0,'..','..','..','..','blender','lib'))
from f1base import spec as S, bodywork as B
sp=S.load(os.path.join(D0,'..','spec.json')); lm=m.lm['landmarks']
def dense(p,k=6):
    P=p.P; a=np.linspace(0,len(P)-1,(len(P)-1)*k+1); i=np.minimum(a.astype(int),len(P)-2); t=(a-i)[:,None,None]; P=P[i]*(1-t)+P[i+1]*t
    b=np.linspace(0,P.shape[1]-1,(P.shape[1]-1)*3+1); j=np.minimum(b.astype(int),P.shape[1]-2); t=(b-j)[None,:,None]; return (P[:,j]*(1-t)+P[:,j+1]*t).reshape(-1,3)
def surf(L,names): return np.vstack([dense(p) for p in L if p.name in names])
body=surf(B.body(sp),['body']); chas=surf(B.chassis(sp),['chassis']); air=surf(B.airbox(sp),['airbox','airbox_lip']); fin=surf(B.fin(sp),['fin'])
upper=np.vstack([body,chas,air]); allp=np.vstack([upper,fin]); out={}
def rec(k,kind,photos,e): out[k]=dict(kind=kind,photos=photos,n=len(e),median=round(float(np.median(e))),max=round(float(max(e)))); print(k.ljust(24),kind.ljust(6),str(len(e)).rjust(3),'pts  median',out[k]['median'],'max',out[k]['max'],[round(float(x)) for x in e])
def rep(k,kind,photos,s,pts): rec(k,kind,photos,[float(np.linalg.norm(s-np.array(q,float),axis=1).min()) for q in pts])
lp=json.load(open(D0+'/left_points.json')); T=lambda ks:[lp[k][:3] for k in ks]; two='side_left_vegas_thu + rear34_left_vegas_quali_hadjar'
rep('engine cover L','tri',two,upper,T(['dash_b','dash_t','vert_t','beard','hoof','belly','belly_l','tail_t']))
rep('engine cover flank L','tri',two,body,T(['RB_tl','RB_bl','RB_d','ROKT_bl','ROKT_tr']))
rep('sidepod wall L','tri',two,body,T(['O_l','R_bl','A_ap','A_br','C_tr','L_c','L_r','E_tr','E_br','CLEAR_l','CLEAR_r']))
buf=io.StringIO(); src=open(D0+'/m3.py').read().replace('from meas import *; ','')
with contextlib.redirect_stdout(buf): exec(src)
r3={}
for l in buf.getvalue().splitlines(): v=l.replace('[',' ').replace(']',' ').split(); r3[v[0]]=[float(x) for x in v[1:]]
F=lambda pre:[[v[0],abs(v[1]),v[2]] for k,v in r3.items() if k.startswith(pre)]
rep('sidepod wall R','tri','front34_right_vegas_start + overhead_vegas_race + rear34_right_vegas_quali',body,F(('R_','A_','C_','L_','E_','O_')))
rep('sidepod lower wall R','tri','front34_right_vegas_start + rear34_right_vegas_quali',body,F(('SIEM','CLEA','HEX_')))
rep('engine cover R','tri','overhead_vegas_race + rear34_right_vegas_quali',upper,F(('Bull','ROKT')))
P=lambda k,x: float(B.prof(sp['chassis'][k],[x])[0])
rec('nose top line','tri','overhead_vegas_race + front34_right_vegas_start + front34_right_vegas_race',[abs(P('top',k)-z) for k,z in {-1143:291,-1019:341,-638:476,-590:490,-543:504,-493:518,-451:530,-396:545,-330:563,-266:577,-218:589,-146:602,100:640,300:665,691:672}.items()])
rec('nose half width','plane','overhead_vegas_race',[abs(P('half_width',k)-y) for k,y in {-1121:120,-1028:115,-873:122,-749:125,-456:120,-256:128,-104:138,48:153,261:167,501:197,757:213,923:230}.items()])
at=lambda s,x,w=14: s[abs(s[:,0]-x)<w]
rec('spine and fin top','plane','side_left_vegas_thu',[abs(at(allp,x)[:,2].max()-z) for x,z in {1900:1026,2043:1027,2249:1025,2348:1020,2462:1012,2639:992,2877:954,3034:929,3205:905}.items()])
e=[]
for x,z in {2614:118,2465:238,2317:342,2187:433,2052:519,1900:563,1757:600,1671:615,1512:608}.items(): s=at(body,x); s=s[s[:,1]>480]; e.append(s[:,2].max()-z)
print('shoulder ridge signed',[round(float(v)) for v in e]); rec('shoulder ridge','plane','sidepod_side_baku_vs_spain',[abs(v) for v in e]); print('Bull/ROKT R',{k:[round(q) for q in v] for k,v in r3.items() if k[:4] in ('Bull','ROKT')})
print('landmark sd mm:',{k:v['sd'] for k,v in lm.items()})
json.dump(out,open(D0+'/audit.json','w'),indent=1)
