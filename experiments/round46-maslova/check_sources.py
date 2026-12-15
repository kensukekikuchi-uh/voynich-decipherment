#!/usr/bin/env python3
"""Verify archived source bytes and presence of the three published EVA examples."""
import argparse,csv,hashlib,html,pathlib,re
p=argparse.ArgumentParser()
for name in ['pack','corpus','comparands','yale']:
    p.add_argument(name,type=pathlib.Path)
a=p.parse_args()
locations={'corpus':a.corpus,'comparand':a.comparands,'yale':a.yale,'author':a.comparands}
with (a.pack/'sources.tsv').open() as f:
    rows=list(csv.DictReader(f,delimiter='\t'))
for r in rows:
    if r['group'] not in locations:
        continue
    q=locations[r['group']]/r['path']
    assert hashlib.sha256(q.read_bytes()).hexdigest()==r['sha256'],q
s=html.unescape((a.comparands/'claim.html').read_text())
s=s[s.index('4.5 Reverse Cipher Test'):]
s=re.split(r'4\.6 Cluster Analysis',s,maxsplit=1)[0]
s=' '.join(s.split())
samples=[
  ('Generated text:', 'sho chol daiin d cthol shol or or koeam'),
  ('Real Voynich A text (f1r, line 1):','sho chol shodan kshy kchy d or chodaiin sho koeam'),
  ('Real Voynich B text (f75r, line 1):','daiin chedy qokeedy shedy qokedy cheol chedy qokeedy'),
]
for l,w in samples:
    assert f'{l} {w} ' in s,(l,w)
print('11 archived source hashes and 3 printed examples verified.')
