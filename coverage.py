import json,random,urllib.request,urllib.parse,concurrent.futures as cf
random.seed(7);res={}
def chk(a):
    n,y=a
    try:c=json.load(urllib.request.urlopen(f"http://localhost:8080/api/card?name={urllib.parse.quote(n)}&year={y}",timeout=90))
    except Exception as e:return (n,y,'err',None)
    return (n,y,c.get('found'),[r['name'] for r in c.get('rulers',[])])
jobs=[]
for y,f in [(-1,'world_bc1'),(1500,'world_1500'),(1914,'world_1914')]:
    names=sorted({ft['properties']['NAME'] for ft in json.load(open(f'public/data/{f}.geojson'))['features'] if ft['properties'].get('NAME')})
    jobs+= [(n,y) for n in random.sample(names,25)]
with cf.ThreadPoolExecutor(4) as ex:out=list(ex.map(chk,jobs))
for y in (-1,1500,1914):
    o=[x for x in out if x[1]==y];hit=[x for x in o if x[3]]
    print(y,f'{len(hit)}/{len(o)} with ruler; wiki found {sum(1 for x in o if x[2])}')
    for x in hit:print('   ',x[0],'->',x[3])
