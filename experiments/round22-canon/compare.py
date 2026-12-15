"""Supplement, NOT preregistered. A fixed, non-erasing morphism of EVA symbols is not asserted by Machkour."""
from crib import *
from collections import Counter
def locations(v,m):
 out={}
 for name,p in [('five-whole',r'dara[mr]$'),('five-begin',r'dara[mr]'),('four-begin',r'dara')]:
  records=[]
  for f,n,c,z in stream(v):
   for i,w in enumerate(tokens(z,m),1):
    if not re.match(p,w):continue
    role='elsewhere'
    if f in neg+['f17r'] and c=='P':role='negative' if f in neg else 'start'
    if f in training['T']:role='training'
    if f in validation['T'] and c=='L':role='marked'
    records.append([n,i,w,c,role])
  out[name]={'tot':len(records),'distinct_pages':len({n.split('.')[0]for n,*_ in records}),'by_role':dict(Counter(k for *_,k in records)),'records':records}
 return out
def cuts(word,reading='tararis'):
 a=[]
 for q in itertools.combinations(range(1,len(reading)),len(word)-1):
  s=[reading[i:j]for i,j in zip((0,)+q,q+(len(reading),))]
  if all(len({w for c,w in zip(word,s) if c==x})==1 for x in word):a.append(s)
 return a
def matching():
 d=read('validation.json');res={}
 for v in ('ZL','IT','VT','RF'):
  context=[]
  for f,n,c,z in stream(v,{'f17r','f34r','f57r'}):
   if count(z,'chete','sub'):
    assert any(n==a[0]for a in d['C']['sub']['chete'][v]['origin_and_test'][f])
    context.append([n,[w for w in tokens(z,'cut')if 'chete' in w]])
  res[v]={'context_for_locked_C_hit':context,'T_notes':{m:locations(v,m)for m in ['full','cut']}}
 res['5_to_7_distinct_nonempty']={k:cuts(k)for k in ['daram','darar']}
 return res
if __name__=='__main__':
 lock();lock('LOCK2')
 r=matching();save('compare.json',r)
 for v,x in r.items():
  if 'T_notes' not in x: print(v,x); continue
  print(v,x['context_for_locked_C_hit'])
  for m,rows in x['T_notes'].items():
   print(m,[(l['tot'],l['distinct_pages'],l['by_role'])for l in rows.values()])
