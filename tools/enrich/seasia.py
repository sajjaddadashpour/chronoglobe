"""SE Asia enrichment: polities for map names that had no sourced card. Rulers only from Wikipedia list tables
or Wikidata P39 holders; build_rulers drops anything it can't parse/verify. QIDs resolved from the article (no hand-typed ids)."""
import json,requests
H={'User-Agent':'chronoglobe-build/1.0 (sajjaddadashpour@users.noreply.github.com)'}
def qid(a):
    r=requests.get('https://en.wikipedia.org/w/api.php',params={'action':'query','titles':a.replace('_',' '),'prop':'pageprops','redirects':1,'format':'json'},headers=H,timeout=30).json()
    return next(iter(r['query']['pages'].values()))['pageprops']['wikibase_item']
L=lambda page,title,sec='.':{"type":"wikipedia_list","page":page,"section":sec,"title":title}
C="COUNTRY"
SPEC=[
("sea-funan","Funan",50,627,"Funan",[],["Funan"]),
("sea-chenla","Chenla",550,802,"Chenla",[],["Chen-La"]),
("sea-khmer","Khmer Empire",802,1431,"Khmer_Empire",[L("List_of_monarchs_of_Cambodia","Khmer king")],["Khmer Empire"]),
("sea-champa","Champa",192,1832,"Champa",[L("King_of_Champa","King of Champa")],["Champa","Champa City States"]),
("sea-dvaravati","Dvaravati",600,1100,"Dvaravati",[],["Dvaravati"]),
("sea-lavo","Lavo Kingdom",648,1388,"Lavo_Kingdom",[],["Lavo","Lopburi Kingdom"]),
("sea-haripunjaya","Hariphunchai",629,1292,"Hariphunchai",[],["Harapunchai","Haripunjaya"]),
("sea-sukhothai","Sukhothai Kingdom",1238,1438,"Sukhothai_Kingdom",[L("Sukhothai_Kingdom","King of Sukhothai")],["Sukhothai","Kingdom of Sukhotai"]),
("sea-ayutthaya","Ayutthaya Kingdom",1351,1767,"Ayutthaya_Kingdom",[],["Ayutthaya"]),
("sea-rattanakosin","Rattanakosin Kingdom",1782,1932,"Rattanakosin_Kingdom",[],["Rattanakosin Kingdom"]),
("sea-lanna","Lan Na",1292,1775,"Lan_Na",[L("List_of_rulers_of_Lan_Na","King of Lan Na")],["Lan Na"]),
("sea-pyu","Pyu city-states",-200,1050,"Pyu_city-states",[],["Pyu state"]),
("sea-pagan","Pagan Kingdom",849,1297,"Pagan_Kingdom",[L("List_of_Burmese_monarchs","King of Pagan","^(Pagan Empire|Early Pagan)")],["Bagan","Pagan","Kingdom of Pagan"]),
("sea-mon","Hanthawaddy kingdom",1287,1552,"Hanthawaddy_kingdom",[L("List_of_Burmese_monarchs","King of Hanthawaddy","^Hanthawaddy")],["Pegu","Mon States","Mon state"]),
("sea-arakan","Kingdom of Mrauk U",1429,1785,"Kingdom_of_Mrauk_U",[L("List_of_Burmese_monarchs","King of Mrauk-U","^Mrauk-U")],["Arakan"]),
("sea-shan","Shan States",1215,1948,"Shan_States",[],["Shan states"]),
("sea-srivijaya","Srivijaya",650,1288,"Srivijaya",[],["Srivijaya Empire"]),
("sea-kediri","Kediri Kingdom",1042,1222,"Kediri_Kingdom",[],["Kediri"]),
("sea-mataram","Mataram Sultanate",1587,1755,"Mataram_Sultanate",[],["Mataram"]),
("sea-malacca","Malacca Sultanate",1400,1511,"Malacca_Sultanate",[L("Malacca_Sultanate","Sultan of Malacca")],["Malacca"]),
("sea-aceh","Aceh Sultanate",1496,1903,"Aceh_Sultanate",[L("Sultan_of_Aceh","Sultan of Aceh")],["Aceh"]),
("sea-brunei-sultanate","Bruneian Sultanate",1368,1888,"Bruneian_Empire",[L("Sultan_of_Brunei","Sultan of Brunei")],["Brunei"]),
("sea-dutch-east-indies","Dutch East Indies",1800,1949,"Dutch_East_Indies",[L("List_of_governors_of_the_Dutch_East_Indies","Governor-General of the Dutch East Indies","^Dutch government")],["Dutch East Indies","Netherlands Indies"]),
("sea-malaya","British Malaya",1826,1957,"British_Malaya",[],["Malaya"]),
("sea-tonkin","Tonkin (French protectorate)",1883,1945,"Tonkin_(French_protectorate)",[],["Tonkin"]),
("sea-lan-xang","Lan Xang",1353,1707,"Lan_Xang",[],["Laotian states"]),
("c-brunei","Brunei",1984,None,"Brunei",C,["Brunei"]),
("c-cambodia","Cambodia",1953,None,"Cambodia",C,["Cambodia"]),
("c-laos","Laos",1953,None,"Laos",C,["Laos"]),
("c-singapore","Singapore",1965,None,"Singapore",C,["Singapore"]),
("c-east-timor","Timor-Leste",2002,None,"East_Timor",C,["East Timor"]),
]

d=json.load(open('data/polities.json'));pol={p['id']:p for p in d['polities']};S=d['snapshots'];ids=[]
for i,l,s,e,a,src,names in SPEC:
    if src==C:src=[{"type":"wikidata_country","qid":qid(a)}]
    p={"id":i,"label":l,"start":s,"end":e,"article":a,"sources":src}
    if i in pol:pol[i].update(p)
    else:d['polities'].append(p);pol[i]=p
    ids.append(i)
    for n in names:
        cur=S.get(n)
        if isinstance(cur,str):continue
        cur=cur or []
        if i not in cur:cur.append(i)
        S[n]=sorted(cur,key=lambda x:pol[x]['start'])
json.dump(d,open('data/polities.json','w'),indent=1,ensure_ascii=False)
open('tools/enrich/seasia.ids','w').write(' '.join(ids));print(len(ids))
