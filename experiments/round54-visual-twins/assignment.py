"""Exact permutations of fixed left/right groups and interval-certified ln^2 IDF ranks."""
from common import *
from fractions import Fraction as Fr
from functools import cache
import os
S=10**38
L=60
# Positive x only, x <= 1/3. Twice the atanh series bounds log(a/b).
def twoatanh(x):
 assert 0<=x<=Fr(1,3)
 s=2*sum((x**(2*i+1))/(2*i+1)for i in range(L))
 return s,s+2*x**(2*L+1)/(2*L+1)/(1-x*x)
L2=twoatanh(Fr(1,3))
@cache
def ifloor(df):
 # ln(N/df) = k ln 2 + ln(N/2^k df)
 d=df;k=0
 while 2*d<=N:d*=2;k+=1
 b=twoatanh(Fr(N-d,N+d))
 lo,hi=((k*y+x)**2*S for x,y in zip(b,L2))
 assert int(lo)==int(hi)
 return int(lo)
def fmt(n):
 a,b=divmod(n,S);return f'{a}.{b:038d}'[:len(str(a))+15]
def exact(n):return n
def signature(v):return sum(1<<(8*i)for i in v)
def expanded(t):
 a=[]
 for d in range(1,46):a.extend([d]*((t>>(8*d))%256))
 assert signature(a)==t
 return a
def run(M,edge,sames,rare_branch=False):
 n=len(M)
 W=[[sum(map(ifloor,v)) if rare_branch else v for v in r]for r in M]
 G=[[signature(v) if rare_branch else 0 for v in r]for r in M]
 E=sum(max(len(v)for v in row)for row in M)if rare_branch else 0
 assert E<=255
 for i in range(n):
  for j in range(n):
   if sames[i]==sames[j]:
    assert all((W[h][i],G[h][i],edge[h][i])==(W[h][j],G[h][j],edge[h][j])for h in range(n))
 # Treat copies as distinguishable. At each node, use the least unused index in a class,
 # multiplying the count by the number of its remaining equivalent slots.
 eq=[sum(1<<j for j in range(n)if sames[i]==sames[j])for i in range(n)]
 order=sorted(range(n),key=lambda i:-(max(W[i])-min(W[i])))
 @cache
 def edges(mask):
  i=order[n-mask.bit_count()]
  choices=[]
  for j in range(n):
   b=1<<j
   if mask&b and edge[i][j]and not ((b-1)&mask&eq[j]):
    choices.append((j,W[i][j],G[i][j],mask^b,(eq[j]&mask).bit_count(),int(sames[i]==sames[j])))
  return choices
 @cache
 def extremes(mask):
  if not mask:return 0,0,1
  r=[(w+lo,w+hi,f*t)for j,w,g,m,f,q in edges(mask)for lo,hi,t in [extremes(m)]if t]
  if not r:return 0,0,0
  return min(z[0]for z in r),max(z[1]for z in r),sum(z[2]for z in r)
 start=(1<<n)-1
 low,high,nall=extremes(start)
 @cache
 def best(mask):
  if not mask:return 0,(),Counter({0:1})
  rank=extremes(mask)[1];hist=Counter();answer=None
  for j,w,g,m,f,q in edges(mask):
   if extremes(m)[2]==0 or extremes(m)[1]+w!=rank:continue
   sig,p,c=best(m)
   for hits,count in c.items():hist[hits+q]+=count*f
   if answer is None:answer=(sig+g,(j,)+p)
   else:assert answer[0]==sig+g
  return *answer,hist
 s,perm,d=best(start)
 def ranks(t,sig):
  # Each complete real-valued score is enclosed by [integer, integer+E]
  # in units 1/S. An interval tie requires identical df multiset, else fail closed.
  @lru_cache(maxsize=60000)
  def step(mask,needed,gs):
   lo,hi,count=extremes(mask)
   if not count or hi<needed-E:return 0,0
   if lo>needed+E:return count,0
   if not mask:
    assert not gs and not needed,'interval overlap not certified'
    return 0,1
   above=tie=0
   for j,w,g,m,f,q in edges(mask):
    a,b=step(m,needed-w,gs-g)
    above+=f*a;tie+=f*b
   return above,tie
  r=step(start,t,sig)
  step.cache_clear()
  return r
 above,ties=ranks(sum(W[i][i]for i in range(n)),sum(G[i][i]for i in range(n)))
 assert ranks(high,s)==(0,sum(d.values()))
 ex=[0]*n
 for i,j in zip(order,perm):ex[i]=j
 format_score=fmt if rare_branch else exact
 result=dict(total=nall,strict_above=above,equal=ties,at_least=above+ties,minimum=format_score(low),observed=format_score(sum(W[i][i]for i in range(n))),maximum=format_score(high),n_max=sum(d.values()),n_max_by_n_correct_registers=d,representative_max=ex)
 if rare_branch:
  result.update(interval_width_units_1e38=E,maximum_df=expanded(s),observed_df=expanded(sum(G[i][i]for i in range(n))))
 return result
def perm_count(ok):
 n=len(ok)
 @cache
 def num(mask):
  if not mask:return 1
  return sum(num(mask^(1<<j))for j in range(n)if mask&(1<<j)and ok[n-mask.bit_count()][j])
 mask=(1<<n)-1;total=num(mask);ex=[]
 if total:
  for i in range(n):
   j=next(j for j in range(n)if mask&(1<<j)and ok[i][j]and num(mask^(1<<j)))
   mask^=1<<j;ex.append(j)
 return {'count':total,'witness':ex}
def study(M,labels,cl,ix,restrict=False):
 e=[[not restrict or cl[i]==cl[j]for j in ix]for i in ix]
 out={'slot_numbers':[i+1 for i in ix],'preserve_class':restrict}
 for tag,test in [('full_folio',lambda u:u[2]>0),('exact',lambda u:u[0]>0),('stems',lambda u:u[1]>0),('both',lambda u:min(u[:2])>0),('both_incorrect',lambda u:min(u[:2])>0)]:
  r=perm_count([[e[a][b] and test(M[i][j])and(tag!='both_incorrect'or labels[i]!=labels[j])for b,j in enumerate(ix)]for a,i in enumerate(ix)])
  r['witness']=[ix[x]+1 for x in r['witness']]
  out['hit_'+tag]=r
 for tag,id in [('rare',3),('shared_terms',0),('shared_stems',1)]:
  r=run([[M[i][j][id]for j in ix]for i in ix],e,[labels[i]for i in ix],id==3)
  r['representative_max']=[ix[x]+1 for x in r['representative_max']]
  out[tag]=r
 return out
def testing():
 n=12
 free=[[True]*n for _ in range(n)]
 v=run([[[2+i]if i==j else []for j in range(n)]for i in range(n)],free,list(range(n)),True)
 assert v['n_max']==v['at_least']==1 and v['representative_max']==list(range(n))
 tests=0;rr=random.Random(5401)
 for n in range(2,8):
  for restricted in [False,True]:
   for copied in [0,1]:
    ids=list(range(n));ids[-1]-=copied
    e=[[not restricted or i%2==j%2 for j in ids]for i in ids]
    base=[[rr.choices([3,4,7,11,30,38],k=rr.randint(0,3))for j in ids]for i in ids]
    matrix=[[row[j]for j in ids]for row in base]
    ans=run(matrix,e,ids,True)
    brute=[]
    for p in itertools.permutations(range(n)):
     if not all(e[i][j]for i,j in enumerate(p)):continue
     rarelist=sum((matrix[i][j]for i,j in enumerate(p)),[])
     brute.append((weight(rarelist),sum(ids[i]==ids[j]for i,j in enumerate(p))))
    t=brute[0][0];hi=max(v for v,h in brute)
    assert ans['total']==len(brute)==perm_count(e)['count']
    assert ans['strict_above']==sum(v>t for v,h in brute)
    assert ans['equal']==sum(v==t for v,h in brute)
    assert Counter(h for v,h in brute if v==hi)==ans['n_max_by_n_correct_registers']
    tests+=1
 return {'small_matrix_cases':tests,'synthetic_self':v}
def main():
 data=Path('neutral.json').read_bytes()
 assert sha(data)=='a105ef486a4d7aec09ec3e745a60eadcc7f3377e6d52010f1d3c1ed83f299af2'
 v=json.loads(data)
 M=v['matrix'];idx=[i for i in range(12)if i!=6]
 out={'cross_checks':testing(),'rows':[]}
 for ix,restrict in [(list(range(12)),False),(idx,False),(idx,True)]:
  z=study(M,v['equiv'],v['classes'],ix,restrict)
  out['rows'].append(z)
  print('group',z['hit_both_incorrect'])
  for k in ('rare','shared_terms','shared_stems'):
   r=z[k]
   print(k,*(r[a] for a in ['total','at_least','equal','observed','maximum','n_max_by_n_correct_registers']))
 save("permutations.json",out)
if __name__=='__main__':main()
