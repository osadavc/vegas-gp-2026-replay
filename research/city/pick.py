"""Download chosen files from lists/: pick.py name:1,2,3 name2:4 ..."""
import sys,json,re,os,time
from commons_list import get
for a in sys.argv[1:]:
    n,ids=a.split(':');L=json.load(open(f'lists/{n}.json'));d='photos/'+n.replace('c_','');os.makedirs(d,exist_ok=True)
    for k in map(int,ids.split(',')):
        i=L[k];f=os.path.join(d,'%02d_'%k+re.sub(r'[^A-Za-z0-9]+','_',i['t'])[-60:].replace('_jpg','.jpg').replace('_png','.png').replace('_JPG','.jpg').replace('_tif','.jpg'))
        if os.path.exists(f): continue
        try: open(f+'.tmp','wb').write(get(i['thumb']));os.rename(f+'.tmp',f)
        except Exception as e: print('ERR',str(e)[:60],f,flush=True);continue
        open('sources.jsonl','a').write(json.dumps({'file':f,'page':i['page'],'license':i['license'],'author':i['author'],'date':i['date']})+'\n');print(f,flush=True);time.sleep(1.5)
