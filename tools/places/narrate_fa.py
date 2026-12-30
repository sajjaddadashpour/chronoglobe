"""The spoken guide of a place in Persian: python3 tools/places/narrate_fa.py <models> <slug> [beginnings of clip names] [--again]

Reads tools/places/<slug>/fa.txt and writes public/places/<slug>/fa/<phase>-<n>.mp3, and fa/guide.json with the words, the title
and the second at which each sentence starts. Persian writing leaves out most short vowels and the small -e that joins two words, so
a machine that reads plain Persian says many words wrongly. Every sentence in fa.txt therefore also says how it is spoken, in Latin letters:
a as in cat, A as in father, e i o u, S sh, Z zh, C ch, J j, x kh, q gh, ' a stop. The last syllable is stressed; what follows a - is not
(ketAb-e, raft-and), and a _ stands after the stressed beginning of a verb (mi_ravad, na_raft).

<models> holds vits-piper-fa_IR-ganji-medium (Piper; the recordings behind the voice are CC0; github.com/k2-fsa/sherpa-onnx, release
tts-models), unpacked, and sherpa-onnx-whisper-small: every sentence is spoken up to five times, heard back by machine, and the take that
was understood best is kept. Sentences that were never understood well are printed: a Persian speaker should hear those. Needs onnxruntime
and what narrate.py needs.
"""
import difflib
import fcntl
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
SAY = {'A': 'ɑ', 'g': 'ɡ', 'S': 'ʃ', 'Z': 'ʒ', 'C': 'tʃ', 'J': 'dʒ', "'": 'ʔ', 'y': 'j'}
LIGHT = {'va', 'o', 'rA', 'ke', 'be', 'az', 'dar', 'bA', 'tA', 'ast'}
PACE, RATE = 1.2, 22050


def script(slug):
    """{clip: {title, text: [(shown, said)], know: [(shown, said)]}} from fa.txt."""
    out, part = {}, None
    with open(os.path.join(HERE, slug, 'fa.txt'), encoding='utf-8') as fh:
        for line in fh.read().split('\n'):
            if line.startswith('## '):
                name, title = line[3:].split(' ', 1)
                out[name] = {'title': title, 'text': [], 'know': []}
                part = out[name]['text']
            elif line == '--':
                part = out[name]['know']
            elif line and line[0] != '#':
                part.append(tuple(line.split('|')))
    return out


def stamp(c):
    return hashlib.sha1(json.dumps([c, PACE]).encode()).hexdigest()[:12]


def sounds(said):
    out = []
    for w in said.split():
        end = re.search(r'[.,?!:;]*$', w).group()
        w = w[:len(w) - len(end)]
        stem = w[:w.index('_')] if '_' in w else w.split('-')[0]
        vowels = [k for k, c in enumerate(stem) if c in 'aAeiou']
        s = ''.join(('ˈ' if vowels and k == vowels[-1] and w not in LIGHT else '') + SAY.get(c, c) for k, c in enumerate(w) if c not in '-_')
        out.append(s + ('ː' if len(w) > 2 and re.search(r'[^-y]e$', w) else '') + end)
    return ' '.join(out)


def main():
    import numpy as np
    import onnxruntime as ort
    import sherpa_onnx
    import soundfile as sf
    from scipy.signal import resample_poly
    args = [a for a in sys.argv[1:] if a != '--again']
    models, slug = args[0], args[1]
    out = os.path.join(HERE, '..', '..', 'public', 'places', slug, 'fa')
    os.makedirs(out, exist_ok=True)
    log = os.path.join(out, 'guide.json')
    o = ort.SessionOptions()
    o.intra_op_num_threads = 1
    v = os.path.join(models, 'vits-piper-fa_IR-ganji-medium', 'fa_IR-ganji-medium.onnx')
    voice = ort.InferenceSession(v, o)
    with open(v + '.json', encoding='utf-8') as fh:
        ids = json.load(fh)['phoneme_id_map']
    d = os.path.join(models, 'sherpa-onnx-whisper-small', 'small-')
    ear = sherpa_onnx.OfflineRecognizer.from_whisper(encoder=d + 'encoder.int8.onnx', decoder=d + 'decoder.int8.onnx', tokens=d + 'tokens.txt', language='fa', num_threads=1)

    def say(said, noise):
        n = ids['^'] + ids['_'] + [i for c in sounds(said) for i in ids[c] + ids['_']] + ids['$']
        a = voice.run(None, {'input': np.array([n], np.int64), 'input_lengths': np.array([len(n)], np.int64), 'scales': np.array([noise, PACE, .6], np.float32)})[0].squeeze()
        loud = np.where(abs(a) > .01 * abs(a).max())[0]
        return a[max(0, loud[0] - 400):loud[-1] + 1200]

    def hear(a):
        s = ear.create_stream()
        s.set_option('max_tokens_per_second', '25')
        s.accept_waveform(16000, np.concatenate([np.zeros(3000), resample_poly(a / abs(a).max() * .8, 16000, RATE), np.zeros(6000)]).astype('float32'))
        ear.decode_stream(s)
        return s.result.text

    def plain(t):
        return re.sub('[^آ-غف-وپچژکگی۰-۹]', '', t.translate(str.maketrans('يك0123456789', 'یک۰۱۲۳۴۵۶۷۸۹')))

    def read():
        if not os.path.exists(log):
            return {}
        with open(log, encoding='utf-8') as fh:
            return json.load(fh)
    for name, c in script(slug).items():
        if args[2:] and not name.startswith(tuple(args[2:])):
            continue
        if read().get(name, {}).get('words') == stamp(c) and os.path.exists(os.path.join(out, name + '.mp3')) and '--again' not in sys.argv:
            continue
        parts, at = [], []
        both = c['text'] + c['know']
        for n, (shown, said) in enumerate(both):
            best = (-1, None, '')
            for noise in (.5, .4, .6, .3, .5):
                a = say(said, noise)
                got = hear(a)
                fit = difflib.SequenceMatcher(None, plain(shown), plain(got)).ratio()
                if fit > best[0]:
                    best = (fit, a, got)
                if fit > .93:
                    break
            if best[0] < .8:
                print(f'  {name} {best[0]:.2f} {shown} | {best[2]}', flush=True)
            at.append([round(sum(map(len, parts)) / RATE, 2), shown])
            parts += [best[1] / abs(best[1]).max(), np.zeros(int(RATE * (.1 if n == len(both) - 1 else 1.0 if n == len(c['text']) - 1 else .6)))]
        whole = np.concatenate(parts)
        secs = len(whole) / RATE
        to = os.path.join(out, name + '.mp3')
        with tempfile.TemporaryDirectory() as t:
            sf.write(t + '/a.wav', whole * .85, RATE)
            subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', t + '/a.wav', '-map_metadata', '-1', '-af', 'loudnorm=I=-19:TP=-2:LRA=9', '-ar', '24000', '-ac', '1', '-b:a', '40k' if secs < 51 else '32k' if secs < 64 else '24k', to], check=True)
        print(name, round(secs, 1), 's', os.path.getsize(to), 'bytes', flush=True)
        with open(os.path.join(tempfile.gettempdir(), f'narrate-fa-{slug}'), 'w') as lock:
            fcntl.flock(lock, fcntl.LOCK_EX)  # several parts may be read at once
            known = read()
            known[name] = {'title': c['title'], 'words': stamp(c), 'seconds': round(secs, 1), 'know': len(c['text']), 'at': at}
            with open(log, 'w', encoding='utf-8') as fh:
                json.dump(known, fh, indent=1, sort_keys=True, ensure_ascii=False)


if __name__ == '__main__':
    main()
