"""Rough local contrast/gap comparison, not an automatic word-boundary classifier."""
import itertools,json,os,hashlib
from PIL import Image
from pathlib import Path
f=Path(os.environ['VOY_MARG_DATA'])/'m4496.jpg'
assert hashlib.sha256(f.read_bytes()).hexdigest()=='7aad14a896b53ddc78f3c7239d358389f215654c26fd9db7dfc43329439c1f15'
g=Image.open(f).convert('L')
def gaps(y,t):
 k=555;r=[]
 for bit,run in itertools.groupby(sum(g.getpixel((x,int(y+.047*(x-875))+z))<t for z in range(-26,4))>=2 for x in range(555,1215)):
  n=len(list(run))
  if not bit and n>=10 and (k+n/2>710 and k+n/2<1100):r.append([k,n])
  k+=n
 return r
print(json.dumps({str(k):{t:gaps(y,t)for t in (120,125,130,135)}for k,y in ((7,934),(8,1006))},sort_keys=True,indent=2))
