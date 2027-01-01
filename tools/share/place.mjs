// Draws a 3D place at the size that X and others use for a shared link: 1200 by 630, the place alone, no buttons or text.
//     PORT=8080 python3 server.py &
//     node tools/share/place.mjs carthage -150 "__fly(0.3, 20)" carthage.png
// The third word is the view: __fly(t, 20) is a moment of the opening flight (0 above, 1 landed), __go(i, 20) a stop of the guided path.
// Draw one view a time: a second one in the same page would still carry a trace of the first.
// Then save it as public/img/share/place-<slug>.jpg, under 400 KB. Needs playwright (package.json); CHROME=path picks the browser.
// Without a graphics card one view takes a minute or more. See docs/share-pictures.md.
import fs from 'node:fs';
import { chromium } from 'playwright';

const [slug, year, view, out, base = 'http://localhost:8080'] = process.argv.slice(2);
const browser = await chromium.launch({ executablePath: process.env.CHROME, args: ['--no-sandbox', '--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
const page = await browser.newPage({ viewport: { width: 1200, height: 630 } });
page.on('pageerror', e => console.error(e.message));
await page.addInitScript('window.__hold = true');           // draw only when asked
await page.goto(`${base}/place/${slug}/3d/?year=${year}`, { waitUntil: 'commit' });
await page.waitForFunction('document.getElementById("load")?.hidden', null, { timeout: 180000, polling: 1000 });
await page.waitForTimeout(6000);                            // people and pictures that come after the opening
const png = await page.evaluate(`(() => { ${view}; return document.getElementById('view').toDataURL('image/png') })()`);   // read in the same breath as it is drawn
fs.writeFileSync(out, Buffer.from(png.split(',')[1], 'base64'));
await browser.close();
