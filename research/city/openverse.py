"""Search Openverse (CC photos, mostly Flickr) for reference photos: openverse.py outdir "query" [n]"""
import json,sys,urllib.request,urllib.error,urllib.parse,os,re,time
UA={'User-Agent':'reference-photo-fetch/1.0'}
def get(u):
    for k in range(6):
        try: return urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=60).read()
        except urllib.error.HTTPError as e:
            if e.code!=429: raise
            w=e.headers.get('Retry-After') or '0'; time.sleep(max(int(w) if w.isdigit() else 0,20*(k+1)))
    raise RuntimeError('rate limited')
out,n=sys.argv[1],int(sys.argv[3]) if len(sys.argv)>3 else 8
os.makedirs(out,exist_ok=True)
r=json.loads(get('https://api.openverse.org/v1/images/?'+urllib.parse.urlencode({'q':sys.argv[2],'page_size':n})))
for i in r['results']:
    f='ov_'+re.sub(r'[^A-Za-z0-9]+','_',(i.get('title') or 'x'))[:50]+'_'+i['id'][:6]+'.jpg'
    p=os.path.join(out,f)
    if not os.path.exists(p):
        try: b=get(i['thumbnail']);open(p,'wb').write(b)
        except Exception as e: print('ERR',str(e)[:80],f);continue
        time.sleep(.5)
    open('sources.jsonl','a').write(json.dumps({'file':p,'page':i.get('foreign_landing_url'),'license':i.get('license'),'author':i.get('creator')})+'\n');print(f)
