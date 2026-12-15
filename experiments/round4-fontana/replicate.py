"""Noisy retrieval replication. Fixed metrics in REPLICATION-PLAN.md; no fitting of key or positions."""
from source import D,pages
from collections import Counter,defaultdict
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import json,hashlib,random,re,subprocess,functools,unicodedata as ud
key='abcdefghiklmnopqrstuxyz'
def python_cost(q,p):
 @functools.lru_cache(None)
 def d(i,j):
  if i==len(q):return len(p)-j
  if j==len(p):return 100000 if '*' in q[i:] else len(q)-i
  if q[i]=='*':return min(d(i+1,j+1),d(i,j+1))
  return min(d(i+1,j)+1,d(i,j+1)+1,d(i+1,j+1)+int(q[i]!='?'and q[i]!=p[j]))
 return d(0,0)
def run_cpp(qs,ps,start,correct):
 chunks=[' '.join(map(str,(len(ps),start,correct,len(qs)))),*ps,*qs]
 r=subprocess.run([str(D/'font-cost')],input='\n'.join(chunks)+'\n',text=True,capture_output=True,check=True)
 full,*other=r.stdout.splitlines()
 return list(map(int,full.split())),[list(map(int,s.split()))for s in other]
def unit():
 rng=random.Random(4416)
 cases=[(''.join(rng.choices('a b',k=rng.randint(2,20)))) for _ in range(50)]
 for _ in range(24):
  q=''.join(rng.choices('a b*?',k=rng.randint(2,12)))
  a,_=run_cpp([q],cases,len(cases),0)
  expected=[python_cost(q,x)for x in cases]
  assert [min(x,99999) for x in a]==[min(x,99999)for x in expected]
def parse(fn):
 raw=Path(fn).read_text().strip().replace('~','').replace('|',' ').replace('\n',' ').replace('-','').replace('.','')
 raw=' '.join(raw.split())
 assert re.fullmatch(r'(?:[01][0-9]|2[0-3]|[ *?])+',raw)
 def decode(k):return re.sub(r'\d\d',lambda m:k[int(m[0])-1],raw)
 return decode
def mk(q,keychange,seed):
 rng=random.Random(seed);origin=q(key);known=re.findall('[a-z]',origin)
 yield origin
 for _ in range(9999):
  if keychange:trial=q(''.join(rng.sample(key,len(key))))
  else:
   t=iter(rng.sample(known,len(known)));trial=re.sub('[a-z]',lambda m:next(t),origin)
   assert Counter(trial)==Counter(origin)
  assert re.sub('[a-z]','',trial)==re.sub('[a-z]','',origin)
  yield trial
def normalize(s):
 return re.sub('[^a-z]','',ud.normalize('NFKD',s.lower()).encode('ascii','ignore').decode()).replace('v','u').replace('j','i')
def win(pg,n):
 return [(k,i+1,q[i:i+n])for k,q in pg.items()for i in range(len(q)-n+1)]
def summary(a,d):
 return {'n':len(a),'better':sum(t<d for t in a),'equal':a.count(d),'median_upper':sorted(a)[len(a)//2],'min':min(a)}
def perm(a,d):
 return dict(**summary(a,d),plus1=(1+sum(t<=d for t in a))/(1+len(a)),hist=sorted(Counter(a).items()))
def task(job):
 idx,sep=job
 n,folio,start,fn,seed=[(15,'86v',1,'blind-ids.txt',63586),(11,'87r',22,'replication-ids.txt',63587)][idx]
 q=parse(fn);pg=pages()
 assert hashlib.sha256((json.dumps(pg,indent=2)+'\n').encode()).hexdigest()==Path('printed_sha256.txt').read_text().strip()
 w=win(pg,n);N=len(w);gold=next(i for i,(k,j,t) in enumerate(w) if k==folio and j==start)
 for name in ('phil','vienna'):
  raw=json.loads((D/(name+'-lines.json')).read_text())
  passages={k:list(filter(None,map(normalize,' '.join(lines).split()))) for k,lines in raw.items()}
  w.extend(win(passages,n))
 ps=[sep.join(z) for k,j,z in w]
 r={'folio':folio,'expected_start1':start,'nwords':n,'expected_length':len(ps[gold]),'mode':'with_boundary' if sep else 'joined','symbols':sum(c.isalpha()for c in q(key)),'types':len(set(q(key))&set(key)),'wildcard_single':q(key).count('?'),'wildcard_many':q(key).count('*'),'words_blind':len(q(key).split()),'n_exact_complete_words':len(re.findall(r'(?<!\S)[a-z]+(?!\S)',q(key))),'n_exact_4word15plus':0,'null':{}}
 segments=q(key).split()
 for i in range(len(segments)-3):
  x=segments[i:i+4]
  if sum(map(len,x))>=15 and all(t.isalpha()for t in x) and any(a[:4]==x for _,_,a in win(pg,4)):r['n_exact_4word15plus']+=1
 for mode in [True,False]:
  rows=[sep.join(s.split()) for s in mk(q,mode,seed+(0 if mode else 1000))]
  scores,others=run_cpp(rows,ps,N,gold)
  d=scores[gold]
  assert d==python_cost(rows[0],ps[gold])
  if mode:
   r.update({'query_length':len(rows[0]),'gold':d,'same_book':summary(scores[:N],d),'nearest':[(k,j,scores[i])for i,(k,j,x) in enumerate(w[:N])if scores[i]==min(scores[:N])], 'other_manuscripts':{src:summary([scores[i]for i,(k,j,x)in enumerate(w) if src in k],d)for src in ['Phi_10a135','ONB_4135','ONB_4680']}})
   r['same_book_all']=[(k,j,scores[i])for i,(k,j,x) in enumerate(w[:N])]
  else:assert d==r['gold']
  r['null']['key'if mode else'order']={'target':perm([a[0]for a in others],d),'open':perm([a[1]for a in others],d)}
 # Descriptive, deliberately stripped query: removes all uncertainties and all spaces, i.e. observed IDs only.
 stripped=''.join(c for c in q(key)if c.isalpha())
 stripped_s,_=run_cpp([stripped],[''.join(z)for k,j,z in w[:N]],N,gold)
 r['known_letters_only_no_spaces']={'gold':stripped_s[gold],**summary(stripped_s,stripped_s[gold])}
 # Repetition-only baseline: canonicalize by first occurrence order. This ignores letter identity, does not fit gaps, and can be weak.
 def canonical(t):
  order={}
  return ''.join(order.setdefault(x,key[len(order)] if len(order)<len(key) else '?') if x.isalpha() else x for x in t)
 patt,_=run_cpp([canonical(rows[0])],[canonical(p)for p in ps[:N]],N,gold)
 r['repetition_only']={'gold':patt[gold],**summary(patt,patt[gold])}
 r['passed_place_gate']=bool(not sep and r['same_book']['better']==0 and r['same_book']['equal']==1 and all(x['open']['plus1']<=.01 for x in r['null'].values()))
 print(folio,r['mode'],d,r['same_book'],{k:v['open']['plus1']for k,v in r['null'].items()},flush=True)
 return r
if __name__=='__main__':
 subprocess.run(['sha256sum','--check','protocol.sha256'],check=True)
 subprocess.run(['g++','-O3','-std=c++17','distance.cpp','-o',str(D/'font-cost')],check=True)
 unit()
 with ThreadPoolExecutor(2) as pool:
  out=list(pool.map(task,[(i,s)for i in [1,0]for s in ['',' ']]))
 Path('retrieval.json').write_text(json.dumps(out,indent=2,sort_keys=True)+'\n')

