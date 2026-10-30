"""Build public/data/sites.json from the curated list: Wikipedia title -> Wikidata coords (P625), image (P18), qid.
Dates are curated approximate occupation ranges (negative = BC), cross-checked against the Wikipedia summary text."""
import json,urllib.request,urllib.parse,re,os,time
UA={'User-Agent':'HistoryGlobe/0.4 (local educational)'}
def get(u):return json.load(urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=30))
out=[];skipped=[];import sys
for t,a,b in json.load(open(os.path.join(os.path.dirname(__file__),'sites_curated.json'))):
    try:
        s=get('https://en.wikipedia.org/api/rest_v1/page/summary/'+urllib.parse.quote(t.replace(' ','_')))
        q=s['wikibase_item'];e=get(f'https://www.wikidata.org/wiki/Special:EntityData/{q}.json')['entities'][q]['claims']
        c=e.get('P625',[{}])[0].get('mainsnak',{}).get('datavalue',{}).get('value')
        img=e.get('P18',[{}])[0].get('mainsnak',{}).get('datavalue',{}).get('value')
        lat,lng=(c['latitude'],c['longitude']) if c else (s.get('coordinates',{}).get('lat'),s.get('coordinates',{}).get('lon'))
        if lat is None:skipped.append((t,'no coordinates'));continue
        out.append({'title':s['title'],'qid':q,'lat':lat,'lng':lng,'start':a,'end':b,'approx':True,'img':img,'url':s['content_urls']['desktop']['page'],'desc':s.get('description',''),'curated':t})
        print('ok',t,round(lat,2),round(lng,2),bool(img))
    except Exception as ex:skipped.append((t,repr(ex)))
json.dump(out,open(os.path.join(os.path.dirname(__file__),'..','public','data','sites.json'),'w'),indent=0,ensure_ascii=False)
print(len(out),'built')
ren=[(o['curated'],o['title']) for o in out if o['curated']!=o['title']]
if ren:print('renamed by Wikipedia redirect:',*[f'  {a} -> {b}' for a,b in ren],sep='\n')
if skipped:
    print('\n!!!!! SKIPPED',len(skipped),'SITES !!!!!',*[f'  {t}: {why}' for t,why in skipped],sep='\n',file=sys.stderr);sys.exit(1)
