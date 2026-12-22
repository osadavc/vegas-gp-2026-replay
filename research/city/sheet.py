"""Contact sheet: sheet.py out.jpg cols cellw img..."""
import sys
from PIL import Image,ImageDraw
out,cols,cw,fs=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4:]
ims=[]
for f in fs:
    try:
        im=Image.open(f).convert('RGB');im=im.resize((cw,int(im.height*cw/im.width)));im=im.crop((0,0,cw,min(im.height,int(cw*1.35))));ImageDraw.Draw(im).text((6,4),f.split('/')[-1][:60],fill=(255,60,60));ims.append(im)
    except Exception as e: print(f,e)
rows=[ims[i:i+cols] for i in range(0,len(ims),cols)]
H=sum(max(i.height for i in r) for r in rows);o=Image.new('RGB',(cols*cw,H));y=0
for r in rows:
    for k,i in enumerate(r):o.paste(i,(k*cw,y))
    y+=max(i.height for i in r)
o.save(out,quality=85);print(o.size)
