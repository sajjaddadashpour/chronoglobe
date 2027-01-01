#!/usr/bin/env python3
"""Outlines of the clay figure at the height of the fifth pour, for the mould that stands round it:  python3 tools/places/todaiji/outline.py   (writes outline.json, in plan metres from the figure)"""
import json
import os
import sys

import numpy as np
from skimage.measure import find_contours

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import buddha as B  # noqa: E402

S, out = .06, {}
xs, ys = np.arange(-6, 8, S, np.float32), np.arange(-8, 8, S, np.float32)
X, Y = np.meshgrid(xs, ys, indexing='ij')
for z in (6.9, 7.8, 8.7):
    d = np.asarray(B.whole(B.Points(np.stack([X.ravel(), Y.ravel(), np.full(X.size, z, np.float32)], 1)), 'new', 'body')).reshape(X.shape)
    for off in (.12, .62):
        c = max(find_contours(d, off), key=len) * S + [-6, -8]
        s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(c, axis=0).T))])
        t = np.linspace(0, s[-1], 121)
        out[f'{z}|{off}'] = [[round(float(np.interp(a, s, c[:, 1])), 2), round(float(-np.interp(a, s, c[:, 0])), 2)] for a in t]
json.dump(out, open(os.path.join(HERE, 'outline.json'), 'w'), separators=(',', ':'))
print({k: (min(p[0] for p in v), max(p[0] for p in v), min(p[1] for p in v), max(p[1] for p in v)) for k, v in out.items()})
