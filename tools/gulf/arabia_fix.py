#!/usr/bin/env python3
"""Arabia fixes (idempotent): the 1938 basemap stacks 'Oman (British Raj)' and an 'India' piece (Musandam) on top of
'Muscat and Oman'. Oman was a sultanate under British influence, never part of British India, so the duplicates are dropped."""
import json,os
from shapely.geometry import shape
D=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','public','data')
p=os.path.join(D,'world_1938.geojson');g=json.load(open(p));n0=len(g['features'])
def arabia(f):
    s=shape(f['geometry']).buffer(0);
    if s.is_empty:return False
    q=s.representative_point();return 34<=q.x<=62 and 10<=q.y<=31
g['features']=[f for f in g['features'] if not(f.get('geometry') and (f['properties'].get('NAME')=='Oman (British Raj)' or (f['properties'].get('NAME')=='India' and arabia(f))))]
json.dump(g,open(p,'w'),separators=(',',':'),ensure_ascii=False);print('1938 dropped',n0-len(g['features']))
