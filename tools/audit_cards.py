#!/usr/bin/env python3
"""Re-check every cached card (public/cards/wiki2) with card_guard; fetch Wikidata P31 in batches. Writes data/card_rejects.json (title -> reason) used by the server."""
import json,os,sys,glob,time
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));sys.path.insert(0,R);sys.path.insert(0,os.path.join(R,'tools'))
import card_guard
from build_rulers import S
cards=[json.load(open(f)) for f in glob.glob(os.path.join(R,'public','cards','wiki*','*.json'))]
cards=list({c['title']:c for c in cards if c.get('found')}.values())
q=[c['qid'] for c in cards if c.get('qid')];P={}
for i in range(0,len(q),50):
    for t in range(6):
        r=S.get('https://www.wikidata.org/w/api.php',params={'action':'wbgetentities','ids':'|'.join(q[i:i+50]),'props':'claims','format':'json'},timeout=60)
        if r.status_code==200:break
        time.sleep(5*(t+1))
    for k,e in r.json().get('entities',{}).items():
        P[k]=[x['mainsnak']['datavalue']['value']['id'] for x in e.get('claims',{}).get('P31',[]) if 'datavalue' in x['mainsnak']]
    time.sleep(.5)
rej={}
for c in cards:
    c['p31']=P.get(c.get('qid'),[]);why=card_guard.bad(c)
    if why:rej[c['title']]={'name':c['name'],'reason':why}
json.dump(rej,open(os.path.join(R,'data','card_rejects.json'),'w'),indent=1,ensure_ascii=False)
print(len(cards),'cards checked;',len(rej),'rejected')
for t,v in sorted(rej.items()):print(f"  {v['name']} -> {t}: {v['reason']}")
