"""Redundant checks from public literal shapes and target lists. No dynamic evaluation."""
from collections import Counter,defaultdict
from itertools import product
from functools import lru_cache
import ast,os,re,json,math
from pathlib import Path
import engine as E
import inverse as I
import attest as T
import order as O

def glossary():
 # Verify all literal pairs without executing the original file. Use first physical index for priority,
 # last value for identical dictionary keys. Secondary normalization alias retains first unless exact.
 raw=defaultdict(list)
 for j,s in enumerate(E.source.splitlines(),1):
  if not 14<=j<=934:continue
  if not re.match(r'\s+"[^"]+":\s*"',s):continue
  k,g=list(ast.literal_eval('{'+s.strip()+'}').items())[0]
  l='persian'if j<305 else 'turkish'if j<574 else 'arabic'
  assert E.rows[j]==(l,k,g)
  raw[l,k].append(j)
 assert sum(len(v)for v in raw.values())==900
 assert {e[-1]for e in raw.values()}=={j for v in E.entries.values()for j in v.values()}
 return raw
def n(w):
 s=''
 for c in w:
  a='a'if c in 'oea'else 'i'if c in 'iyu'else c
  if a in 'ia'and s.endswith(a):continue
  s+=a
 return s
def dictionary(raw):
 D={l:{}for l in E.entries}
 for (l,w),ids in raw.items():
  if len(n(w))>=2:D[l].setdefault(n(w),ids[-1])
 for (l,w),ids in raw.items():D[l][w]=ids[-1]
 assert D==E.normdict()
 return {b:{u:i for l in reversed(parts)for u,i in D[l].items()}for b,parts in E.order.items()}
def plain(w):
 t=w[2:]if w.startswith('qo')and len(w)>=4 and w not in E.protected else w
 return re.sub('^c(?=h|th|ph|fh|k|t)','',t,count=1)if len(t)>=3 else t
def shifted_within(t,i):
 w=plain(t[i]);x=plain(t[i-1])if i else '';y=plain(t[i+1])if i+1<len(t)else''
 def change(a,b):
  return bool(len(a)>1 and re.search('(cth|sh|[ktpfrl])$',a) and re.match('[aoeyi]..',b))
 h=x[-1]if change(x,w)else w[0]
 v=y[0]if change(w,y)else w[-1]
 return h+w[1:-1]+v if len(w)>1 else w
raw=glossary();D=dictionary(raw)
# Source tuple literals read, no invocation of external functions.
L={v.targets[0].id:ast.literal_eval(v.value) for v in ast.walk(E.tree)if isinstance(v,ast.Assign) and isinstance(v.targets[0],ast.Name)and v.targets[0].id in ('suffixes','heavy_ends','vowels')}
assert L['suffixes']==E.SFX
@lru_cache(None)
def candidates(w):
 if len(w)<2:return ()
 forms=[w]
 while len(forms)<4:
  v=forms[-1]
  try:s=next(s for s in L['suffixes']if len(v)>len(s)+1 and v.endswith(s))
  except StopIteration:break
  forms.append(v[:-len(s)])
 primary=len(forms)
 for i in range(primary):
  if len(forms[i])<3 or forms[i][0]not in 'yodscklh':continue
  y=forms[i][1:]
  forms.append(y)
  forms.extend(y[:-len(s)]for s in L['suffixes']if y.endswith(s)and len(y)>len(s)+1)
 return tuple(dict.fromkeys(forms))
def lookup(w,x,d):
 if 'y'in (w,x):return 0
 return next((D[d][key]for c in candidates(x)+candidates(w)for key in (c,n(c))if key in D[d]),None)
def checkphrase(W):
 d='B'if sum(bool(re.search(r'^qo|(?:dy|shy|ty|ly|aiin)$',v))for v in W)*4>=len(W)else 'A'
 R=E.scan(W)
 assert R['mode']==d
 for i,w in enumerate(W):
  x=shifted_within(W,i)
  t=R['events'][i]
  assert E.stems(x,2)==candidates(x)
  assert t['clean']==plain(w) and t['shift']==x and t['line']==lookup(w,x,d)
def main():
 A=json.load(open('attestation.json'))
 C=[x["raw"]for x in A["control"]["events"]]
 for t in [E.quoted,E.demo,C,E.quoted[::-1]]:checkphrase(t)
 # Every possible ordered center environment on the printed words, and 3,000+ manuscript words.
 unique=sorted(set(E.quoted));nterms=0
 for a,w,b in product(unique,repeat=3):
  if Counter([a,w,b])<=Counter(E.quoted):checkphrase([a,w,b]);nterms+=1
 t=[u for p,q in T.sample('IT').items()if I.zodiacface(p)for _,_,u in T.words(q)if T.clear(u)]
 checkphrase(t)
 inverse=json.load(open("inverse.json"));tested=0
 for k,B in inverse['bounds'].items():
  for j,v in B['entries'].items():
   for d in 'AB':
    q=v[d]['witness']
    if not q:continue
    w=q['raw'];assert set(w)<=set(B['A'])
    test=[w]+(['or']*4 if d=='A'else['qo'])
    checkphrase(test)
    assert E.scan(test)['events'][0]['line']==int(j)
    tested+=1
 # Exact word-preserving product result cross-check by separate integer hypergeometric formula:
 # for quoted only, 6 of 7 eligible left identities change root for ALL four eligible rights.
 R=O.pair_costs(E.quoted,1);assert all(len(x)==4 for x in R.values())
 all_changed=sum(all(z>0 for z in x.values())for x in R.values())
 assert all(all(z>0 for z in x.values())or not any(x.values())for x in R.values())
 right=len(next(iter(R.values())))
 n=len(E.quoted);m=math.prod(math.factorial(c)for c in Counter(E.quoted).values())
 # Assign distinct successors (including END) to special lefts; count the complement by inclusion-exclusion.
 num0=sum((-1)**i*math.comb(all_changed,i)*math.perm(right,i)*math.factorial(n-i)for i in range(min(all_changed,right)+1))
 assert num0==O.census(E.quoted,1)[0]*m
 print(json.dumps(dict(row_count=sum(map(len,raw.values())),effective=len(raw),n_triples=nterms,
      chart_words=len(t),witness_reruns=tested,active_left=all_changed,n_right=right,
      independent_unchanged=num0//m,other_root_count=(math.factorial(n)-num0)//m),indent=2))
if __name__=='__main__':main()
