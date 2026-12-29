"""The recorded voices of Persepolis: python3 tools/places/persepolis/voices.py <models> [hall] [darius] [xerxes] [crowd]

<models> holds the Piper voices ganji, amir and ganji_adabi (fa_IR, trained on CC0 recordings), each unpacked in a
folder of its name: github.com/k2-fsa/sherpa-onnx, release tts-models. With sherpa-onnx-whisper-small in it too, the
clearest take of each phrase of the reading is picked by machine. Needs numpy, scipy, soundfile, onnxruntime, ffmpeg.

hall   Darius on the tablets found in the Apadana (DPh), read by one voice
darius, xerxes  what is carved in their palaces (DPa and XPe)
crowd  a busy court: the syllables of the inscriptions, shuffled, so that it sounds like the language but says nothing
"""
import difflib
import json
import os
import re
import subprocess
import sys
import tempfile
import unicodedata

import numpy as np
import onnxruntime as ort
import soundfile as sf
from scipy.signal import butter, fftconvolve, resample_poly, sosfilt

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'public', 'places', 'persepolis')
RATE, MODELS, open_voices, takes = 22050, sys.argv[1], {}, {}

# DPh in phonetic script, after de Vaan and Lubotsky 2011. Stress is our guess. Then plain letters, and the pause after it.
HALL = [('θˈɑːti dˌɑːrajawˈaʊʃ xʃˈɑːjaθija.', 'thati darayawaush khshayathiya', .7),
        ('ˈima xʃˈasam, tja ˈadam dɑːrajˈɑːmi.', 'ima khshasam tya adam darayami', .6),
        ('hˈatʃɑː sakˈaɪbiʃ, tjaj pˈara sˈuɡdam.', 'hacha sakaibish tyai para sugdam', .35),
        ('ˈamata jˈɑːtɑː ɑː kuːʃˈɑː.', 'amata yata a kusha', .6),
        ('hˈatʃɑː hindˈaʊ.', 'hacha hindau', .35),
        ('ˈamata jˈɑːtɑː ɑː spardˈɑː.', 'amata yata a sparda', .8),
        ('tjamˈaj ˌahurɑmazdˈɑː frˈɑːbara.', 'tyamai ahuramazda frabara', .35),
        ('hˈaja maθˈiʃta, baɡˈɑːnɑːm.', 'haya mathishta baganam', .9),
        ('mˈɑːm ˌahurɑmazdˈɑː pˈɑːtu.', 'mam ahuramazda patu', .4),
        ('utɑːmˈaj, wˈiθam.', 'utamai witham', .5)]
# DPa, over the king on the doorways of the Palace of Darius, and XPe, from the Palace of Xerxes: whole texts
DARIUS = [('dˌɑːrajawˈaʊʃ,', 'darayawaush', .45),
          ('xʃˈɑːjaθija wˈazrɑka,', 'khshayathiya wazraka', .4),
          ('xʃˈɑːjaθija xʃˌɑːjaθijˈɑːnɑːm,', 'khshayathiya khshayathiyanam', .4),
          ('xʃˈɑːjaθija dahjˈuːnɑːm,', 'khshayathiya dahyunam', .5),
          ('wiʃtˈɑːspahjɑː pˈusa,', 'wishtaspahya pusa', .35),
          ('haxˈɑːmaniʃija,', 'hakhamanishiya', .8),
          ('hˈaja imˈam tˈasaram akˈunaʊʃ.', 'haya imam tasaram akunaush', .5)]
XERXES = [('xʃajˈɑːrʃɑː,', 'khshayarsha', .45),
          ('xʃˈɑːjaθija wˈazrɑka,', 'khshayathiya wazraka', .4),
          ('xʃˈɑːjaθija xʃˌɑːjaθijˈɑːnɑːm,', 'khshayathiya khshayathiyanam', .5),
          ('dˌɑːrajawahˈaʊʃ xʃˈɑːjaθijahjɑː pˈusa,', 'darayawahaush khshayathiyahya pusa', .4),
          ('haxˈɑːmaniʃija.', 'hakhamanishiya', .5)]
OPEN = 'ba ɡa wa ka hu ra dɑː ha ja i bu ti ʃi xʃɑː θi ni pu sa pa hjɑː mɑː da rɑː mi kɑː xʃa tɑː ʃɑː ma wi ta nɑː fra θɑː ku'.split()
SHUT = 'zər maz mɑːm wam jam tim nɑːm wiʃ tɑːs pɑːr mar dah jaʊʃ daj tuʃ xar num ɡɑːm baɪʃ'.split()


def say(voice, sounds, slow=1.25, noise=.5, width=.6):
    if voice not in open_voices:
        m = os.path.join(MODELS, voice, f'fa_IR-{voice}-medium.onnx')
        with open(m + '.json') as fh:
            open_voices[voice] = ort.InferenceSession(m), json.load(fh)['phoneme_id_map']
    run, ids = open_voices[voice]
    n = [*ids['^'], *ids['_'], *(i for c in sounds for i in ids[c] + ids['_']), *ids['$']]
    a = run.run(None, {'input': np.array([n], np.int64), 'input_lengths': np.array([len(n)], np.int64), 'scales': np.array([noise, slow, width], np.float32)})[0].squeeze()
    loud = np.where(np.convolve(abs(a), np.ones(220) / 220, 'same') > .012 * abs(a).max())[0]
    a = a[max(0, loud[0] - 400):loud[-1] + 900]
    return a / np.sqrt((a ** 2).mean()) * .09


def listener():
    d = os.path.join(MODELS, 'sherpa-onnx-whisper-small', 'small-')
    if not os.path.exists(d + 'tokens.txt'):
        return None
    import sherpa_onnx
    r = sherpa_onnx.OfflineRecognizer.from_whisper(encoder=d + 'encoder.int8.onnx', decoder=d + 'decoder.int8.onnx', tokens=d + 'tokens.txt', language='la', num_threads=4)

    def hear(a):
        s = r.create_stream()
        s.accept_waveform(16000, np.concatenate([np.zeros(4000), resample_poly(a, 320, 441), np.zeros(4000)]).astype('float32'))
        r.decode_stream(s)
        return s.result.text
    return hear


def plain(t):
    t = re.sub('[^a-z]', '', unicodedata.normalize('NFKD', t).lower())
    for a, b in ('ksh', 'xsh'), ('kh', 'x'), ('ks', 'x'), ('th', 't'), ('sh', 's'), ('ch', 's'), ('w', 'v'), ('y', 'i'), ('j', 'i'), ('q', 'k'), ('c', 'k'), ('h', ''):
        t = t.replace(a, b)
    return t


def room(a, seconds, wet, seed):
    n = int(RATE * seconds)
    h = np.convolve(np.random.default_rng(seed).normal(size=n) * np.exp(-np.arange(n) / RATE * 6.5 / seconds), np.ones(5) / 5, 'same')
    return np.append(a, np.zeros(n - 1)) + fftconvolve(a, h / np.sqrt((h ** 2).sum())) * wet


def save(name, a, rate):
    a = np.tanh(a / np.percentile(abs(a), 99.8) * .8)
    with tempfile.TemporaryDirectory() as d:
        sf.write(d + '/a.wav', a / abs(a).max() * .8, RATE)
        to = os.path.join(OUT, name)
        subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', d + '/a.wav', '-map_metadata', '-1', '-b:a', rate, to], check=True)
    print(name, round(len(a) / RATE, 1), 's', os.path.getsize(to), 'bytes')


def reading(lines, name, ring=.9, wet=.3):
    hear, out = listener(), []
    for sounds, letters, pause in lines:
        best = takes.get(sounds)  # a phrase that two texts share keeps its best take
        for slow, noise in () if best else ((1.35, .4), (1.2, .35), (1.45, .25), (1.35, .6), (1.5, .5), (1.4, .3), (1.6, .35), (1.3, .75)) if hear else ((1.35, .4),):
            a = say('ganji', sounds, slow, noise, .5)
            got = hear(a) if hear else ''
            fit = difflib.SequenceMatcher(None, plain(letters), plain(got)).ratio()
            if best is None or fit > best[0]:
                best = fit, a, got
        print(round(best[0], 2), letters, '|', best[2])
        takes[sounds] = best
        out += [best[1], np.zeros(int(RATE * pause))]
    save(name, room(np.concatenate(out), ring, wet, 3), '40k')


def hall():
    reading(HALL, 'voice-hall.mp3')


def darius():
    reading(DARIUS, 'voice-darius.mp3', .7, .24)


def xerxes():
    reading(XERXES, 'voice-xerxes.mp3', .8, .27)


def crowd(seconds=30, people=34):
    rng = np.random.default_rng(11)

    def word():
        parts = [str(rng.choice(SHUT if rng.random() < .3 else OPEN)) for _ in range(rng.choice([2, 3, 3, 4]))]
        k = max(0, len(parts) - 2)
        first = (re.search('[aiuɑə]', parts[k]) or re.search('[eoæɛ]', parts[k])).start()  # the stress mark goes before the vowel
        parts[k] = parts[k][:first] + 'ˈ' + parts[k][first:]
        return ''.join(parts)
    n = seconds * RATE
    left, right = np.zeros(n), np.zeros(n)
    for i in range(people):  # each person talks from one spot, in turns, and leaves gaps for an answer
        voice, near, side = ('ganji', 'amir', 'ganji_adabi')[i % 3], rng.uniform(.25, 1) ** 1.6, rng.uniform(-.9, .9)
        pitch = rng.uniform(1.28, 1.5) if i % 4 == 3 else rng.uniform(.86, 1.16)  # higher: smaller, younger people
        at, cut = rng.integers(n), butter(2, [140, 1500 + 3200 * near], 'band', fs=RATE, output='sos')
        end = at + n - RATE
        while at < end:
            line = ' '.join(word() for _ in range(rng.integers(2, 7))) + str(rng.choice(['.', '?', '!', '.']))
            a = say(voice, line, rng.uniform(.95, 1.2) * pitch, .75, .8)
            a = sosfilt(cut, np.interp(np.arange(0, len(a) - 1, pitch), np.arange(len(a)), a)) * near * rng.uniform(.7, 1)
            a = room(a, .7, .25 + .7 * (1 - near), i)
            where = (at + np.arange(len(a))) % n
            left[where] += a * np.sqrt((1 - side) / 2)
            right[(where + 7) % n] += a * np.sqrt((1 + side) / 2)
            at += len(a) + int(RATE * rng.uniform(.3, 3.4))
    both = np.stack([left, right], 1)  # a loop without a seam: the last 1.6 s fade out under the first
    k = int(1.6 * RATE)
    ramp = np.sqrt(np.linspace(0, 1, k))[:, None]
    both = np.concatenate([both, both[:k]])
    both[:k] *= ramp
    both[-k:] *= ramp[::-1]
    save('voice-court.mp3', both, '56k')


if __name__ == '__main__':
    for job in sys.argv[2:] or ['hall', 'darius', 'xerxes', 'crowd']:
        {'hall': hall, 'darius': darius, 'xerxes': xerxes, 'crowd': crowd}[job]()
