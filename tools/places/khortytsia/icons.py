"""Ages the drawn sheet of icons.mjs (worn paint, fine cracks, darkened varnish) and stores it for the viewer:
   python3 tools/places/khortytsia/icons.py <folder of icons.mjs>"""
import json, sys
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter as blur

work, out = Path(sys.argv[1]), Path(__file__).resolve().parents[3] / "public/places/khortytsia"
a = np.asarray(Image.open(work / "sheet.png").convert("RGB")).astype(np.float32) / 255
rng, S = np.random.default_rng(3), a.shape[0]
noise = lambda s: (lambda n: (n - n.mean()) / n.std())(blur(rng.standard_normal((S, S)).astype(np.float32), s, mode="wrap"))
brush = blur(rng.standard_normal((S, S)).astype(np.float32), (.7, 3), mode="wrap"); brush /= brush.std()
crack = np.clip(1 - np.abs(noise(5) + .4 * noise(2)) / .045, 0, 1) * (noise(40) > .1)
panels = json.loads((work / "panels.json").read_text()); old = np.zeros((S, S, 1), np.float32)
for name, p in panels.items():
    x0, y0, x1, y1 = [round(v * S) for v in p["uv"]]; old[y0:y1, x0:x1] = 0 if name.startswith(("flag", "rushnyk", "banner", "crosses")) else .3 if name == "notice" else 1
tone = (1 + .035 * brush + .05 * noise(14) + .04 * noise(60))[..., None]
b = a * (1 + (tone - 1) * (.35 + .65 * old)) * (1 - .38 * old * crack[..., None]); b = b * (1 - old * (1 - np.array([1.0, .955, .84])))
Image.fromarray((np.clip(b, 0, 1) * 255 + .5).astype(np.uint8)).save(out / "relief-colour.webp", quality=88, method=6)
form = Image.new("RGB", (S, S * 3), (128, 128, 128)); form.paste((0, 0, 0), (0, S * 2, S, S * 3)); form.save(out / "relief-form.webp", quality=80)
(out / "reliefs.json").write_text(json.dumps({"_doc": "Written by tools/places/khortytsia/icons.py. Do not edit.", "size": [S, S], "slope": 1.0, "low": 0, "span": .2, "panels": panels}, indent=1) + "\n")
