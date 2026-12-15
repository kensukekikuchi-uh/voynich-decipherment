"""Post-inspection diagnostic only: hold registration fixed. Distance from centers of ring-like spots to strong verso ink; NOT arc-to-arc distance or a detection test."""
import json
from register import *
from scipy.ndimage import label
p=json.load(open('registration.json'))
b=np.asarray(Image.open(path('f2v')))[:,::-1,0].astype(np.float32)
D=gauss(b,9)-gauss(b,1)
res={}
for k in ('red','green','blue'):
 E=np.array(p[k]['parameters']);marks=[]
 for x,y in [(1950,2233),(2026,2201),(2058,2198)]:
  U,V=project(x,y,E);i,j=int(U),int(V);a=b[j-90:j+91,i-90:i+91];d=D[j-90:j+91,i-90:i+91]
  row={'recto':[x,y],'verso':[round(2770-U,1),round(V,1)]}
  links,K=label((a<170)&(d>25),np.ones((3,3)))
  for area in (1,20,50):
   Y,X=np.where((links!=0)&(np.bincount(links.ravel())[links]>=area))
   row[f'area{area}']=round(np.min(np.hypot(X-90+i-U,Y-90+j-V)),1) if len(Y) else None
  marks.append(row)
 res[k]=marks
 print(k,marks)
f=Path('distances.json');s=json.dumps(res,indent=1,sort_keys=True)+'\n'
if f.exists():assert f.read_text()==s
else:f.write_text(s)
