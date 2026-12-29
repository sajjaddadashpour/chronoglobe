"""The spoken guide of a place: python3 tools/places/narrate.py <models> <slug> [beginnings of clip names] [--again]

Reads every stop of the guided path aloud, its text and then how we know, and every card of the roads (guide.py lists them all).
Writes public/places/<slug>/guide/<phase>-<n>.mp3 and so on, and guide/guide.json: for each clip the sum of its words, its length, and the second at which each sentence starts, for the
captions. A stop whose words did not change keeps its clip. The page shows the same words, so nobody needs sound.

<models> holds kokoro-multi-lang-v1_0 (Kokoro, Apache 2.0; github.com/k2-fsa/sherpa-onnx, release tts-models), unpacked.
With sherpa-onnx-whisper-small in it too, every sentence is heard back by machine, and those that came out badly are
printed. To work on several parts at once, name a few beginnings (complete- burned-). Needs sherpa-onnx, numpy, scipy, soundfile, ffmpeg.

The voice skips a word that it does not know without a sound, so this stops and asks for it: add it to pronounce.txt.
In place.json: guide: { voice, pace (1 is the speed of the model; .84 is calm), respell: { written: how to say it } }, for
numbers and dates.
"""
import difflib
import json
import os
import re
import subprocess
import sys
import tempfile

import numpy as np
import sherpa_onnx
import soundfile as sf
from scipy.signal import resample_poly

from guide import pieces, stamp, words

VOICES = {'af_heart': 3, 'bf_emma': 21, 'bm_george': 26}  # af_heart also tells the stories
args = [a for a in sys.argv[1:] if a != '--again']
MODELS, slug = args[0], args[1]
DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'public', 'places', slug)
with open(os.path.join(DIR, 'place.json'), encoding='utf-8') as fh:
    P = json.load(fh)
G = P['guide']


def read(path):
    if not os.path.exists(path):
        return {}
    with open(path, encoding='utf-8') as fh:
        return json.load(fh)


def sentences(text):
    return [s.strip() for s in re.split(r'(?<=[.!?”])\s+(?=[“A-Z\d])', text) if s.strip()]


def spoken(s):
    s = re.sub(r"[“”\"]|(?<=s)'(?=\s)", '', s.replace('’', "'"))  # the voice drops a word that touches a quotation mark
    for a, b in G['respell'].items():
        s = re.sub(rf'(?<!\w){re.escape(a)}(?!\w)', b, s)
    return s


def lexicon():
    k, more = os.path.join(MODELS, 'kokoro-multi-lang-v1_0', 'lexicon-us-en.txt'), os.path.join(os.path.dirname(os.path.abspath(__file__)), 'pronounce.txt')
    with open(k, encoding='utf-8') as a, open(more, encoding='utf-8') as b:
        text = a.read().rstrip() + '\n' + b.read()
    known = {line.split(' ', 1)[0] for line in text.splitlines()}
    lost = {w for s in pieces(P).values() for w in re.findall(r"[a-z]+(?:'[a-z]+)?|\d+", spoken(words(s)).lower())} - known
    if lost:
        sys.exit(f'The voice does not know: {", ".join(sorted(lost))}. Add them to tools/places/pronounce.txt, or to respell.')
    out = tempfile.NamedTemporaryFile('w', suffix='.txt', delete=False, encoding='utf-8')
    out.write(text)
    out.close()
    return out.name


def speaker():
    k = os.path.join(MODELS, 'kokoro-multi-lang-v1_0')
    c = sherpa_onnx.OfflineTtsConfig(model=sherpa_onnx.OfflineTtsModelConfig(num_threads=2, kokoro=sherpa_onnx.OfflineTtsKokoroModelConfig(
        model=f'{k}/model.onnx', voices=f'{k}/voices.bin', tokens=f'{k}/tokens.txt', data_dir=f'{k}/espeak-ng-data', lexicon=lexicon())))
    t = sherpa_onnx.OfflineTts(c)
    return lambda s: t.generate(s, sid=VOICES[G['voice']], speed=G['pace'])


def listener():
    d = os.path.join(MODELS, 'sherpa-onnx-whisper-small', 'small-')
    if not os.path.exists(d + 'tokens.txt'):
        return None
    r = sherpa_onnx.OfflineRecognizer.from_whisper(encoder=d + 'encoder.int8.onnx', decoder=d + 'decoder.int8.onnx', tokens=d + 'tokens.txt', language='en', num_threads=2)

    def hear(a, rate):
        s = r.create_stream()
        s.accept_waveform(16000, np.concatenate([np.zeros(3000), resample_poly(a, 16000, rate), np.zeros(6000)]).astype('float32'))
        r.decode_stream(s)
        return s.result.text
    return hear


def plain(t):
    return re.sub('[^a-z ]', '', t.lower().replace('-', ' '))


def main():
    os.makedirs(os.path.join(DIR, 'guide'), exist_ok=True)
    log = os.path.join(DIR, 'guide', 'guide.json')
    known = read(log)
    say = hear = None
    for name, piece in pieces(P).items():
        if args[2:] and not name.startswith(tuple(args[2:])):
            continue
        if known.get(name, {}).get('words') == stamp(piece, G) and os.path.exists(os.path.join(DIR, 'guide', name + '.mp3')) and '--again' not in sys.argv:
            continue
        say, hear, out, at = say or speaker(), hear or listener(), [], []
        for s in sentences(words(piece)):
            t = say(spoken(s))
            a, rate = np.array(t.samples), t.sample_rate
            loud = np.where(abs(a) > .01)[0]
            a = a[max(0, loud[0] - 400):loud[-1] + 1200]
            if hear:
                got = hear(a, rate)
                fit = difflib.SequenceMatcher(None, plain(spoken(s)), plain(got)).ratio()
                if fit < .9:
                    print(f'  {name} {fit:.2f} {s} | {got}', flush=True)
            at.append([round(sum(map(len, out)) / rate, 2), s])
            out += [a, np.zeros(int(rate * (.62 if s != sentences(words(piece))[-1] else .1)))]
            if piece[1] and s == sentences(piece[0])[-1]:
                out.append(np.zeros(int(rate * .45)))  # a breath before how we know
        whole = np.concatenate(out)
        with tempfile.TemporaryDirectory() as d:
            sf.write(d + '/a.wav', whole / abs(whole).max() * .85, rate)
            to = os.path.join(DIR, 'guide', name + '.mp3')
            subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', d + '/a.wav', '-map_metadata', '-1', '-af', 'loudnorm=I=-19:TP=-2:LRA=9', '-ar', '24000', '-ac', '1', '-b:a', '40k' if len(whole) / rate < 51 else '32k', to], check=True)
        print(name, round(len(whole) / rate, 1), 's', os.path.getsize(to), 'bytes', flush=True)
        known = read(log)
        known[name] = {'words': stamp(piece, G), 'seconds': round(len(whole) / rate, 1), 'at': at}
        with open(log, 'w', encoding='utf-8') as fh:
            json.dump(known, fh, indent=1, sort_keys=True, ensure_ascii=False)


if __name__ == '__main__':
    main()
