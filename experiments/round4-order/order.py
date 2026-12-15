"""Offline reproduction. Exact enumeration via integer scores. All evidence limited to initial signs."""
from itertools import chain
from fractions import Fraction
from collections import Counter,defaultdict
from functools import lru_cache
from math import factorial
from pathlib import Path
import json
B=Path(__file__).resolve().parent
def read(n):return json.loads((B/n).read_text())
def flat(t):return list(chain.from_iterable(t.values()))
def train(g):
 s=defaultdict(list)
 for i,a in enumerate(flat(g)):
  if a is not None:s[a].append(i)
 avg={k:Fraction(sum(v),len(v))for k,v in s.items()}
 order=sorted(set(avg.values()))
 return {k:1+order.index(r)for k,r in avg.items()}
def cv(a,b):
 o=Counter()
 for i,v in a.items():
  for j,q in b.items():o[i+j]+=v*q
 return o
def pval(y,h):
 ge=sum(v for k,v in h.items() if k>=y);tot=sum(h.values())
 return {'ge':ge,'total':tot,'p':ge/tot}
def diff(a,b):return int(b>a)-int(a>b)
def packet_data(seq,size):
 # ignore unmatched and singleton tail for this test only
 return [tuple(z for z in seq[i:i+size] if z is not None)for i in range(0,len(seq)-size+1,size)]
def score(a,b):
 f=[diff(s,t) for s in a for t in b if s!=t]
 return sum(f),len(f)
def packet_compare(packets):
 n=len(packets);vals=[[score(a,b)for b in packets]for a in packets]
 net=sum(vals[i][j][0]for i in range(n)for j in range(i+1,n))
 pairs=sum(vals[i][j][1]for i in range(n)for j in range(i+1,n))
 if not any(x[0]for row in vals for x in row):
  return net,pairs,Counter({0:factorial(n)})
 @lru_cache(None)
 def hist(mask):
  if not mask:return Counter({0:1})
  out=Counter();members=[i for i in range(n)if mask>>i&1]
  # take j as the last remaining packet
  for j in members:
   add=sum(vals[i][j][0]for i in members if i!=j)
   for z,v in hist(mask^(1<<j)).items():out[z+add]+=v
  return out
 z=hist((1<<n)-1);hist.cache_clear()
 assert sum(z.values())==factorial(n)
 assert all(z[-i]==v for i,v in z.items())
 assert abs(net)<=pairs and (net+pairs)%2==0
 return net,pairs,z
def sliced(packets):
 if len(packets)<=15:return [packets]
 tmp=[packets[i:i+10]for i in range(0,len(packets),10)]
 if len(tmp[-1])==1:tmp[-2].extend(tmp.pop())
 return tmp
def compare(training,testing,size=2):
 ranking=train(training);d=Counter({0:1});flips=Counter({0:1})
 net=totpairs=seen=known=eligible=tail=0
 area={}
 for key,seq in testing.items():
  loc=localpairs=0
  seen+=len(seq);known+=sum(x is not None for x in seq);eligible+=sum(x in ranking for x in seq);tail+=len(seq)%size
  packs=packet_data([ranking.get(x)for x in seq],size)
  count=0
  for sub in sliced(packs):
   y,p,h=packet_compare(sub);d=cv(d,h);loc+=y;localpairs+=p;count+=len(sub)
  area[key]=dict(slots=len(seq),seen=sum(x in ranking for x in seq),packets=count,net=loc,pairs=localpairs)
  if loc:flips=cv(flips,Counter([loc,-loc]))
  net+=loc;totpairs+=localpairs
 wins=(totpairs+net)//2
 return dict(trained=ranking,train_n=sum(x is not None for x in flat(training)),slots=seen,clear=known,represented=eligible,
  packet_size=size,odd_tail=tail,wins=wins,pairs=totpairs,net=net,agreement=round(wins/totpairs,6)if totpairs else None,
  forward=sum(v['net']>0 for v in area.values()),reverse=sum(v['net']<0 for v in area.values()),
  exchange=pval(net,d),orientation=pval(net,flips),panels=area)
def mindrop(g,maxswitch=25):
 # A deleted slot may never create a new letter. Cross-panel boundaries cost nothing.
 best={0:0};n=0
 for items in g.values():
  row={(None,k):v for k,v in best.items()}
  for x in items:
   if x is None:continue
   n+=1;z=dict(row)
   for (last,k),v in row.items():
    u=k+int(last is not None and last!=x)
    if u>maxswitch:continue
    z[x,u]=max(z.get((x,u),0),v+1)
   row=z
  best={}
  for (last,k),v in row.items():best[k]=max(best.get(k,0),v)
 return n-max(best.values())
def switches(a):return sum(x!=y for x,y in zip(a,a[1:]))
def calc(g):
 n,groups,lower,adj,edges=0,0,0,0,0;e=0;face={}
 for k,row in g.items():
  valid=[i for i in row if i is not None];f=Counter(valid);l=len(valid)
  if l==0:continue
  pairs=[(x,y)for x,y in zip(row,row[1:])if x is not None and y is not None]
  k0=sum(x==y for x,y in pairs);es=len(pairs)*sum(t*(t-1)for t in f.values())/(l*(l-1)) if l>1 else 0
  n+=l;groups+=switches(valid);lower+=len(f)-1;adj+=k0;edges+=len(pairs);e+=es
  face[k]=dict(n=l,switches=switches(valid),distinct=len(f),adjacent_identical=k0,adjacent_n=len(pairs),expected=round(es,5))
 allx=[i for i in flat(g)if i is not None];base=int(n>0)
 dr=mindrop(g)
 return dict(slots=len(flat(g)),n=n,distinct=len(set(allx)),as_bound=base+switches(allx),within=base+groups,arbitrary=base+lower,
  min_exceptions_26=dr,min_proportion=round(dr/n,6)if n else None,adjacent=adj,edges=edges,expected=round(e,5),faces=face)
def prep(data,cat,col=2,sections=None,band=False):
 out={}
 for k,rs in data[cat].items():
  if sections and k not in sections:continue
  for r in rs:
   key=k+':'+str(r[1])if band else k
   out.setdefault(key,[]).append(r[col])
 return out
def datafields(x):
 a=x['reference']
 g={'F147':[r[1]for r in a['glasgow']]}
 gs={'F147':[r[2]for r in a['glasgow']]}
 cam={k:[r[1]for r in rows if r[2]]for k,rows in a['pepys'].items()}
 ca={k:[r[1]for r in rows]for k,rows in a['pepys'].items()}
 h={k:[r[1]for r in rows]for k,rows in a['hexham'].items()}
 return dict(glasgow=g,glasgow_second=gs,pepys=cam,pepys_all=ca,hexham=h,hexham_single={'sheet':flat(h)})
def setups(s,x):
 src=x['v'][s];g={};cross={}
 p15=x['p15'];p19=x['p19'];p20=x['p20']
 odd=[k for k in p20 if int(k[1:-1])%2];even=[k for k in p20 if int(k[1:-1])%2==0]
 for z in ['lc','lf','lines']:
  for col in (range(2,6)if z=='lines'else range(2,4)):
   tag=z+['','_second','_word2','_next'][col-2]
   if z!='lines':
    a=prep(src,z,col,p15);b=prep(src,z,col,p19)
    g[tag+'_15']=a;g[tag+'_19']=b
    if z=='lf'and col==2:cross[tag+'_band']=(a,prep(src,z,col,p19,True),2)
   else:
    a=prep(src,z,col,odd);b=prep(src,z,col,even)
    g[tag]=prep(src,z,col,p20)
   cross[tag]=(a,b,1 if z=='lc'else 2)
 return g,cross
def run():
 x=read('initials.json');ref=datafields(x)
 out=dict(external={k:compare(ref['glasgow'],ref[k])for k in ('pepys','pepys_all','hexham')},external_capacity={k:calc(g)for k,g in ref.items()})
 v={}
 for s in x['v']:
  g,t=setups(s,x)
  v[s]={'order':{k:compare(*a)for k,a in t.items()},'capacity':{k:calc(d)for k,d in g.items()}}
 out['v']=v
 out['pass_material']={k:(p['exchange']['p']<.05/3 and p['orientation']['p']<.05 and p['forward']>=5 and v['RF']['order'][k]['net']>0) for k in ['lc','lf','lines']for p in [v['ZL']['order'][k]]}
 return out
if __name__=='__main__':
 out=run()
 (B/'results.json').write_text(json.dumps(out,separators=(',',':'))+'\n')
 def c(g):
  for k,p in g.items():print(k,*[p[n]for n in ['slots','n','distinct','as_bound','within','arbitrary','min_exceptions_26','adjacent','edges','expected']])
 def o(g):
  for k,p in g.items():print(k,*[p[n]for n in ['train_n','slots','clear','represented','wins','pairs','agreement','forward','reverse']],p['exchange']['p'],p['orientation']['p'])
 c(out['external_capacity']);o(out['external'])
 for s,d in out['v'].items():
  print(s)
  if s=='ZL':c(d['capacity']);o(d['order'])
  else:o({k:d['order'][k]for k in ['lf','lc','lines']})
 print(out['pass_material'])
