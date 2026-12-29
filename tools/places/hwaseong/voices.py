"""The murmur of the market street of Suwon: python3 tools/places/hwaseong/voices.py <models>

<models> holds the Piper voices ganji and amir (fa_IR; ganji is trained on CC0 recordings), each unpacked in a folder of its name:
github.com/k2-fsa/sherpa-onnx, release tts-models. Needs numpy, scipy, soundfile, onnxruntime, ffmpeg. The tools are those of Persepolis.

The syllables are cut from ordinary Korean words (saram, a person; mul, water; ssal, rice; namu, a tree; sijang, a market) and then shuffled, so that it sounds
like the language and says nothing. Tense consonants are given as plain ones. How people of Suwon spoke in 1797 was never heard by anyone alive.
"""
import importlib.util
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
_s = importlib.util.spec_from_file_location('said', os.path.join(HERE, '..', 'persepolis', 'voices.py'))
V = importlib.util.module_from_spec(_s)
_s.loader.exec_module(V)
V.OUT = os.path.join(HERE, '..', '..', '..', 'public', 'places', 'hwaseong')
V.OPEN = 'sa ra mi na mu ka nɯ ta ha si o ri ku ma tʃa i ju pa tʃi ko sɯ he no tʃo ki to nɛ ʌ mʌ kɯ'.split()
V.SHUT = 'ram mul sal dʒaŋ san tʃip kil pap nim nun han sʌŋ mal toŋ jʌn'.split()
say = V.say


class Vowels:  # Persian has fewer vowels than Korean: the stress mark must find ours too
    search = staticmethod(lambda _, text: re.search('[aiueoɑəɯʌɛ]', text))

    def __getattr__(self, name):
        return getattr(re, name)


V.re = Vowels()

if __name__ == '__main__':
    V.say = lambda voice, sounds, slow, *a: say('amir' if voice == 'ganji_adabi' else voice, sounds, slow, *a)  # two voices are enough
    V.crowd(26, 20)
    os.replace(os.path.join(V.OUT, 'voice-court.mp3'), os.path.join(V.OUT, 'voice-town.mp3'))
