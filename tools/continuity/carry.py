#!/usr/bin/env python3
"""Carry polities forward across snapshot gaps where history says they persisted (python3 tools/continuity/carry.py).
Each entry copies the shape from the nearest earlier snapshot, clipped so it never overlaps anything already drawn,
and tags it CARRIED_FROM / SOURCE / CONFIDENCE='carried-forward' (borders are the earlier map's, not new ones).
Originals are kept in public/data/detail/<file>.orig.geojson. Re-runnable."""
import json,os
from shapely.geometry import shape,mapping,Polygon,MultiPolygon
from shapely.geometry.polygon import orient
from shapely.ops import unary_union
D=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','public','data');W='https://en.wikipedia.org/wiki/'
CARRY=[ # name, from file, to files, source article
 ('Xiongnu','world_bc400.geojson',['world_bc323.geojson','world_bc300.geojson'],'Xiongnu'),
 ('Scythians','world_bc400.geojson',['world_bc323.geojson','world_bc300.geojson'],'Scythians'),
 ('Gojoseon','world_bc400.geojson',['world_bc323.geojson','world_bc300.geojson','world_bc200.geojson'],'Gojoseon'),
 ('Donghu tribes','world_bc400.geojson',['world_bc323.geojson','world_bc300.geojson'],'Donghu_people'),
 ('Late Jomon culture','world_bc400.geojson',['world_bc323.geojson','world_bc300.geojson'],'Jōmon_period'),
 ('Yayoi','world_bc400.geojson',['world_bc323.geojson','world_bc300.geojson'],'Yayoi_period'),
 ('Austronesians','world_bc400.geojson',['world_bc323.geojson','world_bc300.geojson'],'Austronesian_peoples'),
 ('Papuan neolithic farmers','world_bc400.geojson',['world_bc323.geojson','world_bc300.geojson'],'Papuan_people'),
 ('Proto-Tibetan cultures','world_bc400.geojson',['world_bc323.geojson','world_bc300.geojson'],'History_of_Tibet'),
 ('Proto-Thai cultures','world_bc400.geojson',['world_bc323.geojson','world_bc300.geojson'],'Tai_peoples'),
 ('Austro-Asiatic rice cultures','world_bc400.geojson',['world_bc323.geojson','world_bc300.geojson'],'Austroasiatic_languages'),
 ('Proto-Altaic pastoralists','world_bc400.geojson',['world_bc323.geojson','world_bc300.geojson'],'Eurasian_nomads'),
 ('Armenia','world_bc300.geojson',['world_bc200.geojson'],'Kingdom_of_Armenia_(antiquity)'),
 ('Atropatene','world_bc300.geojson',['world_bc200.geojson'],'Atropatene'),
 ('Saba','world_bc500.geojson',['world_bc400.geojson'],'Sabaeans'),
]
def cw(g):
    ps=[g] if isinstance(g,Polygon) else list(getattr(g,'geoms',[]))
    ps=[orient(p,-1.0) for p in ps if isinstance(p,Polygon) and p.area>0.01]
    return MultiPolygon(ps) if ps else None
def load(f):
    o=os.path.join(D,'detail',f.replace('.geojson','.orig.geojson'))
    if not os.path.exists(o):os.makedirs(os.path.dirname(o),exist_ok=True);json.dump(json.load(open(os.path.join(D,f))),open(o,'w'),separators=(',',':'),ensure_ascii=False)
    return json.load(open(o))
# CARVE: polities the basemap swallowed into a bigger neighbour; the earlier/later map's own shape is cut out of the victim(s).
CARVE=[ # new name, from file, source NAME, to files, victims, source article
 ('Gojoseon','world_bc300.geojson','Gojoseon',['world_bc200.geojson'],['Tungus'],'Gojoseon'),
 ('Goryeo','world_1200.geojson','Goryeo',['world_1279.geojson','world_1300.geojson'],['Great Khanate'],'Goryeo'),
 ('Korea','world_1492.geojson','Korea',['world_1400.geojson'],['Great Khanate'],'Joseon'),
 ('Korea under Japanese rule','world_1900.geojson','Korea',['world_1914.geojson','world_1920.geojson','world_1930.geojson','world_1938.geojson'],['Empire of Japan'],'Korea_under_Japanese_rule'),
]
cur={};log=[]
for n,src,tos,art in CARRY:
    sg=load(src) if src not in cur else cur[src]
    S=unary_union([shape(f['geometry']).buffer(0) for f in sg['features'] if f.get('geometry') and f['properties'].get('NAME')==n])
    if S.is_empty:log.append(('missing source',n,src));continue
    for t in tos:
        if t not in cur:cur[t]=load(t)
        g=cur[t]
        if any(f['properties'].get('NAME')==n for f in g['features'] if f.get('geometry')):continue
        taken=unary_union([shape(f['geometry']).buffer(0) for f in g['features'] if f.get('geometry') and f['properties'].get('NAME')])
        geom=cw(S.difference(taken))
        if not geom or geom.area<1:log.append(('no free room',n,t));continue
        g['features'].append({'type':'Feature','properties':{'NAME':n,'BORDERPRECISION':1,'CARRIED_FROM':src.replace('world_','').replace('.geojson',''),'SOURCE':W+art,'CONFIDENCE':'carried-forward'},'geometry':mapping(geom)})
        log.append(('carried',n,src,'->',t,round(geom.area,1)))
for n,src,sn,tos,vic,art in CARVE:
    sg=cur.get(src) or load(src)
    S=unary_union([shape(f['geometry']).buffer(0) for f in sg['features'] if f.get('geometry') and f['properties'].get('NAME')==sn])
    for t in tos:
        if t not in cur:cur[t]=load(t)
        g=cur[t]
        if any(f['properties'].get('NAME')==n for f in g['features'] if f.get('geometry')):continue
        others=unary_union([shape(f['geometry']).buffer(0) for f in g['features'] if f.get('geometry') and f['properties'].get('NAME') and f['properties'].get('NAME') not in vic])
        geom=S.difference(others)
        for f in g['features']:
            if f.get('geometry') and f['properties'].get('NAME') in vic:
                r=cw(shape(f['geometry']).buffer(0).difference(geom))
                if r:f['geometry']=mapping(r)
        geom=cw(geom)
        if not geom:log.append(('no room',n,t));continue
        g['features'].append({'type':'Feature','properties':{'NAME':n,'BORDERPRECISION':1,'CARRIED_FROM':src.replace('world_','').replace('.geojson',''),'SOURCE':W+art,'CONFIDENCE':'carried-forward'},'geometry':mapping(geom)})
        log.append(('carved',n,'->',t,round(geom.area,1)))
for t,g in cur.items():json.dump(g,open(os.path.join(D,t),'w'),separators=(',',':'),ensure_ascii=False)
for l in log:print(*l)
