#!/usr/bin/env python3
"""Clean Australia in the 1700-1815 snapshots (python3 tools/australia/build.py).
Why: historical-basemaps draws Australia c.1700-1815 as ~380 Aboriginal nation / language-group polygons that overlap each
other (sum of areas ~11% larger than their union) on top of a catch-all 'Australian aboriginal hunter-gatherers' shape,
so names and borders stack. Like tools/americas_1492, we:
  * merge all mainland shapes into one soft region 'Aboriginal Australia' (Tasmania: 'Aboriginal Tasmanians' / Palawa);
  * keep every nation/language-group name as an approximate-location marker (public/data/au_peoples.json, point =
    representative point of its original polygon), never as a hard border;
  * 1800 (covers 1788+): add the British colony of New South Wales using historical-basemaps' own 1815 NSW shape
    (the 1788 claim ran to 135 E); Aboriginal Australia is clipped so nothing overlaps;
  * 1815: NSW kept; the unnamed Tasmania shape is named Van Diemen's Land (settled 1803, part of NSW until 1825).
Originals are preserved in public/data/detail/world_<year>_australia_detail.geojson (not in index.json). Re-runnable."""
import json,os
from shapely.geometry import shape,mapping
from shapely.ops import unary_union
from shapely.geometry.polygon import orient
from shapely.geometry import MultiPolygon,Polygon
def cw(g):  # d3/globe.gl want clockwise exterior rings (else the shape covers the rest of the globe)
    if isinstance(g,Polygon):return orient(g,-1.0)
    if isinstance(g,MultiPolygon):return MultiPolygon([orient(p,-1.0) for p in g.geoms if p.area>0.01])
    return MultiPolygon([orient(p,-1.0) for p in getattr(g,'geoms',[]) if isinstance(p,Polygon)])
H=os.path.dirname(os.path.abspath(__file__));D=os.path.join(H,'..','..','public','data')
BOX=lambda s:110<s.x<156 and -45<s.y<-9
peoples={}
_d=os.path.join(D,'detail','world_1815_australia_detail.geojson')
_src=json.load(open(_d))['features'] if os.path.exists(_d) else json.load(open(os.path.join(D,'world_1815.geojson')))['features']
NSW_1815=next(f for f in _src if (f.get('properties') or {}).get('NAME')=='New South Wales')
for y in [1600,1650,1700,1715,1783,1800,1815]:
    p=os.path.join(D,f'world_{y}.geojson');det=os.path.join(D,'detail',f'world_{y}_australia_detail.geojson')
    cur=json.load(open(p))
    if not os.path.exists(det):
        os.makedirs(os.path.dirname(det),exist_ok=True)
        json.dump({'type':'FeatureCollection','features':[f for f in cur['features'] if f.get('geometry') and BOX(shape(f['geometry']).centroid)]},open(det,'w'),separators=(',',':'),ensure_ascii=False)
    orig=json.load(open(det))['features']
    rest=[f for f in cur['features'] if not (f.get('geometry') and BOX(shape(f['geometry']).centroid))]
    def S(f):return shape(f['geometry']).buffer(0)
    nsw=[f for f in orig if f['properties'].get('NAME')=='New South Wales']
    tas=[f for f in orig if 'Tasman' in str(f['properties'].get('NAME')) or (f['properties'].get('NAME') is None and S(f).bounds[1]<-40)]
    other=[f for f in orig if f not in nsw and f not in tas and f['properties'].get('NAME') and not (f['properties'].get('NAME') is None)]
    keep=[f for f in orig if f['properties'].get('NAME') is None and f not in tas]  # e.g. East Indies islands, salt lakes
    pts=[]
    for f in other:
        n=f['properties']['NAME']
        if 'hunter-gatherers' in n:continue
        q=S(f).representative_point();pts.append({'name':n,'lat':round(q.y,3),'lng':round(q.x,3)})
    peoples[y]=pts
    main=unary_union([S(f) for f in other])
    out=[]
    colony=nsw[0] if nsw else (NSW_1815 if y==1800 else None)
    if colony:
        cs=shape(colony['geometry']).buffer(0);main=main.difference(cs)
        out.append({'type':'Feature','properties':{**colony['properties'],'NAME':'New South Wales','SUBJECTO':'Kingdom of Great Britain' if y==1800 else colony['properties'].get('SUBJECTO')},'geometry':mapping(cw(cs))})
    out.append({'type':'Feature','properties':{'NAME':'Aboriginal Australia','BORDERPRECISION':1},'geometry':mapping(cw(main))})
    for f in tas:
        out.append({'type':'Feature','properties':{**f['properties'],'NAME':"Van Diemen's Land" if y==1815 else 'Aboriginal Tasmanians','BORDERPRECISION':1},'geometry':mapping(cw(S(f)))})
    out+=keep
    cur['features']=rest+out;json.dump(cur,open(p,'w'),separators=(',',':'),ensure_ascii=False)
    print(y,'kept',len(out),'markers',len(pts),'from',len(orig))
    if y==1700:pass
peoples[1815]=peoples[1800]  # the nations inside the 1815 NSW claim still existed; basemap just drops their names
json.dump({'_doc':'Approximate locations of Aboriginal nations / language groups as named in historical-basemaps (Australia 1700-1815). Points only; not borders. Built by tools/australia/build.py.','years':peoples},open(os.path.join(D,'au_peoples.json'),'w'),ensure_ascii=False,separators=(',',':'))
