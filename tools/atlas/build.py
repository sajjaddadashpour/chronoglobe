#!/usr/bin/env python3
"""Pull a pinned chronoglobe-atlas commit and emit per-polity JSON the site lazy-loads.

The pin is data/atlas/PIN.json. Output is public/atlas/index.json and
public/atlas/p/<polity-id>.json. Those files are the site's copy of the data;
nothing is fetched at request time, and this script does not keep a checkout.

See docs/atlas.md.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

try:
    from ruamel.yaml import YAML
except ImportError:
    sys.exit('ruamel.yaml is required to read the atlas (pip install -r is not used at runtime). '
             'Install ruamel.yaml, then rerun this build.')

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
import labels  # noqa: E402  public/data/labels.json, the one label system (docs/labels.md)
PIN_PATH = ROOT / 'data' / 'atlas' / 'PIN.json'
OUT = ROOT / 'public' / 'atlas'
SLUG = re.compile(r'^[a-z0-9]+(?:-[a-z0-9]+)*$')
# The v0 schema has no open-ended year. The Iran pass says so in the note.
ONGOING_NOTE = re.compile(
    r'not an end date|end ongoing|\bOngoing\b|End:\s*present',
    re.IGNORECASE,
)
AS_GIVEN = re.compile(
    r'(?:Reign|Dates) as given:\s*(.*?)\.\s+Start\s',
    re.DOTALL,
)
PRESENT_RULE = (
    "A record is ongoing when its note carries the atlas workaround "
    "(the words 'not an end date', 'end ongoing', 'Ongoing', or 'End: present'), "
    "or when a future schema sets ongoing: true. The numeric latest on those "
    "records is the year of the data pass, not an end, and the site shows "
    "'present'. A latest of 2026 without that note is a real end "
    "(Ali Khamenei died in 2026; the interim Leadership Council closed in 2026) "
    "and stays 2026. The site does not treat every 2026 as present."
)


def load_pin(path: Path | None = None) -> dict:
    return json.loads((path or PIN_PATH).read_text(encoding='utf-8'))


def fetch(repo: str, commit: str) -> Path:
    """Clone exactly the pinned commit into a temporary directory. Caller deletes it."""
    dest = Path(tempfile.mkdtemp(prefix='atlas-pin-'))
    try:
        subprocess.check_call(['git', 'init', '-q', str(dest)])
        subprocess.check_call(['git', '-C', str(dest), 'remote', 'add', 'origin', repo])
        subprocess.check_call(['git', '-C', str(dest), 'fetch', '--depth', '1', 'origin', commit])
        subprocess.check_call(['git', '-C', str(dest), 'checkout', '--detach', '--quiet', 'FETCH_HEAD'])
    except Exception:
        shutil.rmtree(dest, ignore_errors=True)
        raise
    got = subprocess.check_output(['git', '-C', str(dest), 'rev-parse', 'HEAD'], text=True).strip()
    if got != commit:
        shutil.rmtree(dest, ignore_errors=True)
        raise SystemExit(f'pinned commit {commit} checked out as {got}')
    return dest


def _yaml():
    y = YAML(typ='safe')
    return y


def read_doc(path: Path, loader) -> dict | None:
    text = path.read_text(encoding='utf-8')
    if path.suffix == '.json':
        doc = json.loads(text)
    else:
        doc = loader.load(text)
    if not isinstance(doc, dict):
        return None
    return doc


def walk_docs(root: Path, rel: str, loader) -> list[tuple[str, dict]]:
    base = root / rel
    if not base.is_dir():
        return []
    out = []
    for path in sorted(base.rglob('*')):
        if path.suffix.lower() not in {'.yaml', '.yml', '.json'}:
            continue
        if any(part.startswith('.') for part in path.relative_to(base).parts):
            continue
        doc = read_doc(path, loader)
        if not doc or doc.get('example') is True:
            continue
        rel_path = path.relative_to(root).as_posix()
        out.append((rel_path, doc))
    return out


def is_ongoing(doc: dict) -> bool:
    """True when the atlas says the span is still open. See PRESENT_RULE."""
    if doc.get('ongoing') is True:
        return True
    note = doc.get('note') or ''
    return bool(ONGOING_NOTE.search(note))


def fmt_year(year) -> str:
    if not isinstance(year, int):
        return '?'
    if year < 0:
        return f'{-year} BC'
    return str(year)


def _before_mark(text: str) -> str:
    return re.split(r'\s+\[', text, maxsplit=1)[0].strip().rstrip('.')


def display_for(doc: dict, ongoing: bool) -> str:
    """The date string the atlas already wrote (AH, slashes, 'present'), not a reformatted year."""
    note = doc.get('note') or ''
    match = AS_GIVEN.search(note)
    if match:
        text = re.sub(r'\s+', ' ', match.group(1)).strip()
    else:
        start = re.search(r'Start:\s*(.*?)(?:\s+\[|\.\s+End:)', note)
        end = re.search(r'End:\s*(.*?)(?:\s+\[|\.\s+)', note)
        if start and end:
            text = _before_mark(start.group(1)) + ' – ' + _before_mark(end.group(1))
        else:
            text = ''
    if ongoing:
        if re.search(r'\bpresent\b', text, re.I):
            return text
        latest = doc.get('latest')
        if text and isinstance(latest, int):
            swapped = re.sub(rf'(\s*[-–]\s*){latest}\s*$', r'\1present', text)
            if swapped != text:
                return swapped
        return text or f"{fmt_year(doc.get('earliest'))} – present"
    if text:
        return text
    return f"{fmt_year(doc.get('earliest'))} – {fmt_year(doc.get('latest'))}"


def _detail(note: str, label: str) -> str | None:
    match = re.search(rf'{label}:\s*([^.]+)', note or '')
    if not match:
        return None
    value = match.group(1).strip()
    return value or None


def _alts(doc: dict, cited: set[str]) -> list[dict]:
    out = []
    for alt in doc.get('alternatives') or []:
        if not isinstance(alt, dict):
            continue
        sources = [s for s in alt.get('sources') or [] if isinstance(s, str)]
        cited.update(sources)
        item = {'sources': sources}
        if 'value' in alt:
            item['value'] = alt['value']
        for key in ('low', 'high'):
            if key in alt:
                item[key] = alt[key]
        note = alt.get('note') or ''
        tokens = [t.strip() for t in note.split(';')] if note else []
        single = sum(1 for t in tokens if len(t) <= 1)
        # A few alternative notes were stored letter by letter. Keep real sentences only.
        if note and (len(tokens) < 4 or single < len(tokens) / 2):
            item['note'] = note
        out.append(item)
    return out


def fact(doc: dict, rel: str, commit: str, repo_web: str) -> dict:
    ongoing = is_ongoing(doc)
    cited: set[str] = set()
    sources = [s for s in doc.get('sources') or [] if isinstance(s, str)]
    cited.update(sources)
    item = {
        'id': doc.get('id'),
        'earliest': doc.get('earliest'),
        'latest': doc.get('latest'),
        'ongoing': ongoing,
        'display': display_for(doc, ongoing),
        'confidence': doc.get('confidence'),
        'contested': doc.get('confidence') == 'contested' or bool(doc.get('alternatives')),
        'sources': sources,
        'start_display': fmt_year(doc.get('earliest')),
        'end_display': 'present' if ongoing else fmt_year(doc.get('latest')),
        'file_url': f'{repo_web}/blob/{commit}/{rel}',
    }
    if not ongoing:
        item['ongoing'] = False
    alts = _alts(doc, cited)
    if alts:
        item['alternatives'] = alts
    role = _detail(doc.get('note') or '', 'Role')
    if role:
        item['role'] = role
    item['_cited'] = cited
    return item


def parse_id_map(text: str) -> dict[str, str]:
    """docs/<region>/ID_MAP.md: draft id -> atlas id. Polity rows only.

    Left-hand ids look like `polity/safavid`. Rows that say 'dropped' are skipped.
    """
    out = {}
    for line in text.splitlines():
        match = re.match(r'\|\s*`([^`]+)`\s*\|\s*`?([^`|]+?)`?\s*\|', line)
        if not match:
            continue
        left, right = match.group(1).strip(), match.group(2).strip()
        # polity/safavid is a polity id. polity/elam#governance/1 is a period, not a card.
        if not re.fullmatch(r'polity/[a-z0-9]+(?:-[a-z0-9]+)*', left):
            continue
        if not SLUG.match(right):
            continue
        out[left] = right
    return out


def parse_polities_table(text: str) -> list[tuple[str, str]]:
    """docs/<region>/POLITIES.md rows: (atlas id, old chronoglobe id or '')."""
    rows = []
    for line in text.splitlines():
        if not line.startswith('|'):
            continue
        cells = [c.strip() for c in line.strip().strip('|').split('|')]
        if len(cells) < 5:
            continue
        atlas_id = cells[0].strip('`').strip()
        old = cells[4].strip('`').strip()
        if not SLUG.match(atlas_id):
            continue
        if old and not SLUG.match(old):
            continue
        rows.append((atlas_id, old))
    return rows


def crosswalk(root: Path) -> tuple[dict[str, str], dict[str, str]]:
    """Map old site ids and draft polity ids onto atlas ids.

    Returns (old_id -> atlas id, atlas id -> docs region).
    """
    old_ids: dict[str, str] = {}
    region_of: dict[str, str] = {}

    def put(key: str, atlas_id: str, source: str) -> None:
        prev = old_ids.get(key)
        if prev is not None and prev != atlas_id:
            raise SystemExit(f'crosswalk conflict for {key}: {prev} vs {atlas_id} ({source})')
        old_ids[key] = atlas_id

    docs = root / 'docs'
    if not docs.is_dir():
        return old_ids, region_of
    for region_dir in sorted(p for p in docs.iterdir() if p.is_dir()):
        region = region_dir.name
        polities = region_dir / 'POLITIES.md'
        if polities.is_file():
            for atlas_id, old in parse_polities_table(polities.read_text(encoding='utf-8')):
                put(atlas_id, atlas_id, str(polities))
                if old:
                    put(old, atlas_id, str(polities))
                region_of.setdefault(atlas_id, region)
        id_map = region_dir / 'ID_MAP.md'
        if id_map.is_file():
            for draft, atlas_id in parse_id_map(id_map.read_text(encoding='utf-8')).items():
                put(draft, atlas_id, str(id_map))
                put(atlas_id, atlas_id, str(id_map))
                region_of.setdefault(atlas_id, region)
    return old_ids, region_of


def dataset_version(root: Path) -> str:
    text = (root / 'CITATION.cff').read_text(encoding='utf-8') if (root / 'CITATION.cff').is_file() else ''
    match = re.search(r'^version:\s*"?([^"\n]+?)"?\s*$', text, re.MULTILINE)
    return match.group(1).strip() if match else '0.0.0'


def repo_web(repo: str) -> str:
    return re.sub(r'\.git$', '', repo)


def compile_atlas(root: Path, pin: dict) -> tuple[dict, dict[str, dict]]:
    loader = _yaml()
    commit = pin['commit']
    web = repo_web(pin['repo'])
    version = dataset_version(root)
    old_ids, region_of = crosswalk(root)

    sources = {}
    for rel, doc in walk_docs(root, 'sources', loader):
        sid = doc.get('id')
        if not isinstance(sid, str):
            continue
        url = doc.get('url')
        if not isinstance(url, str) or not url.startswith('http'):
            url = f'{web}/blob/{commit}/{rel}'
        sources[sid] = {
            'title': doc.get('title') or sid,
            'url': url,
            'year': doc.get('year'),
            'authors': doc.get('authors') or [],
        }
        if doc.get('publisher'):
            sources[sid]['publisher'] = doc['publisher']
        # The pass writes "Tier: ... Consulted: ..." at the start of each source note. The public
        # label of a record depends on it (labels.atlas_label), so the chunk carries both.
        tier, consulted = labels.source_check(doc.get('note'))
        sources[sid]['tier'] = tier
        sources[sid]['consulted'] = consulted

    rulers: dict[str, list] = {}
    capitals: dict[str, list] = {}
    governance: dict[str, list] = {}
    counts = {'sources': len(sources), 'rulers': 0, 'capitals': 0, 'governance': 0, 'polities': 0}

    def take(bucket, rel, doc):
        pid = doc.get('polity')
        if not isinstance(pid, str):
            return
        item = fact(doc, rel, commit, web)
        cited = item.pop('_cited')
        item['_cited'] = cited  # removed again when the chunk is assembled
        if 'name' in doc:
            item['name'] = doc['name']
        if 'title' in doc:
            item['title'] = doc['title']
        if 'place' in doc:
            item['place'] = doc['place']
        bucket.setdefault(pid, []).append(item)

    for rel, doc in walk_docs(root, 'rulers', loader):
        take(rulers, rel, doc)
        counts['rulers'] += 1
    for rel, doc in walk_docs(root, 'capitals', loader):
        take(capitals, rel, doc)
        counts['capitals'] += 1
    for rel, doc in walk_docs(root, 'layers', loader):
        if doc.get('layer') != 'governance':
            continue
        if '/governance/' not in f'/{rel}' and not rel.startswith('layers/governance/'):
            continue
        take(governance, rel, doc)
        subject = doc.get('subject') or ''
        form = re.sub(r'^governance form:\s*', '', subject).strip()
        rows = governance.get(doc.get('polity'))
        if form and rows:
            rows[-1]['form'] = form
        counts['governance'] += 1

    chunks = {}
    polity_index = {}
    for rel, doc in walk_docs(root, 'polities', loader):
        pid = doc.get('id')
        if not isinstance(pid, str):
            continue
        ongoing = is_ongoing(doc)
        body = fact(doc, rel, commit, web)
        cited = set(body.pop('_cited'))
        body['name'] = doc.get('name')
        body['kind'] = doc.get('kind')
        kind_detail = _detail(doc.get('note') or '', r'Kind \(draft wording\)')
        if kind_detail:
            body['kind_detail'] = kind_detail
        region = region_of.get(pid)
        docs = {}
        if region:
            base = f'{web}/blob/{commit}/docs/{region}'
            docs = {
                'contested': f'{base}/CONTESTED.md',
                'open_questions': f'{base}/OPEN_QUESTIONS.md',
                'id_map': f'{base}/ID_MAP.md',
            }
        def pack(rows):
            packed = []
            for row in sorted(rows, key=lambda r: (r.get('earliest') if isinstance(r.get('earliest'), int) else 10**9, str(r.get('id')))):
                cited.update(row.pop('_cited', ()))
                row['label'] = labels.atlas_label(row.get('confidence'), row.get('sources'), sources, row.get('contested'))
                packed.append(row)
            return packed
        body['label'] = labels.atlas_label(body.get('confidence'), body.get('sources'), sources, body.get('contested'))
        chunk = {
            'format': 'chronoglobe-atlas-polity',
            'format_version': 1,
            'polity': body,
            'rulers': pack(rulers.get(pid, [])),
            'capitals': pack(capitals.get(pid, [])),
            'governance': pack(governance.get(pid, [])),
            'sources': {sid: sources[sid] for sid in sorted(cited) if sid in sources},
            'attribution': {
                'name': 'Chronoglobe Atlas',
                'license': 'CC BY 4.0',
                'license_url': 'https://creativecommons.org/licenses/by/4.0/',
                'repo': web,
                'version': version,
                'commit': commit,
                'contested_url': docs.get('contested'),
                'open_questions_url': docs.get('open_questions'),
            },
        }
        missing = sorted(cited - set(chunk['sources']))
        if missing:
            raise SystemExit(f'{pid} cites missing sources: {", ".join(missing)}')
        chunks[pid] = chunk
        counts['polities'] += 1
        polity_index[pid] = {
            'name': body['name'],
            'earliest': body['earliest'],
            'latest': body['latest'],
            'ongoing': ongoing,
            'file': f'p/{pid}.json',
        }

    expect = pin.get('expect') or {}
    for key, want in expect.items():
        got = counts.get(key)
        if got != want:
            raise SystemExit(f'count {key}: pin expects {want}, atlas has {got}')

    index = {
        'format': 'chronoglobe-atlas-index',
        'format_version': 1,
        'repo': web,
        'commit': commit,
        'version': version,
        'license': 'CC-BY-4.0',
        'license_url': 'https://creativecommons.org/licenses/by/4.0/',
        'present_rule': PRESENT_RULE,
        'counts': counts,
        'old_ids': dict(sorted(old_ids.items())),
        'polities': dict(sorted(polity_index.items())),
    }
    return index, chunks


def dump(obj) -> str:
    return json.dumps(obj, ensure_ascii=False, separators=(',', ':'), sort_keys=True)


def write_output(index: dict, chunks: dict[str, dict]) -> None:
    pdir = OUT / 'p'
    pdir.mkdir(parents=True, exist_ok=True)
    keep = set()
    for pid in sorted(chunks):
        text = dump(chunks[pid])
        name = f'{pid}.json'
        (pdir / name).write_text(text, encoding='utf-8')
        index['polities'][pid]['sha256'] = hashlib.sha256(text.encode('utf-8')).hexdigest()
        keep.add(name)
    for stale in pdir.glob('*.json'):
        if stale.name not in keep:
            stale.unlink()
    (OUT / 'index.json').write_text(dump(index) + '\n', encoding='utf-8')


def run_verify(root: Path) -> None:
    completed = subprocess.run([sys.executable, '-m', 'verify'], cwd=root)
    if completed.returncode != 0:
        raise SystemExit(f'python3 -m verify failed in {root}')


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description='Build per-polity atlas chunks from the pinned commit.')
    parser.add_argument('--pin', type=Path, default=PIN_PATH)
    parser.add_argument('--root', type=Path, default=None, help='Use this checkout instead of fetching. Its HEAD must be the pin.')
    parser.add_argument('--skip-verify', action='store_true', help='Do not run python3 -m verify on the atlas tree.')
    parser.add_argument('--check', action='store_true', help='Resolve and count, but do not write public/atlas.')
    args = parser.parse_args(argv)
    pin = load_pin(args.pin)
    commit = pin['commit']
    fetched = None
    root = args.root
    try:
        if root is None:
            print(f'fetching {commit}', flush=True)
            fetched = fetch(pin['repo'], commit)
            root = fetched
        else:
            root = root.resolve()
            got = subprocess.check_output(['git', '-C', str(root), 'rev-parse', 'HEAD'], text=True).strip()
            if got != commit:
                raise SystemExit(f'{root} is {got}, pin is {commit}')
        if not args.skip_verify:
            print('verifying atlas', flush=True)
            run_verify(root)
        index, chunks = compile_atlas(root, pin)
        print(
            f"version {index['version']}  polities {index['counts']['polities']}  "
            f"rulers {index['counts']['rulers']}  capitals {index['counts']['capitals']}  "
            f"governance {index['counts']['governance']}  sources {index['counts']['sources']}  "
            f"old ids {len(index['old_ids'])}",
            flush=True,
        )
        if args.check:
            return 0
        write_output(index, chunks)
        print(f'wrote {OUT}', flush=True)
    finally:
        if fetched is not None:
            shutil.rmtree(fetched, ignore_errors=True)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
