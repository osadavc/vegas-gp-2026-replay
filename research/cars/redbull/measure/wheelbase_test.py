"""Is the wheelbase in the photos, or only in the assumption? The solve is repeated with the wheelbase prior opened from +-15 to +-1000 and started from wrong values.
Scale then comes from the tyre centre heights (352.5 / 355), the wheel cover size and the rule widths. Also: each photo left out in turn. Changes no other file."""
import json, os, numpy as np, ba
def run(start, drop=None, sig=1000., ringsig=None):
    ba.G0=np.array([start,219,180,925,935.]); ba.GS=np.array([sig,3 if ringsig is None else ringsig,3 if ringsig is None else ringsig,12,12.])
    ph0,c00=ba.ph,ba.c0
    if drop: k=ph0.index(drop); ba.ph=[p for p in ph0 if p!=drop]; ba.c0=[c for i,c in enumerate(c00) if i!=k]
    try:
        s=ba.solve(); J=s.jac; cov=np.linalg.pinv(J.T@J); return float(s.x[0]),float(np.sqrt(cov[0,0])),float(s.cost)
    finally: ba.ph,ba.c0=ph0,c00
out={}
for st in (3250.,3390.,3500.): out[f'free, start {st:.0f}']=run(st)
for p in list(ba.ph): out[f'free, without {p}']=run(3390.,drop=p)
for k,(w,sd,c) in out.items(): print(k.ljust(28),f'wheelbase {w:7.1f} +- {sd:5.1f}  cost {c:6.1f}')
json.dump({k:[round(q,1) for q in v] for k,v in out.items()},open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'wheelbase_test.json'),'w'),indent=1)
