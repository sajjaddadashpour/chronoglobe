"""Take the last grain out of stored light. Each spot becomes the mean of the spots around it that are nearly as bright, so shadow edges stay sharp.

    blender-python smooth_light.py RAWFOLDER GROUP [GROUP ...]     # after film_light.py; then run film_light.py once more, which writes the pictures out

The untouched pictures are kept in RAWFOLDER/asbaked. The model must not be rebuilt in between, or the pictures no longer fit it.
"""
import os
import shutil
import sys

import numpy as np
from PIL import Image

RAW, GROUPS = sys.argv[1], sys.argv[2:]
KEEP, REACH, NEAR, ALIKE = os.path.join(RAW, 'asbaked'), 5, 3., 16.      # spots; spots; steps of 255
os.makedirs(KEEP, exist_ok=True)

for name in sorted(os.listdir(RAW)):
    if not name.endswith('.png') or name.rsplit('.', 1)[0].split('-', 1)[-1] not in GROUPS:
        continue
    path, old = os.path.join(RAW, name), os.path.join(KEEP, name)
    if not os.path.exists(old):
        shutil.copy2(path, old)
    a = np.asarray(Image.open(old).convert('RGB')).astype(np.float32)
    for _ in range(2):      # the second time, brightness is compared on the already calmer picture
        g = a.mean(2)
        g = (g + np.roll(g, 1, 0) + np.roll(g, -1, 0) + np.roll(g, 1, 1) + np.roll(g, -1, 1)) / 5
        total, weight = np.zeros_like(a), np.zeros_like(g)
        for i in range(-REACH, REACH + 1):
            for j in range(-REACH, REACH + 1):
                w = np.exp(-(np.roll(g, (i, j), (0, 1)) - g) ** 2 / (2 * ALIKE ** 2)) * np.float32(np.exp(-(i * i + j * j) / (2 * NEAR ** 2)))
                total += np.roll(a, (i, j), (0, 1)) * w[..., None]
                weight += w
        a = total / weight[..., None]
    Image.fromarray(np.clip(a + .5, 0, 255).astype(np.uint8)).save(path)
    print(name, 'smoothed', flush=True)
