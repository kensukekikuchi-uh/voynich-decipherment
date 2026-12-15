from align import field,safe,D,np,sha,sys,json
from scipy.ndimage import map_coordinates
def evaluate(row):
 A=np.asarray(row['fit']['A'])
 a,ar=field(row['a'],row['mode']);b,av=field(row['b'],row['mode'])
 H,W=a.shape;h,w=b.shape
 for xs,ys in [(15,3)]:
  yv,xv=np.mgrid[-ys:ys+1,-xs:xs+1];xv=xv.ravel();yv=yv.ravel()
  n=[(x,y+23)for x in range(72,W-72,46)for y in range(72,H-72-46,46)]
  t=[]
  for x,y in n:
   rx=x+xv;ry=y+yv
   if not np.all(safe(rx,ry,ar)):continue
   bx,by=A@np.stack([np.ones_like(rx),rx,ry])
   shifts=(0,-30,30)
   if min(bx)<1 or max(bx)>w-2 or min(by)<31 or max(by)>h-32:continue
   if not all(np.all(safe(bx,by+d,av))for d in shifts):continue
   ref=a[ry,rx];corr=[np.corrcoef(ref,map_coordinates(b,[by+d,bx],order=1))[0,1]for d in shifts]
   if np.isfinite(corr).all():t.append(corr)
  if len(t)==0:return [0,None,None,None]
  return [len(t),*np.round(np.mean(np.array(t),axis=0),5).tolist()]
def main():
 assert sha((D/'alignment-audit-plan.md').read_bytes())=='65dc903da6b0823188926faf400249a15450fb9d26726ce1ad29ceee060460e7'
 out=[]
 for row in json.loads((D/'registration.json').read_text()):
  if 'A'not in row['fit']:continue
  u=[row['a'],row['mode'],row['orientation'],*evaluate(row)]
  print(*u);out.append(u)
 path=D/'stripes.json';s=json.dumps(out,sort_keys=True,indent=1)+'\n'
 if '--make'in sys.argv:path.write_text(s)
 else:assert s==path.read_text()
if __name__=='__main__':main()
