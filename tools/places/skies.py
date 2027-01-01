"""The clouds over every place: public/places/surfaces/skies/<kind>-<height of the sun>.webp, and small/ for phones.

    python3 tools/places/skies.py [kind ...]        # needs numpy, pillow and a C compiler (cc); some 2 minutes for each picture on four cores

skies.c walks through a layer of cumulus and lets the sun shine through it. Nothing is taken from a photograph. Each picture holds three grey
squares on top of each other: light of the sun, light of the sky, and how dense the cloud is. public/places/sky.mjs turns it to where the
sun stands and gives it the colours of the place. A place chooses with "sky": {"kind": "high", "much": .8} under `view` in site.json.
"""
import os, subprocess, sys, tempfile

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, '..', '..', 'public', 'places', 'surfaces', 'skies')
SUNS = [8, 15, 24, 34, 45]  # the same list as in sky.mjs
KINDS = {  # cover, how high the clouds tower, thin high cloud, seed, metres between clouds, how thick their layer is
    'fair': (.50, .80, .8, 3, 3600, 1700),
    'high': (.44, .60, 1.15, 11, 2600, 1000),   # dry air: little cumulus, much thin cloud
}
W, H, CORES = 4096, 768, os.cpu_count() or 4


def soft(a, r):
    """A box blur, r points each way, done twice; the picture goes round at the sides."""
    for _ in range(2):
        for axis, mode in ((1, 'wrap'), (0, 'edge')):
            p = np.pad(a, [(r + 1, r) if k == axis else (0, 0) for k in (0, 1)], mode=mode).cumsum(axis, dtype=np.float64)
            a = ((p[:, 2 * r + 1:] - p[:, :-2 * r - 1]) if axis else (p[2 * r + 1:] - p[:-2 * r - 1])) / (2 * r + 1)
    return a


def settle(a):
    """Light is only known where there is cloud. Carried outward over the blue, it leaves no hard edges, and the file shrinks to a third."""
    sun, sky, much = a.astype(np.float32); out = []
    for v in (sun, sky):
        got, sure = v.copy(), np.clip(much / 40, 0, 1)
        for r in (2, 8, 32, 128):
            w = np.clip(much / 40, 0, 1); k = soft(w, r); far = soft(v * w, r) / np.maximum(k, 1e-3); use = np.clip(k * 30, 0, 1) * (1 - sure); got = got * (1 - use) + far * use; sure = sure + use
        out.append(got * np.minimum(sure, 1) + got[much > 40].mean() * (1 - np.minimum(sure, 1)))
    return np.stack([*out, much]).clip(0, 255).astype(np.uint8)


def main(kinds):
    os.makedirs(os.path.join(OUT, 'small'), exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        run = os.path.join(tmp, 'skies'); subprocess.run(['cc', '-O3', '-march=native', '-ffast-math', '-o', run, os.path.join(HERE, 'skies.c'), '-lm'], check=True)
        for kind in kinds:
            made = KINDS[kind]
            for sun in SUNS:
                cut = [H * k // (CORES * 4) for k in range(CORES * 4 + 1)]; parts, busy = [os.path.join(tmp, f'{k}.raw') for k in range(CORES * 4)], []
                for k, f in enumerate(parts):
                    if len(busy) == CORES: busy.pop(0).wait()
                    busy.append(subprocess.Popen([run, *map(str, (W, H, sun, *made)), f, str(cut[k]), str(cut[k + 1])]))
                for p in busy: p.wait()
                a = np.concatenate([np.fromfile(f, np.uint8).reshape(3, -1, W) for f in parts], 1); a = settle(a)
                for where, step, q in (('', 1, 58), ('small', 2, 52)):
                    im = [Image.fromarray(s).resize((W // step, H // step), Image.LANCZOS) for s in a]; sheet = Image.new('L', (W // step, H // step * 3))
                    for k, s in enumerate(im): sheet.paste(s, (0, k * H // step))
                    f = os.path.join(OUT, where, f'{kind}-{sun}.webp'); sheet.convert('RGB').save(f, quality=q, method=4); print(os.path.relpath(f, OUT), os.path.getsize(f) // 1024, 'KB', flush=True)


if __name__ == '__main__':
    main(sys.argv[1:] or KINDS)
