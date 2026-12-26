"""Three Egyptian words in the Central Hall:  python3 tools/places/amarna/words.py <models>

The stool, the door, the jar: things that stand in the hall. Clerks of the 14th century BCE spelled these words in
cuneiform, a script that writes vowels: ta-as-bu and pu-us-bi-u on a word list dug up at Amarna (EA 368), na-am-sha in a
letter found there (EA 14). We read the signs as they stand. Stress and the exact colour of each sound are our guess.
Writes public/places/amarna/voice-words.mp3. <models> holds kokoro-multi-lang-v1_0. Needs numpy, sherpa-onnx, soundfile, ffmpeg.
"""
import os
import subprocess
import sys
import tempfile

import numpy as np
import sherpa_onnx
import soundfile as sf

MODELS = sys.argv[1]
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'public', 'places', 'amarna', 'voice-words.mp3')
WORDS = [('tasbu', 't ˈ ɑ s b u'), ('pusbiu', 'p u s b ˈ i u'), ('namsha', 'n ˈ ɑ m ʃ ɑ')]  # stress is our guess
VOICE, PACE = 26, .72  # not the voice of the guide


def main():
    k = os.path.join(MODELS, 'kokoro-multi-lang-v1_0')
    with tempfile.TemporaryDirectory() as d:
        with open(d + '/words.txt', 'w', encoding='utf-8') as fh:
            fh.write(''.join(f'{w} {p}\n' for w, p in WORDS))
        t = sherpa_onnx.OfflineTts(sherpa_onnx.OfflineTtsConfig(model=sherpa_onnx.OfflineTtsModelConfig(num_threads=2, kokoro=sherpa_onnx.OfflineTtsKokoroModelConfig(
            model=f'{k}/model.onnx', voices=f'{k}/voices.bin', tokens=f'{k}/tokens.txt', data_dir=f'{k}/espeak-ng-data', lexicon=d + '/words.txt'))))
        out = []
        for w, _ in WORDS:
            a = t.generate(w + '.', sid=VOICE, speed=PACE)
            rate, s = a.sample_rate, np.array(a.samples)
            loud = np.where(abs(s) > .01)[0]
            s = s[max(0, loud[0] - 500):loud[-1] + 1500]
            s = s / abs(s).max() * .85
            print(w, round(len(s) / rate, 2), 's')
            out += [s, np.zeros(int(rate * .7)), s, np.zeros(int(rate * 1.3))]
        sf.write(d + '/a.wav', np.concatenate(out), rate)
        subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', d + '/a.wav', '-map_metadata', '-1', '-af', 'loudnorm=I=-19:TP=-2:LRA=9', '-ar', '24000', '-ac', '1', '-b:a', '48k', OUT], check=True)
    print(os.path.getsize(OUT), 'bytes')


if __name__ == '__main__':
    main()
