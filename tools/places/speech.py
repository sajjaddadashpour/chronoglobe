"""How an English sentence sounds: the letters of the voice (Kokoro) for a sentence of a guide.

The same spelling can have two sounds, and only the sentence tells them apart: they live here / live birds, one read it / we can read it,
close by / close the door. Small words (a, the, to, of) are light inside a sentence. So the sounds come from misaki (Apache 2.0), the reader
the voice was trained with, which finds the part of speech of every word first (spaCy, en_core_web_sm, MIT).
pronounce.txt holds names and other words misaki lacks, and wins over it. phrases.txt holds the few places where misaki still picks the wrong one.

    uv venv -p 3.12 v; uv pip install --python v/bin/python 'misaki[en]' onnxruntime sherpa-onnx scipy soundfile <en_core_web_sm wheel>
    uv pip uninstall --python v/bin/python spacy-curated-transformers    # not needed, and it pulls in torch
The wheel: github.com/explosion/spacy-models, release en_core_web_sm-3.8.0. misaki does not run on Python 3.13 yet.
"""
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))


def lines(name):
    with open(os.path.join(HERE, name), encoding='utf-8') as fh:
        return [x.rstrip('\n') for x in fh if x.strip() and x[0] != '#']


def phrases():
    """[(the phrase, the word in it, its sounds)] from lines such as: people down there *live* here | lˈɪv"""
    out = []
    for line in lines('phrases.txt'):
        phrase, sounds = (x.strip() for x in line.split('|'))
        out.append((phrase.replace('*', ''), re.search(r'\*(.+?)\*', phrase), sounds))
    return out


class Reader:
    def __init__(self, british=False):
        from misaki import en
        self.g = en.G2P(trf=False, british=british, fallback=None, unk='❓')
        self.phrases = phrases()
        for line in lines('pronounce.txt'):
            w, sounds = line.split(' ', 1)
            sounds = sounds.replace(' ', '').replace('ɾ', 'T')
            for form in (w, w.capitalize(), re.sub(r"(?<![a-z])[a-z]", lambda m: m[0].upper(), w)):  # l'anse, L'anse, L'Anse
                self.g.lexicon.golds[form] = sounds

    def tokens(self, s):
        s = re.sub(r'\b[A-Z](?: [A-Z]\b)+', lambda m: m[0].replace(' ', ''), s)  # the respellings write D N A and B C; joined, the A is not "a"
        for phrase, word, sounds in self.phrases:
            at = word.start()
            s = re.sub(rf'(?<!\w){re.escape(phrase)}(?!\w)', lambda m: f'{m[0][:at]}[{word[1]}](/{sounds}/){m[0][at + len(word[1]):]}', s, flags=re.I)
        s = re.sub(r"(?<=\w)-(?=\w)", lambda m: m[0] if self.known(self.around(s, m.start())) else ' ', s)
        return self.g(s)

    def around(self, s, i):
        return re.search(r"[\w'-]*$", s[:i])[0] + re.match(r"[\w'-]*", s[i:])[0]

    def known(self, w):
        return '❓' not in self.g(w)[0]

    def __call__(self, s):
        return self.tokens(s)[0]

    def lost(self, s):
        return {t.text for t in self.tokens(s)[1] if t.phonemes is None or '❓' in t.phonemes}


class Speaker:
    """The voice itself: sounds in, sound out."""
    def __init__(self, models, voice, pace, threads=2):
        import numpy as np
        import onnxruntime as ort
        k = os.path.join(models, 'kokoro-multi-lang-v1_0')
        o = ort.SessionOptions()
        o.intra_op_num_threads = threads
        self.np, self.pace, self.rate = np, pace, 24000
        self.net = ort.InferenceSession(os.path.join(k, 'model.onnx'), o, providers=['CPUExecutionProvider'])
        names = self.net.get_modelmeta().custom_metadata_map['speaker_names'].split(',')
        self.style = np.fromfile(os.path.join(k, 'voices.bin'), dtype=np.float32).reshape(len(names), -1, 1, 256)[names.index(voice)]
        with open(os.path.join(k, 'tokens.txt'), encoding='utf-8') as fh:
            self.ids = {x[0]: int(x[1:]) for x in fh.read().split('\n') if x}

    def __call__(self, sounds):
        lost = {c for c in sounds if c not in self.ids}
        if lost:
            raise ValueError(f'The voice has no sound for {lost} in {sounds}')
        ids = [self.ids[c] for c in sounds]
        a = self.net.run(None, {'tokens': self.np.array([[0, *ids, 0]], self.np.int64), 'style': self.style[len(ids) - 1], 'speed': self.np.array([self.pace], self.np.float32)})[0]
        return a.squeeze()
