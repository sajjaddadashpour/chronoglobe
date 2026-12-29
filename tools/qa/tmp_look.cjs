const src = require('fs').readFileSync(__dirname + '/main_page.cjs', 'utf8').split('(async () => {\n')[0];
const VIEWS = {
  stonehenge: { year: -2499, v: { a: '__stand(41.6,34.6,[0,0,3],true,N)', b: '__stand(-9.3,-34.8,[0,0,3],true,N)', c: '__stand(-13.9,-19.8,[0,0,3.6],true,N)', d: '__stand(26,21.5,[0,0,3],true,N)', e: '__stand(-26,-22,[0,0,3],true,N)', f: '__stand(30,-14,[0,0,3],true,N)', g: '__fly(0,N)', h: '__fly(.5,N)' } },
  'machu-picchu': { year: 1450, v: { a: '__stand(131.4,-179.2,[40,60,-6],true,N)', b: '__fly(0,N)', c: '__fly(.6,N)', d: '__stand(131,-176,[40,40,10],true,N)' } },
  petra: { year: 30, v: { a: '__stand(62,22.4,[-7,-4,17],true,N)', b: '__stand(19,9,[-9,-7,17],true,N)', c: '__stand(40,16,[-7,-4,18],true,N)' } },
};
const main = `
(async () => {
  fs.mkdirSync('look', { recursive: true }); const [, slug, only] = process.env.WHAT.match(/^(.*)-(.)$/), V = VIEWS[slug], N = 8, b = await browser();
  const p = await page(b, 720, 450, false);
  await p.cmd('Page.addScriptToEvaluateOnNewDocument', { source: 'window.__hold=true' });
  await p.go('/place/' + slug + '/3d/?tier=2&year=' + V.year);
  if (!await p.until("document.getElementById('free')&&!document.getElementById('free').disabled&&window.__stand&&window.__go", 'opens', 420)) { console.log(await p.ev('document.body.innerText.slice(0,300)'), p.errors.join()); process.exit(1) }
  console.log('loaded', JSON.stringify(await p.ev('window.__me()')));
  await p.ev("(()=>{const s=document.createElement('style');s.textContent='body *{visibility:hidden!important}canvas{visibility:visible!important}';document.head.append(s)})()");
  for (const [k, x] of Object.entries(V.v)) { if (k !== only) continue; const t = Date.now();
    try { const r = await p.ev('(()=>{const r=window.' + x.replace(/N\\)$/, N + ')') + ';return JSON.stringify(r)})()'); await p.ev('window.__crews()');
      const s = await p.cmd('Page.captureScreenshot', { format: 'webp', quality: 92 }); console.log('@@ look/' + slug + '-' + k + '.webp'); const d = s.data; for (let i = 0; i < d.length; i += 3000) console.log(d.slice(i, i + 3000)); console.log('@@ end'); console.log((Date.now() - t) + ' 0 ' + k, r);
    } catch (e) { console.log('FAIL', k, e.message) } }
  b.close(); process.stdout.write('done', () => setTimeout(() => process.exit(0), 1500));
})();`;
process.argv[3] = 'look';
new Function('require', 'process', 'VIEWS', src.replace(/^const VIEWS.*$/m, '') + main)(require, process, VIEWS);
