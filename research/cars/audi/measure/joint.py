import sys; sys.path.insert(0,'/private/tmp/claude-501/s/322996098258/scratchpad/audi/tools')
from pnp import *
D='/private/tmp/claude-501/s/322996098258/scratchpad/audi/'
P['haloF']=[0,735,706]
sc=lambda x0,y0,s:(lambda x,y:(x0+x/s,y0+y/s))
ma,mb,mc=sc(480,1500,1.35),sc(1850,1350,1.28),sc(150,180,.77)
va,vb=sc(2950,200,1.5),sc(2950,780,1.5)
c1,c2,c3=sc(380,220,1.1),sc(2000,220,1.03),sc(380,1000,.83)
sa,sb,so,sf=sc(2300,1230,1.5),sc(3500,1430,1.5),sc(2280,1240,2.6),sc(4250,1560,2.2)
# centreline free points: name->(x,z) guess
cen={'pitB':(-25,634),'pitE':(-165,833),'dome':(475,708),'rodBase':(309,682),'rod2Base':(658,703),'haloF':(735,706)}
# pairs: guess (x,y,z)
G={'foottip':(-900,890,135),'divetip':(-716,900,375),'podmark':(-950,355,292),'RWbolt':(3560,514,905),'RWcbolt':(3570,47,865),'Tend':(1870,128,1124),
 'strT':(4118,573,960),'strB':(4120,573,813),'EPft':(3550,572,960),'mirT':(1120,690,780),'LEhump':(-1070,540,195),'nosefoot':(-1130,135,110),
 'slot1b':(3850,520,900),'TEb1':(4000,520,960),'TEb2':(4000,545,960),'O_slot1b':(3850,520,900),'O_TEb1':(4000,520,930),'O_TEb2':(4000,545,930),'S1c':(3830,50,880),'B3':(4050,40,950),'O_S1c':(3830,50,880),'O_B3':(4050,40,930),'O_TEc':(4085,300,950)}
V={
'mex':dict(WH=(3690,2460),C=(-21000,-69000,12500),T=(0,1200,300),f=80000,
  cen={'pitB':(2176,1388),'pitE':(2238,1206),'dome':(2046,1210),'rodBase':(2088,1268),'rod2Base':(1991,1170),'haloF':(1964,1157)},
  prs={'foottip':(mb(1850,1092),ma(1270,722)),'divetip':(mb(1824,714),ma(1230,295)),'podmark':(mb(1172,818),mb(218,731)),'RWbolt':(mc(1218,194),mc(430,117)),'RWcbolt':(mc(855,191),mc(783,184)),'Tend':(mc(1302,245),mc(1088,222)),'LEhump':(mb(1380,993),ma(1830,705)),
   'slot1b':(mc(1175,160),None),'S1c':(None,mc(725,158)),'B3':(mc(773,47),mc(708,43)),'TEb1':(mc(1125,82),None),'TEb2':(mc(1157,85),None)}),
'lvtop':dict(WH=(4294,2713),C=(3246,-33860,14084),T=(0,1200,300),f=15700,
  cen={'pitB':vb(890,330),'pitE':vb(885,248),'haloF':vb(957,122),'dome':vb(930,185),'rodBase':vb(912,232),'rod2Base':vb(942,133)},
  prs={'foottip':(vb(1372,890),vb(250,775)),'divetip':(vb(1398,713),vb(268,608)),'podmark':(vb(1040,775),vb(580,735)),'RWbolt':(va(1455,282),va(845,233)),'RWcbolt':(va(1176,282),va(1120,277)),'LEhump':(vb(1130,862),vb(440,805)),
   'slot1b':(va(1470,228),va(860,180)),'S1c':(va(1195,236),va(1137,232)),'B3':(va(1210,135),va(1153,130)),'TEb1':(va(1482,158),va(878,110)),'TEb2':(va(1503,160),va(857,108))}),
'cota':dict(WH=(3941,2815),C=(-8931,27938,10477),T=(0,1700,300),f=30000,
  cen={'rodBase':c2(674,300),'dome':c2(618,325),'pitB':c2(775,250),'pitE':c2(840,28)},
  prs={'strT':(c3(242,225),c3(1228,420)),'strB':(c3(234,348),c3(1217,552)),'EPft':(c3(452,60),c3(1405,250)),'Tend':(c2(38,262),c2(287,318)),'mirT':(c1(1492,335),c2(1072,560))}),
'str8':dict(WH=(4961,3306),C=(-18000,-4500,36000),T=(0,1400,300),f=17500,
  cen={'dome':sb(683,440),'rod2Base':sb(565,425),'rodBase':sb(792,460),'pitB':sb(998,505),'haloF':sb(528,418)},
  prs={'podmark':(sb(1658,478),sb(1573,895)),'divetip':(sb(1598,135),sb(1392,1160)),'RWbolt':(so(1008,210),so(779,1228)),'RWcbolt':(so(908,690),so(887,785)),'Tend':(sa(1580,425),sa(1558,570)),
   'O_slot1b':(so(700,180),so(480,1192)),'O_S1c':(so(605,668),so(587,768)),'O_B3':(so(450,622),so(430,715)),'O_TEb1':(so(512,126),so(280,1140)),'O_TEb2':(so(520,88),so(275,1178))}),
}
del G['nosefoot'],G['O_TEc']
vn=list(V); cn=list(cen); gn=list(G)
FR=lambda x:x/1000
p0=[]
for v in vn: q=V[v]; p0+=list(look(q['C'],q['T']))+[c/1000 for c in q['C']]+[q['f']/1000]
nc=len(p0)
for n in cn: p0+=[cen[n][0]/1000,cen[n][1]/1000]
ng=len(p0)
for n in gn: p0+=[g/1000 for g in G[n]]
p0=np.array(p0)
sig_c={'pitB':(10,10),'pitE':(12,12),'dome':(8,8),'rodBase':(8,8),'rod2Base':(8,8),'haloF':(20,12)}
sig_g={'Tend':(15,6,10),'strT':(20,8,15),'strB':(20,8,15),'foottip':(80,10,60)}
def res(p,full=False):
    r=[];inf=[]
    for i,v in enumerate(vn):
        cam=p[7*i:7*i+7]; q=V[v]; s=max(1,cam[6]*1000/np.linalg.norm(np.array(cam[3:6])*1000-np.array([0,1500,300]))) # px/mm
        for n,uv in q['cen'].items():
            j=nc+2*cn.index(n); e=pr(cam,(0,p[j]*1000,p[j+1]*1000),q['WH'])-np.array(uv,float); r+=list(e/s/4); inf.append((v,n,e/s))
        for n,(l,rr) in q['prs'].items():
            j=ng+3*gn.index(n); x,y,z=p[j:j+3]*1000
            for sg,uv in((1,l),(-1,rr)):
                if uv is None: continue
                e=pr(cam,(sg*y,x,z),q['WH'])-np.array(uv,float); r+=list(e/s/4); inf.append((v,n+'LR'[sg<0],e/s))
    for k,n in enumerate(cn):
        a=sig_c[n]; r+=[(p[nc+2*k]*1000-cen[n][0])/a[0],(p[nc+2*k+1]*1000-cen[n][1])/a[1]]
    for k,n in enumerate(gn):
        a=sig_g.get(n,(60,25,60)); r+=[(p[ng+3*k+m]*1000-G[n][m])/a[m] for m in range(3)]
    return inf if full else np.array(r)
s=least_squares(res,p0,loss='soft_l1',f_scale=1.5,x_scale='jac',max_nfev=6000)
p=s.x; print('cost',s.cost)
inf=res(p,True)
for i,v in enumerate(vn):
    print(v,'C',np.round(p[7*i+3:7*i+6]*1000),'f',round(p[7*i+6]*1000),'resid mm:',' '.join(f'{n}({e[0]:.0f},{e[1]:.0f})' for w,n,e in inf if w==v))
    json.dump({'cam':p[7*i:7*i+7].tolist(),'WH':V[v]['WH']},open(D+f'cam_{v}.json','w'))
for k,n in enumerate(cn): print(n,np.round(p[nc+2*k:nc+2*k+2]*1000))
for k,n in enumerate(gn): print(n,np.round(p[ng+3*k:ng+3*k+3]*1000))
json.dump({n:(p[ng+3*k:ng+3*k+3]*1000).tolist() for k,n in enumerate(gn)},open(D+'joint_pts.json','w'))
