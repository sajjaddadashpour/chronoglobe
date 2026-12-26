"""The Old Khmer voice of Angkor Wat:  python tools/places/angkor-wat/voices.py <folder with the Piper voice fa_IR-ganji-medium>
Needs numpy, scipy, soundfile, onnxruntime, ffmpeg.

The words are those of three captions on the wall (K. 298, texts 2, 17 and 27). The voice was trained on CC0 recordings of Persian:
no freely licensed voice for Khmer was found. It is given sounds, not letters. b, d, g and j are voiced and r is rolled, as in
descriptions of Old Khmer. Reading v before a consonant as b is our inference from present-day Khmer (vraḥ, now preah;
vnaṁ, now phnom). Stress on the last syllable, vowel lengths and rhythm are our guess too.
"""
import json
import os
import subprocess
import sys
import tempfile

import numpy as np
import onnxruntime as ort
import soundfile as sf
from scipy.signal import fftconvolve

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'public', 'places', 'angkor-wat')
MODEL, RATE = os.path.join(sys.argv[1], 'fa_IR-ganji-medium.onnx'), 22050
TEXTS = {  # sounds, and the pause after them in seconds
    'voice-mountain': [('sɔmdˈatʃ brˈah pˈɑːd', .25), ('kamratˈeːŋ ˈaɲ paramawisnulˈoːk', .6), ('nˈɑː sdˈatʃ nˈaʊ bnˈɔm siwapˈɑːd', .5), ('pˈiː bandʒˈuh bˈal.', .4)],
    'voice-king': [('brˈah pˈɑːd', .3), ('kamratˈeːŋ ˈaɲ', .35), ('paramawisnulˈoːk.', .4)],
    'voice-syam': [('nˈeh', .35), ('sjˈɑːm kˈuk.', .4)],
}


def main():
    run = ort.InferenceSession(MODEL, providers=['CPUExecutionProvider'])
    with open(MODEL + '.json', encoding='utf-8') as fh:
        ids = json.load(fh)['phoneme_id_map']
    lost = {c for t in TEXTS.values() for s, _ in t for c in s} - set(ids)
    if lost:
        sys.exit(f'the voice has no sound for {lost}')
    rng = np.random.default_rng(3)
    n = int(RATE * 1.1)  # a long stone passage, open on one side
    echo = np.convolve(rng.normal(size=n) * np.exp(-np.arange(n) / RATE * 6), np.ones(5) / 5, 'same')
    echo /= np.sqrt((echo ** 2).sum())
    for name, text in TEXTS.items():
        out = []
        for sounds, pause in text:
            q = [*ids['^'], *ids['_'], *(i for c in sounds for i in ids[c] + ids['_']), *ids['$']]
            a = run.run(None, {'input': np.array([q], np.int64), 'input_lengths': np.array([len(q)], np.int64), 'scales': np.array([.35, 1.4, .5], np.float32)})[0].squeeze()
            loud = np.where(np.convolve(abs(a), np.ones(220) / 220, 'same') > .012 * abs(a).max())[0]
            a = a[max(0, loud[0] - 400):loud[-1] + 900]
            out += [a / np.sqrt((a ** 2).mean()) * .09, np.zeros(int(RATE * pause))]
        a = np.concatenate(out)
        a = np.append(a, np.zeros(n - 1)) + fftconvolve(a, echo) * .3
        with tempfile.TemporaryDirectory() as d:
            sf.write(d + '/a.wav', a / abs(a).max() * .8, RATE)
            to = os.path.join(OUT, name + '.mp3')
            subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', d + '/a.wav', '-map_metadata', '-1', '-b:a', '48k', to], check=True)
        print(name, round(len(a) / RATE, 1), 's', os.path.getsize(to), 'bytes')


main()
