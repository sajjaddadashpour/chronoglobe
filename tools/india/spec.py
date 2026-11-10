"""India pass: curated polities for South Asia. Every ruler/capital is kept by tools/build_rulers.py
only if the cited Wikipedia pages carry its years (verify = dynasty article, verify_also = ruler article).
Run: python3 tools/india/spec.py && python3 tools/build_rulers.py <ids> && python3 tools/build_media.py <ids>"""
import json
P='data/polities.json'
# id, label, start, end, article, title, verify_page, rulers[(name,page,s,e)], capitals[(name,page,s,e)]
SPEC=[
("in-indus","Indus Valley Civilisation",-3300,-1300,"Indus_Valley_Civilisation",None,None,[],[]),
("in-vedic","Vedic period",-1500,-500,"Vedic_period",None,None,[],[]),
("in-magadha-haryanka","Magadha (Haryanka dynasty)",-544,-413,"Haryanka_dynasty","King of Magadha","Haryanka_dynasty",
 [("Bimbisara","Bimbisara",-544,-492),("Ajatashatru","Ajatashatru",-492,-460)],[("Rajagriha","Rajgir",-544,-460),("Pataliputra","Pataliputra",-460,-413)]),
("in-magadha-shishunaga","Magadha (Shishunaga dynasty)",-413,-345,"Shaishunaga_dynasty","King of Magadha","Shaishunaga_dynasty",
 [("Shishunaga","Shishunaga",-413,-395)],[]),
("in-nanda","Nanda Empire",-345,-322,"Nanda_Empire","King of Magadha","Nanda_Empire",
 [("Mahapadma Nanda","Mahapadma_Nanda",-345,-329),("Dhana Nanda","Dhana_Nanda",-329,-322)],[("Pataliputra","Pataliputra",-345,-322)]),
("in-kosala","Kosala",-700,-345,"Kosala_kingdom",None,None,[],[]),
("in-kasi","Kashi (Kasi)",-700,-450,"Kashi_Kingdom",None,None,[],[]),
("in-kuru","Kuru",-1200,-345,"Kuru_kingdom",None,None,[],[]),
("in-panchala","Panchala",-1100,-350,"Panchala",None,None,[],[]),
("in-avanti","Avanti",-700,-300,"Avanti_(India)",None,None,[],[]),
("in-vatsa","Vatsa",-700,-300,"Vatsa",None,None,[],[]),
("in-malla","Malla (Mahajanapada)",-600,-300,"Malla_(tribe)",None,None,[],[]),
("in-surasena","Shurasena",-700,-300,"Shurasena",None,None,[],[]),
("in-gandhara","Gandhara",-1500,-330,"Gandhara",None,None,[],[]),
("in-maurya","Maurya Empire",-322,-185,"Maurya_Empire","Mauryan emperor","Maurya_Empire",
 [("Chandragupta Maurya","Chandragupta_Maurya",-322,-297),("Bindusara","Bindusara",-297,-273),("Ashoka","Ashoka",-268,-232),
  ("Dasharatha","Dasharatha_Maurya",-232,-224),("Samprati","Samprati",-224,-215),("Brihadratha","Brihadratha_Maurya",-187,-185)],
 [("Pataliputra","Pataliputra",-322,-185)]),
("in-shunga","Shunga Empire",-185,-73,"Shunga_Empire","Shunga emperor","Shunga_Empire",
 [("Pushyamitra Shunga","Pushyamitra_Shunga",-185,-149),("Agnimitra","Agnimitra",-149,-141)],[("Pataliputra","Pataliputra",-185,-73)]),
("in-kushan","Kushan Empire",30,375,"Kushan_Empire","Kushan emperor","Kushan_Empire",
 [("Kujula Kadphises","Kujula_Kadphises",30,80),("Kanishka I","Kanishka",127,150),("Huvishka","Huvishka",150,190),("Vasudeva I","Vasudeva_I",190,230)],[]),
("in-satavahana","Satavahana dynasty",-100,225,"Satavahana_dynasty","Satavahana king","Satavahana_dynasty",
 [("Gautamiputra Satakarni","Gautamiputra_Satakarni",106,130)],[]),
("in-western-satraps","Western Satraps",35,415,"Western_Satraps","Satrap","Western_Satraps",[("Rudradaman I","Rudradaman_I",130,150)],[]),
("in-indo-parthian","Indo-Parthian Kingdom",19,226,"Indo-Parthian_Kingdom","King","Indo-Parthian_Kingdom",[("Gondophares I","Gondophares",19,46)],[]),
("in-kalinga-mahameghavahana","Kalinga (Mahameghavahana)",-250,350,"Mahameghavahana_dynasty",None,None,[],[]),
("in-gupta","Gupta Empire",240,550,"Gupta_Empire","Gupta emperor","Gupta_Empire",
 [("Chandragupta I","Chandragupta_I",319,335),("Samudragupta","Samudragupta",335,375),("Chandragupta II","Chandragupta_II",375,415),
  ("Kumaragupta I","Kumaragupta_I",415,455),("Skandagupta","Skandagupta",455,467),("Budhagupta","Budhagupta",476,495)],[]),
("in-vakataka","Vakataka dynasty",250,500,"Vakataka_dynasty",None,None,[],[]),
("in-pallava","Pallava dynasty",275,897,"Pallava_dynasty","Pallava king","Pallava_dynasty",
 [("Mahendravarman I","Mahendravarman_I",600,630),("Narasimhavarman I","Narasimhavarman_I",630,668),("Narasimhavarman II (Rajasimha)","Narasimhavarman_II",690,728),("Nandivarman II","Nandivarman_II",731,795)],
 [("Kanchipuram","Kanchipuram",275,897)]),
("in-chalukya-badami","Chalukya dynasty (Badami)",543,753,"Chalukya_dynasty","Chalukya king","Chalukya_dynasty",
 [("Pulakeshin I","Pulakeshin_I",543,566),("Kirtivarman I","Kirtivarman_I",566,597),("Pulakeshin II","Pulakeshin_II",610,642),("Vikramaditya I","Vikramaditya_I",655,680)],
 [("Vatapi (Badami)","Badami",543,753)]),
("in-western-chalukya","Western Chalukya Empire",973,1189,"Western_Chalukya_Empire","Western Chalukya king","Western_Chalukya_Empire",
 [("Tailapa II","Tailapa_II",973,997),("Someshvara I","Someshvara_I",1042,1068),("Vikramaditya VI","Vikramaditya_VI",1076,1126)],[]),
("in-chola-early","Early Cholas",-300,300,"Early_Cholas",None,None,[],[]),
("in-chola","Chola Empire",848,1279,"Chola_dynasty","Chola emperor","Chola_dynasty",
 [("Vijayalaya Chola","Vijayalaya_Chola",848,871),("Aditya I","Aditya_I",871,907),("Parantaka I","Parantaka_I",907,955),("Rajaraja I","Rajaraja_I",985,1014),
  ("Rajendra I","Rajendra_I",1014,1044),("Rajadhiraja I","Rajadhiraja_Chola",1044,1054),("Rajendra II","Rajendra_Chola_II",1054,1063),("Virarajendra","Virarajendra_Chola",1063,1070),
  ("Kulothunga I","Kulothunga_I",1070,1120),("Kulothunga III","Kulothunga_III",1178,1218),("Rajendra III","Rajendra_Chola_III",1246,1279)],
 [("Thanjavur","Thanjavur",848,1025),("Gangaikonda Cholapuram","Gangaikonda_Cholapuram",1025,1279)]),
("in-pandya","Pandya dynasty",-300,1345,"Pandya_dynasty","Pandya king","Pandya_dynasty",
 [("Kadungon","Kadungon",590,620),("Jatavarman Sundara Pandyan I","Jatavarman_Sundara_Pandyan",1251,1268),("Maravarman Kulasekara Pandyan I","Maravarman_Kulasekara_Pandyan_I",1268,1310)],
 [("Madurai","Madurai",-300,1345)]),
("in-chera","Chera dynasty",-300,1124,"Chera_dynasty",None,None,[],[]),
("in-kadamba","Kadamba dynasty",345,540,"Kadamba_dynasty","Kadamba king","Kadamba_dynasty",[("Mayurasharma","Mayurasharma",345,365)],[("Banavasi","Banavasi",345,540)]),
("in-western-ganga","Western Ganga dynasty",350,1000,"Western_Ganga_dynasty",None,None,[],[]),
("in-vishnukundina","Vishnukundina dynasty",420,624,"Vishnukundina_dynasty",None,None,[],[]),
("in-kamarupa","Kamarupa",350,1140,"Kamarupa","King of Kamarupa","Kamarupa",[("Bhaskaravarman","Bhaskaravarman",600,650)],[]),
("in-pushyabhuti","Pushyabhuti dynasty (Harsha)",500,647,"Pushyabhuti_dynasty","Emperor","Pushyabhuti_dynasty",[("Harsha","Harsha",606,647)],[("Thanesar","Thanesar",500,606),("Kannauj","Kannauj",606,647)]),
("in-gauda","Gauda Kingdom (Shashanka)",590,626,"Gauda_Kingdom","King of Gauda","Gauda_Kingdom",[("Shashanka","Shashanka",590,625)],[("Karnasuvarna","Karnasuvarna",590,626)]),
("in-maitraka","Maitraka dynasty",475,776,"Maitraka_dynasty",None,None,[],[("Valabhi","Vallabhi",475,776)]),
("in-pala","Pala Empire",750,1161,"Pala_Empire","Pala emperor","Pala_Empire",
 [("Gopala","Gopala_I",750,770),("Dharmapala","Dharmapala_(emperor)",770,810),("Devapala","Devapala_(Pala_dynasty)",810,850),("Mahipala I","Mahipala_I",988,1038),("Ramapala","Ramapala",1077,1130)],[]),
("in-rashtrakuta","Rashtrakuta dynasty",753,982,"Rashtrakuta_dynasty","Rashtrakuta emperor","Rashtrakuta_dynasty",
 [("Dantidurga","Dantidurga",735,756),("Govinda III","Govinda_III",793,814),("Amoghavarsha I","Amoghavarsha",814,878),("Krishna III","Krishna_III",939,967)],
 [("Manyakheta","Manyakheta",818,982)]),
("in-pratihara","Gurjara-Pratihara dynasty",730,1036,"Gurjara-Pratihara_dynasty","Pratihara king","Gurjara-Pratihara_dynasty",
 [("Nagabhata I","Nagabhata_I",730,760),("Nagabhata II","Nagabhata_II",805,833),("Mihira Bhoja","Mihira_Bhoja",836,885),("Mahendrapala I","Mahendrapala_I",885,910)],[("Kannauj","Kannauj",810,1036)]),
("in-chahamana","Chahamanas of Shakambhari",551,1194,"Chahamanas_of_Shakambhari","King","Chahamanas_of_Shakambhari",[("Prithviraj Chauhan","Prithviraj_Chauhan",1178,1192)],[]),
("in-karkota","Karkota dynasty (Kashmir)",625,855,"Karkota_dynasty","King of Kashmir","Karkota_dynasty",[("Lalitaditya Muktapida","Lalitaditya_Muktapida",724,760)],[]),
("in-sindh-brahmin","Brahmin dynasty of Sindh",632,712,"Brahmin_dynasty_of_Sindh","King of Sindh","Brahmin_dynasty_of_Sindh",[("Raja Dahir","Raja_Dahir",695,712)],[("Aror","Aror",632,712)]),
("in-hindu-shahi","Hindu Shahis",822,1026,"Hindu_Shahis","Shahi king","Hindu_Shahis",[("Jayapala","Jayapala",964,1001),("Anandapala","Anandapala",1001,1010)],[]),
("in-ghaznavid","Ghaznavid Empire",977,1186,"Ghaznavids","Sultan","Ghaznavids",[("Sabuktigin","Sabuktigin",977,997),("Mahmud of Ghazni","Mahmud_of_Ghazni",998,1030)],[("Ghazni","Ghazni",977,1163),("Lahore","Lahore",1163,1186)]),
("in-sena","Sena dynasty",1070,1230,"Sena_dynasty","Sena king","Sena_dynasty",[("Vijaya Sena","Vijaya_Sena",1096,1159),("Ballala Sena","Ballala_Sena",1159,1179),("Lakshmana Sena","Lakshmana_Sena",1179,1206)],[]),
("in-chandela","Chandelas of Jejakabhukti",831,1315,"Chandelas_of_Jejakabhukti","Chandela king","Chandelas_of_Jejakabhukti",[("Yashovarman","Yashovarman_(Chandela_dynasty)",925,950),("Dhanga","Dhanga",950,999),("Vidyadhara","Vidyadhara_(Chandela_ruler)",1003,1035)],[("Khajuraho","Khajuraho",831,1315)]),
("in-paramara","Paramara dynasty",800,1305,"Paramara_dynasty","Paramara king","Paramara_dynasty",[("Bhoja","Bhoja",1010,1055)],[("Dhara","Dhar",800,1305)]),
("in-chaulukya","Chaulukya dynasty (Solanki)",940,1244,"Chaulukya_dynasty","Chaulukya king","Chaulukya_dynasty",[("Mularaja","Mularaja",941,996),("Jayasimha Siddharaja","Jayasimha_Siddharaja",1092,1142),("Kumarapala","Kumarapala_(Chaulukya_dynasty)",1143,1172)],[("Anahilapataka (Patan)","Patan,_Gujarat",940,1244)]),
("in-kalachuri-tripuri","Kalachuris of Tripuri",675,1212,"Kalachuris_of_Tripuri","Kalachuri king","Kalachuris_of_Tripuri",[("Lakshmikarna","Lakshmikarna",1041,1073)],[("Tripuri","Tripuri",675,1212)]),
("in-eastern-ganga","Eastern Ganga dynasty",1078,1434,"Eastern_Ganga_dynasty","Ganga king","Eastern_Ganga_dynasty",[("Anantavarman Chodaganga","Anantavarman_Chodaganga",1078,1147),("Narasimhadeva I","Narasimhadeva_I",1238,1264)],[]),
("in-gajapati","Gajapati Empire",1434,1541,"Gajapati_Empire","Gajapati","Gajapati_Empire",[("Kapilendra Deva","Kapilendra_Deva",1434,1467),("Purushottama Deva","Purushottama_Deva",1467,1497),("Prataparudra Deva","Prataparudra_Deva",1497,1540)],[("Cuttack","Cuttack",1434,1541)]),
("in-delhi-sultanate","Delhi Sultanate",1206,1526,"Delhi_Sultanate","Sultan of Delhi","Delhi_Sultanate",
 [("Qutb ud-Din Aibak","Qutb_ud-Din_Aibak",1206,1210),("Iltutmish","Iltutmish",1211,1236),("Razia Sultan","Razia_Sultan",1236,1240),("Ghiyas ud-Din Balban","Ghiyas_ud_din_Balban",1266,1287),
  ("Jalal-ud-din Khalji","Jalal-ud-din_Khalji",1290,1296),("Alauddin Khalji","Alauddin_Khalji",1296,1316),("Ghiyath al-Din Tughluq","Ghiyath_al-Din_Tughluq",1320,1325),
  ("Muhammad bin Tughluq","Muhammad_bin_Tughluq",1325,1351),("Firuz Shah Tughlaq","Firuz_Shah_Tughlaq",1351,1388),("Khizr Khan","Khizr_Khan",1414,1421),
  ("Bahlul Lodi","Bahlul_Lodi",1451,1489),("Sikandar Lodi","Sikandar_Lodi",1489,1517),("Ibrahim Lodi","Ibrahim_Lodi",1517,1526)],
 [("Lahore","Lahore",1206,1210),("Badaun","Budaun",1210,1214),("Delhi","Delhi",1214,1327),("Daulatabad","Daulatabad,_Maharashtra",1327,1335),("Delhi","Delhi",1335,1506),("Agra","Agra",1506,1526)]),
("in-bahmani","Bahmani Sultanate",1347,1527,"Bahmani_Sultanate","Sultan","Bahmani_Sultanate",[("Ala-ud-Din Bahman Shah","Ala-ud-Din_Bahman_Shah",1347,1358)],[("Gulbarga","Kalaburagi",1347,1425),("Bidar","Bidar",1425,1527)]),
("in-ahmadnagar","Ahmadnagar Sultanate",1490,1636,"Ahmadnagar_Sultanate","Sultan","Ahmadnagar_Sultanate",[("Malik Ahmad Nizam Shah I","Ahmad_Nizam_Shah_I",1490,1510)],[("Ahmadnagar","Ahmednagar",1490,1636)]),
("in-bijapur","Bijapur Sultanate",1490,1686,"Bijapur_Sultanate","Sultan","Bijapur_Sultanate",[("Yusuf Adil Shah","Yusuf_Adil_Shah",1490,1510),("Ibrahim Adil Shah II","Ibrahim_Adil_Shah_II",1580,1627)],[("Bijapur","Bijapur",1490,1686)]),
("in-golconda","Golconda Sultanate",1518,1687,"Qutb_Shahi_dynasty","Sultan","Qutb_Shahi_dynasty",[("Quli Qutb Mulk","Quli_Qutb_Mulk",1518,1543),("Muhammad Quli Qutb Shah","Muhammad_Quli_Qutb_Shah",1580,1612)],[("Golconda","Golconda",1518,1591),("Hyderabad","Hyderabad",1591,1687)]),
("in-bidar","Bidar Sultanate",1492,1619,"Bidar_Sultanate",None,None,[],[("Bidar","Bidar",1492,1619)]),
("in-berar","Berar Sultanate",1490,1574,"Berar_Sultanate",None,None,[],[]),
("in-vijayanagara","Vijayanagara Empire",1336,1646,"Vijayanagara_Empire","Emperor","Vijayanagara_Empire",
 [("Harihara I","Harihara_I",1336,1356),("Bukka Raya I","Bukka_Raya_I",1356,1377),("Harihara II","Harihara_II",1377,1404),("Deva Raya II","Deva_Raya_II",1424,1446),
  ("Krishnadevaraya","Krishnadevaraya",1509,1529),("Achyuta Deva Raya","Achyuta_Deva_Raya",1529,1542),("Sadasiva Raya","Sadasiva_Raya",1542,1570),("Venkatapati Raya","Venkatapati_Raya",1585,1614)],
 [("Vijayanagara (Hampi)","Vijayanagara",1336,1565),("Penukonda","Penukonda",1565,1592),("Chandragiri","Chandragiri",1592,1604),("Vellore","Vellore",1604,1646)]),
("in-bengal-sultanate","Bengal Sultanate",1352,1576,"Bengal_Sultanate","Sultan of Bengal","Bengal_Sultanate",[("Shamsuddin Ilyas Shah","Shamsuddin_Ilyas_Shah",1342,1358),("Alauddin Husain Shah","Alauddin_Husain_Shah",1494,1519)],[]),
("in-gujarat-sultanate","Gujarat Sultanate",1407,1573,"Gujarat_Sultanate","Sultan of Gujarat","Gujarat_Sultanate",[("Ahmad Shah I","Ahmad_Shah_I",1411,1442),("Mahmud Begada","Mahmud_Begada",1458,1511)],[("Ahmedabad","Ahmedabad",1411,1573)]),
("in-sur","Sur Empire",1540,1556,"Sur_Empire","Sultan","Sur_Empire",[("Sher Shah Suri","Sher_Shah_Suri",1540,1545),("Islam Shah Suri","Islam_Shah_Suri",1545,1554)],[]),
("in-sikh-empire","Sikh Empire",1799,1849,"Sikh_Empire","Maharaja","Sikh_Empire",
 [("Ranjit Singh","Ranjit_Singh",1801,1839),("Kharak Singh","Kharak_Singh",1839,1840),("Nau Nihal Singh","Nau_Nihal_Singh",1840,1840),("Sher Singh","Sher_Singh",1841,1843),("Duleep Singh","Duleep_Singh",1843,1849)],[("Lahore","Lahore",1799,1849)]),
("in-sikh-misls","Sikh Confederacy (Misls)",1707,1809,"Sikh_Confederacy",None,None,[],[]),
("in-mysore","Kingdom of Mysore",1399,1950,"Kingdom_of_Mysore","Ruler of Mysore","Kingdom_of_Mysore",
 [("Hyder Ali","Hyder_Ali",1761,1782),("Tipu Sultan","Tipu_Sultan",1782,1799),("Krishnaraja Wadiyar III","Krishnaraja_Wadiyar_III",1799,1868),("Jayachamarajendra Wadiyar","Jayachamarajendra_Wadiyar",1940,1950)],
 [("Srirangapatna","Srirangapatna",1610,1799),("Mysore","Mysore",1799,1950)]),
("in-hyderabad","Hyderabad State",1724,1948,"Hyderabad_State","Nizam","Hyderabad_State",
 [("Asaf Jah I","Asaf_Jah_I",1724,1748),("Mir Osman Ali Khan","Mir_Osman_Ali_Khan",1911,1948)],[("Aurangabad","Aurangabad",1724,1763),("Hyderabad","Hyderabad",1763,1948)]),
("in-awadh","Awadh (Oudh)",1722,1858,"Oudh_State","Nawab","Oudh_State",
 [("Saadat Ali Khan I","Saadat_Ali_Khan_I",1722,1739),("Shuja-ud-Daula","Shuja-ud-Daula",1754,1775),("Wajid Ali Shah","Wajid_Ali_Shah",1847,1856)],[("Faizabad","Faizabad",1722,1775),("Lucknow","Lucknow",1775,1856)]),
("in-travancore","Travancore",1729,1949,"Kingdom_of_Travancore","Maharaja","Kingdom_of_Travancore",[("Marthanda Varma","Marthanda_Varma",1729,1758),("Chithira Thirunal","Chithira_Thirunal_Balarama_Varma",1924,1949)],[("Padmanabhapuram","Padmanabhapuram",1729,1795),("Thiruvananthapuram","Thiruvananthapuram",1795,1949)]),
("in-cochin","Kingdom of Cochin",1100,1949,"Kingdom_of_Cochin",None,None,[],[]),
("in-carnatic","Carnatic Sultanate (Nawabs of Arcot)",1692,1855,"Carnatic_Sultanate",None,None,[],[("Arcot","Arcot",1692,1768)]),
("in-eic","Company rule in India",1757,1858,"Company_rule_in_India","Governor-General","List_of_governors-general_of_India",
 [("Warren Hastings","Warren_Hastings",1773,1785),("Charles Cornwallis","Charles_Cornwallis,_1st_Marquess_Cornwallis",1786,1793),("Richard Wellesley","Richard_Wellesley,_1st_Marquess_Wellesley",1798,1805),("Lord Dalhousie","James_Broun-Ramsay,_1st_Marquess_of_Dalhousie",1848,1856),("Charles Canning","Charles_Canning,_1st_Earl_Canning",1856,1858)],
 [("Calcutta","Kolkata",1772,1858)]),
("in-east-pakistan","East Pakistan",1947,1971,"East_Pakistan",None,None,[],[("Dacca (Dhaka)","Dhaka",1947,1971)]),
("c-bangladesh","Bangladesh",1971,None,"Bangladesh",None,None,[],[("Dhaka","Dhaka",1971,None)]),
("in-dutch-ceylon","Dutch Ceylon",1640,1796,"Dutch_Ceylon",None,None,[],[]),
("in-sikkim","Kingdom of Sikkim",1642,1975,"Kingdom_of_Sikkim",None,None,[],[("Yuksom","Kingdom_of_Sikkim",1642,1670),("Rabdentse","Kingdom_of_Sikkim",1670,1793),("Tumlong","Kingdom_of_Sikkim",1793,1894),("Gangtok","Kingdom_of_Sikkim",1894,1975)]),
("in-mrauk-u","Kingdom of Mrauk U (Arakan)",1429,1785,"Kingdom_of_Mrauk_U",None,None,[],[]),
("in-somavamshi","Somavamshi dynasty",882,1110,"Somavamshi_dynasty",None,None,[],[]),
]
SNAP={
"Indus valley civilization":["in-indus"],"Vedic Aryans":["in-vedic"],"Magadha":"lineage:magadha",
"Kosala":["in-kosala"],"Kasi":["in-kasi"],"Kuru":["in-kuru"],"Pancala":["in-panchala"],"Avanti":["in-avanti"],"Vatsa":["in-vatsa"],"Malla":["in-malla"],"Surasena":["in-surasena"],"Gandhāra":["in-gandhara"],
"Mauryan Empire":"lineage:magadha","Kushan Empire":["in-kushan"],"Satavahanihara":["in-satavahana"],"Saka Kingdom":["in-western-satraps"],"Suren Kingdom":["in-indo-parthian"],
"Kalinga":"lineage:kalinga","Gupta Empire":["in-gupta"],"Vakataka":["in-vakataka"],"Pallavas":["in-pallava"],"Pallava state":["in-pallava"],"Pallava":["in-pallava"],
"Chalukyas":["in-chalukya-badami"],"Chalukya Empire":["in-western-chalukya"],"Western Chalukyas":["in-western-chalukya"],
"Chola":["in-chola-early"],"Cholas":"lineage:chola","Chola Empire":"lineage:tamil","Pandyas":["in-pandya"],"Pandya state":"lineage:pandya","Cheras":["in-chera"],
"Kadambas":["in-kadamba"],"Western Gangas":["in-western-ganga"],"Vishnu-Kundins":["in-vishnukundina"],"Kamarupa":["in-kamarupa"],"Kanauj":"lineage:kanauj","Shaskanka":["in-gauda"],
"Maitraka Kingdom":["in-maitraka"],"Vallabhi":["in-maitraka"],"Palas":["in-pala"],"Rashtrakuta state":["in-rashtrakuta"],"Rashtrakuta":["in-rashtrakuta"],
"Gurjara Pratihara":["in-pratihara"],"Pratiharas":["in-pratihara"],"Chauhans":["in-chahamana"],"Kingdom of Kashmir":["in-karkota"],"Kingdom of Sind":["in-sindh-brahmin"],
"Hindu Shahis":["in-hindu-shahi"],"Ghaznavid Emirate":["in-ghaznavid"],"Senas":["in-sena"],"Chandellas":["in-chandela"],"Paramas":["in-paramara"],"Solankis":["in-chaulukya"],"Klachuris":["in-kalachuri-tripuri"],
"Orissa":"lineage:orissa","Somvamsis":["in-somavamshi"],"Ceylon (Dutch)":["in-dutch-ceylon"],"Sikkim (Indian princely state)":["in-sikkim"],"Arakan (Indian princely state)":["in-mrauk-u"],"Sultanate of Delhi":["in-delhi-sultanate"],"Bahmani Kingdom":["in-bahmani"],"Ahmadnagar":["in-ahmadnagar"],"Bijapur":["in-bijapur"],"Golkonda":["in-golconda"],"Golconda":["in-golconda","in-hyderabad"],
"Bidar":["in-bidar"],"Berar":["in-berar"],"Vijayanagara":["in-vijayanagara"],"Gujarat":["in-gujarat-sultanate"],"Sikhs":["in-sikh-misls","in-sikh-empire"],"Sikh Empire":["in-sikh-empire"],"Sikh Confederacy":["in-sikh-misls"],"Lahore":["in-sikh-misls"],
"Mysore":["in-mysore"],"Mysore (Indian princely state)":["in-mysore"],"Nizam's Dominions":["in-hyderabad"],"Oudh":["in-awadh"],"Travancore":["in-travancore"],"Cochin":["in-cochin"],"Carnatic":["in-carnatic"],
"British East India Company":["in-eic"],"Bangladesh":["in-east-pakistan","c-bangladesh"],
}
LIN={"magadha":["in-magadha-haryanka","in-magadha-shishunaga","in-nanda","in-maurya","in-shunga","in-gupta"],
"kalinga":["in-kalinga-mahameghavahana","in-eastern-ganga"],"chola":["in-chola-early","in-chola"],
"tamil":["in-chola","in-pandya","in-vijayanagara"],"pandya":["in-pandya","in-vijayanagara"],"kanauj":["in-pushyabhuti","in-pratihara"],
"orissa":["in-somavamshi","in-eastern-ganga","in-gajapati"]}
# fix tamil lineage: Pandya ruled the far south after the Chola collapse (1279); restricted span handled by lineage latest-start rule
EXTRA_CAPS={"mughal":[("Agra","Agra",1526,1571),("Fatehpur Sikri","Fatehpur_Sikri",1571,1585),("Lahore","Lahore",1586,1598),("Agra","Agra",1598,1648),("Shahjahanabad (Delhi)","Shahjahanabad",1648,1857)],
"british-raj":[("Calcutta","Kolkata",1858,1911),("New Delhi","New_Delhi",1911,1947)]}
CTX={"start":-3300,"end":1971,"title":"South Asia through time","text":"South Asia's history runs from the Indus Valley Civilisation (c. 3300–1300 BC) through the Vedic period and the Mahajanapadas, the Maurya and Gupta empires, regional powers such as the Pallavas, Chalukyas, Rashtrakutas, Palas and Cholas, the Delhi Sultanate (1206–1526) and Vijayanagara (1336–1646), the Mughal Empire, the Marathas and the Sikh Empire, Company rule and the British Raj with its hundreds of princely states, and the 1947 partition into India and Pakistan (and, in 1971, Bangladesh). Borders on this map are simplified; many states overlapped or shared overlordship.","source":"https://en.wikipedia.org/wiki/History_of_the_Indian_subcontinent","sources":[{"name":"Wikipedia: History of the Indian subcontinent","url":"https://en.wikipedia.org/wiki/History_of_the_Indian_subcontinent"}]}
RETRY={('Calcutta', '1772'), ('Khajuraho', '831'), ('Manyakheta', '818'), ('Faizabad', '1722'), ('Chandragiri', '1592'), ('Bidar', '1425'), ('Vellore', '1604'), ('Tripuri', '675'), ('Delhi', '1335'), ('Calcutta', '1858'), ('Dhara', '800'), ('Agra', '1598'), ('Vijayanagara (Hampi)', '1336'), ('Kannauj', '810'), ('Padmanabhapuram', '1729'), ('Valabhi', '475'), ('Rajagriha', '-544'), ('Thanjavur', '848'), ('Anahilapataka (Patan)', '940'), ('Karnasuvarna', '590'), ('Arcot', '1692'), ('Aror', '632'), ('Bidar', '1492'), ('Hyderabad', '1763'), ('Agra', '1506')}
d=json.load(open(P));pol={p['id']:p for p in d['polities']}
ids=[]
for i,l,s,e,a,t,v,R,C in SPEC:
    p={"id":i,"label":l,"start":s,"end":e,"article":a,"context":"south-asia","sources":[]}
    if R:p["sources"]=[{"type":"manual","title":t,"records":[{"name":n,"page":pg,"start":rs,"end":re,"title":t,"verify":v,"verify_also":pg} for n,pg,rs,re in R]}]
    if C:p["capitals_manual"]=[{"name":n,"start":cs,"end":ce,"page":pg} for n,pg,cs,ce in C]
    if i in("in-pala","in-sikkim"):p["capital_articles"]=[]  # infobox capital row is free text ('Various'), not parseable
    if i=="in-gupta":p["capitals_manual"]=[{"name":"Pataliputra","start":240,"end":550,"page":"Gupta_Empire"}];p["capital_articles"]=[]
    for c in p.get("capitals_manual",[]):
        if (c["name"],str(c["start"])) in RETRY:c["page"]=a  # town article lacks the years; cite the polity article that states them
    if i in pol:pol[i].update(p)
    else:d['polities'].append(p)
    ids.append(i)
for k,C in EXTRA_CAPS.items():
    pol[k]["capitals_manual"]=[{"name":n,"start":cs,"end":ce,"page":pol[k]["article"] if (n,str(cs)) in RETRY else pg} for n,pg,cs,ce in C];pol[k]["context"]="south-asia";ids.append(k)
for k in ["maratha","india","c-pakistan"]:pol[k]["context"]="south-asia";ids.append(k)
d['snapshots'].update(SNAP);d['lineages'].update(LIN);d['contexts']['south-asia']=CTX
json.dump(d,open(P,'w'),indent=1,ensure_ascii=False)
open('tools/india/ids.txt','w').write(' '.join(ids))
print(len(ids))
