"""The sounds of Todaiji, made from nothing but sums:  python3 tools/places/todaiji/sounds.py   (needs numpy, scipy, ffmpeg)

voice-yard.mp3: the casting yard of 748. A board that rocks and pushes air into the fire, men who sing two notes and answer each other to keep the step, a hammer now and then.
voice-chant.mp3: monks who sing together in 752: one slow line in the manner of the old Buddhist chant, a hand bell. No words can be heard, and none are meant.
Nobody knows the tunes of that day. Both are ours.
"""
import os
import subprocess

import numpy as np
from scipy.signal import butter, fftconvolve, sosfilt

R = 24000
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../public/places/todaiji')
VOWELS = {'a': ((730, 1, 90), (1090, .5, 110), (2440, .16, 170), (3300, .06, 250)), 'o': ((470, 1, 80), (820, .42, 90), (2400, .07, 170), (3200, .03, 250)), 'u': ((330, 1, 70), (900, .16, 90), (2250, .05, 170), (3100, .02, 250)), 'e': ((500, 1, 80), (1750, .35, 120), (2450, .18, 170), (3300, .06, 250))}


def band(lo, hi, x, order=2):
    return sosfilt(butter(order, [lo, hi], 'band', fs=R, output='sos'), x)


def voice(g, line, secs, size=1.):
    """One man: a throat that buzzes at the pitch of the line, and a mouth that forms the vowels. line: (start, length, hertz, vowel)."""
    n = int(secs * R)
    t = np.arange(n) / R
    hz, loud = np.zeros(n), np.zeros(n)
    last = line[0][2]
    for at, length, f, _ in line:
        a, b = int(at * R), min(n, int((at + length) * R))
        glide = min(b - a, int(.16 * R))
        hz[a:] = f
        hz[a:a + glide] = np.linspace(last, f, glide)
        m = b - a
        loud[a:b] = np.minimum(1, np.minimum(np.arange(m) / (.14 * R), np.arange(m)[::-1] / (.20 * R))) * (.8 + .2 * np.sin(np.pi * np.arange(m) / m))
        last = f
    drift = np.interp(t, np.arange(0, secs + 1, .7), g.normal(0, 7, len(np.arange(0, secs + 1, .7))))
    hz = hz * 2 ** ((drift + g.normal(0, 9) + 14 * np.sin(2 * np.pi * (4.6 + g.uniform(-.5, .5)) * t + g.uniform(0, 6)) * loud) / 1200)
    ph = np.cumsum(hz) / R + g.uniform()
    puff = (ph % 1)
    src = np.where(puff < .62, np.sin(np.pi * puff / .62) ** 2, 0) - .31
    src = np.diff(src, prepend=0) * 9 + .012 * g.normal(size=n)
    out = np.zeros(n)
    for v in set(q[3] for q in line):
        on = np.zeros(n)
        for at, length, _, w in line:
            if w == v:
                on[int(at * R):int((at + length) * R)] = 1
        on = np.convolve(on, np.ones(1201) / 1201, 'same')
        out += on * sum(a * band(f * size - w, f * size + w, src, 1) for f, a, w in VOWELS[v])
    return out * loud


def room(x, secs, dark, g):
    n = int(secs * R)
    t = np.arange(n) / R
    ring = sosfilt(butter(1, dark, 'low', fs=R, output='sos'), g.normal(size=n)) * np.exp(-t * 5 / secs) * np.clip((t - .02) / .03, 0, 1)
    return fftconvolve(x, ring / np.sqrt((ring ** 2).sum()))[:len(x)]


def save(x, name, secs):
    n, k = int(secs * R), int(1.2 * R)
    y = x[:n].copy()
    tail = x[n:n + k]
    y[:len(tail)] = y[:len(tail)] * np.linspace(0, 1, len(tail)) + tail * np.linspace(1, 0, len(tail))  # the end runs into the beginning
    y *= .11 / np.sqrt((y ** 2).mean())
    y = np.tanh(y)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 's16le', '-ar', str(R), '-ac', '1', '-i', '-', '-b:a', '48k', os.path.join(OUT, name)], input=(y * 32000).astype('<i2').tobytes(), check=True)


def knock(g, pitch, d=26):
    t = np.arange(int(R * .35)) / R
    return (sum(a * np.sin(2 * np.pi * pitch * k * t) * np.exp(-t * d * q) for k, a, q in ((1, 1, 1), (2.32, .5, 1.7), (3.9, .25, 2.9))) + g.normal(size=t.size) * np.exp(-t * 220) * .7) * np.minimum(1, t * R / 12)


def chant():
    g, secs = np.random.default_rng(752), 46
    A = 98.
    note = lambda c: A * 2 ** (c / 1200)
    # one breath each: (length, cents above the lowest note, vowel)
    breaths = [[(2.6, 0, 'o'), (1.3, 0, 'u'), (2.4, 204, 'a'), (1.2, 0, 'o')], [(1.6, 204, 'a'), (2.8, 498, 'e'), (1.2, 408, 'e'), (1.8, 204, 'o')], [(1.4, 498, 'a'), (3.0, 702, 'a'), (1.2, 498, 'o'), (1.8, 204, 'u')], [(2.0, 204, 'o'), (1.4, 0, 'a'), (3.2, 0, 'u')], [(1.4, 204, 'a'), (2.6, 498, 'o'), (1.6, 204, 'a'), (2.2, 0, 'u')]]
    x, line, at = np.zeros(int((secs + 2) * R)), [], .4
    for b in breaths:
        for length, c, v in b:
            line.append((at, length - .02, c, v))
            at += length
        at += 1.1
    for i in range(18):
        late, size, low = abs(g.normal(0, .09)), g.uniform(.93, 1.06), i % 6 == 5
        L = [(a + late + g.normal(0, .02), d, note(c) * (.5 if low else 1), v) for a, d, c, v in line]
        x += voice(g, L, secs + 2, size) * g.uniform(.6, 1) * (.8 if low else 1)
    x /= abs(x).max()
    t = np.arange(int(6 * R)) / R
    bell = sum(a * np.sin(2 * np.pi * f * t) * np.exp(-t * d) for f, a, d in ((523, 1, .9), (1431, .5, 1.6), (2700, .22, 2.6), (4180, .1, 4)))
    for a in (0.2, 23.):
        i = int(a * R)
        x[i:i + bell.size] += .16 * bell[:len(x) - i]
    save(x * .6 + .8 * room(x, 3.0, 1500, g), 'voice-chant.mp3', secs)


def yard():
    g, secs = np.random.default_rng(748), 40
    n = int((secs + 2) * R)
    x, beat = np.zeros(n), 1.25
    noise = g.normal(size=n)
    t = np.arange(n) / R
    step = (t / beat) % 1
    blow = np.sin(np.pi * np.clip(step / .8, 0, 1)) ** 1.5
    x += .20 * band(140, 700, noise) * blow + .10 * band(700, 2600, noise) * blow ** 2  # the air
    x += .05 * band(60, 300, g.normal(size=n)) * 2  # the fire
    for k in range(int(secs / beat) + 1):  # feet and the board on its beam
        for s, a in ((0, .5), (.03, .22), (.07, .3)):
            i = int((k * beat + s + abs(g.normal(0, .01))) * R)
            q = knock(g, g.uniform(84, 104) * (1.12 if k % 2 else 1), 20) * a
            x[i:i + q.size] += q[:n - i]
        i = int((k * beat + .55) * R)
        m = int(.3 * R)
        creak = np.sign(np.sin(2 * np.pi * np.cumsum(np.linspace(170, 240, m)) / R)) * np.sin(np.pi * np.arange(m) / m) ** 2 * .035
        x[i:i + m] += band(400, 1800, creak)[:max(0, n - i)]
    A = 116.5
    note = lambda c: A * 2 ** (c / 1200)
    call, answer = [(0, .55, 498, 'e'), (.62, .5, 702, 'a'), (1.25, 1.0, 498, 'a')], [(2.5, .55, 204, 'o'), (3.12, .5, 0, 'o'), (3.75, .95, 0, 'e')]
    song, one = [], []
    for k in range(int(secs / (4 * beat))):
        if k % 4 == 3:
            continue
        up = 204 if k % 4 == 1 else 0
        one += [(k * 4 * beat + a, d, note(c + up), v) for a, d, c, v in call]
        song += [(k * 4 * beat + a, d, note(c), v) for a, d, c, v in answer]
    x += .55 * (lambda v: v / abs(v).max())(voice(g, one, secs + 2, 1.02))
    crowd = sum(voice(g, [(a + abs(g.normal(0, .04)), d, f, v) for a, d, f, v in song], secs + 2, g.uniform(.94, 1.06)) for _ in range(9))
    x += .8 * crowd / abs(crowd).max()
    for pitch, near, start in ((196, .30, 3.), (240, .18, 9.), (1700, .10, 6.)):
        a = start
        while a < secs - 1:
            for _ in range(int(g.integers(3, 6))):
                q, i = knock(g, pitch * g.uniform(.97, 1.03), 30 if pitch < 400 else 60) * near * g.uniform(.7, 1), int(a * R)
                x[i:i + q.size] += q[:n - i]
                a += .55 * g.uniform(.93, 1.07)
            a += g.uniform(3, 6)
    save(x + .30 * room(x, .9, 2200, g), 'voice-yard.mp3', secs)


if __name__ == '__main__':
    chant()
    yard()
