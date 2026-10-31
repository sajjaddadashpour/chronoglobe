"""Americas enrichment: polities for map names that had no sourced card. Rulers only from Wikipedia list tables
or Wikidata P39 holders; build_rulers drops anything it can't parse/verify. QIDs resolved from the article (no hand-typed ids)."""
import json,requests
H={'User-Agent':'chronoglobe-build/1.0 (sajjaddadashpour@users.noreply.github.com)'}
def qid(a):
    r=requests.get('https://en.wikipedia.org/w/api.php',params={'action':'query','titles':a.replace('_',' '),'prop':'pageprops','redirects':1,'format':'json'},headers=H,timeout=30).json()
    return next(iter(r['query']['pages'].values()))['pageprops']['wikibase_item']
L=lambda page,title,sec='.':{"type":"wikipedia_list","page":page,"section":sec,"title":title}
C="COUNTRY"
SPEC=[
("am-aztec","Aztec Empire",1428,1521,"Aztec_Empire",[L("List_of_tlatoque_of_Tenochtitlan","Huey tlatoani of Tenochtitlan")],["Aztec Empire"]),
("am-purepecha","Purépecha Empire",1350,1530,"Purépecha_Empire",[],["Purépecha Empire"]),
("am-mixtec","Mixtec civilization",-1500,1523,"Mixtecs",[],["Mixtec Empire","Mixtecs"]),
("am-zapotec","Zapotec civilization",-700,1521,"Zapotec_civilization",[],["Zapotec","Zapotec Empire"]),
("am-monte-alban","Monte Albán",-500,750,"Monte_Albán",[],["Monte Albán"]),
("am-toltec","Toltec",900,1168,"Toltec",[],["Toltec Empire"]),
("am-teotihuacan","Teotihuacan",-100,550,"Teotihuacan",[],["Teotihuacan"]),
("am-maya","Maya civilization",-2000,1697,"Maya_civilization",[],["Maya city-states","Maya states","Maya chiefdoms and states","Mayas"]),
("am-olmec","Olmecs",-1600,-350,"Olmecs",[],["Olmec"]),
("am-veracruz","Classic Veracruz culture",100,1000,"Classic_Veracruz_culture",[],["Veracruz civilization"]),
("am-chimu","Chimú culture",900,1470,"Chimú_culture",[],["Chimú Empire"]),
("am-wari","Wari Empire",500,1000,"Wari_culture",[],["Huari Empire"]),
("am-tiwanaku","Tiwanaku",500,1000,"Tiwanaku",[],["Tiahuanaco Empire"]),
("am-moche","Moche culture",100,800,"Moche_culture",[],["Moche"]),
("am-nazca","Nazca culture",-100,800,"Nazca_culture",[],["Nazca"]),
("am-chavin","Chavín culture",-900,-200,"Chavín_culture",[],["Chavin"]),
("am-paracas","Paracas culture",-800,100,"Paracas_culture",[],["Paracas"]),
("am-norte-chico","Norte Chico civilization",-3500,-1800,"Norte_Chico_civilization",[],["Norte Chico"]),
("am-valdivia","Valdivia culture",-3500,-1800,"Valdivia_culture",[],["Valdivia"]),
("am-dutch-brazil","Dutch Brazil",1630,1654,"Dutch_Brazil",[],["Dutch Brazil"]),
("am-surinam-colony","Surinam (Dutch colony)",1667,1975,"Surinam_(Dutch_colony)",[L("List_of_colonial_governors_of_Suriname","Governor of Surinam")],["Dutch Guiana","Guyana (Netherlands)","Surinam"]),
("am-british-guiana","British Guiana",1814,1966,"British_Guiana",[L("List_of_governors_of_British_Guiana","Governor of British Guiana")],["British Guiana"]),
("am-ruperts-land","Rupert's Land",1670,1870,"Rupert's_Land",[],["Rupert's Land"]),
("am-newfoundland","Dominion of Newfoundland",1907,1949,"Dominion_of_Newfoundland",[],["Dominion of Newfoundland"]),
("am-rio-de-la-plata","United Provinces of the Río de la Plata",1810,1831,"United_Provinces_of_the_Río_de_la_Plata",[],["United Provinces of the Río de la Plata"]),
("am-mosquito-coast","Mosquito Coast",1638,1894,"Mosquito_Coast",[],["Mosquito Coast"]),
("am-cuba-spain","Captaincy General of Cuba",1607,1898,"Captaincy_General_of_Cuba",[L("List_of_colonial_governors_of_Cuba","Governor of Cuba")],["Cuba (Spain)"]),
("am-santo-domingo","Captaincy General of Santo Domingo",1535,1821,"Captaincy_General_of_Santo_Domingo",[],["Santo Domingo (Spain)","Hispaniola (Spain)"]),
("am-jamaica-colony","Colony of Jamaica",1655,1962,"Colony_of_Jamaica",[],["Jamaica (UK)"]),
("c-belize","Belize",1981,None,"Belize",C,["Belize"]),
("c-costa-rica","Costa Rica",1821,None,"Costa_Rica",C,["Costa Rica"]),
("c-cuba","Cuba",1902,None,"Cuba",C,["Cuba"]),
("c-dominican-republic","Dominican Republic",1844,None,"Dominican_Republic",C,["Dominican Republic"]),
("c-el-salvador","El Salvador",1841,None,"El_Salvador",C,["El Salvador"]),
("c-guatemala","Guatemala",1821,None,"Guatemala",C,["Guatemala"]),
("c-haiti","Haiti",1804,None,"Haiti",C,["Haiti"]),
("c-honduras","Honduras",1838,None,"Honduras",C,["Honduras"]),
("c-jamaica","Jamaica",1962,None,"Jamaica",C,["Jamaica"]),
("c-nicaragua","Nicaragua",1838,None,"Nicaragua",C,["Nicaragua"]),
("c-panama","Panama",1903,None,"Panama",C,["Panama"]),
("c-uruguay","Uruguay",1828,None,"Uruguay",C,["Uruguay"]),
("c-guyana","Guyana",1966,None,"Guyana",C,["Guyana"]),
("c-suriname","Suriname",1975,None,"Suriname",C,["Suriname"]),
("c-bahamas","The Bahamas",1973,None,"The_Bahamas",C,["Bahamas","The Bahamas"]),
("c-barbados","Barbados",1966,None,"Barbados",C,["Barbados"]),
("c-trinidad","Trinidad and Tobago",1962,None,"Trinidad_and_Tobago",C,["Trinidad and Tobago"]),
("c-grenada","Grenada",1974,None,"Grenada",C,["Grenada"]),
("c-dominica","Dominica",1978,None,"Dominica",C,["Dominica"]),
("c-saint-lucia","Saint Lucia",1979,None,"Saint_Lucia",C,["Saint Lucia"]),
("c-saint-kitts","Saint Kitts and Nevis",1983,None,"Saint_Kitts_and_Nevis",C,["Saint Kitts and Nevis"]),
("c-saint-vincent","Saint Vincent and the Grenadines",1979,None,"Saint_Vincent_and_the_Grenadines",C,["Saint Vincent and the Grenadines"]),
("c-antigua","Antigua and Barbuda",1981,None,"Antigua_and_Barbuda",C,["Antigua and Barbuda"]),
("c-puerto-rico","Puerto Rico",1898,None,"Puerto_Rico",[],["Puerto Rico"]),
("c-greenland","Greenland",1979,None,"Greenland",[],["Greenland"]),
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
open('tools/enrich/americas.ids','w').write(' '.join(ids));print(len(ids))
