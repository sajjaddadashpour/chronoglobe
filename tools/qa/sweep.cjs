// Headless sweep of every snapshot on the live site: JS errors, failed requests, overlapping labels.
// usage: NODE_PATH=<dir with playwright> node tools/qa/sweep.cjs [url]
const {chromium}=require('playwright');const U=process.argv[2]||'https://web-production-3ea00f.up.railway.app/';
(async()=>{const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-webgl']});const pg=await b.newPage({viewport:{width:1400,height:900}});
let cur='boot';const errs=[],fails=[];
pg.on('pageerror',e=>errs.push([cur,e.message]));pg.on('console',m=>{if(m.type()==='error')errs.push([cur,m.text()])});
pg.on('requestfailed',r=>fails.push([cur,r.url(),r.failure()?.errorText]));pg.on('response',r=>{if(r.status()>=400)fails.push([cur,r.url(),r.status()])});
await pg.goto(U,{waitUntil:'networkidle'});await pg.waitForTimeout(3000);await pg.getByText('Explore the globe').click().catch(()=>{});
const n=await pg.evaluate(()=>+document.getElementById('slider').max);const rows=[];
for(let i=0;i<=n;i++){
 const y=await pg.evaluate(i=>{const s=document.getElementById('slider');s.value=i;s.dispatchEvent(new Event('input',{bubbles:true}));return idx[i].year},i);cur=y;
 await pg.waitForFunction(y=>window.__shown===y,y,{timeout:30000}).catch(()=>errs.push([y,'TIMEOUT loading snapshot']));await pg.waitForFunction(()=>g.htmlElementsData().every(l=>l.__el&&l.__el.isConnected),null,{timeout:20000}).catch(()=>{});await pg.waitForTimeout(1500);
 const r=await pg.evaluate(()=>{const els=[...document.querySelectorAll('.lbl,.mk')].filter(e=>e.style.visibility!=='hidden'&&getComputedStyle(e).opacity!=='0'&&e.offsetParent);
  const R=els.map(e=>{const t=e.querySelector('.t');const x=(t&&getComputedStyle(t).display!=='none')?e:(e.querySelector('.dot')||e);const b=x.getBoundingClientRect();return {n:e.textContent,b,fs:parseFloat(getComputedStyle(e).fontSize)}}).filter(o=>o.b.width>0&&o.b.x>-50&&o.b.x<1450);
  const ov=[];for(let i=0;i<R.length;i++)for(let j=i+1;j<R.length;j++){const a=R[i].b,c=R[j].b;const w=Math.min(a.right,c.right)-Math.max(a.left,c.left),h=Math.min(a.bottom,c.bottom)-Math.max(a.top,c.top);if(w>4&&h>4)ov.push(R[i].n+' × '+R[j].n)}
  return {vis:R.length,ov,small:R.filter(o=>o.fs<9&&o.n).map(o=>o.n)}});
 rows.push({y,...r});}
console.log(JSON.stringify({errs,fails,rows},null,0));await b.close()})();
