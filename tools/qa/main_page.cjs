// Opens the main page in a real browser, at phone and computer size, and fails when it gets crowded or a 3D place can't be reached.
//     PORT=8080 python3 server.py &  node tools/qa/main_page.cjs http://localhost:8080 shots
// Needs Node 22 and Chrome (CHROME=path), no packages. Pictures land in the folder given. See docs/main-page.md.
const fs = require('fs'), os = require('os'), path = require('path'), { spawn } = require('child_process');
const [BASE = 'http://localhost:8080', OUT = 'shots', ONLY] = process.argv.slice(2); // ONLY: 'places' or 'belt', to run half of it
const wait = ms => new Promise(r => setTimeout(r, ms));
let bad = 0; const check = (ok, what, more = '') => { if (!ok) bad++; console.log(ok ? 'ok  ' : 'FAIL', what, more) };

async function browser() {
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'cg-'));
  const p = spawn(process.env.CHROME || 'google-chrome', ['--headless=new', '--remote-debugging-port=0', `--user-data-dir=${dir}`, '--no-first-run', '--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', 'about:blank'], { stdio: 'ignore' });
  const f = path.join(dir, 'DevToolsActivePort'); let port; for (let i = 0; i < 300 && !port; i++) { await wait(200); if (fs.existsSync(f)) port = fs.readFileSync(f, 'utf8').split('\n')[0] } // a first start can be slow
  return { port, close: () => p.kill() };
}
async function page(b, w, h, phone) {
  const t = await (await fetch(`http://127.0.0.1:${b.port}/json/new?about:blank`, { method: 'PUT' })).json();
  const ws = new WebSocket(t.webSocketDebuggerUrl), open = new Map(), errors = []; let id = 0;
  await new Promise(r => { ws.onopen = r });
  ws.onmessage = m => { const d = JSON.parse(m.data); if (d.id) { open.get(d.id)(d); open.delete(d.id) } else if (d.method === 'Runtime.exceptionThrown') errors.push(d.params.exceptionDetails.exception?.description || d.params.exceptionDetails.text) };
  const cmd = (method, params = {}) => new Promise((yes, no) => { const n = ++id; open.set(n, d => d.error ? no(new Error(method + ': ' + d.error.message)) : yes(d.result)); ws.send(JSON.stringify({ id: n, method, params })) });
  await cmd('Page.enable'); await cmd('Runtime.enable');
  await cmd('Emulation.setDeviceMetricsOverride', { width: w, height: h, deviceScaleFactor: phone ? 2 : 1, mobile: phone });
  if (phone) await cmd('Emulation.setTouchEmulationEnabled', { enabled: true });
  const ev = async x => { const r = await cmd('Runtime.evaluate', { expression: x, awaitPromise: true, returnByValue: true }); if (r.exceptionDetails) throw new Error(x.slice(0, 80) + ': ' + (r.exceptionDetails.exception?.description || r.exceptionDetails.text)); return r.result.value };
  const until = async (x, what, s = 60) => { for (const end = Date.now() + s * 1000; Date.now() < end; await wait(200)) if (await ev(x).catch(() => false)) return true; check(false, what, `not within ${s} s`); return false };
  return { errors, ev, until, cmd,
    go: async u => { await cmd('Page.navigate', { url: BASE + u }) },
    // A real press, so that anything lying on top of the target is caught.
    press: async sel => { const at = scroll => ev(`(()=>{const e=document.querySelector(${JSON.stringify(sel)});if(${scroll})e.scrollIntoView({block:'nearest',inline:'nearest'});const r=e.getBoundingClientRect();return [r.x+r.width/2,r.y+r.height/2]})()`);
      let [x, y] = await at(true); for (let i = 0; i < 40; i++) { await wait(250); const [u, v] = await at(false), same = u === x && v === y && u > 0 && u < w; [x, y] = [u, v]; if (same) break; if (u <= 0 || u >= w) await at(true) } // the belt may still be settling
      if (phone) { await cmd('Input.dispatchTouchEvent', { type: 'touchStart', touchPoints: [{ x, y }] }); await cmd('Input.dispatchTouchEvent', { type: 'touchEnd', touchPoints: [] }) }
      else for (const type of ['mousePressed', 'mouseReleased']) await cmd('Input.dispatchMouseEvent', { type, x, y, button: 'left', clickCount: 1 }) },
    shot: async n => { const r = await cmd('Page.captureScreenshot', { format: 'png' }); fs.writeFileSync(path.join(OUT, n + '.png'), Buffer.from(r.data, 'base64')) } };
}
// What a visitor sees at the foot of the page, and whether two parts lie on top of each other.
const FOOT = `(()=>{const R=['#walks','#when','#sw','#play','#srch'].map(s=>[s,document.querySelector(s).getBoundingClientRect()]).filter(([,r])=>r.width);const hits=[];
 for(let i=0;i<R.length;i++)for(let j=i+1;j<R.length;j++){const a=R[i][1],b=R[j][1];if(a.left<b.right-1&&a.right>b.left+1&&a.top<b.bottom-1&&a.bottom>b.top+1)hits.push(R[i][0]+' over '+R[j][0])}
 const top=Math.min(...R.map(([,r])=>r.top)),side=R.filter(([,r])=>r.right>innerWidth+1||r.left<-1).map(([s])=>s);return {share:1-top/innerHeight,hits,side,wide:document.documentElement.scrollWidth>innerWidth}})()`;

(async () => {
  fs.mkdirSync(OUT, { recursive: true });
  const places = (await (await fetch(BASE + '/places/list.json')).json()).places, b = await browser();
  const visit = async ([name, w, h, phone, most]) => {
    const p = await page(b, w, h, phone), say = (ok, what, more) => check(ok, name + ': ' + what, more);
    await p.go('/about.html'); await wait(500); await p.ev(`localStorage.cg_seen=1,localStorage.cg_hint=1`);
    await p.go('/?year=-518'); if (!await p.until('window.__shown!==undefined&&!document.getElementById("walks").hidden&&document.querySelectorAll(".mk.walk").length>0', name + ': the globe starts')) return;
    await wait(5000); await p.shot(name);
    const f = await p.ev(FOOT);
    say(f.share <= most, 'the foot stays small', Math.round(f.share * 100) + '% of the screen'); say(!f.hits.length, 'nothing lies on top of anything', f.hits.join()); say(!f.side.length && !f.wide, 'nothing sticks out at the side', f.side.join());
    say(await p.ev('document.getElementById("shown").textContent+"|"+document.getElementById("near").textContent') === '518 BC|Borders from the 500 BC map', 'the year, and which map it is');
    say(await p.ev('document.querySelectorAll("#walks a:not([aria-hidden])").length') === places.length, 'every published place is offered', places.map(x => x.slug).join());
    say(await p.ev('[...document.querySelectorAll(".mk.walk")].filter(e=>e.style.visibility!=="hidden"&&e.style.opacity!=="0"&&e.querySelector(".dot").getBoundingClientRect().width).length') >= 1, 'a 3D place shows on the globe');
    await p.press('#play'); await wait(300); say(await p.ev('document.getElementById("play").title') === 'Pause', 'play starts'); await p.press('#play'); await wait(300); say(await p.ev('document.getElementById("play").title') === 'Play through time', 'play stops');
    if (phone) { await p.press('#srch'); await wait(300) }
    await p.ev('window.__search("476")'); await p.until('document.querySelector("#sres li")', name + ': search finds a year', 20); await p.press('#sres li'); say(await p.until('document.getElementById("shown").textContent==="476 AD"', name + ': search goes to a year', 30), 'search goes to a year');
    for (const x of places) {
      await p.go('/?year=1914'); await p.until(`!document.getElementById("walks").hidden`, name + ': the places show');
      await p.press(`#walks a:not([aria-hidden])[href*="/place/${x.slug}/"]`);
      say(await p.until(`location.pathname==="/place/${x.slug}/3d/"&&document.querySelector("#back")`, `${name}: ${x.slug} opens`, 30), `one tap opens ${x.site}`, await p.ev('location.search'));
    }
    say(!p.errors.length, 'no script errors on the way', p.errors.join(' | ').slice(0, 400));
  };
  // The belt with eight places, three of them without a picture and one with a long name: what the page will look like as places are added.
  const many = [...places.slice(0, 5), ...['Çatalhöyük', 'Church of Saint Simeon Stylites', 'Ur'].map((site, i) => ({ ...places[i], site, picture: null }))];
  const belt = async ([name, w, h, phone, n]) => {
    const p = await page(b, w, h, phone), say = (ok, what, more) => check(ok, name + ' belt: ' + what, more);
    await p.cmd('Page.addScriptToEvaluateOnNewDocument', { source: `const F=fetch;window.fetch=(u,o)=>String(u).endsWith('/places/list.json')?Promise.resolve(new Response(${JSON.stringify(JSON.stringify({ places: many }))})):F(u,o);
      // The tiles that are seen whole, from the left; null while the belt lies between two tiles.
      window.__seen=()=>{const b=document.querySelector('.belt').getBoundingClientRect(),v=[...document.querySelectorAll('.belt a')].map(a=>[a.querySelector('b').textContent,a.getBoundingClientRect()]).filter(([,r])=>r.right>b.left+2&&r.left<b.right-2);return v.some(([,r])=>r.left<b.left-2||r.right>b.right+2)?null:v.map(x=>x[0])};
      window.__moves=()=>getComputedStyle(document.querySelector('.belt>div')).transform!=='none'` });
    const open = async () => { await p.go('/?year=1914'); return p.until('document.querySelectorAll(".belt a").length>8&&window.__shown!==undefined', name + ' belt: it opens') };
    const names = many.map(x => x.site), run = i => Array.from({ length: n }, (_, k) => names[(i + k) % 8]).join('|'), seen = async () => ((await p.ev('window.__seen()')) || []).join('|'), rest = async () => { await p.until('!window.__moves()&&window.__seen()', name + ' belt: it comes to rest', 20) };
    await p.go('/about.html'); await wait(500); await p.ev('localStorage.cg_seen=1,localStorage.cg_hint=1');
    if (!await open()) return; await rest(); say(await seen() === run(0), `it starts with the first ${n}`, await seen()); await p.shot('belt-' + name);
    const f = await p.ev(FOOT); say(!f.hits.length && !f.side.length && !f.wide, 'nothing overlaps or sticks out', [...f.hits, ...f.side].join());
    const tight = await p.ev(`[...new Set([...document.querySelectorAll('.belt span')].filter(e=>e.scrollWidth>e.clientWidth+1||e.getBoundingClientRect().top<e.parentElement.getBoundingClientRect().top-1).map(e=>e.textContent))].join()`); say(!tight, 'every name fits its tile', tight);
    await rest(); const from = names.indexOf((await p.ev('window.__seen()'))?.[0]); await p.until(`window.__seen()&&window.__seen()[0]!==${JSON.stringify(names[from])}`, name + ' belt: it turns by itself', 25); // it may have turned while the picture was taken
    say(from >= 0 && await seen() === run(from + 1), 'it turns by itself, one place at a time', names[from] + ' > ' + await seen());
    // Tap a tile while the belt glides: the tile under the finger has to be the one that opens.
    await p.ev(`(()=>{const at=e=>e.target.closest('a')?.getAttribute('href')+e.target.closest('a')?.textContent;addEventListener(${JSON.stringify(phone ? 'touchstart' : 'mousedown')},e=>{window.__down=[at(e),window.__moves()]},true);document.addEventListener('click',e=>{window.__up=at(e);e.preventDefault();e.stopPropagation()},true)})()`);
    const mid = await p.ev(`(()=>{const r=document.querySelector('.belt').getBoundingClientRect();return [r.x+r.width*.6,r.y+r.height/2]})()`);
    await p.until('window.__moves()', name + ' belt: it turns again', 25); await wait(250);
    if (phone) { await p.cmd('Input.dispatchTouchEvent', { type: 'touchStart', touchPoints: [{ x: mid[0], y: mid[1] }] }); await wait(80); await p.cmd('Input.dispatchTouchEvent', { type: 'touchEnd', touchPoints: [] }) }
    else { await p.cmd('Input.dispatchMouseEvent', { type: 'mouseMoved', x: mid[0], y: mid[1] }); for (const type of ['mousePressed', 'mouseReleased']) await p.cmd('Input.dispatchMouseEvent', { type, x: mid[0], y: mid[1], button: 'left', clickCount: 1 }) }
    await p.until('window.__up', name + ' belt: a tap lands', 10); const tap = await p.ev('[window.__down,window.__up]'); say(tap[0]?.[0] === tap[1] && !/^undefined/.test(tap[1]), 'a tap while it glides opens the place under the finger', JSON.stringify(tap));
    // The arrows reach everything and go round, both ways.
    await open(); await rest(); const met = new Set();
    for (let i = 0; i < Math.ceil(8 / n) + 1; i++) { await p.press('.turn button:last-child'); await wait(200); await rest(); (await p.ev('window.__seen()') || []).forEach(x => met.add(x)) }
    say(met.size === 8, 'the arrow shows every place in turn', [...met].join()); const now = await seen(); await p.press('.turn button:first-child'); await wait(200); await rest(); await p.press('.turn button:last-child'); await wait(200); await rest(); say(await seen() === now, 'and back again', await seen());
    if (!phone) await p.cmd('Input.dispatchMouseEvent', { type: 'mouseMoved', x: w / 2, y: 200 });
    await wait(6500); say(await seen() === now, 'an arrow stops it from turning by itself', await seen());
    if (phone) { // a swipe
      await open(); await rest(); const finger = (type, x) => p.cmd('Input.dispatchTouchEvent', { type, touchPoints: x === undefined ? [] : [{ x, y: mid[1] }] });
      await finger('touchStart', mid[0]); for (let d = 10; d <= 160; d += 15) { await finger('touchMove', mid[0] - d); await wait(20) } await finger('touchEnd'); await wait(900); await rest(); const to = await seen(); say(to && to !== run(0), 'a swipe moves it, and it lines up again', to); await wait(6500); say(await seen() === to, 'a swipe stops it from turning by itself', await seen());
    } else { // the keyboard
      const key = async (k, c) => { for (const type of ['keyDown', 'keyUp']) await p.cmd('Input.dispatchKeyEvent', { type, key: k, code: k, windowsVirtualKeyCode: c, ...(k === 'Enter' && type === 'keyDown' ? { text: '\r' } : {}) }) };
      const held = `(()=>{const a=document.activeElement,b=document.querySelector('.belt').getBoundingClientRect(),r=a.getBoundingClientRect();return a.closest('.belt')&&r.left>=b.left-2&&r.right<=b.right+2?a.querySelector('b').textContent:'?'})()`;
      await open(); await rest(); await p.press('.turn button:last-child'); await wait(200); await rest(); await p.ev('document.querySelector(".turn button:last-child").focus()'); await key('Tab', 9); await wait(1500); const first = await p.ev(held); say(first === names[0], 'Tab brings the first place into view after the belt has turned', first);
      await open(); await rest(); await p.ev('document.querySelector(".turn button:last-child").focus()'); const by = [];
      for (let i = 0; i < 8; i++) { await key('Tab', 9); await wait(700); by.push(await p.ev(held)) }
      say(by.join('|') === names.join('|'), 'Tab goes through every place once, and each comes into view', by.join()); await key('Enter', 13); say(await p.until('/^\\/place\\//.test(location.pathname)', name + ' belt: Enter opens', 30), 'Enter opens the place');
    }
    await p.cmd('Emulation.setEmulatedMedia', { features: [{ name: 'prefers-reduced-motion', value: 'reduce' }] }); await open(); await rest(); await wait(7000); say(await seen() === run(0), 'it stands still for people who asked for less motion', await seen());
    await p.press('.turn button:last-child'); await wait(400); say(await seen() === run(Math.min(n, 8 - n)), 'and its arrows still work', await seen());
    say(!p.errors.length, 'no script errors', p.errors.join(' | ').slice(0, 400));
  };
  // The phone sizes are what Safari leaves of an iPhone screen, upright and on its side.
  if (ONLY !== 'belt') for (const v of [['phone', 393, 711, true, .33], ['phone-side', 844, 340, true, .42], ['computer', 1440, 900, false, .26]]) await visit(v).catch(e => check(false, v[0], e.message));
  if (ONLY !== 'places') for (const v of [['phone', 393, 711, true, 3], ['phone-side', 844, 340, true, 4], ['computer', 1440, 900, false, 4], ['wide', 1920, 1000, false, 6]]) await belt(v).catch(e => check(false, v[0] + ' belt', e.message));
  b.close(); console.log(bad ? bad + ' wrong' : 'all right'); process.exit(bad ? 1 : 0);
})();
