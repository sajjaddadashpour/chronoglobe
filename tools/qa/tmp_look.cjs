// Temporary, removed before review.
const fs=require('fs');let s=fs.readFileSync(__dirname+'/main_page.cjs','utf8');s=s.slice(0,s.indexOf('(async () => {'));
s+=`(async()=>{fs.mkdirSync(OUT,{recursive:true});const b=await browser();
if(process.env.OLD){for(const [n,w,h,ph] of [['before-phone',393,711,true],['before-computer',1440,900,false]]){const p=await page(b,w,h,ph);await p.go('/about.html');await wait(500);await p.ev('localStorage.cg_seen=1,localStorage.cg_hint=1');await p.go('/?year=-518');await p.until('window.__shown!==undefined',n);await wait(6000);await p.shot(n);if(ph){await p.press('#more');await wait(1500);await p.shot(n+'-open')}}}
else await Promise.all(['persepolis','amarna'].map(async slug=>{const p=await page(b,960,600,false);await p.go('/place/'+slug+'/3d/?tier=1');const t=Date.now();
 await p.until('document.getElementById("load")&&document.getElementById("load").hidden',slug+' loads',200);console.log(slug,'loaded',Date.now()-t);
 await p.ev('document.head.insertAdjacentHTML("beforeend","<style>body>:not(#view){display:none!important}</style>")');await wait(25000);await p.shot('place-'+slug+'-start');
 await p.ev('document.getElementById("guide").click()');
 for(let i=1;i<5;i++){await wait(22000);await p.shot('place-'+slug+'-'+i)}console.log(slug,p.errors.join('|').slice(0,600))}));
b.close();process.exit(0)})()`;
fs.writeFileSync('/tmp/look.cjs',s);require('child_process').spawnSync('node',['/tmp/look.cjs',...process.argv.slice(2)],{stdio:'inherit'});
