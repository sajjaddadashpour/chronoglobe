"""Soft music and the sounds of Notre-Dame:  python3 tools/places/notre-dame/music.py [music] [choir] [bell] [hammers] [ave] [fire]   (needs numpy, scipy, ffmpeg)

Everything is computed; nothing is recorded, and no old piece is copied.
music    a harp with gut strings, a bowed fiddle over its own drone and a low flute, in the slow three-part time of Paris about 1200.
choir    song in the way of organum: three men hold a note of a chant for a long time, a higher voice moves above it, a third joins near the end. The voices are
         sums of overtones shaped like the vowels a, e and o; the room answers for six seconds.
bell     one stroke of a large bell, heard from below. hammers  iron on limestone, near and far.
ave      a crowd sings a slow evening hymn by the river, computed the same way.  fire  a large fire far off.
"""
import os
import subprocess
import sys

import numpy as np
from scipy.signal import butter, fftconvolve, lfilter, sosfilt

SR = 32000
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'public', 'places', 'notre-dame')
SCALE = [0, 204, 294, 498, 702, 906, 996]  # the first mode, in pure fifths


def hz(step, tonic):
    o, k = divmod(step, 7)
    return tonic * 2 ** (o + SCALE[k] / 1200)


def band(lo, hi, x, order=1):
    return sosfilt(butter(order, [lo, hi], 'band', fs=SR, output='sos'), x)


def room(dry, seconds, dark, wet, rng):
    n = int(seconds * 1.1 * SR)
    t = np.arange(n) / SR
    out = np.zeros_like(dry)
    for ch in range(2):
        ring = rng.normal(size=n)
        ring = sosfilt(butter(1, dark, 'low', fs=SR, output='sos'), ring) * np.exp(-t * 6.9 / seconds) + .35 * band(400, 5200, ring) * np.exp(-t * 6.9 / (seconds * .45))
        ring *= np.clip((t - .025) / .06, 0, 1)
        out[:, ch] = fftconvolve(dry[:, ch] * .65 + dry[:, 1 - ch] * .35, ring / np.sqrt((ring ** 2).sum()))[:len(dry)]
    return dry * (1 - wet * .5) + out * wet


def save(name, x, rms, rate):
    x = sosfilt(butter(1, 45, 'high', fs=SR, output='sos'), x, axis=0)
    x = np.tanh(x * rms / np.sqrt((x ** 2).mean()) * 1.1) / 1.1
    mono = x.ndim == 1
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 's16le', '-ar', str(SR), '-ac', '1' if mono else '2', '-i', '-', '-b:a', rate, os.path.join(OUT, name)], input=(x * 32767).astype('<i2').tobytes(), check=True)
    print(name, f'{len(x) / SR:.1f} s, peak {abs(x).max():.2f}')


def put(dry, sound, at, pan):
    i = int(at * SR)
    sound = sound[:len(dry) - i]
    a = (pan + 1) * np.pi / 4
    dry[i:i + len(sound), 0] += sound * np.cos(a)
    dry[i:i + len(sound), 1] += sound * np.sin(a)


VOWEL = {'a': ((640, 90, 1), (1080, 110, .55), (2500, 170, .16), (2900, 200, .12)), 'e': ((430, 70, 1), (1750, 120, .30), (2450, 170, .14), (2950, 200, .08)), 'o': ((420, 70, 1), (780, 90, .50), (2450, 170, .06), (2850, 200, .05))}


def voice(notes, tonic, rng, tune=0., size=1.):  # notes: (start, length, step, vowel). One singer, gliding from note to note on one breath
    end = notes[-1][0] + notes[-1][1]
    n = int((end + .8) * SR)
    f, loud = np.zeros(n), np.zeros(n)
    mix = {v: np.zeros(n) for v in VOWEL}
    f[:] = np.log2(hz(notes[0][2], tonic))
    for at, length, step, v in notes:
        a, b = int(at * SR), int((at + length) * SR)
        f[a:] = np.log2(hz(step, tonic))
        u = np.linspace(0, 1, b - a)
        loud[a:b] = (.72 + .28 * np.sin(np.pi * u ** .8)) if length > .6 else .8
        for w in mix:
            mix[w][a:] = 1. if w == v else 0.
    for i in range(1, len(notes)):  # a breath where a gap is left
        p, q = notes[i - 1], notes[i]
        if q[0] - p[0] - p[1] > .05:
            loud[int((p[0] + p[1]) * SR):int(q[0] * SR)] = 0
    slow = lambda x, k: lfilter([k], [1, k - 1], x - x[0]) + x[0]
    t = np.arange(n) / SR
    f, loud = slow(slow(f, .0011), .0022), slow(slow(loud, .0005), .0012)
    wander = slow(rng.normal(size=n), .00012) * 60 + slow(rng.normal(size=n), .003) * .35
    f0 = 2 ** (f + (tune + wander * 3 + 13 * np.sin(2 * np.pi * (4.7 + .3 * rng.random()) * t + rng.random() * 6) * np.clip(loud - .55, 0, 1) * 1.6) / 1200)
    ph = 2 * np.pi * np.cumsum(f0) / SR
    out = np.zeros(n)
    for v in mix:
        w = slow(mix[v], .0009)
        if w.max() < .01:
            continue
        for k in range(1, 26):
            fk = f0 * k
            if fk.min() > 5200:
                break
            g = sum(h / (1 + ((fk - c * size) / (b * 1.25)) ** 2) for c, b, h in VOWEL[v])
            out += w * np.sin(k * ph + k * k * .7) * (g + .012) / k ** .62
    air = band(1500, 6000, rng.normal(size=n)) * .012
    return (out + air * (1 + .4 * np.sin(ph))) * loud


def choir():
    rng = np.random.default_rng(1198)
    secs, tonic = 58, 130.8
    dry = np.zeros((secs * SR, 2))
    held = [(1., 12.5, 0, 'a'), (14.4, 10.5, 1, 'a'), (25.8, 9.6, 3, 'e'), (36.4, 6.6, 1, 'e'), (43.9, 7.5, 0, 'o')]
    for i, (tune, pan) in enumerate(((-5, -.45), (4, .05), (9, .5))):
        put(dry, voice([(a + rng.uniform(0, .09), b - rng.uniform(0, .12), s, v) for a, b, s, v in held], tonic, rng, tune, .97 + .03 * i) * .42, 0, pan)
    beat = .52  # long, short, long, short: the first of the rhythms of Notre-Dame
    line = [(7, 4), (6, 1), (7, 2), (8, 1), (7, 2), (5, 1), (4, 3), (None, 1), (4, 2), (5, 1), (6, 2), (7, 1), (5, 5), (None, 1.6),
            (8, 3), (7, 1), (6, 2), (5, 1), (6, 2), (7, 1), (8, 2), (9, 1), (8, 4), (None, 1.6),
            (7, 2), (8, 1), (9, 2), (10, 1), (9, 2), (8, 1), (7, 2), (6, 1), (7, 4), (None, 1.6),
            (8, 2), (7, 1), (6, 2), (5, 1), (8, 5), (None, 1.6), (7, 2), (6, 1), (5, 2), (6, 1), (7, 7)]
    at, notes = 2.6, []
    vowels = lambda x: 'a' if x < 25.3 else 'e' if x < 43.4 else 'o'
    for step, b in line:
        if step is not None:
            notes.append((at, b * beat, step, vowels(at)))
        at += b * beat
    put(dry, voice(notes, tonic, rng, 2, 1.06) * .50, 0, .18)
    third = [(26.2, 4.0, 7, 'e'), (30.2, 1.0, 6, 'e'), (31.2, 4.0, 5, 'e'), (36.6, 3.1, 5, 'e'), (39.7, 1.1, 6, 'e'), (40.8, 2.2, 5, 'e'), (44.1, 2.0, 4, 'o'), (46.1, 1.0, 5, 'o'), (47.1, 4.2, 4, 'o')]
    put(dry, voice(third, tonic, rng, -3, 1.02) * .40, 0, -.25)
    x = room(dry, 5.6, 1500, .85, rng)
    x[-3 * SR:] *= np.linspace(1, 0, 3 * SR)[:, None] ** 2
    save('voice-choir.mp3', x.mean(1), .11, '32k')


def harp(f, loud, rng):
    n = int(3.4 * SR)
    t = np.arange(n) / SR
    v = sum(np.sin(2 * np.pi * f * k * (1 + .00012 * k * k) * t + k) * np.exp(-t * (1.0 + .62 * k * (f / 220) ** .5)) * abs(np.sin(k * .55)) / k ** .95 for k in range(1, 14) if f * k < 9000)
    return loud * (v * np.clip(t / .002, 0, 1) + .2 * band(400, 3000, rng.normal(size=n)) * np.exp(-t * 110)) * .30


def bowed(notes, tonic, rng, gain):  # a fiddle with gut strings: a rough start, hardly any vibrato
    n = int((notes[-1][0] + notes[-1][1] + .6) * SR)
    f, loud, bite = np.zeros(n), np.zeros(n), np.zeros(n)
    f[:] = np.log2(hz(notes[0][2], tonic))
    for at, length, step in notes:
        a, b = int(at * SR), int((at + length - .05) * SR)
        f[a:] = np.log2(hz(step, tonic))
        loud[a:b] = np.interp(np.linspace(0, 1, b - a), (0, .3, 1), (.7, 1, .75))
        bite[a:a + int(.06 * SR)] = 1
    sm = lambda x, k: lfilter([k], [1, k - 1], x - x[0]) + x[0]
    t = np.arange(n) / SR
    f, loud, bite = sm(f, .004), sm(loud, .0006), sm(bite, .004)
    ph = 2 * np.pi * np.cumsum(2 ** (f + 5 * np.sin(2 * np.pi * 5.1 * t) * np.clip(loud - .6, 0, 1) / 1200)) / SR
    x = sum(np.sin(k * ph + .3 * k) / k ** 1.05 * (1 + .5 * np.cos(k * 1.9)) for k in range(1, 18))
    x = x + (.35 * bite + .05) * band(700, 5000, rng.normal(size=n)) * 2
    return sosfilt(butter(1, 3600, 'low', fs=SR, output='sos'), band(170, 5200, x) + .4 * band(420, 900, x)) * loud * gain


def flute(notes, tonic, rng, gain):
    n = int((notes[-1][0] + notes[-1][1] + .6) * SR)
    f, loud = np.zeros(n), np.zeros(n)
    f[:] = np.log2(hz(notes[0][2], tonic))
    for at, length, step in notes:
        a, b = int(at * SR), int((at + length - .10) * SR)
        f[a:] = np.log2(hz(step, tonic))
        loud[a:b] = np.interp(np.linspace(0, 1, b - a), (0, .2, 1), (.8, 1, .7))
    sm = lambda x, k: lfilter([k], [1, k - 1], x - x[0]) + x[0]
    t = np.arange(n) / SR
    f, loud = sm(f, .003), sm(loud, .0007)
    ph = 2 * np.pi * np.cumsum(2 ** (f + 9 * np.sin(2 * np.pi * 4.4 * t) * np.clip(loud - .6, 0, 1) / 1200)) / SR
    return (np.sin(ph) + .20 * np.sin(2 * ph) + .07 * np.sin(3 * ph) + .10 * band(500, 3500, rng.normal(size=n))) * loud * gain


def music():
    rng = np.random.default_rng(1163)
    beat, bars, tonic = .50, 26, 146.8  # bars of six: long, short, long, short
    secs = beat * 6 * bars + 4
    dry = np.zeros((int(secs * SR), 2))
    low = [0, 0, 4, 0, 3, 0, 4, 0, 0, 1, 4, 0, 3, 4, 0, 0, 6, 3, 4, 0, 3, 1, 4, 0, 0, 0]
    for b in range(bars):
        grow, T = min(1, .35 + b / 4) * min(1, .3 + (bars - 1 - b) / 3), b * 6 * beat
        for k, (at, up) in enumerate(((0, -7), (2, 0), (3, 4), (5, 7), (3.02, -3))):
            if (b + k) % 5 == 4 and k > 1:
                continue
            put(dry, harp(hz(low[b] + up, tonic), (.9 if k == 0 else .55) * grow * rng.uniform(.8, 1), rng), max(0, T + at * beat + rng.normal(0, .012)), .4 - .12 * k)
        if b % 2 == 0 and 1 < b < bars - 1:  # the drone of the fiddle: a fifth
            for s in (0, 4):
                put(dry, bowed([(0, 12 * beat, s - 7)], tonic, rng, .030 * grow), T, -.5)
    A = [(4, 2), (5, 1), (4, 2), (3, 1), (2, 2), (1, 1), (0, 3), (2, 2), (3, 1), (4, 2), (5, 1), (4, 5), (None, 1)]
    B = [(7, 2), (6, 1), (5, 2), (4, 1), (5, 2), (6, 1), (4, 3), (3, 2), (4, 1), (2, 2), (1, 1), (0, 5), (None, 1)]
    C = [(4, 3), (7, 3), (8, 2), (7, 1), (6, 2), (5, 1), (7, 5), (None, 1), (5, 2), (4, 1), (3, 2), (2, 1), (4, 3), (None, 0)]
    for who, line, bar, g in ((bowed, A, 3, .13), (bowed, B, 7, .13), (flute, C, 12, .17), (flute, B, 16, .16), (bowed, A, 16, .07), (bowed, B, 20, .12)):
        b, notes = 0, []
        for step, n in line:
            if step is not None:
                notes.append((b * beat, n * beat, step + (7 if who is flute else 0)))
            b += n
        put(dry, who(notes, tonic, rng, g), bar * 6 * beat, -.25 if who is bowed else .15)
    x = room(dry, 3.2, 1900, .55, rng)
    x[-4 * SR:] *= np.linspace(1, 0, 4 * SR)[:, None] ** 2
    save('music.mp3', x, .085, '56k')


def bell():
    rng = np.random.default_rng(1230)
    x = np.zeros((int(15 * SR), 2))
    for at, g in ((.2, 1), (3.3, .8), (6.4, .9)):
        n = int(8 * SR)
        t = np.arange(n) / SR
        f = 146.
        s = sum(a * np.sin(2 * np.pi * f * k * t + k) * np.exp(-t * d) for k, a, d in ((.5, .8, .35), (1, 1, .55), (1.003, .7, .6), (1.19, .8, .8), (1.5, .45, 1.1), (2, .8, 1.3), (2.51, .35, 2), (3.01, .3, 2.6), (4.1, .18, 4), (5.4, .1, 6)))
        put(x, (s * np.clip(t / .004, 0, 1) + .25 * band(500, 3000, rng.normal(size=n)) * np.exp(-t * 30)) * g, at, 0)
    x = room(x, 2.6, 1200, .5, rng)
    x[-4 * SR:] *= np.linspace(1, 0, 4 * SR)[:, None] ** 2
    save('voice-bell.mp3', x.mean(1), .10, '32k')


def hammers():
    g, secs = np.random.default_rng(1258), 24
    out = np.zeros(SR * (secs + 1))

    def knock(pitch, near):  # limestone is soft: a short dull ring of the iron, and a crumble
        t = np.arange(int(SR * .22)) / SR
        body = sum(a * np.sin(2 * np.pi * pitch * k * t + k) * np.exp(-t * d) for k, a, d in ((1, .6, 75), (1.62, .4, 95), (2.71, .3, 140)))
        thud = np.sin(2 * np.pi * 240 * t) * np.exp(-t * 70) * .6
        grit = band(1200, 7000, g.normal(size=t.size)) * (np.exp(-t * 120) * .9 + .10 * np.exp(-t * 22))
        return (body * .5 + thud + grit) * near * np.minimum(1, t * SR / 14)
    for pitch, near, beat, start in ((1420, .42, .44, .3), (1730, .26, .50, 2.3), (1250, .20, .42, 5.1), (2050, .12, .38, 1.2), (1580, .08, .5, 8.0)):
        at = start
        while at < secs - 1:
            for _ in range(int(g.integers(3, 8))):
                if at > secs - 1:
                    break
                k = knock(pitch * g.uniform(.97, 1.03), near * g.uniform(.7, 1))
                i = int(at * SR)
                out[i:i + k.size] += k
                for late, less in ((.047, .25), (.121, .16)):
                    j = i + int(late * SR)
                    out[j:j + k.size] += k * less
                at += beat * g.uniform(.92, 1.08)
            at += g.uniform(1.6, 4.5)
    out *= .6 / abs(out).max()
    save('voice-hammers.mp3', out[:SR * secs], np.sqrt((out ** 2).mean()), '32k')


def ave():
    """The crowd by the river: one soft voice begins the old Ave Maria of the first mode, others join. Vowels only, no words can be made out."""
    rng = np.random.default_rng(2019)
    keep, SCALE[5] = SCALE[5], 792
    line = [(1, .8, 'a'), (0, .8, 'a'), (0, .5, 'e'), (4, .9, 'e'), (5, .6, 'e'), (4, 1.2, 'a'), (3, .6, 'e'), (4, .8, 'e'), (4, 2., 'a'), (None, .8, ''),
            (4, .9, 'a'), (3, .6, 'e'), (2, .6, 'e'), (3, 1., 'a'), (3, .6, 'e'), (4, .6, 'e'), (3, .8, 'e'), (0, 2.1, 'a'), (None, .9, ''),
            (2, 1., 'o'), (1, .8, 'e'), (0, .9, 'o'), (3, .7, 'e'), (4, .5, 'e'), (5, .6, 'e'), (4, 2.6, 'o'), (None, 1.4, '')]
    notes, at = [], .6
    for _ in range(2):
        for step, n, v in line:
            if step is not None:
                notes.append((at, n * .98, step, v))
            at += n * 1.05
    secs = int(at + 4)
    dry = np.zeros((secs * SR, 2))
    half = notes[len(notes) // 2][0]
    for i in range(15):  # many ordinary voices, not together to a hair, not in tune to a hair
        late, high, enter = rng.uniform(-.05, .16), i % 3 != 0, 0 if i == 1 else [5, 9, 14, 20][i % 4] if i < 8 else half * rng.uniform(.6, 1.05)
        mine = [(max(0, a + late + rng.normal(0, .025)), b, st, v) for a, b, st, v in notes if a >= enter]
        put(dry, voice(mine, 220. if high else 110., rng, rng.normal(0, 11), 1.14 if high else .98) * (.42 if i == 1 else .20), 0, rng.uniform(-.8, .8))
    SCALE[5] = keep
    x = room(dry, 1.6, 2200, .42, rng)
    x[-3 * SR:] *= np.linspace(1, 0, 3 * SR)[:, None] ** 2
    save('voice-ave.mp3', x.mean(1), .10, '32k')


def fire():
    """A great fire heard from the street: a deep breath of air, and wood that cracks far up."""
    rng = np.random.default_rng(415)
    n = 26 * SR
    t = np.arange(n) / SR
    slow = lambda f: np.interp(t, np.arange(0, 27, 1 / f), rng.uniform(.55, 1, len(np.arange(0, 27, 1 / f))))
    x = band(60, 420, rng.normal(size=n)) * slow(1.3) * .9 + band(500, 2400, rng.normal(size=n)) * slow(3) * .10
    for _ in range(330):
        i, k = int(rng.uniform(0, 25.6) * SR), int(rng.uniform(.004, .05) * SR)
        x[i:i + k] += band(700, 6000, rng.normal(size=k)) * np.exp(-np.linspace(0, 6, k)) * rng.uniform(.2, 1.4) ** 2
    e = SR
    x[:e] = x[:e] * np.linspace(0, 1, e) + x[-e:] * np.linspace(1, 0, e)
    save('voice-fire.mp3', x[:-e], .085, '32k')


if __name__ == '__main__':
    for name in sys.argv[1:] or ('music', 'choir', 'bell', 'hammers', 'ave', 'fire'):
        globals()[name]()
