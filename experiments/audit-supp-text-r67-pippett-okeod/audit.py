"""R67 independent structural audit. No claims about language or meanings."""
import argparse,csv,hashlib,itertools,json,re
from collections import Counter, defaultdict
from pathlib import Path
import numpy as np
from PIL import Image
import scipy.ndimage as ndi
FROZEN='135d68d57dd480c704bdfdc349952ede8f14d0adbbd1862a7993231eb16c7f24'
SHAS={
 'zl':'bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc',
 'it':'7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5',
 'raw':'709419c3c6861c216b1746261884e08a38f1b5a2b052ad129e78cdd73697b5e9',
 'geo':'8c87206b331c5f419a0e27c8e078c0e2abe1b77a071f8eba8b430657f1cf0cb4',
 'claim':'008a8610412781514d75fdf6943e30a875d6ae8ec182818e9b719af0f4d62194',
 'old':'22039dcfc0d7eebf3fa8eaefacbc301df03bed2229c454140ce7ba49ecaf2176',
 'print':'82cdf4da0b5490d06e25a5a042c7444dce83b1d8259cb89d27559b74c0edc011',
 'plate':'9200104553e745fb3ffb069a03ec27ee0d2e53b90e154bb6b27fb3216212c264',
}
HERE=Path(__file__).resolve().parent
VALID=re.compile(r'[a-z]+(?:\.[a-z]+)*')
def pin(p,h):
 b=p.read_bytes();assert hashlib.sha256(b).hexdigest()==h,p
 return b
def src(b):
 vals={}
 for s in b.decode('latin1').splitlines():
  if not s.startswith('<f69v.')or 'Ri>'not in s:continue
  L,x=s.split('>',1)
  p,n,tail=re.split(r'[.,]',L)
  assert tail[1:]=='Ri',L
  y=re.sub(r'<![^>]*>','',x).strip()
  vals[int(n)]=(y,y if VALID.fullmatch(y)else None)
 assert sorted(vals)==list(range(4,32))
 return vals
def legacy(b):
 d=defaultdict(dict)
 for s in b.decode('latin1').splitlines():
  m=re.match(r'^<f69v\.L\.(\d+);([HUV])>\s*(.*)$',s)
  if not m:continue
  a=re.sub(r'\{[^}]+\}','',m[3]).strip().removesuffix('=').strip()
  d[m[2]][int(m[1])]=(a,a if VALID.fullmatch(a)else None)
 assert all(sorted(q)==list(range(1,29))for q in d.values())and len(d)==3
 return dict(d)
def syn(d):
 rev=defaultdict(list)
 for locus,(_,value)in d.items():
  if value is not None:rev[value].append(locus)
 return sum(len(x)for x in rev.values()), (len(rev)+sum(x[1] is None for x in d.values())),{k:v for k,v in rev.items()if len(v)>1}
def compare_order(a,b):
 orders=[]
 for j,s in itertools.product(range(28),(1,-1)):
  rr=[(k,4+(j+s*(k-1))%28)for k in range(1,29)]
  comparable=[(k,v)for k,v in rr if a[k][1] is not None and b[v][1] is not None]
  matches=sum(a[k][1]==b[v][1]for k,v in comparable)
  orders.append((matches,len(comparable),4+j,s,rr))
 score=max(a[0]for a in orders)
 good=[(n,d,x)for n,d,x in ((a[2],a[3],a[1])for a in orders if a[0]==score)]
 next_score=max(a[0]for a in orders if a[0]<score)
 return score,good,next_score
def frame(t,m):
 total=0
 for q in (range(len(m)),range(len(m)-1,-1,-1)):
  seq=[m[i]for i in q]
  for j in range(len(seq)):
   chosen=seq[j:]+seq[:j]
   c=defaultdict(set)
   for k,v in zip(t,chosen):
    if k is not None:c[k].add(v)
   total+=all(len(v)==1 for v in c.values())
 return total
def geo(path,loc):
 P=np.array(Image.open(path).convert('RGB').crop((1045,900,2755,2505)),dtype=np.int16)
 red=P[:,:,0];g=P[:,:,1];bl=P[:,:,2]
 h,w=g.shape
 Y,X=np.mgrid[900:900+h,1045:1045+w]
 cx,cy=loc['center_approx']
 grid=[]
 for d1,d2 in itertools.product((-12,0,12),repeat=2):
  ox,oy=cx+d1,cy+d2
  rr=np.hypot(X-ox,Y-oy)
  G=np.deg2rad([r['view_axis_degrees'] for r in loc['rows']])
  assert len(G)==28
  for a,b in ((4,12),(7,13)):
   mask=(g-red>a)&(g-bl>b)&(g<140)&(rr>365)&(rr<615)
   mask=ndi.maximum_filter(ndi.minimum_filter(mask,size=3,mode='constant'),size=3,mode='constant')
   labs,num=ndi.label(mask,np.ones((3,3),dtype=int))
   v=labs.flatten();cnt=np.bincount(v);keep=np.flatnonzero(cnt>350)[1:]
   yy=np.bincount(v,weights=Y.flatten())[keep]/cnt[keep];xx=np.bincount(v,weights=X.flatten())[keep]/cnt[keep]
   th=np.arctan2(yy-oy,xx-ox);radius=np.hypot(xx-ox,yy-oy)
   if len(keep)!=28:
    grid.append((d1,d2,a,b,len(keep),'unassigned'))
    continue
   ds=np.abs(np.angle(np.exp(1j*(G[:,None]-th[None,:]))))
   idx=np.argmin(ds,axis=1)
   if len(set(idx))!=28:
    grid.append((d1,d2,a,b,28,'overlap'))
    continue
   rows=radius[idx]
   sr=np.sort(rows);diff=np.diff(sr);best=np.argmax(diff)
   split=(sr[best]+sr[best+1])/2
   small=[bool(x<split)for x in rows]
   grid.append((d1,d2,a,b,28,round(split,3),sum(small),max(ds[list(range(28)),idx])*180/np.pi,
      [round(float(rows[x-4]),3)for x in (14,18,27)],
      [small[x-4]for x in (14,18,27)]))
 return grid
def tsv(p):
 with p.open() as f:return list(csv.DictReader(f,delimiter='\t'))
def main():
 a=argparse.ArgumentParser();a.add_argument('original',type=Path)
 for k in SHAS:a.add_argument(k,type=Path)
 args=a.parse_args();o=args.original
 sha=pin(o/'SHA256SUMS',FROZEN).decode().splitlines()
 for L in sha:
  h,n=L.split(maxsplit=1);pin(o/n,h)
 b={k:pin(getattr(args,k),h)for k,h in SHAS.items()}
 cla=b['claim']; assert hashlib.sha1(f'blob {len(cla)}\0'.encode()+cla).hexdigest()=='7bb2157aade9ee4b8bcdf13a262259176f9039db'
 assert b'source-order review' in cla and b'f69v.14,@Ri'in cla and b'f69v.18,@Ri'in cla
 print('frozen manifest files',len(sha),'public, coordinate and regenerated sheet pins',len(b))
 ez={k:src(b[k])for k in ('zl','it')}
 L=legacy(b['old'])
 for k,v in ez.items():
  print(k,'strict_n, optimistic_distinct, repeated',syn(v))
 for k,v in sorted(L.items()):
  print('1998 '+k,'strict_n, optimistic_distinct, repeated',syn(v))
  for n,e in ez.items():print('best same source alignment legacy',k,'vs',n,compare_order(v,e))
 print('legacy H,V,U spot',[(k,[v[i][0]for i in (8,12,21)])for k,v in sorted(L.items())])
 gh=json.loads(b['geo']);g=json.loads((o/'geometry.json').read_text())
 G={r['n']:r['band']for r in g['cap_order']}
 derived=geo(args.raw,gh)
 for x in derived:
  if len(x)>7:
   print('cap center and mask',*x[:7],round(x[7],2),x[8],x[9])
  else:print('cap center and unassigned mask',x)
 valid=[x for x in derived if len(x)>7]
 print('cap sensitivity assigned',len(valid),'of',len(derived),'target bands unchanged',sum(x[-1]==[True,True,False] for x in valid), 'balanced 14/14',sum(x[6]==14 for x in valid))
 print('base median body colors',[(r['n'],r['local_body_median_RGB'])for r in g['cap_order']if r['n'] in {14,18,27}])
 p=tsv(HERE/'PRINT_NAMES.tsv')
 h=[r['visible_name_lowercase_SHA256']for r in p]
 assert len(h)==len(set(h))==28
 occ=[r['row']for r in p if r['visible_name_lowercase_SHA256']!=r['OCR_layer_SHA256']]
 print('direct Pingree print names count',len(h),len(set(h)),'PDF OCR differs at',occ)
 hist=tsv(o/'history.tsv')
 for k in ('A','B'):print('indexed '+k+' vs visible names disagree at',[i for i,(x,y)in enumerate(zip(h,hist),1)if x!=y[k+'_lowercase_name_sha256']])
 print('visible roman headings by actual row',[ (r['row'],r['visible_roman_heading_if_examined']) for r in p if r['visible_roman_heading_if_examined']])
 def bands(s):return [None if x is None else (x,G[i])for i,x in enumerate(s,4)]
 for k,v in ez.items():
  y=[r[1]for _,r in sorted(v.items())]
  print(k,'literal frames',(frame(y,h),frame(bands(y),h)))
  u=y.copy();u[27-4]=L['U'][21][1]
  print(k,'old U only in .27, ambiguity as alternative not a repaired input, frames',(frame(u,h),frame(bands(u),h)))
  u[14-4]='TYPE_NOT_ELSEWHERE_1'
  print(k,'two intentionally unrelated distinctions', (frame(u,h),frame(bands(u),h)))
  uu=y.copy();uu[14-4]='TYPE_NOT_ELSEWHERE_1'
  print(k,'synthetic same label across different types only', (frame(uu,h),frame(bands(uu),h)))
 print('same image, previously reported Text reader .14/.18/.27 was 09/04/07. No new votes, no phonetics, no different-leaf validation.')
if __name__=='__main__':main()
