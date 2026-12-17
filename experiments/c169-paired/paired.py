"""C169: paired checks using the pinned neighboring C168 implementation."""
import hashlib, sys
from pathlib import Path
from importlib.util import spec_from_file_location,module_from_spec
root=Path(__file__).resolve().parent.parent/'c168-allographs'
file=root/'allographs.py'
if hashlib.sha256(file.read_bytes()).hexdigest()!='cc5c640657398a05aad46957946eba8dc0f1cf3d2a39b1e8fa595707cee1e99b':raise RuntimeError('C168 code SHA')
spec=spec_from_file_location('allographs',file);prior=module_from_spec(spec)
spec.loader.exec_module(prior)
np=prior.np
ser,digest,fp,binsha=prior.ser,prior.digest,prior.fp,prior.binsha
randomdraw,streams,panels=prior.randomdraw,prior.streams,prior.panels
preflight,solve,toys,check=prior.preflight,prior.solve,prior.toys,prior.check
counts,pairrank,spearman,nearest=prior.counts,prior.pairrank,prior.spearman,prior.nearest

def shuffle_labeled(draw,labels,lines=(18,)*189+(12,),width=11):
 # Location membership is fixed before the permutation.
 labels=list(map(int,labels))
 idx=list(range(len(labels)));off=0
 for n in lines:
  end=off+n*width
  for bit in (0,1):
   group=[i for i in range(off,end)if i%width not in (0,width-1) and labels[i]==bit]
   sub=group[:]
   for i in range(len(sub)-1,0,-1):
    j=draw(i+1);sub[i],sub[j]=sub[j],sub[i]
   for i,j in zip(group,sub):idx[i]=j
  off=end
 assert off==len(labels)and [labels[j]for j in idx]==labels
 return idx

def labeled(r,p,x):
 rows=[]
 for name,a in zip('AN',[x//150,x%2]):
  labs=a.tolist()
  m=np.array([shuffle_labeled(randomdraw(f'C169:K:{r}:{p}:{name}:{s}'),labs)for s in range(20)],dtype=np.int32)
  assert np.all(a[m]==a)
  rows.append(m)
 return rows

def ready():
 data=[]
 for r in range(3):
  X=streams(r)
  for p in (4,7):data.append([r,p]+list(map(binsha,labeled(r,p,X[p-3]))))
 return data

def mul(u,v):
 p=[x*y for x in u for y in v]
 return min(p),max(p)
def sq(u):
 a,b=u
 return (0 if a<=0<=b else min(a*a,b*b),max(a*a,b*b))
def avgint(u,v):
 return [a+b for a,b in zip(u,v)]
def norm(z,e,f,den=1):
 if e[0]*f[0]==0:return None
 out={nearest(x,w*den*den)for x in z for w in mul(e,f)}
 return out.pop()if len(out)==1 else None

def parts(A,B,blocks):
 assert len(A)==len(B)==len(blocks)
 za=zb=dot=(0,0)
 sums=[[[0,0],[0,0],0]for _ in range(2)]
 for u,v,c in zip(A,B,blocks):
  za=avgint(za,sq(u));zb=avgint(zb,sq(v))
  dot=avgint(dot,mul(u,v))
  z=sums[int(c)]
  z[0]=avgint(z[0],u);z[1]=avgint(z[1],v);z[2]+=1
 total=norm(dot,za,zb)
 assert total==spearman(A,B)
 den=sums[0][2]*sums[1][2]
 if not den:return [total,None,None]
 btw=(0,0)
 for sa,sb,k in sums:
  btw=avgint(btw,[x*(den//k)for x in mul(sa,sb)])
 rest=(dot[0]*den-btw[1],dot[1]*den-btw[0])
 return [total,norm(btw,za,zb,den),norm(rest,za,zb,den)]

def table(original,sums,idx,panel):
 n=len(original[0]);I,J=idx
 raw=np.column_stack([mm[k,I,J]for k in (0,1)for mm in [original,sums]])
 assert raw.shape==(44850,4)
 sha=fp(raw.tolist())
 out=[]
 for keep in [panel,np.ones(len(I),dtype=bool)]:
  i,j=I[keep],J[keep]
  sel=fp(np.column_stack([i,j]).tolist())
  same=(i//150==j//150)
  d=int(np.bincount(np.r_[i[same],j[same]],minlength=n).min())
  ngood=int((sums[:,i,j]>=20).all(axis=0).sum())
  a=[sha,sel,len(i),int(same.sum()),d,ngood]
  if 2*d<=150:
   value=[None]*3
  else:
   Q=np.zeros((n,n))
   Q[i,j]=Q[j,i]=1
   np.fill_diagonal(Q,Q.sum(1))
   ranks=[pairrank(original[k,i,j],sums[k,i,j],(i,j),Q,2*d-150)for k in range(2)]
   value=parts(*ranks,same)
  out.append(a+value)
 return out

def stable(rows,c):
 by={(r,p,t):a for r,p,t,cc,*a in rows if c==cc}
 vals=[]
 for r in range(3):
  anchor=by[r,7,0][-3:]
  scores=[by[r,p,t][-3]for p,t in [(7,3),(7,1),(7,2),(4,0),(4,3)]]
  if None in anchor+scores:return None
  vals.append(min(anchor[:2]+scores[:1])>=139000 and max(map(abs,anchor[2:]+scores[1:]))<53000)
 return int(all(vals))

def newscore(inputs,old):
 idx=np.triu_indices(300,1)
 split=np.arange(3414,dtype=np.int32)//180%2
 oldby={(r,p,t):v for r,p,t,*v in old[0]}
 rows=[]
 for r in range(3):
  X,Y=panels(r)
  for p in [4,7]:
   x=X[p-3]
   W=labeled(r,p,x)
   assert [r,p]+list(map(binsha,W))==inputs[len(rows)//8]
   o=counts(x,300,split)
   for t,y in enumerate(Y+W):
    z=sum(counts(x[a],300,split)for a in y)
    if t==0:panel=(z[:,idx[0],idx[1]]>=20).all(axis=0)
    for c,stats in enumerate(table(o,z,idx,panel)):
     if t in (0,1):assert stats[0]==oldby[r,p,t][0]
     if (t,c)==(0,0):assert [stats[j]for j in [0,2,4,6]]==oldby[r,p,t]
     rows.append([r,p,t,c]+stats)
 return [rows,stable(rows,0),stable(rows,1)]

def toys169():
 assert toys()==[450,282,36,30]
 a=np.arange(84)
 for k in [a%2,a*0,a//7%2]:
  y=shuffle_labeled(randomdraw('TOY169'),k,[4,8],7)
  assert sorted(y)==list(range(84))
  assert all((i<28)==(j<28)and k[i]==k[j] and (i==j or i%7 not in (0,6))for i,j in enumerate(y))
  assert not np.array_equal(y,a)
 u=[(-3,-3),(-1,-1),(1,1),(3,3)]
 assert parts(u,u,[0,0,1,1])==[1000000,800000,200000]
 assert parts(u,u[::-1],[1,1,0,0])==[-1000000,-800000,-200000]
 assert parts(u,[u[i]for i in [1,0,3,2]],[1,1,0,0])==[600000,800000,-200000]
 assert parts(u,u,[0]*4)==[1000000,None,None]
 v=[(-2,-2)]*2+[(2,2)]*2
 assert parts(v,v,[0,1,0,1])==[1000000,0,1000000]
 assert parts([(-1,1)]*4,u,[0,0,1,1])==[None]*3
 n=300
 index=np.triu_indices(n,1)
 T=np.full((2,n,n),20)
 keep=(T[:,index[0],index[1]]>=20).all(axis=0)
 T[:,0,2]=0
 keep[3]=False
 test=table(T*0,T,index,keep)
 assert all(q[2]==q[5]+1 for q in test)and test[0][2]==44849 and test[1][2]==44850
 return [3,6,2]

def checknew(raw,old):
 assert digest(raw)=='89bd39b0c4174e255b78aab24e84264a1dbe8c1d4de9006134f923fef50f18d2'
 pre,result=[json.loads(line)for line in raw.splitlines()]
 assert ser(pre)+ser(result)==raw
 assert [row[:2]for row in pre]==[[r,p]for r in range(3)for p in (4,7)]
 assert all(len(row)==4 and all(len(bytes.fromhex(s))==32 for s in row[2:])for row in pre)
 rows,f,g=result
 assert [v[:4]for v in rows]==[[r,p,t,c]for r in range(3)for p in (4,7)for t in range(4)for c in range(2)]
 assert [f,g]==[stable(rows,c)for c in range(2)]
 oldby={(r,p,t):a for r,p,t,*a in old[0]}
 for k,(r,p,t,c,h,sel,m,nsame,d,ngood,v,x,y)in enumerate(rows):
  assert len(bytes.fromhex(h))==len(bytes.fromhex(sel))==32
  assert 0<=ngood<=m<=44850 and 300*d<=2*nsame<=2*m and d<=149
  assert all(z is None or type(z)is int and abs(z)<=1000000 for z in (v,x,y))
  if None not in (v,x,y):assert abs(v-x-y)<=1
  if not c:assert rows[k+1][4]==h
  else:assert m==44850 and sel==rows[1][5] and d==149 and nsame==22350
  assert rows[k-2*t][5:9]==[sel,m,nsame,d]
  if t<=1:
   assert oldby[r,p,t][0]==h
   if c:assert oldby[r,p,t][1]==ngood
  if t==c==0:assert oldby[r,p,t]==[h,m,d,v] and ngood==m
 return pre,result

def main169():
 if not __debug__:raise SystemExit('Assertions required')
 if sys.argv[1:]==['--toys']:
  assert toys169()==[3,6,2]
  print('PASS: C168 toys and stratification, covariance, ties, inclusion')
  return
 if sys.argv[1:]not in (['--aggregates'],['--exact']):raise SystemExit('--toys | --aggregates | --exact')
 raw=Path(__file__).with_name('expected.jsonl').read_bytes()
 old=(root/'expected.jsonl').read_bytes()
 assert digest(old)=='5c1497f161f45cfee53e853c0705d658343a3efbac47b57cf83cfa57d454049c'
 u,v=check(old)
 y,z=checknew(raw,v)
 if sys.argv[1:]==['--exact']:
  assert preflight()==u and solve(u)==v
  assert ready()==y and newscore(y,v)==z
 print('PASS: same-pair and all-pair diagnostic flags',z[1:])
if __name__=='__main__':main169()
