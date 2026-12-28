"""Fetch the stone scans and the sky (Poly Haven, CC0) into $FILM_WORK/downloads, and check each file's md5. About 200 MB.

    python fetch.py
"""
import hashlib
import json
import os
import urllib.request

ROOT = os.path.abspath(os.environ.get('FILM_WORK', 'film-work'))
API = 'https://api.polyhaven.com/files/'
USED = {'concrete_wall_007': ['Diffuse'], 'cliff_side': ['Diffuse'], 'dry_riverbed_rock': ['Diffuse', 'Displacement'], 'dry_ground_rocks': ['Diffuse', 'Displacement']}


def get(url):
    return urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'generic-client'}), timeout=300).read()


def keep(f, path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    if os.path.exists(path) and hashlib.md5(open(path, 'rb').read()).hexdigest() == f['md5']:
        return print('have', path)
    b = get(f['url'])
    if hashlib.md5(b).hexdigest() != f['md5']:
        raise SystemExit('md5 differs: ' + f['url'])
    open(path, 'wb').write(b)
    print('got ', path, round(len(b) / 1e6, 1), 'MB')


for name, maps in USED.items():
    d = json.loads(get(API + name))
    for m in maps:
        keep(d[m]['4k']['jpg'], os.path.join(ROOT, 'downloads', 'scans', name, m + '.jpg'))
keep(json.loads(get(API + 'aarfontein_pan'))['hdri']['8k']['exr'], os.path.join(ROOT, 'downloads', 'sky', 'aarfontein_pan_8k.exr'))