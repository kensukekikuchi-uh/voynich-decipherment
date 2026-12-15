"""Inspection plots only. Displays original image luminance and projected arch contour separately. No source images overwritten."""
import collision as C,json,os,sys,numpy as np,matplotlib
from pathlib import Path
matplotlib.use('Agg')
import matplotlib.pyplot as plt
G=C.G
src=json.loads((C.D/'test.json').read_text())
aux=[r for r in src['records']if r['code']=='lk'and 'reject' not in r]
ur=[]
for tag in ('B2','S3'):
 for status in (False,True):
  ur+=sorted([r for r in aux if r['group']==tag and r['passJoint']==status],key=lambda s:G.sha(('kt-physical-view|'+s['site']).encode()))[:6]
list0=[r for r in aux if r['passJoint']and(r['rawDark']or r['penFull'])]
refs=C.donors()
for nm,trial in [('fixed',ur),('strong',list0)]:
 rows=(len(trial)+3)//4;fig,ax=plt.subplots(rows,8,figsize=(15,rows*2.15),squeeze=False)
 for a in ax.flat:a.axis('off')
 for ix,r in enumerate(trial):
  p=G.INK/'raw'/(r['page']+'.jpg');assert G.sha(p.read_bytes())==r['sha']
  x,y,w,h=r['crop'];mx,my,fw,fh=x-15,y-6,w+30,h+30
  with G.Image.open(p)as raw:a=np.array(raw.crop((mx,my,mx+fw,my+fh)))
  A=np.array(r['reg']);origin=np.array([mx,my])
  U,V=G.local(np.indices((fw,fh)).reshape((2,-1))+origin[:,None],A)
  ref,pattern,off=refs[r['group']]
  xy=np.rint(G.globalxy(np.array([U,V]),ref)).astype(int)-off[:,None]
  sel=((xy>=0)&(xy<np.array(pattern.shape)[:,None])).all(0)&(U>=-1.50)&(U<=.17)&(V>=-1.5)&(V<=.23)
  mapped=np.zeros(len(U),bool);mapped[sel]=pattern[tuple(xy[:,sel])]
  for i in (0,1):
   b=ax.flat[ix*2+i];b.imshow(a);b.set_title(r['site']if i==0 else str(r['passJoint'])+' / '+str(r['allDistance']),fontsize=8)
   if i:b.contour(mapped.reshape((fw,fh)).T,[.5],colors=['#2cddff'],linewidths=.8)
 fig.tight_layout(pad=.3)
 path=Path(os.environ['VM_KT_FIGURES'])/(nm+'.png')
 fig.savefig(path,dpi=105);print(nm,len(trial),G.sha(path.read_bytes()))

