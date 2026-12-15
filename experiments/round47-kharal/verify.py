from pathlib import Path
from subprocess import run
from random import Random
from itertools import combinations
import re,sys,hashlib
folder=Path(sys.argv[1])
def naive(A,B,C):
 count=width=0
 def match(s,t):
  return all(x==y or x=='?' for x,y in zip(s,t))
 for pos in combinations(range(len(C)+1),8):
  x1,x2,x3,x4,x5,x6,x7=[C[u:v] for u,v in zip(pos,pos[1:])]
  sb=x6+x3+x7+x4
  if sb not in B[2:-1]: continue
  mid=x5+x1+x7
  first = next((i+len(x2) for i in range(len(A)-len(x2)+1) if match(A[i:i+len(x2)],x2)),len(A)+1)
  last = next((i for i in range(len(A)-len(x6),-1,-1) if match(A[i:i+len(x6)],x6)),-1)
  if any(match(A[i:i+len(mid)],mid) for i in range(first+1,last-len(mid))):
   count+=1
   width=max(width,pos[-1]-pos[0])
 return count,width
def case(r):
 return tuple(''.join(r.choice((('a','b','?') if j==0 else ('a','b'))) for _ in range(r.randrange(7,17))) for j in range(3))
r=Random(91517)
examples=[case(r) for _ in range(53)]
examples+=[('a'*10,'a'*10,'a'*n) for n in range(7,16)]
rows=run([folder/'check'],input=''.join(' '.join(row)+'\n' for row in examples),text=True,capture_output=True,check=True).stdout.splitlines()
for ex,out in zip(examples,rows,strict=True):
 assert tuple(map(int,out.split()[:2]))==naive(*ex),(ex,out,naive(*ex))
print('reference brute agrees,',len(examples),'small cases including wildcard, homogenous and disjoint inputs',flush=True)
p=Path('voynich-decipherment/calendar/IT2a-n.txt')
s=p.read_text()
inputs=[]
for f in ['f1r','f34v','f88v']:
 ls=[re.sub(r'<[^>]*>','',l.split('>',1)[1]) for l in s.splitlines() if l.startswith('<'+f+'.')]
 inputs.append(''.join(re.findall('[a-z?]',''.join(ls))))
assert list(map(len,inputs))==[998,589,815] and [k.count('?') for k in inputs]==[12,0,0]
print('inputs',[(len(x),hashlib.sha256(x.encode()).hexdigest()) for x in inputs],flush=True)
output=run([folder/'check'],input=' '.join(inputs)+'\n',text=True,capture_output=True,check=True).stdout.strip()
print(output,flush=True)
ends=list(map(int,output.split()[3:]))
if max(ends):
 print([inputs[2][a:b] for a,b in zip(ends,ends[1:])])
