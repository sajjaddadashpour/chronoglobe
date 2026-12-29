"""Soft music for Machu Picchu:  python tools/places/machu-picchu/music.py out.wav   (needs numpy and scipy)

No Inca tune was written down in its own time, so this piece is ours. The kinds of sound have support: end-blown flutes, panpipes and small drums of skin are
known from the Andes long before the Inca. The tune uses five notes, a habit of Andean music in later centuries. Two players share the panpipes and take
turns, note by note, as is still done around Lake Titicaca. Every sound is computed: a breathy flute, the pipes, a small drum, a rattle of seeds, and the open
air of a mountain side with one far echo. It begins and ends in near silence, so that it can be repeated.
"""
import sys

import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, fftconvolve, lfilter, sosfilt

SR = 44100
rng = np.random.default_rng(1450)
SCALE = [0, 300, 498, 702, 996]  # cents above the final
TONIC, BEAT, BARS, METRE = 110., .74, 22, 4
LENGTH = int((BEAT * BARS * METRE) * SR)
dry = np.zeros((LENGTH, 2))


def band(lo, hi, x, order=1):
    return sosfilt(butter(order, [lo, hi], 'band', fs=SR, output='sos'), x)


def pitch(step):
    octave, k = divmod(step, 5)
    return TONIC * 2 ** (octave + SCALE[k] / 1200)


def flute(notes):  # (start, length, step) in seconds: a flute of cane, with much air and a small slide into each note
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


def pipe(step, seconds):  # one tube of the panpipes: closed at the foot, so that the odd partials are the strong ones
    n = int((seconds + .25) * SR)
    t = np.arange(n) / SR
    f = pitch(step) * (1 + .012 * np.exp(-t * 30) + .002 * np.sin(2 * np.pi * 4.6 * t))
    ph = 2 * np.pi * np.cumsum(f) / SR
    level = np.clip(t / .035, 0, 1) * np.where(t < seconds, 1, np.exp(-(t - seconds) * 22)) * np.exp(-t * .9)
    air = band(f[-1] * .9, min(9000, f[-1] * 5), rng.normal(size=n))
    return ((np.sin(ph) + .2 * np.sin(3 * ph) + .05 * np.sin(5 * ph)) + (.16 + .7 * np.exp(-t * 26)) * air) * level * .13


def skin(loud, low=62):
    t = np.arange(int(1.0 * SR)) / SR
    hit = np.sin(2 * np.pi * (low * t + 1.1 * (1 - np.exp(-t * 24)))) * np.exp(-t * 6.5) + .3 * np.sin(2 * np.pi * low * 1.59 * t) * np.exp(-t * 13)
    return loud * (hit + .22 * band(250, 1400, rng.normal(size=len(t)), 2) * np.exp(-t * 55))


def seeds(loud):  # a string of dry seed pods, shaken once
    n = int(.22 * SR)
    t = np.arange(n) / SR
    grains = (rng.random(n) < .012) * rng.normal(size=n)
    return loud * band(2400, 7800, grains, 2) * np.exp(-t * 15) * 6


def put(sound, beat, pan, loose=.014):
    at = max(0, int((beat * BEAT + rng.normal(0, loose)) * SR))
    sound = sound[:LENGTH - at]
    angle = (pan + 1) * np.pi / 4
    dry[at:at + len(sound), 0] += sound * np.cos(angle)
    dry[at:at + len(sound), 1] += sound * np.sin(angle)


# (step above the final, beats); None is a breath
CALL = [(10, 2), (12, 1), (13, 1), (12, 3), (11, 1), (10, 2), (9, 1), (8, 1), (10, 3), (None, 1)]
RISE = [(12, 1), (13, 1), (15, 3), (14, 1), (13, 2), (12, 1), (11, 1), (12, 1), (13, 1), (12, 3), (None, 1)]
HOME = [(13, 2), (12, 1), (11, 1), (10, 2), (9, 1), (8, 1), (10, 1), (8, .5), (7, .5), (5, 5), (None, 1)]
ROUND = [5, 7, 8, 10, 8, 7, 5, 3]  # the pipes, turn by turn
for bar in range(1, BARS - 2):  # a small drum, at the pace of somebody who climbs
    grow = min(1, bar / 5) * min(1, (BARS - 1 - bar) / 3)
    for at, g, low in ((0, .3, 78), (1.5, .1, 104), (2, .2, 84), (3, .08, 104)):
        put(skin(g * grow, low), bar * METRE + at, -.15)
    if bar % 2 and 4 < bar < BARS - 4:
        put(seeds(.05), bar * METRE + 2, .5)
        put(seeds(.03), bar * METRE + 2.5, .55)
for bar in (*range(2, 7), *range(10, 14), *range(17, 20)):  # one player on the left, the other on the right
    for k, step in enumerate(ROUND):
        put(pipe(step + (bar % 4 == 3) * (k % 4 == 1), BEAT * .46) * (.62 if k % 2 else .75), bar * METRE + k * .5, .6 if k % 2 else -.6, .01)
for line, bar, g in ((CALL, 4, .8), (RISE, 8, .85), (CALL, 12, .7), (HOME, 16, .8)):
    b, notes = 0, []
    for step, beats in line:
        if step is not None:
            notes.append((b * BEAT, beats * BEAT, step - 5))
        b += beats
    put(flute(notes) * g, bar * METRE, .1, 0)
n = int(2.2 * SR)
t = np.arange(n) / SR
wet = np.zeros_like(dry)
for ch in range(2):  # open air, and the mountain across the gorge answers once
    ring = sosfilt(butter(1, 2300, 'low', fs=SR, output='sos'), rng.normal(size=n)) * (np.exp(-t * 4.6) + .5 * np.exp(-abs(t - .92 - .05 * ch) * 14)) * np.clip((t - .03) / .03, 0, 1)
    wet[:, ch] = fftconvolve(dry[:, ch] * .6 + dry[:, 1 - ch] * .4, ring / np.sqrt((ring ** 2).sum()))[:LENGTH]
mix = sosfilt(butter(1, 40, 'high', fs=SR, output='sos'), dry + .55 * wet, axis=0)
mix[-4 * SR:] *= np.linspace(1, 0, 4 * SR)[:, None] ** 2
mix *= .10 / np.sqrt((mix ** 2).mean())
mix = np.tanh(mix * 1.1) / 1.1
print(f'{LENGTH / SR:.1f} s, peak {abs(mix).max():.2f}')
wavfile.write(sys.argv[1], SR, (mix * 32767).astype(np.int16))
