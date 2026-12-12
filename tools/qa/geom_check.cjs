// Fails (exit 1) if any polygon in the served layers covers more than a hemisphere (inverted ring winding) or a
// cultural zone falls outside the Americas. Usage: node tools/qa/geom_check.cjs [file ...]
//
// With no arguments it fails closed: it also fails if public/data/index.json lists no snapshots, if a
// world_*.geojson in public/data is not listed in the index (so it would go unchecked), if a file has no
// features at all, or if no feature in cultures.json carries CULTURE (so the Americas test would check nothing).
const d3=require('d3-geo'),fs=require('fs'),path=require('path');const D=path.join(__dirname,'../../public/data');
const {thinGeom,clean}=require('../../public/thin.js');const MOB=process.env.MOBILE!=='0';
let bad=0;const fail=m=>{bad++;console.log('INPUT',m)};
let files=process.argv.slice(2);const all=!files.length;
if(all){
 let idx;try{idx=JSON.parse(fs.readFileSync(D+'/index.json'))}catch(e){fail('public/data/index.json cannot be read: '+e.message);idx=[]}
 if(!Array.isArray(idx)||!idx.length){fail('public/data/index.json lists no snapshots');idx=[]}
 const listed=new Set(idx.map(e=>e&&e.file));
 const onDisk=fs.readdirSync(D).filter(f=>/^world_.*\.geojson$/.test(f));
 for(const f of onDisk)if(!listed.has(f))fail(`${f} is in public/data but not in index.json, so it would go unchecked`);
 files=[...idx.map(e=>D+'/'+e.file),D+'/cultures.json'];
}
let read=0,cultures=0;
for(const f of files){const g=JSON.parse(fs.readFileSync(f));read++;
 if(!Array.isArray(g.features)||!g.features.length){fail(`${path.basename(f)} has no features`);continue}
 for(const ft0 of g.features){if(!ft0.geometry)continue;const props=ft0.properties||{};if(props.CULTURE)cultures++;
 for(const mode of MOB?['full','mobile']:['full']){const ft={...ft0,properties:props,geometry:clean(mode==='full'?JSON.parse(JSON.stringify(ft0.geometry)):thinGeom(JSON.parse(JSON.stringify(ft0.geometry)),3))};if(!ft.geometry.coordinates.length)continue;const a=d3.geoArea(ft);
 if(a>2*Math.PI){bad++;console.log('HEMISPHERE+',mode,path.basename(f),props.NAME,a.toFixed(2))}
 if(props.CULTURE){const [[x0,y0],[x1,y1]]=d3.geoBounds(ft);if(a>0.05||x0<-170||x1>-30){bad++;console.log('CULTURE out of bounds',props.NAME,a.toFixed(4),x0,x1)}}}}}
if(all&&!cultures)fail('no feature in cultures.json carries CULTURE, so no cultural zone was checked');
console.log(`read ${read} files, ${cultures} cultural zones`);
console.log(bad?`FAIL ${bad}`:'geometry ok');process.exit(bad?1:0)
