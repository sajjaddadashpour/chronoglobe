// Opens the main page in a real browser, at phone and computer size, and fails when it gets crowded or a 3D place can't be reached.
//     PORT=8080 python3 server.py &  node tools/qa/main_page.cjs http://localhost:8080 shots
// Needs Node 22 and Chrome (CHROME=path), no packages. Pictures land in the folder given. See docs/main-page.md.
const fs = require('fs'), os = require('os'), path = require('path'), { spawn } = require('child_process');
const [BASE = 'http://localhost:8080', OUT = 'shots'] = process.argv.slice(2);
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
    press: async sel => { const [x, y] = await ev(`(()=>{const e=document.querySelector(${JSON.stringify(sel)});e.scrollIntoView({block:'nearest',inline:'nearest'});const r=e.getBoundingClientRect();return [r.x+r.width/2,r.y+r.height/2]})()`);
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
    say(await p.ev('document.querySelectorAll("#walks a").length') === places.length, 'every published place is offered', places.map(x => x.slug).join());
    say(await p.ev('[...document.querySelectorAll(".mk.walk")].filter(e=>e.style.visibility!=="hidden"&&e.style.opacity!=="0"&&e.querySelector(".dot").getBoundingClientRect().width).length') >= 1, 'a 3D place shows on the globe');
    await p.press('#play'); await wait(300); say(await p.ev('document.getElementById("play").title') === 'Pause', 'play starts'); await p.press('#play'); await wait(300); say(await p.ev('document.getElementById("play").title') === 'Play through time', 'play stops');
    if (phone) { await p.press('#srch'); await wait(300) }
    await p.ev('window.__search("476")'); await p.until('document.querySelector("#sres li")', name + ': search finds a year', 20); await p.press('#sres li'); say(await p.until('document.getElementById("shown").textContent==="476 AD"', name + ': search goes to a year', 30), 'search goes to a year');
    for (const x of places) {
      await p.go('/?year=1914'); await p.until(`!document.getElementById("walks").hidden`, name + ': the places show');
      await p.press(`#walks a[href*="/place/${x.slug}/"]`);
      say(await p.until(`location.pathname==="/place/${x.slug}/3d/"&&document.querySelector("#back")`, `${name}: ${x.slug} opens`, 30), `one tap opens ${x.site}`, await p.ev('location.search'));
    }
    say(!p.errors.length, 'no script errors on the way', p.errors.join(' | ').slice(0, 400));
  };
  // The phone sizes are what Safari leaves of an iPhone screen, upright and on its side.
  for (const v of [['phone', 393, 711, true, .33], ['phone-side', 844, 340, true, .42], ['computer', 1440, 900, false, .26]]) await visit(v).catch(e => check(false, v[0], e.message));
  b.close(); console.log(bad ? bad + ' wrong' : 'all right'); process.exit(bad ? 1 : 0);
})();
