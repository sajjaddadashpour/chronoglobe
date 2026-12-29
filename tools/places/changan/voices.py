"""The recorded voices of Chang'an: python3 tools/places/changan/voices.py <models> [poem] [crowd]

<models> holds the Piper voices ganji and amir (fa_IR; ganji is trained on CC0 recordings), each unpacked in a folder of its name:
github.com/k2-fsa/sherpa-onnx, release tts-models. Needs numpy, scipy, soundfile, onnxruntime, ffmpeg. The tools are those of Persepolis.

poem   the first line of the Middle Persian poem on king Bahram the Splendid: Kay bavad ku peg-e ayed az Hindugan
crowd  a market: syllables like those of Middle Chinese and Sogdian, shuffled, so that it sounds like speech but says nothing

Middle Persian was written without most of its vowels. The vowels follow the usual scholarly spelling, stress is our guess. No specialist
has checked it.
"""
import importlib.util
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
_s = importlib.util.spec_from_file_location('said', os.path.join(HERE, '..', 'persepolis', 'voices.py'))
V = importlib.util.module_from_spec(_s)
_s.loader.exec_module(V)
V.OUT = os.path.join(HERE, '..', '..', '..', 'public', 'places', 'changan')

POEM = [('kˈaj bawˈɑːd,', 'kay bavad', .3), ('kuː pˈeːɡ eː ˈɑːjeːd', 'ku peg e ayed', .25), ('ˈaz hinduːɡˈɑːn?', 'az hindugan', .9)]
V.OPEN = 'ka tsi li ma ŋu ʃi ta ɡa ju pa su nu xa li ʃa ɣu ti mu da ba wa ri na'.split()
V.SHUT = 'kim nam tuŋ pat lak ʃan tsim daŋ mun jap ɡuk laŋ sin tan wan bak nin zan'.split()


def crowd():
    # two voices are enough: they are never heard alone
    say = V.say
    V.say = lambda voice, *a: say('amir' if voice == 'ganji_adabi' else voice, *a)
    V.crowd(24, 26)
    os.replace(os.path.join(V.OUT, 'voice-court.mp3'), os.path.join(V.OUT, 'voice-crowd.mp3'))
    V.say = say


if __name__ == '__main__':
    for job in sys.argv[2:] or ['poem', 'crowd']:
        {'poem': lambda: V.reading(POEM, 'voice-poem.mp3', .8, .2), 'crowd': crowd}[job]()
