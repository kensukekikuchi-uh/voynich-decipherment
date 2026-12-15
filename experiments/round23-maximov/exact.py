"""Exact count of every conditional within-line shuffle, using integer polynomial coefficients."""
from lexicon import *
from fractions import Fraction
from math import gcd,sqrt
import decimal
def line_counts(n,i,j,part='both'):
 # first and last may have same role but must be distinct occurrences.
 pop={'I':i,'M':j,'O':n-i-j}
 z=Counter()
 for a,b in itertools.product(pop,repeat=2):
  k=pop[a]*(pop[b]-(a==b))
  if not k:continue
  v=(a=='I')*(part!='medial')+(j-(a=='M')-(b=='M'))*(part!='first')
  z[v]+=k
 assert sum(z.values())==n*(n-1)
 return z
def check():
 for n in range(3,8):
  for i in range(0,n+1):
   for j in range(0,n-i+1):
    x='I'*i+'M'*j+'O'*(n-i-j)
    for which in ('first','medial','both'):
     z=line_counts(n,i,j,which);r=Counter()
     for a,b in itertools.permutations(range(n),2):
      v=sum(x[c]=='M'for c in range(n)if c not in (a,b))*(which!='first')+(x[a]=='I')*(which!='medial')
      r[v]+=1
     assert z==r
def scoring(a,i=initial,m=medial):
 z=Counter();aa=bb=0;num=0
 for n,t,x in a:
  if len(x)<3:continue
  num+=1
  aa+=x[0]in i;bb+=sum(w in m for w in x[1:-1])
  z[(len(x),sum(w in i for w in x),sum(w in m for w in x))]+=1
 return num,aa,bb,z
def prob(counts,obs,which='both'):
 # Integer coefficient convolutions, reduce each linear factor by its common divisor
 p=[1];lo=0;mu=var=Fraction(0);den=1
 for state,times in sorted(counts.items()):
  z=line_counts(*state,part=which);tot=sum(z.values())
  e=Fraction(sum(v*c for v,c in z.items()),tot)
  mu+=e*times;var+=times*(Fraction(sum(v*v*c for v,c in z.items()),tot)-e*e)
  start=min(z);lo+=times*start;size=max(z)-start
  if not size:continue
  g=gcd(*z.values());den*=pow(tot//g,times)
  for _ in range(times):
   q=[0]*(len(p)+size)
   for v,c in z.items():
    d=v-start
    for h,j in enumerate(p):q[d+h]+=j*(c//g)
   p=q
 assert sum(p)==den and mu==Fraction(sum((i+lo)*n for i,n in enumerate(p)),den)
 a=sum(p[max(0,obs-lo):]);assert 0<a<=den
 with decimal.localcontext() as ctx:
  ctx.prec=24
  r=decimal.Decimal(a)/decimal.Decimal(den)
 def i_digest(k):return sha(k.to_bytes((k.bit_length()+7)//8,'big'))
 return {'observed':obs,'expected':float(mu),'sd':sqrt(var),'Z':(obs-float(mu))/sqrt(var),'inclusive_upper_tail':str(r),'numerator_sha256_BE':i_digest(a),'denominator_sha256_BE':i_digest(den),'support_min_max':[lo,lo+len(p)-1]}
def run():
 lock();check();a=list(lines());n,aa,bb,z=scoring(a)
 out={'eligible_lines':n,'counts_profile':[[*k,v]for k,v in sorted(z.items())],'combined':prob(z,aa+bb),'first_only':prob(z,aa,'first'),'medial_only':prob(z,bb,'medial')}
 mp=mappings()
 # All 4! botanical-name permutations tested. Score uses unchanged initial + medial form sets.
 # Preserve group size / token occurrence; form-to-gloss map can differ completely.
 scores=[]
 for perm in itertools.permutations(G):
  key={w:perm[list(G).index(plants[w])] if w in plants else w for w in mp}
  changed=[(n,t,[key.get(w,w)for w in x])for n,t,x in a]
  mm,xx,yy,k=scoring(changed)
  assert (n,aa,bb,z)==(mm,xx,yy,k)
  scores.append(xx+yy)
 out['different_botanical_assignment_scores']=dict(Counter(scores))
 out['measured_by_statistic']=sum(w in initial|medial for n,t,x in a if len(x)>=3 for w in x)
 out['sensitivity']={}
 for ver in ['ZL3b-n.txt','IT2a-n.txt','VT0e-n.txt','RF1b-e.txt']:
  out['sensitivity'][ver]={}
  for mode in ['surface','strong']:
   mm,xx,yy,zz=scoring(lines(ver,mode));out['sensitivity'][ver][mode]={'eligible':mm,'first':xx,'medial':yy,'total':xx+yy}
 return out
if __name__=='__main__':
 r=run();save('exact.json',r);print({k:v for k,v in r.items()if k!='counts_profile'})
