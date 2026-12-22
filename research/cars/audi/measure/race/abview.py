import sys,json; sys.path.insert(0,'/private/tmp/claude-501/s/322996098258/scratchpad/audi/tools'); import numpy as np
from PIL import Image, ImageDraw
A='/private/tmp/claude-501/s/322996098258/scratchpad/audi/'; C=json.load(open('/Users/osadavc/Documents/Projects/randoms/f1-explore/research/cars/audi/measure/cameras.json')); C.update(json.load(open(A+'cams_night.json')))
F=dict(mex='big/134142.jpg',lvtop='photos/lv_134302.jpg',lvside='photos/lv_134301.jpg',v309='photos/lv_134309.jpg',v312='photos/lv_134312.jpg',cota='big/134058.jpg')
def P(k,X): c=C[k]; X=(np.asarray(X,float)-c['pos'])@np.array(c['R']).T; return np.stack([c['wh'][0]/2+c['f']*X[...,0]/X[...,2],c['wh'][1]/2+c['f']*X[...,1]/X[...,2]],-1)
if __name__=='__main__':
    c0=np.array(eval(sys.argv[1]),float); half=float(sys.argv[2]); g=float(sys.argv[3]); out=[]
    for k in sys.argv[5:]:
        q=P(k,c0); e=max(np.abs(P(k,c0+d*half)-q).max() for d in np.eye(3)); im=Image.open(A+F[k]).convert('RGB'); b=[int(q[0]-e),int(q[1]-e),int(q[0]+e),int(q[1]+e)]; im=im.crop(b); s=900/im.width; im=im.resize((900,900),3).point(lambda v:int(255*(v/255)**g)); d=ImageDraw.Draw(im)
        st=[10,20,50,100,200][int(np.searchsorted([10,20,50,100],2*e/8))]
        for t in range((b[0]//st+1)*st,b[2],st): d.line([((t-b[0])*s,0),((t-b[0])*s,900)],fill=(90,140,255),width=1); d.text(((t-b[0])*s+2,2),str(t),fill=(255,255,0))
        for t in range((b[1]//st+1)*st,b[3],st): d.line([(0,(t-b[1])*s),(900,(t-b[1])*s)],fill=(90,140,255),width=1); d.text((2,(t-b[1])*s+2),str(t),fill=(255,255,0))
        d.text((400,880),k,fill=(255,0,0)); out.append(im)
    W=min(2,len(out)); o=Image.new('RGB',(900*W,900*((len(out)+W-1)//W)))
    for i,im in enumerate(out): o.paste(im,(900*(i%W),900*(i//W)))
    o.save(sys.argv[4],quality=92)
