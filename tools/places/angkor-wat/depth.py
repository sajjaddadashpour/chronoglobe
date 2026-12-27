"""Read the rounding of the carved figures from the photographs:  python tools/places/angkor-wat/depth.py <photographs> <model.onnx> <out folder> [panel ...]
Needs numpy, pillow, scipy, onnxruntime. Run it before reliefs.py, which takes the result from <out folder> when it is there.

The model is Depth Anything V2 Small (Apache License 2.0), in the ONNX form of onnx-community. It guesses near and far from one
picture; it measures nothing. So this stays an estimate of the carving, like the traces, and is labelled so in the place.
The wall is looked at piece by piece at three sizes, the larger pieces also mirrored, and the pieces are fitted to each other.
"""
import json
import os
import sys

import numpy as np
import onnxruntime as ort
from scipy import ndimage as nd

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import reliefs  # noqa: E402
import walls  # noqa: E402

MEAN, STD = np.array([.485, .456, .406], np.float32), np.array([.229, .224, .225], np.float32)


def zoom(a, h, w):
    y, x = np.meshgrid((np.arange(h) + .5) * a.shape[0] / h - .5, (np.arange(w) + .5) * a.shape[1] / w - .5, indexing='ij')
    s = max(.01, .45 * a.shape[0] / h) if a.shape[0] > h else 0
    f = lambda q: nd.map_coordinates(nd.gaussian_filter(q, s) if s else q, [y, x], order=1, mode='nearest')
    return f(a) if a.ndim == 2 else np.stack([f(a[..., k]) for k in range(a.shape[2])], -1)


def main(photos, model, out, *names):
    opt = ort.SessionOptions()
    opt.intra_op_num_threads = 5
    net = ort.InferenceSession(model, opt, providers=[p for p in ('DmlExecutionProvider', 'CPUExecutionProvider') if p in ort.get_available_providers()])  # onnxruntime-directml runs it on the graphics card

    def look(rgb, side, both):
        a = zoom(rgb, side, side)
        a = np.stack([a, a[:, ::-1]] if both else [a])
        d = net.run(None, {'pixel_values': ((a - MEAN) / STD).transpose(0, 3, 1, 2).astype(np.float32)})[0]
        return zoom((d[0] + d[1][:, ::-1]) / 2 if both else d[0], *rgb.shape[:2])
    os.makedirs(out, exist_ok=True)
    sheet = names[0][1:] if names and names[0][0] == '@' else None  # @stories: the panels of that sheet in walls.json
    names = names[1:] if sheet else names
    T = walls.panels(sheet)[1] if sheet else json.load(open(os.path.join(HERE, 'traces.json'), encoding='utf-8'))['panels']
    for n in names or T:
        t = T[n]
        rgb, _, _ = walls.straight(photos, t) if sheet else reliefs.straight(os.path.join(photos, t['photo']), t)
        lo, hi = np.percentile(rgb, (1, 99))
        rgb = np.clip((rgb - lo) / (hi - lo), 0, 1).astype(np.float32)
        h, w = rgb.shape[:2]
        layers = []
        for tall, side, both in ((.6, 518, True), (.32, 518, True), (.19, 364, False)):  # height of a piece as a share of the panel; points the model sees
            s = int(h * tall)
            sum_, wt = np.zeros((h, w)), np.zeros((h, w))
            ys = np.linspace(0, h - s, max(1, int(np.ceil((h - s) / (s * .4))) + 1)).astype(int)
            xs = np.linspace(0, w - s, max(1, int(np.ceil((w - s) / (s * .4))) + 1)).astype(int) if w > s else [0]
            e, parts = np.sin((np.arange(s) + .5) / s * np.pi) ** 2, []
            for y in ys:
                for x in xs:
                    cut = rgb[y:y + s, x:x + s]
                    d = look(cut, side, both)
                    d = d - nd.gaussian_filter(d, s * .22)  # its own slow slope means nothing: the wall is flat
                    parts.append((y, x, d, np.percentile(np.abs(d), 90)))
            usual = np.median([p[3] for p in parts])  # every piece comes in its own measure; one with hardly any relief must not be blown up
            for y, x, d, strong in parts:
                q = np.outer(e, e[:d.shape[1]]) + 1e-4
                sum_[y:y + s, x:x + s] += d / (.6 * strong + .4 * usual) * q
                wt[y:y + s, x:x + s] += q
            layers.append((sum_ / wt).astype(np.float32))
        np.save(os.path.join(out, n + '.npy'), np.stack(layers))
        print(n, w, 'x', h, flush=True)


if __name__ == '__main__':
    main(*sys.argv[1:])
