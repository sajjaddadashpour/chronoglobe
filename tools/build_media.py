#!/usr/bin/env python3
"""Fetch ruler portraits (Wikipedia lead image -> Wikimedia Commons, with author+license) and polity descriptions (Wikipedia summary).
Writes data/portraits.json, data/descriptions.json, images to public/portraits/. Usage: build_media.py [polity_id ...]"""
import json,os,sys,re,time,urllib.parse,hashlib
sys.path.insert(0,os.path.dirname(__file__))
from build_rulers import S,cached,D,R
OUT=os.path.join(R,'public','portraits');os.makedirs(OUT,exist_ok=True)
def strip(h):return re.sub(r'\s+',' ',re.sub(r'<[^>]+>','',h or '')).strip()
def jget(url,params=None):
    for i in range(8):
        r=S.get(url,params=params,timeout=60)
        if r.status_code==429 or r.status_code>=500:time.sleep(4*(i+1));continue
        r.raise_for_status();time.sleep(.3);return r.json()
    raise RuntimeError('rate limited: '+url)
def api(params,host='en.wikipedia.org'):
    return jget(f'https://{host}/w/api.php',{**params,'format':'json','formatversion':2})
def portrait(article):
    t=urllib.parse.unquote(article.rsplit('/wiki/',1)[1]).replace('_',' ')
    if 'wikipedia.org' not in article:return None
    def go():
        q=api({'action':'query','prop':'pageimages','piprop':'name|thumbnail','pithumbsize':320,'titles':t,'redirects':1})
        pg=q['query']['pages'][0]
        if 'pageimage' not in pg:return None
        f='File:'+pg['pageimage']
        ii=api({'action':'query','prop':'imageinfo','iiprop':'extmetadata|url','titles':f},'commons.wikimedia.org')['query']['pages'][0]
        if 'imageinfo' not in ii:return None   # local (non-Commons, possibly non-free) file: skip
        m=ii['imageinfo'][0]['extmetadata']
        return {'thumb':pg['thumbnail']['source'],'commons_url':ii['imageinfo'][0]['descriptionurl'],'file':f,
                'artist':strip(m.get('Artist',{}).get('value'))[:120],'license':strip(m.get('LicenseShortName',{}).get('value')),
                'credit':strip(m.get('Credit',{}).get('value'))[:160],'what':strip(m.get('ImageDescription',{}).get('value'))[:200]}
    info=cached('pi2:'+t,go)
    if not info:return None
    ext=os.path.splitext(urllib.parse.urlparse(info['thumb']).path)[1].lower() or '.jpg'
    fn=hashlib.md5(t.encode()).hexdigest()[:12]+ext;fp=os.path.join(OUT,fn)
    if not os.path.exists(fp):
        for i in range(5):
            r=S.get(info['thumb'],timeout=60)
            if r.status_code==429:time.sleep(5*(i+1));continue
            r.raise_for_status();open(fp,'wb').write(r.content);break
        time.sleep(.5)
    return {**{k:info[k] for k in('commons_url','file','artist','license','what')},'src':'portraits/'+fn}
def main(only):
    reg=json.load(open(os.path.join(D,'polities.json')))
    P=json.load(open(os.path.join(D,'portraits.json'))) if os.path.exists(os.path.join(D,'portraits.json')) else {}
    DS=json.load(open(os.path.join(D,'descriptions.json'))) if os.path.exists(os.path.join(D,'descriptions.json')) else {}
    for p in reg['polities']:
        if only and p['id'] not in only:continue
        s=cached('sum:'+p['article'],lambda:jget('https://en.wikipedia.org/api/rest_v1/page/summary/'+urllib.parse.quote(p['article'])))
        if s.get('extract'):
            DS[p['id']]={'text':s['extract'][:700],'source_url':s['content_urls']['desktop']['page'],'source_name':'Wikipedia: '+s['title']+' (CC BY-SA)'}
        for ea in p.get('era_articles',[]):
            x=cached('sum:'+ea['article'],lambda:jget('https://en.wikipedia.org/api/rest_v1/page/summary/'+urllib.parse.quote(ea['article'])))
            if x.get('extract'):DS[p['id']+'@'+str(ea['start'])]={'text':x['extract'][:700],'source_url':x['content_urls']['desktop']['page'],'source_name':'Wikipedia: '+x['title']+' (CC BY-SA)','start':ea['start'],'end':ea['end']}
        if only and p['id'] in only and os.environ.get('DESC_ONLY'):
            json.dump(DS,open(os.path.join(D,'descriptions.json'),'w'),indent=1,ensure_ascii=False);continue
        recs=json.load(open(os.path.join(D,'rulers',p['id']+'.json')))['records']
        n=0
        cap=int(os.environ.get('PORTRAIT_MAX','0') or 0)  # limit network work for very long office-holder lists
        for r in (recs[-cap:] if cap else recs):
            if r['article'] in P:continue
            try:x=portrait(r['article'])
            except Exception as e:print('  !',r['name'],e);continue
            if x:P[r['article']]=x;n+=1
        print(p['id'],'portraits+',n,'/',len(recs),flush=True)
        json.dump(P,open(os.path.join(D,'portraits.json'),'w'),indent=1,ensure_ascii=False)
        json.dump(DS,open(os.path.join(D,'descriptions.json'),'w'),indent=1,ensure_ascii=False)
if __name__=='__main__':main(sys.argv[1:])
