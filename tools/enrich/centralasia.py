"""Central Asia enrichment: polities for map names that had no sourced card. Rulers only from Wikipedia list tables
or Wikidata P39 holders; build_rulers drops anything it can't parse/verify. QIDs resolved from the article (no hand-typed ids)."""
import json,requests
H={'User-Agent':'chronoglobe-build/1.0 (sajjaddadashpour@users.noreply.github.com)'}
def qid(a):
    r=requests.get('https://en.wikipedia.org/w/api.php',params={'action':'query','titles':a.replace('_',' '),'prop':'pageprops','redirects':1,'format':'json'},headers=H,timeout=30).json()
    return next(iter(r['query']['pages'].values()))['pageprops']['wikibase_item']
L=lambda page,title,sec='.':{"type":"wikipedia_list","page":page,"section":sec,"title":title}
C="COUNTRY"
SPEC=[
("ca-xiongnu","Xiongnu",-209,91,"Xiongnu",[],["Xiongnu","Southern Xiongnu"]),
("ca-yuezhi","Yuezhi",-500,30,"Yuezhi",[],["Yuezhi"]),
("ca-saka","Saka",-900,400,"Saka",[],["Saces"]),
("ca-scythians","Scythians",-900,300,"Scythians",[],["Scythians"]),
("ca-sarmatians","Sarmatians",-500,400,"Sarmatians",[],["Sarmates"]),
("ca-greco-bactria","Greco-Bactrian Kingdom",-256,-120,"Greco-Bactrian_Kingdom",[],["Bactria"]),
("ca-rouran","Rouran Khaganate",330,555,"Rouran_Khaganate",[],["Ruanruan"]),
("ca-huns","Huns",370,469,"Huns",[],["Hunnic Empire","Huns"]),
("ca-gokturks","First Turkic Khaganate",552,603,"First_Turkic_Khaganate",[],["Göktürks"]),
("ca-western-turks","Western Turkic Khaganate",581,742,"Western_Turkic_Khaganate",[],["Western Gokturk Khaganate"]),
("ca-uyghur","Uyghur Khaganate",744,840,"Uyghur_Khaganate",[],["Uyghurs"]),
("ca-karluks","Karluks",600,1200,"Karluks",[],["Karluks"]),
("ca-oghuz","Oghuz Yabgu State",750,1055,"Oghuz_Yabgu_State",[],["Oghuz","Oghuz Turks"]),
("ca-kimek","Kimek–Kipchak confederation",743,1050,"Kimek–Kipchak_confederation",[],["Kimek-Kipchak khaganate"]),
("ca-cuman","Cumania",1060,1241,"Cumania",[],["Cuman-Kipchak confederation","Cuman Khanates"]),
("ca-karakhanid","Kara-Khanid Khanate",840,1212,"Kara-Khanid_Khanate",[],["Karkhanids"]),
("ca-kara-khitai","Qara Khitai",1124,1218,"Qara_Khitai",[],["Kara Khitai Khaganate"]),
("ca-khwarazm","Khwarazmian Empire",1077,1231,"Khwarazmian_Empire",[L("Khwarazmian_Empire","Khwarazmshah")],["Khwarazmian dynasty","Kwarezm","Kwarazm"]),
("ca-mongol-empire","Mongol Empire",1206,1368,"Mongol_Empire",[L("List_of_Mongol_rulers","Great Khan of the Mongols","^Great Khans")],["Mongol Empire","Great Khanate","Mongols"]),
("ca-golden-horde","Golden Horde",1242,1502,"Golden_Horde",[L("List_of_Mongol_rulers","Khan of the Golden Horde","Blue Horde")],["Golden Horde","Khanate of the Golden Horde","Blue Horde","White Horde"]),
("ca-chagatai","Chagatai Khanate",1225,1680,"Chagatai_Khanate",[L("List_of_Chagatai_khans","Khan of the Chagatai Khanate","^Khans of the Chagatai")],["Chagatai Khanate"]),
("ca-oirat","Four Oirat",1399,1634,"Four_Oirat",[],["Oirat Confederation"]),
("ca-nogai","Nogai Horde",1440,1634,"Nogai_Horde",[],["Nogai Horde"]),
("ca-kazan","Khanate of Kazan",1438,1552,"Khanate_of_Kazan",[L("List_of_Kazan_khans","Khan of Kazan")],["Kazan Khanate"]),
("ca-astrakhan","Astrakhan Khanate",1466,1556,"Astrakhan_Khanate",[L("List_of_Astrakhan_khans","Khan of Astrakhan")],["Astrakhan Khanate"]),
("ca-sibir","Khanate of Sibir",1490,1598,"Khanate_of_Sibir",[],["Khanate of Sibir"]),
("ca-saffarid","Saffarid dynasty",861,1003,"Saffarid_dynasty",[L("Saffarid_dynasty","Saffarid emir")],["Saffarids"]),
("ca-tibetan-empire","Tibetan Empire",618,842,"Tibetan_Empire",[L("List_of_emperors_of_Tibet","Tsenpo of Tibet")],["Tibetan Empire","Tufan Empire"]),
("ca-zhangzhung","Zhangzhung",-500,625,"Zhangzhung",[],["Zhangzhung Kingdom"]),
("c-kyrgyzstan","Kyrgyzstan",1991,None,"Kyrgyzstan",C,["Kyrgyzstan"]),
("c-tajikistan","Tajikistan",1991,None,"Tajikistan",C,["Tajikistan"]),
]

d=json.load(open('data/polities.json'));pol={p['id']:p for p in d['polities']};S=d['snapshots'];ids=[]
CAPS={"ca-greco-bactria":[{"name":"Bactra","start":-256,"end":-120,"page":"Greco-Bactrian_Kingdom"}],
 "ca-gokturks":[{"name":"Ötüken","start":552,"end":603,"page":"First_Turkic_Khaganate"}],
 "ca-western-turks":[{"name":"Suyab","start":581,"end":742,"page":"Western_Turkic_Khaganate"}],
 "ca-uyghur":[{"name":"Ordu-Baliq","start":744,"end":840,"page":"Uyghur_Khaganate"}],
 "ca-golden-horde":[{"name":"Sarai","start":1242,"end":1502,"page":"Golden_Horde"}]}
SKIP={"ca-rouran","ca-kimek","ca-chagatai","ca-sibir","ca-scythians"}
for i,l,s,e,a,src,names in SPEC:
    if src==C:src=[{"type":"wikidata_country","qid":qid(a)}]
    p={"id":i,"label":l,"start":s,"end":e,"article":a,"sources":src}
    if i in CAPS:p["capitals_manual"]=CAPS[i]
    if i in SKIP:p["capitals_skip"]=True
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
open('tools/enrich/centralasia.ids','w').write(' '.join(ids));print(len(ids))
