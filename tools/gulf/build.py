#!/usr/bin/env python3
"""Persian Gulf islands per era (the basemap omits them). Run AFTER tools/continuity/carry.py.
Bahrain/Qeshm outlines come from the 2015 snapshot; Hormuz, Kish, Abu Musa and the Tunbs are approximate
small discs (BORDERPRECISION 0, APPROX_OUTLINE). Iran-held islands take the NAME of whichever polity holds Bandar Abbas in that snapshot."""
import json,os
from shapely.geometry import shape,mapping,Point,MultiPolygon
from shapely.geometry.polygon import orient
D=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','public','data');W='https://en.wikipedia.org/wiki/'
def ld(y):
    o=os.path.join(D,'detail',f'world_{y}.orig.geojson');p=os.path.join(D,f'world_{y}.geojson')
    if not os.path.exists(o):json.dump(json.load(open(p)),open(o,'w'),separators=(',',':'),ensure_ascii=False)
    return json.load(open(p))
ref=json.load(open(os.path.join(D,'world_2015.geojson')))['features']
def from2015(pt):
    p=Point(*pt)
    for f in ref:
        if not f.get('geometry'):continue
        for g in getattr(shape(f['geometry']),'geoms',[shape(f['geometry'])]):
            if g.contains(p):return g
disc=lambda x,y,r:Point(x,y).buffer(r,16)
ISL={'Bahrain':(from2015((50.55,26.05)),'Bahrain'),'Qeshm':(from2015((55.9,26.8)),'Qeshm'),
 'Hormuz':(disc(56.46,27.06,.05),'Hormuz_Island'),'Kish':(disc(53.98,26.53,.06),'Kish_Island'),
 'Abu Musa':(disc(55.03,25.87,.03),'Abu_Musa'),'Tunbs':(disc(55.3,26.26,.03),'Greater_and_Lesser_Tunbs')}
IRAN='@iran'
PLAN={ # year -> island -> holder NAME (IRAN = polity holding Bandar Abbas)
 1530:{'Bahrain':'Portuguese Bahrain','Hormuz':'Kingdom of Ormus','Qeshm':'Kingdom of Ormus','Kish':'Kingdom of Ormus'},
 1600:{'Bahrain':'Portuguese Bahrain','Hormuz':'Kingdom of Ormus','Qeshm':'Kingdom of Ormus','Kish':'Kingdom of Ormus'},
}
for y in (1650,1700,1715):PLAN[y]={'Bahrain':IRAN,'Hormuz':IRAN,'Qeshm':IRAN,'Kish':IRAN}
for y in (1783,1800,1815):PLAN[y]={'Bahrain':'Bahrain','Hormuz':IRAN,'Qeshm':IRAN,'Kish':IRAN}
for y in (1878,1880,1900,1914,1920,1930,1938,1945,1960):PLAN[y]={'Bahrain':'Bahrain','Hormuz':IRAN,'Qeshm':IRAN,'Kish':IRAN,'Abu Musa':'Trucial States','Tunbs':'Trucial States'}
for y in (1994,2000,2010):PLAN[y]={'Bahrain':'Bahrain','Hormuz':IRAN,'Qeshm':IRAN,'Kish':IRAN,'Abu Musa':IRAN,'Tunbs':IRAN}
for y in (2015,2020,2025,2026):PLAN[y]={'Hormuz':IRAN,'Kish':IRAN,'Abu Musa':IRAN,'Tunbs':IRAN}
BA=Point(56.27,27.19)
for y,m in PLAN.items():
    g=ld(y);F=[f for f in g['features'] if not f['properties'].get('GULF_ISLAND')]
    iran=min((f for f in F if f.get('geometry')),key=lambda f:shape(f['geometry']).buffer(0).distance(BA))['properties']['NAME']
    for isl,who in m.items():
        geo,art=ISL[isl];n=iran if who==IRAN else who
        F.append({'type':'Feature','properties':{'NAME':n,'BORDERPRECISION':0 if isl in('Hormuz','Kish','Abu Musa','Tunbs') else 1,'GULF_ISLAND':isl,'SOURCE':W+art,'APPROX_OUTLINE':isl not in('Bahrain','Qeshm')},'geometry':mapping(MultiPolygon([orient(geo,-1.0)]))})
    g['features']=F;json.dump(g,open(os.path.join(D,f'world_{y}.geojson'),'w'),separators=(',',':'),ensure_ascii=False);print(y,iran,m)
