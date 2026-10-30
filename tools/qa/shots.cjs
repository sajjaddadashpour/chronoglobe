const {chromium}=require('playwright');const U='https://web-production-3ea00f.up.railway.app/';
(async()=>{const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-webgl']});const pg=await b.newPage({viewport:{width:1400,height:900}});
await pg.goto(U,{waitUntil:'networkidle'});await pg.waitForTimeout(3000);await pg.getByText('Explore the globe').click().catch(()=>{});
const slide=async y=>{const box=await pg.locator('#slider').boundingBox();const n=await pg.evaluate(()=>idx.length-1);const i=await pg.evaluate(y=>idx.findIndex(e=>e.year===y),y);
 await pg.mouse.click(box.x+8+(box.width-16)*i/n,box.y+box.height/2);await pg.waitForTimeout(300);
 const got=await pg.evaluate(()=>+document.getElementById('slider').value);if(got!==i){await pg.focus('#slider');for(let k=0;k<Math.abs(i-got);k++)await pg.keyboard.press(i>got?'ArrowRight':'ArrowLeft')}
 await pg.waitForFunction(y=>window.__shown===y,y,{timeout:30000});await pg.waitForTimeout(2500)};
const card=async n=>{await pg.evaluate(n=>openCard(n),n);await pg.waitForFunction(()=>{const i=document.querySelector('#card .hero img');return !i||(i.complete&&i.naturalWidth>0)},null,{timeout:30000}).catch(()=>{});await pg.waitForTimeout(1500)};
for(const job of JSON.parse(process.argv[2])){
 if(job.year)await slide(job.year);
 if(job.pov)await pg.evaluate(p=>g.pointOfView(p,0),job.pov),await pg.waitForTimeout(2500);
 await pg.evaluate(()=>document.getElementById('card').style.display='none');if(job.card)await card(job.card);
 await pg.screenshot({path:'shots/'+job.out});console.log('saved',job.out)}
await b.close()})();
