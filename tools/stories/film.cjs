// Film a story as a video, frame by frame, from the same code the page runs.
//   node tools/stories/film.cjs lucy 1920 1080 24 lucy.mp4 [soundtrack.wav]
// Needs Playwright with Chromium, and ffmpeg. Several can run at once.
const { chromium } = require('playwright'), { spawn } = require('child_process'), http = require('http'), fs = require('fs'), path = require('path');
const [, , id, w, h, fps, out, track] = process.argv, ROOT = path.join(__dirname, '../../public'), TYPE = { '.mjs': 'text/javascript', '.js': 'text/javascript', '.json': 'application/json', '.woff2': 'font/woff2' };
const page = `<!doctype html><canvas id=c></canvas><script type=module>import{Stage}from'/stories/stage.mjs';import story from'/stories/${id}/story.mjs';window.stage=await new Stage(c,story).load();window.ready=true</script>`;
(async () => {
  const server = http.createServer((q, r) => { const p = decodeURIComponent(q.url.split('?')[0]); if (p === '/film') { r.writeHead(200, { 'content-type': 'text/html' }); return r.end(page); } fs.readFile(path.join(ROOT, path.normalize(p)), (e, b) => { r.writeHead(e ? 404 : 200, { 'content-type': TYPE[path.extname(p)] || 'application/octet-stream' }); r.end(b); }); }).listen(0);
  const browser = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] }), tab = await browser.newPage(); tab.on('pageerror', e => { console.error(e); process.exit(1); });
  await tab.goto(`http://localhost:${server.address().port}/film`); await tab.waitForFunction('window.ready', null, { timeout: 60000 }); const n = Math.round(await tab.evaluate('stage.duration') * fps);
  const ff = spawn('ffmpeg', ['-v', 'error', '-y', '-f', 'image2pipe', '-c:v', 'mjpeg', '-r', fps, '-i', '-', '-i', track || path.join(ROOT, `stories/${id}/sound.mp3`), '-vf', 'scale=in_range=pc:out_range=tv:in_color_matrix=bt601:out_color_matrix=bt709,format=yuv420p', '-c:v', 'libx264', '-preset', 'medium', '-crf', '19', '-tune', 'animation', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv', '-c:a', 'aac', '-b:a', '160k', '-movflags', '+faststart', '-shortest', out], { stdio: ['pipe', 'inherit', 'inherit'] });
  for (let i = 0; i < n; i++) { const b = await tab.evaluate(([t, w, h]) => { stage.frame(t, w, h); return document.getElementById('c').toDataURL('image/jpeg', .94).slice(23); }, [i / fps, +w, +h]); if (!ff.stdin.write(Buffer.from(b, 'base64'))) await new Promise(k => ff.stdin.once('drain', k)); if (i % 240 === 0) console.log(id, i, '/', n); }
  ff.stdin.end(); await new Promise(k => ff.on('close', k)); await browser.close(); server.close();
})();
