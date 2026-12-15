"""Synthetic and blinded controls; all spelling choices fixed independently of manuscript."""
import unicodedata,itertools,hashlib,json,os
from pathlib import Path
from core import *
import worddata as wd
def toy():
 # Exhaustively compare one and two observations, anchors, noninjective collisions,
 # and free one-position unknowns. Distinct source symbols may map to same output.
 carriers=['a','a?','?b','??','ab','bc','ca','aa','c?','abc','ab?','??c']
 targets=['A','B','C','AB','AC','BC','ABC']
 candidates=[(u,v)for u in carriers for v in targets if len(u)==len(v)]
 def brute(p,inv):
  alph=sorted(set(''.join(a for a,b in p)) - {'?'})
  for assignment in itertools.product('ABC',repeat=len(alph)):
   if inv and not unique(assignment):continue
   M=dict(zip(alph,assignment));ok=True
   for s,t in p:
    possible=set(''.join(z)for z in itertools.product(*[['A','B','C']if v=='?'else [M[v]]for v in s]))
    if not any(sig(q)==sig(t)for q in possible):ok=False;break
   if ok:yield M
 n=k=0
 for p in itertools.product(candidates,repeat=2):
  C=[(v,{sig(u):['x','y']})for u,v in p]
  # Duplicate target with different allowed source bags is not our ordered
  # identical-pool 'twice anywhere' case; use canonical order where needed.
  if C[0][0]==C[1][0]:C.sort(key=lambda row:next(iter(row[1])))
  for inv in (False,True):
   ways=list(brute(p,inv))
   result,_=feasible(C,invert=inv)
   assert bool(ways)==bool(result),(p,inv,result,ways)
   if result:validate(C,result,inv)
   if inv and '?' not in ''.join(u for u,v in p):
    assert counts(C)['keys']==len(ways)
    k+=1
   n+=1
 return {'decisions':n,'injective_counts':k}
def dante():
 p=Path(os.environ.get('VM_DANTE','../../input/examples/divina_commedia.txt'))
 assert wd.sha(p.read_bytes())=='aafa15bbc0644dac7680ce3d0e4494b99775fbc83394cb7ad88145a0f8d6b31e'
 lines=[s for s in p.read_text().splitlines()[3:]if s.strip()][:12]
 plain=[]
 for j,l in enumerate(lines,1):
  line=''.join(c for c in unicodedata.normalize('NFD',l.upper())if unicodedata.category(c)!='Mn')
  plain.extend((j,i,w)for i,w in enumerate(re.findall('[A-Z]+',line),1))
 targets=('NOSTRA','VITA','FORTE','MORTE','ALTRE','SELVA')
 A='ABCDEFGHIJKLMNOPQRSTUVWXYZ';c=list(A.lower());rng=random.Random(20184155);rng.shuffle(c);K=dict(zip(A,c))
 cipher=[]
 for j,i,s in plain:
  a=list(make_word(s,K));rng.shuffle(a);cipher.append((j,i,''.join(a)))
 anchor=next(x for x,(j,i,s)in zip(cipher,plain)if s==targets[0])
 C=[(t,wd.bags(cipher if i else [anchor],len(t)))for i,t in enumerate(targets)]
 bound=wd.repeat(C); res=counts(bound)
 exp=tuple(sig(make_word(t,K))for t in targets)
 assert any(xx==exp for xx,yy in injection(bound))
 inv={v:k for k,v in K.items()if k in ''.join(targets)}
 assert inv in list(solutions(exp,targets))
 for invert in (True,False):
  result,_=feasible(C+C[-1:],invert)
  assert result;validate(C+C[-1:],result,invert)
 actual={t:[[j,i]for j,i,w in plain if t==w]for t in targets}
 assert all(actual.values()) and len(actual['SELVA'])>=2
 return dict(id='Dante, Inferno I, lines 1–12; modern edited excerpt',actual=actual,words=len(cipher),counts=res,true_key_survives=True)
def planted():
 X=list('abcdefghijklmnopqrstuvwxy');rng=random.Random(4814);rng.shuffle(X)
 letters=sorted(set(''.join(wd.T)));K=dict(zip(letters,X))
 C=[]
 for t in wd.T:
  z=sig(make_word(t,K));C.append((t,{z:[1,2] if t=='EBOLI' else [1]}))
 positives=counts(C);assert positives['keys']==2,positives
 Z=list(solutions(tuple(next(iter(d))for _,d in C),wd.T))
 assert {v:k for k,v in K.items()}in Z
 # Replace ALITO's input by five letters selected *outside* the six anchor.
 # They do not overlap, but A and I have to be shared for an injective map.
 bad=''.join(c for c in X if c not in next(iter(C[0][1])))[:5]
 C[3]=('ALITO',{sig(bad):[1]})
 assert not counts(C)['keys'] and feasible(C,True)[0] is None
 return {'six_words_planted':positives,'corrupted_ALITO_zero_injective':True}
if __name__=='__main__':print(json.dumps({'toy':toy(),'real':dante(),'planted':planted()},indent=1))

