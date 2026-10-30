const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
const p=await b.newPage({viewport:{width:1440,height:900},deviceScaleFactor:1});p.on('pageerror',e=>console.log('ERR',e.message));
const go=async(q,n,pov,extra)=>{await p.goto('http://localhost:8080/?'+q);await p.waitForFunction(()=>window.__shown!==undefined,{timeout:90000});
 if(pov)await p.evaluate(v=>document.querySelector('#globe')&&0,pov);await p.waitForTimeout(extra||9000);await p.screenshot({timeout:120000,path:`shots/${n}.png`});console.log(n,await p.evaluate(()=>window.__shown))};
await go('year=-1','v2-0001bc');await go('year=1500','v2-1500');await go('year=1914','v2-1914');
await go('year=-1&card=Roman%20Empire','v2-card-roman-empire',null,14000);
await b.close()})();
