"""Soft music for Ayutthaya:  python tools/places/ayutthaya/music.py out.wav   (needs numpy and scipy)

The piece is ours; no old tune is copied. It follows the manner of the ensembles of Siam: a scale of seven nearly equal steps, of which a tune uses five; a circle
of small gongs that strikes the bones of the tune; a xylophone of bamboo bars that runs between them in eighths; a quiet flute of bamboo; a pair of small cymbals that
rings open and shut and keeps the time; a great gong at the end of each round. La Loubere printed a Siamese song in 1691, but we could not read its notes, so none of it is here.
Every sound is computed. It begins and ends in near silence, so that it can be repeated.
"""
import sys

import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, fftconvolve, lfilter, sosfilt

SR = 44100
rng = np.random.default_rng(1685)
USED = [0, 1, 2, 4, 5]  # which of the seven steps the tune uses
TONIC, BEAT, BARS, METRE = 196.0, .78, 24, 4
LENGTH = int(BEAT * BARS * METRE * SR)
dry = np.zeros((LENGTH, 2))


def band(lo, hi, x, order=1):
    return sosfilt(butter(order, [lo, hi], 'band', fs=SR, output='sos'), x)


def pitch(step):  # an octave cut into seven equal steps
    octave, k = divmod(step, 5)
    return TONIC * 2 ** (octave + USED[k] / 7)


def put(sound, beat, pan=0., loose=.007):
    at = max(0, int((beat * BEAT + rng.normal(0, loose)) * SR))
    sound = sound[:LENGTH - at]
    angle = (pan + 1) * np.pi / 4
    dry[at:at + len(sound)] += sound[:, None] * [np.cos(angle), np.sin(angle)]


def bar(step, loud):  # a bar of bamboo, struck with a soft mallet: short and round
    t = np.arange(int(.9 * SR)) / SR
    f = pitch(step)
    v = np.sin(2 * np.pi * f * t) * np.exp(-t * 7) + .22 * np.sin(2 * np.pi * f * 3.9 * t) * np.exp(-t * 26) + .06 * np.sin(2 * np.pi * f * 9.2 * t) * np.exp(-t * 60)
    return loud * (v * np.clip(t / .003, 0, 1) + .05 * band(400, 1600, rng.normal(size=len(t))) * np.exp(-t * 90))


def gong(step, loud):  # a small gong with a boss, tuned with wax
    t = np.arange(int(3.0 * SR)) / SR
    f = pitch(step)
    v = sum(w * np.sin(2 * np.pi * f * r * t + i) * np.exp(-t * d) for i, (r, w, d) in enumerate(((1, 1, 1.5), (1.004, .5, 1.3), (2.01, .34, 2.6), (2.74, .12, 4), (4.1, .07, 7))))
    return loud * v * np.clip(t / .004, 0, 1)


def cymbals(open_, loud):
    t = np.arange(int((2.2 if open_ else .25) * SR)) / SR
    v = sum(w * np.sin(2 * np.pi * f * t + f) for f, w in ((2630, 1), (2641, .8), (5190, .4), (7440, .2)))
    return loud * v * np.exp(-t * (2.4 if open_ else 30)) * np.clip(t / .002, 0, 1)


def great(loud):
    t = np.arange(int(5.5 * SR)) / SR
    return loud * sum(w * np.sin(2 * np.pi * f * t) * np.exp(-t * d) for f, w, d in ((73, 1, .8), (73.7, .7, .7), (146.8, .35, 1.3), (219, .1, 2))) * np.clip(t / .02, 0, 1)


def flute(notes):  # blown straight at the end: soft, sliding, with a slow waver
    n = int((notes[-1][0] + notes[-1][1] + .9) * SR)
    f, level = np.zeros(n), np.zeros(n)
    for at, length, step in notes:
        a, b = int(at * SR), int((at + length - .08) * SR)
        f[a:] = np.log2(pitch(step))
        f[a:a + int(.10 * SR)] -= .07
        level[a:b] = np.interp(np.arange(b - a) / SR, (0, .3, length), (.6, 1, .6))
    f = lfilter([.0006], [1, -.9994], f - f[0]) + f[0]
    level = lfilter([.0004], [1, -.9996], level)
    t = np.arange(n) / SR
    ph = 2 * np.pi * np.cumsum(2 ** (f + 11 * np.sin(2 * np.pi * 4.6 * t) * np.clip(level - .5, 0, 1) / 1200)) / SR
    return (np.sin(ph) + .16 * np.sin(2 * ph) + .07 * np.sin(3 * ph) + .07 * band(700, 4200, rng.normal(size=n))) * level * .16


# the bones of the tune: one note to each half bar; the weight falls on the last beat of a phrase
BONES = [5, 7, 8, 7, 6, 5, 3, 5, 8, 10, 9, 8, 7, 6, 7, 5, 5, 3, 5, 6, 8, 7, 6, 5, 10, 9, 8, 10, 8, 7, 6, 8, 7, 8, 6, 5, 6, 3, 5, 5, 8, 7, 6, 5, 3, 6, 5, 5]
for half, step in enumerate(BONES[:BARS * 2 - 3]):
    beat = half * 2 + 2
    grow = min(1, (half + 2) / 8) * min(1, (BARS * 2 - half) / 9)
    put(gong(step, .20 * grow), beat, -.3)
    if half % 4 == 3:
        put(gong(step - 5, .14 * grow), beat, -.4)
    if half % 2:
        put(cymbals(half % 4 == 1, .016 * grow), beat, .35, .003)
    if half % 8 == 7:
        put(great(.34 * grow), beat, 0)
    if 6 <= half < BARS * 2 - 8:  # the xylophone runs to the next bone in octaves, and arrives with it
        goal, at = BONES[half + 1], step
        for i in range(4):
            left = 4 - i
            at = at if i == 0 else at + int(np.sign(goal - at) or rng.choice([-1, 1])) if abs(goal - at) >= left - 1 or rng.random() < .55 else at + int(rng.choice([-1, 1]))
            if i and rng.random() < .22:
                continue
            put(bar(at + 5, .085 * grow * (1.1 if i == 0 else .8)), beat + i * .5, .2)
            put(bar(at, .065 * grow), beat + i * .5, .1)
for start, line in ((18, [(8, 3), (7, 1), (6, 2), (5, 2), (6, 1), (8, 1), (7, 4)]), (42, [(10, 2), (11, 1), (10, 1), (8, 3), (7, 1), (8, 2), (6, 2), (5, 4)]), (66, [(8, 2), (7, 2), (6, 1), (5, 1), (3, 2), (5, 5)])):
    b, notes = 0, []
    for step, beats in line:
        notes.append((b * BEAT, beats * BEAT, step))
        b += beats
    put(flute(notes), start, -.1, 0)
n = int(2.4 * SR)
t = np.arange(n) / SR
wet = np.zeros_like(dry)
for ch in range(2):  # an open pavilion beside water
    ring = sosfilt(butter(1, 2600, 'low', fs=SR, output='sos'), rng.normal(size=n)) * np.exp(-t * 3.4) * np.clip((t - .02) / .02, 0, 1)
    wet[:, ch] = fftconvolve(dry[:, ch] * .6 + dry[:, 1 - ch] * .4, ring / np.sqrt((ring ** 2).sum()))[:LENGTH]
mix = sosfilt(butter(1, 40, 'high', fs=SR, output='sos'), dry + .42 * wet, axis=0)
mix[-4 * SR:] *= np.linspace(1, 0, 4 * SR)[:, None] ** 2
mix *= .10 / np.sqrt((mix ** 2).mean())
mix = np.tanh(mix * 1.1) / 1.1
print(f'{LENGTH / SR:.1f} s, peak {abs(mix).max():.2f}')
wavfile.write(sys.argv[1], SR, (mix * 32767).astype(np.int16))
