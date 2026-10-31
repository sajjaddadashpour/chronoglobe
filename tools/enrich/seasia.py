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
("sea-sukhothai","Sukhothai Kingdom",1238,1438,"Sukhothai_Kingdom",[{"type":"manual","records":[{"name":'Si Inthrathit',"title":'King of Sukhothai',"start":1238,"end":1270,"page":'Si_Inthrathit'},{"name":'Ban Mueang',"title":'King of Sukhothai',"start":1270,"end":1279,"page":'Ban_Mueang'},{"name":'Ram Khamhaeng',"title":'King of Sukhothai',"start":1279,"end":1298,"page":'Ram_Khamhaeng'},{"name":'Loe Thai',"title":'King of Sukhothai',"start":1298,"end":1323,"page":'Loe_Thai'},{"name":'Ngua Nam Thum',"title":'King of Sukhothai',"start":1323,"end":1347,"page":'Ngua_Nam_Thum'},{"name":'Maha Thammaracha I',"title":'King of Sukhothai',"start":1347,"end":1368,"page":'Maha_Thammaracha_I'},{"name":'Maha Thammaracha II',"title":'King of Sukhothai',"start":1368,"end":1399,"page":'Maha_Thammaracha_II'},{"name":'Maha Thammaracha III',"title":'King of Sukhothai',"start":1399,"end":1419,"page":'Maha_Thammaracha_III'},{"name":'Maha Thammaracha IV',"title":'King of Sukhothai',"start":1419,"end":1438,"page":'Maha_Thammaracha_IV'}]}],["Sukhothai","Kingdom of Sukhotai"]),
("sea-ayutthaya","Ayutthaya Kingdom",1351,1767,"Ayutthaya_Kingdom",[{"type":"manual","records":[{"name":'Uthong',"title":'King of Ayutthaya',"start":1351,"end":1369,"page":'Uthong'},{"name":'Ramesuan',"title":'King of Ayutthaya',"start":1369,"end":1370,"page":'Ramesuan'},{"name":'Borommarachathirat I',"title":'King of Ayutthaya',"start":1370,"end":1388,"page":'Borommarachathirat_I'},{"name":'Thong Lan',"title":'King of Ayutthaya',"start":1388,"end":1388,"page":'Thong_Lan'},{"name":'Ramesuan',"title":'King of Ayutthaya',"start":1388,"end":1395,"page":'Ramesuan'},{"name":'Ramrachathirat',"title":'King of Ayutthaya',"start":1395,"end":1409,"page":'Ramrachathirat'},{"name":'Intharacha',"title":'King of Ayutthaya',"start":1409,"end":1424,"page":'Intharacha_(king_of_Ayutthaya)'},{"name":'Borommarachathirat II',"title":'King of Ayutthaya',"start":1424,"end":1448,"page":'Borommarachathirat_II'},{"name":'Borommatrailokkanat',"title":'King of Ayutthaya',"start":1448,"end":1488,"page":'Borommatrailokkanat'},{"name":'Borommarachathirat III',"title":'King of Ayutthaya',"start":1488,"end":1491,"page":'Borommarachathirat_III'},{"name":'Ramathibodi II',"title":'King of Ayutthaya',"start":1491,"end":1529,"page":'Ramathibodi_II'},{"name":'Borommarachathirat IV',"title":'King of Ayutthaya',"start":1529,"end":1533,"page":'Borommarachathirat_IV'},{"name":'Ratsadathirat',"title":'King of Ayutthaya',"start":1533,"end":1534,"page":'Ratsadathirat'},{"name":'Chairachathirat',"title":'King of Ayutthaya',"start":1534,"end":1546,"page":'Chairachathirat'},{"name":'Yotfa',"title":'King of Ayutthaya',"start":1546,"end":1548,"page":'Yotfa'},{"name":'Maha Chakkraphat',"title":'King of Ayutthaya',"start":1548,"end":1564,"page":'Maha_Chakkraphat'},{"name":'Mahinthrathirat',"title":'King of Ayutthaya',"start":1564,"end":1568,"page":'Mahinthrathirat'},{"name":'Maha Thammarachathirat',"title":'King of Ayutthaya',"start":1569,"end":1590,"page":'Maha_Thammaracha_(king_of_Ayutthaya)'},{"name":'Naresuan',"title":'King of Ayutthaya',"start":1590,"end":1605,"page":'Naresuan'},{"name":'Ekathotsarot',"title":'King of Ayutthaya',"start":1605,"end":1610,"page":'Ekathotsarot'},{"name":'Songtham',"title":'King of Ayutthaya',"start":1611,"end":1628,"page":'Songtham'},{"name":'Chetthathirat',"title":'King of Ayutthaya',"start":1628,"end":1629,"page":'Chetthathirat'},{"name":'Athittayawong',"title":'King of Ayutthaya',"start":1629,"end":1629,"page":'Athittayawong'},{"name":'Prasat Thong',"title":'King of Ayutthaya',"start":1629,"end":1656,"page":'Prasat_Thong'},{"name":'Narai',"title":'King of Ayutthaya',"start":1656,"end":1688,"page":'Narai'},{"name":'Phetracha',"title":'King of Ayutthaya',"start":1688,"end":1703,"page":'Phetracha'},{"name":'Suriyenthrathibodi',"title":'King of Ayutthaya',"start":1703,"end":1709,"page":'Suriyenthrathibodi'},{"name":'Thai Sa',"title":'King of Ayutthaya',"start":1709,"end":1733,"page":'Thai_Sa'},{"name":'Borommakot',"title":'King of Ayutthaya',"start":1733,"end":1758,"page":'Borommakot'},{"name":'Uthumphon',"title":'King of Ayutthaya',"start":1758,"end":1758,"page":'Uthumphon'},{"name":'Ekkathat',"title":'King of Ayutthaya',"start":1758,"end":1767,"page":'Ekkathat'}]}],["Ayutthaya"]),
("sea-rattanakosin","Rattanakosin Kingdom",1782,1932,"Rattanakosin_Kingdom",[L("Chakri_dynasty","King of Siam","^Monarchs$")],["Rattanakosin Kingdom"]),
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
("sea-voc","Dutch East India Company (VOC)",1602,1799,"Dutch_East_India_Company",[L("List_of_governors_of_the_Dutch_East_Indies","Governor-General of the Dutch East Indies (VOC)","^Dutch East India Company")],["Dutch East Indies","Netherlands Indies"]),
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
KEEP={"sea-voc","sea-dutch-east-indies"}  # sources curated from the governors list (see git history); keep on re-run
for i,l,s,e,a,src,names in SPEC:
    if i in KEEP and i in pol:src=pol[i]["sources"]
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
