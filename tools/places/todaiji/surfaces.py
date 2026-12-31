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

def lacquer(S, rng):
    """Cypress under a thin coat of vermilion: the grain stands through the paint in long lines, the spear plane left shallow leaf-shaped strokes, and the wood has split a little as it dried."""
    size = 1.4
    line, fine, band = C.noise(rng, 2, 14, .6, .05, 1), C.noise(rng, 6, 60, .5, .12, 1), C.noise(rng, 1, 5, 1, .09, 1)
    stroke = C.noise(rng, 5, 11, .4, .45, 1)
    split = C.step(2.35, 2.9, C.noise(rng, 2, 9, .2, .016, 1)) * C.step(.0, 1.1, C.noise(rng, 1, 5))
    thin = C.step(.9, 2.6, line + .5 * C.noise(rng, 2, 9, 1, .4, 1))
    c = C.np.ones((C.N, C.N, 3)) * .62 * (1 + .075 * line + .035 * fine + .035 * band + .015 * stroke)[..., None]
    c = C.paint(c, (150, 128, 104), .16 * thin)
    c = C.shade(c, 1 - .62 * split)
    a, b = C.slopes(.00042 * line + .00010 * fine + .0007 * band + .00075 * stroke - .0045 * split, size)
    return c, a, b, 1 - .6 * split - .05 * C.np.clip(-line, 0, 2), size


def plaster(S, rng):
    """Lime plaster of a great hall: nearly even, polished with a trowel in long low strokes, with hair-thin cracks and a little grey where rain ran."""
    size = 3.4
    sweep = C.warp(C.noise(rng, 4, 40, 1.1, 1, .22), 14 * C.noise(rng, 1, 3), 18 * C.noise(rng, 1, 3))
    crack = C.cracks(rng, 7, .0006, 2, 30, 50) * C.step(.5, 1.6, C.noise(rng, 1, 6))
    fleck = C.step(2.7, 3.2, C.noise(rng, 90, 330, .3))
    run = C.step(1.0, 2.6, C.noise(rng, 6, 70, .9, 1, .05)) * C.step(.0, 1.2, C.noise(rng, 1, 4))
    c = C.np.ones((C.N, C.N, 3)) * C.np.array((.80, .755, .665))
    c = C.shade(c, 1 + .012 * sweep + .014 * C.noise(rng, 1, 4, 1.2) + .010 * C.noise(rng, 60, 400, .3), 1 - .05 * run, 1 - .28 * crack, 1 - .10 * fleck)
    a, b = C.slopes(.0011 * sweep + .0010 * C.noise(rng, 1, 4, 1.2) + .00004 * C.noise(rng, 60, 400, .3) - .0010 * crack, size)
    return c, a, b, .95 - .5 * crack, size


C.KINDS = tuple({'lacquer': lacquer, 'plaster': plaster}.get(f.__name__, f) for f in C.KINDS)
C.lacquer, C.plaster = lacquer, plaster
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
