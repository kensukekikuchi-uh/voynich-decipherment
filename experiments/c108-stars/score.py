"""C108-B: score two independent first readings, no attempt to re-generate votes."""
import hashlib,json
def judge(counts):
 out=[];eligible=both=ambig=ambigeq=mainEq=detailEq=r1=r2=0
 for A,B in counts:
  if any(x is None for row in (A,B)for x in row):
   out.append(None);continue
  assert all(type(c)==int and c>=0 for row in (A,B) for c in row)
  p,r,n,u,a=A;P,R,N,U,b=B
  ea=sum(A[:-1]);eb=sum(B[:-1]);both+=1
  mainEq+=ea==eb;detailEq+=A[:-1]==B[:-1]
  r1+=min(r,R)>0;r2+=min(r,R)>=2
  signal=abs(ea-eb)<=1 and min(r,R)>=2
  reference=min(p,P)>=5 and max(r,R)<=1
  assert not (signal and reference)
  eligible+=signal;ambig+=reference
  ambigeq+=ea+a==eb+b
  out.append([ea,eb,ea+a,eb+b,signal,reference])
 return [out,[both,mainEq,detailEq,r1,r2,ambigeq,eligible,ambig],eligible>=2 and ambig>=1]
def verify():
 r=([7,2,0,0,1],[8,2,0,0,0]);s=([4,2,0,0,1],[6,2,0,0,1])
 c=([5,1,0,0,0],[5,0,0,0,1]);d=([3,1,0,0,0],[5,0,0,0,1]);m=([5,None,0,0,0],c[0])
 assert judge([r,r,c,m])[1:]==[[3,0,0,2,2,3,2,1],True]
 assert not any(judge(t)[2]for t in ([r,s,c],[r,r,d],[r,m,c],[r,r]))
 assert judge([r,r,c,[c[0],c[0]]])[1]==[4,1,1,3,2,4,2,2]

from pathlib import Path
assert __debug__
def read(path):
 b=path.read_bytes()
 assert hashlib.sha256(b).hexdigest()=='c0dde0bdff7951a945d4c96137f748c343d1cf89dc7f8db867a250fe2b90090c'
 return json.loads(b)
def main():
 verify()
 g=read(Path(__file__).with_name('aggregate.json'))
 assert len(g['first_readings'])==6
 counts=[];seen=set()
 for (name,oid,w,h,n,sha,a,b),face in zip(g['first_readings'],g['order']):
  assert name=='f'+face and oid not in seen and 0<n<12000000 and 0<w<h
  seen.add(oid)
  assert len(sha)==64 and len(bytes.fromhex(sha))==32
  counts.append([a,b])
 allrows,t,ok=judge(counts)
 assert t==g['totals'] and ok==g['passed']
 for i in (0,1):print([sum(c[i][j]for c in counts)for j in range(5)])
 print('face totals and registered decision:',t,ok)
if __name__=='__main__':main()
