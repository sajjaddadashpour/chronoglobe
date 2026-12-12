// Tests that tools/qa/geom_check.cjs fails closed. Each case builds a small tree in a temp folder (a copy of
// geom_check.cjs and public/thin.js, plus a tiny index, snapshot and cultures file), breaks one input, and
// expects exit 1. Usage: node tools/qa/test_geom_check.cjs  (needs d3-geo installed in this repo)
const fs=require('fs'),os=require('os'),path=require('path'),{spawnSync}=require('child_process');
const REPO=path.join(__dirname,'../..');
const square=(x,y,s=1)=>({type:'Polygon',coordinates:[[[x,y],[x,y+s],[x+s,y+s],[x+s,y],[x,y]]]});
function build(change){
  const r=fs.mkdtempSync(path.join(os.tmpdir(),'geom-'));
  fs.mkdirSync(path.join(r,'tools/qa'),{recursive:true});fs.mkdirSync(path.join(r,'public/data'),{recursive:true});
  fs.copyFileSync(path.join(REPO,'tools/qa/geom_check.cjs'),path.join(r,'tools/qa/geom_check.cjs'));
  fs.copyFileSync(path.join(REPO,'public/thin.js'),path.join(r,'public/thin.js'));
  const D=path.join(r,'public/data'),w=(f,o)=>fs.writeFileSync(path.join(D,f),JSON.stringify(o));
  w('index.json',[{year:1900,file:'world_1900.geojson'}]);
  w('world_1900.geojson',{features:[{type:'Feature',properties:{NAME:'P'},geometry:square(10,10)}]});
  w('cultures.json',{features:[{type:'Feature',properties:{NAME:'C',CULTURE:'c'},geometry:square(-100,30)}]});
  if(change)change(D,w);
  return r;
}
function run(r){return spawnSync(process.execPath,[path.join(r,'tools/qa/geom_check.cjs')],
  {env:{...process.env,NODE_PATH:path.join(REPO,'node_modules')},encoding:'utf8'})}
const cases=[
  ['clean tree passes',null,0],
  ['empty index fails',(D,w)=>w('index.json',[]),1],
  ['unlisted snapshot fails',(D,w)=>w('world_1950.geojson',{features:[{type:'Feature',properties:{NAME:'P'},geometry:square(10,10)}]}),1],
  ['CULTURE renamed fails',(D,w)=>w('cultures.json',{features:[{type:'Feature',properties:{NAME:'C',culture:'c'},geometry:square(60,30)}]}),1],
  ['snapshot with no features fails',(D,w)=>w('world_1900.geojson',{features:[]}),1],
  ['culture outside the Americas fails',(D,w)=>w('cultures.json',{features:[{type:'Feature',properties:{NAME:'C',CULTURE:'c'},geometry:square(60,30)}]}),1],
];
let failed=0;
for(const [name,change,want] of cases){const p=run(build(change));const ok=p.status===want;
  if(!ok)failed++;console.log(`${ok?'ok  ':'FAIL'} ${name} (exit ${p.status}, want ${want})${ok?'':'\n'+p.stdout+p.stderr}`)}
console.log(failed?`${failed} failed`:`${cases.length} passed`);process.exit(failed?1:0)
