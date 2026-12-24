"""The recorded voices of the House of the Vettii: python3 tools/places/vettii/voices.py <models> [hall] [night] [vines] [crowd]

<models> holds the Piper voice riccardo (vits-piper-it_IT-riccardo-x_low, trained from scratch on the M-AILABS readings),
unpacked: github.com/k2-fsa/sherpa-onnx, release tts-models. With sherpa-onnx-whisper-small in it too, the clearest take of
each phrase is picked by machine. Needs numpy, scipy, soundfile, onnxruntime, ffmpeg.

The voice is fed sounds, not letters, so an Italian speaker says Latin the way scholars reconstruct it for this time:
c is always k, v is w, ae is ai, and long vowels are held. In verse the final -um before a vowel is swallowed.

hall   the opening of Virgil's Aeneid
night  Pliny the Younger on the dark (Letters 6.20)
vines  Martial on Vesuvius after the eruption (Epigrams 4.44, first and last two lines)
crowd  a street: Latin syllables, shuffled, so that it sounds like the language but says nothing
"""
import difflib
import json
import os
import re
import subprocess
import sys
import tempfile

import numpy as np
import onnxruntime as ort
import soundfile as sf
from scipy.signal import butter, fftconvolve, sosfilt

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'public', 'places', 'vettii')
RATE, MODELS, VOICE = 16000, sys.argv[1], {}

# sounds, plain letters for the listener, pause after it in seconds
HALL = [('ˈarma wirˈũːkwe kˈanoː,', 'arma virumque cano', .35),
        ('trˈɔjjaj kwiː prˈiːmus ab ˈoːriːs,', 'troiae qui primus ab oris', .45),
        ('iːtˈaliam fˈaːtoː prˈofuɡus,', 'italiam fato profugus', .35),
        ('laːwˈiːniakwe wˈeːnit lˈiːtora.', 'laviniaque venit litora', .8),
        ('mˈultũː ˈillɛ et tˈɛrriːs jaktˈaːtus et ˈaltoː,', 'multum ille et terris iactatus et alto', .45),
        ('wiː sˈupɛrũː,', 'vi superum', .25),
        ('sˈajwaj mˈɛmorẽː juːnˈoːnis ˈob ˈiːrãː.', 'saevae memorem iunonis ob iram', .6)]
NIGHT = [('wˈiks konsiːdeːrˈaːmus,', 'vix consideramus', .35),
         ('ˈɛt nˈɔks,', 'et nox', .4),
         ('noːn kwˈaːlis inlˈuːnis awt nˈuːbila,', 'non qualis inlunis aut nubila', .35),
         ('sˈɛd kwˈaːlis in lˈɔkiːs klˈawsiːs,', 'sed qualis in locis clausis', .25),
         ('lˈuːmine ekstˈiːŋktoː.', 'lumine exstincto', .9),
         ('awdˈiːreːs ululˈaːtuːs feːminˈaːrũː,', 'audires ululatus feminarum', .35),
         ('iːnfˈantũː kwiːriːtˈaːtuːs,', 'infantum quiritatus', .35),
         ('klaːmˈoːreːs wirˈoːrũː.', 'clamores virorum', .8)]
VINES = [('hˈiːk ˈɛst pampˈineiːs wˈiridis mˈɔdo wˈɛsbius ˈumbriːs.', 'hic est pampineis viridis modo vesbius umbris', .5),
         ('prˈɛssɛrat hˈiːk mˈadidoːs nˈoːbilis ˈuːwa lˈakuːs.', 'presserat hic madidos nobilis uva lacus', 1.1),
         ('kˈuːŋkta jˈakɛnt flˈammiːs,', 'cuncta iacent flammis', .3),
         ('ˈɛt trˈistiː mˈɛrsa fawˈiːllaː.', 'et tristi mersa favilla', .6),
         ('nˈɛk sˈupɛriː wˈɛllɛnt hok likuˈissɛ sˈibiː.', 'nec superi vellent hoc licuisse sibi', .6)]
OPEN = 'ba ka da ɡa la ma na pa ra ta wa keː deː leː meː neː reː teː weː ki di li mi ni ri ti si koː doː loː moː noː roː toː ku du lu mu nu ru tu kwa kwe kwi'.split()
SHUT = 'bus tur mus tis rũː nũː tẽː kum sus lis ent ant est kwid nek sed hik mult pos ter wir dus'.split()


def say(sounds, slow=1.25, noise=.4, width=.6):
    if not VOICE:
        m = os.path.join(MODELS, 'vits-piper-it_IT-riccardo-x_low', 'it_IT-riccardo-x_low.onnx')
        with open(m + '.json') as fh:
            VOICE['ids'] = json.load(fh)['phoneme_id_map']
        VOICE['run'] = ort.InferenceSession(m)
    ids = VOICE['ids']
    sounds = sounds.replace('ũː', 'uːm').replace('ẽː', 'em').replace('ãː', 'am')  # this voice has no nasal vowels
    n = [*ids['^'], *ids['_'], *(i for c in sounds for i in ids[c] + ids['_']), *ids['$']]
    a = VOICE['run'].run(None, {'input': np.array([n], np.int64), 'input_lengths': np.array([len(n)], np.int64), 'scales': np.array([noise, slow, width], np.float32)})[0].squeeze()
    loud = np.where(np.convolve(abs(a), np.ones(160) / 160, 'same') > .012 * abs(a).max())[0]
    a = a[max(0, loud[0] - 300):loud[-1] + 700]
    return a / np.sqrt((a ** 2).mean()) * .09


def listener():
    d = os.path.join(MODELS, 'sherpa-onnx-whisper-small', 'small-')
    if not os.path.exists(d + 'tokens.txt'):
        return None
    import sherpa_onnx
    r = sherpa_onnx.OfflineRecognizer.from_whisper(encoder=d + 'encoder.int8.onnx', decoder=d + 'decoder.int8.onnx', tokens=d + 'tokens.txt', language='la', num_threads=4)

    def hear(a):
        s = r.create_stream()
        s.accept_waveform(RATE, np.concatenate([np.zeros(4000), a, np.zeros(4000)]).astype('float32'))
        r.decode_stream(s)
        return s.result.text
    return hear


def plain(t):
    t = re.sub('[^a-z]', '', t.lower())
    for a, b in ('ae', 'ai'), ('qu', 'kw'), ('c', 'k'), ('v', 'w'), ('j', 'i'), ('y', 'i'), ('x', 'ks'), ('h', ''):
        t = t.replace(a, b)
    return re.sub(r'(.)\1', r'\1', t)


def room(a, seconds, wet, seed):
    n = int(RATE * seconds)
    h = np.convolve(np.random.default_rng(seed).normal(size=n) * np.exp(-np.arange(n) / RATE * 6.5 / seconds), np.ones(4) / 4, 'same')
    return np.append(a, np.zeros(n - 1)) + fftconvolve(a, h / np.sqrt((h ** 2).sum())) * wet


def save(name, a, rate):
    a = np.tanh(a / np.percentile(abs(a), 99.8) * .8)
    with tempfile.TemporaryDirectory() as d:
        sf.write(d + '/a.wav', a / abs(a).max() * .8, RATE)
        to = os.path.join(OUT, name)
        subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', d + '/a.wav', '-map_metadata', '-1', '-ar', '22050', '-b:a', rate, to], check=True)
    print(name, round(len(a) / RATE, 1), 's', os.path.getsize(to), 'bytes')


def reading(lines, name, ring, wet):
    hear, out = listener(), []
    for sounds, letters, pause in lines:
        best = None
        for slow, noise in ((1.3, .4), (1.2, .35), (1.4, .25), (1.3, .6), (1.45, .5), (1.35, .3)) if hear else ((1.3, .4),):
            a = say(sounds, slow, noise, .5)
            got = hear(a) if hear else ''
            fit = difflib.SequenceMatcher(None, plain(letters), plain(got)).ratio()
            if best is None or fit > best[0]:
                best = fit, a, got
        print(round(best[0], 2), letters, '|', best[2])
        out += [best[1], np.zeros(int(RATE * pause))]
    save(name, room(np.concatenate(out), ring, wet, 3), '40k')


def crowd(seconds=24, people=22):
    rng = np.random.default_rng(79)

    def word():
        parts = [str(rng.choice(SHUT if rng.random() < .3 else OPEN)) for _ in range(rng.choice([2, 2, 3, 4]))]
        k = max(0, len(parts) - 2)
        first = re.search('[aeiuoũẽ]', parts[k]).start()
        parts[k] = parts[k][:first] + 'ˈ' + parts[k][first:]
        return ''.join(parts)
    n = seconds * RATE
    left, right = np.zeros(n), np.zeros(n)
    for i in range(people):  # each person talks from one spot, in turns, and leaves gaps for an answer
        near, side = rng.uniform(.25, 1) ** 1.6, rng.uniform(-.9, .9)
        pitch = rng.uniform(1.3, 1.6) if i % 2 else rng.uniform(.84, 1.14)  # one recorded voice, made higher or lower
        at, cut = rng.integers(n), butter(2, [140, 1500 + 3200 * near], 'band', fs=RATE, output='sos')
        end = at + n - RATE
        while at < end:
            line = ' '.join(word() for _ in range(rng.integers(2, 7))) + str(rng.choice(['.', '?', '!', '.']))
            a = say(line, rng.uniform(.95, 1.2) * pitch, .75, .8)
            a = sosfilt(cut, np.interp(np.arange(0, len(a) - 1, pitch), np.arange(len(a)), a)) * near * rng.uniform(.7, 1)
            a = room(a, .6, .25 + .6 * (1 - near), i)
            where = (at + np.arange(len(a))) % n
            left[where] += a * np.sqrt((1 - side) / 2)
            right[(where + 5) % n] += a * np.sqrt((1 + side) / 2)
            at += len(a) + int(RATE * rng.uniform(.3, 3.4))
    both = np.stack([left, right], 1)  # a loop without a seam: the last 1.6 s fade out under the first
    k = int(1.6 * RATE)
    ramp = np.sqrt(np.linspace(0, 1, k))[:, None]
    both = np.concatenate([both, both[:k]])
    both[:k] *= ramp
    both[-k:] *= ramp[::-1]
    save('voice-street.mp3', both, '48k')


if __name__ == '__main__':
    for job in sys.argv[2:] or ['hall', 'night', 'vines', 'crowd']:
        {'hall': lambda: reading(HALL, 'voice-hall.mp3', .7, .22), 'night': lambda: reading(NIGHT, 'voice-night.mp3', .8, .25),
         'vines': lambda: reading(VINES, 'voice-vines.mp3', .35, .1), 'crowd': crowd}[job]()
