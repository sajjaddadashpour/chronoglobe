"""Read-only loader for Chronoglobe's sourced data layer (data/polities.json, data/rulers/*.json, data/capitals/*.json). See data/SCHEMA.md."""
import json,os,glob
import labels  # the one label system, public/data/labels.json (docs/labels.md)
D=os.path.join(os.path.dirname(os.path.abspath(__file__)),'data')
REG=json.load(open(os.path.join(D,'polities.json')))
POL={p['id']:p for p in REG['polities']}
def _load(kind):
    o={}
    for f in glob.glob(os.path.join(D,kind,'*.json')):
        d=json.load(open(f));o[d['polity_id']]=d['records']
    return o
RUL=_load('rulers');CAP=_load('capitals')
import re as _re0
for _rs in RUL.values():  # display names: drop Wikipedia disambiguation brackets, e.g. "Philip Wodehouse (colonial administrator)"; the article link keeps the full title
    for _r in _rs:_r["name"]=_re0.sub(r"\s*\((?![^)]*\d)[^)]*\)\s*$","",_r["name"]) or _r["name"]
def _j(f,dflt):
    f=os.path.join(D,f);return json.load(open(f)) if os.path.exists(f) else dflt
PORT={**_j('portraits_p18.json',{}),**_j('portraits.json',{}),**_j('portraits_manual.json',{})};DESC=_j('descriptions.json',{})
def _pic(r):
    p=PORT.get(r['article']);return {**r,'portrait':p} if p else r
def _in(s,e,y,open_end=9999):
    return s<=y and (e if e is not None else open_end)>=y
def polity_for(name,year):
    m=REG['snapshots'].get(name,[])
    if isinstance(m,str) and m.startswith('lineage:'):
        c=[POL[i] for i in REG['lineages'][m[8:]] if i in POL]
        hit=[p for p in c if _in(p['start'],p['end'],year)]
        return max(hit,key=lambda p:p['start']) if hit else None
    c=[POL[i] for i in m if i in POL]
    hit=[p for p in c if _in(p['start'],p['end'],year)]
    if hit:return hit[-1] if year>=hit[-1]['start'] else hit[0]
    return None
def is_lineage(name):
    m=REG['snapshots'].get(name);return isinstance(m,str)
def lookup(name,year):
    p=polity_for(name,year)
    if not p:return None
    R=RUL.get(p['id'],[]);cur=[r for r in R if _in(r['start'],r['end'],year)]
    # prefer one holder per title; a reign ending exactly at year loses to the one starting then
    by={}
    order=[x.get('title') for x in p['sources']]
    for r in sorted(cur,key=lambda r:r['start']):by[r['title']]=r
    seenp=set();by={t:r for t,r in by.items() if not (r['name'] in seenp or seenp.add(r['name']))}
    by=dict(sorted(by.items(),key=lambda kv:order.index(kv[0]) if kv[0] in order else 99))
    rul=[]
    for t,r in list(by.items())[:3]:
        same=[x for x in R if x['title']==t]
        i=same.index(r)
        rul.append({**_pic(r),'url':r['article'],'prev':same[i-1] if i>0 else None,'next':same[i+1] if i+1<len(same) else None,'label':labels.site_label('ruler',r['confidence'])})
    caps=[{**c,'label':labels.site_label('capital',c['confidence'])} for c in CAP.get(p['id'],[]) if _in(c['start'] if c['start'] is not None else -99999,c['end'],year)]
    main=rul[0]['title'] if rul else None
    dyn=[{'name':x['name'],'start':x['start'],'end':x['end'],'url':x['article'],'current':x in cur,'portrait':PORT.get(x['article']),'label':labels.site_label('ruler',x['confidence'])} for x in R if x['title']==main]
    desc=next((v for k,v in DESC.items() if k.startswith(p['id']+'@') and _in(v['start'],v['end'],year)),None) or DESC.get(p['id'])
    src={}
    if desc:src[desc['source_url']]={'name':desc['source_name'],'url':desc['source_url']}
    for x in rul+caps:src.setdefault(x['source_url'],{'name':x['source_name'],'url':x['source_url']})
    import re as _re
    slugs=p.get('image_slugs') or [_re.sub(r'[^a-z0-9]+','-',p['article'].lower().replace('_',' ')).strip('-')]
    if not rul and not caps and not p.get('government') and not desc and not is_lineage(name):return None  # a matched polity with its own sourced summary still gets its card (never a same-name stranger, e.g. 'Palas' -> German castle hall)  # sparse curated polity: let the live card speak rather than claim 'unknown'
    ctx=REG.get('contexts',{}).get(p.get('context'));ctx=ctx if ctx and _in(ctx['start'],ctx['end'],year) else None
    return {'context':ctx,'government':p.get('government'),'image_slugs':slugs,'polity':p['label'],'polity_id':p['id'],'label':labels.site_label('polity','registry'),'article':'https://en.wikipedia.org/wiki/'+p['article'],'rulers':rul,
            'capitals':[c['name'] for c in caps],'dynasty_title':main,'dynasty_list':dyn,'description':desc,'capital_records':caps,'sources':list(src.values())}
