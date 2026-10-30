// Fails (exit 1) if any polygon in the served layers covers more than a hemisphere (inverted ring winding) or a
// cultural zone falls outside the Americas. Usage: node tools/qa/geom_check.cjs [file ...]
const d3=require('d3-geo'),fs=require('fs'),path=require('path');const D=path.join(__dirname,'../../public/data');
const files=process.argv.slice(2).length?process.argv.slice(2):[...JSON.parse(fs.readFileSync(D+'/index.json')).map(e=>D+'/'+e.file),D+'/cultures.json'];
const {thinGeom,clean}=require('../../public/thin.js');const MOB=process.env.MOBILE!=='0';
let bad=0;for(const f of files){const g=JSON.parse(fs.readFileSync(f));for(const ft0 of g.features){if(!ft0.geometry)continue;
 for(const mode of MOB?['full','mobile']:['full']){const ft={...ft0,geometry:clean(mode==='full'?JSON.parse(JSON.stringify(ft0.geometry)):thinGeom(JSON.parse(JSON.stringify(ft0.geometry)),3))};if(!ft.geometry.coordinates.length)continue;const a=d3.geoArea(ft);
 if(a>2*Math.PI){bad++;console.log('HEMISPHERE+',mode,path.basename(f),ft.properties.NAME,a.toFixed(2))}
 if(ft.properties.CULTURE){const [[x0,y0],[x1,y1]]=d3.geoBounds(ft);if(a>0.05||x0<-170||x1>-30){bad++;console.log('CULTURE out of bounds',ft.properties.NAME,a.toFixed(4),x0,x1)}}}}}
console.log(bad?`FAIL ${bad}`:'geometry ok');process.exit(bad?1:0)
