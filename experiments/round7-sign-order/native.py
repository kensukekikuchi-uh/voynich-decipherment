"""Anchor-only, no hypothesis matching in other slots."""
from census import trans
from controls import emit,solutions
from fetch import Path,Image,path,sha,json
from scipy.ndimage import map_coordinates
import numpy as np
A=[-4.3,91.,180.,261.6]
B=[42.2,132.7,217.7,299.9]
ColumnY=[365,436,490,548,625,678,740,787,865,915,990,1067,1134,1235,1309,1385,1446,1531,1610,1673,1732,1802,1874,1940,2002,2074,2130,2179,2234,2304,2386,2438,2500,2580]
def subset(k):
 return {l:t for l,s,t in trans(k) if l in ['f57v.3','f66r.24','f66r.38'] or (l.startswith('f66r.') and int(l.split('.')[1]) in range(16,50) and s.endswith('L0'))}
def test():
 z=subset('ZL')
 assert len(z)==1+len(ColumnY)==35 and all(f'f66r.{i}' in z for i in range(16,50))
 r=z['f57v.3'].split('.');assert len(r)==68
 report=dict(photographicColumnCenterY=ColumnY,ringAngles=[A,B])
 align=[]
 for sign in ['@169;','@172;']:
  ix=[j for j,x in enumerate(r) if sign in x]
  assert len(ix)==4 and len({i%17 for i in ix})==1
  jx=[i-16 for i in range(16,50) if sign in z[f'f66r.{i}']]
  assert len(jx)==1
  align.append((ix[0]%17,jx[0]))
  report[sign]=dict(ringDotGroups1=[i+1 for i in ix],forms=[r[i] for i in ix],colOrdinals1=[j+1 for j in jx],colForms=[z[f'f66r.{j+16}'] for j in jx])
 assert align==[(9,8),(16,22)]
 report.update(align0=align,nTested=34,solution=solutions(17,align))
 assert report['solution']==[]
 report['sensitivity']={}
 for k in ['GC','RF','IT','VT']:
  zz=subset(k);rr=zz['f57v.3'].split('.')
  item=dict(f66r24=zz.get('f66r.24'),f66r38=zz.get('f66r.38'),ringDotGroups=len(rr))
  if k in ('GC','RF'):
   # first three turns, same 17-group offsets only. Never add a compensating group.
   item['ring10']=[rr[j] for j in [9,26,43]]
   item['ring17']=[rr[j] for j in [16,33,50]]
   item['unallocatedRemainder']=len(rr)-51
  report['sensitivity'][k]=item
 emit('anchors.json',report);return report
def inspect():
 # Figures are sources, not output. 4 samples from f57v clockwise bands; on right the two f66r signs.
 sd=json.load(open('sources.json'))
 for t in ['f57v','f66r']:assert sha(path(t))==sd[t]['sha256']
 so=np.asarray(Image.open(path('f57v')).convert('RGB'))
 fac=2100/1850
 mats=[]
 for angles in [A,B]:
  cells=[]
  for a in angles:
   th=np.deg2rad(np.linspace(a-3,a+3,154))[None,:]
   rr=np.linspace(904,749,238)[:,None]
   xx=650+fac*(960+.984*rr*np.sin(th));yy=165+fac*(1132-rr*np.cos(th))
   cells.append(np.stack([map_coordinates(so[:,:,j],[yy,xx],order=1) for j in range(3)],axis=-1))
  mats.append(np.hstack(cells))
 pc=Image.open(path('f66r')).convert('RGB')
 img=Image.new('RGB',(948,484),'white');img.paste(Image.fromarray(np.vstack(mats)),(0,0))
 for i,(x,y) in enumerate([(311,865),(340,1874)]):
  img.paste(pc.crop((x-55,y-39,x+55,y+39)).resize((297,210)),(640,14+i*238))
 return img
if __name__=='__main__':print(test())
