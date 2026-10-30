// Live mobile check: 390x844 touch viewport, every snapshot; fails on any rendered polygon > hemisphere.
const {chromium}=require('playwright');const B=process.env.BASE||'https://chronoglobe.si';const only=process.argv.slice(2).map(Number);
(async()=>{const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
const p=await b.newPage({viewport:{width:390,height:844},isMobile:true,hasTouch:true});await p.goto(B+'/?year=1500');
await p.waitForFunction(()=>window.__shown!==undefined,{timeout:180000});
await p.addScriptTag({path:'node_modules/d3-array/dist/d3-array.min.js'});await p.addScriptTag({path:'node_modules/d3-geo/dist/d3-geo.min.js'});
const years=only.length?only:await p.evaluate(()=>fetch('data/index.json').then(r=>r.json()).then(x=>x.map(e=>e.year)));let bad=0;
for(const y of years){await p.evaluate(y=>jump(y),y);await p.waitForTimeout(800);
 const r=await p.evaluate(()=>{const P=window.__g.polygonsData();return [window.__shown,P.length,P.filter(f=>d3.geoArea(f)>2*Math.PI).map(f=>f.properties.NAME)]});
 if(r[2].length){bad++;console.log('BAD',y,r)}else console.log('ok',y,r[0],r[1])}
for(const y of [1500,1000]){await p.evaluate(y=>jump(y),y);await p.waitForTimeout(7000);await p.screenshot({path:`shots/v12-mobile-live-${y}.png`,timeout:120000})}
console.log(bad?'FAIL '+bad:'mobile ok');await b.close();process.exit(bad?1:0)})();
