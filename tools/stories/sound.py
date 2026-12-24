#!/usr/bin/env python3
"""Mix a story's narration with quiet music and pen strokes, all made here in code.

    python3 tools/stories/sound.py lucy lucy-voice.wav out.wav
"""
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy.signal import butter, fftconvolve, resample_poly, sosfilt

SR = 48000
ROOT = Path(__file__).resolve().parents[2]
# Chords as MIDI notes, one about every seven seconds. Bass first, then the notes the melody picks from.
CHORDS = {
    "earth": [[38, 57, 62, 65, 69], [34, 58, 62, 65, 70], [41, 57, 60, 65, 69], [36, 55, 60, 64, 67]],
    "moon": [[36, 55, 60, 64, 71], [38, 57, 62, 66, 69], [35, 55, 59, 62, 67], [40, 55, 59, 64, 71]],
    "lucy": [[43, 55, 59, 62, 69], [40, 55, 59, 64, 67], [36, 55, 60, 64, 67], [38, 57, 62, 66, 69]],
}
# When the pen can be heard drawing: (line id, seconds after it starts, seconds long).
PEN = {
    "earth": [(None, .1, 1.5), ("trick", .2, .8), ("same", -.2, 1.1), ("five", 2.3, 1.2), ("mud", 1.9, .7), ("age", .1, 2.8)],
    "moon": [(None, .1, 1.5), ("go", 2.2, .8), ("ocean", .1, 1.5), ("when", -.2, 1.2), ("when", 1.7, 1.6)],
    "lucy": [(None, .1, 1.4), ("pencil", .5, 1.5), ("chimp", 1.0, .9), ("human", .8, .8), ("hers", .8, .8), ("arm", 2.0, 1.0)],
}


def tone(midi, seconds, rng):
    """A soft struck string: overtones that fade faster the higher they are."""
    f = 440 * 2 ** ((midi - 69) / 12)
    t = np.arange(int(SR * seconds)) / SR
    out = np.zeros_like(t)
    for k in range(1, 8):
        fk = f * k * np.sqrt(1 + 2.5e-4 * k * k)
        if fk < 6000:
            out += np.sin(2 * np.pi * fk * t + rng.random() * 6.28) * np.exp(-t * (.55 + .42 * k) * (f / 220) ** .4) / k ** 1.9
    return out * np.minimum(1, t / .012)


def music(story, n, rng):
    out = np.zeros((n + SR * 8, 2))
    step, chords, at, i = 7.2, CHORDS[story], .3, 0
    while at < n / SR - 6:
        bass, *notes = chords[i % 4]
        picks = [(0, bass, .9)] + [(d, notes[j], v) for d, j, v in
                                   [(.02, 0, .35), (1.2, 1, .42), (2.4, 2, .4), (3.6, 3 if i % 2 else 1, .46), (5.4, 2 if i % 3 else 3, .34)]]
        for d, midi, v in picks:
            if d and rng.random() < .14:
                continue
            a = tone(midi, 7, rng) * v
            s = int((at + d + rng.normal(0, .02) + .05) * SR)
            pan = .5 + (midi - 60) / 90
            out[s:s + len(a), 0] += a * np.cos(pan * np.pi / 2)
            out[s:s + len(a), 1] += a * np.sin(pan * np.pi / 2)
        at, i = at + step, i + 1
    t = np.arange(int(SR * 2.6)) / SR
    room = np.stack([sosfilt(butter(2, [180, 3200], "band", fs=SR, output="sos"), rng.normal(size=len(t)) * np.exp(-t * 2.4)) for _ in "lr"], 1)
    room /= np.sqrt((room ** 2).sum(0))
    wet = np.stack([fftconvolve(out[:, c], room[:, c])[:len(out)] for c in (0, 1)], 1)
    return (out * .75 + wet * .5)[:n]


def pen(seconds, rng):
    n = int(SR * seconds)
    t = np.arange(n) / SR
    paper = sosfilt(butter(2, [1700, 6500], "band", fs=SR, output="sos"), rng.normal(size=n))
    strokes = np.clip(np.sin(2 * np.pi * (3.1 * t + .35 * np.sin(5 * t))) * .7 + .45, 0, 1) ** 1.5
    fine = .7 + .3 * np.interp(t, np.linspace(0, seconds, int(60 * seconds) + 2), rng.random(int(60 * seconds) + 2))
    return paper * strokes * fine * np.minimum(1, t / .06) * np.minimum(1, (seconds - t) / .12)


def db(x):
    return 10 ** (x / 20)


def rms(x):
    return np.sqrt(np.mean(x ** 2))


def main():
    story, voice_file, target = sys.argv[1:4]
    words = json.loads((ROOT / f"public/stories/{story}/words.json").read_text())
    starts = {line["id"]: line["start"] for line in words["lines"]}
    n = int(words["duration"] * SR)
    rng = np.random.default_rng(len(story))
    raw, rate = sf.read(voice_file)
    voice = resample_poly(raw, SR // np.gcd(SR, rate), rate // np.gcd(SR, rate))
    voice = np.pad(voice, (0, max(0, n - len(voice))))[:n]
    voice = sosfilt(butter(2, 75, "high", fs=SR, output="sos"), voice)
    talking = np.abs(voice) > .01
    voice *= db(-19) / rms(voice[talking])
    # Music sits well under the voice, and rises a little when nobody is speaking.
    busy = np.zeros(n)
    for line in words["lines"]:
        busy[int(line["start"] * SR):int(line["end"] * SR)] = 1
    step = SR // 100
    smooth = fftconvolve(np.pad(busy[::step], 60, mode="edge"), np.hanning(80) / np.hanning(80).sum(), "same")[60:-60]
    busy = np.interp(np.arange(n), np.arange(len(smooth)) * step, smooth)
    bed = music(story, n, rng)
    bed *= (db(-37) + (db(-31) - db(-37)) * (1 - busy))[:, None] / rms(bed)
    mix = voice[:, None] + bed
    for name, after, seconds in PEN[story]:
        s = int(((starts[name] if name else 0) + after) * SR)
        stroke = pen(seconds, rng)
        mix[s:s + len(stroke)] += (stroke * db(-42) / rms(stroke))[:, None]
    fade = np.minimum(1, (n - np.arange(n)) / (1.5 * SR))
    peak = np.abs(mix).max()
    mix = np.tanh(mix * fade[:, None] * 1.1) / 1.1
    sf.write(target, mix, SR)
    print(story, "peak before limiting", round(20 * np.log10(peak), 1), "dB")
    level = subprocess.run(["ffmpeg", "-hide_banner", "-i", target, "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
    print([x.strip() for x in level.splitlines() if x.strip().startswith(("I:", "LRA:"))][-2:])


if __name__ == "__main__":
    main()
