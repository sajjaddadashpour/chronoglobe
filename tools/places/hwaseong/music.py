"""Soft music for Hwaseong:  python tools/places/hwaseong/music.py out.wav   (needs numpy and scipy)

The piece is ours; no old tune is copied. It follows the manner of the slow chamber music that scholars and officials of late Joseon liked: a long bamboo flute with
a wide, late vibrato and notes that sink at their end, a zither with silk strings that are pressed after they are plucked, and an hourglass drum that marks a slow
round of six beats. Five notes to the octave. Every sound is computed. It begins and ends in near silence, so that it can be repeated.
"""
import sys

import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, fftconvolve, lfilter, sosfilt

SR = 44100
rng = np.random.default_rng(1797)
SCALE = [0, 204, 498, 702, 906]  # cents above the final
TONIC, BEAT, BARS, METRE = 116.5, .98, 12, 6
LENGTH = int((BEAT * BARS * METRE) * SR)
dry = np.zeros((LENGTH, 2))


def band(lo, hi, x, order=1):
    return sosfilt(butter(order, [lo, hi], 'band', fs=SR, output='sos'), x)


def pitch(step):
    octave, k = divmod(step, 5)
    return TONIC * 2 ** (octave + SCALE[k] / 1200)


def flute(notes):  # the long flute: a plain start, then a slow wide shake, and a fall at the end of long notes; a thin reed skin buzzes on the loud ones
    n = int((notes[-1][0] + notes[-1][1] + .9) * SR)
    f, level, puff, shake = np.zeros(n), np.zeros(n), np.zeros(n), np.zeros(n)
    for at, length, step in notes:
        a, b = int(at * SR), int((at + length - .12) * SR)
        f[a:] = np.log2(pitch(step))
        f[a:a + int(.13 * SR)] += .075
        level[a:b] = np.interp(np.arange(b - a) / SR, (0, .5, length), (.72, 1, .62))
        puff[a:a + int(.05 * SR)] = .8
        if length > 1.4:
            u = np.arange(b - a) / SR
            shake[a:b] = np.clip((u - .55) / 1.2, 0, 1)
            f[b - int(.35 * SR):b] -= np.linspace(0, .11, int(.35 * SR))
    f = lfilter([.0011], [1, -.9989], f - f[0]) + f[0]
    level, puff, shake = lfilter([.0003], [1, -.9997], level), lfilter([.002], [1, -.998], puff), lfilter([.0004], [1, -.9996], shake)
    t = np.arange(n) / SR
    f = 2 ** (f + shake * 42 * np.sin(2 * np.pi * (3.6 + .5 * np.sin(t * .8)) * t) / 1200)
    ph = 2 * np.pi * np.cumsum(f) / SR
    tone = np.sin(ph) + .34 * np.sin(2 * ph) + .15 * np.sin(3 * ph) + .06 * np.sin(4 * ph)
    buzz = band(2600, 6800, np.sign(np.sin(ph)) * np.clip(level - .8, 0, 1)) * .5
    air = rng.normal(size=n)
    return (tone * level + buzz + (.09 * level + .3 * puff) * band(600, 4200, air)) * .17


def silk(step, loud, press=0.):  # a zither string of twisted silk: soft, short; pressed or shaken by the left hand after the pluck
    n = int(2.6 * SR)
    t = np.arange(n) / SR
    bend = press * (1 - np.exp(-np.clip(t - .16, 0, 9) * 9)) + 26 * np.sin(2 * np.pi * 4.4 * t) * np.clip(t - .3, 0, 1) * np.exp(-t * 1.2)
    ph = 2 * np.pi * np.cumsum(pitch(step) * 2 ** (bend / 1200)) / SR
    v = sum(np.sin(k * ph + k) * np.exp(-t * (1.7 + .75 * k)) * abs(np.sin(k * .42)) / k ** .8 for k in range(1, 13))
    return loud * (v * np.clip(t / .003, 0, 1) + .25 * band(300, 2500, rng.normal(size=n)) * np.exp(-t * 90)) * .34


def drum(loud, side='low'):  # the hourglass drum: a palm on the thick skin, a thin stick on the other
    t = np.arange(int(.9 * SR)) / SR
    if side == 'low':
        return loud * (np.sin(2 * np.pi * (74 * t + .8 * (1 - np.exp(-t * 30)))) * np.exp(-t * 7) + .12 * band(200, 900, rng.normal(size=len(t)), 2) * np.exp(-t * 60))
    return loud * (.5 * np.sin(2 * np.pi * 318 * t) * np.exp(-t * 24) + .6 * band(900, 4200, rng.normal(size=len(t)), 2) * np.exp(-t * 70))


def put(sound, beat, pan, loose=.014):
    at = max(0, int((beat * BEAT + rng.normal(0, loose)) * SR))
    sound = sound[:LENGTH - at]
    angle = (pan + 1) * np.pi / 4
    dry[at:at + len(sound), 0] += sound * np.cos(angle)
    dry[at:at + len(sound), 1] += sound * np.sin(angle)


# (step above the final, beats); None is a breath
ONE = [(10, 4), (12, 1), (11, 1), (10, 3), (8, 2.5), (None, .5)]
TWO = [(12, 3), (13, 1.5), (12, 1.5), (11, 1), (10, 4.4), (None, .6)]
HIGH = [(15, 4), (13, 1), (12, 1), (13, 2), (12, 1), (10, 2.4), (None, .6)]
HOME = [(12, 2), (11, 1), (10, 3), (8, 1.5), (7, .75), (6, .75), (5, 5)]
PLUCK = [(5, 0, 0), (8, 1, 0), (10, 2, 0), (12, 3, 60), (10, 4, 0), (8, 4.5, 0), (7, 5, 40)]
for bar in range(1, BARS - 1):
    grow = min(1, bar / 3) * min(1, (BARS - bar) / 2.5)
    put(drum(.34 * grow), bar * METRE, -.2)
    put(drum(.10 * grow, 'thin'), bar * METRE + .02, .2)
    for at, g, side in ((2, .07, 'thin'), (3, .16, 'low'), (4.5, .05, 'thin'), (5, .09, 'thin'), (5.5, .04, 'thin')):
        put(drum(g * grow, side), bar * METRE + at, .15 if side == 'thin' else -.2)
    for k, (step, at, press) in enumerate(PLUCK):
        if bar % 3 == 2 and k in (1, 5):
            continue
        put(silk(step + (2 if bar % 4 == 2 and k == 3 else 0) - (2 if bar % 4 == 3 and k == 0 else 0), .6 * grow * rng.uniform(.8, 1), press), bar * METRE + at, .45, .02)
        if k == 0:
            put(silk(step - 5, .5 * grow), bar * METRE + at + .04, .4, .01)
for line, bar, g in ((ONE, 2, .8), (TWO, 4, .85), (HIGH, 6, .75), (HOME, 8, .85)):
    b, notes = 0, []
    for step, beats in line:
        if step is not None:
            notes.append((b * BEAT, beats * BEAT, step - 5 + 5))
        b += beats
    put(flute(notes) * g, bar * METRE, -.25, 0)
n = int(2.2 * SR)
t = np.arange(n) / SR
wet = np.zeros_like(dry)
for ch in range(2):  # a wooden hall, open to the water
    ring = sosfilt(butter(1, 2300, 'low', fs=SR, output='sos'), rng.normal(size=n)) * (np.exp(-t * 4.6)) * np.clip((t - .03) / .03, 0, 1)
    wet[:, ch] = fftconvolve(dry[:, ch] * .6 + dry[:, 1 - ch] * .4, ring / np.sqrt((ring ** 2).sum()))[:LENGTH]
mix = sosfilt(butter(1, 40, 'high', fs=SR, output='sos'), dry + .55 * wet, axis=0)
mix[-4 * SR:] *= np.linspace(1, 0, 4 * SR)[:, None] ** 2
mix *= .10 / np.sqrt((mix ** 2).mean())
mix = np.tanh(mix * 1.1) / 1.1
print(f'{LENGTH / SR:.1f} s, peak {abs(mix).max():.2f}')
wavfile.write(sys.argv[1], SR, (mix * 32767).astype(np.int16))
