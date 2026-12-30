"""Soft music for Todaiji:  python tools/places/todaiji/music.py out.wav   (needs numpy and scipy)

The piece is ours; no old tune is copied. It follows the manner of the court music of Japan, whose instruments were played on the day of the eyes and are still kept: a mouth
organ of seventeen pipes that holds still, shining chords and lets them swell and fade; a flute of bamboo that slides into its notes; a lute struck slowly across four strings;
a small drum that begins slowly and runs, and one great drum far away. Every sound is computed. It begins and ends in near silence, so that it can be repeated.
"""
import sys

import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, fftconvolve, lfilter, sosfilt

SR = 44100
rng = np.random.default_rng(752)
SCALE = [0, 204, 498, 702, 906]  # cents above the final
TONIC, BEAT, BARS, METRE = 146.8, 1.12, 16, 4
LENGTH = int((BEAT * BARS * METRE) * SR)
dry = np.zeros((LENGTH, 2))


def band(lo, hi, x, order=1):
    return sosfilt(butter(order, [lo, hi], 'band', fs=SR, output='sos'), x)


def pitch(step):
    octave, k = divmod(step, 5)
    return TONIC * 2 ** (octave + SCALE[k] / 1200)


def flute(notes):  # a flute of bamboo: it slides up into each note, then a slow shake
    n = int((notes[-1][0] + notes[-1][1] + .9) * SR)
    f, level, puff, shake = np.zeros(n), np.zeros(n), np.zeros(n), np.zeros(n)
    for at, length, step in notes:
        a, b = int(at * SR), int((at + length - .12) * SR)
        f[a:] = np.log2(pitch(step))
        f[a:a + int(.13 * SR)] -= .13
        level[a:b] = np.interp(np.arange(b - a) / SR, (0, .5, length), (.72, 1, .62))
        puff[a:a + int(.05 * SR)] = .8
        if length > 1.4:
            u = np.arange(b - a) / SR
            shake[a:b] = np.clip((u - .55) / 1.2, 0, 1)
            f[b - int(.30 * SR):b] += np.linspace(0, .05, int(.30 * SR))
    f = lfilter([.0004], [1, -.9996], f - f[0]) + f[0]
    level, puff, shake = lfilter([.0003], [1, -.9997], level), lfilter([.002], [1, -.998], puff), lfilter([.0004], [1, -.9996], shake)
    t = np.arange(n) / SR
    f = 2 ** (f + shake * 26 * np.sin(2 * np.pi * (3.6 + .5 * np.sin(t * .8)) * t) / 1200)
    ph = 2 * np.pi * np.cumsum(f) / SR
    tone = np.sin(ph) + .34 * np.sin(2 * ph) + .15 * np.sin(3 * ph) + .06 * np.sin(4 * ph)
    buzz = band(2600, 6800, np.sign(np.sin(ph)) * np.clip(level - .8, 0, 1)) * .5
    air = rng.normal(size=n)
    return (tone * level + .12 * buzz + (.09 * level + .3 * puff) * band(600, 4200, air)) * .17


def pipes(steps, beats, loud):  # free reeds: many pipes at once, bright and still; the breath turns round without a stop
    n = int((beats * BEAT + 1.6) * SR)
    t = np.arange(n) / SR
    swell = np.clip(t / 1.6, 0, 1) ** 1.5 * np.clip((n / SR - t) / 2.2, 0, 1) ** 1.3
    out = np.zeros((n, 2))
    for i, s in enumerate(steps):
        f = pitch(s) * 2 ** (rng.normal(0, 3) / 1200)
        ph = 2 * np.pi * f * t + rng.uniform(0, 6)
        v = sum(np.sin(k * ph) * w for k, w in ((1, 1), (2, .42), (3, .34), (4, .14), (5, .12), (6, .05), (7, .04))) * (1 + .05 * np.sin(2 * np.pi * (.7 + .2 * i) * t + i))
        a = (.5 + .4 * np.sin(i * 2.3)) * np.pi / 2
        out += (v * swell * loud / len(steps))[:, None] * [np.cos(a), np.sin(a)]
    return out


def lute(step, loud):  # a string struck with a broad plectrum of wood, buzzing a little on the fret
    n = int(3.2 * SR)
    t = np.arange(n) / SR
    ph = 2 * np.pi * pitch(step) * t
    v = sum(np.sin(k * ph + k * k * .0009 * ph / 50) * np.exp(-t * (1.1 + .55 * k)) * abs(np.sin(k * .55)) / k ** .7 for k in range(1, 15))
    return loud * (v * np.clip(t / .002, 0, 1) + .5 * band(300, 1800, rng.normal(size=n)) * np.exp(-t * 70)) * .3


def drum(kind, loud):
    t = np.arange(int(2.4 * SR)) / SR
    if kind == 'great':
        return loud * (np.sin(2 * np.pi * (52 * t + .7 * (1 - np.exp(-t * 18)))) * np.exp(-t * 2.4) + .1 * band(100, 500, rng.normal(size=len(t)), 2) * np.exp(-t * 30))
    return loud * (.5 * np.sin(2 * np.pi * 410 * t) * np.exp(-t * 26) + .5 * band(900, 3800, rng.normal(size=len(t)), 2) * np.exp(-t * 60))


def put(sound, beat, pan=0., loose=.012):
    at = max(0, int((beat * BEAT + rng.normal(0, loose)) * SR))
    sound = sound[:LENGTH - at]
    if sound.ndim == 1:
        angle = (pan + 1) * np.pi / 4
        sound = sound[:, None] * [np.cos(angle), np.sin(angle)]
    dry[at:at + len(sound)] += sound


# The chords of the mouth organ: heaps of neighbouring notes, high up
CHORDS = [(10, 12, 13, 15, 16, 18), (10, 11, 13, 14, 16, 18), (11, 12, 14, 15, 17, 18), (10, 12, 13, 15, 17, 20)]
for bar in range(0, BARS - 1):
    grow = min(1, (bar + 1) / 3) * min(1, (BARS - bar) / 3)
    put(pipes(CHORDS[[0, 1, 0, 2, 0, 1, 3, 2, 0, 2, 1, 0, 3, 1, 0, 0][bar]], METRE, .30 * grow), bar * METRE)
    if bar < 1:
        continue
    if bar % 2 == 1:
        for i, s in enumerate(((0, 3, 5, 8), (1, 3, 6, 8), (0, 2, 5, 7), (0, 3, 5, 10))[bar // 2 % 4]):
            put(lute(s, .55 * grow), bar * METRE + .07 * i, -.4, .004)
    elif bar > 2:
        put(lute((5, 8, 7, 6)[bar // 2 % 4], .4 * grow), bar * METRE + 2, -.4)
    if bar % 4 == 3:
        put(drum('great', .8 * grow), bar * METRE + 2, .1)
        at, gap = bar * METRE - 3.4, .95
        while gap > .10:
            put(drum('small', .05 * grow * (1.1 - gap * .5)), at, .4, .004)
            at, gap = at + gap, gap * .80
# (step above the final, beats); None is a breath
ONE = [(8, 3), (10, 1), (11, 2.5), (10, 1), (8, 3), (None, .5), (7, 1.5), (8, 3)]
TWO = [(10, 2), (12, 1), (13, 3), (12, 1), (11, 1), (10, 3), (None, .6), (11, 1), (10, 1), (8, 3)]
HOME = [(11, 2), (10, 1), (8, 2), (7, 1), (6, 1), (5, 4.5)]
for line, bar, g in ((ONE, 2, .62), (TWO, 6, .66), (HOME, 11, .62)):
    b, notes = 0, []
    for step, beats in line:
        if step is not None:
            notes.append((b * BEAT, beats * BEAT, step))
        b += beats
    put(flute(notes) * g, bar * METRE, .25, 0)
n = int(3.2 * SR)
t = np.arange(n) / SR
wet = np.zeros_like(dry)
for ch in range(2):  # a great wooden hall
    ring = sosfilt(butter(1, 2300, 'low', fs=SR, output='sos'), rng.normal(size=n)) * (np.exp(-t * 2.6)) * np.clip((t - .03) / .03, 0, 1)
    wet[:, ch] = fftconvolve(dry[:, ch] * .6 + dry[:, 1 - ch] * .4, ring / np.sqrt((ring ** 2).sum()))[:LENGTH]
mix = sosfilt(butter(1, 40, 'high', fs=SR, output='sos'), dry + .55 * wet, axis=0)
mix[-4 * SR:] *= np.linspace(1, 0, 4 * SR)[:, None] ** 2
mix *= .10 / np.sqrt((mix ** 2).mean())
mix = np.tanh(mix * 1.1) / 1.1
print(f'{LENGTH / SR:.1f} s, peak {abs(mix).max():.2f}')
wavfile.write(sys.argv[1], SR, (mix * 32767).astype(np.int16))
