"""The murmur of Stonehenge: python3 tools/places/stonehenge/voices.py <models> [village] [circle]

<models> holds the Piper voices ganji and amir (fa_IR; ganji is trained on CC0 recordings), each unpacked in a folder of its name:
github.com/k2-fsa/sherpa-onnx, release tts-models. Needs numpy, scipy, soundfile, onnxruntime, ffmpeg. The tools are those of Persepolis.

Nobody knows what language was spoken here: it was never written, and it left no word that we can be sure of. So the syllables are invented, and are
meant to sound like no language that has a name. village: people at work and at table. circle: fewer people, lower and slower.
"""
import importlib.util
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
_s = importlib.util.spec_from_file_location('said', os.path.join(HERE, '..', 'persepolis', 'voices.py'))
V = importlib.util.module_from_spec(_s)
_s.loader.exec_module(V)
V.OUT = os.path.join(HERE, '..', '..', '..', 'public', 'places', 'stonehenge')
V.OPEN = 'mu ni la hu wa tuː ka du ri nuː ba lu ha ti wuː ɡa ma nu li pu sa ruː i u muː na'.split()
V.SHUT = 'hun tar mil duk war nim ɡal rut ham bal lun kas mur tin dal hum'.split()
say = V.say


def crowd(name, seconds, people, slower=1.):
    # two voices are enough: they are never heard alone
    V.say = lambda voice, sounds, slow, *a: say('amir' if voice == 'ganji_adabi' else voice, sounds, slow * slower, *a)
    V.crowd(seconds, people)
    os.replace(os.path.join(V.OUT, 'voice-court.mp3'), os.path.join(V.OUT, name))


if __name__ == '__main__':
    for job in sys.argv[2:] or ['village', 'circle']:
        {'village': lambda: crowd('voice-village.mp3', 26, 24), 'circle': lambda: crowd('voice-circle.mp3', 22, 9, 1.18)}[job]()
