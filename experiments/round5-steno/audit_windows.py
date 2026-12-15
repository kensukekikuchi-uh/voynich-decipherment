"""Independent matrix check against the bitset implementation. Same text loader."""
import numpy as np, itertools,collections,sys
import windows as w
import json,os
D=w.D
data=json.loads((D/'windows.json').read_text())
def arrays(sequence):
 unique=sorted(set(sequence));m={x:i for i,x in enumerate(unique)}
 e=np.array([m[x]for x in sequence]);n=len(e)
 a=np.zeros((n+1,len(unique)),dtype=np.uint32)
 a[np.arange(1,n+1),e]=1;np.cumsum(a,axis=0,dtype=a.dtype,out=a)
 for tag,(left,right)in w.masksets.items():
  cols=[]
  for mask in(left,right):
   s=len(mask)
   c=(a[s:]-a[:-s]).astype(np.uint16)
   off=np.arange(c.shape[0])
   for i,x in enumerate(mask):
    if x=='0': c[off,e[off+i]]-=1
   assert np.all(c.sum(1)==mask.count('1'))
   cols.append(c)
  yield tag,cols
def surplus(v,score):
 at=np.flatnonzero(v.sum(1)>score)
 arr={}
 for i in at:
  mask=frozenset(np.flatnonzero(v[i]))
  arr[mask]=(arr.get(mask,(int(i),))[0],int(i))
 return arr
def validate(q,records,isMS):
 verified=0;examined=0
 assert len(q)==records['n']
 for mode,(A,B)in arrays(q):
  a=len(q)+1-len(A);b=len(q)+1-len(B)
  for kind,how in [('once',1),('twice',2)]:
   one=A>=how;two=B>=how;ref=records[mode][kind]
   for order,x,y in [('longFirst',one[:-b],two[a:]),('shortFirst',one[b:],two[:-a])]:
    n=np.count_nonzero(np.logical_and(x,y),axis=1)
    t=ref[order];k=(28 if how==1 else 18)
    assert len(n)==t['n']and t['maximum']==n.max()and t['passes']==np.count_nonzero(n>=k)
    assert t['firstMax']==np.argmax(n)
    arr={str(i):int(v)for i,v in enumerate(np.bincount(n))if v}
    assert arr==t['hist']
    verified+=1
   if isMS:
    r=ref['disjoint'];high=r['maximum']
    i,j=r['exampleStarts']
    assert i+a<=j or j+b<=i
    assert np.count_nonzero(one[i]&two[j])==high
    assert [one.sum(1).max(),two.sum(1).max()]==r['oneSideMax']
    # No candidate pair can do better unless both individual supports exceed the certified value.
    L=surplus(one,high);R=surplus(two,high)
    for (left,(i0,i1)),(right,(j0,j1))in itertools.product(L.items(),R.items()):
     if (i0+a<=j1)or(j0+b<=i1):
      examined+=1
      assert len(left&right)<=high
    verified+=1
 return verified,examined
def run():
 checks=0;qcount=0
 for tag,r in data['vms'].items():
  s,meta=w.check_vm(*tag.split('_'));assert meta==r['inputs']
  for k,q in s.items():
   v,mc=validate(q,r[k],True);checks+=v;qcount+=mc
 for code,r in data['controls'].items():
  for k,q in w.historical(code).items():
   v,mc=validate(q,r[k],False);checks+=v;qcount+=mc
 print('Independent frequency-matrix cross-check successful:',checks,'histograms or disjoint maxima;',qcount,'potentially stronger disjoint set pairs checked after cardinality bound.')
if __name__=='__main__':run()

