"""List Commons files for each search/category in one request each -> lists/<name>.json (polite, honours Retry-After)."""
import json,sys,os,time,urllib.request,urllib.error,urllib.parse,re
UA={'User-Agent':'reference-photo-fetch/1.0'}
def get(u):
    for k in range(12):
        try: return urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=60).read()
        except urllib.error.HTTPError as e:
            if e.code!=429: raise
            w=e.headers.get('Retry-After') or '0'; time.sleep(max(int(w) if w.isdigit() else 0,15)+k*5)
    raise RuntimeError('rate limited')
if __name__=='__main__':
    os.makedirs('lists',exist_ok=True)
    for line in sys.stdin:
        n,q=line.rstrip('\n').split('|')
        p=dict(action='query',format='json',prop='imageinfo',iiprop='url|size|extmetadata',iiurlwidth=1024,iiextmetadatafilter='DateTimeOriginal|LicenseShortName|Artist')
        if q.startswith('Category:'): p.update(generator='categorymembers',gcmtitle=q,gcmtype='file',gcmlimit=60)
        else: p.update(generator='search',gsrsearch='filetype:bitmap '+q,gsrnamespace=6,gsrlimit=50)
        if os.path.exists(f'lists/{n}.json') and len(open(f'lists/{n}.json').read())>10: continue
        try:
            for k in range(12):
                r=json.loads(get('https://commons.wikimedia.org/w/api.php?'+urllib.parse.urlencode(p)))
                if 'error' not in r: break
                if k==0: print(n,str(r['error'])[:160],flush=True)
                time.sleep(12+4*k)
        except Exception as e: print(n,'ERR',e,flush=True);continue
        L=[]
        for g in sorted(r.get('query',{}).get('pages',{}).values(),key=lambda g:g.get('index',0)):
            i=(g.get('imageinfo') or [None])[0]
            if not i: continue
            m=i.get('extmetadata',{})
            L.append({'t':g['title'][5:],'thumb':i.get('thumburl'),'page':i['descriptionurl'],'w':i['width'],'h':i['height'],'date':re.sub('<[^>]+>','',m.get('DateTimeOriginal',{}).get('value',''))[:20],'license':m.get('LicenseShortName',{}).get('value',''),'author':re.sub('<[^>]+>','',m.get('Artist',{}).get('value',''))[:60]})
        json.dump(L,open(f'lists/{n}.json','w'),indent=0);print(n,len(L),flush=True);time.sleep(4)
