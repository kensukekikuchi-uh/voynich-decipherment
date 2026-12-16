"""Upper/lower envelopes simultaneously covering every independent editorial comma."""
from strict import *
AA=tuple(alphabets())
def variants(line,alpha,rev):
 # y=0 join, y=1 split at each comma. Keep original character positions even in reverse.
 assert not re.search(r'^[.,]|[.,]$|[.,]{2}',line)
 m=line.count(',')
 options=[]
 for choices in itertools.product((0,1),repeat=m):
  cc=iter(choices);cuts=[-1]+[i for i,c in enumerate(line)if c=='.'or(c==','and next(cc))]+[len(line)]
  words=[scan(line[a+1:b].replace(',',''),alpha)for a,b in zip(cuts,cuts[1:])]
  cells=[]
  for a,b,c,u,v in zip(cuts,cuts[1:],cuts[2:],words,words[1:]):
   key=(a+1,b,c)
   pair=((v[::-1],u[::-1])if rev else (u,v)) if u and v else None
   cells.append((key,pair))
  if rev:cells.reverse()
  options.append(cells)
 assert len(options)==2**m
 return options
def inputs(ed,alpha,rev):
 raw={p+'.'+str(i):s for p in ['f58r','f58v']for i,k,s in page(p,ed)}
 return {n:variants(s,alpha,rev)for n,s in raw.items()}
def distinct(d):
 q=[];parses=[]
 for row,options in d.items():
  idx={};cases=[]
  for case in options:
   selection=[]
   for pos,pair in case:
    if pos not in idx:
     idx[pos]=len(q)
     q.append((row,pos,pair))
    else:assert q[idx[pos]]==(row,pos,pair)
    selection.append(idx[pos])
   assert len(selection)==len(set(selection))
   cases.append(tuple(selection))
  parses.append(cases)
 return q,parses
def score(parses,hit):
 # Each position has at most one point and is counted only once for each selected parse.
 z=[max((sum(i in hit for i in case),j)for j,case in enumerate(choices))for choices in parses]
 return sum(v for v,j in z),[j for v,j in z]
def keyscore(d,idxs,permutation,loc):
 true={i-1 for i,*_ in observe(d,permutation,loc)}
 return score(idxs,true)
def pubs(d,idxs,alpha,loc):
 result=[]
 for a in AA:
  if set(a)!=set(alpha):continue
  for key in V:
   per=[alphabet.index(K[key][a.index(v)])+1 for v in alpha]
   assert sorted(per)==list(range(1,23))
   result.append([AA.index(a),key,keyscore(d,idxs,per,loc)[0]])
 assert len(result)==8
 return result
def pools(cal,loc,ban):
 groups=defaultdict(list)
 for _,__,pair in real('all',cal):groups[tuple(map(len,pair))].append((1,pair in loc,pair in loc and pair not in ban))
 return groups
def bounds(q,parses):
 lo,hi=Counter(),Counter()
 for options in parses:
  possible=[Counter(tuple(map(len,q[i][2])) for i in use if q[i][2])for use in options]
  for x in set().union(*possible):
   vals=[t[x]for t in possible]
   lo[x]+=min(vals);hi[x]+=max(vals)
 return lo,hi
def totals(pool,cnt):
 # eligibility, full positives, strict positives
 triples=[t for x,n in cnt.items()for t in pool.get(x,[])[:n]]
 return [sum(t[j]for t in triples) for j in range(3)]
def verify_ranges(q,parses,pool,low,high):
 nseg=math.prod(len(x)for x in parses)
 idx=0
 for selection in itertools.product(*parses)if nseg<=64 else [[x[0]for x in parses],[x[-1]for x in parses]]:
  cnt=Counter(tuple(map(len,q[i][2])) for case in selection for i in case if q[i][2])
  assert all(a<=m<=b for a,m,b in zip(low,totals(pool,cnt),high));idx+=1
 return idx
def toy():
 import random
 rng=random.Random(768111)
 for case in range(50):
  lengths=[(i,j)for i in range(1,6)for j in range(1,6)]
  table={a:[(1,rng.randrange(2),rng.randrange(2))for _ in range(rng.randrange(10))]for a in lengths}
  d={}
  for i in range(2):
   s=''.join(rng.choice(['a','ai','t','e','or','X'])+rng.choice(['.',','])for _ in range(4))+'i'
   d[i]=variants(s,rng.choice(AA),bool(case%2))
  q,pars=distinct(d);l,h=bounds(q,pars)
  verify_ranges(q,pars,table,totals(table,l),totals(table,h))
  votes={i for i in range(len(q))if rng.randrange(2)}
  mx=max(sum(k in votes for v in use for k in v)for use in itertools.product(*pars))
  assert mx==score(pars,votes)[0] and mx<=len(votes)
def main():
 assert sha(Path('THIRD').read_bytes())=='714ad93210b76099f20f25c460ffcd5c91bba0eb4f9e951215e3ca5715b41348'
 toy();ref,loc=getref();ban,_,_=bibrefs();idx=groupidx(loc)
 control={k:pools(calendar(k)[0],loc,ban)for k in ed53}
 truth=json.loads(Path('exact.json').read_text())['scores']
 cache={};out={}
 with tempfile.TemporaryDirectory()as td:
  binaries=prep(td)
  for ed,t,rev in itertools.product(editions,[0,4,8,12],[False,True]):
   alpha=AA[t];name=ed+'-'+alpha[7]+alpha[16]+('-R'if rev else '-F')
   src=inputs(ed,alpha,rev);q,pars=distinct(src);nseg=math.prod(len(x)for x in pars)
   assert len(pars)==80
   if t==0:
    for si,split in [(0,False),(-1,True)]:
     old=truth[ed+('-S'if split else '-J')+('-R'if rev else '-F')]
     revived=[q[u][2]for perrow in pars for u in perrow[si]]
     orig=[pair for _,__,pair in physq(physical(ed,split,rev)[0])]
     assert revived==orig
   d,_=trial(q,idx,binaries,loc,cache);d.pop('unknown_as_free_hits')
   lower,best_parse=keyscore(q,pars,d['witness'],loc)
   assert lower<=d['best']
   if t==0:
    lower_old=max(truth[ed+w+('-R'if rev else '-F')]['best']for w in ('-S','-J'))
    assert lower_old<=d['best']
   mins,maxs=bounds(q,pars)
   stat={};published=pubs(q,pars,alpha,loc)
   for tag,vals in control.items():
    low,high=totals(vals,mins),totals(vals,maxs)
    checks=verify_ranges(q,pars,vals,low,high)
    stat[tag]=dict(low=low,high=high,checked=checks)
   known=[sum(fn(sum(1 for i in case if q[i][2])for case in choices)for choices in pars)for fn in [min,max]]
   out[name]=dict(opt_over_union=d,alphabet_index=t,parses=nseg,known_range=known,realized=lower,parse_ordinal_zero=best_parse,published=published,matched_envelope=stat)
   print(name,nseg,known,d['best'],lower,max(x[-1]for x in published),[t['low']for t in stat.values()],flush=True)
 save('intervals.json',{'analysis':out,'digests':len(cache),'tiny_ranges':50,'labels':alphabet})
if __name__=='__main__':main()
