const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
const p=await b.newPage({viewport:{width:1440,height:900}});p.on('pageerror',e=>console.log('ERR',e.message));
for(const [q,n] of [['year=-9000&lat=37&lng=39&alt=1.5','v4-9000bc-gobekli-tepe']]){
 await p.goto('http://localhost:8080/?'+q);await p.waitForFunction(()=>window.__shown!==undefined,{timeout:90000});await p.waitForTimeout(15000);
 await p.screenshot({timeout:120000,path:`shots/${n}.png`});console.log(n)}
await b.close()})();
