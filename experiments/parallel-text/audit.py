"""Usage: python3 -B audit.py [--cache /directory/with/downloaded/jpegs]"""
import argparse,hashlib,json,re
from pathlib import Path
from compare_sequences import ROOT,codes,p1,v1,test,caption_pairs
p=argparse.ArgumentParser()
p.add_argument('--cache',type=Path)
args=p.parse_args()
sources=[q for f in ROOT.glob('sources*.json') for q in json.loads(f.read_text())]
ids={q['key'] for q in sources}
assert len(sources)==len(ids)==120
assert all(re.match(r'^([VEPSC]\d+[rv])',s)[1] in ids for s in codes)
if args.cache:
 for q in sources:
  assert hashlib.sha256((args.cache/(q['key']+'.jpg')).read_bytes()).hexdigest()==q['sha256'],q['key']
print('Source photos',len(sources),'coded items',len(codes),'file hashes checked',len(ids) if args.cache else 0)
report=json.loads((ROOT/'comparisons.json').read_text())['comparisons']
assert len([v for v in report.values() if 'bonferroni_14' in v])==14
assert report['captions_E_S_no_anchors']['greater_or_equal']==1
assert report['ivy_V_P']['greater_or_equal']==199
assert report['ivy_V_P']['permutations']==5040
assert all(0.01<v['bonferroni_14']<=1 for v in report.values() if 'bonferroni_14' in v)
init=json.loads((ROOT/'page_initials.json').read_text())
assert all(v['shared_EVA_initials_conflict_if_context_free_decode']==['k','p','t'] for v in init.values())
for f,v in init.items():
 src=ROOT.parent/f
 if src.exists(): assert hashlib.sha256(src.read_bytes()).hexdigest()==v['sha256']
print('Results and references consistent.')
print('Sensitivity, post-hoc, same fixed correspondences:')
for i,p in enumerate(p1):
 a,b=[[x for j,x in enumerate(arr) if j!=i] for arr in (v1[1:],p1)]
 print('omit',p,v1[i+1],test(a,b)['raw_p'])
a,b,_=zip(*[q for q in caption_pairs if 'Nastur' not in q[2]])
print('omit both cress headings from the positive control',test(a,b)['raw_p'])
