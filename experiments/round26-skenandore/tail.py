"""Necessary suffix test independent of the interval matcher and IVTFF tokenizer.
Anchor only at the four attested T spellings. No claim of an exhaustive lexicon.
"""
import os,hashlib,sys,itertools,re,json
from pathlib import Path
from collections import Counter
H=Path(__file__).resolve().parent
R=Path(os.environ.get('VM_ROOT',H.parent))
D=Path(os.environ.get('VM_SKEN',H.parent/'skraw'))
for fname in ['LOCK','LOCK2']:
 for line in (H/fname).read_text().splitlines():
  h,name=line.split()
  assert hashlib.sha256((H/name).read_bytes()).hexdigest()==h
Z=json.loads((H/'audit.json').read_text())
s=json.loads((D/'dc17034071.json').read_text())['data']['attributes']['descriptions'][0]['description']
# Exact single lowercase EVA-like parenthesized spellings only. Dedup retained.
L=s.split('6. Maladies',1)[1].split('Translation Framework',1)[0]
M=sorted(set(re.findall(r'\(([a-z]+)\)',L)))
assert len(M)==14
T=re.search('Take/Use: (\\w+)',s)[1]
assert T=='qokedy'
def raw(ed):
 name,h=Z[ed]['input'];data=(R/name).read_bytes()
 assert hashlib.sha256(data).hexdigest()==h
 lines=data.decode('latin1').splitlines()
 rows={int(m[1]):m[2]for l in lines if (m:=re.match(r'^<f31r\.(\d+),[^>]*>\s*(.*)$',l))}
 assert sorted(rows)==list(range(1,17))
 return rows
def read_tail(ed):
 b=raw(ed)
 tails={}
 for j in (6,7,8,10):
  # Extract suffix by literal token before discarding markup and removing breaks.
  q=re.sub(r'<[^>]*>','',b[j])
  v=re.split(r'[.,]',q)
  assert v.count(T)==1
  start=v.index(T)+1
  suffix=''.join(v[start:])+''.join(re.sub(r'<[^>]*>','',b[g])for g in range(j+1,17))
  suffix=re.sub(r"[.,{}']",'',suffix)
  a=re.split(r'\[([^][]*)\]',suffix)
  alt=[field.split(':')if i%2 else [field]for i,field in enumerate(a)]
  outs=[]
  for tup in itertools.product(*alt):
   r=''.join(tup)
   assert re.fullmatch('[a-z]+',r),r
   hits=sum(w in r for w in M)
   assert hits==0
   outs.append({'characters':len(r),'sha256':hashlib.sha256(r.encode()).hexdigest(),'m_types':hits})
  tails[f'f31r.{j}.{start}']=outs
 return tails
prefixes={ed:read_tail(ed)for ed in ('IT','ZL','RFred')}
for ed,y in Z.items():
 C=y['control']
 assert C['positive']and not C['reverse']and C['all_orders_passing']==1 and C['all_orders']==120 and C['exhaustive_toys']==4372
 for q in ('f31r','31'):
  assert y['bundles'][q]['any_one_letter']['max_support_by_role']['M']==0
 assert y['bundles']['f1r_to_f3r']['any_one_letter']['max_support_by_role']['T']==0
 assert y['bundles']['f31r']['per_word']['support']['T']==4
 q=y['bundles']['f31r']['per_word_wide']
 if ed=='ZL':assert q['permuted_complete_of_999']==567
 else:assert q['path_prefix_lengths']['TPRAM']<5
print(json.dumps({'M_types':len(M),'fixed_starts':prefixes},indent=1))
