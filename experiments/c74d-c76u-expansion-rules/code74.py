
from functools import cache
@cache
def i74(v):
 assert v>0
 p=v**1024
 return (p-1).bit_length(),p.bit_length()-1

# Prefix sums (denominator, numerator) telescope over visits in any order.
class code74:
 def __init__(self):self.tab={}
 def start(self,n,d):
  a=self.tab.setdefault(d,[0])
  while len(a)<=n:
   N=len(a)-1
   a.append(a[-1]+(i74(2*N+d)[0]if d else i74(2*N+1)[1]))
  return a[n]
 def row(self,counts,d):
  return self.start(sum(counts),d)-sum(self.start(c,0)for c in counts)

def expand74(a,x,y):
 assert x not in y and len(x)==1 and y
 k=0;starts=set()
 for j,t in enumerate(a):
  if t==x:
   starts.add(j+k);k+=len(y)-1
 p=a.replace(x,y)
 i=0;bits=[]
 while True:
  i=p.find(y,i)
  if i==-1:break
  bits.append(int(i in starts))
  i+=len(y)if bits[-1]else 1
 assert sum(bits)==len(starts)
 # Decode left to right without access to starts.
 i=j=0;orig=[]
 while i<len(p):
  if p.startswith(y,i):
   j+=1
   if bits[j-1]:
    orig.append(x);i+=len(y);continue
  orig.append(p[i]);i+=1
 assert j==len(bits)and ''.join(orig)==a
 return p,bits

def hist74(words):
 counts=defaultdict(Counter)
 for a,mult in words.items():
  z='^^'+a+'$'
  assert not ({'^','$'}&set(a))
  for i in range(2,len(z)):
   v=z[i]
   for r in (0,1,2):
    counts[z[i-r:i]][v]+=mult
 return counts

def total74(K,counts,d):
 totals=[0]*3
 for context,row in counts.items():totals[len(context)]+=K.row(row.values(),d)
 return totals

def options74(words,cand,key):
 alphabet=set(''.join(words))
 xy=sorted({(x,y)for x,y,*_ in cand if x in key}|{(x,y)for x in key for y in alphabet if x!=y})
 return alphabet,xy

def expose74(corpus,split):
 pre={};obj={}
 for w,(t,_)in corpus.items():
  a=[x for c in remove_gold(t)for p in c for x in p if x]
  V,idx=split[w];assert set(a)==V
  cand=discover(V);key=pick71(cand)
  D,xy=options74(V,cand,key)
  pre[w]=[len(a),fp(a),len(D),len(key),len(xy),fp(xy)]
  obj[w]=Counter(a),len(D)+1,key,xy,idx
 return pre,obj

def select74(key,rows,base):
 tables=[]
 for x in sorted(key):
  z=[row for row in rows if row[0]==x]
  minima=[min((row[4]+row[5+j],row[1])for row in z)for j in range(3)]
  tables.append([x,*[u[1]for u in minima],int(minima[2][0]<base[2])])
 return tables
def predict74(idx,key,tables):
 loc={x:[key[x],a,b,c,c if g else x]for x,a,b,c,g in tables}
 assert set(loc)==set(key)
 replies=[]
 for i,a in idx:
  q=[x for x in a if x in key]
  replies.append([a.replace(q[0],v)for v in loc[q[0]]]if len(q)==1 else [a]*5)
 return replies

def learn74(words,d,key,xy,idx):
 K=code74()
 base=total74(K,hist74(words),d)
 rows=[]
 for x,y in xy:
  z=o=0;out=Counter()
  for a,mult in words.items():
   p,bits=expand74(a,x,y)
   u=sum(bits)
   o+=u*mult;z+=(len(bits)-u)*mult;out[p]+=mult
  assert sum(out.values())==sum(words.values())
  textcost=total74(K,hist74(out),d)
  rows.append([x,y,z,o,K.row((z,o),2),*textcost])
 tables=select74(key,rows,base)
 pred=predict74(idx,key,tables)
 return [base,len(rows),fp(rows),fp(tables),sum(row[-1]for row in tables),fp(pred)],pred

def fit74(obj):
 train={};outs={}
 for w,k in obj.items():train[w],outs[w]=learn74(*k)
 return train,outs

def test74(corpus,split,preds,old):
 def go74(row,base):
  _,N,X,C,W,H,J,g,p,z,t,a,b,un,mul,c,w,h=row
  return C>=30 and C>=W and 20*C>=X and J>base and g>0 and p+t>=12 and a*200<=b and c>=10 and c>=w
 out={}
 for w,(t,y)in corpus.items():
  V,idx=split[w]
  truth=[(i,x[0],x[1])for i,c in enumerate(y)for para in c for x in para if x and x[0]not in V]
  assert [(i,a)for i,a,e in truth]==idx
  m=[stats71([(i,a,e,p[j])for (i,a,e),p in zip(truth,preds[w],strict=True)])for j in range(5)]
  assert m[0]==old[w][0][0]
  g=[go74(o,m[0][6])for o in m[1:]]
  out[w]=[m,g,g[2]and m[3][6]>max(m[1][6],m[2][6])]
 return out

def toys74():
 for k in range(26):
  two=2**k;assert i74(two)==(1024*k,)*2
  for a in (two-1,two+1):
   if a<=0:continue
   up,lo=i74(a);p=a**1024
   assert (1<<lo)<=p<1<<(lo+1)and ((1<<up)>=p and(up==0 or (1<<(up-1))<p))
 for a,x,y,v in [('', 'x','aa',[]), ('ax','x','aa',[0,1]),('xx','x','aa',[1,1]),('aaaa','x','aa',[0,0,0]),('xaa','x','aa',[1,0]),('xxx','x','y',[1,1,1]),('aaxxxa','x','aa',[0,0,1,1,1])]:
  assert expand74(a,x,y)[1]==v
 t=select74({'x':None},[['x','b',0,0,9,7,6,5],['x','a',0,0,10,6,5,4]],[20,20,14])
 assert t==[['x','a','a','a',0]]
 assert predict74([(0,'x'),(1,'xx')],{'x':'e'},t)==[['e','a','a','a','x'],['xx']*5]
 def direct(lines,d):
  seen=Counter();total=Counter();cost=0
  for bs in lines:
   for a,b in bs:
    cost+=i74(2*total[a]+d)[0]-i74(2*seen[a,b]+1)[1]
    seen[a,b]+=1;total[a]+=1
  return cost
 rng=random.Random(74123);n=0
 for _ in range(47):
  words=[''.join(rng.choices('abxy',k=rng.randrange(1,10)))for _ in range(19)]
  y=''.join(rng.choices('aby',k=rng.randrange(1,5)))
  trials=[expand74(a,'x',y)for a in words]
  K=code74()
  z,o=[sum(b.count(i)for _,b in trials)for i in [0,1]]
  assert K.row((z,o),2)==direct([[(0,b)for b in bits]for _,bits in trials],2)
  for v in (words,[p for p,b in trials]):
   costs=total74(K,hist74(Counter(v)),5)
   for r in (0,1,2):
    seq=[('^'*r+word+'$')for word in v]
    lines=[[(s[i-r:i],s[i])for i in range(r,len(s))]for s in seq]
    assert direct(lines,5)==costs[r]
    n+=1
 V={'xxab','aabb','yxba'}
 cand=[['x','ab',0],['x','ab',0],['x','a',0],['a','bb',0]]
 assert options74(V,cand,{'x':None})[1]==[('x','a'),('x','ab'),('x','b'),('x','y')]
 return [26,7,47,n]

def main74d():
 spec=toys74()
 base,corpus=extract71()
 assert fp(base)=='03be3744b7f678e81cd135c622cb30fb74c537e83807f80725ea171fe034c6b5'
 pre,split=index71(corpus)
 assert fp([toys71b(),pre])=='28963dea564d327c4ed19620c1d0c38c5df2620cad4a96f4d93d747978e3c339'
 old,_=train71(split)
 assert fp(old)=='35997ee5ccb6c1aa273c2c1007b11149424469002776679a01e89d097be16f4c'
 status,obj=expose74(corpus,split)
 print(dump([spec,status]),end='',flush=True)
 assert fp([spec,status])=='7a0e0852e952fbacb4a3c1b1bc7e559a2d265ef4ae1c1a78cd0df1448775c37e'
 fit,_=fit74(obj)
 print(dump(fit),end='',flush=True)
 assert fp(fit)=='2cb3ab08ec97bd38e0612ed438a851e31ca8e3484086fccaac2a47ebcec00428'
 pre2,split=index71(corpus)
 assert pre==pre2
 old2,prev=train71(split)
 assert old2==old
 status2,obj=expose74(corpus,split)
 assert status==status2
 fit2,pred=fit74(obj)
 assert fit2==fit
 orig=test71out(corpus,split,old,prev)
 assert fp(orig)=='c3617027c964d93fffe0d45c198742a46df7da7f63dc56ca916602fca3d0bff1'
 print(dump(test74(corpus,split,pred,orig)),end='',flush=True)
main74d()
