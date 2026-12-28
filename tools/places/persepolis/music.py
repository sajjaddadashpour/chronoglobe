"""Soft music for the courts of Persepolis:  python tools/places/persepolis/music.py out.wav [hall]   (needs numpy and scipy)

No tune, scale or notation of the Achaemenids survives, so this piece is ours. What it takes from evidence is the kind of
music: harps that lead and one melody that several instruments play in their own way, as Lawergren reads the Elamite
court scenes (Encyclopaedia Iranica, "Music History i"), with a pipe and a very soft drum. The scale is Shur, a mode of
classical Persian music. It is much younger than Persepolis; we chose it so that the piece sounds Persian to us today.
Every sound is computed here: plucked strings (Karplus and Strong), breath and pipe, drum skin, and the ring of a hall.
It begins and ends in near silence, so that it can be repeated.
"""
import sys

import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, fftconvolve, lfilter, sosfilt

SR = 44100
rng = np.random.default_rng(475)
SHUR = [0, 137, 294, 498, 702, 792, 996]  # cents above the final; the second step is the neutral tone that makes the mode
TONIC = 146.83
HALL = 'hall' in sys.argv  # a second piece, for the rooms of the palaces: one harp, slow, in a longer ring
BEAT, BARS, METRE = (.82, 13, 6) if HALL else (.64, 22, 6)
LENGTH = int((BEAT * BARS * METRE + 3.5) * SR)


def pitch(step, bend=0):
    octave, k = divmod(step, 7)
    return TONIC * 2 ** (octave + (SHUR[k] + bend) / 1200)


def pluck(f, seconds, soft=.5, where=.23):
    """One harp string: a burst of noise that runs round a delay line and loses its edge as it goes."""
    f *= 2 ** (rng.normal(0, 2.5) / 1200)
    n = int(seconds * SR)
    period = SR / f
    whole = int(period - .5)
    rest = period - .5 - whole
    burst = rng.uniform(-1, 1, whole)
    burst = lfilter([1 - soft], [1, -soft], burst)
    burst -= np.roll(burst, int(whole * where))  # the finger's place on the string
    burst /= abs(burst).max()
    x = np.zeros(n)
    x[:whole] = burst
    loss = .5 ** (period / SR / (1.5 * (220 / f) ** .5) )  # how much is left after one round
    a = np.zeros(whole + 3)  # the loop: average of two samples, tuned by a fraction of a sample
    c = (1 - rest) / (1 + rest)
    # y[n] = x + loss * H(z) z^-whole y, H = .5(1+z^-1) * (c+z^-1)/(1+c z^-1)
    a[0], a[1] = 1, c
    h = loss * .5 * np.array([c, 1 + c, 1])
    a[whole:whole + 3] -= h
    y = lfilter([1, c], a, x)
    y[-2000:] *= np.linspace(1, 0, 2000)
    return y


BODY = [(butter(2, [lo, hi], 'band', fs=SR, output='sos'), g) for lo, hi, g in ((95, 180, .9), (230, 420, .8), (600, 1100, .45))]


def harp(f, loud, seconds=4.5):
    s = pluck(f, seconds, .78 - .25 * loud)
    s = s + .5 * pluck(f * 1.0012, seconds, .75)
    return loud * (.55 * s + sum(g * sosfilt(b, s) for b, g in BODY))


def pipe(notes):
    """A breathy pipe that plays a whole phrase in one breath. notes: (seconds from the start, length, step, ornament)."""
    total = notes[-1][0] + notes[-1][1] + .5
    n = int(total * SR)
    t = np.arange(n) / SR
    cents, level = np.zeros(n), np.zeros(n)
    base = 1200 * np.log2(pitch(notes[0][2]) / TONIC)
    cents[:] = base
    for at, length, step, orn in notes:
        i, j = int(at * SR), min(n, int((at + length) * SR))
        goal = 1200 * np.log2(pitch(step) / TONIC)
        cents[i:] = goal
        if orn == 't':  # the quick throat-like turns of Persian singing
            above = 1200 * np.log2(pitch(step + 1) / TONIC)
            for k in range(3):
                p = i + int((.10 + .19 * k) * SR)
                cents[p:p + int(.075 * SR)] = above
        if orn == 'm':
            cents[i:i + int(.09 * SR)] = 1200 * np.log2(pitch(step + 1) / TONIC)
        if orn == 'u':
            m = int(.22 * SR)
            cents[i:i + m] = goal - 110
        level[i:j] = .75 + .25 * np.sin(np.pi * np.linspace(0, 1, j - i)) ** .7
        level[i:i + int(.03 * SR)] *= .7
    glide = np.exp(-1 / (.022 * SR))
    cents = lfilter([1 - glide], [1, -glide], cents - base) + base
    swell = np.exp(-1 / (.07 * SR))
    level = lfilter([1 - swell], [1, -swell], level)
    slow = lfilter([1 - .9997], [1, -.9997], rng.normal(size=n)) * 60
    held = np.zeros(n)
    for at, length, *_ in notes:
        i, j = int(at * SR), min(n, int((at + length) * SR))
        held[i:j] = np.clip((t[i:j] - at - .35) / .6, 0, 1)
    shake = np.sin(2 * np.pi * np.cumsum(4.6 + .35 * slow) / SR) * held
    f = TONIC * 2 ** ((cents + 13 * shake + 5 * slow) / 1200)
    phase = 2 * np.pi * np.cumsum(f) / SR
    air = rng.normal(size=n)
    breath = sosfilt(butter(1, [500, 3200], 'band', fs=SR, output='sos'), air)
    rough = 1 + .10 * lfilter([.02], [1, -.98], air) * 5
    tone = sum(g * level ** p * np.sin(k * phase + q) for k, g, p, q in ((1, 1, 1, 0), (2, .34, 1.5, .6), (3, .20, 2, 1.1), (4, .07, 2.5, .2), (5, .035, 3, 2)))
    return (tone * rough * (1 + .10 * shake) + .10 * breath * (level ** .7) * (1 + .5 * shake)) * level ** .3 * .5


def drum(deep, loud):
    n = int(1.1 * SR)
    t = np.arange(n) / SR
    if deep:
        s = np.sin(2 * np.pi * (72 * t + 1.1 * (1 - np.exp(-t * 26)))) * np.exp(-t * 6.5) + .35 * np.sin(2 * np.pi * 131 * t) * np.exp(-t * 12)
    else:
        s = .35 * np.sin(2 * np.pi * 262 * t) * np.exp(-t * 32)
        s += .5 * sosfilt(butter(1, [900, 2600], 'band', fs=SR, output='sos'), rng.normal(size=n)) * np.exp(-t * 60)
    s[:60] *= np.linspace(0, 1, 60)
    return loud * s


dry = np.zeros((LENGTH, 2))


def put(sound, beat, pan, loose=.012):
    """Lay a sound into the piece, at a beat counted from the start."""
    at = int((beat * BEAT + rng.normal(0, loose)) * SR)
    at = max(0, at)
    sound = sound[:LENGTH - at]
    k = slice(at, at + len(sound))
    angle = (pan + 1) * np.pi / 4
    dry[k, 0] += sound * np.cos(angle)
    dry[k, 1] += sound * np.sin(angle)


# The melody, in bars of six slow beats: (step above the final, beats, ornament). None is a breath.
FIRST = [(4, 3, 'u'), (3, 1, ''), (4, 1, 'm'), (3, 1, ''), (2, 3, 't'), (1, 1, ''), (2, 1, ''), (3, 1, ''), (2, 1.5, 'm'), (1, 1.5, ''), (0, 5, 't'), (None, 4, '')]
ANSWER = [(0, 1, ''), (2, 1, ''), (3, 4, 'u'), (4, 1.5, 'm'), (3, 1.5, ''), (2, 1, ''), (3, 1, 'm'), (2, 1, ''), (1, 3, 't'), (2, 1, ''), (1, 1, ''), (0, 1, 'm'), (-1, 1, ''), (0, 4, ''), (None, 1, '')]
HIGH = [(7, 4, 'u'), (6, 1, ''), (7, 1, 'm'), (8, 2, ''), (7, 1, 'm'), (6, 1, ''), (5, 1, ''), (4, 1, ''), (6, 2.5, 't'), (5, .5, ''), (4, 3, 'm'), (None, 1, ''), (5, 1, ''), (4, 1, 'm'), (3, 1, ''), (4, 2, 't')]
FALL = [(4, 1.5, 'm'), (3, .5, ''), (2, 1, ''), (3, 2, 't'), (2, 1, ''), (1, 1, ''), (2, 2, 'm'), (1, 1, ''), (0, 2, 't')]
HOME = [(3, 2, 'u'), (2, 1, 'm'), (1, 1, ''), (2, 1, ''), (1, 1, ''), (0, 5, 't'), (None, 1, '')]


def sing(line, bar, loud=1.):
    """The pipe plays the line; a harp follows it an octave lower, a little late and with fewer notes."""
    b, phrase, start = bar * METRE, [], None
    for step, beats, orn in line + [(None, 0, '')]:
        if step is None:
            if phrase:
                put(loud * .24 * pipe(phrase), start, .16, 0)
            phrase, start = [], None
        else:
            start = b if start is None else start
            phrase.append(((b - start) * BEAT, beats * BEAT, step + 7, orn))
            if beats >= 1:
                put(harp(pitch(step), .34 * loud), b + .06, -.35)
            if beats >= 3:
                put(harp(pitch(step + 7), .16 * loud), b + beats / 2, -.35)
        b += beats


def ground(bar, root, loud=1., full=True):
    """The low harp under it: an open pattern on the root, its fifth or fourth, and the octave."""
    b, five = bar * METRE, root + (4 if root % 7 not in (1,) else 3)
    for at, step, g in ((0, root - 7, .62), (1, five - 7, .30), (2, root, .36), (3, five - 7, .42), (4, root, .28), (5, root + 2 if full else five - 7, .24)):
        if full or at in (0, 2, 3):
            put(harp(pitch(step), g * loud, 5.5), b + at, -.12 if at % 2 else -.24)


# 1-4: the harp alone, freely
for beat, step, g in ((0, -7, .6), (.5, -3, .4), (1, 0, .5), (2.6, 2, .42), (3.2, 1, .36), (3.8, 0, .46), (6, -7, .5), (6.7, 0, .4), (7.4, 2, .4), (8.1, 3, .5), (9.9, 4, .46), (10.4, 3, .34), (10.9, 2, .4),
                      (12, -4, .5), (12.6, 0, .38), (13.2, 3, .5), (14.8, 2, .38), (15.3, 3, .3), (15.8, 2, .3), (16.3, 1, .42), (18, -7, .55), (18.6, -3, .36), (19.2, 0, .5), (21, 0, .3), (22, 2, .3), (23, 3, .34)):
    put(harp(pitch(step), g, 6), beat, -.2, .02)
if HALL:
    for line, bar in ((FIRST, 4), (ANSWER[:8], 8), (HOME, 10.5)):  # the same melody, turned over by one harp
        b = bar * METRE
        for step, beats, orn in line:
            if step is not None:
                if orn in ('m', 't'):
                    put(harp(pitch(step + 1), .16), b - .16, -.1, .01)
                put(harp(pitch(step), .46, 6), b, -.1, .03)
                if beats >= 2:
                    put(harp(pitch(step - 7 if step < 5 else step - 3), .34, 6), b + .5 * beats, -.25, .03)
            b += beats
    for beat, step in ((24, -7), (36, -4), (48, -7), (60, -4), (69, -7)):
        put(harp(pitch(step), .5, 6.5), beat, -.25, .02)
else:
    for bar, root in enumerate([0, 0, 0, 0, 0, 3, 0, 0, 0, 0, 3, 0, 0, 0, 3, 0], 4):
        ground(bar, root, .62 if bar < 12 else .72)
    for bar, root in ((20, 0),):
        ground(bar, root, .6, False)
    sing(FIRST, 4)
    sing(ANSWER, 8)
    sing(HIGH, 12, .95)
    sing(FALL, 16, .95)
    sing(HOME, 18, .85)
    put(harp(pitch(-7), .4, 6), 126, -.2)
    put(harp(pitch(0), .3, 6), 127, -.2)
    for bar in range(8, 19):
        g = .5 if bar < 12 else .75
        put(drum(True, .32 * g), bar * METRE, .05)
        put(drum(False, .20 * g), bar * METRE + 2, .1)
        put(drum(True, .20 * g), bar * METRE + 3, .05)
        put(drum(False, .22 * g), bar * METRE + 4.5, .1)
        put(drum(False, .14 * g), bar * METRE + 5, .1)

# the ring of a columned hall
n = int((4.6 if HALL else 3.2) * SR)
t = np.arange(n) / SR
wet = np.zeros_like(dry)
low = butter(1, 2600, 'low', fs=SR, output='sos')
for ch in range(2):
    ring = sosfilt(low, rng.normal(size=n)) * np.exp(-t * (1.5 if HALL else 2.3)) * np.clip(t / .025, 0, 1)
    ring /= np.sqrt((ring ** 2).sum())
    w = fftconvolve(dry[:, ch] * .7 + dry[:, 1 - ch] * .3, ring)
    wet[:, ch] = w[:LENGTH]
mix = dry + (.75 if HALL else .42) * wet
mix = sosfilt(butter(1, 45, 'high', fs=SR, output='sos'), mix, axis=0)
mix[-4 * SR:] *= np.linspace(1, 0, 4 * SR)[:, None] ** 2
mix *= .11 / np.sqrt((mix ** 2).mean())
mix = np.tanh(mix * 1.1) / 1.1
print(f'{LENGTH / SR:.1f} s, peak {abs(mix).max():.2f}')
wavfile.write(sys.argv[1] if len(sys.argv) > 1 else 'music-court.wav', SR, (mix * 32767).astype(np.int16))
