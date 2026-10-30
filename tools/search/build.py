"""Build public/data/search.json: a derived index (never hand-edited) for the site search box.
Inputs (all already sourced): public/data/index.json + snapshot geojsons (polity NAMEs per year),
data/polities.json (snapshot NAME -> polity / lineage) and data/rulers/*.json (ruler records with source_url).
Run: python3 tools/search/build.py"""
import json,os,glob
R=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
P=lambda *a:os.path.join(R,*a)
idx=json.load(open(P('public/data/index.json')))
names={}
for e in idx:
    gj=json.load(open(P('public/data',e['file'])))
    for f in gj['features']:
        n=(f.get('properties') or {}).get('NAME')
        if n and f.get('geometry'):names.setdefault(n,set()).add(e['year'])
yi={e['year']:i for i,e in enumerate(idx)}
reg=json.load(open(P('data/polities.json')))
lin={k:v for k,v in reg.get('lineages',{}).items()}
pol2names={}
for n,v in reg['snapshots'].items():
    ids=lin[v[8:]] if isinstance(v,str) and v.startswith('lineage:') else (v if isinstance(v,list) else [v])
    for i in ids:pol2names.setdefault(i,[]).append(n)
rulers=[];labels={}
for fn in sorted(glob.glob(P('data/rulers/*.json'))):
    d=json.load(open(fn));pid=d['polity_id'];cand=[n for n in pol2names.get(pid,[]) if n in names]
    if not cand:continue
    for r in d['records']:
        if r.get('start') is None:continue
        rulers.append([r['name'],r['start'],r.get('end') or r['start'],pid,r.get('title','')])
    labels[pid]=[d['label'],cand]
out={'_doc':'Derived by tools/search/build.py from snapshots, data/polities.json and data/rulers. Do not edit.',
     'years':[e['year'] for e in idx],'polities':[[n,[yi[y] for y in sorted(v)]] for n,v in sorted(names.items())],'rulers':rulers,'pol':labels}
json.dump(out,open(P('public/data/search.json'),'w'),ensure_ascii=False,separators=(',',':'))
print(len(out['polities']),'polities',len(rulers),'rulers',os.path.getsize(P('public/data/search.json'))//1024,'KB')

DN=json.load(open(P('data/display_names.json')));json.dump({k:v for k,v in DN.items() if not k.startswith('_')},open(P('public/data/display_names.json'),'w'),ensure_ascii=False)
