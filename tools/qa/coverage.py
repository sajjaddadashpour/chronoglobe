#!/usr/bin/env python3
"""Per-continent card coverage audit. For key snapshot years, takes the largest polities whose shape sits in the
continent box and asks the card API what a visitor sees: sourced registry match, ruler, capital, story, portrait, image.
Usage: python3 tools/qa/coverage.py <continent> [base] > docs/coverage/<continent>-<tag>.json"""
import json,sys,os,urllib.request,urllib.parse
from shapely.geometry import shape
R=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
BOX={'europe':(-11,35,45,71),'mena':(-17,12,63,42),'africa':(-18,-35,52,12),'south-asia':(60,5,98,37),'east-asia':(95,-11,150,54),
     'central-asia':(46,36,95,56),'americas':(-170,-56,-30,72),'oceania':(110,-50,180,0)}
YEARS=[-500,1,400,800,1000,1200,1400,1500,1600,1700,1800,1900]
TOP=int(os.environ.get('TOP',12))
c=sys.argv[1];B=sys.argv[2] if len(sys.argv)>2 else 'http://localhost:8080';x0,y0,x1,y1=BOX[c]
idx={e['year']:e['file'] for e in json.load(open(os.path.join(R,'public/data/index.json')))}
rows=[]
for y in YEARS:
    y=min(idx,key=lambda k:abs(k-y))
    g=json.load(open(os.path.join(R,'public/data',idx[y])));A={}
    for f in g['features']:
        n=(f.get('properties') or {}).get('NAME')
        if not n or not f.get('geometry'):continue
        s=shape(f['geometry']).buffer(0);p=s.representative_point()
        if x0<=p.x<=x1 and y0<=p.y<=y1:A[n]=A.get(n,0)+s.area
    for n,_ in sorted(A.items(),key=lambda kv:-kv[1])[:TOP]:
        try:cd=json.load(urllib.request.urlopen(B+'/api/card?'+urllib.parse.urlencode({'name':n,'year':y}),timeout=90))
        except Exception as e:cd={'found':False,'reason':str(e)}
        R_=cd.get('rulers') or []
        rows.append({'year':y,'name':n,'found':bool(cd.get('found')),'registry':cd.get('source')=='data','ruler':bool(R_) or bool(cd.get('government')),
                     'capital':bool(cd.get('capitals')),'story':bool(cd.get('extract')),'portrait':any(r.get('portrait') or r.get('img') for r in R_),'image':bool(cd.get('image')),'title':cd.get('title') or cd.get('era')})
k=['found','registry','ruler','capital','story','portrait','image']
summ={x:sum(r[x] for r in rows) for x in k};summ['total']=len(rows)
print(json.dumps({'continent':c,'years':YEARS,'top':TOP,'summary':summ,'rows':rows},indent=1,ensure_ascii=False))
