"""The recorded voices of Ugarit: python3 tools/places/ugarit/voices.py <models> [priest] [square]

<models> holds the Piper voices ganji, amir and ganji_adabi, as for tools/places/persepolis/voices.py, whose tools this uses.
Ugaritic was written almost without vowels. The vowels, the stress and the speed below are our reconstruction, worked out
from related languages; the sounds that a Farsi voice does not know (the deep h, the hard s) are said with its nearest one.

priest  the message of Baal, "the word of the tree and the whisper of the stone" (KTU 1.3 III 20-26), read by one voice
square  a street with people: the syllables of those lines, shuffled, so that it sounds like the language but says nothing
"""
import importlib.util
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location('voices', os.path.join(HERE, '..', 'persepolis', 'voices.py'))
V = importlib.util.module_from_spec(spec)
spec.loader.exec_module(V)
V.OUT = os.path.join(HERE, '..', '..', '..', 'public', 'places', 'ugarit')

# dm rgm it ly w argmk / hwt w atnyk / rgm 's w lhsht abn / tant shmm 'm ars / thmt 'mn kbkbm / abn brq dl td' shmm
BAAL = [('dam rˈiɡmu ʔˈiːθu lˈajja,', 'dam rigmu ithu layya', .4),
        ('wa ʔˌarɡumˈuki.', 'wa argumuki', .6),
        ('huwˈaːtu, wa ʔaθnˈijuki.', 'huwatu wa athniyuki', .8),
        ('rˈiɡmu ʔˈisˤi, wa laxˈaʃtu ʔˈabni.'.replace('ˤ', ''), 'rigmu isi wa lakhashtu abni', .8),
        ('tuʔˈantu ʃamˈiːma ʔˈimma ʔˈarsi.', 'tuantu shamima imma arsi', .6),
        ('tahˈɑːmati ʔˈimmana kabkabˈiːma.', 'tahamati immana kabkabima', .9),
        ('ʔabˈiːnu bˈarqa, dɑː lɑː tˈidaʔu ʃamˈuːma.', 'abinu barqa da la tida shamuma', .5)]
V.OPEN = 'ba wa la ʔa ʔi ʔu ri ɡu mu ki hu tu ni ju ka da ti ʃa ʃi ma mi na nu ta hɑː mɑː bi baː qa ru si sa ha xa ja li ʔaː θu θa diː ʔiː'.split()
V.SHUT = 'dam riɡ lam ʔab ʔim bar ʔar kab maː ʃiː tan niː xaʃ ʔil bin mal ʔum θab ruː'.split()


def square():
    V.crowd(24, 16)
    os.replace(os.path.join(V.OUT, 'voice-court.mp3'), os.path.join(V.OUT, 'voice-square.mp3'))


if __name__ == '__main__':
    for job in sys.argv[2:] or ['priest', 'square']:
        {'priest': lambda: V.reading(BAAL, 'voice-priest.mp3', .5, .16), 'square': square}[job]()
