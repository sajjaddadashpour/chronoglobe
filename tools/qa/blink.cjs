// Watches named markers for 30s and counts visibility/text flips. BASE=... node tools/qa/blink.cjs
const {chromium}=require('playwright');const B=process.env.BASE||'http://localhost:8080';
(async()=>{const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});let worst=0;
for(const mob of [false,true]){const p=await b.newPage(mob?{viewport:{width:390,height:844},isMobile:true,hasTouch:true}:{viewport:{width:1440,height:900}});
 await p.goto(B+'/?year=-9000&lat=37&lng=38&alt=1.2',{timeout:120000});await p.waitForFunction(()=>window.__shown!==undefined,{timeout:150000});await p.waitForTimeout(6000);
 const r=await p.evaluate(()=>new Promise(res=>{const st={},fl={};const t0=Date.now();const iv=setInterval(()=>{for(const m of document.querySelectorAll('.mk.site')){const n=m.textContent;if(!m.__id)m.__id=Math.random();const cs=getComputedStyle(m);const v=[cs.visibility,cs.opacity,m.classList.contains('crowd'),m.__id,m.isConnected,cs.display,(m.parentNode&&getComputedStyle(m.parentNode).display)].join('|');if(st[n]!==undefined&&st[n]!==v)fl[n]=(fl[n]||0)+1;st[n]=v}if(Date.now()-t0>30000){clearInterval(iv);res(fl)}},100)}));
 const top=Object.entries(r).sort((a,b)=>b[1]-a[1]).slice(0,6);worst=Math.max(worst,...top.map(x=>x[1]),0);console.log(mob?'mobile':'desktop','flips in 30s:',JSON.stringify(top));await p.close()}
console.log(worst>2?'FAIL blink':'steady');await b.close();process.exit(worst>2?1:0)})();
