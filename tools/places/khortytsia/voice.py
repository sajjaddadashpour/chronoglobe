"""The sung prayer in the church:  python tools/places/khortytsia/voice.py <models>     # onnxruntime, numpy, scipy, pyworld, ffmpeg

"Beneath thy mercy", one of the oldest prayers to the Mother of God (a papyrus of it in Greek is from the 200s or later), here in Ukrainian. It asks for
shelter, which is what the name of this church means. The melody is ours, in the manner of a simple chant: many syllables on one note, a small turn at the
end, a second voice a third above, and a low one that holds the ground. No recording of the parish exists that we may use, so three computer voices sing it
(Piper "ukrainian_tts", CC0, github.com/k2-fsa/sherpa-onnx, release tts-models): their speech is taken apart, given the new pitch and length, and put
together again. It is a stand-in, and place.json says so.
"""
import json
import os
import subprocess
import sys
import tempfile

import numpy as np
import onnxruntime as ort
import pyworld as pw
from scipy.signal import butter, fftconvolve, sosfilt

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'public', 'places', 'khortytsia')
D = os.path.join(sys.argv[1], 'vits-piper-uk_UA-ukrainian_tts-medium', 'uk_UA-ukrainian_tts-medium.onnx')
S = chr(0x301)  # stress
# each line: words; the melody as (share of the line, step of the scale); rest after it
LINES = [
    (f'Під Твою{S} ми{S}лість прибіга{S}ємо,', [(.12, 0), (.62, 2), (.74, 3), (.84, 2), (1, 1)], .5),
    (f'Богоро{S}дице Ді{S}во,', [(.2, 1), (.55, 3), (.75, 4), (.88, 3), (1, 2)], .9),
    (f'моли{S}тов на{S}ших у ско{S}рботах не відки{S}нь,', [(.1, 1), (.6, 2), (.72, 4), (.86, 3), (1, 1)], .8),
    (f'але{S} від бід ви{S}зволи нас,', [(.15, 1), (.5, 2), (.7, 1), (.84, 0), (1, 1)], .9),
    (f'єди{S}на чи{S}ста,', [(.3, 2), (.62, 4), (.8, 3), (1, 2)], .5),
    (f'єди{S}на благослове{S}нна.', [(.2, 2), (.5, 3), (.66, 2), (.82, 1), (1, 0)], 1.4),
]
SCALE = [0, 2, 3, 5, 7, 8, 10]  # minor
FRAME = 5.0
run = ort.InferenceSession(D)
with open(D + '.json', encoding='utf-8') as fh:
    C = json.load(fh)
rate, ids = C['audio']['sample_rate'], C['phoneme_id_map']


def say(text, who):
    text = text.lower().replace('и' + 'й', 'ий')
    n = [*ids['^'], *ids['_'], *(i for c in text if c in ids for i in ids[c] + ids['_']), *ids['$']]
    return run.run(None, {'input': np.array([n], np.int64), 'input_lengths': np.array([len(n)], np.int64), 'scales': np.array([.35, 1.25, .5], np.float32),
                          'sid': np.array([who], np.int64)})[0].squeeze().astype(np.float64)


def step(s, tonic):
    o, k = divmod(s, 7)
    return tonic * 2 ** (o + SCALE[k] / 12)


def sing(text, tune, who, tonic, shift, length, rng):
    """Speech in, chant out. `length` is how long the line lasts, the same for every voice."""
    x = say(text, who)
    loud = np.where(np.abs(x) > .015)[0]
    x = x[max(0, loud[0] - 200):loud[-1] + 800]
    f0, t = pw.harvest(x, rate, frame_period=FRAME)
    sp, ap = pw.cheaptrick(x, f0, t, rate), pw.d4c(x, f0, t, rate)
    voiced = f0 > 0
    power = np.log(sp.sum(1) + 1e-9)
    vowel = np.clip((power - np.percentile(power, 45)) / 2.5, 0, 1) * voiced
    u = np.arange(len(f0)) / len(f0)
    slow = 1 + vowel * (1.3 + 5.5 * np.clip((u - .80) / .15, 0, 1))  # vowels carry the note, the last one longest
    slow *= length * 1000 / FRAME / slow.sum()
    at = np.cumsum(slow)
    n = int(at[-1])
    src = np.interp(np.arange(n), at, np.arange(len(f0)))
    i0, k = np.minimum(src.astype(int), len(f0) - 1), (src % 1)[:, None]
    i1 = np.minimum(i0 + 1, len(f0) - 1)
    SP, AP = np.exp((1 - k) * np.log(sp[i0]) + k * np.log(sp[i1])), (1 - k) * ap[i0] + k * ap[i1]
    share, note = src / len(f0), np.zeros(n)
    for edge, s in reversed(tune):
        note[share <= edge] = np.log2(step(s + shift, tonic))
    w = int(110 / FRAME)
    note = np.convolve(np.pad(note, w, 'edge'), np.hanning(2 * w + 1) / np.hanning(2 * w + 1).sum(), 'valid')
    tt = np.arange(n) * FRAME / 1000
    note += (13 * np.sin(2 * np.pi * (4.9 + .3 * rng.normal()) * tt + rng.uniform(0, 6)) * np.clip(tt / 1.5, .2, 1) + 6 * np.sin(2 * np.pi * .7 * tt + rng.uniform(0, 6)) + rng.normal(0, 5)) / 1200
    keep = voiced[i0]
    y = pw.synthesize(np.where(keep, 2 ** note, 0.), np.ascontiguousarray(SP), np.ascontiguousarray(np.clip(AP, 0, 1)), rate, FRAME)
    return y * np.clip(np.arange(len(y)) / rate / .05, 0, 1) * np.clip((len(y) - np.arange(len(y))) / rate / .25, 0, 1)


# who, tonic, steps above the tune, how loud, from which line on, left to right
CHOIR = [(0, 220., 0, 1., 0, -.1), (0, 220., 2, .38, 1, .45), (1, 110., 0, .42, 1, -.5), (2, 220., 0, .22, 2, .3)]
ort.set_seed(14)
rng = np.random.default_rng(1014)
spans = [max(3.0, len(t) * .135 + 1.4) for t, _, _ in LINES]
total = sum(spans) + sum(r for _, _, r in LINES) + 3
mix, at = np.zeros((int(total * rate), 2)), .3
for j, ((text, tune, rest), long) in enumerate(zip(LINES, spans)):
    for who, tonic, shift, g, first, pan in CHOIR:
        if j < first:
            continue
        y = sing(text, tune, who, tonic, shift, long, rng)
        y *= g * .1 / np.sqrt((y ** 2).mean())
        i, a = int((at + abs(rng.normal(0, .02))) * rate), (pan + 1) * np.pi / 4
        mix[i:i + len(y), 0] += y[:len(mix) - i] * np.cos(a)
        mix[i:i + len(y), 1] += y[:len(mix) - i] * np.sin(a)
    at += long + rest
n = int(2.3 * rate)  # a tall room of timber: a warm echo that goes in about a second and a half
t = np.arange(n) / rate
wet = np.zeros_like(mix)
for c in range(2):
    r = sosfilt(butter(1, 2400, 'low', fs=rate, output='sos'), rng.normal(size=n)) * np.exp(-t * 4.4) * np.clip((t - .012) / .02, 0, 1)
    wet[:, c] = fftconvolve(mix[:, c] * .7 + mix[:, 1 - c] * .3, r / np.sqrt((r ** 2).sum()))[:len(mix)]
m = sosfilt(butter(2, [85, 7200], 'band', fs=rate, output='sos'), mix * .75 + wet * .5, axis=0)
m = np.tanh(m / np.abs(m).max() * 1.2) * .8
with tempfile.NamedTemporaryFile(suffix='.raw') as fh:
    fh.write((m * 32767).astype('<i2').tobytes())
    fh.flush()
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-f', 's16le', '-ar', str(rate), '-ac', '2', '-i', fh.name, '-b:a', '64k', os.path.join(OUT, 'voice-church.mp3')], check=True)
print(round(len(m) / rate, 1), 's')
