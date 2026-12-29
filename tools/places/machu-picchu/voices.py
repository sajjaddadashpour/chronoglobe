"""The murmur of Machu Picchu: python3 tools/places/machu-picchu/voices.py <models>

<models> holds the Piper voices ganji and amir (fa_IR; ganji is trained on CC0 recordings), each unpacked in a folder of its name:
github.com/k2-fsa/sherpa-onnx, release tts-models. Needs numpy, scipy, soundfile, onnxruntime, ffmpeg. The tools are those of Persepolis.

The syllables are cut from ordinary words of Southern Quechua (wasi, a house; yaku, water; sara, maize; ñan, a road; llama) and then shuffled, so that
it sounds like the language and says nothing. The stress is on the last
syllable but one, as Persepolis' crowd() already puts it. Puffed and popped consonants, which the speech of Cuzco has today, are left out: whether it had them then is debated.
"""
import importlib.util
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
_s = importlib.util.spec_from_file_location('said', os.path.join(HERE, '..', 'persepolis', 'voices.py'))
V = importlib.util.module_from_spec(_s)
_s.loader.exec_module(V)
V.OUT = os.path.join(HERE, '..', '..', '..', 'public', 'places', 'machu-picchu')
V.OPEN = 'wa si ja ku sa ra ɲa ʎa ma ta ri mi qa pa tʃa ka ki wi ru na ʎu pi su ti hu tʃi qɑ ri ha tu ni ɲu'.split()
V.SHUT = 'ɲan maj kun wan taq ʎaq sun paj man tʃis raj qan hap tin was jɑq'.split()
say = V.say

if __name__ == '__main__':
    V.say = lambda voice, sounds, slow, *a: say('amir' if voice == 'ganji_adabi' else voice, sounds, slow, *a)  # two voices are enough
    V.crowd(26, 20)
    os.replace(os.path.join(V.OUT, 'voice-court.mp3'), os.path.join(V.OUT, 'voice-town.mp3'))
