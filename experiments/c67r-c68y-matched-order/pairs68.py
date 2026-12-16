def ciphers68():
 c=Path(sys.argv[4]).read_bytes()
 assert len(c)==242736 and h5(c)=='10a1d03ae1c85bf06ef1aa7c7ace604bb45e0011263b80b9a4b2333ec0c9f537'
 tb={}
 for x in c.decode("utf-8-sig").splitlines():
  k=x.strip()
  m=re.fullmatch(r'##\s*PAGE\s+(\d+)',k)
  if m:
   pg=int(m[1]);tb[pg]=[];continue
  if not k or k.startswith('#'):continue
  tb[pg].append(x)
 assert list(tb)==list(range(1,106)) and sum(map(len,tb.values()))==1769
 return tuple([(p,w) for p,lines in tb.items() if (p-1)%3==r for row in lines for w in segment(row)]for r in (1,2))


def control68(r,atoms,alias):
 T=[];Y=[]
 for offset in range(0,len(atoms),8):
  u=[]
  for j,x in enumerate(atoms[offset:offset+8]+[None],offset):
   if x:u.append(x)
   elif u:
    (Y if offset//256%2 else T).append(((j-len(u))//256,generated(r,j-len(u),u,alias)))
    u=[]
 return T,Y

def group_ids():
 D=texts56(Path(sys.argv[2]).read_bytes(),Path(sys.argv[3]).read_bytes())
 for r,(_,_,z) in D.items():
  for c in 'AB':yield r+c,control68(r,z,c=='B')[1]
 yield 'C',ciphers68()[1]
 for e,d in product(FNS,'RGP'):
  Y=[r for r in source_ms(e,d) if r[0]%2==0]
  for a,b in product('NO','+-'):
   def tr(seq):
    z=tuple(x for x in seq if a=='N' or x!='@0')
    return z if b=='+' else z[::-1]
   yield e+d+a+b,[(g,tr(seq))for g,seq in Y]

def ns(u,l):return Counter(u[i:i+l]for i in range(len(u)-l+1))
def twin(u,l):
 c=ns(u,l)
 opts=[q for q,n in c.items() if n>=3 and (l==1 or q[0]!=q[1])]
 if not opts:return None
 q=min(opts,key=lambda v:(-c[v],v))
 blocks=u.split(q)
 assert len(blocks)==c[q]+1
 return q,q.join([blocks[0],*reversed(blocks[1:-1]),blocks[-1]])
def m4(u,v,k):
 f=lambda a:ns(bytes([k+1])*3+a+bytes([k]),4)
 delta=f(u)-f(v)
 return sum(delta.values())
def check68(u,v,l,k):
 assert v[:l]==u[:l] and v[-l:]==u[-l:]
 for j in range(1,l+2):
  assert ns(u,j)==ns(v,j)
 # With BOS and dollar padding, Q_l's entire event ledger is unchanged.
  f=lambda a:ns(bytes([k+1])*(j-1)+a+bytes([k]),j)
  assert f(u)==f(v)
def paired(rows,l,k,T):
 base=0;ans=[]
 for i,(g,u)in enumerate(rows):
  if len(u)<16 or max(u)>=k:continue
  base+=1
  res=twin(u,l)
  if res is None:continue
  q,v=res
  assert twin(v,l)==(q,u)
  check68(u,v,l,k)
  if u==v or u in T or v in T:continue
  ans.append((i,g,m4(u,v,k),u,v))
 sig=fp([[i,g,m,list(u),list(v)]for i,g,m,u,v in ans])
 return ans,[base,len(ans),sum(x[2]for x in ans),sig]

def pre68(tasks,p):
 data={};stamp={}
 for tag,y in group_ids():
  K,n,X,T,sets=tasks[tag];k=len(K);id=dict(zip(K,range(k)))
  assert fp([v for _,v in y])==p['target'][tag][6]
  rows=[(g,bytes(id.get(x,k)for x in w))for g,w in y]
  orig=set(T)
  assert [v for _,v in rows if len(v)>=16 and max(v)<k and v not in orig]==sets[1]
  for l in (1,2):data[tag+str(l)],stamp[tag+str(l)]=paired(rows,l,k,orig)
 assert len(data)==82
 return data,stamp
def row68(s,count,m):
 vals=list(s.values())
 a,b,c=(sum(int((v>0)-(v<0)==k)for v in vals)for k in (1,0,-1))
 d=sum(vals);h=d-max(vals,default=0)
 up=sum(math.comb(a+c,t)for t in range(a,a+c+1));den=1<<(a+c)
 return [a,b,c,d,h,up,den,count>=100 and m>=100 and a+c>=12 and h>0 and up*200<=den and 20*d>=65536*m]

def test68():
 n=0
 for l in (1,2):
  for size in range(3,11):
   for x in product(range(2),repeat=size):
    u=bytes(x);r=twin(u,l)
    loc=defaultdict(list)
    for i in range(size-l+1):
     p=u[i:i+l]
     if len(set(p))==l:loc[p].append(i)
    elig=[(len(a),p)for p,a in loc.items()if len(a)>=3]
    if not elig:assert r is None;continue
    m=max(a for a,p in elig);q=min(p for a,p in elig if a==m)
    a=loc[q]
    pieces=[u[i+l:j]for i,j in zip(a,a[1:])]
    v=u[:a[0]+l]+b''.join(w+q for w in pieces[::-1])+u[a[-1]+l:]
    assert r==(q,v) and twin(v,l)==(q,u)
    check68(u,v,l,2);n+=1
 assert twin(b'aaaaaaaa',2)is None
 for n1 in range(7):
  for n2 in range(7):
   t={i:(1 if i<n1 else -1) for i in range(n1+n2)}
   t[-1]=0
   a,b,c,d,h,up,den,_=row68(t,125,123)
   assert (a,b,c)==(n1,1,n2)
   assert h==min(d-x for x in t.values())
   z=list(product((0,1),repeat=a+c))
   assert sum(sum(x)>=a for x in z)==up and len(z)==den
 return [n,49]

def score68(tasks,refs,keys,data,c67):
 out={}
 poly={r:predict((bytes(alphabet.index(c)for c in w)for w in words),27)for r,words in refs.items()}
 for tag,(K,n,X,T,sets)in tasks.items():
  poly['D']=predict(T,len(K)+1)
  prep={}
  for r in 'MGD':
   trans=bytes(range(256)) if r=='D' else bytes(keys[r+tag])+bytes(256-len(K))
   fee0=[0]*len(n)if r=='D'else codeword(n,keys[r+tag])
   costs={w:poly[r](w.translate(trans))for w in set(sets[1])}
   prep[r]=trans,costs
   ledger=[tuple(z+sum(fee0[v]for v in w) for z in costs[w])for w in sets[1]]
   assert fp(ledger)==c67[r+tag][1][2]
  for l in '12':
   b=tag+l;items=data[b];ds=[];s=[defaultdict(int)for _ in range(5)]
   for i,g,m,u,v in items:
    dif=[]
    for r in 'MGD':
     trans,costs=prep[r]
     a,d=costs[u]
     aa,dd=poly[r](v.translate(trans))
     assert a==aa 
     dif.append(dd-d)
    assert m or not any(dif)
    ds.append(dif)
    for z,t in zip(s,dif+[dif[0]-dif[1],dif[1]-dif[0]]):z[g]+=t
   stats=[row68(z,len(items),sum(x[2]for x in items))for z in s]
   good=[r for j,r in enumerate('MG')if stats[j][-1]and stats[3+j][-1]]
   assert len(good)<=1
   out[b]=[fp(ds),stats,good[0] if good else None]
 return out
def gate68(score,stable):
 out={}
 for l in '12':
  cal=[score[t+l][2]==('G'if t=='C'else t[0])for t in ['MA','MB','GA','GB','C']]
  tests={}
  for b,(pairs,good,ok)in stable.items():
   orig=all(score[e+b[1:]+l][2]==b[0]for e in FNS)
   tests[b]=[orig,good[2],all(cal)and orig and good[2]]
  out[l]=[cal,tests]
 return out

checks=test68()
refs,tasks,p,keys,tbl,cost,gold=main()
assert fp(tbl)=='facc66f9ca7a94a9f7dc6d0efec5ef64331aa4d04c4578e851f120ec03597037'
assert fp(cost)=='08b87b6d75554c432ae27aed29caa99fe46123ad9efaf0c62223181b2253a8fc'
data,stamp=pre68(tasks,p)
print(stable(stamp),end='',flush=True)
print(stable(checks),end='',flush=True)
print(stable([fp(p),fp(stamp),fp(tbl)]),end='',flush=True)
tests=gates(refs,tasks,keys,cost,gold)[2]
sc=score68(tasks,refs,keys,data,cost)
assert len(sc)==82
print(stable(sc),end='',flush=True)
print(stable(gate68(sc,tests)),end='',flush=True)
