import {geoArea} from 'd3-geo';import fs from 'fs';
const D='/workspace/history-globe/public/data/',fix=process.argv[2]==='fix';let tot=0,files=0;const per={};
for(const f of fs.readdirSync(D).filter(f=>f.endsWith('.geojson'))){const gj=JSON.parse(fs.readFileSync(D+f));let n=0;
 for(const ft of gj.features){if(!ft.geometry)continue;const polys=ft.geometry.type==='Polygon'?[ft.geometry.coordinates]:ft.geometry.coordinates;
  for(const p of polys){const a=geoArea({type:'Polygon',coordinates:p});if(a>2*Math.PI){n++;(per[ft.properties.NAME]??=[]).push(f.replace(/world_|\.geojson/g,''));if(fix)p.forEach(r=>r.reverse())}}}
 if(n){files++;tot+=n;if(fix)fs.writeFileSync(D+f,JSON.stringify(gj))}}
console.log('inverted polygons',tot,'in',files,'snapshots');for(const[k,v]of Object.entries(per))console.log(' ',k,v.length,v.slice(0,6).join(','));
