// node tools/perf/profile.cjs <baseUrl> <label>  -> JSON metrics (desktop + throttled mobile)
const {chromium}=require('playwright');
const base=process.argv[2]||'https://chronoglobe.si',label=process.argv[3]||'run';
(async()=>{const b=await chromium.launch({executablePath:'/usr/bin/google-chrome',args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
const out={};
for(const prof of ['desktop','mobile']){
 const m=prof==='mobile';const c=await b.newContext({viewport:m?{width:390,height:844}:{width:1440,height:900},isMobile:m,hasTouch:m,deviceScaleFactor:m?3:1});
 const p=await c.newPage();const cdp=await c.newCDPSession(p);await cdp.send('Network.enable');await cdp.send('Network.setCacheDisabled',{cacheDisabled:true});
 if(m){await cdp.send('Network.emulateNetworkConditions',{offline:false,latency:150,downloadThroughput:1.6e6/8,uploadThroughput:750e3/8});await cdp.send('Emulation.setCPUThrottlingRate',{rate:4})}
 let bytes=0,byType={};cdp.on('Network.loadingFinished',e=>{bytes+=e.encodedDataLength});
 const types={};cdp.on('Network.responseReceived',e=>{types[e.requestId]=e.type});cdp.on('Network.loadingFinished',e=>{const t=types[e.requestId]||'?';byType[t]=(byType[t]||0)+e.encodedDataLength});
 const t0=Date.now();await p.goto(base+'/?year=1800');await p.waitForFunction(()=>window.__shown!==undefined,{timeout:180000});const ready=Date.now()-t0;
 await p.waitForTimeout(3000);const initBytes=bytes;
 // fps while spinning
 const fps=async(ms)=>p.evaluate(ms=>new Promise(r=>{let n=0,t=performance.now(),worst=0,last=t;function f(now){n++;worst=Math.max(worst,now-last);last=now;if(now-t<ms)requestAnimationFrame(f);else r({fps:+(n*1000/(now-t)).toFixed(1),worstFrameMs:Math.round(worst)})}requestAnimationFrame(f)}),ms);
 await p.evaluate(()=>{const h=document.getElementById('hint');if(h)h.remove()});
 const box=await p.evaluate(()=>{const r=document.getElementById('globe').getBoundingClientRect();return [r.width/2,r.height/2]});
 const spinP=fps(4000);await p.mouse.move(box[0],box[1]);await p.mouse.down();for(let i=0;i<40;i++){await p.mouse.move(box[0]+i*8,box[1]+i*2);await p.waitForTimeout(80)}await p.mouse.up();const spin=await spinP;
 // autoplay
 const b0=bytes;await p.evaluate(()=>document.getElementById('play').click());const play=await fps(8000);await p.evaluate(()=>document.getElementById('play').click());const playBytes=bytes-b0;
 const mem=await p.evaluate(()=>performance.memory?Math.round(performance.memory.usedJSHeapSize/1e6):null);
 out[prof]={readyMs:ready,initKB:Math.round(initBytes/1024),byTypeKB:Object.fromEntries(Object.entries(byType).map(([k,v])=>[k,Math.round(v/1024)])),spin,play,playKB:Math.round(playBytes/1024),heapMB:mem,domNodes:await p.evaluate(()=>document.getElementsByTagName('*').length)};
 await c.close()}
console.log(JSON.stringify({label,base,...out},null,1));await b.close()})();
