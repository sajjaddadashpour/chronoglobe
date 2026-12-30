"""The spoken guide of a place: python3 tools/places/narrate.py <models> <slug> [beginnings of clip names] [--again]

Reads every stop of the guided path aloud, its text and then how we know, and every card of the roads (guide.py lists them all).
Writes public/places/<slug>/guide/<phase>-<n>.mp3 and so on, and guide/guide.json: for each clip the sum of its words, its length, and the second at which each sentence starts, for the
captions. A stop whose words did not change keeps its clip. The page shows the same words, so nobody needs sound.

The sounds of the words come from speech.py, which reads whole sentences: "live" and "read" each have two sounds. It says what to install.

<models> holds kokoro-multi-lang-v1_0 (Kokoro, Apache 2.0; github.com/k2-fsa/sherpa-onnx, release tts-models), unpacked.
With sherpa-onnx-whisper-small in it too, every sentence is heard back by machine, and those that came out badly are
printed. To work on several parts at once, name a few beginnings (complete- burned-). Several can run at once.

The voice skips a word that it does not know without a sound, so this stops and asks for it: add it to pronounce.txt.
A word that comes out with its other sound goes into phrases.txt, with the words around it.
In place.json: guide: { voice, reader: 'sentence' (clips from before speech.py lack it), pace (1 is the speed of the model; .84 is calm), respell: { written: how to say it } }, for
numbers and dates.
"""
import difflib
import fcntl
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
from speech import Reader, Speaker

args = [a for a in sys.argv[1:] if a != '--again']
MODELS, slug = args[0], args[1]
DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'public', 'places', slug)
with open(os.path.join(DIR, 'place.json'), encoding='utf-8') as fh:
    P = json.load(fh)
G = P['guide']
if G.get('reader') != 'sentence':
    sys.exit("Add reader: 'sentence' to guide in place.json. Every clip of the place is then recorded anew, so that all sound alike.")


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


def listener():
    d = os.path.join(MODELS, 'sherpa-onnx-whisper-small', 'small-')
    if not os.path.exists(d + 'tokens.txt'):
        return None
    r = sherpa_onnx.OfflineRecognizer.from_whisper(encoder=d + 'encoder.int8.onnx', decoder=d + 'decoder.int8.onnx', tokens=d + 'tokens.txt', language='en', num_threads=1)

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
    read_out = Reader(british=G['voice'].startswith('b'))
    lost = {w for p in pieces(P).values() for s in sentences(words(p)) for w in read_out.lost(spoken(s))}
    if lost:
        sys.exit(f'The voice does not know: {", ".join(sorted(lost))}. Add them to tools/places/pronounce.txt, or to respell.')
    say = hear = None
    for name, piece in pieces(P).items():
        if args[2:] and not name.startswith(tuple(args[2:])):
            continue
        if known.get(name, {}).get('words') == stamp(piece, G) and os.path.exists(os.path.join(DIR, 'guide', name + '.mp3')) and '--again' not in sys.argv:
            continue
        say, hear, out, at = say or Speaker(MODELS, G['voice'], G['pace'], 1), hear or listener(), [], []
        for s in sentences(words(piece)):
            a, rate = say(read_out(spoken(s))), say.rate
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
        with open(os.path.join(tempfile.gettempdir(), f'narrate-{slug}'), 'w') as lock:
            fcntl.flock(lock, fcntl.LOCK_EX)  # several parts may be read at once
            known = read(log)
            known[name] = {'words': stamp(piece, G), 'seconds': round(len(whole) / rate, 1), 'at': at}
            with open(log, 'w', encoding='utf-8') as fh:
                json.dump(known, fh, indent=1, sort_keys=True, ensure_ascii=False)


if __name__ == '__main__':
    main()
