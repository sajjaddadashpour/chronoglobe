"""The murmur on the water at Ayutthaya: python3 tools/places/ayutthaya/voices.py <models>

<models> holds kokoro-multi-lang-v1_0 (Kokoro, Apache 2.0; github.com/k2-fsa/sherpa-onnx, release tts-models), unpacked. It has no Siamese voice, so its
Chinese voices, which know tones, speak syllables shaped like Siamese ones, shuffled: it sounds like speech and says nothing. Needs numpy, scipy,
soundfile, onnxruntime, ffmpeg. The room and the murmur come from the tools of Persepolis, the engine from Chang'an. No specialist has checked it.
"""
import importlib.util
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
_s = importlib.util.spec_from_file_location('tang', os.path.join(HERE, '..', 'changan', 'voices.py'))
T = importlib.util.module_from_spec(_s)
_s.loader.exec_module(T)
V = T.V
V.OUT = os.path.join(HERE, '..', '..', '..', 'public', 'places', 'ayutthaya')
V.OPEN = 'mɑ→ nɑ↗ mi→ kʰɑ↘ pɑ→ tʰi↘ xɑ↗ lɛ↗ nə↘ tʰo→ jɑ→ bɑ↘ du→ sə↗ kʰɑ↗ wɑ↘ lo→ ŋɑ→ pʰi↘ ru↗'.split()
V.SHUT = 'nɑm↗ kin→ lɑŋ→ mɑk pʰɑt rən→ dɛŋ→ bɑn↘ tʰɑŋ→ sɑm↗ jɛn→ lot kʰon→ wɑn→ kon↘ xom↗ tɑk lɑj→ mwɑŋ→ sip'.split()

if __name__ == '__main__':
    who, cast = iter(range(10 ** 9)), ['zf_xiaobei', 'zf_xiaoxiao', 'zm_yunjian', 'zf_xiaoyi', 'zm_yunxia', 'zf_xiaoni', 'zm_yunyang']
    V.say = lambda voice, sounds, slow, *a: T.say(cast[next(who) % 7], sounds.replace('ˈ', ''), slow)
    V.crowd(22, 20)
    os.replace(os.path.join(V.OUT, 'voice-court.mp3'), os.path.join(V.OUT, 'voice-market.mp3'))
