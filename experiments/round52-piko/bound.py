from parentheses import *
import statistics as stats
import collections
def paircodes(reference):
 unique={p for t,i,p in windows(reference,2)}
 idx=defaultdict(list)
 for p in unique:idx[sig(p)].append(''.join(p))
 return unique,idx
alphabet=sorted(K['R49'])
def mask_for(pair,index):
 u=''.join(pair);options=index.get(sig(pair),[])
 if not options:return None
 return {x:{w[u.index(x)] for w in options}for x in set(u)}
def bound(seq,index):
 n=len(seq);active=0
 a=[[0]*22 for _ in range(22)]
 ids={x:j for j,x in enumerate(alphabet)}
 for bit,pair in enumerate(seq):
  options=mask_for(pair,index)
  if options is None:continue
  active|=1<<bit
  for x,ys in options.items():
   i=ids[x]
   for j,y in enumerate(alphabet):
    if y not in ys:a[i][j]|=1<<bit
 surviving=[[active^v for v in row] for row in a]
 single=[[(b.bit_count())for b in w]for w in surviving]
 scores=sorted((max(row),alphabet[j])for j,row in enumerate(single))
 allpairs=[]
 for i,j in itertools.combinations(range(22),2):
  best,m,nx=max(((a&b).bit_count(),k,l)for k,a in enumerate(surviving[i])for l,b in enumerate(surviving[j])if k!=l)
  allpairs.append((best,alphabet[i],alphabet[j],alphabet[m],alphabet[nx]))
 best,x,y,m,z=min(allpairs)
 by=sorted(((a&b).bit_count(),alphabet[k],alphabet[l])for k,a in enumerate(surviving[ids[x]])for l,b in enumerate(surviving[ids[y]])if k!=l)
 assert len(by)==462 and by[-1][0]==best<=scores[0][0]<=active.bit_count()<=n
 return {'windows':n,'local':active.bit_count(),'all_singles':scores,'best_single':scores[0],'best_two':[best,x,y,m,z],'winning_pair_bound_distribution':dict(Counter(v[0]for v in by))}
def positive(recs,lengths,index,ref):
 intervals=list(recs.values());M=len(intervals); assert M
 bylen={}
 for L in set(lengths):
  cnt=[]
  for row in intervals:
   data=row[:L]
   cnt.append(sum(data[j:j+2]in ref for j in range(L-1))if len(data)==L else -1)
  bylen[L]=cnt
 results=[];first=[]
 for k in range(M):
  cursor=k;current=0
  for lens in lengths:
   while cursor-k<M and bylen[lens][cursor%M]<0:cursor+=1
   assert cursor-k<M
   current+=bylen[lens][cursor%M]
   if k==0:first.append(intervals[cursor%M][:lens])
   cursor+=1
  results.append(current)
 bnd=bound([g for r,i,g in windows(dict(enumerate(first)),2)],index)
 assert results[0]<=bnd['best_two'][0]
 return {'min':min(results),'median':stats.median(results),'max':max(results),'n':len(results),'first':results[0],'frequencies':dict(Counter(results)),'first_bound':bnd}
def same_lengths(seq,pos,index,ref):
 buckets=defaultdict(collections.deque)
 for name,i,p in windows(pos,2):buckets[tuple(map(len,p))].append(p)
 avail=[p for p in seq if tuple(map(len,p)) in buckets]
 matched=[];real=[]
 for p in seq:
  q=buckets[tuple(map(len,p))]
  if q:matched.append(p);real.append(q.popleft())
 assert len(matched)==len(real)
 a=sum(t in ref for t in real);bb=bound(real,index)
 assert a<=bb['best_two'][0]
 return {'had_stratum':len(avail),'obtained':len(real),'positive_two':a,'positive_bound':bb,'examined_bound':bound(matched,index)}
def main():
 raw,clean,loc,ops=hist();result={}
 for mode,corpus in [('all',raw),('clean',clean)]:
  ref={k:a for k,a in corpus.items()if not k.startswith('Deut')};pos={k:a for k,a in corpus.items()if k.startswith('Deut')}
  uniq,idx=paircodes(ref)
  lengths=[len(y)for f in 'rv'for y in source(f,'R49','raw').values()]
  assert len(lengths)==72 and sum(i-1 for i in lengths)==566
  P=positive(pos,lengths,idx,uniq);print(mode,'positive',P['min'],P['median'],P['max'],P['first'],flush=True)
  out={'positive':P,'alphabet_order':alphabet,'labels_by_id':K['R49'],'n_unique':len(uniq)}
  for d in ('raw','rev'):
   queries={f:[p for k,i,p in windows(source(f,'R49',d),2)]for f in 'rv'}
   seq=queries['r']+queries['v']
   a=bound(seq,idx);b={f:bound(q,idx)for f,q in queries.items()};m=same_lengths(seq,pos,idx,uniq)
   for v in V:
    n=sum(p in uniq for f in 'rv'for _,i,p in windows(source(f,v,d),2))
    assert n<=a['best_two'][0]
   out[d]={'joint':a,'each':b,'same_lengths':m}
   print(mode,d,'local',a['local'],'upper',a['best_single'],a['best_two'],'separate',sum(s['best_two'][0]for s in b.values()), 'sameLEN',m['obtained'],m['positive_two'],m['examined_bound']['best_two'][0],flush=True)
  result[mode]=out
 save('bound.json',result)
if __name__=='__main__':main()
