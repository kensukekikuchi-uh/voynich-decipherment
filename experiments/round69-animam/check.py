"""Checks: source hashes, precommitted display sheets, full regenerated result."""
import sys,hashlib,subprocess,json,tempfile
from pathlib import Path
sha=lambda b:hashlib.sha256(b).hexdigest()
for line in Path('SHA256SUMS').read_text().splitlines():
    h,k=line.split(None,1)
    assert sha(Path(k).read_bytes())==h,k
with tempfile.TemporaryDirectory() as d:
    for name,h in [('board','292e3c197182cf5001105891575efb02cb6ead8bfcae6a22a3fe81d5c1421636'),('signs','0bad87a442c45bc21d18349c8779149026e5c4f457877c214a7c615b715fb313')]:
        p=Path(d)/(name+'.png')
        subprocess.check_output([sys.executable,name+'.py',str(p)])
        assert sha(p.read_bytes())==h,name
b=subprocess.check_output([sys.executable,'audit.py'])
assert b==Path('results.json').read_bytes()
r=json.loads(b)
assert len(r['transcription'])==6
for k,v in r['transcription'].items():
    for mode,d in v.items():
        assert list(d['pairs'])==['otal.shor']
        loc,=d['pairs']['otal.shor']
        assert loc[0] in ('f37r.P.8','f37r.8') and loc[3]==5
assert r['CSEL']['positions']==r['CSEL']['broad'] and not r['CSEL']['errors']
assert len(r['CSEL']['positions'])==1 and r['CSEL']['positions'][0][1:]==[1244,'animum','permouere']
assert not r['CLTK']['positions'] and not r['CLTK']['broad']
for d in r['WW'].values():
    assert set(d['sensitivity']['drop_DEP_gap_short'])=={'fervere','pervehere'}
    assert set(d['sensitivity']['drop_DEP_gap'])=={'fervere','pervehere','permovere'}
assert r['geometry']['mask']==r['geometry']['crop']
for _,_,_,y,*rest in r['geometry']['first']:assert 1471 in y
print('R69 match: images, checksums, article commitments, 6 readings, geometry, 2 dictionaries & 2 corpora')
