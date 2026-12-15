"""Explicit finite-set key, no language model or added completions."""
from common import *
from itertools import product,permutations
K0={'d':('t',),'o':('a',),'a':('a','u'),'e':('c','e'),'r':('r',),'ii':('n',),'l':('d',),'n':('d',),'ch':('i',),'sh':('in','im'),'t':('m','v'),'k':('n','f'),'p':('p','b'),'cth':('mini','vini'),'ckh':('nini','fini'),'cph':('pini','bini'),'Y':('con','cun','com','cum'),'y':('us','os','es','s','um'),'s':('cer',),'g':('cis',)}
UNITS=tuple(sorted((u for u in K0 if u!='Y'),key=lambda u:(-len(u),u)))
@lru_cache(maxsize=240000)
def units(w):
 u=[];i=0
 while i<len(w):
  v=next((v for v in UNITS if w.startswith(v,i)),None)
  if v is None:return ()
  if v=='y':
   if len(w)==1 or i not in (0,len(w)-1):return ()
   if i==0:v='Y'
  u.append(v);i+=len(v)
 return tuple(u)
def spell(u):return ''.join(u).lower()
def allkeys():
 blocks=[('ch','o'),('a','e'),('d','r','ii','l'),('t','k','p')]
 for ps in product(*(permutations(b)for b in blocks)):
  repl={a:b for group,swap in zip(blocks,ps)for a,b in zip(group,swap)}
  repl['n']=repl['l']
  for g in 'tkp':repl['c'+g+'h']='c'+repl[g]+'h'
  yield (' '.join(','.join(p)for p in ps)),{k:K0[repl.get(k,k)]for k in K0}
def expand(u,k=K0):
 return {''.join(v)for v in product(*(k[x] for x in u))}if u else set()
def canonk(k):
 return {c:tuple(canon(t) for t in xs)for c,xs in k.items()}
def inverse():
 """Expansions consume at least one char; start/end abbreviation constraints. Lexical tiebreak applied to whole coded string, no greedy substitution."""
 table=defaultdict(list)
 for u,options in canonk(K0).items():
  for x in options: table[x[0]].append((u,x))
 def encode(t):
  @lru_cache(None)
  def visit(i,need):
   if i==len(t):return () if not need else None
   best=None;rank=None
   for u,x in table[t[i]]:
    if not t.startswith(x,i):continue
    j=i+len(x)
    if u=='Y' and i!=0 or u=='y' and j!=len(t):continue
    v=visit(j,max(0,need-1))
    if v is None:continue
    ids=(u,)+v;r=(len(ids),spell(ids))
    if rank is None or r<rank:best=ids;rank=r
   return best
  u=visit(0,3)
  if u is None:return None
  assert u==units(spell(u)) and len(u)>=3 and t in expand(u,canonk(K0))
  return spell(u)
 return encode
def edit(s,t):
 last=list(range(len(t)+1))
 for i,a in enumerate(s,1):
  curr=[i]
  for j,b in enumerate(t,1):
   curr.append(min(last[j]+1,curr[j-1]+1,last[j-1]+int(a!=b)))
  last=curr
 return last[-1]
def worked(train):
 o={}
 for tag,w,target in [
 ('sec1_report_as_y','doary','taurus'),('sec1_ZL_IT','doaro','taurus'),('sec2','todaraiily','maturandus'),('sec6','pchocthy','piaminis'),
 ('f66r_1','otcheo','amica'),('f66r_2_raw','daiin','tund'),('f66r_2_complete','daiin','tundebat'),('f66r_3','chty','imum'),('f66r_4_raw','ykees','confeccer'),('f66r_4_complete','ykees','confecerat'),('f66r_5_raw','cheg','iecis'),('f66r_5_optionA','cheg','iecur'),('f66r_5_optionB','cheg','iecinoris'),
 ('f65v_1_ZL','ykchedy','confictus'),('f65v_1_IT','ykchhdy','confictus'),('f65v_2','chedy','ictus'),('f65v_3','shckhdy','infinitus')]:
  u=units(w);x=expand(u);d=min((edit(v,target) for v in x),default=None)
  o[tag]=dict(assumed_EVA=w,goal=target,units=u,choices=len(x),exact=target in x,minimum_edits=d,nearest=sorted(v for v in x if edit(v,target)==d)[:4],lexicon=sorted(set(map(canon,x)) & train.keys()))
 o['suffixes']={w:dict(full_choices=len(expand(units(w))),with_us=sorted(s for s in expand(units(w)) if s.endswith('us'))) for w in ('dy','edy','eedy','eeedy')}
 return o
def getsets(pros):
 subsets={};meta={}
 for section,(r,m)in pros.items():
  counts={}
  for name,cnt in r.items():
   counts[name]=dict(tokens=cnt.total(),types=len(cnt))
   if name=='slots':continue
   cod=Counter({w:n for w,n in cnt.items() if units(w)})
   eligible=Counter({w:n for w,n in cod.items()if len(units(w))>=3})
   counts[name].update(codable_tokens=cod.total(),codable_types=len(cod),eligible_tokens=eligible.total(),eligible_types=len(eligible))
   subsets[section+'.'+name]=eligible
  meta[section]=dict(**m,counts=counts)
 return subsets,meta
def makepos(test):
 enc=inverse();classmap=defaultdict(list)
 for t in sorted(test):
  z=enc(t)
  if z:classmap[z].append(t)
 return classmap
def trie(vocab,med):
 t={}
 for w in vocab:
  nd=t
  for a in w:
   if a not in nd:nd[a]={}
   nd=nd[a]
  nd['!']=1 if w in med else 0
 return t
def lookup(u,key,root):
 # Under these linked permutations normalized options at any position are distinct,
 # and all length variation is confined to the final group. No duplicate path.
 ns=[root]
 for s in u:
  nxt=[]
  for nd in ns:
   for a in key[s]:
    if len(a)==1:
     v=nd.get(a)
    else:
     v=nd
     for k in a:
      v=v.get(k)
      if v is None:break
    if v is not None:nxt.append(v)
  if not nxt:return 0,0
  ns=nxt
 hits=[v['!']for v in ns if '!'in v]
 return len(hits),sum(hits)
def score():
 import statistics as st
 train,med,test,corpora=dictionaries()
 samples,native=getsets(prose())
 positive=makepos(test)
 samples['Latin.test.encoded']=Counter({k:len(v)for k,v in positive.items()})
 samples['Latin.test.distinct_codes']=Counter({k:1 for k in positive})
 pool=sorted(set().union(*(set(s)for s in samples.values())))
 idx={a:i for i,a in enumerate(pool)}
 tree=trie(train,med);un=[units(x)for x in pool]
 ks=list(allkeys());assert len(ks)==576 and ks[0][1]==K0
 spec={};counts=defaultdict(list);real={}
 for name,g in samples.items():
  spec[name]=[(idx[x],p if name=='Latin.test.encoded'else 1)for x,p in g.items()]
 for ik,(lab,key)in enumerate(ks):
  dc=canonk(key)
  hits=[lookup(u,dc,tree)for u in un]
  if ik==0:
   for i,u in enumerate(un):
    opts=expand(u,dc);h=sorted(opts & train.keys())
    assert hits[i]==(len(h),len(opts & med.keys()))
    import math
    assert len(opts)==math.prod(len(dc[s])for s in u)
    real[pool[i]]=h
  for d,t in enumerate(('pooled','medieval3')):
   hh=[v[d]for v in hits]
   for name,space in spec.items():
    no=one=many=0
    for i,wt in space:
     n=hh[i]
     if n==0:no+=wt
     elif n==1:one+=wt
     else:many+=wt
    counts[t+'.'+name].append((one,one+many,many,no))
 def summary(vals):
  a={}
  for col,key in enumerate(('one','any','many','zero')):
   vs=[v[col]for v in vals];b=vs[0];comp=vs[1:]
   a[key]=dict(observed=b,min_false=min(comp),p50_false=st.median(comp),max_false=max(comp),ge_including_true=sum(z>=b for z in vs),gt=sum(z>b for z in vs),total=len(vs))
  return a
 recovery=Counter()
 ambiguity=[]
 for z,truths in sorted(positive.items()):
  got=real[z]
  for truth in truths:
   cat='none' if not got else ('one_'if len(got)==1 else'many_')+('correct'if truth in got else'wrong')
   recovery[cat]+=1
  if len(truths)>=2 and len(got)>=2 and len(set(truths)&set(got))>=2 and len(ambiguity)<4:
   ambiguity.append(dict(code=z,attested_truths_here=sorted(set(truths)&set(got)),choices_in_train=got))
 scored={t:summary(v)for t,v in counts.items()}
 coll={n:dict(unique_seen=sum(c for w,c in g.items() if len(real[w])==1),total_tokens=g.total(),all_choices=sorted(Counter(len(expand(units(w)))for w in g).items()),covered=sorted(Counter(len(real[w])for w in g).items()))for n,g in samples.items() if n.startswith('Q')}
 posdata=dict(all_types=len(test),encodable=sum(map(len,positive.values())),distinct_codes=len(positive),found_as=dict(recovery),witnesses=ambiguity,code_collisions=sum(len(v)>1 for v in positive.values()))
 data=dict(corpora=corpora,pooled_types=len(train),medieval_types=len(med),examples=worked(train),source_stats=native,diagnostics=coll,positive=posdata,totals=scored)
 out('key-results.json',data)
 out('key-counts.json',{k:[[a,b]for a,b,_,_ in rows]for k,rows in counts.items()})
 print('positive',posdata['encodable'],len(positive),dict(recovery))
 for t,s in sorted(scored.items()):
  print(t,*[(s[n]['observed'],s[n]['p50_false'],s[n]['ge_including_true'])for n in ('one','any')],flush=True)
 return data
if __name__=='__main__':score()

