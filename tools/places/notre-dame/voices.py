"""The murmur of the square before Notre-Dame: python3 tools/places/notre-dame/voices.py <models>

<models> holds a folder `supertonic`: sherpa-onnx-supertonic-tts-int8-2026-03-06 from github.com/k2-fsa/sherpa-onnx, release tts-models, unpacked. It is
Supertonic 2, a voice that speaks French (model: OpenRAIL-M). Needs numpy, scipy, soundfile, sherpa_onnx, ffmpeg. The tools are those of Persepolis.

Many people say old, everyday French words (bread, salt, wine, how much, come here), in the spelling of the Paris street cries of the 1200s where that can be read
aloud, in an order without sense and over each other: it sounds like a French market and says nothing. The voice speaks as people do now. How Paris sounded in 1258 no
one alive has heard: many letters that are silent today were still spoken.
"""
import importlib.util
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
_s = importlib.util.spec_from_file_location('said', os.path.join(HERE, '..', 'persepolis', 'voices.py'))
V = importlib.util.module_from_spec(_s)
_s.loader.exec_module(V)
V.OUT = os.path.join(HERE, '..', '..', '..', 'public', 'places', 'notre-dame')
WORDS = 'pain|vin|sel|oeufs|fromage|poules|harengs|charbon|bois|toile|chandelle|pierre|Seine|mère|père|enfant|matin|vêpres|dimanche|un denier|deux sous|trois deniers|une livre'.split('|')
SAID = 'combien|venez ici|or çà|par ma foi|bonnes gens|voyez donc|trop cher|prenez garde|où allez-vous|Dieu vous garde|chauds pâtés|bon vin nouveau|il va pleuvoir'.split('|')


def main():
    import sherpa_onnx as so
    from scipy.signal import resample_poly
    d = os.path.join(sys.argv[1], 'supertonic')
    f = lambda n: os.path.join(d, n)
    m = so.OfflineTtsSupertonicModelConfig(duration_predictor=f('duration_predictor.int8.onnx'), text_encoder=f('text_encoder.int8.onnx'), vector_estimator=f('vector_estimator.int8.onnx'),
                                           vocoder=f('vocoder.int8.onnx'), tts_json=f('tts.json'), unicode_indexer=f('unicode_indexer.bin'), voice_style=f('voice.bin'))
    tts = so.OfflineTts(so.OfflineTtsConfig(model=so.OfflineTtsModelConfig(supertonic=m, num_threads=4)))
    rng, count = np.random.default_rng(1258), [0]

    def say(voice, sounds, slow, *_):
        words = [str(rng.choice(WORDS if rng.random() < .6 else SAID)) for _ in range(rng.integers(2, 6))]
        c = so.GenerationConfig()
        c.sid, c.speed, c.num_steps, c.extra = count[0] % tts.num_speakers, 1.05, 5, {'lang': 'fr'}
        count[0] += 1
        a = tts.generate(' '.join(words) + sounds[-1], c)
        a = resample_poly(np.array(a.samples, np.float32), 1, a.sample_rate // V.RATE)
        loud = np.where(np.convolve(abs(a), np.ones(220) / 220, 'same') > .012 * abs(a).max())[0]
        a = a[max(0, loud[0] - 400):loud[-1] + 900]
        return a / np.sqrt((a ** 2).mean()) * .09
    V.say = say
    V.crowd(26, 20)
    os.replace(os.path.join(V.OUT, 'voice-court.mp3'), os.path.join(V.OUT, 'voice-town.mp3'))


if __name__ == '__main__':
    main()
