import json,numpy as np,datetime as dt
q=json.load(open("q12.json")); T0=dt.datetime.fromisoformat(q["lap"]["date_start"]).timestamp()
t=np.array([dt.datetime.fromisoformat(c["date"]).timestamp()-T0 for c in q["car"]]); v=np.array([c["speed"] for c in q["car"]])/3.6
R="/Users/osadavc/Documents/Projects/randoms/f1-explore/"; tr=json.load(open(R+"public/data/track.json")); L=tr["length"]
g=np.arange(-3,97,0.02); V=np.interp(g,t,v)
def fit(lag):
    Vv=np.interp(g+lag,t,v); D=np.concatenate([[0],np.cumsum((Vv[1:]+Vv[:-1])/2*0.02)]); D-=np.interp(0,g,D)
    return D
A=[(0,0),(26.987,1693),(59.108,3428),(93.893,L)]
D=fit(0); print("raw sector distances",[round(float(np.interp(a,g,D)),1) for a,_ in A])
# warp piecewise linear in distance
raw=[np.interp(a,g,D) for a,_ in A]; S=np.interp(D,raw,[s for _,s in A]); S[D<0]=D[D<0]; S[D>raw[-1]]=L+D[D>raw[-1]]-raw[-1]
# minimum speed positions vs corner s
for c in tr["corners"]:
    m=(S>c["s"]-50)&(S<c["s"]+50); k=np.argmin(np.where(m,V,1e9)); print(c["number"],round(c["s"]),"min speed at",round(S[k]),round(V[k]*3.6))
np.savez("ant_st.npz",t=g,s=S,v=V)
