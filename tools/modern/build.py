#!/usr/bin/env python3
"""Build modern snapshots (world_<year>.geojson) from Natural Earth admin-0 countries.
Usage:  python3 tools/modern/build.py 2015 2020 2025 2026     (needs: pip install shapely)
Source: Natural Earth 1:50m Admin 0 - Countries, pinned tag below (public domain)."""
import json,os,sys,urllib.request
from shapely.geometry import shape,mapping,box,Point
from shapely.ops import unary_union
NE_TAG='v5.1.2'
URL=f'https://raw.githubusercontent.com/nvkelso/natural-earth-vector/{NE_TAG}/geojson/ne_50m_admin_0_countries.geojson'
HERE=os.path.dirname(os.path.abspath(__file__));ROOT=os.path.join(HERE,'..','..');DATA=os.path.join(ROOT,'public','data')
CACHE=os.path.join(HERE,'.cache',f'ne_50m_admin_0_{NE_TAG}.geojson')
# plain English names that match historical-basemaps / Wikipedia titles
RENAME={'United States of America':'United States',"People's Republic of China":'China','Turkish Republic of Northern Cyprus':'Northern Cyprus',
 'East Timor':'East Timor','Australian Indian Ocean Territories':'Australian Indian Ocean Territories'}
# names that changed officially; (from_year, name). Latest entry with from_year <= snapshot year wins.
BY_YEAR={'Eswatini':[(0,'Swaziland'),(2018,'Eswatini')],            # renamed Apr 2018
 'Czech Republic':[(0,'Czech Republic'),(2016,'Czechia')],            # short name registered with UN 2016
 'North Macedonia':[(0,'Macedonia'),(2019,'North Macedonia')],        # Prespa agreement in force Feb 2019
 'Turkey':[(0,'Turkey'),(2022,'Türkiye')]}                            # UN name change Jun 2022
# Crimea: annexed by Russia in 2014, internationally recognised as Ukraine. NE's default view draws it inside Russia;
# we cut it out as its own feature flagged DISPUTED. The cut line (lat 46.05) approximates the Perekop isthmus.
DISP={'Kosovo':'Kosovo / Serbia','Falkland Islands':'United Kingdom / Argentina','British Indian Ocean Territory':'United Kingdom / Mauritius','Western Sahara':'Morocco / Sahrawi Arab Democratic Republic'}
CRIMEA_BOX=box(32.3,44.2,36.8,46.05)
def nm(en,year):
    en=RENAME.get(en,en)
    for fy,n in BY_YEAR.get(en,[(0,en)]):
        if fy<=year:out=n
    return out
def rnd(g,d=3):
    if isinstance(g,(list,tuple)):
        return [round(g[0],d),round(g[1],d)] if g and isinstance(g[0],float) else [rnd(x,d) for x in g]
    return g
def load():
    if not os.path.exists(CACHE):
        os.makedirs(os.path.dirname(CACHE),exist_ok=True);print('downloading',URL);urllib.request.urlretrieve(URL,CACHE)
    return json.load(open(CACHE))['features']
def build(year,feats):
    a3name={f['properties']['ADM0_A3']:nm(f['properties']['NAME_EN'],year) for f in feats}
    out=[]
    for f in feats:
        p=f['properties'];name=nm(p['NAME_EN'],year);geom=shape(f['geometry'])
        if p['NAME_EN']=='Antarctica':continue
        if year<2011 and p['NAME_EN'] in('South Sudan',):  # South Sudan independent 9 Jul 2011: merge into Sudan
            continue
        if year<2011 and p['NAME_EN']=='Sudan':
            geom=unary_union([geom]+[shape(g['geometry']) for g in feats if g['properties']['NAME_EN']=='South Sudan'])
        dis=None
        if p['NAME_EN'] in('Russia','Ukraine') and year>=2014:
            cr=geom.intersection(CRIMEA_BOX)
            if not cr.is_empty and cr.contains(Point(34.1,44.95)) if not cr.is_empty else False:
                geom=geom.difference(CRIMEA_BOX)
                out.append(feat('Crimea',year,cr.buffer(0),'Ukraine',disputed='Ukraine / Russia (annexed by Russia 2014; recognised internationally as Ukraine)'))
        sub=a3name.get(p['SOV_A3'],name) if p['TYPE'] in('Dependency','Country') else name
        out.append(feat(name,year,geom,sub,disputed=DISP.get(p['NAME_EN'],'status disputed' if p['TYPE']=='Disputed' else None)))
    return {'type':'FeatureCollection','features':out}
def feat(name,year,geom,sub,disputed=None):
    geom=geom.simplify(0.01,preserve_topology=True)
    props={'NAME':name,'ABBREVN':name,'SUBJECTO':sub,'BORDERPRECISION':3,'PARTOF':sub}
    if disputed:props['DISPUTED']=disputed
    g=mapping(geom);return {'type':'Feature','properties':props,'geometry':{'type':g['type'],'coordinates':rnd(g['coordinates'])}}
def main(years):
    feats=load();idxp=os.path.join(DATA,'index.json');idx=json.load(open(idxp))
    for y in years:
        fc=build(y,feats);fn=f'world_{y}.geojson'
        json.dump(fc,open(os.path.join(DATA,fn),'w'),ensure_ascii=False,separators=(',',':'))
        idx=[e for e in idx if e['year']!=y]+[{'year':y,'file':fn}]
        print(fn,len(fc['features']),'features',os.path.getsize(os.path.join(DATA,fn))//1024,'KB')
    idx.sort(key=lambda e:e['year']);json.dump(idx,open(idxp,'w'),indent=0)
    print('index.json now ends at',idx[-1]['year'],'- run tools/geofix (scan.mjs) to double-check winding')
if __name__=='__main__':main([int(a) for a in sys.argv[1:]] or [2026])
