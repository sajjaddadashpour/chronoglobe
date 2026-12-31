# The hammering in the war harbour (Appian, section 121), made from nothing but sums: mallets on oak, some near, some far.
# python3 tools/places/carthage/hammers.py   writes public/places/carthage/voice-hammers.mp3 (needs numpy and ffmpeg)
import os, subprocess
import numpy as np
R, SECS = 24000, 24
g = np.random.default_rng(147)
out = np.zeros(R * (SECS + 1))

def knock(pitch, near):  # a dull wooden body, two overtones and a short click; far ones lose the click
    t = np.arange(int(R * .28)) / R
    body = sum(a * np.sin(2 * np.pi * pitch * k * t) * np.exp(-t * d) for k, a, d in ((1, 1, 26), (2.32, .5, 44), (3.9, .25, 75)))
    click = np.convolve(g.normal(size=t.size), np.ones(4) / 4, 'same') * np.exp(-t * 320) * near
    return (body + click) * near * np.minimum(1, t * R / 12)

for pitch, near, beat, start in ((205, .55, .62, .4), (262, .3, .55, 3.1), (178, .2, .78, 1.7), (310, .14, .5, 6.2)):
    at = start
    while at < SECS - 1:
        for _ in range(int(g.integers(3, 8))):  # a few blows, then the man looks at his work
            if at > SECS - 1:
                break
            k = knock(pitch * g.uniform(.97, 1.03), near * g.uniform(.7, 1))
            i = int(at * R)
            out[i:i + k.size] += k
            for late, less in ((.047, .28), (.093, .16), (.171, .08)):  # the long roof answers
                j = i + int(late * R)
                out[j:j + k.size] += k * less
            at += beat * g.uniform(.92, 1.08)
        at += g.uniform(1.6, 4.5)
out *= .6 / abs(out).max()
to = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../public/places/carthage/voice-hammers.mp3')
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 's16le', '-ar', str(R), '-ac', '1', '-i', '-', '-b:a', '40k', to], input=(out[:R * SECS] * 32767).astype('<i2').tobytes(), check=True)
