#!/usr/bin/env python3
"""Mix a story's narration with slow music and the sound of each place, all made here in code.

    python3 tools/stories/sound.py lucy lucy-voice.wav out.wav
    python3 tools/stories/sound.py persepolis voice.wav out.wav FOLDER

Persepolis uses the music of its walk, so that film and walk belong together. FOLDER holds court.wav and hall.wav, made by
tools/places/persepolis/music.py, and court-murmur.wav, the murmur of the court (voice-court.mp3 at 48000 a second).

The voice comes first: music and places step back while it speaks and fill the rests between the lines.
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
# Chords as MIDI notes, bass first, one about every eleven seconds.
CHORDS = {
    "earth": [[38, 57, 62, 65, 69], [34, 58, 62, 65, 70], [41, 57, 60, 65, 69], [36, 55, 60, 64, 67], [38, 57, 62, 65, 72], [43, 58, 62, 67, 70], [34, 58, 62, 65, 69], [45, 57, 61, 64, 69]],
    "moon": [[36, 55, 60, 64, 71], [38, 57, 62, 66, 69], [40, 55, 59, 64, 67], [35, 55, 59, 62, 67], [33, 57, 60, 64, 71], [38, 57, 62, 66, 74], [36, 55, 60, 64, 67], [43, 55, 59, 62, 66]],
    "lucy": [[43, 55, 59, 62, 69], [40, 55, 59, 64, 67], [36, 55, 60, 64, 71], [38, 57, 62, 66, 69], [43, 59, 62, 67, 71], [47, 59, 62, 66, 69], [36, 55, 60, 64, 67], [38, 54, 57, 62, 69]],
    "persepolis": [[38, 50, 57, 62, 69], [38, 57, 62, 64, 69], [43, 55, 62, 67, 69], [38, 57, 60, 62, 69], [38, 50, 57, 62, 69], [43, 55, 60, 62, 67], [36, 55, 60, 62, 67], [38, 57, 62, 64, 69]],
}
# Ready-made pieces, laid over the strings: (line, seconds after it starts, piece, from second, to second, loudness).
TUNES = {
    "persepolis": [("step", -2.4, "court", 0, 87, 1), ("groups", 8.5, "hall", 0, 52, .9), ("roof", 2.0, "court", 42.5, 74, 1)],
}
# How full the music is, from 0 (a few notes) to 1 (all of it), at the start of a line.
SWELL = {
    "earth": [("old", .5), ("melt", .8), ("acasta", .4), ("kelvin", .6), ("young", .3), ("sky", .9), ("trick", .4), ("dust", .3), ("same", .35), ("tilt", .55), ("iron", .7), ("five", .4), ("landed", .75), ("age", 1), ("lights", .5), ("now", .95), ("turn", .3)],
    "moon": [("look", .6), ("go", .5), ("rock", .35), ("guess", .7), ("pure", .4), ("birth", .5), ("theia", 1), ("ocean", .7), ("sink", .5), ("float", .75), ("crust", .7), ("hit", .8), ("when", .3), ("end", .8), ("shine", 1), ("turn", .3)],
    "lucy": [("bone", .45), ("found", .6), ("name", .7), ("forty", .5), ("dink", .8), ("lived", .8), ("pencil", .35), ("ask", .7), ("chimp", .3), ("hers", .6), ("pelvis", .5), ("prints", .7), ("ash", .8), ("arm", .4), ("both", .7), ("brain", .6), ("first", 1), ("turn", .3)],
    "persepolis": [("step", .5), ("up", .8), ("hill", .3), ("chose", .7), ("gold", .5), ("king", .8), ("wide", .9), ("hall", .7), ("stairs", .5), ("why", .4), ("clay", .35), ("work", .55), ("fire", 1), ("roof", .4), ("eyes", .7), ("enter", 1)],
}
# What can be heard in each place: (from line, to line, sound, loudness in dB). The next line's start ends it.
PLACES = {
    "earth": [("melt", "acasta", "lava", -31), ("kelvin", "sky", "lava", -33), ("sky", "trick", "wind", -35), ("dust", "same", "hum", -41), ("iron", "lump", "wind", -33), ("mud", "landed", "deep", -30), ("num", "lights", "space", -35), ("lights", "turn", "space", -37)],
    "moon": [("look", "dark", "crickets", -41), ("rock", "pure", "radio", -44), ("birth", "ocean", "space", -34), ("ocean", "crust", "lava", -30), ("crust", "hit", "lava", -33), ("hit", "when", "space", -36), ("end", "turn", "space", -37)],
    "lucy": [("found", "name", "wind", -35), ("name", "forty", "crickets", -38), ("lived", "pencil", "birds", -34), ("ask", "chimp", "wind", -37), ("prints", "arm", "wind", -33), ("climb", "both", "birds", -35), ("both", "often", "crickets", -41), ("often", "turn", "wind", -38)],
    "persepolis": [("step", "hill", "wind", -36), ("step", "hill", "court", -38), ("hill", "chose", "wind", -30), ("chose", "gold", "chisel", -33), ("king", "hall", "deep", -38), ("hall", "stairs", "court", -42), ("stairs", "clay", "wind", -37), ("stairs", "women", "court", -37), ("clay", "work", "wind", -35), ("fire", "roof", "fire", -22), ("roof", "enter", "wind", -30), ("enter", None, "birds", -31)],
}
# Single events: (line, seconds after it starts, sound, loudness in dB). "end" counts from the end of the line.
EVENTS = {
    "earth": [("sky", "end-2.0", "fall", -17), ("same", 0, "pen", -42), ("line", .4, "pen", -43), ("five", 1.6, "pen", -42), ("landed", .3, "bell", -28), ("num", 0, "bell", -26)],
    "moon": [("guess", -.55, "beep", -37), ("guess", "end+.35", "beep", -37), ("theia", "end-.55", "boom", -13), ("hit", .8, "boom", -18), ("hit", 1.9, "boom", -21), ("fill", .2, "boom", -23), ("float", "end+.1", "bell", -27), ("when", 0, "pen", -43), ("dates", .6, "pen", -43)],
    "lucy": [("found", -.4, "bell", -30), ("pencil", .1, "pen", -42), ("rest", .1, "pen", -42), ("chimp", 1.2, "pen", -43), ("human", .8, "pen", -43), ("hers", 1.0, "pen", -43), ("hers", "end+.1", "bell", -27), ("between", 0, "pen", -43), ("first", 0, "bell", -28)],
    "persepolis": [("gold", .1, "bell", -30), ("work", .1, "pen", -42), ("work", 2.0, "pen", -43), ("work", 3.2, "pen", -43), ("mother", 0, "pen", -43), ("fire", "end-1.0", "boom", -19), ("roof", -.9, "fall", -18), ("eyes", -.6, "bell", -31)],
}


def db(x):
    return 10 ** (x / 20)


def rms(x):
    return np.sqrt(np.mean(x ** 2)) + 1e-9


def band(x, lo, hi, order=2):
    return sosfilt(butter(order, [lo, hi], "band", fs=SR, output="sos"), x, axis=0)


def low(x, hi, order=2):
    return sosfilt(butter(order, hi, "low", fs=SR, output="sos"), x, axis=0)


def drift(n, rng, every):
    """A slow, smooth random line between 0 and 1."""
    k = max(4, int(n / SR / every) + 3)
    x = np.arange(n) / n * (k - 3)
    i, p = x.astype(int), rng.random(k + 1)
    f = x - i
    f = f * f * (3 - 2 * f)
    return p[i] * (1 - f) + p[i + 1] * f


def piano(midi, seconds, rng):
    """A soft struck string: overtones that fade faster the higher they are."""
    f = 440 * 2 ** ((midi - 69) / 12)
    t = np.arange(int(SR * seconds)) / SR
    out = np.zeros_like(t)
    for k in range(1, 9):
        fk = f * k * np.sqrt(1 + 2.5e-4 * k * k)
        if fk < 5200:
            for cents in (-.6, .7):  # two strings, never quite in tune with each other
                out += np.sin(2 * np.pi * fk * 2 ** (cents / 1200) * t + rng.random() * 6.28) * np.exp(-t * (.38 + .36 * k) * (f / 220) ** .4) / k ** 2.1
    return out * np.minimum(1, t / .010) * np.minimum(1, (seconds - t) / .5)


def strings(midi, seconds, rng):
    """A few players on one note, bowed slowly in and out. Stereo."""
    n = int(SR * seconds)
    t = np.arange(n) / SR
    f = 440 * 2 ** ((midi - 69) / 12)
    out = np.zeros((n, 2))
    for j in range(5):
        wobble = 1 + .0022 * np.sin(2 * np.pi * (4.6 + rng.random()) * t + rng.random() * 6.28) * np.minimum(1, t / 3) + .0016 * (rng.random() - .5) * 2
        phase = 2 * np.pi * np.cumsum(f * wobble) / SR + rng.random() * 6.28
        voice = sum(np.sin(k * phase) / k ** 1.45 for k in range(1, 10) if f * k < 4200)
        pan = .15 + .7 * (j + rng.random() * .5) / 5
        out += voice[:, None] * [np.cos(pan * np.pi / 2), np.sin(pan * np.pi / 2)]
    swell = np.sin(np.pi * np.clip(t / seconds, 0, 1)) ** .8
    return low(out, 1500) * swell[:, None] / 5


def room(x, rng, seconds=4.5, lo=160, hi=3600):
    t = np.arange(int(SR * seconds)) / SR
    tail = np.stack([band(rng.normal(size=len(t)) * np.exp(-t * 6.9 / seconds) * np.minimum(1, t / .02), lo, hi) for _ in "lr"], 1)
    tail /= np.sqrt((tail ** 2).sum(0))
    return np.stack([fftconvolve(x[:, c], tail[:, c])[:len(x)] for c in (0, 1)], 1)


def music(story, n, full, rng):
    """full: how much of the music is there, for every sample."""
    keys, bows = np.zeros((n + SR * 20, 2)), np.zeros((n + SR * 20, 2))
    step, at, i = 11, 0, 0
    while at < n / SR - 5:
        bass, *notes = CHORDS[story][i % 8]
        here = full[min(n - 1, int((at + 2) * SR))]
        for d, midi, v in [(0, bass, .8), (.03, bass + 12, .3), (1.6, notes[0], .4), (3.1, notes[2], .42), (4.7, notes[1], .34), (6.3, notes[3], .46), (8.6, notes[2 if i % 2 else 1] + 12, .22)]:
            if d > .1 and rng.random() > .45 + .55 * here:
                continue
            a = piano(midi, 9, rng) * v
            s, pan = int((at + d + rng.normal(0, .025) + .06) * SR), .5 + (midi - 60) / 80
            keys[s:s + len(a)] += a[:, None] * [np.cos(pan * np.pi / 2), np.sin(pan * np.pi / 2)]
        for midi, v in [(bass, .9), (bass + 12, .6)] + [(x, .5) for x in notes[:3]] + [(notes[3] + 12, .16)]:
            a = strings(midi, step + 5, rng) * v
            s = int(max(0, at - 1) * SR)
            bows[s:s + len(a)] += a
        at, i = at + step, i + 1
    keys, bows = keys[:n], bows[:n]
    if story in TUNES:  # the harps and the pipe take the place of the piano
        keys = tunes(story, n)
    bows = bows / rms(bows) * (full ** 1.3)[:, None]
    dry = keys / rms(keys) * (.55 + .45 * full)[:, None] + bows * .9
    return dry * .62 + room(dry, rng) * .6


def tunes(story, n):
    line = {x["id"]: x["start"] for x in json.loads((ROOT / f"public/stories/{story}/words.json").read_text())["lines"]}
    out = np.zeros((n, 2))
    for at, after, piece, a, b, loud in TUNES[story]:
        x, rate = sf.read(Path(sys.argv[4]) / f"{piece}.wav")
        x = resample_poly(x[int(a * rate):int(b * rate)], 160, 147, axis=0)  # 44100 to 48000
        edge = np.minimum(1, np.minimum(np.arange(len(x)) / (1.2 * SR), np.arange(len(x))[::-1] / (4 * SR)))
        s = int(max(0, line[at] + after) * SR)
        x = (x * edge[:, None] * loud)[:n - s]
        out[s:s + len(x)] += x
    return out


def place(kind, n, rng):
    """A stretch of background, stereo, at loudness 1."""
    noise = rng.normal(size=(n, 2))
    if kind == "wind":
        gust = drift(n, rng, 3.5)[:, None]
        out = band(noise, 120, 520) * (.35 + gust) + band(noise, 500, 1500) * gust ** 2 * .35 + band(rng.normal(size=(n, 2)), 2500, 6000) * gust ** 3 * .10
    elif kind == "lava":
        out = low(noise, 85) * 5 * (.6 + .6 * drift(n, rng, 1.2))[:, None] + band(noise, 90, 380) * (.25 + .5 * drift(n, rng, .7))[:, None]
        for _ in range(int(n / SR * 2.2)):  # slow bubbles
            d = int(SR * rng.uniform(.08, .28))
            s, t = rng.integers(0, max(1, n - d)), np.arange(d) / SR
            f = rng.uniform(45, 120)
            out[s:s + d] += (np.sin(2 * np.pi * (f * t + f * 2.2 * t ** 2)) * np.sin(np.pi * np.arange(d) / d) ** 2 * rng.uniform(.3, 1.1))[:, None] * [rng.uniform(.4, 1), rng.uniform(.4, 1)]
    elif kind == "deep":
        out = low(noise, 130) * 4 * (.5 + .7 * drift(n, rng, 2.5))[:, None] + band(noise, 180, 420) * .12
    elif kind == "space":
        t = np.arange(n) / SR
        out = low(noise, 70) * 5 + sum(np.sin(2 * np.pi * f * t + p)[:, None] * [.5 + .4 * np.sin(p), .5 + .4 * np.cos(p)] * (.2 + .5 * drift(n, rng, 4))[:, None] for f, p in [(36.7, 0), (55.1, 1), (73.4, 2), (110.3, 3)])
    elif kind == "hum":
        t = np.arange(n) / SR
        out = sum(np.sin(2 * np.pi * 60 * k * t)[:, None] * [1, .9] / k for k in (1, 2, 3, 4)) + band(noise, 200, 900) * .8
    elif kind == "radio":
        out = band(noise, 700, 2400) * (.6 + .4 * drift(n, rng, .3))[:, None] + (band(noise, 900, 2600) * (rng.random(n) > .9992)[:, None]) * 20
    elif kind == "crickets":
        t = np.arange(n) / SR
        out = band(noise, 150, 700) * .10
        for f, rate, pan in [(4150, 2.1, .2), (4420, 1.7, .8), (3890, 2.6, .55), (4700, 1.3, .35)]:
            trill = (np.sin(2 * np.pi * 27 * t + pan) > -.1) * (((t * rate + pan * 5) % 1) < .55)
            trill = low(trill.astype(float), 90) * (.4 + .6 * drift(n, rng, 5))
            out += (np.sin(2 * np.pi * f * t) * trill)[:, None] * [1 - pan, pan]
    elif kind == "court":  # people a little way off: the murmur from the walk, looped
        x = sf.read(Path(sys.argv[4]) / "court-murmur.wav")[0]
        out = band(np.resize(x, (n, 2)), 150, 2600)
    elif kind == "chisel":  # iron on stone, near and far
        out = place("wind", n, rng) * .25
        ring = np.arange(int(SR * .18)) / SR
        for pan, beat, loud, f in [(.3, .62, 1, 2900), (.75, .81, .5, 3400), (.55, 1.13, .3, 2300)]:
            at = rng.random() * beat
            while at < n / SR - .3:
                tap = (np.sin(2 * np.pi * f * ring) * np.exp(-ring * 55) + .8 * rng.normal(size=len(ring)) * np.exp(-ring * 160)) * loud * rng.uniform(.5, 1) * 6
                s = int(at * SR)
                out[s:s + len(tap)] += tap[:, None] * [1 - pan, pan]
                at += beat * rng.uniform(.92, 1.08) * (1 if rng.random() > .12 else 3)
        out = out + room(out, rng, 1.6) * .5
    elif kind == "fire":  # a roar that breathes, and wood that cracks
        out = low(noise, 160) * 4 * (.6 + .7 * drift(n, rng, .8))[:, None] + band(noise, 250, 1400) * (.25 + .5 * drift(n, rng, .5))[:, None]
        for _ in range(int(n / SR * 16)):
            d = int(SR * rng.uniform(.004, .03))
            s, pan = rng.integers(0, max(1, n - d)), rng.random()
            out[s:s + d] += (rng.normal(size=d) * np.exp(-np.linspace(0, 6, d)) * rng.uniform(.3, 1) ** 3 * 9)[:, None] * [1 - pan, pan]
    elif kind == "birds":
        out = place("wind", n, rng) * .8
        for _ in range(max(2, int(n / SR * .8))):
            f, pan, s0 = rng.uniform(1700, 3400), rng.random(), rng.integers(0, max(1, n - SR))
            for k in range(rng.integers(2, 5)):
                d = int(SR * rng.uniform(.07, .16))
                s, u = s0 + int(k * SR * .2), np.arange(d) / d
                if s + d < n:
                    out[s:s + d] += (np.sin(2 * np.pi * np.cumsum(f * (1 + .22 * np.sin(np.pi * u * rng.uniform(.8, 1.6)))) / SR) * np.sin(np.pi * u) ** 1.5 * 1.2)[:, None] * [1 - pan, pan]
        out = out + room(out, rng, 2) * .4
    return out / rms(out)


def event(kind, rng):
    """One sound with its peak at 1."""
    if kind == "pen":
        n = int(SR * 1.2)
        t = np.arange(n) / SR
        out = band(rng.normal(size=n), 1700, 6500) * np.clip(np.sin(2 * np.pi * (3.1 * t + .35 * np.sin(5 * t))) * .7 + .45, 0, 1) ** 1.5 * np.minimum(1, t / .06) * np.minimum(1, (1.2 - t) / .12)
        return np.stack([out, out], 1) / rms(out)
    n = int(SR * 7)
    t = np.arange(n) / SR
    if kind == "boom":
        out = np.sin(2 * np.pi * (34 * t + 16 * (1 - np.exp(-t * 5)))) * np.exp(-t * 1.0) * 1.2 + low(rng.normal(size=n), 160) * 5 * np.exp(-t * 1.5) + band(rng.normal(size=n), 200, 900) * np.exp(-t * 5) * .5
    elif kind == "fall":  # a roar that grows, ends in a blow, and rolls away
        up = np.clip(t / 1.9, 0, 1) ** 3 * (t < 1.9) + np.exp(-(t - 1.9) * 1.1) * (t >= 1.9)
        out = low(rng.normal(size=n), 220) * 4 * up + band(rng.normal(size=n), 300, 1500) * up * .35 * (t < 2.6)
        out += np.where(t > 1.9, np.sin(2 * np.pi * (30 * (t - 1.9) + 14 * (1 - np.exp(-np.maximum(0, t - 1.9) * 5)))) * np.exp(-np.maximum(0, t - 1.9) * 1.1), 0)
    elif kind == "bell":
        out = sum(np.sin(2 * np.pi * f * t) * np.exp(-t * d) * a for f, d, a in [(587.3, .9, 1), (1174.7, 1.3, .4), (880.0, 1.1, .4), (1761, 2.2, .16)]) * np.minimum(1, t / .02)
    else:  # beep: the tone that marked the end of a radio call
        out = np.sin(2 * np.pi * 2475 * t) * (t < .25) * np.minimum(1, t / .004)
    out = np.stack([out, out], 1) * np.minimum(1, (7 - t) / 1)[:, None]
    out = out + room(out, rng, 3.5, 40, 3000) * (0 if kind == "beep" else .35)
    return out / np.abs(out).max()


def main():
    story, voice_file, target = sys.argv[1:4]
    words = json.loads((ROOT / f"public/stories/{story}/words.json").read_text())
    line = {x["id"]: x for x in words["lines"]}
    n = int(words["duration"] * SR)
    rng = np.random.default_rng(len(story))
    raw, rate = sf.read(voice_file)
    voice = resample_poly(raw, SR // np.gcd(SR, rate), rate // np.gcd(SR, rate))
    voice = np.pad(voice, (0, max(0, n - len(voice))))[:n]
    # Warmth: lift the chest of the voice, soften its hiss, and put it in a small quiet room.
    voice = sosfilt(butter(2, 75, "high", fs=SR, output="sos"), voice)
    voice = voice + band(voice, 130, 320, 1) * .30 - band(voice, 5500, 9500, 1) * .30
    talking = np.abs(voice) > .01
    level = np.sqrt(np.maximum(1e-9, fftconvolve(voice ** 2, np.ones(SR // 5) / (SR // 5), "same")))
    voice *= np.clip((rms(voice[talking]) / np.maximum(level, .02)) ** .3, .7, 1.35)
    voice *= db(-19) / rms(voice[talking])
    both = np.stack([voice, voice], 1)
    mix = both + room(both, rng, .9, 200, 5000) * .10

    def line_up(points, soft):
        """Values that change at given times, smoothed over about `soft` seconds."""
        grid = np.zeros(n // 480 + 2)
        for at, value in points:
            grid[int(max(0, at) * 100):] = value
        k = np.hanning(int(soft * 100) + 2)
        pad = len(k)
        smooth = np.convolve(np.pad(grid, pad, mode="edge"), k / k.sum(), "same")[pad:-pad]
        return np.interp(np.arange(n), np.arange(len(smooth)) * 480, smooth)

    busy = line_up([p for x in words["lines"] for p in ((x["start"] - .25, 1), (x["end"] + .15, 0))], .9)
    full = line_up([(line[i]["start"] - 1.2, v) for i, v in SWELL[story]], 3.5)
    bed = music(story, n, full, rng)
    mix += bed / rms(bed) * db(-29 - 6.5 * busy)[:, None]
    for first, last, kind, loud in PLACES[story]:
        a, b = max(0, line[first]["start"] - 1.3), (line[last]["start"] + .2 if last else words["duration"])
        s, m = int(a * SR), int((b - a) * SR)
        edge = np.minimum(1, np.minimum(np.arange(m) / (1.3 * SR), np.arange(m)[::-1] / (1.3 * SR)))
        m = min(m, n - s)
        mix[s:s + m] += place(kind, m, rng) * (np.sin(edge[:m] * np.pi / 2) * db(loud - 5 * busy[s:s + m]))[:, None]
    for name, after, kind, loud in EVENTS[story]:
        at = line[name]["end"] + float(after[3:]) if isinstance(after, str) else line[name]["start"] + after
        s, one = int(max(0, at) * SR), event(kind, rng) * db(loud)
        one = one[:n - s]
        mix[s:s + len(one)] += one
    fade = np.minimum(1, (n - np.arange(n)) / (2.5 * SR)) * np.minimum(1, np.arange(n) / (.4 * SR))
    mix = np.tanh(mix * fade[:, None] * 1.1) / 1.1
    sf.write(target, mix, SR)
    level = subprocess.run(["ffmpeg", "-hide_banner", "-i", target, "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
    print(story, [x.strip() for x in level.splitlines() if x.strip().startswith(("I:", "LRA:"))][-2:])


if __name__ == "__main__":
    main()
