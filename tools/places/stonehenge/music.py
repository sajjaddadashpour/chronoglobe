"""Soft music for Stonehenge:  python tools/places/stonehenge/music.py out.wav   (needs numpy and scipy)

No tune, scale or instrument of the people who built Stonehenge is known, so this piece is ours. Only the kinds of sound have support: skins and hollow
bones were at hand at every feast, and flutes of bone are known from other prehistoric sites. The tune uses five notes,
our choice, as few as a short pipe with three or four holes would give. Low humming is our addition. Every sound is computed: a breathy pipe, a skin on a wooden frame, voices without words, and the short,
close ring of a circle of stones. It begins and ends in near silence, so that it can be repeated.
"""
import sys

import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, fftconvolve, lfilter, sosfilt

SR = 44100
rng = np.random.default_rng(2500)
SCALE = [0, 204, 316, 702, 884]  # cents above the final
TONIC, BEAT, BARS, METRE = 98., .78, 20, 4
LENGTH = int((BEAT * BARS * METRE + 6) * SR)
dry = np.zeros((LENGTH, 2))


def band(lo, hi, x, order=1):
    return sosfilt(butter(order, [lo, hi], 'band', fs=SR, output='sos'), x)


def pitch(step):
    octave, k = divmod(step, 5)
    return TONIC * 2 ** (octave + SCALE[k] / 1200)


def flute(notes):  # (start, length, step) in seconds: a bone pipe, with much air and a small slide into each note
    n = int((notes[-1][0] + notes[-1][1] + .8) * SR)
    f, level, puff = np.zeros(n), np.zeros(n), np.zeros(n)
    for at, length, step in notes:
        a, b = int(at * SR), int((at + length - .10) * SR)
        f[a:] = np.log2(pitch(step))
        f[a:a + int(.09 * SR)] -= .05
        level[a:b] = rng.uniform(.82, 1)
        puff[a:a + int(.05 * SR)] = 1
    f = lfilter([.0016], [1, -.9984], f - f[0]) + f[0]
    level, puff = lfilter([.00035], [1, -.99965], level), lfilter([.002], [1, -.998], puff)
    t = np.arange(n) / SR
    f = 2 ** (f + (11 * np.sin(2 * np.pi * 4.1 * t) * np.clip(t % 2.6 - .7, 0, 1) + 7 * np.sin(2 * np.pi * .31 * t)) / 1200)
    ph = 2 * np.pi * np.cumsum(f) / SR
    tone = np.sin(ph) + .16 * np.sin(2 * ph) + .07 * np.sin(3 * ph)
    air = rng.normal(size=n)
    return (tone * level + (.16 * level + .4 * puff) * band(700, 5200, air)) * .2


def hum(step, seconds, seed):  # one person, mouth closed
    r = np.random.default_rng(seed)
    n = int(seconds * SR)
    t = np.arange(n) / SR
    drift = lfilter([.00006], [1, -.99994], r.normal(size=n)) * 260
    f = pitch(step) * 2 ** ((r.normal(0, 7) + 12 * np.sin(2 * np.pi * r.uniform(4.4, 5.3) * t + r.uniform(0, 6)) * np.clip(t / 2 - .4, 0, 1) + drift) / 1200)
    ph = 2 * np.pi * np.cumsum(f) / SR
    y = sum(np.sin(k * ph + k) / k ** 1.5 for k in range(1, 9))
    y = band(90, 420, y) + .16 * band(900, 1500, y)
    return y * np.clip(t / 1.3, 0, 1) ** 1.5 * np.clip((seconds - t) / 1.5, 0, 1) ** 1.5 * .055


def skin(loud, low=62):
    t = np.arange(int(1.0 * SR)) / SR
    hit = np.sin(2 * np.pi * (low * t + 1.1 * (1 - np.exp(-t * 24)))) * np.exp(-t * 6.5) + .3 * np.sin(2 * np.pi * low * 1.59 * t) * np.exp(-t * 13)
    return loud * (hit + .22 * band(250, 1400, rng.normal(size=len(t)), 2) * np.exp(-t * 55))


def bones(loud):  # two long bones knocked together
    t = np.arange(int(.16 * SR)) / SR
    return loud * sum(g * np.sin(2 * np.pi * f * t) * np.exp(-t * d) for f, g, d in ((1180, 1, 60), (1870, .6, 80), (2950, .35, 110)))


def put(sound, beat, pan, loose=.014):
    at = max(0, int((beat * BEAT + rng.normal(0, loose)) * SR))
    sound = sound[:LENGTH - at]
    angle = (pan + 1) * np.pi / 4
    dry[at:at + len(sound), 0] += sound * np.cos(angle)
    dry[at:at + len(sound), 1] += sound * np.sin(angle)


# (step above the final, beats); None is a breath
CALL = [(10, 3), (11, 1), (12, 2), (11, 1), (10, 1), (8, 3), (9, 1), (10, 3), (None, 1)]
RISE = [(10, 1), (12, 1), (13, 3), (12, 1), (11, 1), (12, 1), (10, 3), (11, .5), (10, .5), (9, 1), (8, 2), (None, 1)]
HOME = [(8, 2), (9, 1), (10, 1), (11, 2), (10, 1), (8, 1), (10, 5), (None, 3)]
for bar in range(2, BARS - 1):  # a slow walking step
    grow = min(1, (bar - 1) / 5) * min(1, (BARS - bar) / 3)
    for at, g, low in ((0, .46, 60), (1.5, .16, 84), (2, .34, 66), (3.5, .12, 84)):
        put(skin(g * grow, low), bar * METRE + at, -.1)
    if bar % 2 and 5 < bar < BARS - 3:
        put(bones(.045), bar * METRE + 3, .55)
        put(bones(.03), bar * METRE + 3.5, .6)
for i, (bar, steps) in enumerate(((0, (0, 5)), (3, (0, 3, 5)), (6, (0, 3, 7)), (9, (1, 3, 6)), (12, (0, 3, 7)), (15, (0, 3, 5)), (18, (0, 5)))):
    for j, step in enumerate(steps):
        for k in range(3):
            put(hum(step, 3.5 * METRE * BEAT, 100 * i + 10 * j + k), bar * METRE + .1 * k, (-.6, .1, .65)[k] * (.6 + .2 * j), .08)
for line, bar, g in ((CALL, 3, .8), (RISE, 7, .9), (CALL, 11, .7), (HOME, 15, .75)):
    b, notes = 0, []
    for step, beats in line:
        if step is not None:
            notes.append((b * BEAT, beats * BEAT, step))
        b += beats
    put(flute(notes) * g, bar * METRE, .25, 0)
n = int(1.6 * SR)
t = np.arange(n) / SR
wet = np.zeros_like(dry)
for ch in range(2):  # stones close round: a quick, short answer
    ring = sosfilt(butter(1, 2600, 'low', fs=SR, output='sos'), rng.normal(size=n)) * np.exp(-t * 5.2) * np.clip((t - .018) / .02, 0, 1)
    wet[:, ch] = fftconvolve(dry[:, ch] * .6 + dry[:, 1 - ch] * .4, ring / np.sqrt((ring ** 2).sum()))[:LENGTH]
mix = sosfilt(butter(1, 40, 'high', fs=SR, output='sos'), dry + .55 * wet, axis=0)
mix[-4 * SR:] *= np.linspace(1, 0, 4 * SR)[:, None] ** 2
mix *= .10 / np.sqrt((mix ** 2).mean())
mix = np.tanh(mix * 1.1) / 1.1
print(f'{LENGTH / SR:.1f} s, peak {abs(mix).max():.2f}')
wavfile.write(sys.argv[1], SR, (mix * 32767).astype(np.int16))
