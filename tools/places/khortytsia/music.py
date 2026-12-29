"""Soft music for Khortytsia:  python tools/places/khortytsia/music.py <out folder>   (needs numpy, scipy, ffmpeg)

Two pieces of our own: music.mp3 for the standing church, music-after.mp3 for the day of the fire. The Cossacks' epic songs, the dumy, were sung
to a kobza or a bandura, often in a minor scale with a raised fourth and sixth; both pieces keep that scale and that way of telling: free runs, then a
held note. No existing song is quoted. Every sound is computed: plucked gut strings, a wheel fiddle that holds one low note, and, after the fire, one bell.
"""
import os
import subprocess
import sys
import tempfile

import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, fftconvolve, lfilter, sosfilt

SR = 44100
SCALE = [0, 2, 3, 6, 7, 9, 10]  # D, E, F, G sharp, A, B, C


def hz(step, tonic=146.83):
    o, k = divmod(step, 7)
    return tonic * 2 ** (o + SCALE[k] / 12)


class Piece:
    def __init__(self, seconds, seed):
        self.dry, self.rng, self.n = np.zeros((int(seconds * SR), 2)), np.random.default_rng(seed), int(seconds * SR)

    def put(self, x, at, pan=0., g=1.):
        i = int(max(0, at) * SR)
        x, a = x[:max(0, self.n - i)] * g, (pan + 1) * np.pi / 4
        self.dry[i:i + len(x), 0] += x * np.cos(a)
        self.dry[i:i + len(x), 1] += x * np.sin(a)

    def pluck(self, f, long=3.2, soft=.5):  # a string struck by the finger's end: a loop that loses its high part as it rings
        n, p = int(long * SR), SR / f - .5
        k = int(p)
        x = np.zeros(n)
        burst = sosfilt(butter(1, 1200 + 3800 * (1 - soft), 'low', fs=SR, output='sos'), self.rng.normal(size=k))
        burst -= np.roll(burst, int(k * .17))  # plucked near the bridge
        x[:k] = burst / (np.abs(burst).max() + 1e-9)
        d, r = p - k, .5 ** (1 / (f * (1.7 if f < 200 else 1.05)))
        a = np.zeros(k + 3)
        a[0] = 1
        a[k] -= r * .5 * (1 - d)
        a[k + 1] -= r * .5
        a[k + 2] -= r * .5 * d
        y = lfilter([1], a, x)
        t = np.arange(n) / SR
        body = sum(g * np.sin(2 * np.pi * h * t) * np.exp(-t * q) for h, g, q in ((108, .05, 26), (214, .03, 34)))
        return (y * .5 + body) * np.clip((long - t) / .4, 0, 1)

    def wheel(self, f, long, swell=2.):  # a wheel fiddle (lira): a held note that never stands quite still
        t = np.arange(int(long * SR)) / SR
        ph = 2 * np.pi * np.cumsum(f * (1 + .0012 * np.sin(2 * np.pi * .23 * t) + .0006 * np.sin(2 * np.pi * 5.1 * t))) / SR
        y = sum(np.sin(h * ph + h) / h ** 1.25 for h in range(1, 13))
        y = sosfilt(butter(1, 1300, 'low', fs=SR, output='sos'), y) * (1 + .10 * np.sin(2 * np.pi * 2.3 * t))
        return y * np.clip(t / swell, 0, 1) * np.clip((long - t) / swell, 0, 1) * .10

    def bell(self, f, long=9.):
        t = np.arange(int(long * SR)) / SR
        return sum(g * np.sin(2 * np.pi * f * h * t + h) * np.exp(-t * q) for h, g, q in ((.5, .5, .35), (1, .7, .6), (1.19, .45, .8), (1.5, .3, 1.1), (2, .5, 1.3), (2.62, .2, 2.2), (3.01, .14, 3))) * np.clip(t / .004, 0, 1) * .3

    def save(self, path, seconds, loud, rate):
        n = int(seconds * SR)
        t, wet = np.arange(n) / SR, np.zeros_like(self.dry)
        for c in range(2):
            ring = sosfilt(butter(1, 2600, 'low', fs=SR, output='sos'), self.rng.normal(size=n)) * np.exp(-t * 5.5 / seconds) * np.clip(t / .02, 0, 1)
            wet[:, c] = fftconvolve(self.dry[:, c] * .65 + self.dry[:, 1 - c] * .35, ring / np.sqrt((ring ** 2).sum()))[:self.n]
        m = sosfilt(butter(1, 45, 'high', fs=SR, output='sos'), self.dry + .5 * wet, axis=0)
        m[-4 * SR:] *= np.linspace(1, 0, 4 * SR)[:, None] ** 2
        m *= loud / np.sqrt((m ** 2).mean())
        m = np.tanh(m * 1.1) / 1.1
        with tempfile.NamedTemporaryFile(suffix='.wav') as f:
            wavfile.write(f.name, SR, (m * 32767).astype(np.int16))
            subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', f.name, '-b:a', rate, path], check=True)
        print(os.path.basename(path), round(self.n / SR, 1), 's, peak', round(float(np.abs(m).max()), 2))


def tell(P, at, line, beat, g=.5, up=7, pan=.15):  # the voice of the song: (step, beats); a run comes hurrying, the long note waits
    for step, beats in line:
        if step is not None:
            at0 = at + P.rng.normal(0, .012)
            P.put(P.pluck(hz(step + up), 2.0 + beats * beat * .8, .45), at0, pan, g * P.rng.uniform(.85, 1))
            if beats >= 3:  # a held note is struck again, softer, as players do
                for k in range(1, int(beats)):
                    P.put(P.pluck(hz(step + up), 1.6, .65), at0 + k * beat + .5 * beat, pan, g * .34 * (1 - k / (beats + 1)))
        at += beats * beat
    return at


A = [(0, .5), (1, .5), (2, .5), (3, .5), (4, 3), (3, .5), (4, .5), (5, 1), (4, 1), (3, .5), (2, .5), (1, .5), (2, .5), (0, 3), (None, 1)]
B = [(4, 1), (6, .5), (5, .5), (7, 3), (6, .5), (5, .5), (4, .5), (3, .5), (4, 2), (2, 1), (3, .5), (2, .5), (1, 3), (None, 1)]
C = [(7, 1.5), (8, .5), (9, 1), (8, .5), (7, .5), (6, 1), (5, .5), (6, .5), (7, 3), (5, .5), (4, .5), (3, .5), (4, .5), (2, 1), (1, 1), (0, 4), (None, 1)]
BASS = [(0, 4, 7, 9), (0, 4, 7, 11), (-4, 0, 4, 9), (-3, 1, 4, 8), (0, 4, 7, 9), (-1, 3, 6, 8), (-3, 1, 4, 8), (0, 4, 7, 9)]


def standing(out):
    P, beat = Piece(96, 1709), .62
    P.put(P.wheel(hz(0) / 2, 90, 6), 2, -.3, .55)
    P.put(P.wheel(hz(4) / 2, 78, 6), 9, .3, .3)
    t, k = 5., 0
    while t < 86:  # broken chords underneath, four strings to a hand
        ch, soft = BASS[k % 8], min(1, k / 4) * (1 if t < 78 else .6)
        for i, s in enumerate((ch[0], ch[1], ch[2], ch[3], ch[2], ch[1])):
            P.put(P.pluck(hz(s) / (2 if i == 0 else 1), 3.0, .6), t + i * beat * .5 + P.rng.normal(0, .01), -.35 + .1 * i, (.36 if i == 0 else .19) * (.4 + .6 * soft))
        t, k = t + beat * 3, k + 1
    e = tell(P, 12.4, A, beat, .5)
    e = tell(P, e + .6, B, beat, .5)
    e = tell(P, e + .6, C, beat, .52)
    e = tell(P, e + 3 * beat, B, beat, .4)
    e = tell(P, e + .6, C, beat, .42)
    print('song ends at', round(e, 1))
    for i in range(12):  # the last run, over all the strings
        P.put(P.pluck(hz(i), 5, .6), 88 + i * .07, -.5 + i * .09, .22)
    P.save(out, 2.4, .10, '96k')


def after(out):
    P, beat = Piece(84, 1812), 1.02
    P.put(P.wheel(hz(0) / 2, 78, 9), 1, 0, .7)
    for t in (3, 25, 47, 69):
        P.put(P.bell(196 if t != 69 else 147), t, .4, .20)
    for t, s in ((8, 0), (19, -3), (31, -1), (42, 0), (54, -3), (64, 0)):
        P.put(P.pluck(hz(s) / 2, 6, .7), t, -.3, .5)
    e = tell(P, 10, [(4, 2), (3, 1), (2, 1), (1, 1), (2, .5), (1, .5), (0, 3)], beat, .42, 7)
    e = tell(P, e + 5, [(0, .5), (1, .5), (2, 1), (4, 3), (5, 1), (4, 1), (3, .5), (2, .5), (1, 3)], beat, .42, 7)
    tell(P, e + 6, [(4, 1), (3, .5), (2, .5), (1, 1), (0, 4)], beat, .36, 7)
    P.save(out, 3.4, .085, '96k')


standing(os.path.join(sys.argv[1], 'music.mp3'))
after(os.path.join(sys.argv[1], 'music-after.mp3'))
