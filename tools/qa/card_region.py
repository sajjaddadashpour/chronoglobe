#!/usr/bin/env python3
"""Sweep: does each card's story belong to the polygon's region and era? Flags (1) modern admin units (US state,
Philippine municipality...) shown before 1900, (2) stories naming a far-away country (e.g. a Louisiana polygon whose
card talks about the Philippines). Usage: python3 tools/qa/card_region.py [base_url] [year ...]  (default local, colonial years)"""
import json,sys,os,urllib.request,urllib.parse,re
from shapely.geometry import shape
R=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))));sys.path.insert(0,R)
import card_guard
B=sys.argv[1] if len(sys.argv)>1 and sys.argv[1].startswith('http') else 'http://localhost:8080'
YS=[int(a) for a in sys.argv[1:] if a.lstrip('-').isdigit()] or [1492,1530,1600,1650,1700,1715,1783,1800,1815]
# country keyword -> lon/lat box it belongs to
KW={'Philippines':(114,4,128,22),'Mexico':(-118,14,-86,33),'India':(66,6,98,36),'China':(73,18,135,54),'Japan':(128,30,146,46),'Brazil':(-75,-34,-34,6),
    'Australia':(112,-44,154,-10),'Indonesia':(94,-11,141,6),'Peru':(-82,-19,-68,0),'Canada':(-141,41,-52,84),'Africa':(-18,-35,52,38)}
bad=0
for y in YS:
    idx={e['year']:e['file'] for e in json.load(open(os.path.join(R,'public/data/index.json')))}
    g=json.load(open(os.path.join(R,'public/data',idx[y]))) if y in idx else None
    if not g:continue
    seen=set()
    for f in g['features']:
        n=(f.get('properties') or {}).get('NAME')
        if not n or n in seen or not f.get('geometry'):continue
        seen.add(n);c=shape(f['geometry']).representative_point()
        if not (-170<c.x<-30 or 110<c.x<180):continue  # Americas + Oceania focus (colonial)
        try:cd=json.load(urllib.request.urlopen(B+'/api/card?'+urllib.parse.urlencode({'name':n,'year':y}),timeout=60))
        except Exception as e:print('ERR',y,n,e);continue
        if not cd.get('found'):continue
        txt=(cd.get('description') or '')+' '+(cd.get('extract') or '')[:300]
        why=[]
        if cd.get('source')!='data' and card_guard.modern_admin(cd,y):why.append('modern admin: '+cd.get('description',''))
        for k,(x0,y0,x1,y1) in KW.items():
            if re.search(r'\b'+k+r'\b',txt[:200]) and not (k=='India' and 'Indies' in txt) and not (k=='China' and 'Brunei' in n) and not (x0-8<=c.x<=x1+8 and y0-8<=c.y<=y1+8) and not re.search(k,n):why.append('mentions '+k)
        if why:bad+=1;print(y,repr(n),'->',cd.get('title'),'|',why)
print('flagged',bad)
