"""Three sounds made from nothing but sums: python3 tools/places/changan/beats.py   (numpy, ffmpeg)

voice-drum.mp3   the great drum of the market tower: slow strokes and their echo between the walls
voice-ram.mp3    582: men who beat earth between boards with heavy rammers, in turns
voice-axes.mp3   904: mallets and axes on old timber, and now and then a beam that falls
"""
import os
import subprocess

import numpy as np

R, OUT = 24000, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'public', 'places', 'changan')
g = np.random.default_rng(582)


def thud(low, fall, body, click, secs=.6):  # a tone that sinks, a cloud of noise, a short click
    t = np.arange(int(R * secs)) / R
    noise = np.convolve(g.normal(size=t.size), np.ones(40) / 40, 'same') * 5
    return (np.sin(2 * np.pi * (low * t + low * .5 * (1 - np.exp(-t * 30)) / 30)) * np.exp(-t * fall) + body * noise * np.exp(-t * fall * 2.2) + click * g.normal(size=t.size) * np.exp(-t * 300)) * np.minimum(1, t * R / 20)


def wood(pitch, near):
    t = np.arange(int(R * .3)) / R
    return (sum(a * np.sin(2 * np.pi * pitch * k * t) * np.exp(-t * d) for k, a, d in ((1, 1, 24), (2.4, .45, 42), (4.1, .2, 70))) + np.convolve(g.normal(size=t.size), np.ones(4) / 4, 'same') * np.exp(-t * 300) * near) * near * np.minimum(1, t * R / 12)


def lay(out, sound, at, loud=1., echo=((.11, .2), (.23, .1))):
    for late, less in ((0, 1.), *echo):
        i = int((at + late) * R)
        s = sound[:max(0, out.size - i)]
        out[i:i + s.size] += s * loud * less


def save(name, out, peak=.6):
    n = R // 2
    out[-n:] *= np.linspace(1, 0, n)
    out = np.tanh(out / np.percentile(abs(out), 99.9) * .7)
    out *= peak / abs(out).max()
    to = os.path.join(OUT, name)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 's16le', '-ar', str(R), '-ac', '1', '-i', '-', '-map_metadata', '-1', '-b:a', '40k', to], input=(out * 32767).astype('<i2').tobytes(), check=True)
    print(name, round(out.size / R, 1), 's', os.path.getsize(to))


drum = np.zeros(R * 15)
for k in range(9):
    lay(drum, thud(62, 4.2, .25, .10, 1.6), .1 + 1.35 * k + g.normal(0, .012), .8 + .2 * (k % 3 == 0), ((.17, .32), (.36, .17), (.61, .09)))
save('voice-drum.mp3', drum)
ram = np.zeros(R * 22)
for low, near, beat, start in ((74, 1., 1.5, .3), (86, .6, 1.5, .8), (68, .35, 1.62, 1.1)):
    at = start
    while at < 20.5:
        lay(ram, thud(low * g.uniform(.96, 1.04), 17, .5, .05), at, near * g.uniform(.75, 1), ((.06, .12),))
        at += beat * g.uniform(.96, 1.05) + (2.2 if g.random() < .08 else 0)
save('voice-ram.mp3', ram)
axes = np.zeros(R * 24)
for pitch, near, beat, start in ((220, .55, .8, .4), (290, .3, .62, 3.1), (185, .2, .95, 1.7)):
    at = start
    while at < 22.5:
        for _ in range(int(g.integers(3, 7))):
            if at < 22.5:
                lay(axes, wood(pitch * g.uniform(.96, 1.04), near * g.uniform(.7, 1)), at)
            at += beat * g.uniform(.9, 1.1)
        at += g.uniform(1.8, 4.8)
for at in (8.2, 18.7):
    for k in range(4):
        lay(axes, thud(90 + 25 * k, 14, .7, .1), at + (0, .05, .31, .42)[k], (.8, .5, .35, .2)[k])
save('voice-axes.mp3', axes)
