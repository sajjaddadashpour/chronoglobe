// The church's own screen of icons, built from one photograph of it (photos.py, public/places/khortytsia/CREDITS.md). Every board, column, cornice
// and crest is a shape of its own, set out by the points of the photograph, and carries the piece of the photograph that belongs there.
import { readFileSync } from 'node:fs';
import { Geo } from '../lib.mjs';
import { FLOOR, K } from './church.mjs';
import { beam, block, clamp, mix } from './shapes.mjs';

const { photo, panels } = JSON.parse(readFileSync(new URL('../../../public/places/khortytsia/reliefs.json', import.meta.url)));
const M = .0026, CX = 1800, GROUND = 2330; // metres for one point, the middle of the screen, the floor before it
// the camera stood a little to the left and looked up: lines that are level in the church climb to the right in the photograph
const level = (x, y) => y + .062 * (clamp(x, 1600, 2000) - 1600) * mix(1, .15, clamp((y - 100) / 1200)) + Math.max(0, x - 2415) * mix(.068, .028, clamp((y - 675) / 615));

export function screen(S) {
  const el = 'iconostasis', X0 = 3.91 * K, z = FLOOR + .22;
  { const s = S.mesh('interior', 'plank'); block(s, [X0 + .5, 0, FLOOR + .11], [2.2, 0, 0], [0, 2.75 * K, 0], [0, 0, .11]); S.floor(X0 - 1.7, X0 + 4.7, -3.0 * K, 3.0 * K, z); S.mesh(el, 'carpet').quad([X0 - 1.6, -2.9, z + .012], [X0 + .2, -2.9, z + .012], [X0 + .2, 2.9, z + .012], [X0 - 1.6, 2.9, z + .012]); }

  let part = 'upper', shift = 0, flat = true; // which cut of the photograph, how far it is moved aside (m), straightened or not
  const uv = (x, y) => { const [x0, y0, x1, y1] = photo[part], [a, b, c, d] = panels[part].uv; return [mix(a, c, clamp((x - x0) / (x1 - x0), .001, .999)), mix(b, d, clamp((y - y0) / (y1 - y0), .001, .999))]; };
  const put = (x, y, d) => [X0 - d, -(x - CX) * M + shift, z + (GROUND - (flat ? level(x, y) : y)) * M];
  const skin = (mat, nu, nv, at) => { const g = new Geo(), T = []; for (let j = 0; j <= nv; j++) for (let i = 0; i <= nu; i++) { const [x, y, , tx = x, ty = y] = at(i / nu, j / nv); T.push(...uv(tx, ty)); } g.sheet(nu, nv, (u, v) => put(...at(u, v))); g.t = T; S.mesh(el, mat).add(g); }; // u to the right as seen, v upwards
  // a board with four corners (left top, right top, right bottom, left bottom), its face d before the back wall and th thick
  const plate = (P, d, th = .03, mat = 'icon', e = 3) => { const [A, B, C, D] = P, f = (p, q, t) => p + (q - p) * t, face = (u, v) => [f(f(D[0], C[0], u), f(A[0], B[0], u), v), f(f(D[1], C[1], u), f(A[1], B[1], u), v)]; skin(mat, 1, 1, (u, v) => [...face(u, v), d]);
    const sides = [[A, B, 0, e], [C, D, 0, -e], [B, C, -e, 0], [D, A, e, 0]]; for (const [p, q, ox, oy] of sides) skin(mat, 1, 1, (u, v) => { const x = f(p[0], q[0], u), y = f(p[1], q[1], u); return [x, y, v ? d - th : d, x + ox * (1 + 2 * v), y + oy * (1 + 2 * v)]; }); };
  // a turned and carved column: half round, thicker where the photograph shows a ring
  const column = (x0, y0, x1, y1, w, d = .02, r = .042) => skin('carving', 8, 1, (u, v) => { const a = (u - .5) * Math.PI, x = mix(x1, x0, v), y = mix(y1, y0, v); return [x + Math.sin(a) * w, y, d + Math.cos(a) * r, x + (u * 2 - 1) * w * .96, y]; });
  // a moulding along a line, seen from below: lip, hollow and bead
  const cornice = (x0, y0, x1, y1, h, d = .11, mat = 'icon') => skin(mat, 1, 6, (u, v) => { const D = [.02, .035, .045, .075, .085, 1, 1][Math.round(v * 6)], q = [0, .12, .3, .5, .62, .66, 1][Math.round(v * 6)]; return [mix(x0, x1, u), mix(y0, y1, u) + h * (1 - q), D === 1 ? d : D * d / .11]; });
  const lid = (x0, y0, x1, y1, d = .11) => skin('icon', 1, 1, (u, v) => [mix(x0, x1, u), mix(y0, y1, u), d * (1 - v), mix(x0, x1, u), mix(y0, y1, u) + 3]);
  const shelf = (x0, y0, x1, y1, h, d) => { cornice(x0, y0, x1, y1, h, d); lid(x0, y0, x1, y1, d); };
  const medal = (x, y, r, d) => { skin('icon', 20, 4, (u, v) => { const a = -u * 6.2832, k = 1 - v; return [x + Math.cos(a) * r * k, y + Math.sin(a) * r * k, d + .018 * (1 - k ** 4)]; }); skin('carving', 20, 4, (u, v) => { const a = -u * 6.2832, b = v * Math.PI, R = r + 4 + Math.cos(b) * 5; return [x + Math.cos(a) * R, y + Math.sin(a) * R, d + Math.sin(b) * .02]; }); };
  const crest = (top, x0, y0, x1, y1, medals) => { const T = x => { let i = 0; while (i < top.length - 2 && top[i + 1][0] < x) i++; const [a, b] = [top[i], top[i + 1]]; return mix(a[1], b[1], clamp((x - a[0]) / (b[0] - a[0] || 1))); }, base = x => mix(y0, y1, (x - x0) / (x1 - x0)), n = 60, bow = (x, y) => .035 + .010 * Math.sin(x * .11) * Math.sin(y * .13);
    skin('carving', n, 6, (u, v) => { const x = mix(x0, x1, u), y = mix(base(x), T(x), v); return [x, y, bow(x, y), x, y + 3 * v]; }); skin('carving', n, 1, (u, v) => { const x = mix(x0, x1, u); return [x, T(x), v ? .005 : bow(x, T(x)), x, T(x) + 4]; }); skin('carving', n, 1, (u, v) => { const x = mix(x1, x0, u); return [x, v ? T(x) : base(x), .005, x, (v ? T(x) : base(x)) + (v ? 5 : -3)]; });
    for (const [x, y, r] of medals) medal(x, y, r, .042); };

  // ---- the upper part: twelve apostles in a row that rises to Christ, the feasts below, the Crucifixion on top
  const bay = (xa, ya, xb, yb, xc, yc, xd, yd) => plate([[xa, ya], [xb, yb], [xc, yc], [xd, yd]], .012, .03);
  bay(775, 734, 912, 734, 902, 1148, 762, 1148); bay(912, 734, 1055, 736, 1050, 1148, 902, 1148); bay(1055, 736, 1196, 742, 1194, 1148, 1050, 1148);
  bay(1214, 716, 1348, 664, 1335, 1084, 1201, 1136); bay(1348, 664, 1480, 614, 1466, 1034, 1335, 1084); bay(1480, 614, 1612, 560, 1598, 978, 1466, 1034);
  bay(1992, 536, 2121, 584, 2125, 1028, 1998, 980); bay(2121, 584, 2262, 636, 2265, 1078, 2125, 1028); bay(2262, 636, 2400, 684, 2406, 1126, 2265, 1078);
  bay(2422, 700, 2577, 692, 2584, 1116, 2422, 1122); bay(2577, 692, 2738, 680, 2749, 1110, 2584, 1116); bay(2738, 680, 2896, 668, 2911, 1106, 2749, 1110);
  for (const c of [[775, 734, 762, 1146, 18], [912, 734, 902, 1146, 18], [1055, 735, 1050, 1146, 18], [1220, 712, 1204, 1132, 17], [1348, 662, 1336, 1080, 17], [1480, 612, 1466, 1030, 16], [2121, 582, 2125, 1024, 16], [2262, 632, 2265, 1074, 16], [2400, 680, 2406, 1122, 16], [2577, 692, 2584, 1112, 18], [2738, 678, 2749, 1106, 17], [2896, 667, 2911, 1103, 17]]) column(...c);
  plate([[1632, 545], [1965, 545], [1960, 962], [1626, 962]], .035, .06); plate([[1645, 135], [1978, 125], [1966, 520], [1640, 526]], .035, .06);
  column(1633, 548, 1626, 960, 17, .045, .05); column(1965, 545, 1960, 955, 17, .045, .05); column(1646, 138, 1640, 520, 17, .045, .05); column(1976, 128, 1966, 515, 17, .045, .05);
  shelf(740, 710, 1192, 712, 27, .12); shelf(1196, 704, 1622, 528, 28, .115); shelf(1984, 502, 2424, 654, 30, .115); shelf(2420, 675, 2922, 640, 28, .12); shelf(1600, 520, 1996, 505, 30, .16); shelf(1612, 118, 2004, 95, 32, .16);
  // feasts in their frames, over a dark blue band
  bay(735, 1168, 1194, 1168, 1194, 1316, 745, 1312); bay(1194, 1160, 1606, 996, 1606, 1152, 1194, 1326); bay(1984, 990, 2412, 1140, 2412, 1318, 1984, 1140); bay(2412, 1148, 2915, 1122, 2915, 1284, 2412, 1294); bay(1606, 986, 1984, 982, 1984, 1146, 1606, 1150);
  const frame = (A, B, C, D) => { plate([A, B, C, D], .034, .025); }; frame([786, 1194], [886, 1194], [885, 1302], [787, 1302]); frame([928, 1190], [1030, 1190], [1028, 1300], [928, 1300]); frame([1073, 1187], [1174, 1187], [1172, 1297], [1070, 1297]);
  frame([1230, 1174], [1320, 1139], [1319, 1261], [1224, 1294]); frame([1356, 1126], [1449, 1092], [1447, 1206], [1353, 1242]); frame([1487, 1074], [1583, 1036], [1581, 1155], [1484, 1191]);
  frame([1997, 1030], [2096, 1070], [2100, 1186], [2004, 1148]); frame([2130, 1080], [2232, 1118], [2236, 1236], [2136, 1200]); frame([2270, 1128], [2376, 1165], [2380, 1286], [2278, 1246]); frame([2435, 1172], [2546, 1166], [2547, 1282], [2437, 1288]); frame([2594, 1160], [2706, 1160], [2707, 1278], [2595, 1278]); frame([2753, 1156], [2868, 1153], [2868, 1272], [2754, 1276]); plate([[1654, 1017], [1926, 1017], [1926, 1148], [1656, 1148]], .034, .025);
  for (const [x, a, b, w] of [[762, 1172, 1308, 12], [905, 1172, 1308, 12], [1050, 1172, 1306, 12], [1203, 1164, 1306, 11], [1337, 1108, 1258, 11], [1467, 1052, 1204, 11], [1620, 994, 1144, 15], [1956, 988, 1138, 14], [2116, 1044, 1192, 11], [2256, 1092, 1248, 11], [2399, 1142, 1296, 11], [2575, 1140, 1284, 12], [2736, 1132, 1280, 12], [2894, 1124, 1274, 12]]) column(x, a, x, b, w, .014, .03);
  shelf(730, 1144, 1190, 1144, 26, .10); shelf(1180, 1138, 1606, 968, 26, .10); shelf(1986, 966, 2424, 1120, 26, .10); shelf(2416, 1122, 2925, 1104, 26, .10); shelf(1584, 962, 1996, 952, 28, .13);
  shelf(1194, 1318, 1606, 1148, 16, .05); shelf(1984, 1140, 2414, 1306, 16, .05); shelf(1590, 1146, 1990, 1140, 18, .07);
  // Christ's face on the cloth, and two small angels on red
  plate([[1590, 1160], [1982, 1156], [1974, 1326], [1594, 1326]], .018, .03); plate([[1590, 1166], [1590, 1167], [1594, 1326], [1205, 1326]].map((p, i) => i ? p : [1588, 1164]), .012, .02); plate([[1980, 1156], [1982, 1157], [2412, 1326], [1974, 1326]], .012, .02);
  const TOP = [
    [[795, 675], [797, 655], [802, 640], [815, 625], [835, 628], [842, 605], [850, 595], [870, 592], [880, 578], [905, 575], [925, 555], [945, 550], [948, 530], [965, 528], [985, 520], [1010, 506], [1018, 505], [1030, 515], [1050, 530], [1070, 538], [1075, 555], [1095, 565], [1115, 570], [1130, 580], [1140, 600], [1155, 608], [1160, 630], [1180, 645], [1184, 690]],
    [[1202, 650], [1207, 600], [1225, 583], [1232, 555], [1250, 545], [1275, 535], [1290, 520], [1305, 480], [1320, 470], [1340, 450], [1345, 430], [1355, 428], [1385, 445], [1410, 455], [1430, 458], [1445, 470], [1475, 455], [1495, 445], [1520, 460], [1545, 460], [1550, 480], [1580, 488], [1590, 512]],
    [[2028, 486], [2036, 465], [2057, 455], [2073, 421], [2102, 408], [2122, 418], [2141, 400], [2162, 396], [2190, 405], [2206, 397], [2222, 384], [2248, 377], [2305, 376], [2316, 397], [2339, 408], [2342, 434], [2360, 445], [2363, 471], [2394, 476], [2405, 502], [2426, 526], [2430, 600]],
    [[2439, 620], [2444, 596], [2465, 575], [2478, 531], [2499, 526], [2512, 502], [2535, 486], [2562, 486], [2577, 463], [2601, 452], [2614, 434], [2653, 429], [2662, 408], [2674, 426], [2708, 434], [2745, 450], [2750, 473], [2781, 476], [2807, 486], [2820, 502], [2846, 502], [2852, 528], [2875, 565], [2880, 610]]];
  crest(TOP[0], 796, 712, 1183, 714, [[905, 657, 54], [1000, 583, 53], [1078, 655, 55]]); crest(TOP[1], 1203, 704, 1589, 545, [[1299, 603, 53], [1372, 505, 54], [1485, 530, 55]]); crest(TOP[2], 2029, 520, 2428, 658, [[2146, 499, 58], [2269, 455, 61], [2333, 565, 62]]); crest(TOP[3], 2440, 676, 2879, 645, [[2556, 593, 62], [2662, 499, 62], [2768, 574, 62]]);

  // ---- the lower row: four large icons in painted cases with gilded columns, each on a blue chest, and a door frame
  flat = false; const red = S.mesh(el, 'carved'), blue = S.mesh(el, 'blueboard');
  const arch = (cx, cy, rx, ry, w, d, r, a0 = 0) => skin('carving', 28, 6, (u, v) => { const a = Math.PI - a0 - u * (Math.PI - 2 * a0), b = v * Math.PI, k = 1 - w * (1 - (1 - Math.cos(b)) / 2) / rx; return [cx + Math.cos(a) * rx * k, cy - Math.sin(a) * ry * k, d + Math.sin(b) * r]; });
  const chest = (x0, x1, y, pic) => { const a = put(x0, y, 0), b = put(x1, y, 0), h = a[2] - z, ym = (a[1] + b[1]) / 2, w = a[1] - b[1], box = (g, d0, d1, w0, za, zb) => block(g, [X0 - (d0 + d1) / 2, ym, (za + zb) / 2], [(d1 - d0) / 2, 0, 0], [0, w0 / 2, 0], [0, 0, (zb - za) / 2]);
    box(blue, -.03, .30, w * 1.0, z + h * .93, z + h); box(red, -.03, .27, w * .96, z + h * .90, z + h * .93); box(blue, -.03, .06, w * .86, z, z + h * .5); box(red, -.03, .15, w * .9, z + h * .30, z + h * .34); box(blue, -.03, .16, w * .92, z, z + .10);
    const n = 8, g = new Geo().sheet(1, n, (u, v) => [X0 - .10 - .15 * Math.sin(v * 1.5) ** 1.4, mix(ym + w * .45, ym - w * .45, u), mix(z + h * .34, z + h * .90, v)]); blue.add(g); for (const s of [1, -1]) blue.add(new Geo().sheet(1, n, (u, v) => { const D = .10 + .15 * Math.sin(v * 1.5) ** 1.4; return [X0 - (s > 0 ? (1 - u) * -.03 + 0 * D + u * D : (1 - u) * D + u * -.03), ym + s * w * .45, mix(z + h * .34, z + h * .90, v)]; }));
    if (pic) { const P = panels[pic].uv, W2 = w * .30, zc = z + h * .66, H2 = h * .16; const G = new Geo(), T = []; const m = 8; for (let j = 0; j <= m; j++) for (let i = 0; i <= 1; i++) T.push(mix(P[0], P[2], i), mix(P[3], P[1], j / m)); G.sheet(1, m, (u, v) => { const zz = mix(zc - H2, zc + H2, v), t = clamp((zz - z - h * .34) / (h * .56)); return [X0 - .112 - .15 * Math.sin(t * 1.5) ** 1.4, mix(ym + W2, ym - W2, u), zz]; }); G.t = T; S.mesh(el, 'icon').add(G); } };
  const kiosk = (name, move, [x0, x1, y0, y1], [l0, l1, r0, r1, yc], [ca, cb, cy, ch], [ax, ay, rx, ry, aw], pic, frame) => { part = 'k-' + name; shift = move; plate([[l0 + 4, cy + ch - 4], [r1 - 4, cy + ch - 4], [r1 - 4, y1], [l0 + 4, y1]], .06, .09); column((l0 + l1) / 2, yc, (l0 + l1) / 2, y1 - 2, (l1 - l0) / 2, .07, .07); column((r0 + r1) / 2, yc, (r0 + r1) / 2, y1 - 2, (r1 - r0) / 2, .07, .07); arch(ax, ay, rx, ry, aw, .06, frame ? .05 : .025);
    for (const [a, b] of [[ca, l1 + 14], [r0 - 14, cb]]) shelf(a, cy - 2, b, cy - 2, ch, .20); shelf(l1 + 10, cy + 3, r0 - 10, cy + 3, ch - 4, .13); for (const [a, b] of [[l0 - 4, l1 + 4], [r0 - 4, r1 + 4]]) { plate([[a, yc - 14], [b, yc - 14], [b, yc + 2], [a, yc + 2]], .155, .12); plate([[a + 2, y1 - 30], [b - 2, y1 - 30], [b - 2, y1], [a + 2, y1]], .15, .10, 'icon', 5); } chest(l0 - 6, r1 + 6, y1, pic); };
  const L = .30, Rr = -.36;
  kiosk('george', -L, [0, 0, 0, 1868], [372, 427, 714, 764, 1492], [356, 790, 1406, 40], [573, 1625, 148, 170, 50], null, true);
  kiosk('virgin', 0, [0, 0, 0, 1868], [1133, 1176, 1490, 1534, 1485], [1086, 1560, 1398, 38], [1341, 1602, 150, 163, 34], 'cartouche0', false);
  kiosk('christ', 0, [0, 0, 0, 1868], [2006, 2050, 2393, 2437, 1470], [1968, 2464, 1384, 38], [2217, 1587, 156, 165, 32], 'cartouche1', false);
  kiosk('nicholas', -Rr, [0, 0, 0, 1884], [2891, 2938, 3311, 3358, 1476], [2860, 3398, 1388, 38], [3121, 1628, 182, 196, 52], null, true);
  part = 'k-door'; shift = 0; { const O = [[2480, 1602], [2535, 1602], [2540, 1575], [2560, 1546], [2588, 1530], [2600, 1514], [2622, 1500], [2648, 1494], [2676, 1501], [2692, 1524], [2720, 1530], [2748, 1553], [2776, 1600], [2832, 1597]], at = x => { let i = 0; while (i < O.length - 2 && O[i + 1][0] < x) i++; return mix(O[i][1], O[i + 1][1], clamp((x - O[i][0]) / (O[i + 1][0] - O[i][0]))); };
    skin('icon', 40, 1, (u, v) => { const x = mix(2482, 2832, u); return [x, v ? 1438 : at(x), .05]; }); skin('icon', 40, 1, (u, v) => { const x = mix(2482, 2832, u); return [x, at(x), v ? .05 : -.05, x, at(x) - 4]; }); shelf(2478, 1434, 2836, 1434, 12, .08); for (const x of [2493, 2820]) { const p = put(x, 1600, 0); block(red, [X0, p[1], (z + p[2]) / 2], [.05, 0, 0], [0, .028, 0], [0, 0, (p[2] - z) / 2]); } }
  shift = 0;
  // yellow curtains hang behind the row, from the beam that carries the upper part
  const top = put(1800, 1330, 0)[2], c = S.mesh(el, 'curtain'), cloth = (y0, y1, folds) => c.add(new Geo().sheet(Math.round((y1 - y0) * 30), 6, (u, v) => { const y = mix(y1, y0, u); return [X0 + .10 - (.034 + .02 * Math.sin(u * 31)) * Math.sin(u * folds * 6.28 + 1.3 * Math.sin(u * 17) + .5 * Math.sin(v * 3)) * (1 - .4 * v), y, mix(z + .03, top + .02, v)]; }));
  cloth(-3.05, 3.2, 23); beam(S.mesh('interior', 'timber'), [X0 + .02, -3.3, top - .02], [X0 + .02, 3.3, top - .02], .14, .14);
  // turned rail before it, open in the middle and at the ends
  { const X = X0 - 1.62, t = S.mesh('interior', 'newwood'), bal = () => { const g = new Geo(), O = [[.052, 0], [.052, .07], [.030, .09], [.046, .12], [.030, .15], [.050, .27], [.054, .36], [.034, .50], [.046, .53], [.030, .56], [.052, .59], [.052, .66]]; for (let i = 0; i < O.length - 1; i++) { const [a, h] = O[i], [b, k] = O[i + 1], d = .016; g.quad([-d, a, h], [-d, -a, h], [-d, -b, k], [-d, b, k]); g.quad([d, -a, h], [d, a, h], [d, b, k], [d, -b, k]); g.quad([-d, -a, h], [d, -a, h], [d, -b, k], [-d, -b, k]); g.quad([d, a, h], [-d, a, h], [-d, b, k], [d, b, k]); } return g; };
    for (const s of [1, -1]) { for (let y = .92; y < 3.02; y += .19) if (Math.abs(y - 1.9) > .1) S.put('interior', 'newwood', 'baluster', bal, { x: X, y: s * y, z: z + .10, rot: 0 }); beam(t, [X, s * .72, z + .80], [X, s * 3.08, z + .80], .10, .06); beam(t, [X, s * .72, z + .07], [X, s * 3.08, z + .07], .09, .07); for (const y of [.72, 1.9, 3.08]) { beam(t, [X, s * y, z], [X, s * y, z + .96], .11, .11); block(t, [X, s * y, z + .985], [.068, 0, 0], [0, .068, 0], [0, 0, .022]); block(t, [X, s * y, z + 1.035], [.045, 0, 0], [0, .045, 0], [0, 0, .03]); } S.solid(X - .06, X + .06, Math.min(s * .7, s * 3.3), Math.max(s * .7, s * 3.3), 0, 2); } }
  S.solid(X0 - .3, X0 + .1, -3.2, 3.2, 0, 3); // the sanctuary behind the screen is not entered
  { const m = S.mesh('interior', 'altarcloth'); block(m, [6.6 * K, 0, z + .5], [.5, 0, 0], [0, .55, 0], [0, 0, .5]); }
}
