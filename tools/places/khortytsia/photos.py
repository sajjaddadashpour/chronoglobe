"""Cuts the church's own icons out of the photographs (see CREDITS.md) and lays them, with the drawn cloths of icons.mjs, on one sheet:
   python3 -I tools/places/khortytsia/photos.py <folder of photographs> <folder of icons.mjs>
The whole screen stays one picture, so that screen.mjs can cut boards, columns and cornices out of it by the photograph's own points."""
import json, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import gaussian_filter as blur

src, drawn, out = Path(sys.argv[1]), Path(sys.argv[2]), Path(__file__).resolve().parents[3] / "public/places/khortytsia"
W, H = 2400, 2768
F = lambda im: np.asarray(im.convert("RGB")).astype(np.float32) / 255
lin = lambda a: a ** 2.2
a, b = F(Image.open(src / "p00.jpg")), F(Image.open(src / "p01.jpg"))
# colour: the sharp photograph takes the range of colours of the truer one, over the same part of the screen
A, B = a[640:1330, 770:2900], b[430:740, 290:1610]
grey = lambda v: v @ np.array([.3, .59, .11], np.float32)
def tune(v):
    g = grey(v)[..., None]; c = v - g; c = c * 1.34 + np.array([.012, .004, -.016], np.float32); return np.clip(g * .96 + c, 0, 1)
a = tune(a)
# take the lit window slit out of the gap beside Christ's throne
slit = a[545:725, 1966:1992]; slit[:] = np.array([.10, .12, .15])
# crests: bare wall that shows between the carved leaves becomes the crest's red paint
CREST = [[(795,712),(795,660),(800,640),(815,625),(835,628),(842,605),(850,595),(870,592),(880,578),(905,575),(925,555),(945,550),(948,530),(965,528),(985,520),(1010,508),(1018,505),(1030,515),(1050,530),(1070,538),(1075,555),(1095,565),(1115,570),(1130,580),(1140,600),(1155,608),(1160,630),(1180,645),(1185,665),(1175,700),(1165,712)],
 [(1202,700),(1202,640),(1207,600),(1225,583),(1232,555),(1250,545),(1275,535),(1290,520),(1305,480),(1320,470),(1340,450),(1345,430),(1355,428),(1385,445),(1410,455),(1430,458),(1445,470),(1475,455),(1495,445),(1520,460),(1545,460),(1550,480),(1580,488),(1592,510),(1592,550)],
 [(2028,522),(2028,486),(2036,465),(2057,455),(2073,421),(2102,408),(2122,418),(2141,400),(2162,396),(2190,405),(2206,397),(2222,384),(2248,377),(2305,376),(2316,397),(2339,408),(2342,434),(2360,445),(2363,471),(2394,476),(2405,502),(2426,526),(2428,549),(2436,586),(2433,622),(2425,655)],
 [(2439,672),(2439,620),(2444,596),(2465,575),(2478,531),(2499,526),(2512,502),(2535,486),(2562,486),(2577,463),(2601,452),(2614,434),(2653,429),(2662,408),(2674,426),(2708,434),(2745,450),(2750,473),(2781,476),(2807,486),(2820,502),(2846,502),(2852,528),(2875,565),(2880,591),(2870,622),(2854,645)]]
MEDAL = [(905,657,54),(1000,583,53),(1078,655,55),(1299,603,53),(1372,505,54),(1485,530,55),(2146,499,58),(2269,455,61),(2333,565,62),(2556,593,62),(2662,499,62),(2768,574,62)]
m = Image.new("L", (a.shape[1], a.shape[0])); d = ImageDraw.Draw(m)
for p in CREST: d.polygon(p, fill=255)
for x, y, r in MEDAL: d.ellipse((x - r, y - r, x + r, y + r), fill=0)
m = np.asarray(m) > 0; r_, g_, b_ = a[..., 0], a[..., 1], a[..., 2]
soft = blur(a, (2, 2, 0)); wall = np.clip(((soft[..., 1] / (soft[..., 0] + .01)) - .52) * 9, 0, 1) * np.clip((soft[..., 0] - soft[..., 2] - .06) * 12, 0, 1)
wall = np.maximum(wall, 0) * m; red = np.array([.52, .19, .13]) * (.75 + .5 * grey(a)[..., None])
a = a * (1 - wall[..., None]) + red * wall[..., None]
# outside the crest the edge points run on in red, so small copies do not pick up the wall
sheet = np.zeros((H, W, 3), np.float32) + np.array([.30, .14, .10]); uv = {}
def put(name, im, x, y):
    h, w = im.shape[:2]; assert x + w <= W and y + h <= H, (name, x + w, y + h); sheet[y:y + h, x:x + w] = im; uv[name] = {"uv": [x / W, y / H, (x + w) / W, (y + h) / H]}; return [x, y]
def fit(im, w, h): return F(Image.fromarray((np.clip(im, 0, 1) * 255).astype(np.uint8)).resize((w, h), Image.LANCZOS))
photo = {}
def cut(name, x0, y0, x1, y1, x, y): photo[name] = [x0, y0, x1, y1]; put(name, a[y0:y1, x0:x1], x, y)
cut("upper", 720, 90, 2940, 1335, 0, 0)
x = 0
for n, x0, x1 in [("george", 345, 795), ("virgin", 1075, 1570), ("christ", 1958, 2473), ("door", 2475, 2838), ("nicholas", 2850, 3407)]: cut("k-" + n, x0, 1378, x1, 1892, x, 1253); x += x1 - x0 + 4
def quad(im, pts, w, h):  # straighten: corners top left, top right, bottom right, bottom left
    q = [v for p in (pts[0], pts[3], pts[2], pts[1]) for v in p]; return F(Image.fromarray((np.clip(im, 0, 1) * 255).astype(np.uint8)).transform((w, h), Image.QUAD, q, Image.BICUBIC))
def persp(im, pts, w, h):
    M, v = [], []
    for (X, Y), (x, y) in zip([(0, 0), (w, 0), (w, h), (0, h)], pts): M += [[X, Y, 1, 0, 0, 0, -x * X, -x * Y], [0, 0, 0, X, Y, 1, -y * X, -y * Y]]; v += [x, y]
    return F(im.transform((w, h), Image.PERSPECTIVE, np.linalg.solve(np.array(M, float), np.array(v, float)), Image.BICUBIC))
p2 = Image.open(src / "p02.jpg").convert("RGB"); s = 1.92
put("lectern", persp(p2, [(595 * s, 100 * s), (1470 * s, 97 * s), (1640 * s, 1075 * s), (412 * s, 1050 * s)], 640, 660), 0, 1771)
p4 = Image.open(src / "p04.jpg").convert("RGB"); f = 3840 / 900
def even(v, to):  # one lamp lit the wall unevenly: take out the broad shine, keep the paint
    g = grey(v); return np.clip(v * (to / (.35 * to + .65 * blur(g, 60)))[..., None], 0, 1)
put("saints", even(tune(persp(p4, [(119 * f, 58 * f), (822 * f, 62 * f), (820 * f, 274 * f), (118 * f, 288 * f)], 1000, 318)), .26), 648, 1771)
cloth = np.clip(persp(p4, [(62 * f, 186 * f), (110 * f, 190 * f), (95 * f, 403 * f), (19 * f, 392 * f)], 140, 350) * 1.22, 0, 1); put("rushnyk", np.concatenate([cloth[::-1], cloth]), 2252, 1771)
q = Image.open(src / "p01.jpg").convert("RGB"); t = 1.2
for i, (x0, y0, x1, y1) in enumerate([(450, 935, 575, 1012), (962, 932, 1086, 1012)]): put("cartouche%d" % i, F(q.crop([round(v * t) for v in (x0, y0, x1, y1)])), 424 + i * 154, 2440)
# the cloths and boards that icons.mjs draws, with faces from the church's own icons in place of drawn ones
D = Image.open(drawn / "sheet.png").convert("RGB"); P = json.loads((drawn / "panels.json").read_text()); S = D.width
piece = lambda n: F(D.crop([round(v * S) for v in P[n]["uv"]]))
face = {"banner0": a[1470:1836, 1234:1478], "banner1": a[1455:1835, 2075:2370], "flag1": a[1470:1836, 1234:1478]}
def window(v, im, cx, cy, rx, ry):
    Y, X = np.mgrid[:v.shape[0], :v.shape[1]]; e = np.hypot((X - cx) / rx, (Y - cy) / ry); h = int(ry * 2); w = int(im.shape[1] * h / im.shape[0]); w = max(w, int(rx * 2)); h = int(im.shape[0] * w / im.shape[1]); t = fit(im, w, h); y0, x0 = int(cy - ry), int(cx - w / 2); full = v.copy()
    for y in range(max(0, y0), min(v.shape[0], y0 + h)): xa, xb = max(0, x0), min(v.shape[1], x0 + w); full[y, xa:xb] = t[y - y0, xa - x0:xb - x0]
    m = np.clip((1 - e) * rx, 0, 1)[..., None]; rim = np.clip(1 - np.abs(e - 1.03) * rx / 5, 0, 1)[..., None]; return (v * (1 - m) + full * m) * (1 - rim) + np.array([.80, .60, .24]) * rim
where = {"banner0": (1080, 2131, 148, 268, 98, 140), "banner1": (1384, 2131, 148, 268, 98, 140), "flag0": (1656, 1771, 0, 0, 0, 0), "flag1": (1690, 2131, 215, 146, 74, 112), "notice": (1690, 2439, 0, 0, 0, 0), "crosses": (2130, 2480, 0, 0, 0, 0)}
weave = 1 + .05 * np.random.default_rng(2).standard_normal((H, W, 1)).astype(np.float32)
for n, (x, y, cx, cy, rx, ry) in where.items():
    v = piece(n); v = window(v, face[n], cx, cy, rx, ry) if rx else v; h, w = v.shape[:2]; put(n, np.clip(v * weave[:h, :w], 0, 1), x, y)
# inner paintings of the four large icons, for use elsewhere
for n, k, x0, y0, x1, y1 in [("virgin", "k-virgin", 1234, 1470, 1478, 1836), ("christ", "k-christ", 2090, 1450, 2368, 1840)]:
    X0, Y0, *_ = photo[k]; ox, oy = uv[k]["uv"][0] * W, uv[k]["uv"][1] * H; uv[n] = {"uv": [(ox + x0 - X0) / W, (oy + y0 - Y0) / H, (ox + x1 - X0) / W, (oy + y1 - Y0) / H]}
# the form: carving and thick paint stand out where they catch the light
g = grey(np.clip(sheet, 0, 1)); lift = blur(g, 1.2) - blur(g, 7); k = np.full((H, W), 1.2, np.float32); k[1771:] = .5
sx, sy = np.gradient(lift, axis=1) * 7 * k, -np.gradient(lift, axis=0) * 7 * k
form = np.concatenate([np.clip(sx / 2 + .5, 0, 1), np.clip(sy / 2 + .5, 0, 1), np.zeros((H, W), np.float32)])
im8 = lambda v: Image.fromarray((np.clip(v, 0, 1) * 255 + .5).astype(np.uint8))
im8(sheet).save(out / "relief-colour.webp", quality=86, method=6); im8(form).save(out / "relief-form.webp", quality=56, method=6)
(out / "reliefs.json").write_text(json.dumps({"_doc": "Written by tools/places/khortytsia/photos.py. Do not edit.", "size": [W, H], "slope": 1.0, "low": 0, "span": .2, "panels": {n: {"uv": [round(v, 6) for v in p["uv"]]} for n, p in uv.items()}, "photo": photo}, indent=1) + "\n")
print(len(uv), "pictures", *(round((out / f).stat().st_size / 1e6, 2) for f in ("relief-colour.webp", "relief-form.webp")), "MB")
