"""Build public/data/sites.json from the curated list: Wikipedia title -> Wikidata coords (P625), image (P18), qid.
Dates are curated approximate occupation ranges (negative = BC), cross-checked against the Wikipedia summary text."""
import json,urllib.request,urllib.parse,re,os,time
UA={'User-Agent':'HistoryGlobe/0.4 (local educational)'}
def get(u):return json.load(urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=30))
out=[]
for t,a,b in json.load(open(os.path.join(os.path.dirname(__file__),'sites_curated.json'))):
    try:
        s=get('https://en.wikipedia.org/api/rest_v1/page/summary/'+urllib.parse.quote(t.replace(' ','_')))
        q=s['wikibase_item'];e=get(f'https://www.wikidata.org/wiki/Special:EntityData/{q}.json')['entities'][q]['claims']
        c=e.get('P625',[{}])[0].get('mainsnak',{}).get('datavalue',{}).get('value')
        img=e.get('P18',[{}])[0].get('mainsnak',{}).get('datavalue',{}).get('value')
        lat,lng=(c['latitude'],c['longitude']) if c else (s.get('coordinates',{}).get('lat'),s.get('coordinates',{}).get('lon'))
        if lat is None:print('NO COORDS',t);continue
        out.append({'title':s['title'],'qid':q,'lat':lat,'lng':lng,'start':a,'end':b,'approx':True,'img':img,'url':s['content_urls']['desktop']['page'],'desc':s.get('description','')})
        print('ok',t,round(lat,2),round(lng,2),bool(img))
    except Exception as ex:print('FAIL',t,ex)
json.dump(out,open(os.path.join(os.path.dirname(__file__),'..','public','data','sites.json'),'w'),indent=0,ensure_ascii=False)
print(len(out))
