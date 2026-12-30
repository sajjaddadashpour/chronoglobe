"""The surfaces of Todaiji: painted and bare cypress, lime plaster, grey tile, granite, trodden yellow earth, woven silk.

    python3 tools/places/todaiji/surfaces.py [picture to look at]      # numpy, pillow

Most are made by the rules of Chang'an (changan/surfaces.py), whose buildings used the same materials; rock and bark roofing come from those of Hwaseong. The colours of
the place are set in model.mjs. Scans under them are CC0 (Poly Haven, ambientCG); none shows Japan.
"""
import importlib.util
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


def other(slug):
    s = importlib.util.spec_from_file_location(slug + '_surfaces', os.path.join(HERE, '..', slug, 'surfaces.py'))
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


C, H = other('changan'), other('hwaseong')
C.OUT = os.path.join(HERE, '..', '..', '..', 'public', 'places', 'todaiji', 'surfaces')
C.KINDS = tuple(H.rock if f.__name__ == 'rock' else H.limestone if f.__name__ == 'limestone' else f for f in C.KINDS) + (H.thatch,)
C.TONE = {k: v for k, v in C.TONE.items() if k not in ('rock', 'limestone')}

UNUSED = ('ashlar', 'mudbrick')  # nothing here is made of them: their place in the pile stays, but empty, so that the others keep their numbers


def empty():
    from PIL import Image
    names = [q['name'] for q in json.load(open(os.path.join(C.OUT, 'surfaces.json'), encoding='utf-8'))['layers']]
    for f, quality in (('colour', 78), ('slope-x', 62), ('slope-y', 62), ('hollow', 42)):
        im = Image.open(os.path.join(C.OUT, f + '.webp')).convert('RGB')
        w = im.width
        for n in UNUSED:
            i = names.index(n)
            im.paste(im.crop((0, i * w, w, (i + 1) * w)).resize((1, 1), Image.BOX).getpixel((0, 0)), (0, i * w, w, (i + 1) * w))
        im.save(os.path.join(C.OUT, f + '.webp'), quality=quality, method=6)


if __name__ == '__main__':
    if sys.argv[1:2] != ['empty']:
        C.main()
    empty()
