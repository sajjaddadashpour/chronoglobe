"""Soft music for Carthage:  python3 tools/places/carthage/music.py out.wav   (needs numpy and scipy)

No Punic tune, scale or tuning is known, so this piece is ours. From evidence comes only this: clay figures and carved ivories of the
Phoenician and Punic world show women with round hand drums, double pipes and lyres. The scale is our choice, a seven-note one, and so is
the tune, a slow rowing song. Every sound is computed: plucked strings (Karplus and Strong), two reeds of which one holds a low note, a
skin, and the ring of a stone hall by the water. It begins and ends in near silence, so that it can be repeated.
"""
import sys

import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, fftconvolve, lfilter, sosfilt

SR = 44100
rng = np.random.default_rng(146)
SCALE = [0, 182, 294, 498, 702, 884, 996]  # cents above the final
TONIC, BEAT, BARS, METRE = 130.81, .74, 18, 4
LENGTH = int((BEAT * BARS * METRE + 6) * SR)
dry = np.zeros((LENGTH, 2))


def pitch(step):
    octave, k = divmod(step, 7)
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
    tone = np.sin(ph) + .32 * np.sin(2 * ph) + .20 * np.sin(3 * ph) + .05 * np.sin(5 * ph)
    air = sosfilt(butter(1, [900, 4200], 'band', fs=SR, output='sos'), rng.normal(size=n))
    return (tone + .22 * air) * level * .22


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
CALL = [(7, 3), (8, .5), (7, .5), (6, 2), (4, 2), (5, 1.5), (6, .5), (4, 2), (3, 3), (None, 1)]
REPLY = [(4, 2), (3, 1), (2, 1), (3, 2), (1, 2), (2, 1), (3, .5), (2, .5), (1, 2), (0, 5), (None, 1)]
for bar in range(1, BARS - 1):  # the lyre pulls and rests, like oars
    root = (0, 0, 3, 0, 4, 3, 1, 0)[bar % 8]
    for at, step, g in ((0, root - 7, .50), (1, root, .30), (1.5, root + 2, .22), (2, root + 4, .28), (3, root + 2, .22)):
        put(lyre(step, g), bar * METRE + at, -.3)
    if 3 <= bar < BARS - 2:
        for at, g, low in ((0, .30, 78), (2, .15, 96), (3, .08, 124), (3.5, .08, 124)):
            put(skin(g, low), bar * METRE + at, .05)
for line, bar in ((CALL, 4), (REPLY, 8), (CALL[:7], 12)):
    b, notes = 0, []
    for step, beats in line:
        if step is not None:
            notes.append((b * BEAT, beats * BEAT, step))
        b += beats
    put(pipe(notes) * (.75 if bar < 12 else .55), bar * METRE, .3, 0)
    put(pipe([(0, (b - 1) * BEAT, 0)]) * .22, bar * METRE, .38, 0)  # the second reed holds its note
for beat, step, g in ((0, -7, .4), (2, 0, .3), (3, 4, .3), (BARS * METRE - 4, 4, .3), (BARS * METRE - 3, 2, .26), (BARS * METRE - 2, 1, .26), (BARS * METRE, -7, .4)):
    put(lyre(step, g), beat, -.2, .02)
n = int(3.4 * SR)
t = np.arange(n) / SR
wet = np.zeros_like(dry)
for ch in range(2):  # a stone hall answers
    ring = sosfilt(butter(1, 1900, 'low', fs=SR, output='sos'), rng.normal(size=n)) * np.exp(-t * 2.9) * np.clip((t - .035) / .03, 0, 1)
    wet[:, ch] = fftconvolve(dry[:, ch] * .6 + dry[:, 1 - ch] * .4, ring / np.sqrt((ring ** 2).sum()))[:LENGTH]
mix = sosfilt(butter(1, 45, 'high', fs=SR, output='sos'), dry + .5 * wet, axis=0)
mix[-4 * SR:] *= np.linspace(1, 0, 4 * SR)[:, None] ** 2
mix *= .10 / np.sqrt((mix ** 2).mean())
mix = np.tanh(mix * 1.1) / 1.1
print(f'{LENGTH / SR:.1f} s, peak {abs(mix).max():.2f}')
wavfile.write(sys.argv[1], SR, (mix * 32767).astype(np.int16))
