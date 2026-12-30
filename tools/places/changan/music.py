"""Soft music for Chang'an:  python3 tools/places/changan/music.py out.wav   (needs numpy and scipy)

This piece is ours, not a Tang tune. From evidence comes only this: Tang paintings, tomb figures and poems show the four-stringed lute (pipa)
played with a plectrum, the flute, the harp and the small drum, and music of five notes to the octave, much of it learned from Central Asia.
The tune is our own, slow and open. Every sound is computed: plucked strings (Karplus and Strong), a flute with much breath in it, a skin,
and the ring of a hall. It begins and ends in near silence, so that it can be repeated.
"""
import sys

import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, fftconvolve, lfilter, sosfilt

SR = 44100
rng = np.random.default_rng(677)
SCALE = [0, 204, 408, 702, 906]  # cents above the final
TONIC, BEAT, BARS, METRE = 146.83, .92, 17, 4
LENGTH = int((BEAT * BARS * METRE + 6) * SR)
dry = np.zeros((LENGTH, 2))


def pitch(step):
    octave, k = divmod(step, 5)
    return TONIC * 2 ** (octave + SCALE[k] / 1200)


def lyre(step, loud, seconds=4.):
    f = pitch(step) * 2 ** (rng.normal(0, 2.5) / 1200)
    n, period = int(seconds * SR), SR / f
    whole = int(period - .5)
    c = (1 - (period - .5 - whole)) / (1 + (period - .5 - whole))
    soft = .78 - .25 * loud
    burst = lfilter([1 - soft], [1, -soft], rng.uniform(-1, 1, whole))
    burst -= np.roll(burst, int(whole * .2))
    x = np.zeros(n)
    x[:whole] = burst / abs(burst).max()
    loss = .5 ** (period / SR / (1.1 * (220 / f) ** .5))
    a = np.zeros(whole + 3)
    a[0], a[1] = 1, c
    a[whole:whole + 3] -= loss * .5 * np.array([c, 1 + c, 1])
    y = lfilter([1, c], a, x)
    y[-2000:] *= np.linspace(1, 0, 2000)
    return loud * (.5 * y + sum(g * sosfilt(butter(2, [lo, hi], 'band', fs=SR, output='sos'), y) for lo, hi, g in ((130, 260, .8), (420, 800, .7))))


def pipe(notes):  # (start, length, step) in seconds
    n = int((notes[-1][0] + notes[-1][1] + .6) * SR)
    f, level = np.zeros(n), np.zeros(n)
    for at, length, step in notes:
        f[int(at * SR):] = np.log2(pitch(step))
        level[int(at * SR):int((at + length - .07) * SR)] = 1
    f = lfilter([.0010], [1, -.9990], f - f[0]) + f[0]
    level = lfilter([.0003], [1, -.9997], level)
    t = np.arange(n) / SR
    f = 2 ** (f + (9 * np.sin(2 * np.pi * 4.4 * t) * np.clip(t % 3 - .6, 0, 1) + 4 * np.sin(2 * np.pi * .27 * t)) / 1200)
    ph = 2 * np.pi * np.cumsum(f) / SR
    tone = np.sin(ph) + .20 * np.sin(2 * ph) + .06 * np.sin(3 * ph)
    air = sosfilt(butter(1, [900, 4200], 'band', fs=SR, output='sos'), rng.normal(size=n))
    return (tone + (.34 * air)) * level * .22


def skin(loud, low=78):
    t = np.arange(int(.7 * SR)) / SR
    hit = np.sin(2 * np.pi * (low * t + 6 * (1 - np.exp(-t * 26)) / 26 * 4)) * np.exp(-t * 9)
    return loud * (hit + .25 * sosfilt(butter(2, [300, 1200], 'band', fs=SR, output='sos'), rng.normal(size=len(t))) * np.exp(-t * 60))


def put(sound, beat, pan, loose=.012):
    at = max(0, int((beat * BEAT + rng.normal(0, loose)) * SR))
    sound = sound[:LENGTH - at]
    angle = (pan + 1) * np.pi / 4
    dry[at:at + len(sound), 0] += sound * np.cos(angle)
    dry[at:at + len(sound), 1] += sound * np.sin(angle)


# (step above the final, beats); None is a breath
CALL = [(5, 2), (7, 1), (6, 3), (None, .5), (5, .5), (4, 1), (5, 1), (3, 3), (None, 2)]
REPLY = [(4, 1.5), (5, .5), (6, 2), (5, 1), (4, 1), (3, 1), (2, 3), (None, 1), (1, .5), (2, .5), (0, 4), (None, 1)]
for bar in range(1, BARS - 1):  # the lute: a low string, an open fifth, and now and then a run that quickens on one note
    root = (0, 0, 2, 1, 3, 3, 1, 0)[bar % 8]
    for at, step, g in ((0, root - 5, .46), (1, root, .30), (1.5, root + 3, .20), (2.5, root + 2, .26)):
        put(lyre(step, g), bar * METRE + at, -.3, .02)
    if bar % 4 == 3:
        b, gap = 3., .34
        while b < 4.4:
            put(lyre(root + 5, .07 + .10 * (b - 3)), bar * METRE + b, -.22, .006)
            b, gap = b + gap, max(.09, gap * .82)
    if 4 <= bar < BARS - 2 and bar % 2 == 0:
        for at, g, low in ((0, .20, 92), (3, .09, 128)):
            put(skin(g, low), bar * METRE + at, .05)
for line, bar, loud in ((CALL, 3, .8), (REPLY, 7, .75), (CALL[:4], 13, .5)):
    b, notes = 0, []
    for step, beats in line:
        if step is not None:
            notes.append((b * BEAT, beats * BEAT, step + 5))
        b += beats
    put(pipe(notes) * loud, bar * METRE, .3, 0)
for beat, step, g in ((0, -5, .38), (2, 0, .28), (3, 3, .26), (BARS * METRE - 4, 5, .26), (BARS * METRE - 3, 3, .24), (BARS * METRE - 1.5, 2, .24), (BARS * METRE, -5, .4)):
    put(lyre(step, g), beat, -.2, .02)
n = int(3.4 * SR)
t = np.arange(n) / SR
wet = np.zeros_like(dry)
for ch in range(2):  # a hall answers
    ring = sosfilt(butter(1, 1900, 'low', fs=SR, output='sos'), rng.normal(size=n)) * np.exp(-t * 2.9) * np.clip((t - .035) / .03, 0, 1)
    wet[:, ch] = fftconvolve(dry[:, ch] * .6 + dry[:, 1 - ch] * .4, ring / np.sqrt((ring ** 2).sum()))[:LENGTH]
mix = sosfilt(butter(1, 45, 'high', fs=SR, output='sos'), dry + .5 * wet, axis=0)
mix[-4 * SR:] *= np.linspace(1, 0, 4 * SR)[:, None] ** 2
mix *= .10 / np.sqrt((mix ** 2).mean())
mix = np.tanh(mix * 1.1) / 1.1
print(f'{LENGTH / SR:.1f} s, peak {abs(mix).max():.2f}')
wavfile.write(sys.argv[1], SR, (mix * 32767).astype(np.int16))
