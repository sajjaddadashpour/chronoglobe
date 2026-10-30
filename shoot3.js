const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
const p=await b.newPage({viewport:{width:1440,height:900}});p.on('pageerror',e=>console.log('ERR',e.message));
for(const [q,n] of [['year=-1&card=Roman%20Empire','v3-card-1bc-rome'],['year=1500&card=Ottoman%20Empire','v3-card-1500-ottoman'],['year=1914&card=Russian%20Empire','v3-card-1914-russia']]){
 await p.goto('http://localhost:8080/?'+q);await p.waitForFunction(()=>window.__shown!==undefined,{timeout:90000});await p.waitForTimeout(14000);
 await p.screenshot({timeout:120000,path:`shots/${n}.png`});console.log(n)}
await b.close()})();
