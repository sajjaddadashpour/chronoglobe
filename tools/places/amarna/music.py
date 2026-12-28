"""Soft music for the house of Nakht:  python tools/places/amarna/music.py out.wav   (needs numpy and scipy)

No tune, scale or tuning of the time is known to us, so this piece is ours. From evidence comes only the choice of
instruments: a painting from the tomb of Nebamun at Thebes, about 1350 BCE, shows a lute and double pipes; the harp is older
still in Egypt. The five-note scale is our choice. Every sound is computed here: plucked strings (Karplus and Strong), two
reed pipes, and the ring of a plastered hall. It begins and ends in near silence, so that it can be repeated.
"""
import sys

import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, fftconvolve, lfilter, sosfilt

SR = 44100
rng = np.random.default_rng(1340)
SCALE = [0, 204, 498, 702, 906]  # cents above the final: five notes, no half steps
TONIC, BEAT, BARS, METRE = 130.81, .74, 20, 4
LENGTH = int((BEAT * BARS * METRE + 4.5) * SR)
dry = np.zeros((LENGTH, 2))


def pitch(step):
    octave, k = divmod(step, 5)
    return TONIC * 2 ** (octave + SCALE[k] / 1200)


def pluck(f, seconds, soft, where, hold):
    """One string: a burst of noise that runs round a delay line and loses its edge as it goes."""
    f *= 2 ** (rng.normal(0, 2.5) / 1200)
    n, period = int(seconds * SR), SR / f
    whole = int(period - .5)
    rest = period - .5 - whole
    burst = lfilter([1 - soft], [1, -soft], rng.uniform(-1, 1, whole))
    burst -= np.roll(burst, int(whole * where))
    x = np.zeros(n)
    x[:whole] = burst / abs(burst).max()
    loss, c = .5 ** (period / SR / (hold * (220 / f) ** .5)), (1 - rest) / (1 + rest)
    a = np.zeros(whole + 3)
    a[0], a[1] = 1, c
    a[whole:whole + 3] -= loss * .5 * np.array([c, 1 + c, 1])
    y = lfilter([1, c], a, x)
    y[-2000:] *= np.linspace(1, 0, 2000)
    return y


def body(s, bands):
    return .5 * s + sum(g * sosfilt(butter(2, [lo, hi], 'band', fs=SR, output='sos'), s) for lo, hi, g in bands)


def harp(step, loud):
    return loud * body(pluck(pitch(step), 5, .8 - .2 * loud, .24, 1.6), ((90, 180, .9), (230, 420, .7)))


def lute(step, loud):  # a small skin-covered body: short, dry and a little nasal
    return loud * body(pluck(pitch(step), 1.6, .55, .11, .42), ((280, 520, .9), (800, 1500, .6)))


def pipes(notes):
    """Two reed pipes in one mouth: one plays the line, the other holds the final. notes: (start, length, step) in seconds."""
    n = int((notes[-1][0] + notes[-1][1] + .4) * SR)
    f, level = np.zeros(n), np.zeros(n)
    for at, length, step in notes:
        f[int(at * SR):] = np.log2(pitch(step))
        level[int(at * SR):int((at + length - .05) * SR)] = 1
    f = lfilter([.0012], [1, -.9988], f - f[0]) + f[0]
    level = lfilter([.0004], [1, -.9996], level)
    t = np.arange(n) / SR
    f = 2 ** (f + (7 * np.sin(2 * np.pi * 4.7 * t) + 3 * np.sin(2 * np.pi * .31 * t)) / 1200)
    tone = sum(np.sin(k * 2 * np.pi * np.cumsum(q) / SR) * g / k ** .9 for q, g in ((f, 1), (f * 1.003, .5), (np.full(n, pitch(5)), .45)) for k in (1, 2, 3, 5, 7))
    air = sosfilt(butter(1, [700, 3000], 'band', fs=SR, output='sos'), rng.normal(size=n))
    return sosfilt(butter(2, 1900, 'low', fs=SR, output='sos'), tone + .15 * air) * level * .3


def put(sound, beat, pan, loose=.012):
    at = max(0, int((beat * BEAT + rng.normal(0, loose)) * SR))
    sound = sound[:LENGTH - at]
    angle = (pan + 1) * np.pi / 4
    dry[at:at + len(sound), 0] += sound * np.cos(angle)
    dry[at:at + len(sound), 1] += sound * np.sin(angle)


# (step above the final, beats); None is a breath
CALL = [(5, 1.5), (7, .5), (8, 2), (7, 1), (6, 1), (5, 2), (6, 1), (7, 1), (5, 1), (3, 1), (5, 3), (None, 1)]
REPLY = [(3, 1), (5, 1), (6, 1.5), (5, .5), (3, 1), (2, 1), (3, 2), (5, 1), (3, .5), (2, .5), (1, 1), (2, 1), (0, 3), (None, 1)]

for beat, step, g in ((0, -5, .5), (1, 0, .4), (2, 3, .4), (3.5, 5, .4), (4, -2, .45), (5, 2, .35), (6, 3, .4), (8, -5, .5), (9, 0, .4), (10, 2, .35), (11, 3, .3), (12, 0, .45), (14, -2, .35)):
    put(harp(step, g), beat, -.25, .02)
for bar, root in enumerate((0, 0, 3, 0, 0, -2, -2, 0, 0, 0, 3, 0, 0), 4):
    for at, step, g in ((0, root - 5, .5), (1, root, .26), (2, root + 2, .3), (3, root, .22)):
        put(harp(step, g), bar * METRE + at, -.3)
for line, bar, who in ((CALL, 4, 'lute'), (REPLY, 8, 'lute'), (CALL, 12, 'both')):
    b = bar * METRE
    for step, beats in line:
        if step is not None:
            put(lute(step, .5), b, .3)
            if beats >= 1.5:  # the lute cannot hold a note, so it repeats it
                put(lute(step, .26), b + beats - .5, .3)
        b += beats
    if who == 'both':
        b, notes = 0, []
        for step, beats in line:
            if step is not None:
                notes.append((b * BEAT, beats * BEAT, step))
            b += beats
        put(.17 * pipes(notes), bar * METRE, .1, 0)
for beat, step, g in ((66, 3, .36), (67, 2, .32), (68, 0, .42), (70, -2, .34), (72, -5, .45), (73, 0, .3), (74.2, 3, .24)):
    put(harp(step, g), beat, -.25, .02)

n = int(2.6 * SR)
t = np.arange(n) / SR
wet = np.zeros_like(dry)
for ch in range(2):
    ring = sosfilt(butter(1, 2400, 'low', fs=SR, output='sos'), rng.normal(size=n)) * np.exp(-t * 3) * np.clip(t / .015, 0, 1)
    wet[:, ch] = fftconvolve(dry[:, ch] * .7 + dry[:, 1 - ch] * .3, ring / np.sqrt((ring ** 2).sum()))[:LENGTH]
mix = sosfilt(butter(1, 45, 'high', fs=SR, output='sos'), dry + .42 * wet, axis=0)
mix[-4 * SR:] *= np.linspace(1, 0, 4 * SR)[:, None] ** 2
mix *= .10 / np.sqrt((mix ** 2).mean())
mix = np.tanh(mix * 1.1) / 1.1
print(f'{LENGTH / SR:.1f} s, peak {abs(mix).max():.2f}')
wavfile.write(sys.argv[1], SR, (mix * 32767).astype(np.int16))
