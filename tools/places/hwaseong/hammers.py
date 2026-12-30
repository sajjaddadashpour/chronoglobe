# The sounds of the building site of 1794, made from nothing but sums: iron points on granite, some near, some far, and now and then an axe in pine.
# python3 tools/places/hwaseong/hammers.py   writes public/places/hwaseong/voice-hammers.mp3 (needs numpy and ffmpeg)
import os, subprocess
import numpy as np
R, SECS = 24000, 24
g = np.random.default_rng(1794)
out = np.zeros(R * (SECS + 1))

def knock(pitch, near):  # iron on stone rings short and high; an axe in wood (pitch under 400) is dull
    t = np.arange(int(R * .30)) / R
    if pitch < 400:
        body = sum(a * np.sin(2 * np.pi * pitch * k * t) * np.exp(-t * d) for k, a, d in ((1, 1, 26), (2.32, .5, 44), (3.9, .25, 75)))
    else:
        body = .55 * sum(a * np.sin(2 * np.pi * pitch * k * t + k) * np.exp(-t * d) for k, a, d in ((1, .7, 48), (1.71, .6, 62), (2.63, .5, 90), (3.4, .3, 130)))
    click = np.convolve(g.normal(size=t.size), np.ones(3) / 3, 'same') * np.exp(-t * 260) * near
    return (body + click) * near * np.minimum(1, t * R / 12)

for pitch, near, beat, start in ((1980, .42, .46, .3), (2310, .26, .52, 2.3), (1650, .20, .44, 5.1), (2620, .12, .40, 1.2), (190, .34, .95, 4.0), (2150, .08, .5, 8.0)):
    at = start
    while at < SECS - 1:
        for _ in range(int(g.integers(3, 8))):  # a few blows, then the man looks at his work
            if at > SECS - 1:
                break
            k = knock(pitch * g.uniform(.97, 1.03), near * g.uniform(.7, 1))
            i = int(at * R)
            out[i:i + k.size] += k
            for late, less in ((.047, .28), (.093, .16), (.171, .08)):  # the stacks of stone answer
                j = i + int(late * R)
                out[j:j + k.size] += k * less
            at += beat * g.uniform(.92, 1.08)
        at += g.uniform(1.6, 4.5)
out *= .6 / abs(out).max()
to = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../public/places/hwaseong/voice-hammers.mp3')
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 's16le', '-ar', str(R), '-ac', '1', '-i', '-', '-b:a', '40k', to], input=(out[:R * SECS] * 32767).astype('<i2').tobytes(), check=True)
