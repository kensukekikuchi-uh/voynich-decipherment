
from fractions import Fraction
def index71(corpus):
 split={};pre={}
 for w,(t,y)in corpus.items():
  V={a for c in remove_gold(t)for p in c for a in p if a}
  idx=[(i,a)for i,c in enumerate(remove_gold(y))for p in c for a in p if a and a not in V]
  assert len(y)==116
  pre[w]=[len(V),fp(sorted(V)),len(idx),len({a for i,a in idx}),fp(idx)]
  split[w]=V,idx
 return pre,split

def discover(V):
 windows=defaultdict(set);occ=Counter();match=defaultdict(list)
 for word in V:
  pieces=set()
  for i in range(len(word)):
   for n in range(1,min(4,len(word)-i)+1):
    a,x,b=word[:i],word[i:i+n],word[i+n:]
    pieces.add(x)
    if len(a)+len(b)>=3:windows[a,b].add(x)
  occ.update(pieces)
 for (a,b),values in windows.items():
  for x in values:
   if len(x)>1:continue
   for y in values:
    if x not in y:match[x,y].append((a,b))
 cand=[]
 for (x,y),rows in sorted(match.items()):
  m=len(rows);h=occ[x];k=occ[y]
  l=len({a[-1:] for a,b in rows});r=len({b[:1] for a,b in rows})
  good=(m>=4 and l>=2 and r>=2 and k>=2*h and m*20>=h)
  cand.append([x,y,m,h,k,l,r,int(good)])
 return cand

def pick71(cand):
 options=defaultdict(list)
 for x,y,m,h,k,l,r,ok in cand:
  if ok:options[x].append((Fraction(m*m,k),y))
 key={}
 for x,arr in sorted(options.items()):
  scores=sorted(arr,reverse=True)
  if len(scores)<2 or scores[0][0]!=scores[1][0]:key[x]=scores[0][1]
 return key

def run71(key,idx):
 ys=list(key.values());rot=dict(zip(key,ys[1:]+ys[:1]))
 def versions(a):
  full=''.join(key.get(c,c)for c in a)
  if sum(c in key for c in a)==1:
   return [full,full,''.join(rot.get(c,c)for c in a)]
  return [a,full,a]
 return [versions(a)for i,a in idx]

def train71(split):
 fit={};pred={}
 for w,(V,idx)in split.items():
  cand=discover(V);key=pick71(cand);p=run71(key,idx)
  pred[w]=p
  fit[w]=[len(cand),fp(cand),sum(q[-1]for q in cand),len(key),fp(sorted(key.items())),fp(p)]
 return fit,pred

def stats71(col,n=116):
 N=len(col)
 s=[[int(a!=e),int(a!=p),int(p==e)]for i,a,e,p in col]
 changes={};chap=[0]*n
 for i,a,e,p in col:
  if a not in changes:changes[a]=(p,set())
  assert changes[a][0]==p
  changes[a][1].add(e)
  chap[i]+=(e==p)-(e==a)
 def triple(t):
  c=w=h=0
  for x,y,z in t:
   c+=y*z;w+=y*(1-z);h+=y*(1-x)
  return [c,w,h]
 c,w,h=triple(s);j=c-h;assert j==sum(chap)
 single=[[int(e!=a),int(a!=p),int(e==p)]for a,(p,es)in changes.items()if len(es)==1 for e in es]
 pos=sum(x>0 for x in chap);neg=sum(x<0 for x in chap)
 den=1<<(pos+neg)
 up=sum(math.comb(pos+neg,x)for x in range(pos,pos+neg+1))
 return [fp(s),N,sum(x[0]for x in s),c,w,h,j,j-max(chap),pos,n-pos-neg,neg,up,den,len(single),len(changes)-len(single),*triple(single)]

def gate71(row,n,ref):
 _,N,X,C,W,H,J,g,p,z,t,a,b,un,mul,c,w,h=row
 return n>=2 and C>=30 and C>=W and 20*C>=X and g>0 and p+t>=12 and a*200<=b and J>ref and c>=10 and c>=w

def test71out(corpus,split,fit,pred):
 scored={}
 for w,(t,y)in corpus.items():
  V,idx=split[w]
  actual=[(i,x[0],x[1])for i,c in enumerate(y)for para in c for x in para if x and x[0]not in V]
  assert [(i,a)for i,a,e in actual]==idx
  arr=[stats71([(i,a,e,p[j])for (i,a,e),p in zip(actual,pred[w],strict=True)])for j in range(3)]
  scored[w]=[arr,*[gate71(arr[j],fit[w][3],arr[2][6])for j in [0,1]]]
 return scored
import math,random

def brute71(V):
 rows=defaultdict(set)
 for v,u in itertools.product(V,repeat=2):
  z=len(u)-len(v)+1
  if len(v)<4 or not 1<=z<=4:continue
  for i,x in enumerate(v):
   y=u[i:i+z]
   if x not in y and u==v[:i]+y+v[i+1:]:rows[x,y].add((v[:i],v[i+1:]))
 ans=[]
 for (x,y),pairs in sorted(rows.items()):
  a,b=zip(*pairs)
  h,k=[sum(t in word for word in V)for t in (x,y)]
  m=len(pairs);L=len({v[-1:]for v in a});R=len({v[:1]for v in b})
  ans.append([x,y,m,h,k,L,R,int(min(L,R)>=2 and k>=h+h and m>=max(4,(h+19)//20))])
 return ans

def toys71b():
 rng=random.Random(710024)
 voc=[{'abxc','wizx','axbd','fxda','abmnoc','wizmno','amnobd','fmnoda','qmno','zmno','fmno','imno','mmno'}]
 for _ in range(80):
  voc.append({''.join(rng.choices('abxy',k=rng.randrange(1,9)))for _ in range(34)})
 for v in voc:assert discover(v)==brute71(v)
 assert pick71(discover(voc[0])).get('x')=='mno'
 a=['b','x',5,6,20,2,2,1];b=['b','y',10,6,80,2,2,1]
 assert pick71([a,b])=={}
 assert pick71([a])=={'b':'x'}
 table={'q':'y','y':'ab'}
 assert run71(table,[(0,x)for x in ('tq','xya','qzq','uqy','tt')])==[
  ['ty','ty','tab'],['xaba','xaba','xya'],['qzq','yzy','qzq'],['uqy','uyab','uqy'],['tt','tt','tt']]
 assert run71({},[(3,'abc')])==[['abc']*3]
 for _ in range(75):
  seq=[(rng.randrange(7),rng.choice('abcde'),rng.choice('abcde'),None)for _ in range(16)]
  lut={a:rng.choice('abcde')for a in 'abcde'}
  seq=[(i,a,e,lut[a])for i,a,e,p in seq]
  row=stats71(seq,n=8)
  def sums(seq):
   return [sum(a!=p and p==e for _,a,e,p in seq),sum(p!=a and p!=e for _,a,e,p in seq),sum(p!=a and a==e for _,a,e,p in seq)]
  def net(seq):return sum(int(p==e)-int(a==e)for _,a,e,p in seq)
  assert sums(seq)==row[3:6]and net(seq)==row[6]
  assert min(net([x for x in seq if x[0]!=h])for h in range(8))==row[7]
  allvals=[net([x for x in seq if x[0]==h])for h in range(8)]
  p,z,n=(sum(((u>0)-(u<0))==x for u in allvals)for x in [1,0,-1])
  assert [p,z,n]==row[8:11]
  assert sum(sum(d)>=p for d in itertools.product((0,1),repeat=p+n))==row[11]
  assert row[12]==2**(p+n)
  singleton={}
  for _,a,e,r in seq:
   if all(a!=b or e==f for _,b,f,v in seq):singleton[a]=(0,a,e,r)
  assert row[13:]==[len(singleton),len({x[1]for x in seq})-len(singleton),*sums(list(singleton.values()))]
 return [len(voc),sum(len(v) **2 for v in voc),75,5]

def main():
 spec=toys71b()
 base,corpus=extract71()
 print(dump(toys71()),end='')
 print(dump(base),end='')
 assert fp(base)=='03be3744b7f678e81cd135c622cb30fb74c537e83807f80725ea171fe034c6b5'
 pre,split=index71(corpus)
 print(dump([spec,pre]),end='',flush=True)
 assert fp([spec,pre])=='28963dea564d327c4ed19620c1d0c38c5df2620cad4a96f4d93d747978e3c339'
 fit,discard=train71(split)
 print(dump(fit),end='',flush=True)
 assert fp(fit)=='35997ee5ccb6c1aa273c2c1007b11149424469002776679a01e89d097be16f4c'
 del discard
 check,split=index71(corpus)
 assert check==pre
 replay,pred=train71(split)
 assert replay==fit
 print(dump(test71out(corpus,split,fit,pred)),end='',flush=True)
main()
