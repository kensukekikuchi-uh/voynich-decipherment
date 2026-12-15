"""Restricted maps on Tucker & Talbert 2013, not a proposition about the language."""
import re,itertools,collections,hashlib,json,sys
from pathlib import Path
D=Path(__file__).resolve().parent
def checkplan():
 assert hashlib.sha256((D/'PLAN.md').read_bytes()).hexdigest()=='df14d3b44e5ff752f8d54ca4745e4888cc8af6a69c9ee1dbc1b971b0edf7be03'
TRAIN=[('8','soity','nashtli'),('4','chofary','maguoey')]
TEST=[('28','tolsasy','tlacanoni'),('min','oteos','atlaan'),('fish','otolal','atlacaaca'),('11','ofaldo','aguocacha'),('2','sochorcfhy','namaepi'),('7','cholsain','macanol'),('14','olcheom','acamaaya'),('5','sar char daiin dy','noemoechollchi')]
EXTRA=[('min2','oteos','atlan'),('minZ','okeos','atlaan'),('minZ2','okeor','atlaan'),('fishIT','otylal','atlacaaca'),('7Z','chalsain','macanol'),('5Z','sarchar daiindy','noemoechollchi')]
def units(s,scheme):
 pats=['cth','ckh','cph','cfh','ch','sh'] if scheme!='E2' else []
 if scheme=='E3':pats += ['iin$','in$']
 return tuple(u for w in s.split()for u in re.findall('|'.join(pats+['.']),w))
def fit(u,v,known):
 # Enumerate all possible initial segmentations, no output length cap.
 if len(v)<len(u):return
 if not u:
  if not v:yield dict(known)
  return
 a=u[0]
 if a in known:
  out=known[a]
  if v.startswith(out):yield from fit(u[1:],v[len(out):],known)
 else:
  for j in range(1,len(v)-len(u)+2):
   yield from fit(u[1:],v[j:],{**known,a:v[:j]})
def train(scheme,norm,tl,variant):
 K=[{'t':'tl'}if tl else {}]
 for id,src,label in TRAIN:
  if variant and id=='4':src='chofany'
  if norm:label=re.sub('y$','i',label)
  K=[m for k in K for m in fit(units(src,scheme),label,k)]
 return sorted(K,key=lambda m:json.dumps(m,sort_keys=True))
def inventory(row,scheme,K):
 idx,src,ans=row;u=units(src,scheme)
 missing=sorted(set(u)-K[0].keys())if K else sorted(set(u))
 pats=[tuple(k.get(a) for a in u)for k in K]
 displays=['|'.join(v if v else '?' for v in p)for p in pats]
 def matches(t):
  # Unknown occurrences can even disagree with each other: intentionally optimistic.
  return sum(bool(re.fullmatch(''.join(re.escape(v) if v else '.+'for v in p),t))for p in pats)
 pred=sorted(set(''.join(p)for p in pats))if not missing else []
 return dict(id=idx,src=src,target=ans,units=u,unknown=missing,optimistic_matches=matches(ans),
             masks=displays,outputs=pred,closed_prediction=len(pred)==1,correct=pred==[ans]),matches
def negative(q,rows):
 tabs=[[int(m(r[2])>0)for r in rows] for _,m in q]
 dist=collections.Counter(sum(tabs[i][j]for i,j in enumerate(js))for js in itertools.permutations(range(len(rows))))
 observed=sum(tabs[i][i]for i in range(len(rows)))
 return dict(binary_compatibility=tabs,observed=observed,distribution={str(k):v for k,v in dist.items()},
             greater_equal=sum(v for k,v in dist.items()if k>=observed),total=sum(dist.values()))
def assess(scheme,norm,tl,variant):
 K=train(scheme,norm,tl,variant);ret={'n_keys':len(K),'keys':K}
 if not K:return ret
 scores=[inventory(row,scheme,K)for row in TEST]
 ret.update(rows=[r for r,_ in scores],other_foil=negative(scores[:4],TEST[:4]),all_foil=negative(scores,TEST),
            extra=[inventory(r,scheme,K)[0]for r in EXTRA])
 return ret
def control():
 # Artificial known system checks there is a unique solution even with homophones and 2-letter emissions.
 # Same shape with same target spelled consistently: direct control.
 k=list(fit(units('chxchz','E1'),'maamaaa',{'x':'a','z':'aa'}))
 assert k==[{'x':'a','z':'aa','ch':'ma'}],k
 assert inventory(('pos','zchx','aamaa'),'E1',k)[0]['correct']
 assert not inventory(('neg','zchx','aamab'),'E1',k)[0]['optimistic_matches']
 rr=inventory(('unknown','zhx','aazaa'),'E1',k)[0]
 assert not rr['closed_prediction'] and rr['optimistic_matches']
 assert not inventory(('short','zhx','aaa'),'E1',k)[0]['optimistic_matches']
 assert not list(fit(('x','x'),'ab',{}))
 assert list(fit(('x','y'),'aa',{}))==[{'x':'a','y':'a'}]
 assert len(list(fit(('v','x','y'),'abcdef',{})))==10
 assert units('cth cfhy ch ckhiin y','E3')==('cth','cfh','y','ch','ckh','iin','y')
 assert not any(r[2].endswith('y')for r in TEST+EXTRA)
def build():
 checkplan();control();out={}
 for sch,n,t,v in itertools.product(['E1','E2','E3'],[False,True],[False,True],[False,True]):
  q=assess(sch,n,t,v)
  label='_'.join([sch,'B'if n else'A','tl'if t else'free','n'if v else'r'])
  out[label]=q
  print(label,len(q['keys']), ''.join('+'if r['optimistic_matches']else'-'for r in q.get('rows',[])),sum(r['correct']for r in q.get('rows',[])))
 return out
def write(out,fn):
 path=D/fn;b=json.dumps(out,sort_keys=True,indent=1,ensure_ascii=False)+'\n'
 if '--make'in sys.argv:path.write_text(b)
 else:assert path.read_text()==b
if __name__=='__main__':
 out=build();write(out,'results.json')
 z=out['E1_B_tl_r']
 print(z['keys'])
 for a in z['rows']+z['extra']:print(a['id'],a['src'],a['target'],a['unknown'],a['optimistic_matches'],a['masks'])
 print(z['other_foil'],z['all_foil'])
