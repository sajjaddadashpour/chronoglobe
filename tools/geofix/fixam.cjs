const fs=require('fs'),D='/workspace/history-globe/public/data/';let n=0;
for(const f of fs.readdirSync(D).filter(f=>f.endsWith('.geojson'))){const gj=JSON.parse(fs.readFileSync(D+f));let ch=0;
 for(const ft of gj.features){if(!ft.geometry||ft.properties.NAME)continue;const P=ft.geometry.type==='Polygon'?[ft.geometry.coordinates]:ft.geometry.coordinates;
  const keep=P.filter(p=>!p.some(r=>r.some((c,i)=>i&&Math.abs(c[0]-r[i-1][0])>180)));if(keep.length!==P.length){n+=P.length-keep.length;ch=1;ft.geometry=keep.length?{type:'MultiPolygon',coordinates:keep}:null}}
 gj.features=gj.features.filter(f=>f.geometry);if(ch)fs.writeFileSync(D+f,JSON.stringify(gj))}console.log('dropped unnamed antimeridian polygons',n)
