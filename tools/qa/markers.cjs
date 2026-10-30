// Clicks every marker element at a few years and checks a card opens. BASE=... node tools/qa/markers.cjs
const {chromium}=require('playwright');const B=process.env.BASE||'https://chronoglobe.si';
(async()=>{const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});const p=await b.newPage({viewport:{width:1440,height:900}});
for(const [y,lat,lng] of [[1800,51,10],[1500,40,20],[100,40,15],[1700,40,-95]]){await p.goto(`${B}/?year=${y}&lat=${lat}&lng=${lng}&alt=1.2`);await p.waitForFunction(()=>window.__shown!==undefined,{timeout:120000});await p.waitForTimeout(8000);
 const n=await p.$$eval('.mk',x=>x.length);let ok=0,bad=[];
 for(let i=0;i<n;i++){const r=await p.evaluate(async i=>{const c=document.getElementById('card');c.style.display='none';c.innerHTML='';const m=document.querySelectorAll('.mk')[i];if(!m)return 'gone';m.click();await new Promise(r=>setTimeout(r,2500));return c.style.display==='block'&&c.textContent.trim().length>20?'ok':(m.textContent||'?')},i);r==='ok'?ok++:bad.push(r)}
 console.log(y,'markers',n,'ok',ok,'bad',bad.slice(0,10))}
await b.close()})();
