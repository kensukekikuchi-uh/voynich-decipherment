
def family77(x):
 cat=ud.category(x)
 return 0 if cat[0]=='L' else 1 if cat[0]=='M' else 2 if cat=='Co'else 3

def rank77(corpus):
 a,b=index71(corpus)
 assert fp([toys71b(),a])=='28963dea564d327c4ed19620c1d0c38c5df2620cad4a96f4d93d747978e3c339'
 bk, bp=train71(b)
 assert fp(bk)=='35997ee5ccb6c1aa273c2c1007b11149424469002776679a01e89d097be16f4c'
 base,objs=pre76(b)
 assert fp([toys76(),base])=='6358f345796ea71a0747f4e9377a09756850d8db08fcdf7f128c8e0a5f5519ac'
 fit,pred=fit76(objs,b)
 assert fp(fit)=='9a2cc329087cb6ee8d13400756f19ee737e01876eb7287b210efc25cbd536d9c'
 summary={};keys={};allkeys=set()
 for w,(N,key,cuts,vals)in objs.items():
  xs=sorted(key)
  row=learn76(objs[w],[(0,x)for x in xs])[1]
  assert fp([[x,*t]for x,t in zip(xs,row,strict=True)])==fit[w][1]
  scores={(q[0],q[1]):q[2:5]for q in cuts}
  keys[w]=dict(zip(xs,row))
  desc=[]
  for x,t in keys[w].items():
   H=t[-1];m,h,k=scores[x,H]
   desc.append([family77(x),h,k,m,len(H),list(map(family77,H)),*[int(y==H)for y in t]])
   allkeys.add((x,H))
  summary[w]=desc
 counts=[len({p[i]for p in allkeys})for i in range(2)]+[len(allkeys)]
 return [fp(base),fp(fit),summary,counts],(b,bk,bp,objs,pred,keys)

def hits77(V,raw,key,x,y):
 # One spelling is counted once even if it has several held attestations.
 test={};strong=set()
 for a in raw-V:
  if len(a)<4 or a.count(x)!=1 or any(c in key for c in a.replace(x,'')):continue
  r=a.replace(x,y)
  test[a]=r
  if r not in V and r in raw:strong.add(a)
 vals=list(test.values())
 return [len(vals),sum(u in V or u in raw for u in vals),sum(u not in V for u in vals),len(strong)],strong

def overlap77(state):
 split,_,_,objs,_,keys=state
 out={};sets={}
 for w,(V,idx) in split.items():
  # The omitted Y spellings lie in V. They cannot supply a strong recurrence.
  raw={a for i,a in idx};key=keys[w]
  allpairs=[];main=[];ranks=[];sets[w]={}
  for x,t in key.items():
   counts={}
   for u,y,*_ in objs[w][2]:
    if x!=u:continue
    cnt,forms=hits77(V,raw,key,u,y)
    counts[y]=cnt
    if y==t[-1]:sets[w][x]=forms
    allpairs.append([u,y,*cnt])
   main.append([counts[y]for y in t])
   ref=counts[t[-1]][3]
   ranks.append([sum(v[3]>ref for v in counts.values()),sum(v[3]==ref for v in counts.values()),len(counts)])
  assert allpairs==sorted(allpairs)
  out[w]=[main,fp(allpairs),ranks]
 return out,sets

def class77(sub,repeat):
 per=defaultdict(set);chap=Counter()
 need=good=ruin=inc=same=0
 st=[0]*4
 for i,a,e,y in sub:
  assert a!=y
  per[a].add(e)
  need+=a!=e;good+=e==y;ruin+=e==a
  if y==e:
   chap[i]+=1
   inc+=len(e)>len(a);same+=len(e)==len(a)
  if a in repeat:
   st[0]+=1;st[1]+=e==y;st[2]+=e!=y;st[3]+=e==a
 assert good==inc+same
 un={a for a,p in per.items() if len(p)==1}
 ct=len({a for _,a,e,y in sub if a in un and e==y})
 return [len(sub),need,good,len(sub)-good,ruin,len(per),len(un),ct,inc,same,len(chap),max(chap.values(),default=0)],st

def transfer77(corpus,state,sets):
 split,bk,bp,objs,pred,keys=state
 orig=test71out(corpus,split,bk,bp)
 assert fp(orig)=='c3617027c964d93fffe0d45c198742a46df7da7f63dc56ca916602fca3d0bff1'
 base=held76(corpus,split,objs,pred,orig)
 assert fp(base)=='d51135c715bf4d14bcded344192d9a9489e289793d8ed3ecd0fb822d6eed1c82'
 out={}
 for w,(T,Y)in corpus.items():
  V,idx=split[w]
  truth=[(i,c[0],c[1])for i,A in enumerate(Y)for p in A for c in p if c and c[0]not in V]
  sub=defaultdict(list);sizes=[0,0,0]
  for (i,a,e),p in zip(truth,pred[w],strict=True):
   if a!=e:sizes[0 if len(e)>len(a)else 1 if len(e)==len(a)else 2]+=1
   r=rule71(a,keys[w]);q=p[-1]
   if not r:assert a==q;continue
   x,u,v=r
   assert q==u+keys[w][x][-1]+v
   sub[x].append((i,a,e,q))
  hit=[];st=[]
  for x in keys[w]:
   r,s=class77(sub[x],sets[w][x])
   hit.append(r);st.append(s)
  old=base[w][0][-1]
  assert [sum(t[j] for t in hit)for j in [2,3,4]]==old[3:6]
  assert sum(sizes)==old[2]
  out[w]=[hit,st,sizes]
 return out

def toys77():
 assert list(map(family77,'a\u0301\ue0011'))==[0,1,2,3]
 fake={'x','q'}
 assert hits77(set(),set(),fake,'x','t')==([0]*4,set())
 assert hits77({'taaa'},{'xaaa','axab','atab','xaaa','taaax','qxaab','xaxab','x','ax'},fake,'x','t')==([3,2,2,1],{'axab'})
 sub=[(1,'x','a','a'),(1,'x','b','a'),(2,'cx','cx','ca'),(3,'xx','asa','asa'),(3,'xx','asa','asa')]
 assert class77(sub,{'x','cx'})==([5,4,3,2,1,3,2,1,2,1,2,2],[3,1,2,1])
 assert class77([],set())==([0]*12,[0]*4)
 rng=random.Random(770005)
 for i in range(150):
  x,y='x',rng.choice(['t','aa','ttt','bbbb'])
  V,raw=[{''.join(rng.choices('axtq',k=rng.randrange(1,8)))for _ in range(40)}for j in range(2)]
  v='aaax';raw|={v,v.replace(x,y)}
  a,b=hits77(V,raw,fake,x,y)
  pairs=[(t,t.replace(x,y))for t in raw-V if len(t)>=4 and t.count('x')==1 and 'q'not in t]
  assert a==[len(pairs),sum(p in V|raw for _,p in pairs),sum(p not in V for _,p in pairs),sum(p in raw-V for _,p in pairs)]
  assert b=={q for q,p in pairs if p in raw-V}
 return [5,150]

def main77():
 chk=toys77()
 c,corpus=extract71()
 assert fp(c)=='03be3744b7f678e81cd135c622cb30fb74c537e83807f80725ea171fe034c6b5'
 status,state=rank77(corpus)
 print(dump([chk,status]),end='',flush=True)
 assert fp([chk,status])=='2970c25c9f4a0e00ae46f58343deded967bba8501f84a6f627dbf774cfc65022'
 fit,_=overlap77(state)
 print(dump(fit),end='',flush=True)
 assert fp(fit)=='d2c9662d7213bdb13ea93704fceb60b164d95d1e076bee66ea94de39bdd7b44f'
 s2,state2=rank77(corpus)
 assert status==s2
 f2,sets=overlap77(state2)
 assert f2==fit
 print(dump(transfer77(corpus,state2,sets)),end='',flush=True)
main77()
