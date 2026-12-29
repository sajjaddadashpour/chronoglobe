"""Soft music for the House of the Vettii:  python tools/places/vettii/music.py out.wav [hall]   (needs numpy and scipy)

The tune is the song of Seikilos, the oldest that has come down to us whole. It is carved with its notes on a Greek
tombstone of the first or second century, so it may be a little younger than the eruption. The stone gives one melody; the
lyre and pipe, the speed, the low notes and the way it is repeated are ours. A house on the Bay of Naples was full of
Greek things, but nobody knows that this song was played here. Every sound is computed: plucked strings (Karplus and
Strong) and a reed pipe. It begins and ends in near silence, so that it can be repeated.
"""
import sys

import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, fftconvolve, lfilter, sosfilt

SR = 44100
HALL = 'hall' in sys.argv  # a second piece, for indoors: one lyre alone, slower
rng = np.random.default_rng(97 if HALL else 79)
BEAT = .56 if HALL else .47
# pitch in half tones above the A below middle C (taken down a fourth for calm), length in short beats
TUNE = [[(0, 1), (7, 2), (7, 3), (4, 1), (5, 1), (7, 1), (5, 3)],
        [(4, 2), (5, 1), (7, 1), (5, 1), (4, 1), (2, 1), (0, 2), (-2, 3)],
        [(0, 1), (4, 1), (7, 1), (5, 1), (4, 1), (5, 1), (4, 1), (0, 1), (-2, 1), (0, 3)],
        [(0, 1), (4, 1), (2, 1), (4, 1), (5, 1), (4, 1), (0, 1), (0, .5), (-2, .5), (-5, 3)]]
BASE = 220 * 2 ** (-5 / 12)


def pluck(f, seconds, soft):
    f *= 2 ** (rng.normal(0, 2) / 1200)
    n, period = int(seconds * SR), SR / f
    whole = int(period - .5)
    rest = period - .5 - whole
    burst = lfilter([1 - soft], [1, -soft], rng.uniform(-1, 1, whole))
    burst -= np.roll(burst, int(whole * .19))
    x = np.zeros(n)
    x[:whole] = burst / abs(burst).max()
    c, loss, a = (1 - rest) / (1 + rest), .5 ** (period / SR / (1.1 * (220 / f) ** .5)), np.zeros(whole + 3)
    a[0], a[1] = 1, c
    a[whole:whole + 3] -= loss * .5 * np.array([c, 1 + c, 1])
    y = lfilter([1, c], a, x)
    y[-2000:] *= np.linspace(1, 0, 2000)
    return y


BODY = [(butter(2, [lo, hi], 'band', fs=SR, output='sos'), g) for lo, hi, g in ((140, 260, .7), (320, 560, .7), (800, 1500, .4))]


def lyre(step, loud, seconds=3.6):
    s = pluck(BASE * 2 ** (step / 12), seconds, .72 - .25 * loud)
    return loud * (.6 * s + sum(g * sosfilt(b, s) for b, g in BODY))


def pipe(notes):
    """A reed pipe (tibia) that plays one line of the song in one breath. notes: (start, length, half tones)."""
    n = int((notes[-1][0] + notes[-1][1] + .4) * SR)
    t, cents, level = np.arange(n) / SR, np.zeros(n), np.zeros(n)
    for at, length, step in notes:
        i, j = int(at * SR), min(n, int((at + length) * SR))
        cents[i:] = step * 100
        level[i:j] = .78 + .22 * np.sin(np.pi * np.linspace(0, 1, j - i))
        level[i:i + int(.02 * SR)] *= .75
    for x, tau in ((cents, .012), (level, .05)):
        k = np.exp(-1 / (tau * SR))
        x[:] = lfilter([1 - k], [1, -k], x - x[0] * (x is cents)) + x[0] * (x is cents)
    f = BASE * 2 ** ((cents + 7 * np.sin(2 * np.pi * 4.8 * t)) / 1200)
    p = 2 * np.pi * np.cumsum(f) / SR
    tone = sum(g * level ** q * np.sin(k * p + k * .4) for k, g, q in ((1, .8, 1), (2, .22, 1.5), (3, .42, 1.4), (4, .10, 2), (5, .20, 2), (7, .07, 2.5)))
    return tone * level ** .4 * .5 + .03 * level * sosfilt(butter(1, [700, 3000], 'band', fs=SR, output='sos'), rng.normal(size=n))


ROUNDS = [('lyre', 0), ('lyre', 0)] if HALL else [('lyre', 0), ('pipe', 0), ('both', 0)]
LENGTH = int((BEAT * (6 + len(ROUNDS) * 56) + 5) * SR)
dry = np.zeros((LENGTH, 2))


def put(sound, beat, pan, loose=.010):
    at = max(0, int((beat * BEAT + rng.normal(0, loose)) * SR))
    sound = sound[:LENGTH - at]
    angle = (pan + 1) * np.pi / 4
    dry[at:at + len(sound), 0] += sound * np.cos(angle)
    dry[at:at + len(sound), 1] += sound * np.sin(angle)


for i, (step, g) in enumerate(((-12, .4), (-5, .3), (0, .3), (4, .26), (7, .22))):
    put(lyre(step, g), i * .9, -.2)
b = 6
for who, up in ROUNDS:
    for line in TUNE:
        at, breath = b, []
        for step, beats in line:
            if who != 'pipe':
                put(lyre(step + up, .46), at, -.15)
                if beats >= 2:
                    put(lyre(step + up - 12, .2), at + beats / 2, -.3)
            breath.append(((at - b) * BEAT, beats * BEAT, step + 12))
            at += beats
        if who != 'lyre':
            put((.12 if who == 'pipe' else .09) * pipe(breath), b, .25, 0)
        for k, low in ((0, -12), (3, -5), (6, -12), (9, -5), (12, -12)):  # an open fifth under it, in threes
            if k < at - b + 1:
                put(lyre(low, .26 if who != 'pipe' else .34, 4.5), b + k, -.3)
                put(lyre(low + 12, .12), b + k + 1.5, -.3)
        b += 14
n = int(1.6 * SR)
t = np.arange(n) / SR
wet, low = np.zeros_like(dry), butter(1, 2800, 'low', fs=SR, output='sos')
for ch in range(2):
    ring = sosfilt(low, rng.normal(size=n)) * np.exp(-t * (3.4 if HALL else 4.2))
    wet[:, ch] = fftconvolve(dry[:, ch] * .7 + dry[:, 1 - ch] * .3, ring / np.sqrt((ring ** 2).sum()))[:LENGTH]
mix = sosfilt(butter(1, 45, 'high', fs=SR, output='sos'), dry + .45 * wet, axis=0)
mix[-4 * SR:] *= np.linspace(1, 0, 4 * SR)[:, None] ** 2
mix = np.tanh(mix * .11 / np.sqrt((mix ** 2).mean()) * 1.1) / 1.1
print(f'{LENGTH / SR:.1f} s, peak {abs(mix).max():.2f}')
wavfile.write(sys.argv[1] if len(sys.argv) > 1 else 'music.wav', SR, (mix * 32767).astype(np.int16))
