"""Europe enrichment: polities for map names that had no sourced card. Rulers come only from Wikipedia list tables
(parsed-list) or Wikidata P39 holders (wikidata_country); build_rulers drops anything it can't parse/verify."""
import json,sys
L=lambda page,title,sec='.':{"type":"wikipedia_list","page":page,"section":sec,"title":title}
W=lambda q:{"type":"wikidata_country","qid":q}
# id,label,start,end,article,[sources],[map names]
SPEC=[
("eu-papal-states","Papal States",756,1870,"Papal_States",[L("List_of_popes","Pope")],["Papal States"]),
("eu-venice","Republic of Venice",697,1797,"Republic_of_Venice",[L("List_of_doges_of_Venice","Doge of Venice")],["Venice"]),
("eu-genoa","Republic of Genoa",1005,1797,"Republic_of_Genoa",[L("Doge_of_Genoa","Doge of Genoa")],["Genoa"]),
("eu-byzantine","Byzantine Empire",395,1453,"Byzantine_Empire",[L("List_of_Byzantine_emperors","Byzantine emperor")],["Byzantine Empire"]),
("eu-navarre","Kingdom of Navarre",824,1620,"Kingdom_of_Navarre",[L("List_of_Navarrese_monarchs","King of Navarre")],["Navarre"]),
("eu-aragon","Crown of Aragon",1035,1716,"Crown_of_Aragon",[L("List_of_Aragonese_monarchs","King of Aragon")],["Aragón"]),
("eu-sicily","Kingdom of Sicily",1130,1816,"Kingdom_of_Sicily",[L("List_of_monarchs_of_Sicily","King of Sicily")],["Sicily"]),
("eu-sardinia","Kingdom of Sardinia",1324,1861,"Kingdom_of_Sardinia",[L("List_of_monarchs_of_Sardinia","King of Sardinia")],["Sardinia","Kingdom of Sardinia"]),
("eu-tuscany","Grand Duchy of Tuscany",1569,1859,"Grand_Duchy_of_Tuscany",[L("List_of_grand_dukes_of_Tuscany","Grand Duke of Tuscany")],["Tuscany"]),
("eu-milan","Duchy of Milan",1395,1797,"Duchy_of_Milan",[L("List_of_rulers_of_Milan","Duke of Milan")],["Milan","Lombardy"]),
("eu-modena","Duchy of Modena and Reggio",1452,1859,"Duchy_of_Modena_and_Reggio",[L("List_of_rulers_of_Modena","Duke of Modena")],["Modena"]),
("eu-parma","Duchy of Parma",1545,1859,"Duchy_of_Parma_and_Piacenza",[L("List_of_rulers_of_Parma","Duke of Parma")],["Parma"]),
("eu-lucca","Republic of Lucca",1160,1805,"Republic_of_Lucca",[],["Lucca"]),
("eu-swiss-old","Old Swiss Confederacy",1291,1798,"Old_Swiss_Confederacy",[],["Swiss Confederation"]),
("c-switzerland","Switzerland",1848,None,"Switzerland",[W("Q39")],["Switzerland"]),
("eu-dutch-republic","Dutch Republic",1579,1795,"Dutch_Republic",[L("Stadtholder","Stadtholder")],["Dutch Republic"]),
("c-netherlands","Netherlands",1815,None,"Netherlands",[L("List_of_monarchs_of_the_Netherlands","Monarch of the Netherlands"),W("Q55")],["Netherlands"]),
("c-belgium","Belgium",1830,None,"Belgium",[L("Monarchy_of_Belgium","King of the Belgians"),W("Q31")],["Belgium"]),
("eu-romania-kingdom","Romania (principality and kingdom)",1859,1947,"Kingdom_of_Romania",[L("List_of_monarchs_of_Romania","Monarch of Romania")],["Romania"]),
("c-romania","Romania",1947,None,"Romania",[W("Q218")],["Romania"]),
("eu-bulgaria-first","First Bulgarian Empire",681,1018,"First_Bulgarian_Empire",[L("List_of_Bulgarian_monarchs","Ruler of Bulgaria")],["Bulgar Khanate"]),
("eu-bulgaria-second","Second Bulgarian Empire",1185,1396,"Second_Bulgarian_Empire",[L("List_of_Bulgarian_monarchs","Tsar of Bulgaria")],["Bulgar Khanate"]),
("eu-bulgaria-kingdom","Bulgaria (principality and tsardom)",1878,1946,"Tsardom_of_Bulgaria",[L("List_of_Bulgarian_monarchs","Prince/Tsar of Bulgaria")],["Bulgaria"]),
("c-bulgaria","Bulgaria",1946,None,"Bulgaria",[W("Q219")],["Bulgaria"]),
("eu-serbia-medieval","Medieval Serbia",780,1540,"Medieval_Serbian_state",[L("List_of_Serbian_monarchs","Ruler of Serbia")],["Serbia"]),
("eu-serbia-modern-kingdom","Principality and Kingdom of Serbia",1815,1918,"Kingdom_of_Serbia",[L("List_of_Serbian_monarchs","Prince/King of Serbia")],["Serbia"]),
("c-serbia","Serbia",2006,None,"Serbia",[W("Q403")],["Serbia"]),
("eu-yugoslavia","Yugoslavia",1918,1992,"Yugoslavia",[],["Yugoslavia"]),
("eu-czechoslovakia","Czechoslovakia",1918,1992,"Czechoslovakia",[],["Czechoslovakia"]),
("c-albania","Albania",1912,None,"Albania",[W("Q222")],["Albania"]),
("eu-montenegro-old","Montenegro (prince-bishopric to kingdom)",1696,1918,"Kingdom_of_Montenegro",[L("List_of_rulers_of_Montenegro","Ruler of Montenegro")],["Montenegro"]),
("c-montenegro","Montenegro",2006,None,"Montenegro",[W("Q236")],["Montenegro"]),
("eu-lithuania-gd","Grand Duchy of Lithuania",1236,1795,"Grand_Duchy_of_Lithuania",[L("List_of_Lithuanian_monarchs","Grand Duke of Lithuania")],["Lithuania","Poland-Lithuania"]),
("c-lithuania","Lithuania",1918,None,"Lithuania",[W("Q37")],["Lithuania"]),
("c-malta","Malta",1964,None,"Malta",[W("Q233")],["Malta"]),
("c-austria","Austria",1918,None,"Austria",[W("Q40")],["Austria"]),
("c-latvia","Latvia",1918,None,"Latvia",[W("Q211")],["Latvia"]),
("c-ireland","Ireland",1922,None,"Republic_of_Ireland",[W("Q27")],["Ireland"]),
("c-estonia","Estonia",1918,None,"Estonia",[W("Q191")],["Estonia"]),
("eu-croatia-kingdom","Kingdom of Croatia",925,1102,"Kingdom_of_Croatia_(925–1102)",[L("List_of_rulers_of_Croatia","King of Croatia")],["Croatia"]),
("c-croatia","Croatia",1991,None,"Croatia",[W("Q224")],["Croatia"]),
("c-andorra","Andorra",1278,None,"Andorra",[W("Q228")],["Andorra"]),
("eu-moldavia","Principality of Moldavia",1346,1859,"Moldavia",[L("List_of_monarchs_of_Moldavia","Prince of Moldavia")],["Moldova"]),
("c-moldova","Moldova",1991,None,"Moldova",[W("Q217")],["Moldova"]),
("c-slovakia","Slovakia",1993,None,"Slovakia",[W("Q214")],["Slovakia"]),
("c-slovenia","Slovenia",1991,None,"Slovenia",[W("Q215")],["Slovenia"]),
("c-liechtenstein","Liechtenstein",1719,None,"Liechtenstein",[W("Q347")],["Liechtenstein"]),
("c-bosnia","Bosnia and Herzegovina",1992,None,"Bosnia_and_Herzegovina",[W("Q225")],["Bosnia and Herzegovina"]),
("c-san-marino","San Marino",301,None,"San_Marino",[W("Q238")],["San Marino"]),
("c-belarus","Belarus",1991,None,"Belarus",[W("Q184")],["Belarus"]),
("c-monaco","Monaco",1297,None,"Monaco",[W("Q235")],["Monaco"]),
("c-kosovo","Kosovo",2008,None,"Kosovo",[W("Q1246")],["Kosovo"]),
("c-north-macedonia","North Macedonia",1991,None,"North_Macedonia",[W("Q221")],["Macedonia","North Macedonia"]),
("c-cyprus","Cyprus",1960,None,"Cyprus",[W("Q229")],["Cyprus"]),
("eu-georgia-kingdom","Kingdom of Georgia",1008,1490,"Kingdom_of_Georgia",[L("List_of_monarchs_of_Georgia","King of Georgia")],["Georgia"]),
("c-georgia","Georgia",1991,None,"Georgia_(country)",[W("Q230")],["Georgia"]),
("c-armenia","Armenia",1991,None,"Armenia",[W("Q399")],["Armenia"]),
("eu-roman-republic","Roman Republic",-509,-27,"Roman_Republic",[],["Roman Republic"]),
("eu-carthage","Carthage",-814,-146,"Ancient_Carthage",[],["Carthaginian Empire"]),
("eu-bosporan","Bosporan Kingdom",-438,370,"Bosporan_Kingdom",[],["Bosporan Kingdom"]),
("eu-ostrogoths","Ostrogothic Kingdom",493,553,"Ostrogothic_Kingdom",[],["Ostrogoths"]),
("eu-brittany","Duchy of Brittany",939,1547,"Duchy_of_Brittany",[L("List_of_rulers_of_Brittany","Duke of Brittany")],["Britany"]),
("eu-corsica","Corsica",1000,1400,"Corsica",[],["Corsica"]),
]
d=json.load(open('data/polities.json'));pol={p['id']:p for p in d['polities']};S=d['snapshots'];ids=[]
for i,l,s,e,a,src,names in SPEC:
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
open('tools/enrich/europe.ids','w').write(' '.join(ids));print(len(ids))
