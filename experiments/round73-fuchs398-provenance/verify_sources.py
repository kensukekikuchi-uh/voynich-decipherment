"""Verify named public historical inputs without any network, changes, or botanical extraction."""
from argparse import ArgumentParser
from pathlib import Path
import csv
import hashlib
import json

P = Path(__file__).resolve().parent
ap = ArgumentParser()
ap.add_argument('--main-cache', required=True, type=Path)
ap.add_argument('--yale-cache', required=True, type=Path)
args = ap.parse_args()
with (P / 'SOURCES.tsv').open(encoding='utf-8', newline='') as f:
    sources = list(csv.DictReader(f, delimiter='\t'))
failed = []
for row in sources:
    key = row['source_key']
    src = (args.yale_cache if key.startswith('Yale-') else args.main_cache) / row['cache_filename']
    status = 'MISSING'
    if src.is_file():
        status = 'OK' if hashlib.sha256(src.read_bytes()).hexdigest() == row['sha256'] else 'HASH-DIFF'
    if status != 'OK':
        failed.append(key)
    print(key, status, sep='\t')

targets = {
    'basel_manifest.json': {544075: 398, 544106: 429, 544107: 430, 544108: 431, 544398: 721, 544400: 723},
    'german1543.json': {530094: 687},
    'pocket-basel-113096.input': {113118: 20, 113380: 282, 113440: 342, 113515: 417},
}
for file, checks in targets.items():
    if not (args.main_cache / file).is_file():
        continue
    data = json.loads((args.main_cache / file).read_text())
    canvases = data['sequences'][0]['canvases']
    for idnum, idx in checks.items():
        o = canvases[idx-1]
        same = o['@id'].endswith('/'+str(idnum))
        print(file, idx, o['label'], idnum, 'OK' if same else 'ID-DIFF', sep='\t')
        if not same:
            failed.append(f'{file}:{idx}')
print(f'{len(sources)} hashes; {sum(len(v) for v in targets.values())} expected IIIF positions; failures={len(failed)}')
raise SystemExit(bool(failed))
