import requests,re,io,pandas as pd
from bs4 import BeautifulSoup
S=requests.Session();S.headers['User-Agent']='Chronoglobe/0.3 (educational project) python-requests'
YR=re.compile(r'(?<![\d,.])(\d{3,4})(?!\d)(\s*(BC|BCE))?')
def html(page):
    r=S.get('https://en.wikipedia.org/api/rest_v1/page/html/'+page.replace(' ','_'),timeout=60);r.raise_for_status();return r.text
def years(t):
    out=[]
    t=re.sub(r'\[[^\]]*\]','',t)
    t=re.sub(r'\d+\s*(days?|years?|months?|weeks?|yrs)\b','',t)
    bc=bool(re.search(r'\b(BC|BCE)\b',t)) and not re.search(r'\b(AD|CE)\b',t)
    for m in YR.finditer(t):
        y=int(m[1])
        out.append(-y if bc else y)
    return out
SKIPH=re.compile(r'born|birth|death|died|life|age|spouse|consort|wife|portrait|image|signature|party|election|vice|predecessor|claim|notes|ref',re.I)
TIMEH=re.compile(r'reign|term|office|from|to|start|end|took|left|tenure|ruled|period|date|year|duration',re.I)
NAMEH=re.compile(r'name|monarch|ruler|king|shah|emperor|sultan|president|prime|holder|caliph|khan|pharaoh|tsar|czar|tsarina|queen|governor|viceroy|leader|regent|chairman|premier',re.I)
def parse(page,base=None):
    h=html(page);soup=BeautifulSoup(h,'lxml');out=[]
    heading='';
    for el in soup.find_all(['h2','h3','h4','table']):
        if el.name!='table':heading=el.get_text(' ',strip=True);continue
        if 'wikitable' not in (el.get('class') or []):continue
        try:df=pd.read_html(io.StringIO(str(el)),extract_links='all')[0]
        except Exception:continue
        cols=list(df.columns)
        def hn(c):
            if isinstance(c,tuple) and c and isinstance(c[0],tuple):return ' '.join(str(x[0]) for x in c if x and x[0])
            return str(c[0]) if isinstance(c,tuple) else str(c)
        H=[hn(c) for c in cols]
        Hs=[re.sub(r'\([^)]*\)','',x) for x in H]  # 'Name (Birth–Death)' is still a name column
        tcols=[i for i,x in enumerate(Hs) if TIMEH.search(x) and not SKIPH.search(x)]
        ncols=[i for i,x in enumerate(Hs) if NAMEH.search(x) and not SKIPH.search(x) and i not in tcols]
        inname=False
        if not tcols:  # reign years printed inside the Name cell (e.g. 'Grand Duke Vytenis 1295 – 1316')
            if not ncols:continue
            tcols=[ncols[0]];inname=True
        for _,row in df.iterrows():
            cells=[(v if isinstance(v,tuple) else (str(v),None)) for v in row.values]
            name=None;href=None
            for i in (ncols or [j for j in range(len(cells)) if not SKIPH.search(Hs[j])]):
                t,lk=cells[i];t=str(t)
                if inname and lk and lk.startswith('./') and not re.search(r'File:|cite_note',lk):
                    name=re.split(r'\d',re.sub(r'\[[^\]]*\]','',t))[0].strip(' ,;–-');href=lk;break
                t=re.sub(r'\([^)]*\d[^)]*\)','',t) if i in ncols else t  # drop '(c. 1102 – 1172)' life dates from a name cell
                if lk and lk.startswith('./') and not re.search(r'File:|^\./\d|cite_note',lk) and re.search(r'[a-z]{2}',t) and not years(t):
                    name=re.sub(r'\[[^\]]*\]','',t).strip();href=lk;break
            if not name and ncols:
                t=str(cells[ncols[0]][0]);name=re.sub(r'\[[^\]]*\]','',t).strip()
            ys=[]
            seen=set()
            for i in tcols:
                if id(cells[i]) in seen:continue
                ys+=years(str(cells[i][0]))
            if not name or name=='nan' or not ys:continue
            name=re.sub(r'\s*\(?(born|b\.|c\.)?\s*\d{3,4}.*$','',name).strip(' ,;') or name
            out.append({'name':name[:80],'href':href,'start':ys[0],'end':ys[-1] if len(ys)>1 else None,'section':heading,'page':page})
    return out
