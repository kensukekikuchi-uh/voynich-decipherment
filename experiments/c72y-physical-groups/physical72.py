def labels72(edi,d):
 res=[]
 for line in (R/FNS[edi]).read_text().splitlines():
  m=re.match(r'^<(f\d+[rv]\d*)[.]([^.,]+),.P0>(.*)',line)
  if not m:continue
  f,n,y=m.groups()
  toks=[t for t in re.split(r'[.\s]+',re.sub(r'<[^>]*>','',re.sub(r'<[-~]>','.',y)))if t]
  b=int(H[f]['B'])
  res.extend([b,H[f]["Q"],f]for r in make_run(toks,d))
 return res

def coords72(data):
 book={};stamp={}
 for e,d in product(FNS,'RGP'):
  labels=[(q,b) for b,q,f in labels72(e,d)if b%2==0]
  assert all(len(q)==1 and q.isascii()and q.isupper() for q,b in labels)
  for a,b,l in product('NO','+-','12'):
   tag=e+d+a+b+l
   seq=data[tag]
   rows=[[i,labels[i][0],g,m]for i,g,m,_,_ in seq]
   assert all(labels[i]==(q,g)for i,q,g,m in rows)
   book[tag]=[(q,g)for i,q,g,m in rows]
   stamp[tag]=[len(seq),sum(x[3]for x in rows),len({q for q,b in book[tag]}),len(set(book[tag])),fp(rows)]
   assert stamp[tag][2:4]==[13,23]
 assert len(book)==72
 return book,stamp

def row72(seq,labels,mm):
 out={}
 for g,z in zip(labels,seq,strict=True):out[g]=out.get(g,0)+z
 return row68(out,len(seq),mm)
def rows72(ds,groups,mm):
 vals=[(m,g,d,m-g,g-m,m-d,g-d,d-m,d-g)for m,g,d in ds]
 return [row72(col,groups,mm)for col in zip(*vals)]
def toy72():
 n=0
 for size in range(1,7):
  for v in product([-1,0,3],repeat=size):
   paired=[(i//2,i%2) for i in range(size)]
   for gs in [paired,[j for j,k in paired]]:
    a=row72(v,gs,100)
    sums=[sum(y for i,y in zip(gs,v)if i==j) for j in set(gs)]
    signed=[x for x in sums if x]
    p=sum(x>0 for x in signed)
    weights=[sum(t)>=p for t in product((0,1),repeat=len(signed))]
    assert a==[p,len(sums)-len(signed),len(signed)-p,sum(v),min(sum(v)-x for x in sums),sum(weights),len(weights),False]
    n+=1
 assert rows72([[7,9,-5]],['A'],0)[-1][3]==-14
 row={i:2**14 for i in range(12)}
 assert row68(row,100,100)[-1] is False
 row[0]+=131072
 assert row68(row,100,100)[-1] is True
 row[0]-=1
 assert row68(row,100,100)[-1] is False
 assert not row68({i:2**20 for i in range(11)},100,100)[-1]
 return [n,5]
def score72(tasks,refs,keys,data,c67,old,book):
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
   assert [fp(ds),stats,good[0]if good else None]==old[b]
   groups=book[b]if b in book else [(g,g)for _,g,*_ in items]
   mm=sum(x[2]for x in items)
   row=[fp(ds)]
   for ids in ([q for q,g in groups],groups):
    agg=rows72(ds,ids,mm)
    assert [v[3]for v in agg[:5]]==[v[3]for v in stats]
    if b not in book:assert agg[:5]==stats
    row.append(agg)
   out[b]=row
 return out

def gate72(sc,stable):
 out={}
 for l,index in product('12',(1,2)):
  cur={}
  win={}
  for name,cols in sc.items():
   if name[-1]!=l:continue
   f=[v[-1] for v in cols[index]]
   short=[f[j]and f[3+j]for j in (0,1)]
   win[name[:-1]]=short+[short[j]and f[5+j] for j in(0,1)]+[f[2],f[2]and f[7]and f[8]]
  cal=all(win[t][int(t[0]=='G')] for t in ['MA','MB','GA','GB']) and win['C'][1]
  plus=cal and win['C'][3]
  for b,(pairs,good,ok)in stable.items():
   take=[all(win[e+b[1:]][int(b[0]=='G')+offset]for e in FNS)for offset in (0,2)]
   cur[b]=take+[good[2],cal and good[2] and take[0],plus and good[2] and take[1]]
  direct={b:[all(win[e+b][j]for e in FNS)for j in (4,5)]for b in sorted(set(b[1:]for b in stable))}
  out[l+str(index)]=[cal,plus,cur,direct]
 return out

def follow72():
 assert fp(sc)=='9c4dd1e1be232739fe7aae17abe48c2cee0a2c47d46271fd269b77c71968655a'
 assert fp(stamp)=='c19b9e6e89dc7ceee490381410da357e05723c8f6509e55a40a67adc8756ff6b'
 book,ps=coords72(data)
 print(stable(ps),end='',flush=True)
 print(stable(toy72()),end='',flush=True)
 print(stable([fp(p),fp(ps),fp(tbl)]),end='',flush=True)
 top=score72(tasks,refs,keys,data,cost,sc,book)
 assert len(top)==82
 print(stable(top),end='',flush=True)
 print(stable(gate72(top,tests)),end='',flush=True)
follow72()
