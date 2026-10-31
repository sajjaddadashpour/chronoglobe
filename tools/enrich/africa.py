"""Africa enrichment: polities for map names that had no sourced card. Rulers come only from Wikipedia list tables
(parsed-list) or Wikidata P39 holders (wikidata_country); build_rulers drops anything it can't parse/verify."""
import json,sys
L=lambda page,title,sec='.':{"type":"wikipedia_list","page":page,"section":sec,"title":title}
W=lambda q:{"type":"wikidata_country","qid":q}
# id,label,start,end,article,[sources],[map names]
SPEC=[
("af-benin","Kingdom of Benin",1180,1897,"Kingdom_of_Benin",[L("Oba_of_Benin","Oba of Benin")],["Benin"]),
("c-benin","Benin",1960,None,"Benin",[W("Q962")],["Benin"]),
("af-kanem-bornu","Kanem–Bornu Empire",700,1900,"Kanem–Bornu_Empire",[L('List_of_mais_of_Kanem–Bornu','Mai of Kanem–Bornu')],["Kanem-Bornu","Kanem"]),
("af-merina","Merina Kingdom",1540,1897,"Merina_Kingdom",[L('List_of_Imerina_monarchs','Monarch of Imerina')],["Merina Kingdom"]),
("af-kongo","Kingdom of Kongo",1390,1914,"Kingdom_of_Kongo",[L("List_of_rulers_of_Kongo","Manikongo")],["Congo"]),
("af-ghana-empire","Ghana Empire",300,1200,"Ghana_Empire",[],["Ghana","Empire of Ghana"]),
("c-ghana","Ghana",1957,None,"Ghana",[W("Q117")],["Ghana"]),
("af-mossi","Mossi Kingdoms",1300,1896,"Mossi_Kingdoms",[L("Mogho_Naba","Mogho Naba")],["Mossi States"]),
("af-oyo","Oyo Empire",1300,1896,"Oyo_Empire",[L("Alaafin_of_Oyo","Alaafin of Oyo"),L('List_of_rulers_of_the_Yoruba_state_of_Oyo','Alaafin of Oyo')],["Oyo"]),
("af-alwa","Alodia (Alwa)",500,1504,"Alodia",[],["Alwa"]),
("af-makuria","Makuria",500,1450,"Makuria",[L('List_of_rulers_of_Makuria','King of Makuria')],["Makkura"]),
("af-lunda","Lunda Empire",1665,1887,"Lunda_Empire",[L('List_of_rulers_of_the_Lunda_Empire','Mwata Yamvo')],["Lunda"]),
("af-luba","Luba Empire",1585,1889,"Luba_Empire",[L('List_of_rulers_of_Luba','Mulopwe of Luba')],["Luba"]),
("af-meroe","Kingdom of Kush (Meroë)",-1070,350,"Kingdom_of_Kush",[L("List_of_monarchs_of_Kush","King of Kush")],["Meroe","Kush"]),
("af-aksum","Kingdom of Aksum",-150,960,"Kingdom_of_Aksum",[L("List_of_kings_of_Axum","King of Aksum")],["Axum"]),
("af-hausa","Hausa Kingdoms",1000,1808,"Hausa_Kingdoms",[],["Hausa States"]),
("af-songhai","Songhai Empire",1430,1591,"Songhai_Empire",[L("Songhai_Empire","Askia/Sonni of Songhai")],["Songhai"]),
("af-lozi","Barotseland (Lozi)",1700,1964,"Barotseland",[L("Litunga","Litunga")],["Lozi"]),
("af-wadai","Wadai Sultanate",1635,1912,"Wadai_Sultanate",[L('List_of_rulers_of_Wadai','Kolak of Wadai')],["Wadai"]),
("af-darfur","Sultanate of Darfur",1603,1916,"Sultanate_of_Darfur",[L('List_of_sultans_of_Darfur','Sultan of Darfur')],["Darfur"]),
("af-cape-colony","Cape Colony",1652,1910,"Cape_Colony",[L("List_of_governors_of_British_South_African_colonies","Governor of the Cape","^Governors$")],["Cape Colony"]),
("af-asante","Ashanti Empire",1670,1902,"Ashanti_Empire",[L("Asantehene","Asantehene")],["Asante"]),
("af-great-zimbabwe","Kingdom of Zimbabwe",1220,1450,"Kingdom_of_Zimbabwe",[],["Great Zimbabwe"]),
("af-rozvi","Rozvi Empire",1660,1866,"Rozvi_Empire",[],["Rozwi"]),
("af-hafsid","Hafsid dynasty",1229,1574,"Hafsid_dynasty",[L("Hafsid_dynasty","Hafsid sultan")],["Hafsid Caliphate"]),
("af-bagirmi","Kingdom of Baguirmi",1480,1897,"Kingdom_of_Baguirmi",[],["Bagirmi"]),
("af-dahomey","Kingdom of Dahomey",1600,1904,"Kingdom_of_Dahomey",[L("Kingdom_of_Dahomey","King of Dahomey")],["Dahomey"]),
("af-buganda","Buganda",1300,None,"Buganda",[L("Kabaka_of_Buganda","Kabaka of Buganda")],["Buganda"]),
("af-bunyoro","Bunyoro-Kitara",1300,None,"Bunyoro",[],["Bunyoro"]),
("af-zanzibar","Sultanate of Zanzibar",1698,1964,"Sultanate_of_Zanzibar",[L("List_of_sultans_of_Zanzibar","Sultan of Zanzibar")],["Zanzibar"]),
("af-algiers","Regency of Algiers",1516,1830,"Regency_of_Algiers",[L('List_of_governors_and_rulers_of_the_Regency_of_Algiers','Ruler of Algiers')],["Algiers"]),
("af-tunis","Ottoman Tunisia (Beylik of Tunis)",1574,1881,"Beylik_of_Tunis",[L('List_of_beys_of_Tunis','Bey of Tunis')],["Tunis"]),
("af-tripolitania","Ottoman Tripolitania",1551,1912,"Ottoman_Tripolitania",[L('Pasha_of_Tripoli','Pasha of Tripoli')],["Tripolitania"]),
("af-blemmyes","Blemmyes",-600,700,"Blemmyes",[],["Blemmyes"]),
("af-guanches","Guanches",-1000,1496,"Guanches",[],["Guanches"]),
("af-portuguese-guinea","Portuguese Guinea",1588,1974,"Portuguese_Guinea",[L('List_of_governors_of_Portuguese_Guinea','Governor of Portuguese Guinea')],["Portuguese Guinea"]),
("af-portuguese-east-africa","Portuguese Mozambique",1498,1975,"Portuguese_Mozambique",[],["Portuguese East Africa"]),
("af-french-west-africa","French West Africa",1895,1958,"French_West_Africa",[L('List_of_colonial_administrators_of_French_West_Africa','Governor-General of French West Africa')],["French West Africa"]),
("af-french-equatorial-africa","French Equatorial Africa",1910,1958,"French_Equatorial_Africa",[],["French Equatorial Africa"]),
("af-british-somaliland","British Somaliland",1884,1960,"British_Somaliland",[L('List_of_colonial_governors_of_British_Somaliland','Governor of British Somaliland')],["British Somaliland"]),
("af-italian-somaliland","Italian Somaliland",1889,1960,"Italian_Somaliland",[L('List_of_colonial_governors_of_Italian_Somaliland','Governor of Italian Somaliland')],["Italian Somaliland"]),
("af-spanish-sahara","Spanish Sahara",1884,1976,"Spanish_Sahara",[L('List_of_colonial_governors_of_Spanish_Sahara','Governor of Spanish Sahara')],["Spanish Sahara","Rio De Oro"]),
("c-senegal","Senegal",1960,None,"Senegal",[W("Q1041")],["Senegal"]),
("c-sierra-leone","Sierra Leone",1961,None,"Sierra_Leone",[W("Q1044")],["Sierra Leone"]),
("c-liberia","Liberia",1847,None,"Liberia",[W("Q1014")],["Liberia"]),
("c-burundi","Burundi",1962,None,"Burundi",[W("Q967")],["Burundi"]),
("c-tunisia","Tunisia",1956,None,"Tunisia",[W("Q948")],["Tunisia"]),
("c-eswatini","Eswatini",1968,None,"Eswatini",[W("Q1050")],["Swaziland"]),
("c-lesotho","Lesotho",1966,None,"Lesotho",[W("Q1013")],["Lesotho"]),
("c-equatorial-guinea","Equatorial Guinea",1968,None,"Equatorial_Guinea",[W("Q983")],["Equatorial Guinea"]),
("c-uganda","Uganda",1962,None,"Uganda",[W("Q1036")],["Uganda"]),
("c-rwanda","Rwanda",1962,None,"Rwanda",[W("Q1037")],["Rwanda"]),
("c-malawi","Malawi",1964,None,"Malawi",[W("Q1020")],["Malawi"]),
("c-eritrea","Eritrea",1993,None,"Eritrea",[W("Q986")],["Eritrea"]),
("c-togo","Togo",1960,None,"Togo",[W("Q945")],["Togo"]),
("c-gabon","Gabon",1960,None,"Gabon",[W("Q1000")],["Gabon"]),
("c-guinea-bissau","Guinea-Bissau",1973,None,"Guinea-Bissau",[W("Q1007")],["Guinea-Bissau"]),
("c-djibouti","Djibouti",1977,None,"Djibouti",[W("Q977")],["Djibouti"]),
("c-gambia","The Gambia",1965,None,"The_Gambia",[W("Q1005")],["Gambia, The","The Gambia"]),
("c-guinea","Guinea",1958,None,"Guinea",[W("Q1006")],["Guinea"]),
("c-burkina-faso","Burkina Faso",1960,None,"Burkina_Faso",[W("Q965")],["Burkina Faso"]),
("c-south-sudan","South Sudan",2011,None,"South_Sudan",[W("Q958")],["South Sudan"]),
("c-sao-tome","São Tomé and Príncipe",1975,None,"São_Tomé_and_Príncipe",[W("Q1039"),L('List_of_presidents_of_São_Tomé_and_Príncipe','President of São Tomé and Príncipe')],["São Tomé and Príncipe"]),
("c-comoros","Comoros",1975,None,"Comoros",[W("Q970")],["Comoros"]),
("c-qatar","Qatar",1971,None,"Qatar",[W("Q846")],["Qatar"]),
("c-kuwait","Kuwait",1961,None,"Kuwait",[W("Q817")],["Kuwait"]),
("c-jordan","Jordan",1946,None,"Jordan",[W("Q810")],["Jordan"]),
("c-syria","Syria",1946,None,"Syria",[W("Q858")],["Syria"]),
("c-lebanon","Lebanon",1943,None,"Lebanon",[W("Q822")],["Lebanon"]),
]
d=json.load(open('data/polities.json'));pol={p['id']:p for p in d['polities']};S=d['snapshots'];ids=[]
SKIP={'af-darfur','af-british-somaliland','af-makuria'}  # garbled infobox capitals
for i,l,s,e,a,src,names in SPEC:
    p={"id":i,"label":l,"start":s,"end":e,"article":a,"sources":src}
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
open('tools/enrich/africa.ids','w').write(' '.join(ids));print(len(ids))

