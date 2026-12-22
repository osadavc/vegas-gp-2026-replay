"""Projection with the solved poses: cam(id) -> project(points)->x,y in 1280x720, and ground(x,y)->s,d. Same convention as the site: yaw, pitch, roll in degrees, YXZ."""
import json,sys,numpy as np
sys.path.insert(0,'/Users/osadavc/Documents/Projects/randoms/f1-explore/blender/env/circuit'); import os; os.chdir('/Users/osadavc/Documents/Projects/randoms/f1-explore/blender/env/circuit')
from kit import P,left,wl,wr,ip,L
R='/Users/osadavc/Documents/Projects/randoms/f1-explore/'; BQ={q['id']:q for q in json.load(open(R+'research/track/benchmarks.json'))}
SS=np.arange(0,L,.5); CC=P(SS,0.)[:,[0,2]]; CY=P(SS,0.)[:,1]
def rot(y,p,r):
    y,p,r=np.radians([y,p,r]); a=np.array([[np.cos(y),0,np.sin(y)],[0,1,0],[-np.sin(y),0,np.cos(y)]]); b=np.array([[1,0,0],[0,np.cos(p),-np.sin(p)],[0,np.sin(p),np.cos(p)]]); c=np.array([[np.cos(r),-np.sin(r),0],[np.sin(r),np.cos(r),0],[0,0,1]]); return a@b@c
class Cam:
    def __init__(self,i): c=BQ[i]['camera'] if isinstance(i,str) else dict(zip(('x','y','z','yaw','pitch','roll','fov'),i)); self.o=np.array([c['x'],c['y'],c['z']]); self.R=rot(c['yaw']+180,c['pitch'],c['roll']); self.F=360/np.tan(np.radians(c['fov']/2))
    def px(self,p): v=(np.atleast_2d(p)-self.o)@self.R; z=-v[:,2]; return np.c_[640+self.F*v[:,0]/z,360-self.F*v[:,1]/z,z]
    def ground(self,x,y,h=0.,near=None,far=600.):
        """First place where the ray meets the road surface (height of the nearest centreline sample within near=(s,+-m))."""
        d=self.R@np.array([(x-640)/self.F,(360-y)/self.F,-1.]); T=np.geomspace(5,far,1500); Q=self.o+d*T[:,None]; m=np.ones(len(SS),bool) if near is None else np.abs((SS-near[0]+L/2)%L-L/2)<=near[1]; S,C,Y=SS[m],CC[m],CY[m]
        D=((Q[:,None,[0,2]]-C[None])**2).sum(-1); k=D.argmin(1); g=Q[:,1]-Y[k]-h; j=np.nonzero(g<=0)[0]
        if not len(j): return np.nan,np.nan,Q[-1]
        j=j[0]; q=Q[j]; k=k[j]; l=left(np.array([S[k]]))[0]; return S[k],float((q[[0,2]]-C[k])@l[[0,2]]),q
