"""Verified sibling dependency plus local replay. No network, data or key output."""
from pathlib import Path
from collections import Counter,defaultdict
from itertools import product
import bisect,hashlib,importlib.util,json,math,random,sys
assert __debug__
src=Path(__file__).resolve().parents[1]/'c107-budgets/necessary.py'
assert hashlib.sha256(src.read_bytes()).hexdigest()=='1a2bb2ae3399d50709554e01215c9daf88978d398105265858c2f72c6caeedec'
spec=importlib.util.spec_from_file_location('_verified110',src)
prev=importlib.util.module_from_spec(spec)
spec.loader.exec_module(prev)
tags=prev.tags
ser=prev.ser
fp=prev.fp
toy107b=prev.toy107b
toy107c=prev.toy107c
scan=prev.scan
prepare=prev.prepare
incidence=prev.incidence
formulate=prev.formulate
solveB=prev.solveB
prob107c=prev.prob107c

# Follow-up to C107 on alternate transcription support.
def clip110(three):
 cells={}
 for t in tags:
  cells[t]={}
  for face,loc,slots in three[t]:
   address=face,loc;assert address not in cells[t]
   cells[t][address]=Counter(z for z in slots if z is not None)
 output={};common=None
 for t in tags:
  a,b=[v for v in tags if v!=t]
  s=[];d=[];shared={}
  for addr,c in cells[t].items():
   i=cells[a].get(addr,Counter());j=cells[b].get(addr,Counter())
   S=c&i&j;D=c&(i|j)
   assert S<=D<=c
   s.append([*addr,sorted(S.items())]);d.append([*addr,sorted(D.items())])
   if S:shared[addr]=S
  if common is None:common=shared
  else:assert common==shared
  output[t+'S']=s;output[t+'D']=d
 return output

def pre110(raw):
 _,old=prepare(raw)
 assert fp(old)=='0628ea188255067b2b49663f90ddb6325551da689e8708ee8430c0b78c515bcc'
 cells=clip110({t:scan(raw[t])[0]for t in tags})
 hist={};pre={}
 for k,rows in cells.items():
  C=Counter()
  for f,l,w in rows:C.update(dict(w))
  v=hist[k]=sorted(C.items())
  pre[k]=[old[k[:2]+'W'][1],len(rows),sum(bool(z[2])for z in rows),sum(C.values()),len(C),sum(len(w)*n for w,n in v),fp(rows),fp(v),incidence(v)[0]]
 assert hist['ZLS']==hist['ITS']==hist['RFS']
 return hist,[fp(old),pre]

def score110(H,pre):
 maxN=max(p[0]for p in pre[1].values());assert maxN==33455
 rows={};decision={}
 for code in ('S','ZLD','ITD','RFD'):
  k='ZLS'if code=='S'else code
  A=H[k];shape,inc=incidence(A);assert shape==pre[1][k][-1]
  count=maxN if code=='S'else pre[1][k][0]
  r=solveB(shape,inc,[n for w,n in A],[156,156,156],formulate(shape,inc),count)
  assert (r[11]-r[7])*100<=r[2]
  rows[code]=r
 for name,info in pre[1].items():
  N=info[0];lo=rows['S'if name.endswith('S')else name][12]
  assert 0<=lo<=info[3]<=N
  p,q=prob107c(N+lo,lo)
  decision[name]=[N,lo,100*lo>3*(N+lo),100*lo>5*(N+lo),200*p<=q]
 return [rows,decision]

def test110():
 assert toy107b() and toy107c()
 # Different order within a locus does not guarantee alignment. Address '01' != '1'.
 x={'ZL':[['a','1',['r','r','s',None,'r']],['a','01',['r']],['b','2',['z']],['b','4',[]]],
    'IT':[['a','1',['s','r','r','q']],['b','2',['z','z']],['a','2',['s']]],
    'RF':[['a','1',['r','q','s']],['b','3',['z']],['a','01',[None]]]}
 y=clip110(x)
 assert y['ZLS']==[['a','1',[('r',1),('s',1)]],['a','01',[]],['b','2',[]],['b','4',[]]]
 assert y['ZLD']==[['a','1',[('r',2),('s',1)]],['a','01',[]],['b','2',[('z',1)]],['b','4',[]]]
 assert y['ITD'][0][2]==[('q',1),('r',2),('s',1)]
 rng=random.Random(110)
 for i in range(150):
  h={t:[['f',str(l),rng.choices(['r','qr','fr','l','r',None],k=rng.randrange(12))]for l in range(4)if rng.randrange(4)]for t in tags}
  z=clip110(h)
  for key in z:
   t=key[:2]
   for name,l,bag in z[key]:
    for w in ['r','qr','fr','l']:
     val={u:sum(slots.count(w)for face,loc,slots in h[u]if (face,loc)==(name,l))for u in tags}
     assert dict(bag).get(w,0)==sum(sum(x>=j for x in val.values())>=(3 if key[-1]=='S' else 2)for j in range(1,val[t]+1))
 return True

def verify110(a,b):
 for key in a[0]:
  u=a[0][key];v=b[0][key]
  for r in (u,v):
   assert r[1] and r[2]>0 and 0<=(r[11]-r[7])*100<=r[2]
   assert r[7]==r[3]-156*sum(r[4:7])
   assert all(0<=x<=156*r[2]for x in r[8:11])
   assert max(0,-((-r[7])//r[2]))==r[12]
  assert u[7]*v[2]<=v[11]*u[2] and v[7]*u[2]<=u[11]*v[2]
  assert u[12:14]==v[12:14]
 assert a[1]==b[1]
def main():
 assert test110()
 if sys.argv[1:]==['--toys']:
  print('C110 and C107-B/C synthetic checks passed');return
 assert len(sys.argv)==2,'argument: IVTFF_DIR (or --toys)'
 raw={v:(Path(sys.argv[1])/f).read_bytes()for v,f in zip(tags,('ZL3b-n.txt','IT2a-n.txt','RF1b-er.txt'))}
 H,pre=pre110(raw)
 assert pre110(raw)==(H,pre)
 p,a,b=map(json.loads,Path(__file__).with_name('expected.jsonl').read_bytes().splitlines())
 assert pre==p
 fresh=score110(H,pre)
 verify110(a,b);verify110(fresh,a);verify110(fresh,b)
 print('Input and four integer certificates agree with both reference intervals; six tests reproduced.')
if __name__=='__main__':main()
