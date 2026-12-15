"""Full 45 x 56 score matrix and an independent check of the main fixed Latin reading.
Every cell is represented as a string of 0/1 diagnostic bits. No VMS text reproduced.
"""
from rules import *
from acquire import check_lock
import hashlib,json,pathlib
def result(name,obj):
 p=pathlib.Path(name);s=json.dumps(obj,ensure_ascii=False,separators=(',',':'))+'\n'
 if p.exists():assert p.read_text()==s
 else:p.write_text(s)
def lone(prefix,group):
 return len(set(group))==1 and len(group[0])>=prefix and '?' not in group[0]
def direct(seq,j):
 a=1+j//2
 d=1 if j%2==0 else -1
 val={i: seq[(a-1+d*(i-1))%28] for i in range(1,29)}
 def same(n,k,l):
  r,t=val[k][:n],val[l][:n]
  return len(r)==n and r==t and '?' not in r
 def differ(k,l):
  return same(1,k,l) and all(len(val[w])>=2 and val[w][1]!='?' for w in [k,l]) and val[k][1]!=val[l][1]
 t=[same(2,k,l) for k,l in [(1,2),(2,4),(4,5),(5,6),(6,7),(7,13),(3,14)]]
 t+=[differ(1,3)]
 for k in [1,3]:
  t.append(len(set(val[k][:2]))==2 and '?' not in val[k][:2])
 h=[same(3,10,15),same(4,15,27),len(val[15])>=4 and '?' not in val[15][:4] and val[15][0]==val[15][3],
    same(2,11,16),same(2,26,27),differ(15,16)]
 return ''.join(str(int(b)) for b in t),''.join(str(int(b)) for b in h)
def main():
 check_lock()
 for line in pathlib.Path('ANALYSIS.sha256').read_text().splitlines():
  h,path=line.split()
  assert hashlib.sha256(pathlib.Path(path).read_bytes()).hexdigest()==h
 y=json.loads(pathlib.Path('results.json').read_text())
 base=read()
 report={}
 for v,row in zip(variants(base),y['diagnostics'],strict=True):
  tr=calc(A,v.tr)
  th=calc(A,v.hld)
  if v.mode=='Q':tr+=distinctive(A,v.num)
  assert v.batch(A[None,...],True)==row
  rec={}
  for j,t in enumerate(A):
   angle=str(4+j//2)+('+' if j%2==0 else '-')
   def checks(ms):return ''.join(str(int(m[t[a],t[b]])) for a,b,m in ms)
   tt=checks(v.tr)
   if v.mode=='Q':tt+=str(int(distinctive(t[None,:],v.num)[0]))
   hh=checks(v.hld)
   if v.mode=='G': assert (tt,hh)==direct(v.seq,j)
   assert tt.count('1')==tr[j] and hh.count('1')==th[j]
   if v.mode=='G' and v.code.split('/')[2]=='forward' and angle=='5-':
    assert row['a']==['5-'] and tt.count('1')==9 and hh=='000000'
   rec[angle]=tt+'|'+hh
  report[v.code]=rec
 assert len(report)==45 and all(len(d)==56 for d in report.values())
 result('angles.json',report)
 print('45 views × 56 placements:',sum(map(len,report.values())),'cases recorded; 12 × 56 Latin G cases checked twice.')
if __name__=='__main__':main()
