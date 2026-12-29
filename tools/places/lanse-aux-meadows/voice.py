"""The verse in hall D, spoken in Old Norse:  python tools/places/lanse-aux-meadows/voice.py <models>     # onnxruntime, numpy, scipy, ffmpeg

Hávamál 68, written in Iceland in the 1200s. No recording of Old Norse exists. This is a computer voice of modern Icelandic, the living
language nearest to it: Piper voice "steinn", trained on Talrómur (CC BY 4.0, github.com/k2-fsa/sherpa-onnx, release tts-models).
Its vowels have shifted since 1021, so the sounds below, written out one by one, pull some of them back. A rough stand-in, and labelled so in place.json.
"""
import json
import os
import subprocess
import sys
import tempfile

import numpy as np
import onnxruntime as ort
from scipy.signal import butter, fftconvolve, sosfilt

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'public', 'places', 'lanse-aux-meadows')
D = os.path.join(sys.argv[1], 'vits-piper-is_IS-steinn-medium')
# in phonetic script, for the sounds that this voice knows: y as in modern Icelandic u, long á still an a
LINES = [('ˈɛldr ɛr ˈbɛtstr mɛð ˈʏːta ˈsɔnʏm', .75), ('ɔk ˈsouːlar ˈsʏːn,', .85), ('ˈhɛilʏndɪ sɪtː, ɛv ˈmaðr ˈhaːva ˈnaːɪr,', .85), ('ˈaːn vɪð ˈlœst at ˈlɪːva.', 0)]
rate, parts = 22050, []
model = next(f for f in os.listdir(D) if f.endswith('.onnx'))
run = ort.InferenceSession(os.path.join(D, model))
with open(os.path.join(D, model + '.json'), encoding='utf-8') as fh:
    ids = json.load(fh)['phoneme_id_map']
ort.set_seed(68)
for sounds, rest in LINES:
    n = [*ids['^'], *ids['_'], *(i for c in sounds for i in ids[c] + ids['_']), *ids['$']]
    a = run.run(None, {'input': np.array([n], np.int64), 'input_lengths': np.array([len(n)], np.int64), 'scales': np.array([.5, 1.32, .6], np.float32)})[0].squeeze()
    parts += [a, np.zeros(int(rest * rate))]
x = np.concatenate(parts)
# a low room with turf walls: hardly any echo, and that soon dead
rng, n = np.random.default_rng(3), int(.22 * rate)
room = rng.normal(0, 1, n) * np.exp(-np.arange(n) / rate * 28) * .035
room[0] = 1
x = sosfilt(butter(2, [90, 7600], 'band', fs=rate, output='sos'), fftconvolve(np.r_[x, np.zeros(n)], room))
x = x / np.abs(x).max() * .8
with tempfile.NamedTemporaryFile(suffix='.raw') as fh:
    fh.write((x * 32767).astype('<i2').tobytes())
    fh.flush()
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-f', 's16le', '-ar', str(rate), '-ac', '1', '-i', fh.name, '-b:a', '48k', os.path.join(OUT, 'voice-verse.mp3')], check=True)
print(round(len(x) / rate, 1), 's')
