#!/usr/bin/env python3
"""Anchors and documented archive API lookup examples; not a statistical test."""
import hashlib,json,sys
from pathlib import Path
D=Path(sys.argv[1])
I=Path(sys.argv[2])
fixed={
 'translate':'0aecaea079fed09101c7b65676292466757562dae766acf59ac470963e5ff2e0',
 'atlas113r':'415f8771288aff0e5c345a286005e6f12f0fcd1ba4fb3f9aa1f4429c6f91bca5',
 'lex':'1a0ead0956cf3d3ff52b384293eaae1a3d43b593bbd0c7534c09b47258fe2054',
}
def H(b):return hashlib.sha256(b).hexdigest()
R={}
for k,v in fixed.items():
 b=(D/(k+'.json')).read_bytes()
 assert H(b)==v,k
 R[k]=json.loads(b)
imagehash='ad748f9012b174be520b7ac837fdadf913e49a696323920ca655ecf5474afb5c'
assert H(I.read_bytes())==imagehash
w={row[0]:row for row in R['atlas113r']['words']}
ss={k:[w[k][2],w[k][3:6]] for k in ['f113r.6.w5','f113r.11.w1']}
assert ss['f113r.6.w5'][1]==3*['aiin'] and ss['f113r.11.w1'][1]==3*['daiin']
d=R['translate']
assert d['input']=='aiin daiin dain din'
like={w['word']:(None if w.get('lookup') is None else {k:w['lookup'].get(k) for k in ('heb','kind','matchType','readingStatus')}) for pp in d['paragraphs'] for w in pp['words']}
anchors={x['eva']:[f for f in ('f51r','f77v','f113r') if f in (x.get('evidence') or '')] for x in R['lex']['data'] if x['eva'] in ('aiin','daiin','dain')}
print(json.dumps(dict(sources_hashes=fixed, original_image_sha256=imagehash, atlas_f113r=ss, documentary_lookup=like, selected_folios_already_listed_as_evidence=anchors),ensure_ascii=False,sort_keys=True,indent=1))
