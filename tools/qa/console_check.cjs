// Pre-push smoke test: load the site in headless Chrome and fail on any page error or console error.
// usage: node tools/qa/console_check.cjs [baseUrl]   (default http://localhost:8080)
const {chromium}=require('playwright');
const base=process.argv[2]||'http://localhost:8080';
const Q=['','?year=1600&lat=7&lng=6&card=Benin','?year=1300','?year=1914&card=France','?year=-500'];
(async()=>{const b=await chromium.launch({executablePath:'/usr/bin/google-chrome',args:['--use-angle=swiftshader','--enable-unsafe-swiftshader']});
let bad=0;const p=await b.newPage();
p.on('pageerror',e=>{bad++;console.log('PAGE ERROR',p.url(),e.message)});
p.on('console',m=>{if(m.type()==='error'){bad++;console.log('CONSOLE ERROR',p.url(),m.text())}});
for(const q of Q){await p.goto(base+'/'+q);try{await p.waitForFunction(()=>window.__shown!==undefined,{timeout:60000})}catch(e){bad++;console.log('NEVER RENDERED',q)}await p.waitForTimeout(3000)}
await b.close();console.log(bad?`FAIL ${bad}`:'console ok');process.exit(bad?1:0)})();
