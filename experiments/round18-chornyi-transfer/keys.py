"""Only the previously used training and prescreened leaves contribute to this table."""
import sys,json,hashlib
from pathlib import Path
from collections import Counter,defaultdict
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent/'round17-chornyi'))
import check as c
import re
def pieces(w):return re.findall(r'c[ktpf]h|ch|sh|ii|.',w)
DOUBLE={'sh','ckh','cth','cph','cfh','m','j','g'}
def supported(tr):
 voters=defaultdict(Counter)
 for w,count in tr.items():
  best=count.most_common()
  if len(best)>1 and best[1][1]==best[0][1]:continue
  t=best[0][0];u=pieces(w)
  if set(u)&{'c','h'} or sum(1+(x in DOUBLE)for x in u)!=len(t):continue
  sub=defaultdict(set);i=0
  for x in u:
   j=i+1+(x in DOUBLE)
   sub[x].add(t[i:j]);i=j
  for a,values in sub.items():
   if len(values)==1:voters[a][next(iter(values))]+=1
 key={}
 for a,c in voters.items():
  t,n=c.most_common(1)[0]
  if n>=3 and 2*n>sum(c.values()):key[a]=t
 return key,voters
def apply(w,key):
 z=pieces(w)
 if set(z)-key.keys():return None
 return ''.join(key[x]for x in z)

def fit(slots):
 tr=defaultdict(Counter)
 for t in c.align(slots,'ZL',False)[1]:
  if t['leaf'] in c.TRAIN:tr[t['w']][t['c']]+=1
 skip=set()
 for ed in ('ZL','IT'):
  for split in (True,False):
   for row in c.study.read(ed,split)[1].values():
    if row['page']in {'f'+str(i)+s for i in c.TRAIN|{1,10}for s in 'rv'}:
     skip.update(t for z in c.words(row)for t in z if c.valid(t))
 key,votes=supported(tr)
 assert (len(key),len(tr),sum(sum(t.values())for t in tr.values()))==(21,317,468)
 assert set(tr)<=skip
 tot=sum(sum(tr[w].values())for w in tr if apply(w,key))
 correct=sum(tr[w][apply(w,key)]for w in tr)
 assert (tot,correct)==(456,388)
 result=dict(keys=dict(sorted(key.items())),voters={k:dict(sorted(v.items()))for k,v in sorted(votes.items())},exclude=sorted(skip),pairs_hash=c.digest(dict(tr)),n=468,types=len(tr),mapped=tot,hits=correct)
 return result,tr
def verify(slots):
 result,tr=fit(slots)
 assert result==json.loads((D/'keys.json').read_text())
 return result['keys'],set(result['exclude']),tr
if __name__=='__main__':
 d=c.load();s,where=c.parse(d);data,_=fit(s)
 text=json.dumps(data,ensure_ascii=False,indent=1)+'\n'
 if '--record'in sys.argv:
  with (D/'keys.json').open('x')as f:f.write(text)
 else:verify(s)
 print(len(data['exclude']),data['keys'])
