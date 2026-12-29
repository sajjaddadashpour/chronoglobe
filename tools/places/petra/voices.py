"""The recorded voices of Petra: python3 tools/places/petra/voices.py <models> [king] [society] [crowd]

<models> holds the Piper voices ganji and amir (fa_IR; ganji is trained on CC0 recordings), each unpacked in a folder of its name:
github.com/k2-fsa/sherpa-onnx, release tts-models. Needs numpy, scipy, soundfile, onnxruntime, ffmpeg. The tools are those of Persepolis.

king     the title of Aretas IV as his coins write it
society  the carved prayer of the dining society (inscription.py)
crowd    a busy street: syllables of such words, shuffled, so that it sounds like the language but says nothing

Nabataean Aramaic was written almost without vowels. The vowels here follow the Aramaic of the same centuries and Greek spellings of the names
(Aretas, Obodas); stress is our guess. No specialist has checked them.
"""
import importlib.util
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
_s = importlib.util.spec_from_file_location('said', os.path.join(HERE, '..', 'persepolis', 'voices.py'))
V = importlib.util.module_from_spec(_s)
_s.loader.exec_module(V)
V.OUT = os.path.join(HERE, '..', '..', '..', 'public', 'places', 'petra')

KING = [('ħaːrˈetat,', 'haretat', .45), ('mˈalik nˈabatu,', 'malik nabatu', .6), ('rˈaːħem ʕammˈeh.', 'rahem ammeh', .9), ('ʃuqˈajlat,', 'shuqailat', .4), ('malkˈat nˈabatu.', 'malkat nabatu', .5)]
SOCIETY = [('dakˈiːr,', 'dakir', .3), ('ʕubˈajdu bar waqˈiːhʔel,', 'ubaydu bar waqihel', .5), ('waħabrˈoːhiː,', 'wahabrohi', .4), ('marzˈaħ ʕubˈoːdat,', 'marzah ubodat', .3), ('ʔalaːhˈaː.', 'alaha', .6)]
V.OPEN = 'da ki ba ra wa qi hi ħa bi ru la ha: ma za ʕu bu ʃa li ta: na bi tu mi di ja: ru ʔa li sa wi nu'.replace(':', 'ː').split()
V.SHUT = 'bar mal kat raħ mar zaħ ʕam nab ʃuq jam dak wan lat sim tar hab ʕal bid'.split()


def crowd():
    # two voices are enough: they are never heard alone
    say = V.say
    V.say = lambda voice, *a: say('amir' if voice == 'ganji_adabi' else voice, *a)
    V.crowd(24, 26)
    os.replace(os.path.join(V.OUT, 'voice-court.mp3'), os.path.join(V.OUT, 'voice-crowd.mp3'))
    V.say = say


if __name__ == '__main__':
    for job in sys.argv[2:] or ['king', 'society', 'crowd']:
        {'king': lambda: V.reading(KING, 'voice-king.mp3', .9, .34), 'society': lambda: V.reading(SOCIETY, 'voice-society.mp3', .5, .12), 'crowd': crowd}[job]()
