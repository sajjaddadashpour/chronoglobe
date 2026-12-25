// Film a story as a video, frame by frame, from its drawing code.
//   node tools/stories/film.cjs lucy 1920 1080 24 lucy.mp4 sound.wav
//   node tools/stories/film.cjs lucy 1920 1080 24 lucy.mp4 sound.wav --page public/stories/lucy/film-wide.mp4
//   node tools/stories/film.cjs lucy 1080 1920 24 lucy-phone.mp4 sound.wav --page public/stories/lucy/film-tall.mp4
// --page also makes the film for the page, without captions, because the page writes those itself. It prints at
// which times captions must be light (kept in words.json as "light").
// FROM=92 TO=95 in the environment films only that part, silent and in high quality, to check it or to mend a film.
// Needs Playwright with Chromium, and ffmpeg. Several can run at once.
const { chromium } = require('playwright'), { spawn } = require('child_process'), http = require('http'), fs = require('fs'), path = require('path');
const [, , id, w, h, fps, out, track, , pageFilm] = process.argv, ROOT = path.join(__dirname, '../../public'), TYPE = { '.mjs': 'text/javascript', '.js': 'text/javascript', '.json': 'application/json', '.woff2': 'font/woff2' };
const FROM = +(process.env.FROM || 0), TO = +(process.env.TO || 0);
const SHOTS = +(process.env.SHOTS || .75); // film shots are drawn at this part of the full size, and their grain hides it
const page = `<!doctype html><canvas id=c></canvas><script type=module>import{Stage}from'/stories/stage.mjs';import story from'/stories/${id}/story.mjs';window.stage=await new Stage(c,story).load();stage.captions=false;stage.shots=${SHOTS};window.ready=true</script>`;
(async () => {
  const server = http.createServer((q, r) => { const p = decodeURIComponent(q.url.split('?')[0]); if (p === '/film') { r.writeHead(200, { 'content-type': 'text/html' }); return r.end(page); } fs.readFile(path.join(ROOT, path.normalize(p)), (e, b) => { r.writeHead(e ? 404 : 200, { 'content-type': TYPE[path.extname(p)] || 'application/octet-stream' }); r.end(b); }); }).listen(0);
  const browser = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] }), tab = await browser.newPage(); tab.on('pageerror', e => { console.error(e); process.exit(1); });
  await tab.goto(`http://localhost:${server.address().port}/film`); await tab.waitForFunction('window.ready', null, { timeout: 60000 }); const n = Math.round(await tab.evaluate('stage.duration') * fps);
  const film = (file, crf) => { const ff = spawn('ffmpeg', ['-v', 'error', '-y', '-f', 'image2pipe', '-c:v', 'mjpeg', '-r', fps, '-i', '-', ...(TO ? [] : ['-i', track]), '-vf', 'scale=in_range=pc:out_range=tv:in_color_matrix=bt601:out_color_matrix=bt709,format=yuv420p', '-c:v', 'libx264', '-preset', 'medium', '-crf', TO ? '14' : crf, '-g', '48', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv', '-c:a', 'aac', '-b:a', '160k', '-movflags', '+faststart', '-shortest', file], { stdio: ['pipe', 'inherit', 'inherit'] }); return { add: b => ff.stdin.write(Buffer.from(b, 'base64')) || new Promise(k => ff.stdin.once('drain', k)), end: () => new Promise(k => { ff.on('close', k); ff.stdin.end(); }) }; };
  const said = out !== '-' && film(out, '24'), plain = pageFilm && film(pageFilm, '27'), lit = [];
  for (let i = Math.round(FROM * fps); i < (TO ? Math.round(TO * fps) : n); i++) {
    const [a, b, on] = await tab.evaluate(async ([t, w, h, a, b]) => { const take = () => document.getElementById('c').toDataURL('image/jpeg', .94).slice(23); stage.wanted = []; stage.frame(t, w, h); for (let k = 0; k < 3 && stage.wanted.length; k++) { await Promise.all(stage.wanted); stage.wanted = []; stage.frame(t, w, h); } const p = a && take(); if (b) stage.caption(t); return [p, b && take(), stage.P.lit > .5]; }, [i / fps, +w, +h, !!plain, !!said]);
    if (on !== !!(lit.length % 2)) lit.push(+(i / fps).toFixed(2)); if (plain) await plain.add(a); if (said) await said.add(b); if (i % 240 === 0) console.log(id, i, '/', n);
  }
  await Promise.all([plain, said].map(f => f && f.end())); if (plain) console.log('light', JSON.stringify(lit)); await browser.close(); server.close();
})();
