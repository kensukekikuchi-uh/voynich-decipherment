"""Read-only audit. Source-dependent audit also needs PDF/plain-text pairs, scans and IVTFF."""
from hashlib import sha256
from collections import Counter
from itertools import permutations,product
from math import factorial,prod
from random import Random
import json,sys
import order,stress,whole
from order import read,B

def sums(filename):
 for line in (B/filename).read_text().splitlines():
  h,k=line.split(None,1);assert h==sha256((B/k).read_bytes()).hexdigest(),k

def manual(packets):
 n=len(packets)
 def val(i,j):
  return sum((y>x)-(y<x)for x in packets[i] for y in packets[j])
 dif=[[val(i,j) for j in range(n)]for i in range(n)]
 return Counter(sum(dif[q[i]][q[j]] for i in range(n)for j in range(i+1,n))for q in permutations(range(n)))
def check_permutations(x,r,w):
 refs=order.datafields(x);g,t=order.setups('ZL',x)
 for k,(a,b,m)in [('hexham',(refs['glasgow'],refs['hexham'],2)),('lines',t['lines']),('lc',t['lc'])]:
  rank=order.train(a);p0=Counter({0:1});net=0
  for u in b.values():
   pkt=order.packet_data([rank.get(v)for v in u],m)
   h=manual(pkt);assert h==order.packet_compare(pkt)[2];net+=next(iter(h))
   z=Counter()
   for i,p in p0.items():
    for j,q in h.items():z[i+j]+=p*q
   p0=z
  ref=r['external']['hexham']if k=='hexham'else r['v']['ZL']['order'][k]
  assert ref['net']==net and ref['exchange']==order.pval(net,p0)
 for name in ['pepys','pepys_all']:
  g=refs[name];rank=order.train(refs['glasgow'])
  b=stress.testperfect(refs['glasgow'],g,2)
  pub=r['external'][name]
  assert pub['exchange']['p']==b[0]and pub['orientation']['p']==.5**b[1]
 for k in ('hexham','pepys','lf','lc','lines'):
  a,b=(refs['glasgow'],refs[k])if k in refs else t[k][:2]
  parts=whole.fronts(b,order.train(a),k)
  d=[manual(x)for x in parts]
  net=sum(next(iter(h))for h in d)
  larger=sum(prod(h[z] for z,h in zip(vals,d))for vals in product(*d) if sum(vals)>=net)
  ref=w['reference'if k in refs else 'ZL'][k]
  assert ref['net']==net and ref['ge']==larger
def byparts(a,r):
 n=len(a);cost=[]
 for mask in range(1<<(n-1)):
  pieces=[[]]
  for i,x in enumerate(a):
   if i and mask>>(i-1)&1:pieces.append([])
   pieces[-1].append(x)
  v=sum(len(s)-sum(k for _,k in Counter(s).most_common(r))for s in pieces)
  if len(cost)<len(pieces):cost.append(v)
  else:cost[len(pieces)-1]=min(v,cost[len(pieces)-1])
 return cost[:cost.index(0)+1]
def validate():
 rng=Random(941)
 for _ in range(80):
  n=rng.randint(1,9)
  q=[rng.randint(1,6)for _ in range(n)]
  for j in (1,2,3):
   assert byparts(q,j)==whole.localcost(q,j)
  a=sorted(q);p=order.packet_data(a,2)
  u,t=stress.perf(p);x=manual(p)
  assert x[max(x)]*t==u*sum(x.values())
def raw():
 import extract,scan
 assert extract.run()==read('initials.json')
 assert scan.scan()==read('regions.json')
 e=read('sources.json')
 assert sha256((scan.C/'cam.json').read_bytes()).hexdigest()==e['digest']
 print('OK raw: 13 Cambridge photos and manifest, 2 editions and 4 IVTFF files.')
if __name__=='__main__':
 assert __debug__
 sums('fixed.txt')
 if (B/'SHA256SUMS').exists():sums('SHA256SUMS')
 x=read('initials.json');r=read('results.json');u=read('stress.json');w=read('whole.json')
 m=read('regions.json')
 assert all([line[:3]for line in z]==x['reference']['pepys'][k]for k,z in m.items())
 marks=order.flat(m);assert len(marks)==321 and sum(v[2]for v in marks)==276
 assert min(v[3]for v in marks)==258
 assert min(v[4]for v in marks if v[2])==50 and max(v[4]for v in marks if not v[2])==32
 assert r==order.run() and u==stress.runstress()and w==whole.wholerun()
 check_permutations(x,r,w);validate()
 assert all(w['joint']['lines'][str(i+1)]['strict_min']==z for i,z in enumerate((120,40,17)))
 assert not any(r['pass_material'].values())
 print('OK: fixed inputs; independent permutations and partitions; all main, sensitivity and power outputs.')
 if '--raw'in sys.argv:raw()
