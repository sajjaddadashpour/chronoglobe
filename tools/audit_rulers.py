#!/usr/bin/env python3
"""Coverage audit: for each snapshot polity (>=1M km2, or any 'major' mapped), does the card have a ruler and capital for the snapshot year?"""
import json,os,sys,math,glob
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));sys.path.insert(0,R)
import rulers_db
def ringarea(r):
    a=0
    for i in range(len(r)-1):
        x1,y1=r[i][:2];x2,y2=r[i+1][:2];a+=math.radians(x2-x1)*(2+math.sin(math.radians(y1))+math.sin(math.radians(y2)))
    return abs(a)*6378.137**2/2
def area(g):
    P=g['coordinates'] if g['type']=='MultiPolygon' else [g['coordinates']] if g['type']=='Polygon' else []
    return sum(max(0,ringarea(p[0])-sum(ringarea(h) for h in p[1:])) for p in P)
rows=[]
for f in glob.glob(os.path.join(R,'public','data','world_*.geojson')):
    t=os.path.basename(f)[6:-8];y=-int(t[2:]) if t.startswith('bc') else int(t)
    A={}
    for ft in json.load(open(f))['features']:
        n=ft['properties'].get('NAME')
        if n and ft['geometry']:A[n]=A.get(n,0)+area(ft['geometry'])
    for n,a in A.items():
        big=a>=1e6;mapped=n in rulers_db.REG['snapshots']
        if (y>=1500 and big) or mapped:
            L=rulers_db.lookup(n,y)
            rows.append({'year':y,'name':n,'km2':round(a),'big':big,'ruler':bool(L and L['rulers']),'capital':bool(L and L['capitals']),'polity':L and L['polity_id']})
def pct(R,k):return f"{100*sum(r[k] for r in R)/max(1,len(R)):.0f}%"
big=[r for r in rows if r['big'] and r['year']>=1500];maj=[r for r in rows if r['polity'] or r['name'] in rulers_db.REG['snapshots']]
print(f"since-1500 polities >=1M km2: {len(big)} (name,year) pairs; ruler {pct(big,'ruler')}, capital {pct(big,'capital')}")
print(f"mapped majors all eras: {len(maj)} pairs; ruler {pct(maj,'ruler')}, capital {pct(maj,'capital')}")
miss={}
for r in big:
    if not r['ruler']:miss.setdefault(r['name'],[]).append(r['year'])
print('gaps (>=1M km2 since 1500, no ruler):');[print(' ',n,v) for n,v in sorted(miss.items(),key=lambda x:-len(x[1]))]
json.dump(rows,open(os.path.join(R,'tools','.cache','audit.json'),'w'))
