
def rule71(a,s):
 u=[(j,t)for j,t in enumerate(a)if t in s]
 if len(u)!=1:return
 j,x=u[0]
 return (x,a[:j],a[j+1:])
def middle71(rule,e):
 x,u,v=rule
 if not e.startswith(u) or not e.endswith(v) or len(e)<len(u)+len(v) or e==u+x+v:return
 return e[len(u):len(e)-len(v)]
def strict71(rule,e):
 y=middle71(rule,e)
 if not y or len(y)>4 or rule[0]in y:return
 return y
def local71(rule):
 x,u,v=rule
 return (x,u[-1:],v[:1])
def counts71(samples):
 n=defaultdict(Counter);c=defaultdict(Counter)
 for x,l,r,y in samples:
  n[x][y]+=1
  c[x,l,r][y]+=1
 return n,c
def winners71(a,minimum):
 return {k:min(t,key=lambda y:(-t[y],y))for k,t in a.items()if sum(t.values())>=minimum}
def fix71(samples):
 n,c=counts71(samples)
 return winners71(n,1),winners71(c,3)
def apply71(a,s,k,t):
 r=rule71(a,s)
 if not r:return [a]*3
 x,u,v=r
 b=k.get(x,x)
 return [u+y+v for y in (s[x],b,t.get(local71(r),b))]
def pre71c(split):
 out={};ctx={}
 for w,(V,idx)in split.items():
  cand=discover(V);q={(a[0],a[1])for a in cand if a[-1]};p={(a[0],a[1])for a in cand}
  s=pick71(cand)
  masks=[int(rule71(a,s)!=None)for i,a in idx]
  assert sum(masks)==sum(a!=z[0]for (i,a),z in zip(idx,run71(s,idx)))
  out[w]=[fp(cand),fp(sorted(s.items())),fp(masks)]
  ctx[w]=s,p,q
 return out,ctx
def fit71c(corpus,split,ctx):
 fit={};pred={}
 for w,(t,_)in corpus.items():
  s,p,q=ctx[w]
  n=0;raw=[]
  for o in flat71(t):
   if not o:continue
   a,e,_=o
   r=rule71(a,s)
   if not r:continue
   n+=1
   y=strict71(r,e)
   if y:raw.append((*local71(r),y))
  a0,a2=fix71(raw)
  replies=[apply71(a,s,a0,a2)for i,a in split[w][1]]
  pred[w]=replies
  fit[w]=[n,len(raw),len({(x,y)for x,l,r,y in raw}),fp(raw),fp(replies)]
 return fit,pred
def opt71(samples):
 def tot(t):return sum(max(a.values())for a in t.values())
 return [tot(t)for t in counts71(samples)]
def one71c(data,pred,ctx):
 s,p,q=ctx
 stats=[];raw=[]
 for (a,e),outs in zip(data,pred,strict=True):
  z=a!=e;r=rule71(a,s)
  v=d=p0=q0=0
  if r:
   v=middle71(r,e)!=None
   y=strict71(r,e)
   if y:
    d=1;p0=(r[0],y)in p;q0=(r[0],y)in q
    raw.append((*local71(r),y))
  assert bool(r)==(a!=outs[0])
  stats.append(list(map(int,[z,r!=None,v,d,p0,q0,*[z and w==e for w in outs],*[not z and w!=a for w in outs[1:]]])))
 X,A,V,D,P,Q,C0,C1,C2,H1,H2=counts=[sum(x)for x in zip(*stats)]if stats else [0]*11
 L0,L2=opt71(raw)
 assert X>=V>=D>=P>=Q>=C0 and D>=L2>=L0>=C1 and L2>=C2
 hit=sum(z*a for z,a,*_ in stats)
 flags=[X>0 and A>=30 and 10*hit>=9*A and 3*hit>=X,hit>0 and 2*D>=hit,hit>0 and 2*C1>=hit and H1<C1,hit>0 and 2*C2>=hit and H2<C2]
 return [fp(stats),len(stats),counts,L0,L2,flags]
def final71c(corpus,split,ctx,preds,orig):
 out={}
 for w,(_,y)in corpus.items():
  v,idx=split[w];s,p,q=ctx[w]
  data=[o[:2]for o in flat71(y)if o and o[0]not in v]
  out[w]=one71c(data,preds[w],ctx[w])
  X,A,V,D,P,Q,C0,C1,C2,H1,H2=out[w][2]
  a=orig[w][0][0]
  assert [X,A,C0]==[a[2],a[3]+a[4],a[3]]
  assert A-a[5]==sum(a!=e and b[0]!=a for (a,e),b in zip(data,preds[w]))
 return out

def toy71c():
 r=('x','ub','bc')
 assert middle71(r,'ubc')is None and strict71(r,'ubc')is None
 assert middle71(r,'ubbc')=='' and middle71(r,'ubxbc')is None
 assert middle71(r,'ubxxxxxbc')=='xxxxx' and strict71(r,'ubxxbc')is None
 assert strict71(r,'ubzzzzbc')=='zzzz'and strict71(r,'ubzzzzzbc')is None
 assert local71(('x','',''))==('x','','')
 s={'x':'e','v':'d'}
 samples=[('x','a','b','y'),('x','a','b','y'),('x','a','','m'),('x','b','e','m')]
 assert apply71('axb',s,*fix71(samples))==['aeb','amb','amb']
 assert apply71('avb',s,*fix71(samples))==['adb','avb','avb']
 samples.append(('x','a','b','n'))
 assert apply71('axb',s,*fix71(samples))==['aeb','amb','ayb']
 assert apply71('xv',s,*fix71(samples))==['xv']*3
 rng=random.Random(710999)
 n=0
 for _ in range(75):
  raw=[(rng.choice('xy'),rng.choice('ab'),rng.choice('cd'),rng.choice('jk'))for i in range(rng.randrange(9))]
  probs=opt71(raw)
  for i,fn in enumerate([lambda u:u[0],lambda u:u[:3]]):
   states=sorted(set(map(fn,raw)))
   peak=0
   for ys in itertools.product(('j','k'),repeat=len(states)):
    t=dict(zip(states,ys))
    peak=max(peak,sum(t[fn(u)]==u[-1]for u in raw))
    n+=1
   assert peak==probs[i]
 assert one71c([],[],(s,set(),set()))[-1]==[False]*4
 toy=[('axc','adc'),('axc','atc'),('axc','axc'),('xx','xxx'),('axc','ac')]
 t=[apply71(a,{'x':'d'},{'x':'t'}, {})for a,e in toy]
 u=one71c(toy,t,({'x':'d'},{('x','d')},{('x','d')}))
 assert u[2]==[4,4,3,2,1,1,1,1,1,1,1]and u[3:5]==[1,1]
 return [75,n,11]

def main71c():
 spec=toy71c()
 base,corpus=extract71()
 assert fp(base)=='03be3744b7f678e81cd135c622cb30fb74c537e83807f80725ea171fe034c6b5'
 pre,split=index71(corpus)
 assert fp([toys71b(),pre])=='28963dea564d327c4ed19620c1d0c38c5df2620cad4a96f4d93d747978e3c339'
 old,_=train71(split)
 assert fp(old)=='35997ee5ccb6c1aa273c2c1007b11149424469002776679a01e89d097be16f4c'
 status,ctx=pre71c(split)
 print(dump([spec,status]),end='',flush=True)
 assert fp([spec,status])=='3e112611fe23781da8af8527defacfd2a58c62bdfc3674c8f3f2517b94298415'
 fit,_=fit71c(corpus,split,ctx)
 print(dump(fit),end='',flush=True)
 assert fp(fit)=='dc99209903e9427beac8b417dbefd806263397a9e1e860572ef7db097aa311d9'
 pre2,split=index71(corpus)
 assert pre==pre2
 old2,prev=train71(split)
 assert old2==old
 status2,ctx=pre71c(split)
 assert status==status2
 fit2,pred=fit71c(corpus,split,ctx)
 assert fit2==fit
 orig=test71out(corpus,split,old,prev)
 assert fp(orig)=='c3617027c964d93fffe0d45c198742a46df7da7f63dc56ca916602fca3d0bff1'
 print(dump(final71c(corpus,split,ctx,pred,orig)),end='',flush=True)
main71c()
