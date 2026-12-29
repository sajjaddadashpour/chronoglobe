"""The recorded voices of Carthage: python3 tools/places/carthage/voices.py <models> [hanno] [crowd]

<models> holds the Piper voices ganji and amir (fa_IR; ganji is trained on CC0 recordings), each unpacked in a folder of its name:
github.com/k2-fsa/sherpa-onnx, release tts-models. Needs numpy, scipy, soundfile, onnxruntime, ffmpeg. The tools are those of Persepolis.

hanno  the first line of Punic that Hanno says in the comedy Poenulus of Plautus, about 190 BCE
crowd  a quay and a market: syllables of such words, shuffled, so that it sounds like the language but says nothing

Punic was written without vowels. Here they follow the Latin spelling of the play (yth alonim ualonuth sicorathi symacom syth). Copyists
who knew no Punic handed it down, so scholars mend it in different ways, and stress is our guess. No specialist has checked it.
"""
import importlib.util
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
_s = importlib.util.spec_from_file_location('said', os.path.join(HERE, '..', 'persepolis', 'voices.py'))
V = importlib.util.module_from_spec(_s)
_s.loader.exec_module(V)
V.OUT = os.path.join(HERE, '..', '..', '..', 'public', 'places', 'carthage')

HANNO = [('ʔˈit ʔaloːnˈiːm', 'yth alonim', .25), ('waʔaloːnˈuːt,', 'ualonuth', .5), ('siqaːrˈaːti', 'sicorathi', .2), ('ʃimaqˈoːm zˈiːt.', 'symacom syth', .8)]
V.OPEN = 'ʔa lu: ni wa nu: si qa ra: ti ʃi ma ku zi ba ʕa la mi bu du: ʔi li ha ka ru mu: ta ʃa'.replace(':', 'ː').split()
V.SHUT = 'nim nut qum zit bal kart dam mil ʕan ʔit bin bat ʃuf rab lak tin sar'.split()


def crowd():
    # two voices are enough: they are never heard alone
    say = V.say
    V.say = lambda voice, *a: say('amir' if voice == 'ganji_adabi' else voice, *a)
    V.crowd(24, 26)
    os.replace(os.path.join(V.OUT, 'voice-court.mp3'), os.path.join(V.OUT, 'voice-crowd.mp3'))
    V.say = say


if __name__ == '__main__':
    for job in sys.argv[2:] or ['hanno', 'crowd']:
        {'hanno': lambda: V.reading(HANNO, 'voice-hanno.mp3', .5, .12), 'crowd': crowd}[job]()
