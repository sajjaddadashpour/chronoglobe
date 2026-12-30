"""The recorded voices of Chang'an: python3 tools/places/changan/voices.py <models> [poem] [crowd]

<models> holds kokoro-multi-lang-v1_0 (Kokoro, Apache 2.0; github.com/k2-fsa/sherpa-onnx, release tts-models), unpacked. Its Chinese voices speak.
Needs numpy, scipy, soundfile, onnxruntime, ffmpeg. The room and the murmur come from the tools of Persepolis.

poem   four lines of Su Weidao's lantern poem in the sounds of Middle Chinese, after the spellings of Baxter and Sagart (2014)
crowd  a market: syllables like those of Middle Chinese, shuffled, so that it sounds like speech but says nothing

Tang Chinese had four tones. Which word had which is known, how they sounded is not: level, rising and falling here are our guess, and words of the
fourth, 'entering' tone end short on p, t or k. No specialist has checked it.
"""
import importlib.util
import os
import sys

import numpy as np
import onnxruntime as ort

HERE = os.path.dirname(os.path.abspath(__file__))
_s = importlib.util.spec_from_file_location('said', os.path.join(HERE, '..', 'persepolis', 'voices.py'))
V = importlib.util.module_from_spec(_s)
_s.loader.exec_module(V)
V.OUT = os.path.join(HERE, '..', '..', '..', 'public', 'places', 'changan')

# 火樹銀花合, 星橋鐵鎖開, 暗塵隨馬去, 明月逐人來: xwaX dzyuH ngin xwae hop, seng gjew thet swaX khoj, 'omH drin zjwe maeX khjoH, mjaeng ngjwot drjuwk nyin loj
POEM = ['xwɑ↗ dʒju↘ ŋin→ xwæ→ ɣəp.', 'seŋ→ ɡjɛw→ tʰɛt swɑ↗ kʰəj→.', 'ʔəm↘ ɖin→ zwje→ mæ↗ kʰjo↘.', 'mjæŋ→ ŋwjət ɖjuk ɲin→ ləj→.']
V.OPEN = 'kɑ→ tsi↗ li→ mæ↗ ŋu→ ʃi↘ tɑ→ ɡɑ→ ju↗ pɑ↘ su→ nu↗ xwɑ→ ljew→ ʃæ→ kʰəj→ mu↘ dɑ→ ləj→ ɲo→'.split()
V.SHUT = 'kim→ nɑm→ tuŋ→ pat lak ʃæn↗ tsʰin→ dɑŋ↘ mun→ ɲit ŋjət lɑŋ→ sin→ tʰɑn→ ɖjuk hop ɡjɛŋ→ mjæŋ→'.split()
engine = {}


def say(voice, sounds, slow=1.0, *_):
    if not engine:
        k = os.path.join(V.MODELS, 'kokoro-multi-lang-v1_0')
        run = ort.InferenceSession(k + '/model.onnx')
        names = run.get_modelmeta().custom_metadata_map['speaker_names'].split(',')
        with open(k + '/tokens.txt', encoding='utf-8') as fh:
            ids = {line.rstrip('\n').rsplit(' ', 1)[0]: int(line.rsplit(' ', 1)[1]) for line in fh}
        engine.update(run=run, ids=ids, style={n: s for n, s in zip(names, np.fromfile(k + '/voices.bin', np.float32).reshape(len(names), -1, 1, 256))})
    n = [engine['ids'][c] for c in sounds]
    a = engine['run'].run(None, {'tokens': np.array([[0, *n, 0]], np.int64), 'style': engine['style'][voice][len(n)], 'speed': np.array([1 / slow], np.float32)})[0].squeeze()
    a = np.interp(np.arange(0, len(a) - 1, 24000 / V.RATE), np.arange(len(a)), a)
    loud = np.where(np.convolve(abs(a), np.ones(220) / 220, 'same') > .012 * abs(a).max())[0]
    a = a[max(0, loud[0] - 400):loud[-1] + 900]
    return a / np.sqrt((a ** 2).mean()) * .09


def poem():
    out = []
    for line, pause in zip(POEM, (.55, .85, .55, .9)):
        out += [say('zm_yunjian', line, 1.5), np.zeros(int(V.RATE * pause))]
    V.save('voice-poem.mp3', V.room(np.concatenate(out), .8, .2, 3), '40k')


def crowd():
    who = iter(range(10 ** 9))
    cast = ['zm_yunjian', 'zf_xiaobei', 'zm_yunxi', 'zm_yunyang', 'zf_xiaoxiao', 'zm_yunxia', 'zf_xiaoyi']
    V.say = lambda voice, sounds, slow, *a: say(cast[next(who) % 7], sounds.replace('ˈ', ''), slow)
    V.crowd(24, 22)
    os.replace(os.path.join(V.OUT, 'voice-court.mp3'), os.path.join(V.OUT, 'voice-crowd.mp3'))


if __name__ == '__main__':
    for job in sys.argv[2:] or ['poem', 'crowd']:
        {'poem': poem, 'crowd': crowd}[job]()
