#!/usr/bin/env python3
"""Rebuild the Americas in world_1492.geojson (one command: python3 tools/americas_1492/build.py).
Why: historical-basemaps' 1492 file draws the Americas as ~1750 overlapping polygons, many of them modern reservation,
band, treaty and Metis-settlement units ('(Oklahoma)', 'Rancheria', 'First Nation', ...), duplicates (Cherokee East vs
Oklahoma), and it has no Inca Empire at all. That layer can't be cleaned into a coherent 1492 map, so:
  * Americas polygons (first vertex west of 30W) are taken from world_1500.geojson (Aztec Empire, Inca Empire,
    Maya city-states, Mixtec, and the major peoples), which is the closest coherent snapshot.
  * Purepecha (Tarascan state), missing from 1500, is added from the 1492 'Purehno' polygon, clipped so it doesn't overlap.
  * The untouched original 1492 Americas layer is kept at public/data/detail/world_1492_americas_detail.geojson
    (not in index.json) as an optional detail layer for later.
  * Every dropped feature is logged to tools/americas_1492/removed.txt (counts + list).
Caveat: the Inca extent is from the 1500 snapshot; Inca expansion into today's Ecuador/Chile was still under way in 1492."""
import json,os,re,collections
from shapely.geometry import shape,mapping
from shapely.ops import unary_union
H=os.path.dirname(os.path.abspath(__file__));D=os.path.join(H,'..','..','public','data')
DET=os.path.join(D,'detail','world_1492_americas_detail.geojson')
def am(f):
    g=f['geometry']
    if not g:return False
    c=g['coordinates'];p=c[0][0] if g['type']=='Polygon' else c[0][0][0]
    return p[0]<-30
cur=json.load(open(os.path.join(D,'world_1492.geojson')))
if not os.path.exists(DET):  # first run: preserve the original Americas layer
    os.makedirs(os.path.dirname(DET),exist_ok=True)
    json.dump({'type':'FeatureCollection','features':[f for f in cur['features'] if am(f)]},open(DET,'w'),separators=(',',':'),ensure_ascii=False)
orig=json.load(open(DET))['features']
rest=[f for f in cur['features'] if not am(f)]
a1500=[f for f in json.load(open(os.path.join(D,'world_1500.geojson')))['features'] if am(f)]
named=unary_union([shape(f['geometry']).buffer(0) for f in a1500 if f['properties'].get('NAME')])
add=[]
for f in orig:
    if f['properties'].get('NAME')=='Purehno':
        g=shape(f['geometry']).buffer(0).difference(named)
        if not g.is_empty:
            m=mapping(g.simplify(0.01));add.append({'type':'Feature','properties':{'NAME':'Purépecha Empire','ABBREVN':'Purépecha','SUBJECTO':'Purépecha Empire','BORDERPRECISION':1,'PARTOF':'Purépecha Empire'},'geometry':json.loads(json.dumps(m))})
cur['features']=rest+a1500+add
json.dump(cur,open(os.path.join(D,'world_1492.geojson'),'w'),separators=(',',':'),ensure_ascii=False)
MOD=re.compile(r'\((Oklahoma|Reservation|.*Reservation.*)\)|Rancheria|First Nation|Treaty|M[eé]tis|Settlement|Confederated Tribes|Indian Community|Tribe of|Band of|Reservation|Pueblo of|Nation of',re.I)
kept={f['properties'].get('NAME') for f in a1500+add}
dropped=[f['properties'].get('NAME') or '(unnamed)' for f in orig]
cat=collections.Counter('modern administrative / reservation / treaty unit' if MOD.search(n) else 'people or territory (replaced by 1500 layer)' for n in dropped)
cnt=collections.Counter(dropped);dups={n:c for n,c in cnt.items() if c>1}
with open(os.path.join(H,'removed.txt'),'w') as o:
    o.write(f'1492 Americas: {len(orig)} original features replaced by {len(a1500)} from 1500 + {len(add)} added (Purépecha).\n')
    for k,v in cat.items():o.write(f'  {v:5d}  {k}\n')
    o.write(f'  {sum(c-1 for c in dups.values()):5d}  duplicate-name copies among them ({len(dups)} names)\n\nDROPPED (name x count):\n')
    for n in sorted(cnt):o.write(f'  {"[modern] " if MOD.search(n) else ""}{n}' + (f'  x{cnt[n]}' if cnt[n]>1 else '')+'\n')
print(open(os.path.join(H,'removed.txt')).read()[:600])
