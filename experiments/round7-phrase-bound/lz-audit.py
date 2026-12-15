"""Regenerate LZ counts with a distinct suffix-automaton algorithm.
No use of the sliding frontier in frontier.cpp; this checks actual witnesses, not their global maximality."""
from streams import *
from time import monotonic
sam=Path(os.environ.get('VM_SAM_BIN',D/'sam')).resolve()
def verify(x,cond,seen):
 seq=alphabet(x);rows=list(dict.fromkeys((a,b,r)for a,b,r,_,_ in cond))
 s=f'{len(seq)} {len(rows)}\n'+' '.join(str(ord(c))for c in seq)+'\n'+'\n'.join(f'{a} {b} {r}'for a,b,r in rows)+'\n'
 counts=list(map(int,subprocess.check_output([str(sam)],input=s.encode()).split()))
 use=dict(zip(rows,counts,strict=True));z=0
 for a,b,r,op,lim in cond:
  count=use[(a,b,r)]
  if op=='=':assert count==lim,(count,lim,a,b,r)
  else:assert op=='<='and count<=lim,(count,lim,a,b,r)
  z+=1
 seen['inequalities']+=z;seen['distinctBlockCounts']+=len(rows);seen['verifiedLetters']+=sum(b-a for a,b,r in rows)
 return sig(counts)
def main():
 src=json.loads((D/'sources.json').read_text());rec=json.loads((D/'intervals.json').read_text());refs,files=corpus()
 seen=Counter();summary={}
 x=''.join(''.join(w)for n in range(1,9)for w in itertools.product('01',repeat=n));p=0;conditions=[]
 for n in range(1,9):
  for w in itertools.product('01',repeat=n):
   assert x[p:p+n]==''.join(w)
   conditions.append((p,p+n,0,'=',exact(x[p:p+n])));p+=n
 summary['binary']=verify(x,conditions,seen)
 for name,record in src.items():
  if not name.endswith(':full'):continue
  arr=trans(*name.split(':')[:3])[0];cond=[]
  for ext in ('first','last','full'):
   nm=name[:-4]+ext;item=src[nm];a,b=item['positions']
   assert item['inputHash']==sig(arr[a:b])
   cond.extend([(a,b,0,'=',item['zForward']),(a,b,1,'=',item['zBack'])])
  summary[name]=verify(arr,cond,seen)
 for tag,t in refs.items():
  tic=monotonic();cond=[]
  for key,result in rec['data'][tag].items():
   u=src[key];a=result['offset'];b=a+result['maxBoth']
   cond.extend([(a,b,0,'<=',u['bF']),(a,b,1,'<=',u['bB'])])
   for pct,info in result['floor'].items():
    assert info['length']==(u['N']*int(pct)+99)//100
    for isrev,dr in enumerate(['minForward','minReversed']):
     a=info[dr+'Offset'];b=a+info['length']
     cond.append((a,b,isrev,'=',info[dr]))
    if info['firstExact']>=0:
     a=info['firstExact'];b=a+info['length']
     cond.extend([(a,b,0,'<=',u['bF']),(a,b,1,'<=',u['bB'])])
  summary[tag]=verify(t,cond,seen)
  print(tag,len(cond),round(monotonic()-tic,2),flush=True)
 print(seen);saved('lz-audit.json',dict(total=seen,hashes=summary))
if __name__=='__main__':main()
