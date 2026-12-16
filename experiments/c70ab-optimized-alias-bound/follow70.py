
def restrict(z,u,v,f):
 n=len(u);d=len(u[0]);a=[r[:]for r in u];edges=[]
 for (i,j),matrix in zip(itertools.combinations(range(n),2),v):
  if i in f and j in f:z+=matrix[f[i]][f[j]]
  elif i in f:
   for t in range(d):a[j][t]+=matrix[f[i]][t]
  elif j in f:
   for r in range(d):a[i][r]+=matrix[r][f[j]]
  else:edges.append(matrix)
 z+=sum(a[i][r]for i,r in f.items())
 return z,[r for i,r in enumerate(a)if i not in f],edges

def value(a,u,v,t):
 return a+sum(r[x]for r,x in zip(u,t))+sum(z[t[i]][t[j]]for (i,j),z in zip(itertools.combinations(range(len(t)),2),v))

def packets(H,Q,c,base,small=False):
 w=weights(H);k=len(w);d=len(Q)-1
 ix=sorted(range(k),key=lambda j:(-w[j],j))[:2]
 seen=[];n=0
 def rec(prefix):
  nonlocal n
  P=dict(zip(ix,prefix));_,z,u,v=factors(H,Q,w,P)
  a,b,e=restrict(z,u,v,P)
  hist=diffusion(a,b,e,small)
  if small:
   for s in product(range(d),repeat=len(b)):
    it=iter(s);t=[P[j] if j in P else next(it)for j in range(k)]
    proof=value(a,b,e,s)
    assert value(z,u,v,t)==proof and max(hist)<=proof<=upper(H,Q,t)
  if max(hist)<=c:
   tmp=diffusion(a,b,e,steps=128)
   assert tmp[:9]==hist;hist=tmp
  best=max(hist)
  row=[prefix,a,fp(b),fp(e),fp(hist),max(hist[:9]),best,hist.index(best),best]
  seen.append(row)
  if len(P)==1 and best<=c:
   row[-1]=max(best,min(rec(prefix+[r])for r in range(d)))
  else:n+=d**len(b)
  return row[-1]
 root=max(base,min(rec([r])for r in range(d)))
 assert n==d**k
 return [root,root>c,n,seen]

def testB():
 rng=random.Random(70144)
 assignments=nodes=conditions=0
 for d,k in [(2,3),(2,5),(3,4),(4,3)]:
  for e in (0,1,2,3):
   X=[[rng.randrange(9)for _ in range(d+1)]for _ in range(d+1)]
   Q=transitions(X)
   rows=[tuple(rng.randrange(k-(e%2))for _ in range(rng.randint(1,6)))for _ in range(4)]
   rows.append((1,1,1,0));rows.extend([(j,)for j in range(k-(e%2))])
   H=counts(rows,range(k));w=weights(H)
   cold=factors(H,Q,w)[1:]
   base=max(diffusion(*cold,test=True))
   # Force both a complete second partition and an early certificate.
   r=packets(H,Q,0 if e%2 else 2**46,base,small=True)
   assert r[2]==d**k and len(r[3])==(d if e%2 else d+d*d)
   nodes+=len(r[3])
   for t in product(range(d),repeat=k):
    assert r[0]<=upper(H,Q,t)
    assignments+=1
   for i in range(k):
    f={i:rng.randrange(d)}
    old=restrict(*cold,f)
    fixed=restrict(*factors(H,Q,w,f)[1:],f)
    for t in product(range(d),repeat=k-1):
     x=list(t);x.insert(i,f[i])
     assert value(*cold,x)==value(*old,t)<=value(*fixed,t)<=upper(H,Q,x)
     conditions+=1
 return [assignments,nodes,conditions]

def replayB(answers,Q,rows):
 K,n,T,sets,Hs=rows['ITP+']
 H=Hs[2];w=weights(H)
 D=transitions(counts(T,range(len(K)+1)))
 c=measured(H,D,list(range(len(K))))
 A,z,u,v=factors(H,Q,w)
 b=diffusion(z,u,v,steps=128)
 old=[sum(map(sum,H)),c,A,z,fp(u),fp(v),fp(b),max(b[:9]),max(b),b.index(max(b)),max(b)>c,None]
 assert old==answers and c==3300541381 and max(b)==3294776362 and len(w)==32
 return H,c,max(b),[fp(old),fp(w),fp(b)]


def main():
 checks=test70()
 p,info,Q,rows=setup()
 assert fp(info)=='71a3dd093c815bb2b2226998e213291867a220555d7392cc44adcd53b432315d'
 pre=[fp(p),fp(info),{tag:[fp(weights(H))for H in task[-1][1:]]for tag,task in rows.items()}]
 print(stable(pre),end='',flush=True)
 print(stable(checks),end='',flush=True)
 report,logs=scan70(Q,rows)
 assert fp(report)=='b775068cfc8aeedc9a8c522a3d8a769594422410f6be2468c90059bf7048ec0c'
 print(stable(report),end='',flush=True)
 H,c,base,prior=replayB(report['IITP+'][1],Q['I'],rows)
 ready=[fp(pre),prior,testB()]
 print(stable(ready),end='',flush=True)
 print(stable(packets(H,Q['I'],c,base)),end='',flush=True)
main()
