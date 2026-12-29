"""The song to Nikkal, on a lyre:  python tools/places/ugarit/music.py [hall] [open]   (needs numpy, scipy, soundfile, ffmpeg)

A tablet from the royal palace of Ugarit (h.6) names, under a Hurrian prayer, which two strings of a nine-stringed lyre to
play, one pair after the other, and the tuning, nid qabli. PAIRS is that order as Martin West prints it (Music & Letters 75,
1994). What it does not tell is ours: rhythm, speed, that the two strings are plucked one after the other, and that each
pair comes twice at most, though the tablet gives numbers up to ten beside them. At least five scholars read it differently.
Every sound is computed here: plucked strings (Karplus and Strong) and the ring of a room.
"""
import os
import subprocess
import sys
import tempfile

import numpy as np
import soundfile as sf
from scipy.signal import butter, fftconvolve, lfilter, sosfilt

SR = 44100
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'public', 'places', 'ugarit')
PAIRS = '52 27 52 75 26 35 46 75 16 27 37 16 27 41 24 35 46 75 16 27 41 75 16 75 16 75 16 27 63 52 63 52 63 52'.split()
STRINGS = [659.26, 586.67, 521.48, 494.44, 440, 391.11, 347.65, 329.63, 293.33]  # string 1 is the highest: e d c b a g f e d, tuned in pure fifths
rng = np.random.default_rng(1200)


def pluck(f, seconds, soft, where=.21):
    """One gut string: a burst of noise that runs round a delay line and loses its edge as it goes."""
    f *= 2 ** (rng.normal(0, 2) / 1200)
    n, period = int(seconds * SR), SR / f
    whole = int(period - .5)
    rest = period - .5 - whole
    burst = lfilter([1 - soft], [1, -soft], rng.uniform(-1, 1, whole))
    burst -= np.roll(burst, int(whole * where))
    x = np.zeros(n)
    x[:whole] = burst / abs(burst).max()
    loss, c, a = .5 ** (period / SR / (1.0 * (220 / f) ** .5)), (1 - rest) / (1 + rest), np.zeros(whole + 3)
    a[0], a[1] = 1, c
    a[whole:whole + 3] -= loss * .5 * np.array([c, 1 + c, 1])
    y = lfilter([1, c], a, x)
    y[-2000:] *= np.linspace(1, 0, 2000)
    return y


BODY = [(butter(2, [lo, hi], 'band', fs=SR, output='sos'), g) for lo, hi, g in ((110, 210, .8), (260, 480, .9), (700, 1300, .4))]


def lyre(f, loud, seconds=3.8):
    s = pluck(f, seconds, .8 - .25 * loud)
    return loud * (.5 * s + sum(g * sosfilt(b, s) for b, g in BODY))


def song(name, beat, low, ring, wet, rate):
    n = int(SR * (beat * 4 * len(PAIRS) + 5))
    dry = np.zeros(n)

    def put(at, f, loud):
        k = max(0, int((at + rng.normal(0, .012)) * SR))
        s = lyre(f, loud)[:n - k]
        dry[k:k + len(s)] += s
    for i, p in enumerate(PAIRS):
        t, (a, b) = i * 4 * beat, [STRINGS[int(q) - 1] * (.5 if low else 1) for q in p]
        breath = 1 - .25 * (i % 9 == 8)
        put(t, a, .55 * breath)
        put(t + beat * 1.5, b, .42 * breath)
        if i % 9 != 8:  # the same pair again, lighter; every ninth time the song breathes instead
            put(t + beat * 2, a, .3)
            put(t + beat * 3, b, .34)
        put(t, min(a, b) / 2, .34)  # the thumb, an octave below: ours
    m = int(ring * SR)
    t = np.arange(m) / SR
    h = sosfilt(butter(1, 2600, 'low', fs=SR, output='sos'), rng.normal(size=m)) * np.exp(-t * 6.5 / ring) * np.clip(t / .02, 0, 1)
    mix = sosfilt(butter(1, 60, 'high', fs=SR, output='sos'), dry + wet * fftconvolve(dry, h / np.sqrt((h ** 2).sum()))[:n])
    mix[-3 * SR:] *= np.linspace(1, 0, 3 * SR) ** 2
    mix = np.tanh(mix * .11 / np.sqrt((mix ** 2).mean()))
    with tempfile.TemporaryDirectory() as d:
        sf.write(d + '/a.wav', mix, SR)
        subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', d + '/a.wav', '-map_metadata', '-1', '-ac', '1', '-b:a', rate, os.path.join(OUT, name)], check=True)
    print(name, round(n / SR, 1), 's', os.path.getsize(os.path.join(OUT, name)), 'bytes')


if __name__ == '__main__':
    if 'open' not in sys.argv[1:] or 'hall' in sys.argv[1:]:
        song('music-hall.mp3', .62, True, 2.6, .55, '48k')
    if 'hall' not in sys.argv[1:] or 'open' in sys.argv[1:]:
        song('music.mp3', .5, False, 1.1, .25, '48k')
