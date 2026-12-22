from t3 import *
T={'A rear top in':dict(cota=(2878,712),v312=(3661,1864)),'B rear top out':dict(cota=(3038,768),v312=(3617,1927),mex=(1190,929)),
'front top in':dict(v312=(3697,1874),mex=(1400,962),v309=(2098,1503),cota=(2890,702)),'front bot in':dict(mex=(1407,1030),v309=(2103,1560)),'front out bot':dict(mex=(1175,988),v309=(1851,1552)),'front out top':dict(mex=(1180,935),v309=(1851,1507),v312=(3625,1930)),
'top mid front':dict(cota=(2970,720),v312=(3670,1898)),'lip tip':dict(cota=(3064,800),v312=(3642,1941)),'lip mex/v309':dict(mex=(1200,1010),v309=(1855,1563)),
'blade f at mir':dict(v312=(3697,1876),v309=(2125,1564)),'blade r at mir':dict(v312=(3681,1862),cota=(2868,751)),'blade r mid':dict(v312=(3683,1840),cota=(2838,762)),
'stay top':dict(mex=(1342,1015),cota=(2928,787)),'stay mid':dict(mex=(1330,1060),cota=(2912,845)),'bend':dict(mex=(1300,1130),cota=(2888,900),v312=(3618,1909)),
'root rear':dict(mex=(1232,1067),v312=(3546,1901)),'root front':dict(mex=(1374,1135),v312=(3609,1879)),'foot conc front':dict(mex=(1322,1112),v312=(3609,1902)),'foot rear top':dict(mex=(1255,1078),v312=(3560,1903)),
'root in cota':dict(cota=(2850,935),v312=(3575,1888)),'glass ob bot':dict(cota=(3036,818),mex=(1185,985)),
'revolut R':dict(mex=(1180,957),v309=(1853,1531)),'pill r':dict(mex=(1332,985),v309=(2010,1532)),'pill l':dict(mex=(1291,985),v309=(1974,1532)),'t end':dict(mex=(1289,981),v309=(1970,1532))}
names=[n for n in T if n not in ('lip mex/v309','front top in','B rear top out','front out top','blade r mid','root in cota')]; V=['mex','cota','v309','v312']; SG=dict(mex=12.,cota=12.,v309=8.,v312=1.5)
X0=np.concatenate([np.array([tri(T[n],[1050,-560,720])[0] for n in names]).ravel(),np.zeros(8)])
def r(q):
    O={v:q[-8+2*i:][:2] for i,v in enumerate(V)}; e=[]
    for n,X in zip(names,q[:-8].reshape(-1,3)):
        for k,uv in T[n].items(): e+=list((P(k,X)+O[k]-uv)*mm(k,X))
    for v in V: e+=list(O[v]/SG[v]*3)
    return e
q=least_squares(r,X0,x_scale=20); print({v:q.x[-8+2*i:][:2].round(1).tolist() for i,v in enumerate(V)}, 'rms mm',np.sqrt(np.mean(np.square(q.fun))).round(1)); O={v:q.x[-8+2*i:][:2] for i,v in enumerate(V)}
for n,X in zip(names,q.x[:-8].reshape(-1,3)): print(n.ljust(16),X.round(0).tolist(),{k:float(np.linalg.norm(P(k,X)+O[k]-np.array(T[n][k])).round(1)) for k in T[n]})
