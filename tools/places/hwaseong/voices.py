"""The murmur of the market street of Suwon: python3 tools/places/hwaseong/voices.py <models>

<models> holds a folder `supertonic`: sherpa-onnx-supertonic-tts-int8-2026-03-06 from github.com/k2-fsa/sherpa-onnx, release tts-models, unpacked. It is
Supertonic 2, a voice made in Korea that speaks Korean (model: OpenRAIL-M). Needs numpy, scipy, soundfile, sherpa_onnx, ffmpeg. The tools are those of Persepolis.

Many people say old, everyday Korean words (rice, salt, ox, straw shoes, how much, over here) in an order without sense, over each other, so that it sounds
like a Korean market and says nothing. How people of Suwon spoke in 1797 was never heard by anyone alive.
"""
import importlib.util
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
_s = importlib.util.spec_from_file_location('said', os.path.join(HERE, '..', 'persepolis', 'voices.py'))
V = importlib.util.module_from_spec(_s)
_s.loader.exec_module(V)
V.OUT = os.path.join(HERE, '..', '..', '..', 'public', 'places', 'hwaseong')
WORDS = '쌀 소금 짚신 놋그릇 무명 비단 황소 나무 항아리 떡 국밥 장터 사람 어머니 할아버지 아이 아침 저녁 오늘 내일 한 냥 두 냥 서 푼 닷 섬'.split()
SAID = '얼마요 이리 오시오 여기 있소 어서 오시게 많이 주시오 그렇지요 아이고 좋구려 비싸구려 가져가오 어디 가시오 비가 오려나 그만하면 됐소'.split()


def main():
    import sherpa_onnx as so
    from scipy.signal import resample_poly
    d = os.path.join(sys.argv[1], 'supertonic')
    f = lambda n: os.path.join(d, n)
    m = so.OfflineTtsSupertonicModelConfig(duration_predictor=f('duration_predictor.int8.onnx'), text_encoder=f('text_encoder.int8.onnx'), vector_estimator=f('vector_estimator.int8.onnx'),
                                           vocoder=f('vocoder.int8.onnx'), tts_json=f('tts.json'), unicode_indexer=f('unicode_indexer.bin'), voice_style=f('voice.bin'))
    tts = so.OfflineTts(so.OfflineTtsConfig(model=so.OfflineTtsModelConfig(supertonic=m, num_threads=4)))
    rng, count = np.random.default_rng(1797), [0]

    def say(voice, sounds, slow, *_):
        words = [str(rng.choice(WORDS if rng.random() < .6 else SAID)) for _ in range(rng.integers(2, 6))]
        c = so.GenerationConfig()
        c.sid, c.speed, c.num_steps, c.extra = count[0] % tts.num_speakers, 1.05, 5, {'lang': 'ko'}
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
