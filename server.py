#!/usr/bin/env python3
"""Tiny server: static files from public/, POST /api/submit -> queue/ (pending review). Python 3 stdlib only."""
import urllib.request,urllib.parse,hashlib,http.server,json,os,uuid,datetime,re,email.parser,email.policy
ROOT=os.path.dirname(os.path.abspath(__file__));PUB=os.path.join(ROOT,'public');Q=os.environ.get('QUEUE_DIR',os.path.join(ROOT,'queue'))
MAX=15*1024*1024
UA={'User-Agent':'Chronoglobe/1.0 (https://chronoglobe.si; sajjaddadashpour@users.noreply.github.com)'}
CARDS=os.path.join(PUB,'cards')  # baked cache shipped with the image (read-only fallback)
CACHE=os.environ.get('CACHE_DIR',CARDS)  # writable cache; on Railway this lives on the volume
def cpath(kind,f):
    w=os.path.join(CACHE,kind,f)
    if os.path.exists(w):return w
    b=os.path.join(CARDS,kind,f)
    return b if os.path.exists(b) else w
import threading,time
import rulers_db,card_guard,atlas_db,labels,cite,places3d
import point,reports
RL={};RLK=threading.Lock()
def limited(ip,n=5,win=3600):
    now=time.time()
    with RLK:
        h=[t for t in RL.get(ip,[]) if now-t<win];full=len(h)>=n
        if not full:h.append(now)
        RL[ip]=h;return full
def client_ip(h):
    # Railway's edge overwrites X-Real-IP on every request, so a client cannot forge it. The old code took the
    # first X-Forwarded-For entry, which a client can set to anything to dodge the per-address limit.
    if os.environ.get('TRUST_X_REAL_IP','1')=='1' and h.headers.get('X-Real-IP'):return h.headers['X-Real-IP'].strip()[:64]
    return h.client_address[0]
SUBMIT_DAILY_MAX=int(os.environ.get('SUBMIT_DAILY_MAX','50'))          # all submissions, all addresses, per UTC day
SUBMIT_QUEUE_MAX=int(os.environ.get('SUBMIT_QUEUE_MAX_MB','500'))*1024*1024  # total size of queue/uploads
SUB={'day':'','n':0};SUBK=threading.Lock()
def queue_has_room(n):
    # A per-address limit alone can be beaten by many addresses; these global caps keep the volume from filling up.
    day=datetime.datetime.utcnow().strftime('%Y-%m-%d')
    up=os.path.join(Q,'uploads')
    used=sum(e.stat().st_size for e in os.scandir(up) if e.is_file()) if os.path.isdir(up) else 0
    with SUBK:
        if SUB['day']!=day:SUB.update(day=day,n=0)
        return SUB['n']<SUBMIT_DAILY_MAX and used+n<=SUBMIT_QUEUE_MAX
def note_submission():
    with SUBK:SUB['n']+=1
def image_ext(b):
    if b[:3]==b'\xff\xd8\xff':return '.jpg'
    if b[:8]==b'\x89PNG\r\n\x1a\n':return '.png'
    if b[:4]==b'RIFF' and b[8:12]==b'WEBP':return '.webp'
    if b[:6] in (b'GIF87a',b'GIF89a'):return '.gif'
    if b[:4] in (b'II*\x00',b'MM\x00*'):return '.tif'
    return None
def slug(n):return re.sub(r'[^a-z0-9]+','-',n.lower()).strip('-')[:60] or hashlib.md5(n.encode()).hexdigest()[:10]
def get(u):
    with urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=15) as r:return json.load(r)
def summary(t):
    try:return get('https://en.wikipedia.org/api/rest_v1/page/summary/'+urllib.parse.quote(t.replace(' ','_')))
    except Exception:return None
ALIAS={'Ming Chinese Empire':'Ming dynasty','Mali':'Mali Empire','Songhai':'Songhai Empire','Manchu Empire':'Qing dynasty','Han':'Han dynasty','Rome':'Roman Republic','Empire of Ghana':'Ghana Empire','Persia':'Qajar Iran','Maiou':'Maidu','Hopie':'Hopi','Serano':'Serrano people','Kawahsu':'Kawaiisu','Tenimo':'Tenino people'}
ALIAS.update(json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'public','data','nations.json')))['alias'])
ALIAS.update({k:v for k,v in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'data','card_aliases.json'))).items() if not k.startswith('_')})
MODERN={'Mali':1900,'Persia':1700}
def card(name,year=0):
    if name in ALIAS and year<MODERN.get(name,99999):name=ALIAS[name]
    cp=cpath('wiki2',slug(name)+'.json')
    if os.path.exists(cp):
        c=json.load(open(cp))
        # a 'not found' may be a transient Wikipedia error/rate limit: only trust it for 1h, then ask again
        if c.get('found') and card_guard.bad(c):return {'name':name,'found':False,'rejected':c.get('title'),'reason':card_guard.bad(c)}
        if c.get('found') or time.time()-os.path.getmtime(cp)<3600:return c
        cp=os.path.join(CACHE,'wiki2',slug(name)+'.json')
    s=summary(name)
    if not s or s.get('type')!='standard' or card_guard.BAD_DESC.search(s.get('description') or ''):
        # disambiguation or wrong kind of page: try the polity/people/culture forms of the name before free-text search
        base=name.strip()
        s=None
        for v in [] if '(' in name else (base+' dynasty',base+' Empire','Kingdom of '+base,base+' people',base+' peoples',base+' culture',base+' state',base):
            if not base.strip() or v==name:continue
            x=summary(v)
            if x and x.get('type')=='standard' and not card_guard.BAD_DESC.search(x.get('description') or ''):s=x;break
    if not s or s.get('type')!='standard':
        try:
            h=get('https://en.wikipedia.org/w/api.php?action=query&list=search&format=json&srlimit=1&srsearch='+urllib.parse.quote(name))['query']['search']
            t0=h[0]['title'] if h else ''
            import difflib
            ok=t0 and (difflib.SequenceMatcher(None,name.lower(),t0.lower()).ratio()>=0.6 or name.lower() in t0.lower())
            s=summary(t0) if ok else None
        except Exception:s=None
    c={'name':name,'found':bool(s and s.get('type')=='standard')}
    if c['found']:
        ex=s.get('extract','');sents=re.split(r'(?<=[.!?])\s+',ex)
        txt='';
        for x in sents:
            if len(txt)+len(x)>480:break
            txt+=x+' '
        c.update(title=s['title'],description=s.get('description',''),extract=txt.strip() or ex[:480],url=s['content_urls']['desktop']['page'],qid=s.get('wikibase_item'))
        caps=[]
        try:
            e=get(f"https://www.wikidata.org/wiki/Special:EntityData/{c['qid']}.json")['entities'][c['qid']]
            c['p31']=[x['mainsnak']['datavalue']['value']['id'] for x in e['claims'].get('P31',[]) if 'datavalue' in x['mainsnak']]
            ids=[x['mainsnak']['datavalue']['value']['id'] for x in e['claims'].get('P36',[]) if 'datavalue' in x['mainsnak']]
            if ids:
                L=get('https://www.wikidata.org/w/api.php?action=wbgetentities&format=json&props=labels&languages=en&ids='+'|'.join(ids[:5]))['entities']
                caps=[L[i]['labels'].get('en',{}).get('value') for i in ids[:5] if L[i].get('labels',{}).get('en')]
        except Exception:pass
        c['capitals']=list(dict.fromkeys(x for x in caps if x))
        why=card_guard.bad(c)
        if why:c={'name':name,'found':False,'rejected':c['title'],'reason':why}
    os.makedirs(os.path.dirname(cp),exist_ok=True);json.dump(c,open(cp,'w'),indent=1);return c
IMGD=os.path.join(PUB,'cards','img')
def pick_img(sl,year):
    # files: <slug>.webp|.jpg (any era) or <slug>--<fromYear>.webp (era-specific, BC as m123); choose latest fromYear <= year
    best=None;base=None
    for f in os.listdir(IMGD):
        b,e=os.path.splitext(f)
        if e not in('.webp','.jpg'):continue
        if b==sl:base=base if (base and base.endswith('.webp')) else f
        elif b.startswith(sl+'--'):
            t=b[len(sl)+2:];fy=-int(t[1:]) if t.startswith('m') else int(t) if t.isdigit() else None
            if fy is None:continue
            if fy<=year and (best is None or fy>best[0]):best=(fy,f)
            elif base is None and (best is None) :pass
    if best:return 'cards/img/'+best[1]
    if base:return 'cards/img/'+base
    eras=sorted((f for f in os.listdir(IMGD) if f.startswith(sl+'--')))
    return 'cards/img/'+eras[0] if eras else None
def wy(t):
    m=re.match(r'([+-]?\d+)-',t or '')
    if not m:return None
    y=int(m[1]);return y if y>0 else y-1   # astronomical -> our BC negatives (0 = 1 BC)
EXTRA_OFFICES={'Han dynasty':['Q268218'],'Ming dynasty':['Q268218'],'Tang dynasty':['Q268218'],'Song dynasty':['Q268218'],'Qing dynasty':['Q268218'],'Jin dynasty (1115–1234)':['Q268218'],'Byzantine Empire':['Q18577504'],'Holy Roman Empire':['Q181765'],'Mughal Empire':['Q15390704'],'Mamluk Sultanate':['Q4115925'],'England':['Q18810062'],'Kingdom of England':['Q18810062']}
def rulers(qid,title=''):
    cp=cpath('rulers',qid+'.json')
    if os.path.exists(cp):return json.load(open(cp))
    extra=' '.join('wd:'+x for x in EXTRA_OFFICES.get(title,[])) or 'wd:Q0'
    s=f"""SELECT ?person ?personLabel ?posLabel ?src ?start ?end ?img ?article WHERE {{
 {{ wd:{qid} p:P35 ?st. ?st ps:P35 ?person. BIND("P35" AS ?src) }}
 UNION {{ wd:{qid} p:P6 ?st. ?st ps:P6 ?person. BIND("P6" AS ?src) }}
 UNION {{ {{ wd:{qid} wdt:P1906|wdt:P1313 ?pos. }} UNION {{ VALUES ?pos {{ {extra} }} }} ?person p:P39 ?st. ?st ps:P39 ?pos. BIND("P39" AS ?src) }}
 OPTIONAL{{?st pq:P580 ?start}} OPTIONAL{{?st pq:P582 ?end}} OPTIONAL{{?person wdt:P18 ?img}}
 OPTIONAL{{?article schema:about ?person; schema:isPartOf <https://en.wikipedia.org/>}}
 SERVICE wikibase:label {{ bd:serviceParam wikibase:language "en". ?person rdfs:label ?personLabel. ?pos rdfs:label ?posLabel. }} }}"""
    try:b=get('https://query.wikidata.org/sparql?format=json&query='+urllib.parse.quote(s))['results']['bindings']
    except Exception as e:return {'error':str(e)[:100],'list':[]}
    seen={};
    for x in b:
        v=lambda k:x.get(k,{}).get('value')
        title=v('posLabel') or {'P35':'head of state','P6':'head of government'}.get(v('src'),'ruler')
        r={'qid':v('person').rsplit('/',1)[1],'name':v('personLabel'),'title':title,'start':wy(v('start')),'end':wy(v('end')),
           'img':v('img'),'url':v('article') or 'https://www.wikidata.org/wiki/'+v('person').rsplit('/',1)[1]}
        k=(r['qid'],r['title'],r['start'],r['end'])
        if k not in seen and not re.match(r'^Q\d+$',r['name'] or 'Q1'):seen[k]=r
    out={'list':sorted(seen.values(),key=lambda r:(r['start'] if r['start'] is not None else 99999))}
    os.makedirs(os.path.dirname(cp),exist_ok=True);json.dump(out,open(cp,'w'));return out
def for_year(qid,y,title=''):
    L=[r for r in rulers(qid,title)['list'] if r['start'] is not None]
    cur=[r for r in L if r['start']<=y and (r['end'] if r['end'] is not None else (r['start']+1 if r['start']==y else -1e9))>=y]
    by={}
    pq=set()
    for r in cur:
        if r['qid'] in pq:continue
        pq.add(r['qid']);by.setdefault(r['title'],r)  # one per office/person
    res=[]
    for t,r in list(by.items())[:3]:
        same=[x for x in L if x['title']==t and x['qid']!=r['qid']]
        prev=[x for x in same if x['start']<r['start']];nxt=[x for x in same if x['start']>r['start']]
        res.append({**r,'prev':prev[-1] if prev else None,'next':nxt[0] if nxt else None})
    return res
import gzip as _gz,re as _re2,threading as _th
_ZC={};_ZL=_th.Lock()
_ZT={'.geojson':'application/geo+json','.json':'application/json','.js':'application/javascript','.mjs':'text/javascript','.glb':'model/gltf-binary','.html':'text/html; charset=utf-8','.css':'text/css','.svg':'image/svg+xml'}
import math as _m
def _garea(c):  # signed spherical area (sum over rings), same orientation sense as the source; used only to compare
    if c and isinstance(c[0],(int,float)):return 0
    if c and isinstance(c[0],list) and c[0] and isinstance(c[0][0],(int,float)):
        t=0
        for k in range(len(c)-1):
            l1,p1=_m.radians(c[k][0]),_m.radians(c[k][1]);l2,p2=_m.radians(c[k+1][0]),_m.radians(c[k+1][1])
            t+=(l2-l1)*(2+_m.sin(p1)+_m.sin(p2))
        return t/2
    return sum(_garea(x) for x in c)
def _sa(r):  # planar signed area of a ring
    return sum(r[k][0]*r[k+1][1]-r[k+1][0]*r[k][1] for k in range(len(r)-1))/2
def _q3(o):  # quantise to 4 decimals (~11 m); a ring whose orientation or size changes keeps its original points,
    # because a flipped ring makes globe.gl paint the polygon over the whole globe (seen: Palas 1100 with 3 decimals)
    if o and isinstance(o[0],(int,float)):return [round(o[0],4),round(o[1],4)]
    if o and isinstance(o[0],list) and o[0] and isinstance(o[0][0],(int,float)):
        r=[]
        for pt in o:
            q=[round(pt[0],4),round(pt[1],4)]
            if not r or q!=r[-1]:r.append(q)
        a0,a1=_sa(o),_sa(r) if len(r)>=4 else 0
        if len(r)<4 or a0*a1<=0 or abs(a1)<abs(a0)*0.9 or abs(a1)>abs(a0)*1.1:return o
        return r
    return [_q3(x) for x in o]
def _zbody(fp,ext):
    st=os.stat(fp);k=(fp,st.st_mtime_ns,st.st_size)
    with _ZL:
        if _ZC.get(fp,(None,))[0]==k:return _ZC[fp][1:]
    raw=open(fp,'rb').read()
    if ext=='.geojson' and os.environ.get('QUANT','1')=='1':
        try:
            g=json.loads(raw)
            for f in g.get('features',[]):
                if f.get('geometry'):
                    o=f['geometry']['coordinates'];q=_q3(o)
                    if abs(_garea(q)-_garea(o))<=0.02*abs(_garea(o))+1e-9:f['geometry']['coordinates']=q  # guard: never ship a shape whose sphere area changed (flipped)
            raw=json.dumps(g,separators=(',',':'),ensure_ascii=False).encode()
        except Exception:pass
    z=_gz.compress(raw,6);et='"%x-%x"'%(st.st_mtime_ns,st.st_size)
    with _ZL:_ZC[fp]=(k,z,et)
    return z,et
class H(http.server.SimpleHTTPRequestHandler):
    def __init__(s,*a,**k):super().__init__(*a,directory=PUB,**k)
    def end_headers(s):
        if s.path.startswith(('/img/','/vendor/','/portraits/','/cards/img')):s.send_header('Cache-Control','public, max-age=604800')
        elif s.path.startswith('/places/') and '?v=' in s.path:s.send_header('Cache-Control','public, max-age=31536000, immutable')  # the address holds a sum of the contents (places3d.stamp)
        elif not s.path.startswith('/api/'):s.send_header('Cache-Control','no-cache')  # revalidate data/*.geojson etc. so users get fresh maps
        super().end_headers()
    def j(s,c,o):b=json.dumps(o).encode();s.send_response(c);s.send_header('Content-Type','application/json');s.send_header('Content-Length',len(b));s.end_headers();s.wfile.write(b)
    def cite(s,head=False):  # permanent place/year pages, change log, sitemap (docs/citing.md); True if it answered
        u=urllib.parse.urlparse(s.path);r=places3d.route(u.path) or cite.route(u.path,u.query) or point.route(u.path,u.query) or reports.route(u.path)
        if not r:return False
        code,ct,body=r
        if ct=='location':s.send_response(code);s.send_header('Location',body);s.send_header('Content-Length','0');s.end_headers();return True
        b=body.encode();s.send_response(code);s.send_header('Content-Type',ct+'; charset=utf-8');s.send_header('Content-Length',len(b));s.end_headers()
        if not head:s.wfile.write(b)
        return True
    def list_directory(s,path):s.send_error(404)  # folders have no page of their own
    def do_HEAD(s):
        if s.cite(head=True):return
        return super().do_HEAD()
    def do_GET(s):
        if s.path=='/healthz':return s.j(200,{'ok':True,'sites':os.path.exists(os.path.join(PUB,'data','sites.json'))})
        if s.path.startswith('/api/card'):
            q=urllib.parse.parse_qs(urllib.parse.urlparse(s.path).query);n=(q.get('name') or [''])[0][:120]
            if not n:return s.j(400,{'error':'name required'})
            y=int((q.get('year') or ['0'])[0] or 0)
            aid=atlas_db.resolve(n,y)
            if aid:  # pinned atlas chunk supersedes the ad-hoc rulers/capitals for this polity
                c={'name':n,'found':True,'source':'atlas','atlas_id':aid,'atlas_url':atlas_db.chunk_url(aid),'image':None}
                db=rulers_db.lookup(n,y)
                if db:c['image']=next((x for x in (pick_img(sl,y) for sl in db['image_slugs']) if x), None)
                return s.j(200,c)
            c=dict(card(n,y));im=pick_img(slug(c.get('title') or n),y)
            c['image']=im;db=rulers_db.lookup(n,y)
            if db:  # sourced data layer (data/, see data/SCHEMA.md) wins over live Wikidata guesses
                c['image']=next((x for x in (pick_img(sl,y) for sl in db['image_slugs']) if x),None)
                if not c['image'] and not rulers_db.is_lineage(n):c['image']=im  # same-name illustration is fine outside era lineages  # era-correct: never the alias's image
                for r in db['rulers']:
                    if r.get('portrait'):r['img']=r['portrait']['src']
                c.update(found=True,rulers=db['rulers'],capitals=db['capitals'],capital_records=db['capital_records'],era=db['polity'],label=db['label'],
                         dynasty_title=db['dynasty_title'],dynasty_list=db['dynasty_list'],data_sources=db['sources'],source='data',context=db['context'],government=db['government'])
                if not db['description']:  # fall back to the polity's own article summary, never an empty card
                    pc=card(db['article'].rsplit('/wiki/',1)[1].replace('_',' '),y)
                    if pc.get('found'):c.update(extract=pc.get('extract'),url=pc.get('url'),title=pc.get('title'),description=pc.get('description'))
                if db['description']:c['description']=None  # never keep the raw-name match's tagline (e.g. 'Luisiana' -> a town in the Philippines)
                if db['description']:c.update(extract=db['description']['text'],url=db['description']['source_url'],title=db['description']['source_name'].split(': ',1)[1].replace(' (CC BY-SA)',''))
                c.setdefault('url',db['article'])
            elif rulers_db.is_lineage(n):  # known lineage but no sourced polity for this year: never borrow another era's article/image
                c={'name':n,'found':False,'rulers':[],'image':None,'source':'none','reason':'no reliable source yet for this year'}
            else:
                if c.get('found') and card_guard.modern_admin(c,y):  # try the people/historic forms first
                    for v in (n+' people',n+' tribe',n+' (colony)','Colony of '+n,'Province of '+n):
                        x=card(v,y)
                        if x.get('found') and not card_guard.modern_admin(x,y) and x.get('title')!=c.get('title'):c=dict(x);break
                if c.get('found') and card_guard.modern_admin(c,y):
                    c={'name':n,'found':False,'rulers':[],'image':None,'source':'none','reason':'only a modern place of this name was found ('+(c.get('description') or '')+'); not shown for '+str(y)}
                else:
                    c['rulers']=for_year(c['qid'],y,c.get('title','')) if c.get('qid') else [];c['source']='wikidata-live'
                    if c.get('found'):  # one label system (docs/labels.md): a live Wikipedia/Wikidata card is not yet checked
                        c['label']=labels.site_label('polity','wikipedia-live')
                        for r in c['rulers']:r['label']=labels.site_label('ruler','wikidata-live')
            return s.j(200,c)
        if s.cite():return
        pth=urllib.parse.unquote(urllib.parse.urlparse(s.path).path)
        ext=os.path.splitext(pth)[1].lower()
        if pth=='/':pth,ext='/index.html','.html'
        fp=os.path.realpath(os.path.join(PUB,pth.lstrip('/')))
        if ext in _ZT and fp.startswith(os.path.realpath(PUB)+os.sep) and os.path.isfile(fp) and 'gzip' in (s.headers.get('Accept-Encoding') or ''):
            z,et=_zbody(fp,ext)
            if s.headers.get('If-None-Match')==et:s.send_response(304);s.send_header('ETag',et);s.end_headers();return
            s.send_response(200);s.send_header('Content-Type',_ZT[ext]);s.send_header('Content-Encoding','gzip');s.send_header('Vary','Accept-Encoding');s.send_header('ETag',et);s.send_header('Content-Length',len(z));s.end_headers();s.wfile.write(z);return
        return super().do_GET()
    def do_POST(s):
        if s.path=='/api/report':  # three choices about a place on a map (reports.py); the address is only counted, in memory
            try:n=int(s.headers.get('Content-Length',0))
            except ValueError:n=0
            if n<=0 or n>reports.MAX_BODY:return s.j(413,{'error':'send at or place, year and wrong, and nothing else'})
            body=s.rfile.read(n)
            ct=s.headers.get('Content-Type')
            code,ct,out=reports.too_many(ct) if limited('report '+client_ip(s),reports.PER_HOUR) else reports.post(body,ct);b=out.encode()
            s.send_response(code);s.send_header('Content-Type',ct+'; charset=utf-8');s.send_header('Content-Length',len(b));s.end_headers();s.wfile.write(b);return
        if s.path!='/api/submit':return s.j(404,{'error':'not found'})
        if os.environ.get('SUBMIT_DISABLED')=='1':return s.j(503,{'error':'map submissions are paused; please try again later'})
        try:n=int(s.headers.get('Content-Length',0))
        except ValueError:return s.j(400,{'error':'bad request'})
        if n<=0 or n>MAX:return s.j(413,{'error':'file too large (15 MB max)'})
        ip=client_ip(s)
        if limited(ip):return s.j(429,{'error':'too many submissions from your address; please try again in an hour'})
        if not queue_has_room(n):return s.j(503,{'error':'the review queue is full for today; please try again tomorrow'})
        raw=b'Content-Type: '+s.headers['Content-Type'].encode()+b'\r\n\r\n'+s.rfile.read(n)
        msg=email.parser.BytesParser(policy=email.policy.default).parsebytes(raw)
        f={};img=None
        for p in msg.iter_parts():
            name=p.get_param('name',header='content-disposition')
            if name=='image':img=(p.get_filename() or 'upload',p.get_payload(decode=True))
            else:f[name]=p.get_content().strip()
        if f.get('website'):return s.j(200,{'id':'ok','status':'pending'})  # honeypot: bots fill hidden field; pretend success, store nothing
        try:year=int(f.get('year',''))
        except ValueError:return s.j(400,{'error':'year must be a whole number'})
        if not img or not img[1] or not f.get('region') or not f.get('source'):return s.j(400,{'error':'image, region and source are required'})
        ext=image_ext(img[1])  # trust the file's own bytes, never its name
        if not ext:return s.j(415,{'error':'please upload a JPEG, PNG, WebP, GIF or TIFF image'})
        sid=datetime.datetime.utcnow().strftime('%Y%m%d-%H%M%S-')+uuid.uuid4().hex[:6]
        os.makedirs(os.path.join(Q,'uploads'),exist_ok=True)
        with open(os.path.join(Q,'uploads',sid+ext),'wb') as o:o.write(img[1])
        rec={'id':sid,'status':'pending','year':year,'region':f['region'][:200],'source':f['source'][:2000],'notes':f.get('notes','')[:2000],'image':'uploads/'+sid+ext,'original_filename':img[0][:200],'received_utc':datetime.datetime.utcnow().isoformat()+'Z'}
        with open(os.path.join(Q,'submissions.jsonl'),'a') as o:o.write(json.dumps(rec)+'\n')
        note_submission()
        s.j(200,{'id':sid,'status':'pending'})
if __name__=='__main__':
    port=int(os.environ.get('PORT',8080));print(f'listening on 0.0.0.0:{port}',flush=True)
    point.warm()
    http.server.ThreadingHTTPServer(('0.0.0.0',port),H).serve_forever()
