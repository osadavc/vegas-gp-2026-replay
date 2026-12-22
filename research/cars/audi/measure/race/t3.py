from abview import *; from scipy.optimize import least_squares
W=dict(mex=1.,lvtop=1.,v309=1.,lvside=1.,v312=1.)
def mm(k,X): c=C[k]; return ((np.asarray(X)-c['pos'])@np.array(c['R'])[2])/c['f']            # mm per pixel
def tri(o,x0=(1850,0,960),prior=None):
    def r(X):
        e=[]
        for k,uv in o.items(): e+=list((P(k,X)-uv)*mm(k,X)*W.get(k,1))
        if prior is not None: e+=[(X[i]-v)/s for i,(v,s) in prior.items()]
        return e
    q=least_squares(r,x0,x_scale=30); return q.x, {k:(P(k,q.x)-uv).round(1).tolist() for k,uv in o.items()}, {k:round(float(mm(k,q.x)),2) for k in o}
if __name__=='__main__':
    pts={'mouth R extreme':dict(mex=(1578,655),lvtop=(3585,592),v309=(2352,1262)),'mouth L extreme':dict(mex=(1840,675),lvtop=(3689,600),v309=(2650,1268)),'mouth bottom':dict(mex=(1700,774),lvtop=(3645,641)),
     'strutR x rim':dict(mex=(1628,740),lvtop=(3610,626)),'strutL x rim':dict(mex=(1766,746),lvtop=(3664,631)),'apex':dict(mex=(1722,597),lvtop=(3641,577),v309=(2492,1195)),'strutR low':dict(mex=(1590,825),lvtop=(3594,655)),
     'top R at strut':dict(mex=(1690,607),lvtop=(3632,580),v309=(2478,1212)),'mast base front':dict(mex=(1722,582),lvtop=(3638,556),v309=(2488,1178)),
     'bar end R low':dict(mex=(1572,493),v309=(2325,1108)),'bar end L low':dict(mex=(1840,520),v309=(2632,1102)),'bar top R':dict(mex=(1564,452),v309=(2325,1062)),'E centre?':dict(mex=(1515,786),lvtop=(3595,0))}
    for n,o in pts.items():
        if n=='E centre?': continue
        x,e,s=tri(o); print(n.ljust(18),x.round(0).tolist(),e,s)
