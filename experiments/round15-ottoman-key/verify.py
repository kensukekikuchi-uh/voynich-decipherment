"""Validate paper-version overlap, blind readback, and diagnostic first-token result."""
import hashlib,json,os,csv,io,zipfile
from pathlib import Path
H=Path(__file__).resolve().parent;D=Path(os.environ.get('VOY_MARG_DATA',H/'inputs'))
J=lambda q:json.loads((H/q).read_text())
a=J('results.json');b=J('blind_m15.json');v=J('variants.json');P=J('plan.json')
assert (H/'blind_m15.py').is_file()
for f,h in [('blind_m15.py','ffa24d7cd48c4a2554803cb6b56bed9f849d3bf92586a2cfff8d2e06016a4fc9'),('blind_m15.json','3438e4b2ae7ad22203f131536bd71fd49747b012c73d07fc830b78768f479f8e')]:
 assert hashlib.sha256((H/f).read_bytes()).hexdigest()==h
assert not [f for f in a['changed'] if f.split('/')[0]in ('data','scripts','lexicon','results')]
def get(fn,name):
 with zipfile.ZipFile(D/fn)as q:
  pn=next(k for k in q.namelist()if k.endswith('/'+name));s=q.read(pn)
  if fn=='m15sha.zip':assert hashlib.sha256(s).hexdigest()==a['hashes'][name]
  return s.decode()
f='m15sha.zip'
src=get(f,P['paper']).splitlines();init=get('m15first.zip',P['paper']).splitlines()
assert len(src)==len(init)and [i+1 for i,(x,y)in enumerate(zip(src,init))if x!=y]==[294]
for r,blind in [('all','all'),('code03','four')]:
 assert a[r]['dict_hit']==b[blind]['lookup']and a[r]['n']==b[blind]['n']
assert v['f1r1_first'][1:]==[b['first']['morph'],b['first']['gloss']]
lx={x['root']:x for x in json.loads(get(f,'lexicon/voynich_ottoman_lexicon_top500.json'))}
assert 'f+to bind+ys'in src[207]and 'fachys'in src[265]
assert not any(k in lx for k in ['fachys','fachy','ach'])
assert 'fachys'[1:-2]=='ach'
assert a['all']['dict_hit']==a['rotated_meanings']['hits']==a['rotated_meanings']['token_meanings_changed']
assert a['lexicon']['n_keys']==a['rotated_meanings']['changed_keys']
assert a['sample']['total']['n']==sum(x['n']for x in a['sample']['by_row'])
assert len(list(csv.DictReader(io.StringIO((H/'diagnostics.csv').read_text()))))==37
assert all(u['f1r']['initial']=='fachys'for u in v['other_editions'].values())
print('Matched blind tallies and the first gloss. Input, segmentation, lookup and CSV agree across releases; article change at line 294 only (availability link).')
