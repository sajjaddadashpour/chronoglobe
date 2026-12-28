// Temporary, removed before review.
const fs=require('fs');let s=fs.readFileSync(__dirname+'/main_page.cjs','utf8');s=s.slice(0,s.indexOf('(async () => {')).replace("{ format: 'png' }","{ format: 'webp', quality: 84 }").replace("+ '.png'","+ '.webp'").replace("process.argv.slice(2)","['http://localhost:8080','look']");
s+=`(async()=>{const W=process.env.WHAT;fs.mkdirSync(OUT,{recursive:true});const b=await browser();
if(W==='old'||W==='new'){for(const [n,w,h,ph] of [['phone',393,711,true],['computer',1440,900,false]].concat(W==='new'?[['phone-side',844,340,true]]:[])){const p=await page(b,w,h,ph);await p.go('/about.html');await wait(500);
 if(W==='new'&&n==='phone'){await p.shot('about');await p.ev('document.getElementById("marks").scrollIntoView()');await wait(300);await p.shot('about-key');await p.go('/');await p.until('window.__shown!==undefined',n);await wait(3000);await p.shot('intro');await p.press('#enter');await wait(3000);await p.shot('first-visit')}
 await p.ev('localStorage.cg_seen=1,localStorage.cg_hint=1');await p.go('/?year=-518');await p.until('window.__shown!==undefined',n);await wait(6000);await p.shot(W+'-'+n);
 if(ph&&W==='old'){await p.press('#more');await wait(1500);await p.shot(W+'-'+n+'-open')}
 if(W==='new'&&n==='phone'){await p.ev('[...document.querySelectorAll(".mk.walk")].find(e=>/Persepolis/.test(e.textContent)).click()');await wait(2500);await p.shot('card');await p.go('/?year=1500&lat=30&lng=45&alt=1.1');await wait(9000);await p.shot('near-1500')}}}
else{const p=await page(b,960,600,false),t=Date.now();await p.go('/place/'+W+'/3d/?tier=1');
 await p.until('document.getElementById("load").hidden&&!document.getElementById("guide").disabled',W+' loads',240);console.log('loaded',Date.now()-t);
 await p.ev('document.head.insertAdjacentHTML("beforeend","<style>body>:not(#view){display:none!important}</style>")');await wait(20000);await p.shot(W+'-0');
 await p.ev('document.getElementById("guide").click()');
 for(let i=1;i<7;i++){await wait(25000);await p.shot(W+'-'+i);console.log(i,Date.now()-t,await p.ev('document.getElementById("stop").textContent.slice(0,90)'))}console.log(p.errors.join('|').slice(0,600))}
b.close();process.exit(0)})().catch(e=>{console.log(e);process.exit(1)})`;
fs.writeFileSync('/tmp/look.cjs',s);process.exit(require('child_process').spawnSync('node',['/tmp/look.cjs'],{stdio:'inherit',env:{...process.env,WHAT:process.argv[2]}}).status);
