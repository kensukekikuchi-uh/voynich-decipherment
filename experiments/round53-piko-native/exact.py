"""Exact native envelope and arithmetic certificates over the complete permutation family.
Original implementation by this team, no third-party code executed."""
from baseline import *
from external import sig
os.chdir(scratch)
def groupidx(loc):
 a,b=defaultdict(set),defaultdict(set)
 for w in loc:
  x=''.join(w)
  a[len(w[0]),tuple(x.index(c)for c in x)].add(x)
  b[sig(w)].add(w)
 return a,b
def make(q,index,ok=None):
 aa,bb=index
 entries=[str(len(q))+' 22'];stats=Counter()
 eligible=[]
 for j,(pos,k,pair)in enumerate(q):
  if pair is None or ok is not None and j not in ok:
   entries.append('%d 0 0 0'%j)
   continue
  stats['known']+=1
  a,b=pair;x=a+b;us=sorted(set(x))
  opts=sorted({tuple(alphabet.index(y[x.index(c)])+1 for c in us)for y in aa.get((len(a),tuple(x.index(c)for c in x)),())})
  # Alternative derivation, with explicit word break and bidirectional validation.
  other=[]
  for v in bb.get(sig(pair),()):
   assert len(v[0])==len(a)and len(v[1])==len(b)
   table={};inverse={}
   for source,target in zip(x,''.join(v),strict=True):
    assert table.setdefault(source,target)==target and inverse.setdefault(target,source)==source
   other.append(tuple(alphabet.index(table[c])+1 for c in us))
  assert opts==sorted(other)
  if opts:eligible.append(j)
  stats['rows']+=len(opts)
  entries.append(' '.join(map(str,[j,1,len(us),len(opts)]+us)))
  for w in opts:entries.append(' '.join(map(str,w)))
 stats['local']=len(eligible)
 return ('\n'.join(entries)+'\n').encode(),dict(stats),eligible
def observe(q,mapping,loc):
 hits=[]
 for j,(k,p,v)in enumerate(q):
  if v is None:continue
  w=tuple(''.join(alphabet[mapping[x-1]-1]for x in t) for t in v)
  if w in loc:hits.append((j+1,k,p,*loc[w]))
 return hits
def prep(td):
 sv,pf=Path(td)/'sv',Path(td)/'pf'
 for src,out in [('solve.cpp',sv),('proof.cpp',pf)]:subprocess.run(['g++','-std=c++17','-O3',str(p52/src),'-o',str(out)],check=True)
 checktoy(sv,pf)
 return sv,pf
def trial(q,idx,binaries,loc,cache):
 txt,proof,eligible=make(q,idx)
 digest=sha(txt)
 if digest not in cache:cache[digest]=calculate(txt,*binaries,22)
 result=cache[digest]
 hits=observe(q,result['witness'],loc)
 assert len(hits)==result['best'] and result['sum']==math.factorial(22)
 return {'n':len(q),**proof,'input_SHA256':digest,**result,'witness_matches':hits,'unknown_as_free_hits':result['best']+len(q)-proof['known']},eligible
def main():
 pinned=json.loads(Path('calendar.json').read_text())
 assert sha(Path('LOCK').read_bytes())=='23dd86fc1d6661d3b3b06cfa775c4a84e19fecb66727cadb4d07a1a468015db6'
 for ed,file in editions.items():
  assert sha((R/file).read_bytes())==dict(ZL='bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc',IT='7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5',RF='eb857a1f353b18983fbc25b954e1bbce227a26d99cefabfda9206ff9b57644d2')[ed]
 ref,loc=getref();idx=groupidx(loc)
 controls={k:calendar(k)[0]for k in ed53}
 cache={};out={}
 with tempfile.TemporaryDirectory()as td:
  binaries=prep(td)
  for ed,split,rev in itertools.product(editions,[True,False],[False,True]):
   name=ed+('-S'if split else '-J')+('-R'if rev else '-F')
   rows,tags=physical(ed,split,rev);q=physq(rows)
   rec=pinned['analysis'][name]
   assert sha(dump(rows).encode())==rec['lines_digest']
   d,eligible=trial(q,idx,binaries,loc,cache)
   assert d['n']==rec['n']and d['known']==d['n']-rec['missing']
   d['subset']={}
   for k,cal in controls.items():
    stats,ix=matchlen(q,cal,loc)
    assert stats==rec['calendars'][k]['length']
    omit=set(eligible)-set(ix)
    d['subset'][k]={'matching_slots':len(ix),'unscored_local':len(omit),'witness_subset_score':sum(j-1 in ix for j,*_ in d['witness_matches']),'bound_over_subset':d['best']}
   print(name,d['n'],d['known'],d['local'],d['best'],d['n_optimal'],d['unknown_as_free_hits'],[(x['unscored_local'],x['witness_subset_score'])for x in d['subset'].values()],flush=True)
   out[name]=d
 save('exact.json',{'scores':out,'inputs':len(cache),'alphabet':alphabet,'tiny_trials':42})
if __name__=='__main__':main()
