#!/usr/bin/env python3
"""Build data/rulers/<polity_id>.json from data/polities.json sources. Re-runnable; raw HTML cached in tools/.cache (gitignored)."""
import json,os,re,sys,time,urllib.parse,hashlib
sys.path.insert(0,os.path.dirname(__file__))
import wikilist,requests
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));D=os.path.join(R,'data')
C=os.path.join(R,'tools','.cache');os.makedirs(C,exist_ok=True)
S=wikilist.S
def cached(key,fn):
    p=os.path.join(C,hashlib.md5(key.encode()).hexdigest()+'.json')
    if os.path.exists(p):return json.load(open(p))
    for i in range(6):
        try:v=fn();break
        except requests.HTTPError as e:
            if e.response.status_code in(429,503):time.sleep(5*(i+1));continue
            raise
    json.dump(v,open(p,'w'));time.sleep(1);return v
BAD=re.compile(r'(Canonization|Empire|dynasty|Dynasty|period|Interregnum|^List of|Party|Republic|House of|Kingdom|Restoration|Revolution|Monarchy|Caliphate|Sultanate|Regency|Eteria|Council of|Occupation|War\b|Treaty|Battle|Uprising|Principality|Duchy|Union)',re.I)
def title_of(href):
    t=urllib.parse.unquote(href[2:].split('#')[0]).replace('_',' ')
    return re.sub(r'^(First |Second |Third )?[Pp]residency of ','',t)
def from_list(polity,src):
    rows=cached('wl:'+src['page'],lambda:wikilist.parse(src['page']))
    out=[];url='https://en.wikipedia.org/wiki/'+src['page']
    for r in rows:
        if not re.search(src['section'],r['section'] or ''):continue
        s,e=r['start'],r['end']
        if e is not None and s>e and s>0 and e>0:s,e=-s,-e   # BC reigns parsed without suffix
        if e is not None and (e<s or e-s>80):continue
        if r['href'] and ('redlink' in r['href'] or '?action' in r['href']):continue
        if r['href']:art=title_of(r['href'])
        else:  # table cell without a link: accept only if a Wikipedia article of that exact name exists and carries the reign years
            nm=re.sub(r'\s+',' ',re.split(r'[\[\(\n]',r['name'])[0]).strip()
            if not nm or len(nm)>60 or BAD.search(nm):continue
            try:t=page_text(nm.replace(' ','_'))
            except Exception:continue
            if str(abs(s)) not in t or (e is not None and str(abs(e)) not in t):continue
            art=nm
        if BAD.search(art):continue
        lo,hi=polity['start'],polity['end'] if polity['end'] is not None else 9999
        if (e if e is not None else s)<lo or s>hi:continue
        out.append({'name':art,'title':src['title'],'start':s,'end':e,'article':'https://en.wikipedia.org/wiki/'+urllib.parse.quote(art.replace(' ','_')),
                    'source_url':url,'source_name':'Wikipedia: '+src['page'].replace('_',' '),'confidence':'parsed-list'})
    return out
def wd_label(q):
    return cached('lab:'+q,lambda:S.get('https://www.wikidata.org/w/api.php',params={'action':'wbgetentities','ids':q,'props':'labels','languages':'en','format':'json'},timeout=30).json()['entities'][q]['labels'].get('en',{}).get('value'))
def from_wd(polity,src):
    q=f'''SELECT ?p ?pl ?s ?e ?a WHERE {{ ?p p:P39 ?st. ?st ps:P39 wd:{src["qid"]}. OPTIONAL{{?st pq:P580 ?s}} OPTIONAL{{?st pq:P582 ?e}}
      OPTIONAL{{?a schema:about ?p; schema:isPartOf <https://en.wikipedia.org/>}} SERVICE wikibase:label {{ bd:serviceParam wikibase:language "en". ?p rdfs:label ?pl }} }}'''
    def go():
        r=S.get('https://query.wikidata.org/sparql',params={'format':'json','query':q},timeout=90);r.raise_for_status();return r.json()['results']['bindings']
    rows=cached('wd:'+src['qid'],go);out=[];seen=set()
    yr=lambda v:(lambda m:(int(m[1]) if int(m[1])>0 else int(m[1])-1) if m else None)(re.match(r'([+-]?\d+)-',v)) if v else None
    lo,hi=polity['start'],polity['end'] if polity['end'] is not None else 9999
    for x in rows:
        s=yr(x.get('s',{}).get('value'));e=yr(x.get('e',{}).get('value'))
        if s is None:continue
        if e is not None and e<s:continue  # an end before the start is bad Wikidata data (as from_list and from_li already drop)
        if (e if e is not None else 9999)<lo or s>hi:continue
        pid=x['p']['value'].rsplit('/',1)[1];k=(pid,s)
        if k in seen:continue
        seen.add(k);art=x.get('a',{}).get('value');nm=x['pl']['value']
        if re.match(r'^Q\d+$',nm):
            if not art:continue
            nm=urllib.parse.unquote(art.rsplit('/',1)[1]).replace('_',' ')
        out.append({'name':nm,'title':src['title'],'start':s,'end':e,'article':art or 'https://www.wikidata.org/wiki/'+pid,'wikidata':pid,
                    'source_url':'https://www.wikidata.org/wiki/'+src['qid'],'source_name':'Wikidata: '+(wd_label(src['qid']) or src['qid'])+' (P39 position held)','confidence':'structured'})
    return out
def from_li(polity,src):
    """Bulleted ruler lists inside an article: '<Name> (YYYY–YYYY) ...'."""
    from bs4 import BeautifulSoup
    def go():
        soup=BeautifulSoup(wikilist.html(src['page']),'lxml');out=[]
        for li in soup.find_all('li'):
            t=li.get_text(' ',strip=True)
            if len(t)>400 or re.match(r'^[\u2191^]',t):continue
            m=re.match(r'^([^():\d\[]{2,70}?)\s*(?:\([^)]*?\)\s*)?[(:]\s*(?:ru:\s*)?(1[0-9]\d\d)\s*[–-]\s*(1[0-9]\d\d)',t)
            if not m:continue
            a=li.find('a',href=re.compile(r'^\./[^#?]+$'))
            href=a['href'] if a and a.get_text(strip=True) and a.get_text(strip=True) in m[1] else None
            out.append({'name':m[1].strip(' ,;'),'start':int(m[2]),'end':int(m[3]),'href':href})
        return out
    url='https://en.wikipedia.org/wiki/'+src['page'];res=[]
    lo,hi=polity['start'],polity['end'] if polity['end'] is not None else 9999
    for r in cached('li:'+src['page'],go):
        if re.match(r'^(None|Vassal|Russian|Independent|Protectorate|Part of)',r['name']):continue
        if r['end']<r['start'] or r['end']<lo or r['start']>hi or r['end']-r['start']>80:continue
        art='https://en.wikipedia.org/wiki/'+r['href'][2:] if r['href'] else url
        res.append({'name':r['name'],'title':src['title'],'start':r['start'],'end':r['end'],'article':art,'source_url':url,'source_name':'Wikipedia: '+src['page'].replace('_',' '),'confidence':'parsed-list'})
    return res
def page_text(page):
    from bs4 import BeautifulSoup
    return cached('txt:'+page,lambda:BeautifulSoup(wikilist.html(page),'lxml').get_text(' '))
def from_manual(polity,src):
    """Hand-entered records; kept only if the cited Wikipedia article text contains both years (checked at build time)."""
    out=[]
    for m in src['records']:
        chk=lambda pg:(lambda t:str(abs(m['start'])) in t and (m['end'] is None or str(abs(m['end'])) in t))(page_text(pg))
        try:
            ok=chk(m.get('verify',m['page']))
            if ok and m.get('verify_also'):ok=chk(m['verify_also'])
        except Exception as ex:print('  ! manual record page error, dropped:',m['page'],ex);continue  # multi-source: list page AND the ruler's own article must both carry the years
        if not ok:print('  ! manual record not verified, dropped:',m);continue
        u='https://en.wikipedia.org/wiki/'+urllib.parse.quote(m['page'])
        out.append({'name':m['name'],'title':m['title'],'start':m['start'],'end':m['end'],'article':u,'source_url':'https://en.wikipedia.org/wiki/'+urllib.parse.quote(m.get('verify',m['page'])),'source_name':'Wikipedia: '+m.get('verify',m['page']).replace('_',' '),'confidence':'curated-verified',**({'also_verified_in':'https://en.wikipedia.org/wiki/'+urllib.parse.quote(m['verify_also'])} if m.get('verify_also') else {})})
    return out
def yrs(s):
    out=[]
    for part in re.split(r'[;,]',s):
        ys=re.findall(r'(\d{3,4})s?|(present)',part)
        v=[int(a) if a else None for a,b in ys]
        if v and v[0] is not None:
            bc=bool(re.search(r'BC',part));f=lambda y:-y if (bc and y) else y
            out.append((f(v[0]),f(v[-1]) if len(v)>1 else v[0]))
    return out
def infobox_capitals(page):
    from bs4 import BeautifulSoup
    def go():
        s=BeautifulSoup(wikilist.html(page),'lxml');ib=s.find('table',class_=re.compile('infobox'))
        if not ib:return None
        for tr in ib.find_all('tr'):
            th=tr.find('th')
            if th and re.match(r'\s*Capital',th.get_text()):
                td=tr.find('td');return td.get_text(' ',strip=True) if td else None
    return cached('cap:'+page,go)
def capitals(p):
    if p.get('capitals_skip'):return []  # infobox capital text unparseable for this polity; show none rather than a garbled name
    url='https://en.wikipedia.org/wiki/'+urllib.parse.quote(p['article'])
    out=[]
    for m in p.get('capitals_manual',[]):
        t=page_text(m['page'])
        if str(abs(m['start'])) not in t:print('  ! capital not verified',m);continue
        u='https://en.wikipedia.org/wiki/'+urllib.parse.quote(m['page'])
        out.append({'name':m['name'],'start':m['start'],'end':m['end'],'source_url':u,'source_name':'Wikipedia: '+m['page'].replace('_',' '),'confidence':'curated-verified'})
    if out:return out
    for art in p.get('capital_articles',[p['article']]):out+=_infobox(p,art)
    return out
def _infobox(p,art):
    out=[];url='https://en.wikipedia.org/wiki/'+urllib.parse.quote(art)
    raw=infobox_capitals(art)
    if not raw:return out
    t=re.sub(r'\[[^\]]*\]','',raw);t=re.split(r'\d+°',t)[0]
    t=re.sub(r'\(([^()]*)\)',lambda m:m[0] if re.search(r'\d',m[1]) else '',t)
    for m in re.finditer(r'([^()|]+?)\s*(?:\(([^()]*)\)|$)',t):
        name=re.sub(r'\s+',' ',m[1]).strip(' ,;/');name=re.sub(r'^(and|then|later)\s+','',name)
        if not re.search(r'[A-Za-z]{3}',name) or len(name)>40 or name in('None','none','Varies'):continue
        a0=p['start'];b0=p['end'] if p['end'] is not None else 9999
        rs=yrs(m[2]) if m[2] else [(p['start'],p['end'])]
        for a,b in rs:
          if (b if b is not None else 9999)>=a0 and a<=b0:out.append({'name':name,'start':a,'end':b,'source_url':url,'source_name':'Wikipedia: '+art.replace('_',' ')+' (infobox)','confidence':'parsed-infobox'})
    return out
def from_country(polity,src):
    """Head-of-state (P1906) and head-of-government (P1313) offices of a Wikidata country item, then their P39 holders."""
    q=f'SELECT ?pos WHERE {{ wd:{src["qid"]} wdt:P1906|wdt:P1313 ?pos }}'
    def go():
        r=S.get('https://query.wikidata.org/sparql',params={'format':'json','query':q},timeout=90);r.raise_for_status();return r.json()['results']['bindings']
    out=[]
    for x in cached('wdc:'+src['qid'],go):
        pq=x['pos']['value'].rsplit('/',1)[1];lab=wd_label(pq) or 'Head of state'
        out+=from_wd(polity,{'qid':pq,'title':lab[0].upper()+lab[1:]})
    return out
def main(only=None):
    reg=json.load(open(os.path.join(D,'polities.json')))
    for p in reg['polities']:
        if only and p['id'] not in only:continue
        recs=[]
        for src in p['sources']:
            try:recs+={'wikipedia_list':from_list,'wikidata_position':from_wd,'manual':from_manual,'wikidata_country':from_country,'wikipedia_li':from_li}[src['type']](p,src)
            except Exception as ex:print('  !',p['id'],src,ex)
        hi=p['end'] if p['end'] is not None else 9999
        recs=[r for r in recs if r['start']<hi or r['start']==p['start']]
        for r in recs:
            r['polity_id']=p['id']
            if r['end'] is not None and r['end']>hi:r['end']=hi
        # de-duplicate same person+title overlapping (list vs manual)
        man={r['article'] for r in recs if r['confidence']=='curated-verified'}
        recs=[r for r in recs if r['confidence']=='curated-verified' or r['article'] not in man]
        D2={}
        for r in recs:D2.setdefault((r['name'],r['title'],r['start']),r)
        recs=list(D2.values())
        recs.sort(key=lambda r:(r['title'],r['start']))
        # one person, one title, back-to-back spans (e.g. Cyrus: King of Anshan 559-550 then 550-530 BC) -> one entry
        M=[]
        for r in recs:
            if M and M[-1]['title']==r['title'] and M[-1]['name']==r['name'] and M[-1]['end'] is not None and M[-1]['end']==r['start']:M[-1]['end']=r['end'];continue
            M.append(r)
        recs=M
        # sole holder ends when next begins, if end missing
        for a,b in zip(recs,recs[1:]):
            if a['title']==b['title'] and a['end'] is None and b['start']>=a['start']:a['end']=b['start'] if b['start']-a['start']<=60 else a['start']
        json.dump({'schema':1,'polity_id':p['id'],'label':p['label'],'start':p['start'],'end':p['end'],'records':recs},open(os.path.join(D,'rulers',p['id']+'.json'),'w'),indent=1,ensure_ascii=False)
        caps=capitals(p)
        json.dump({'schema':1,'polity_id':p['id'],'label':p['label'],'records':caps},open(os.path.join(D,'capitals',p['id']+'.json'),'w'),indent=1,ensure_ascii=False)
        print(p['id'],len(recs),[(c['name'],c['start'],c['end']) for c in caps],sorted({r['source_name'] for r in recs}))
if __name__=='__main__':main(sys.argv[1:] or None)
