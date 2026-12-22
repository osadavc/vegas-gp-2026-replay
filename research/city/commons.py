"""Search Wikimedia Commons for reference photos: commons.py outdir "query" [n]"""
import json,sys,urllib.error,urllib.request,urllib.parse,os,re,time
UA={'User-Agent':'reference-photo-fetch/1.0'}
def api(**p):
    p.update(format='json',action='query')
    return json.loads(get('https://commons.wikimedia.org/w/api.php?'+urllib.parse.urlencode(p)))
def get(u):
    """Polite fetch: on 429 wait as long as the server asks."""
    for k in range(8):
        try: return urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=60).read()
        except urllib.error.HTTPError as e:
            if e.code!=429: raise
            w=int(e.headers.get('Retry-After') or 0) if (e.headers.get('Retry-After') or '0').isdigit() else 0
            time.sleep(max(w,20*(k+1)))
    raise RuntimeError('still rate limited')
out,n=sys.argv[1],int(sys.argv[3]) if len(sys.argv)>3 else 6
os.makedirs(out,exist_ok=True)
r=api(generator='search',gsrsearch='filetype:bitmap '+sys.argv[2],gsrnamespace=6,gsrlimit=n,prop='imageinfo',iiprop='url|timestamp|extmetadata',iiurlwidth=1280)
for p in sorted(r.get('query',{}).get('pages',{}).values(),key=lambda p:p['index']):
    i=p['imageinfo'][0];m=i.get('extmetadata',{})
    f=re.sub(r'[^A-Za-z0-9_.-]+','_',p['title'][5:])[-90:]
    path=os.path.join(out,f)
    if not os.path.exists(path):
        try: open(path,'wb').write(get(i['thumburl']))
        except Exception as e: print('ERR',e,f);continue
        time.sleep(2.5)
    line=json.dumps({'file':path,'page':i['descriptionurl'],'date':re.sub('<[^>]+>','',m.get('DateTimeOriginal',{}).get('value',''))[:20],'license':m.get('LicenseShortName',{}).get('value',''),'author':re.sub('<[^>]+>','',m.get('Artist',{}).get('value',''))[:60]})
    open('sources.jsonl','a').write(line+'\n');print(f,json.loads(line)['date'])
