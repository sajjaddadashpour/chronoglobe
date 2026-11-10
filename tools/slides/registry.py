#!/usr/bin/env python3
"""Register polities introduced by the 1700–1950 slides. Run after tools/india/spec.py.
Rulers are manual records; tools/build_rulers.py keeps one only if the cited article
contains its years. Colonies with no single monarch get a sourced government note."""
import json
P = 'data/polities.json'
WIKI = 'https://en.wikipedia.org/wiki/'

def rec(name, page, s, e, title, verify):
    return {'name': name, 'page': page, 'start': s, 'end': e, 'title': title,
            'verify': verify, 'verify_also': page}

def manual(title, verify, rows):
    return {'type': 'manual', 'title': title,
            'records': [rec(n, pg, s, e, title, verify) for n, pg, s, e in rows]}

def gov(text, article):
    return {'text': text, 'source_url': WIKI + article}

# id, label, start, end, article, sources, government or None, capitals or None
NEW = []

def add(i, label, s, e, article, sources=None, government=None, capitals=None):
    p = {'id': i, 'label': label, 'start': s, 'end': e, 'article': article, 'sources': sources or [],
         'context': 'south-asia' if i.startswith('in-') or i.startswith('af-') else None}
    if government:
        p['government'] = government
    if capitals:
        p['capitals_manual'] = capitals
    p = {k: v for k, v in p.items() if v is not None}
    NEW.append(p)

add('af-durrani', 'Durrani Empire', 1747, 1823, 'Durrani_Empire',
    [manual('Shah', 'Durrani_Empire', [
        ('Ahmad Shah Durrani', 'Ahmad_Shah_Durrani', 1747, 1772),
        ('Timur Shah Durrani', 'Timur_Shah_Durrani', 1772, 1793),
        ('Zaman Shah Durrani', 'Zaman_Shah_Durrani', 1793, 1801),
        ('Mahmud Shah Durrani', 'Mahmud_Shah_Durrani', 1801, 1803),
        ('Shah Shuja Durrani', 'Shah_Shuja_Durrani', 1803, 1809),
        ('Mahmud Shah Durrani', 'Mahmud_Shah_Durrani', 1809, 1818),
    ])],
    capitals=[{'name': 'Kandahar', 'start': 1747, 'end': 1776, 'page': 'Durrani_Empire'},
              {'name': 'Kabul', 'start': 1776, 'end': 1823, 'page': 'Durrani_Empire'}])

add('af-emirate', 'Emirate of Afghanistan', 1823, 1926, 'Emirate_of_Afghanistan',
    [manual('Emir', 'Emirate_of_Afghanistan', [
        ('Dost Mohammad Khan', 'Dost_Mohammad_Khan', 1826, 1839),
        ('Shah Shuja Durrani', 'Shah_Shuja_Durrani', 1839, 1842),
        ('Dost Mohammad Khan', 'Dost_Mohammad_Khan', 1843, 1863),
        ('Sher Ali Khan', 'Sher_Ali_Khan', 1863, 1879),
        ('Abdur Rahman Khan', 'Abdur_Rahman_Khan', 1880, 1901),
        ('Habibullah Khan', 'Habibullah_Khan', 1901, 1919),
        ('Amanullah Khan', 'Amanullah_Khan', 1919, 1926),
    ])],
    capitals=[{'name': 'Kabul', 'start': 1823, 'end': 1926, 'page': 'Emirate_of_Afghanistan'}])

add('in-bengal-nawabs', 'Nawabs of Bengal', 1717, 1765, 'Nawabs_of_Bengal',
    [manual('Nawab', 'Nawabs_of_Bengal', [
        ('Murshid Quli Khan', 'Murshid_Quli_Khan', 1717, 1727),
        ('Shuja-ud-Din Muhammad Khan', 'Shuja-ud-Din_Muhammad_Khan', 1727, 1739),
        ('Alivardi Khan', 'Alivardi_Khan', 1740, 1756),
        ('Siraj ud-Daulah', 'Siraj_ud-Daulah', 1756, 1757),
    ])],
    capitals=[{'name': 'Murshidabad', 'start': 1717, 'end': 1765, 'page': 'Nawabs_of_Bengal'}])

add('in-kashmir', 'Jammu and Kashmir', 1846, 1947, 'Jammu_and_Kashmir_(princely_state)',
    [{'type': 'manual', 'title': 'Maharaja', 'records': [
        {'name': 'Gulab Singh', 'page': 'Gulab_Singh', 'start': 1846, 'end': 1857, 'title': 'Maharaja', 'verify': 'Jammu_and_Kashmir_(princely_state)', 'verify_also': 'Gulab_Singh'},
        # Ranbir's reign is dated 1856–1885 on his own article; the state article does not print 1885.
        {'name': 'Ranbir Singh', 'page': 'Ranbir_Singh_of_Jammu_and_Kashmir', 'start': 1856, 'end': 1885, 'title': 'Maharaja', 'verify': 'Ranbir_Singh_of_Jammu_and_Kashmir'},
        {'name': 'Pratap Singh', 'page': 'Pratap_Singh_of_Jammu_and_Kashmir', 'start': 1885, 'end': 1925, 'title': 'Maharaja', 'verify': 'Pratap_Singh_of_Jammu_and_Kashmir'},
        {'name': 'Hari Singh', 'page': 'Hari_Singh', 'start': 1925, 'end': 1947, 'title': 'Maharaja', 'verify': 'Jammu_and_Kashmir_(princely_state)', 'verify_also': 'Hari_Singh'},
    ]}],
    capitals=[{'name': 'Jammu / Srinagar', 'start': 1846, 'end': 1947, 'page': 'Jammu_and_Kashmir_(princely_state)'}])

add('in-rajputana', 'Rajput states', 1700, 1947, 'Rajputana', government=gov(
    'Rajputana was a group of princely states (Jaipur, Jodhpur, Udaipur, Bikaner and others) under their own rulers, later supervised by the Rajputana Agency. Not one kingdom.', 'Rajputana'))
add('in-gwalior', 'Gwalior State', 1761, 1948, 'Gwalior_State', government=gov(
    'Gwalior was the Scindia dynasty\'s princely state, one of the successor states of the Maratha Confederacy.', 'Gwalior_State'),
    capitals=[{'name': 'Gwalior', 'start': 1761, 'end': 1948, 'page': 'Gwalior_State'}])
add('in-indore', 'Indore State', 1728, 1948, 'Indore_State', government=gov(
    'Indore was the Holkar dynasty\'s princely state in Malwa.', 'Indore_State'),
    capitals=[{'name': 'Indore', 'start': 1728, 'end': 1948, 'page': 'Indore_State'}])
add('in-baroda', 'Baroda State', 1721, 1949, 'Baroda_State', government=gov(
    'Baroda was the Gaekwad dynasty\'s princely state in Gujarat.', 'Baroda_State'),
    capitals=[{'name': 'Baroda', 'start': 1721, 'end': 1949, 'page': 'Baroda_State'}])
add('in-nagpur', 'Nagpur State', 1743, 1853, 'Nagpur_kingdom', government=gov(
    'Nagpur was ruled by the Bhonsle family until the doctrine of lapse annexed it in 1853.', 'Nagpur_kingdom'))
add('in-bahawalpur', 'Bahawalpur', 1748, 1947, 'Bahawalpur_(princely_state)', government=gov(
    'Bahawalpur was a princely state south of the Sutlej, between the Sikh Empire and Sindh. It acceded to Pakistan in 1947.', 'Bahawalpur_(princely_state)'))
add('in-sindh', 'Sindh', 1701, 1843, 'History_of_Sindh', government=gov(
    'Sindh was ruled by the Kalhora dynasty and, from 1783, the Talpur mirs, until British annexation in 1843.', 'History_of_Sindh'),
    capitals=[{'name': 'Hyderabad', 'start': 1783, 'end': 1843, 'page': 'History_of_Sindh'}])
add('in-ahom', 'Ahom kingdom', 1228, 1826, 'Ahom_kingdom', government=gov(
    'The Ahom kingdom ruled the Brahmaputra valley until the 1826 Treaty of Yandabo ceded Assam to the Company.', 'Ahom_kingdom'))

add('eu-italy-napoleonic', 'Kingdom of Italy (Napoleonic)', 1805, 1814, 'Kingdom_of_Italy_(Napoleonic)',
    [manual('King', 'Kingdom_of_Italy_(Napoleonic)', [('Napoleon', 'Napoleon', 1805, 1814)])],
    capitals=[{'name': 'Milan', 'start': 1805, 'end': 1814, 'page': 'Kingdom_of_Italy_(Napoleonic)'}])
add('eu-rhine', 'Confederation of the Rhine', 1806, 1813, 'Confederation_of_the_Rhine', government=gov(
    'A confederation of German states under Napoleon\'s protection, formed in 1806 when Francis II dissolved the Holy Roman Empire. It was not one kingdom; the map draws the member states as a single area.', 'Confederation_of_the_Rhine'))
add('eu-warsaw', 'Grand Duchy of Warsaw', 1807, 1815, 'Grand_Duchy_of_Warsaw',
    [manual('Duke', 'Grand_Duchy_of_Warsaw', [('Frederick Augustus I of Saxony', 'Frederick_Augustus_I_of_Saxony', 1807, 1815)])],
    capitals=[{'name': 'Warsaw', 'start': 1807, 'end': 1815, 'page': 'Grand_Duchy_of_Warsaw'}])
add('eu-naples-murat', 'Kingdom of Naples (Napoleonic)', 1806, 1815, 'Kingdom_of_Naples_(Napoleonic)',
    [manual('King', 'Kingdom_of_Naples_(Napoleonic)', [('Joachim Murat', 'Joachim_Murat', 1808, 1815)])],
    capitals=[{'name': 'Naples', 'start': 1806, 'end': 1815, 'page': 'Kingdom_of_Naples_(Napoleonic)'}])
add('am-gran-colombia', 'Gran Colombia', 1819, 1831, 'Gran_Colombia',
    [manual('President', 'Gran_Colombia', [('Simón Bolívar', 'Simón_Bolívar', 1819, 1830)])],
    capitals=[{'name': 'Bogotá', 'start': 1819, 'end': 1831, 'page': 'Gran_Colombia'}])
add('am-texas', 'Republic of Texas', 1836, 1845, 'Republic_of_Texas', government=gov(
    'Independent republic from 1836 until annexation by the United States in 1845. Its presidents included Sam Houston and Mirabeau B. Lamar.', 'Republic_of_Texas'))
add('am-oregon', 'Oregon Country', 1818, 1846, 'Oregon_Country', government=gov(
    'Jointly occupied by the United States and Britain from 1818 until the Oregon Treaty of 1846 set the border at the 49th parallel.', 'Oregon_Country'))
add('af-mahdist', 'Mahdist State', 1885, 1898, 'Mahdist_State', government=gov(
    'The Mahdist State, founded by Muhammad Ahmad (the Mahdi) and then ruled by Abdallahi ibn Muhammad, held Sudan from 1885 until the Anglo-Egyptian reconquest of 1898.', 'Mahdist_State'))
add('af-congo', 'Congo Free State', 1885, 1908, 'Congo_Free_State', government=gov(
    'The Congo Free State was the personal colony of Leopold II of Belgium from 1885 until Belgium annexed it in 1908.', 'Congo_Free_State'))

# map name -> list of polity ids (latest whose dates cover the year is not how the loader works:
# it keeps every id whose span contains the year and prefers the last one). Order later-starting last
# only when ranges should not overlap.
SNAP = {
    'Durrani Empire': ['af-durrani'],
    'Emirate of Afghanistan': ['af-emirate'],
    'Nawabs of Bengal': ['in-bengal-nawabs'],
    'Company rule in India': ['in-eic'],
    'Hyderabad State': ['in-hyderabad'],
    'Kingdom of Mysore': ['in-mysore'],
    'Awadh': ['in-awadh'],
    'Rajput states': ['in-rajputana'],
    'Sindh': ['in-sindh'],
    'Bahawalpur': ['in-bahawalpur'],
    'Jammu and Kashmir': ['in-kashmir'],
    'Gwalior State': ['in-gwalior'],
    'Indore State': ['in-indore'],
    'Baroda State': ['in-baroda'],
    'Nagpur State': ['in-nagpur'],
    'Assam': ['in-ahom'],
    'East Bengal': ['in-east-pakistan'],
    'French Empire': ['france-monarchy'],
    'Kingdom of Italy (Napoleonic)': ['eu-italy-napoleonic'],
    'Confederation of the Rhine': ['eu-rhine'],
    'Grand Duchy of Warsaw': ['eu-warsaw'],
    'Kingdom of Naples': ['eu-naples-murat'],
    'Kingdom of Sicily': ['eu-sicily'],
    'British North America': ['britain'],
    'Gran Colombia': ['am-gran-colombia'],
    'Republic of Texas': ['am-texas'],
    'Empire of Brazil': ['empire-brazil'],
    'Republic of New Granada': ['c-colombia'],
    'Argentine Confederation': ['argentina'],
    'Oregon Country': ['am-oregon'],
    'Spanish Florida': ['spain'],
    'Mahdist State': ['af-mahdist'],
    'Congo Free State': ['af-congo'],
    'Belgian Congo': ['af-congo'],
    'French Algeria': ['france-monarchy', 'france-republic'],
    'French Tunisia': ['france-monarchy', 'france-republic'],
    'German South-West Africa': ['germany'],
    'German East Africa': ['germany'],
    'German Kamerun': ['germany'],
    'German Togoland': ['germany'],
    'French West Africa': ['france-monarchy', 'france-republic'],
    'French Madagascar': ['france-monarchy', 'france-republic'],
    'Portuguese Angola': ['eu-portugal'],
    'Portuguese Mozambique': ['eu-portugal'],
    'Lagos Colony': ['britain'],
    'Southern Nigeria Protectorate': ['britain'],
    'Anglo-Egyptian Sudan': ['britain'],
    'Gold Coast': ['britain'],
    'Sierra Leone': ['britain'],
}

d = json.load(open(P))
pol = {p['id']: p for p in d['polities']}
for p in NEW:
    if p['id'] in pol:
        pol[p['id']].update(p)
    else:
        d['polities'].append(p)
        pol[p['id']] = p
# Sikh misls had no single ruler; say so on the card.
if 'in-sikh-misls' in pol:
    pol['in-sikh-misls']['government'] = gov(
        'Twelve sovereign misls in the Dal Khalsa. No single king: sardars decided war and peace together at the Sarbat Khalsa in Amritsar. Maharaja Ranjit Singh absorbed the trans-Sutlej misls into the Sikh Empire; the cis-Sutlej states passed under British protection in 1809.',
        'Sikh_Confederacy')
if 'british-raj' in pol:
    pol['british-raj']['label'] = 'British Raj'
d['snapshots'].update(SNAP)
json.dump(d, open(P, 'w'), indent=1, ensure_ascii=False)
print('polities', len(NEW), 'snapshot names', len(SNAP))
