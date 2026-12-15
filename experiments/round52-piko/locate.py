from alignment_input import *
from functools import lru_cache
import itertools
@lru_cache(maxsize=80000)
def distance(a,b):
 if not a:return len(b)
 d=len(a);pos=(1<<d)-1;neg=0;high=1<<(d-1);eq=defaultdict(int)
 for i,x in enumerate(a):eq[x]|=1<<i
 for y in b:
  z=eq[y]|neg
  h=(((eq[y]&pos)+pos)^pos)|eq[y]
  hp=neg|~(h|pos);hn=pos&h
  d+=bool(hp&high)-bool(hn&high)
  hp=(hp<<1)|1;hn<<=1
  pos=hn|~(z|hp);neg=hp&z
 return d
def ref(a,b):
 v=list(range(len(a)+1))
 for y in b:
  w=[v[0]+1]
  for i,x in enumerate(a):w.append(min(v[i]+(x!=y),v[i+1]+1,w[-1]+1))
  v=w
 return v[-1]
def two(A,B):
 # state: consumed B; consumed A -> {cost: (multiplicity, lexically earliest representative)}.
 dp={0:{0:(1,())}}
 for j,(n,b) in enumerate(B,1):
  q=defaultdict(dict)
  def add(m,c,count,path):
   if len(A)-m>len(B)-j:return
   z=q[m].get(c)
   q[m][c]=(count,path)if z is None else (z[0]+count,min(path,z[1]))
  for i,vals in dp.items():
   for c,(cnt,r) in vals.items():
    add(i,c,cnt,r+(n,))
    if i<len(A):add(i+1,c+distance(A[i],b),cnt,r)
  dp={i:{c:v[c]for c in sorted(v)[:2]}for i,v in q.items()}
 out=dp[len(A)]
 return [{'cost':c,'count':out[c][0],'exemplar_omitted':out[c][1]}for c in sorted(out)]
def checks():
 sample=[''.join(s) for l in range(5)for s in itertools.product('a ?',repeat=l)]
 for a in sample:
  for b in sample:assert distance(a,b)==ref(a,b)
 for m in range(1,6):
  B=list(enumerate(['xy','','yx','x','y','zz','z x'],1))
  A=['x','yy','x','z','xy'][:m]
  out=Counter();r={}
  for chosen in itertools.combinations(range(len(B)),m):
   v=sum(distance(A[t],B[j][1])for t,j in enumerate(chosen))
   out[v]+=1;r.setdefault(v,[]).append(tuple(n for j,(n,s)in enumerate(B)if j not in chosen))
  assert two(A,B)==[{'cost':c,'count':out[c],'exemplar_omitted':min(r[c])}for c in sorted(out)[:2]]
def run(f,ed,split,rev,p0,space,ix):
 alphabet=list(alphabets())[ix];A=apost(side[f][0],rev,alphabet)
 B=native(f,ed,split,p0)
 if not space:
  A=[a.replace(' ','')for a in A]
  B=[(n,b.replace(' ',''))for n,b in B]
 best=two(A,B);gaps=best[0]['exemplar_omitted']
 rowcosts=[(n,distance(a,b)) for a,(n,b)in zip(A,[(n,t)for n,t in B if n not in gaps])]
 assert len(rowcosts)==len(A)and sum(z[1]for z in rowcosts)==best[0]['cost']
 return {'ranked':best,'nB':len(B),'nA':len(A),'rowcosts':rowcosts,'exact':sum(c==0 for n,c in rowcosts),'totA':sum(map(len,A)),'totB_aligned':sum(len(b)for n,b in B if n not in gaps)}
def main():
 checks()
 out={}
 for f in 'rv':
  z={}
  for ed,split in itertools.product(editions,(True,False)):
   a=run(f,ed,split,True,False,True,0)
   b=run(f,ed,split,False,False,True,0)
   c=run(f,ed,split,True,True,True,0)
   sens=[(i,space,run(f,ed,split,True,False,space,i)['ranked'][0])for i in range(16)for space in [True,False]]
   hist=Counter((x['count'],x['exemplar_omitted'])for i,sp,x in sens)
   name=ed+('split'if split else 'join')
   z[name]={'reverse':a,'raw':b,'P0':c,'sensitivity_16x2':sens}
   print(f,name,[(r['cost'],r['count'],r['exemplar_omitted'])for r in a['ranked']],a['exact'],b['ranked'][0]['cost'],hist,flush=True)
  out[f]=z
 save('locations.json',out)
if __name__=='__main__': main()
