#!/usr/bin/env python3
"""Second pass for rulers without a lead-image portrait: Wikidata P18 (image), else P94/P41? no - only P18 and P2910? Use P18 then 'coin' via P1442? Keep to P18 and Commons category coin search is NOT done (unverifiable).
Writes data/portraits_p18.json (merged by rulers_db)."""
import json,os,sys,re,time,urllib.parse,hashlib
sys.path.insert(0,os.path.dirname(__file__))
from build_rulers import S,cached,D,R
from build_media import api,jget,strip,OUT
P=json.load(open(os.path.join(D,'portraits.json')))
X=json.load(open(os.path.join(D,'portraits_p18.json'))) if os.path.exists(os.path.join(D,'portraits_p18.json')) else {}
ids=sys.argv[1:]
for pid in ids:
    recs=json.load(open(os.path.join(D,'rulers',pid+'.json')))['records'];n=0;miss=[]
    for r in recs:
        a=r['article']
        if a in P or a in X or 'wikipedia.org' not in a:continue
        t=urllib.parse.unquote(a.rsplit('/wiki/',1)[1]).replace('_',' ')
        def go():
            pg=api({'action':'query','prop':'pageprops','ppprop':'wikibase_item','titles':t,'redirects':1})['query']['pages'][0]
            q=pg.get('pageprops',{}).get('wikibase_item')
            if not q:return None
            e=jget('https://www.wikidata.org/wiki/Special:EntityData/%s.json'%q)['entities'][q]['claims']
            for prop in ('P18','P94','P154'):
                for c in e.get(prop,[]):
                    v=c['mainsnak'].get('datavalue',{}).get('value')
                    if v:return {'file':'File:'+v,'prop':prop}
            return None
        f=cached('p18:'+t,go)
        if not f:miss.append(r['name']);continue
        ii=api({'action':'query','prop':'imageinfo','iiprop':'extmetadata|url','iiurlwidth':320,'titles':f['file']},'commons.wikimedia.org')['query']['pages'][0]
        if 'imageinfo' not in ii:miss.append(r['name']);continue
        I=ii['imageinfo'][0];m=I['extmetadata']
        fn=hashlib.md5(t.encode()).hexdigest()[:12]+os.path.splitext(urllib.parse.urlparse(I['thumburl']).path)[1].lower();fp=os.path.join(OUT,fn)
        if not os.path.exists(fp):
            for k in range(6):
                rr=S.get(I['thumburl'],timeout=60)
                if rr.status_code==429:time.sleep(5*(k+1));continue
                rr.raise_for_status();open(fp,'wb').write(rr.content);break
        X[a]={'src':'portraits/'+fn,'commons_url':I['descriptionurl'],'file':f['file'],'via':'Wikidata '+f['prop'],
              'artist':strip(m.get('Artist',{}).get('value'))[:120],'license':strip(m.get('LicenseShortName',{}).get('value')),'what':strip(m.get('ImageDescription',{}).get('value'))[:200]}
        n+=1;json.dump(X,open(os.path.join(D,'portraits_p18.json'),'w'),indent=1,ensure_ascii=False)
    print(pid,'+',n,'still missing:',miss,flush=True)
