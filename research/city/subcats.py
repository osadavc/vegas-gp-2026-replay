import sys,json,urllib.parse,time
from commons_list import get
for c in sys.argv[1:]:
    r=json.loads(get('https://commons.wikimedia.org/w/api.php?'+urllib.parse.urlencode(dict(action='query',format='json',list='categorymembers',cmtitle='Category:'+c,cmtype='subcat',cmlimit=200))))
    print('##',c,[m['title'][9:] for m in r.get('query',{}).get('categorymembers',[])],r.get('error',''));time.sleep(3)
