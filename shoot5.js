const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
const o=await b.newPage({viewport:{width:1200,height:630}});await o.goto('file:///tmp/og.html');await o.waitForTimeout(800);await o.screenshot({path:'public/og.png'});
const p=await b.newPage({viewport:{width:1440,height:900}});
await p.goto('http://localhost:8080/?intro=1&year=1500');await p.waitForFunction(()=>window.__shown!==undefined,{timeout:90000});await p.waitForTimeout(12000);await p.screenshot({timeout:120000,path:'shots/v5-landing.png'});
await p.goto('http://localhost:8080/?year=1914&lat=40&lng=20&alt=1.9');await p.waitForFunction(()=>window.__shown!==undefined,{timeout:90000});await p.waitForTimeout(12000);await p.screenshot({timeout:120000,path:'shots/v5-branded-globe.png'});
console.log('ok');await b.close()})();
