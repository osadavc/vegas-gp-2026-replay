import sys
from PIL import Image,ImageDraw
Image.MAX_IMAGE_PIXELS=None
f,out,s0,rows,L=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]),int(sys.argv[5]); M=Image.open(f); W=1800; Hh=230; w=M.width; h=w*.05/2; O=Image.new("RGB",(W,rows*(Hh+18))); d=ImageDraw.Draw(O)
for r in range(rows):
    a=s0+r*L; i=int((a+150)*4); q=M.crop((0,i,w,i+L*4)).transpose(Image.ROTATE_90).transpose(Image.FLIP_TOP_BOTTOM).resize((W,Hh),Image.LANCZOS); y=r*(Hh+18)+16; O.paste(q,(0,y))
    for m in range(0,L,20): x=m/L*W; d.line((x,y-(12 if m%100==0 else 5),x,y),fill="yellow")
    for m in range(0,L,100): d.text((m/L*W+3,y-15),str(a+m),fill="yellow",font_size=13)
    for l in range(-15,16,5): yy=y+(l+h)/(2*h)*Hh; d.line((0,yy,8,yy),fill="cyan"); d.text((10,yy-7),str(l),fill="cyan",font_size=11)
O.save(out)
