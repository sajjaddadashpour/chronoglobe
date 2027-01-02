"""The viewer always asks for people and carved pictures. Nobody lives on this hill yet, so these files are empty.
Run once:  python3 tools/places/one-hill/blanks.py   (needs pillow)"""
import json
import os
import struct

from PIL import Image

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))), 'public', 'places', 'one-hill')
for name, size in (('relief-colour', (64, 64)), ('relief-form', (64, 192)), ('people-colour', (64, 32)), ('people-form', (64, 32))):
    for folder in ('', 'small'):
        os.makedirs(os.path.join(OUT, folder), exist_ok=True)
        Image.new('RGB', size, (128, 128, 128)).save(os.path.join(OUT, folder, name + '.webp'), quality=60)
with open(os.path.join(OUT, 'reliefs.json'), 'w', encoding='utf-8') as fh:
    json.dump({'_doc': 'No carved or painted pictures at this place.', 'size': [64, 64], 'slope': 1, 'low': 0, 'span': .1, 'panels': {}}, fh)
gltf = json.dumps({'asset': {'version': '2.0', 'copyright': 'Chronoglobe, CC BY-SA 4.0'}, 'scene': 0, 'scenes': [{'nodes': []}]}).encode()
gltf += b' ' * (-len(gltf) % 4)
with open(os.path.join(OUT, 'people.glb'), 'wb') as fh:
    fh.write(struct.pack('<4sII', b'glTF', 2, 20 + len(gltf)) + struct.pack('<I4s', len(gltf), b'JSON') + gltf)
