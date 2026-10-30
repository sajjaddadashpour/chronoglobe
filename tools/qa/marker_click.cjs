// Direct click/tap on named markers (desktop + 390x844 touch). BASE=... node tools/qa/marker_click.cjs
const {chromium}=require('playwright');const B=process.env.BASE||'http://localhost:8080';
const T=process.env.ONLY?[]:[['Shahr-e Sukhteh',1900,31,60],['Susa',1900,32,48],['Jericho',1900,32,35],['Arg-e Bam',1900,29,58],['Persepolis',1900,30,53],['Cree',1700,55,-95]];
(async()=>{if(process.env.ONLY)T.push(...JSON.parse(process.env.ONLY));const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});let bad=0;
for(const mob of [false,true]){const p=await b.newPage(mob?{viewport:{width:390,height:844},isMobile:true,hasTouch:true}:{viewport:{width:1440,height:900}});
 p.on('pageerror',e=>console.log('ERR',e.message));for(const [n,y,lat,lng] of T){await p.goto(`${B}/?year=${y}&lat=${lat}&lng=${lng}&alt=1.0`,{timeout:120000});await p.waitForFunction(()=>window.__shown!==undefined,{timeout:150000});await p.waitForTimeout(7000);
  const pos=await p.evaluate(n=>{const m=[...document.querySelectorAll('.mk,.lbl')].find(e=>(e.textContent.trim().startsWith(n)||e.textContent.includes(n))&&e.style.visibility!=='hidden');if(!m)return null;const r=(m.querySelector('.dot')||m).getBoundingClientRect();return [r.left+r.width/2+3,r.top+r.height/2+3]},n);
  if(!pos){console.log(mob?'M':'D',n,'MARKER NOT FOUND');bad++;continue}
  if(mob)await p.touchscreen.tap(pos[0],pos[1]);else await p.mouse.click(pos[0],pos[1]);await p.waitForTimeout(800);
  if(await p.$('#mkpick')){const bs=await p.$$('#mkpick button');for(const x of bs)if((await x.textContent()).includes(n)){await x.click();break}}
  await p.waitForTimeout(2500);const t=(await p.textContent('#card'))||'';const ok=t.includes(n.split(' ')[0]);if(!ok)bad++;console.log(mob?'M':'D',n,ok?'ok':'FAIL',t.replace(/\s+/g,' ').slice(0,60))}
 await p.close()}
console.log(bad?'FAIL '+bad:'all ok');await b.close();process.exit(bad?1:0)})();
