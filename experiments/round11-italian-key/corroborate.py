"""File checks, replication by row totals, and three non-blind illustrative checks from Yale. No rescoring."""
from pathlib import Path
import hashlib,json,collections,itertools,os,sys
from urllib.request import urlopen,Request
from math import comb,isclose
from fractions import Fraction
from PIL import Image
H=Path(__file__).resolve().parent;D=Path(os.getenv('VOY_MARG_DATA',H/'inputs'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def check():
 d=json.loads((H/'tests.json').read_text())
 limits=json.loads((H/'limits.json').read_text())
 for s,o in d['sources'].items():
  assert len(o['rows'])==102
  for half,ms in o['splits'].items():
   rs=[r for r in o['rows'] if half=='all' or r['half']==half]
   assert ms['n']==len(rs) and ms['native_tokens']==sum(r['n'] for r in rs)
   for x,y in (('F','f'),('F','f2'),('L','l'),('L','l2'),('F_control','f')):
    data=collections.defaultdict(list)
    for r in rs:
     if r['n'] and r[y] in ['Y','N']:data[(r['language'],r['tercile'])].append((int(bool(r[x])),int(r[y]=='Y')))
    dist=[Fraction(1)];obs=0
    for z in data.values():
     n=len(z);N=sum(a for a,b in z);K=sum(b for a,b in z);obs+=sum(a*b for a,b in z)
     pm=[Fraction(comb(N,i)*comb(n-N,K-i),comb(n,K)) for i in range(min(N,K)+1)]
     w=[Fraction(0)]*(len(pm)+len(dist)-1)
     for i,p in enumerate(pm):
      for j,q in enumerate(dist):w[i+j]+=p*q
     dist=w
    assert sum(dist)==1
    t=ms['tests'][x][y]
    assert t['joint'][0]==obs and isclose(sum(dist[obs:]),t['stratified_exact_gt_eq'],abs_tol=1e-12)
    if s=='ZL' and x+y in limits[half]:assert isclose(dist[-1],limits[half][x+y]['attainable_min_p'],abs_tol=1e-12)
 print("Checked 60 exact tails and 12 attainable minima using integers.")
def fetch():
 D.mkdir(exist_ok=True,parents=True)
 tx=json.loads((H/'transcription_sources.json').read_text())
 for s,t in tx.items():
  f=t['source'];fp=next((a/f for a in (D,H.parent,H.parent/'structure') if (a/f).is_file()),D/f)
  if not fp.exists():fp.write_bytes(urlopen('https://www.voynich.nu/data/'+f,timeout=60).read())
  assert sha(fp)==t['sha256']
 m=H.parent/'calendar'/'yale-manifest.json'
 m.parent.mkdir(exist_ok=True)
 if not m.exists():m.write_bytes(urlopen('https://collections.library.yale.edu/manifests/2002046',timeout=60).read())
 assert sha(m)=='317d58fd9ea90392a83d9858a91eada3d0b41416a3c835857dc0154bd123a309'
 # photos.py expects the original ZL at the collection root.
 if not (H.parent/'ZL3b-n.txt').exists():(H.parent/'ZL3b-n.txt').write_bytes((D/'ZL3b-n.txt').read_bytes())
def illustrate():
 # Only the page, crop and source are fixed here. No inference from this automated locator.
 examples={'r11-3r-web':('1006080/735,1950,475,140','0cca26f0d9f0f0b5f152494a710432df84574a683910b0f26701f063eb2e72c0'),
 'r11-4v-web':('1006083/686,696,442,164','be36361990073d992ee26a6a3300378c0e2241a3832b7790d2746b8bfac692a1'),
 'r11-8r-web1':('1006090/1828,1250,312,185','bdad21e9152670a529237167027c426b7b4243d2db5864b2eca9b987ebab207b'),
 'r11-8r-web2':('1006090/1828,1855,312,170','9f4f85851395a5bdac7aed8a24496b87d62b07b378c16990b25bd3ec70e54899')}
 D.mkdir(exist_ok=True,parents=True)
 for fn,(ident,h) in examples.items():
  fp=D/(fn+'.jpg')
  if not fp.exists():fp.write_bytes(urlopen('https://collections.library.yale.edu/iiif/2/'+ident+'/full/0/default.jpg',timeout=45).read())
  assert sha(fp)==h
  w,height=map(int,ident.split(',')[-2:])
  assert Image.open(fp).size==(w,height)
  print(fn,sha(fp),w,height)
if __name__=='__main__':
 if '--fetch' in sys.argv:fetch()
 if '--plates' in sys.argv:illustrate()
 if '--check' in sys.argv or len(sys.argv)==1:check()

