"""Offline aggregate reconstruction of a published bracket-selection problem."""
from pathlib import Path
from itertools import permutations, combinations
from collections import Counter
import math, re, hashlib, sys, json
import numpy as np
assert __debug__
def sha(s):return hashlib.sha256(s.encode('utf-8')).hexdigest()
def ser(x):return json.dumps(x,sort_keys=True,ensure_ascii=True,separators=(',',':'))+'\n'
def fp(x):return sha(ser(x))
TOK=sorted(('daiin','dair','daim','dain','kaiin','laiin'))
H='232abae355785b2af5f722c48160ab1db0f21da637061f5fb6ccf825baf3c290'
E='5806279960c90fd28cda076f4989deef32a967cff0fa40c036eac4a360bf2b68'
def orbit(n,c):
 blocked={l for i,j,b in c for l in range(i+1,j)}
 shifts=[]
 for r in range(n):
  if r in blocked:continue
  marks=sorted(((i-r)%n,(i-r)%n+j-i,b)for i,j,b in c)
  assert 0<=marks[0][0] and marks[-1][1]<=n
  assert all(v<=j for (_,v,_),(j,_,_) in zip(marks,marks[1:]))
  shifts.append(marks)
 assert shifts[0]==c and len(shifts)==n-sum(j-i-1 for i,j,b in c)
 return shifts
def parse(h,row):
 assert sha(h)==H
 row=row.removeprefix('<f105v.32>').strip()
 assert re.fullmatch(r'[a-z\[\]]+',row)
 raw=row.replace('[','').replace(']','')
 assert sha(raw)==E and len(raw)==361
 gaps=list(map(len,h.split('主')))
 assert gaps==[3,21,3,3,7,4,8,5,10]
 marks=[];cnt=Counter()
 for k,m in enumerate(re.finditer(r'\[([a-z]+)\]',row)):
  token=m.group(1);cnt[token]+=1
  marks.append((m.start()-2*k,m.end()-2*k-2,int(token=='daiin')))
 assert row.count('[')==row.count(']')==len(marks)==15 and sorted(cnt)==TOK
 allmarks=[(i,i+len(t),int(t=='daiin')) for i in range(len(raw))for t in TOK if raw.startswith(t,i)]
 matched=int(marks==allmarks)
 n=len(raw);b=cnt['daiin'];q=math.comb
 inv=[H,E,gaps,[cnt[t]for t in TOK],fp(marks),matched,[q(15,8),q(b,4)*q(15-b,4)],len(set(permutations(gaps[1:-1]))),len(orbit(n,marks))]
 return (n,marks,gaps),inv
def spaces(n,marks):
 # End candidates are half-open; unselected candidates remain in the free text.
 x=np.array(marks,dtype=np.int64)
 return np.array([x[:,0],x[:,1],x[:,2],np.full(len(x),n)])
def measurements(n,marks,picks):
 start,end,perfect,span=spaces(n,marks)
 out=np.empty((len(picks),picks.shape[1]+1),dtype=np.int64)
 out[:,0]=start[picks[:,0]]
 out[:,-1]=n-end[picks[:,-1]]
 out[:,1:-1]=start[picks[:,1:]]-end[picks[:,:-1]]
 assert np.all(out>=0) and np.all(out.sum(1)+(end-start)[picks].sum(1)==n)
 return out,perfect[picks].sum(1)
def costs(e):
 a=np.abs(e)
 return np.stack(((e*e).sum(-1),a.sum(-1),a.max(-1)),axis=-1)
def checks(d,z):
 a=np.abs(d)
 eq7=d[:,0]==-7
 eq9=d[:,1:]==9
 eq46=z[:,1:]==46
 def one(flag,limit):
  avoid=np.sum(~limit,axis=1)
  return np.any(flag & ((avoid[:,None]-(~limit))==0),axis=1)
 strict=a[:,1:]<5
 return [int(x.sum())for x in [
   a.max(1)<5,(a>=5).sum(1)<=2,eq7&one(eq9,strict),eq7&one(eq9&eq46,strict),
   eq7&one(eq9,a[:,1:]<=5),eq7&one(eq46,strict)]]
def run(n,marks,gaps,exact=4):
 # Points are small; no floating-point scoring.
 assert n<=10000 and len(gaps)<=50 and max(gaps)<=10000
 k=len(gaps)-1
 picks=np.array(list(combinations(range(len(marks)),k)),dtype=np.int64)
 z,c=measurements(n,marks,picks)
 mask=c==exact
 assert mask.any()
 target=np.array(gaps,dtype=np.int64)*5
 d=z-target
 v=costs(d)
 def make_tab(mask):
  V=v[mask];r=V.min(0)
  return [np.stack((r,(V==r).sum(0)),axis=1).tolist(),checks(d[mask],z[mask]),fp(d[mask].tolist())]
 result={'A':make_tab(slice(None)),'B':make_tab(mask)}
 pp=sorted(set(permutations(gaps[1:-1])))
 P={'A':[],'B':[]};R={'A':[],'B':[]}
 for i in range(0,len(pp),8):
  ab=np.array([[gaps[0],*a,gaps[-1]]for a in pp[i:i+8]],dtype=np.int64)*5
  scores=costs(z[None,:,:]-ab[:,None,:])
  P['A'].extend(scores.min(1).tolist())
  P['B'].extend(scores[:,mask,:].min(1).tolist())
 for rot in orbit(n,marks):
  p,curr=measurements(n,rot,picks)
  v2=costs(p-target)
  R['A'].append(v2.min(0).tolist())
  R['B'].append(v2[curr==exact].min(0).tolist())
 for b,row in result.items():
  minima=[i[0]for i in row[0]]
  assert P[b][pp.index(tuple(gaps[1:-1]))]==R[b][0]==minima
  row.extend([fp(P[b]),fp(R[b])])
  for tab in (P[b],R[b]):
   A=np.array(tab,dtype=np.int64)
   row.append(np.stack([(A<minima).sum(0),(A==minima).sum(0),(A>minima).sum(0)],axis=1).tolist())
 return result
def toys():
 # Independent token-board enumeration with literal rotation, inclusive slots,
 # accumulated free letters, variable-width candidates and repeated gaps.
 cases=0
 for pieces in [([1,1,0,2,1,0,3],[2,4,1,3,1,2]),
                ([0,2,2,0,0,3,1],[1,2,2,1,4,3]),
                ([1]*7,[2]*6)]:
  free,w=pieces
  board=[];marks=[]
  for j,l in enumerate(w):
   board.extend([-1]*free[j])
   i=len(board);board.extend([j]*l);marks.append((i,i+l,j%2))
  board.extend([-1]*free[-1])
  n=len(board)
  rot=[board[r:]+board[:r]for r in range(n)if board[r]==-1 or board[r-1]!=board[r]]
  for gaps in [[1,2,1,1,0],[0,1,1,1,1]]:
   P=sorted(set(permutations(gaps[1:-1])))
   ans=run(n,marks,gaps,2)
   for b in 'AB':
    def slow(y,h,orig=False):
     curr=list(dict.fromkeys(i for i in y if i!=-1))
     allv=[];diff=[]
     for pick in combinations(curr,len(h)-1):
      if b=='B' and sum(i%2 for i in pick)!=2:continue
      t=[0];prior=None
      for value in y:
       if value in pick:
        if prior!=value:t.append(0)
       else:t[-1]+=1
       prior=value
      d=[i-5*j for i,j in zip(t,h)]
      diff.append(d)
      allv.append((sum(i*i for i in d),sum(map(abs,d)),max(map(abs,d))))
     if orig:
      assert fp(diff)==ans[b][2]
      assert [[min(x),x.count(min(x))]for x in zip(*allv)]==ans[b][0]
     return list(map(min,zip(*allv)))
    slow(board,gaps,True)
    assert fp([slow(board,[gaps[0],*p,gaps[-1]])for p in P])==ans[b][3]
    assert fp([slow(y,gaps)for y in rot])==ans[b][4]
    cases+=1
 d=np.array([[0,0,3],[-7,9,2],[-7,9,5],[-7,2,11],[-7,9,7]])
 assert checks(d,d+[15,35,35])==[1,3,1,0,2,1]
 return cases

def check(p,s):
 assert fp(p)=='98652e1c00c25f1ddd1d571ecb762e68ffd68ea917b48c82cc9ca253da6412d8' and fp(s)=='4d6eab68abafebfb8ac7e035cd1e01f3429cd659801283843fbb0d462aab98a8'
 assert p[:2]==[H,E] and p[5]==1
 assert sum(p[2])+8==72
 assert p[6]==[math.comb(15,8),math.comb(5,4)*math.comb(10,4)]
 assert p[7]==len(set(permutations(p[2][1:-1])))
 assert p[8]==361-sum(v*(len(t)-1)for v,t in zip(p[3],TOK))
 for tag in 'AB':
  minima,counts,sd,sp,sr,a,b=s[tag]
  assert [x for x,n in minima]==[106,20,7]
  assert all(len(d)==64 for d in [sd,sp,sr])
  assert len(counts)==6 and counts[2]==counts[3]==counts[4]==0
  assert all(sum(row)==p[7]and row[1]>=1 for row in a)
  assert all(sum(row)==p[8]and row[1]>=1 for row in b)
 assert (46-9)%5!=0
 assert sum([8,100,15,22,34,20,43,23,52])+39==356
 assert sum([8,105,11,15,46,19,43,25,51])+39==362
def main():
 assert toys()==12
 if sys.argv[1:]==['--toys']:
  print('Token board, cut, objective, event and permutation checks passed.');return
 p,s=map(json.loads,Path(__file__).with_name('expected.jsonl').read_bytes().splitlines())
 check(p,s)
 if sys.argv[1:]==['--aggregates']:
  print('Stored source, count and rank checks passed.');return
 assert len(sys.argv)==2,'Supply two lines in one authorized local UTF-8 file.'
 h,row=(v.strip() for v in Path(sys.argv[1]).read_text(encoding='utf-8').splitlines()if v.strip())
 obj,p0=parse(h,row)
 assert p0==p and parse(h,row)==(obj,p)
 assert run(*obj)==s
 print('Full search, permutations and cuts agree.')
if __name__=='__main__':main()
