"""Half-size pictures for phones: python3 tools/places/phones.py [slug ...]     needs pillow
Writes small/<name>.webp beside each large picture, for the shared surfaces and for each place. The viewer draws phones at half
size anyway, so they need not fetch the rest. Run it after textures.py, reliefs.py or people.py."""
import json
import os
import sys
from PIL import Image

HOME = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'public', 'places')
Image.MAX_IMAGE_PIXELS = None
QUALITY = {'colour': 82, 'hollow': 50, 'relief-colour': 72, 'relief-form': 70, 'people-colour': 84, 'people-form': 58, 'crew-letters-form': 60, 'crew-letters-colour': 72}
TIGHT = {'machu-picchu': {'relief': 46, 'crew-bloom-form': 50, 'crew-forest-form': 50}, 'notre-dame': {'people-form': 50, 'people-colour': 80}, 'amarna': {'crew-royal-colour': 66, 'crew-royal-form': 64}, 'one-hill': {'crew-mamluk-form': 30, 'crew-mamluk-colour': 58, 'people-colour': 64, 'people-form': 44, 'slope-x': 33, 'slope-y': 33, 'colour': 56, 'hollow': 28, 'more-slope-x': 32, 'more-slope-y': 32, 'more-colour': 50, 'more-hollow': 30}, 'changan': {'slope-x': 47, 'slope-y': 47, 'colour': 70, 'hollow': 36, 'people-form': 46, 'people-colour': 76}}  # a place so full that its phone pictures must be smaller


def main(names):
    own = [f'{n}/surfaces' for n in names if os.path.isdir(os.path.join(HOME, n, 'surfaces'))]
    for folder in ['surfaces', *names, *own]:
        at = os.path.join(HOME, folder)
        site = os.path.join(HOME, '..', '..', 'tools', 'places', folder.split('/')[0], 'site.json')
        quality = {**QUALITY, **(json.load(open(site, encoding='utf-8')).get('phone', {}) if folder.endswith('/surfaces') and os.path.exists(site) else {})}  # "phone" in site.json: a place that is heavy may pack its own surfaces harder
        os.makedirs(os.path.join(at, 'small'), exist_ok=True)
        for f in sorted(os.listdir(at)):
            if not f.endswith('.webp') or f == 'stones.webp' or f.startswith(('fine-', 'piece-')):  # fine.py and pieces.py write their own
                continue
            im = Image.open(os.path.join(at, f))
            to = os.path.join(at, 'small', f)
            im.resize((im.width // 2, im.height // 2), Image.LANCZOS).save(to, quality={**quality, **TIGHT.get(folder.split('/')[0], {})}.get(f[:-5], 76), alpha_quality=70, method=5)
            print(folder, f, os.path.getsize(os.path.join(at, f)) // 1000, 'KB ->', os.path.getsize(to) // 1000, 'KB')


if __name__ == '__main__':
    main(sys.argv[1:] or [d for d in sorted(os.listdir(HOME)) if os.path.exists(os.path.join(HOME, d, 'place.json'))])
