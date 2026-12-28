// The small map that shows where Petra is: node tools/places/petra/map.mjs <folder of the npm package world-atlas>
// Coasts: Natural Earth (public domain), as packed in world-atlas 2 (ISC). The towns stand at their places; the lines between them are drawn, not surveyed.
// Writes public/places/petra/map.webp. Needs Playwright and ffmpeg.
import { execFileSync } from 'node:child_process';
import { createRequire } from 'node:module';
import { mkdtempSync, readFileSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { fileURLToPath } from 'node:url';
const { chromium } = createRequire(import.meta.url)('playwright');
const T = JSON.parse(readFileSync(join(process.argv[2], 'land-50m.json'))), W = 1080, H = 1180, box = [27.4, 12.2, 51.6], k = W / (box[2] - box[0]);
const lat = v => Math.log(Math.tan(Math.PI / 4 + v * Math.PI / 360)) * 180 / Math.PI, X = x => (x - box[0]) * k, Y = y => H - (lat(y) - lat(box[1])) * k, at = ([x, y]) => `${X(x).toFixed(1)},${Y(y).toFixed(1)}`;
const arcs = T.arcs.map(a => { let x = 0, y = 0; return a.map(([p, q]) => { x += p; y += q; return [x * T.transform.scale[0] + T.transform.translate[0], y * T.transform.scale[1] + T.transform.translate[1]]; }); });
const ring = r => r.flatMap(i => i < 0 ? [...arcs[~i]].reverse() : arcs[i]), polys = T.objects.land.geometries.flatMap(g => g.type === 'Polygon' ? [g.arcs] : g.arcs).flat().map(ring).filter(r => r.some(([x, y]) => x > 20 && x < 60 && y > 5 && y < 45));
const land = polys.map(r => 'M' + r.map(at).join('L') + 'Z').join(''), near = 'M' + [[47.02, 15.37], [45.8, 15.02], [45.33, 15.43], [44.15, 17.5], [42.6, 20], [40.8, 22.6], [39.61, 24.47], [37.95, 26.75], [36.6, 28.5], [35.44, 30.33], [34.45, 31.5]].map(at).join('L');
const towns = [['Shabwa', 47.02, 15.37, 14, 40], ['Marib', 45.33, 15.43, -14, -18, 'end'], ['Yathrib (Medina)', 39.61, 24.47, 24, 12], ['Hegra', 37.95, 26.75, 24, 12], ['Gaza', 34.45, 31.5, -20, -2, 'end'], ['Alexandria', 29.9, 31.2, 0, 46, 'middle'], ['Jerusalem', 35.23, 31.78, 20, -4], ['Damascus', 36.3, 33.5, 22, 10]];
const sea = (t, x, y, r = 0, s = 34) => `<text class="sea" font-size="${s}" text-anchor="middle" transform="translate(${at([x, y])}) rotate(${r})">${t}</text>`, area = (t, x, y, s = 40) => `<text class="area" font-size="${s}" text-anchor="middle" x="${X(x)}" y="${Y(y)}">${t}</text>`;
const html = `<body style="margin:0"><svg xmlns="http://www.w3.org/2000/svg" width="${W}" height="${H}"><style>text{font-family:"EB Garamond","Liberation Serif",Georgia,serif;fill:#2b2118}.sea{font-style:italic;fill:#4d6470}.area{letter-spacing:7px;fill:#8a7458}.town{font-size:37px;paint-order:stroke;stroke:#f0e5cf;stroke-width:8px;stroke-linejoin:round}</style>
<rect width="100%" height="100%" fill="#cdd6d2"/><path d="${land}" fill="none" stroke="#a9b8b6" stroke-width="13" stroke-linejoin="round" opacity=".6"/><path d="${land}" fill="#f0e5cf" stroke="#6d5a44" stroke-width="2" fill-rule="evenodd"/>
<path d="M${[[35.55, 31.77], [35.6, 31.4], [35.5, 31.05], [35.4, 31.1], [35.42, 31.5]].map(at).join('L')}Z" fill="#cdd6d2" stroke="#6d5a44" stroke-width="2"/>
<path d="M${[[31.1, 30.05], [31.2, 29], [30.75, 28], [31.6, 26.9], [32.7, 26.1], [32.6, 25.4], [32.9, 24.1], [32.4, 22.6], [31.2, 21.6], [30.4, 19.6], [31, 18.2], [33.3, 19.4], [33.9, 17.7], [32.55, 15.6], [32.3, 13], [32.5, 11]].map(at).join('L')}M${at([31.1, 30.05])}L${at([30.4, 31.4])}M${at([31.1, 30.05])}L${at([31.8, 31.4])}" fill="none" stroke="#9fb0b0" stroke-width="5" stroke-linejoin="round"/>
<path d="${near}" fill="none" stroke="#a5402a" stroke-width="7" stroke-dasharray="17 11" stroke-linejoin="round"/>
<path d="M${at([35.44, 30.33])}L${at([36.7, 31.6])}L${at([36.3, 33.5])}M${at([34.3, 31.6])}Q${at([31.8, 33.8])} ${at([28.6, 34.7])}" fill="none" stroke="#a5402a" stroke-width="5" stroke-dasharray="5 11" stroke-linecap="round"/>
${sea('Mediterranean Sea', 30.7, 32.5, 0, 34)}${sea('Red Sea', 38.0, 21.0, 60, 40)}${sea('Persian Gulf', 49.75, 28.35, 50, 27)}${area('EGYPT', 29.6, 25.2)}${area('ARABIA', 44.6, 22.4, 52)}${area('SYRIA', 38.9, 34.9, 36)}
<text class="town" style="font-style:italic;fill:#a5402a" font-size="34" x="${X(28.0)}" y="${Y(35.25)}">to Rome</text><text class="town" style="font-style:italic;fill:#a5402a" text-anchor="middle" x="${X(48.3)}" y="${Y(17.0)}">Land of incense</text>
${towns.map(([t, x, y, a, b, e = 'start']) => `<circle cx="${X(x)}" cy="${Y(y)}" r="8" fill="#2b2118"/><text class="town" x="${X(x) + a}" y="${Y(y) + b}" text-anchor="${e}">${t}</text>`).join('')}
<circle cx="${X(35.44)}" cy="${Y(30.33)}" r="17" fill="#a5402a" stroke="#fffaf0" stroke-width="5"/><text class="town" style="font-size:66px;font-weight:600" x="${X(35.44) + 32}" y="${Y(30.33) + 24}">Petra</text><text class="town" style="font-size:32px" x="${X(35.44) + 34}" y="${Y(30.33) + 62}">in Jordan today</text>
<g transform="translate(${40} ${H - 34})"><path d="M0 0H${(500 / 111.32 / Math.cos(12.5 * Math.PI / 180) * k).toFixed(0)}" stroke="#2b2118" stroke-width="4"/><text font-size="30" x="0" y="-12">500 km</text></g></svg></body>`;
const tmp = mkdtempSync(join(tmpdir(), 'map-')), b = await chromium.launch(), p = await b.newPage({ viewport: { width: W, height: H } });
await p.setContent(html); writeFileSync(join(tmp, 'map.png'), await p.screenshot()); await b.close();
execFileSync('ffmpeg', ['-y', '-v', 'error', '-i', join(tmp, 'map.png'), '-quality', '82', fileURLToPath(new URL('../../../public/places/petra/map.webp', import.meta.url))]);
