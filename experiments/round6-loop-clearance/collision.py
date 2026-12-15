"""One fixed donor per hand. No optimization against test sites."""
import geometry as G
import numpy as np
import json,collections,itertools,math,sys
from scipy.ndimage import distance_transform_edt as edt,label
D=G.HERE
def donors():
 out={}
 for s,z in G.sources(True):
  if s['site']!=G.DONOR[s['group']]:continue
  x,p,raw=z;A=G.register(x);lo=x.min(1)-3;size=x.max(1)+4-lo
  ink=np.zeros(size,dtype=bool)
  ink[tuple(x-lo[:,None])]=1
  out[s['group']]=A,ink,lo
 assert len(out)==2
 return out
def distance(mask,other):
 assert other.any()
 return float(edt(~mask)[other].min()) if mask.any()else 999.
def measure(s,z,donor):
 x,prev,raw=z
 A=G.register(x);a,b,g,m,p=A
 src,pattern,offset=donor
 ratio=g/src[2]
 if ratio<.68 or ratio>1.36 or not .60<=p/(ratio*src[4])<=1.65:raise G.Unclear('scale')
 half=int(np.ceil(3.5*g))
 origin=np.rint([a,b]).astype(int)-half
 end=origin+2*half+1
 if min(origin)<0 or (end>raw.shape[::-1]).any():raise G.Unclear('edge')
 region=raw[origin[1]:end[1],origin[0]:end[0]].T
 maskdim=region.shape
 xy=np.indices(maskdim).reshape((2,-1))+origin[:,None]
 xy0=G.local(xy,A);u,v=xy0
 rxy=np.rint(G.globalxy(xy0,src)).astype(int)-offset[:,None]
 select=((rxy>=0)&(rxy<np.array(pattern.shape)[:,None])).all(0)&(u>=-1.5)&(u<=.17)&(v>=-1.5)&(v<=.23)
 mapped=np.zeros(len(u),bool);mapped[select]=pattern[tuple(rxy[:,select])]
 projection=mapped.reshape(maskdim)
 if mapped.sum()<50 or u[mapped].min()>-.70 or v[mapped].min()>-.50:raise G.Unclear('donor')
 def at(t):
  mask=np.zeros(maskdim,bool)
  pts=t-origin[:,None]
  use=((pts>=0)&(pts<np.array(maskdim)[:,None])).all(0)
  mask[tuple(pts[:,use])]=1
  return mask
 current=at(x);before=at(prev)
 if before.sum()<90:raise G.Unclear('prevOut')
 lum=float(np.percentile(region,86));med=float(np.median(region[current]))
 if lum-med<26:raise G.Unclear('contrast')
 foreground=region<lum-.45*(lum-med)
 if foreground[current].mean()<.44 or foreground[before].mean()<.30:raise G.Unclear('poorRegistration')
 # Check bridge anchor and attachment to the upper end without requiring identical pen paths.
 occupied=edt(~current)
 bot=(((abs(u)<.22)&(abs(v)<.18))&mapped).reshape(maskdim)
 top=(((abs(u)<.22)&(v<-.28)&(v>=-1.15))&mapped).reshape(maskdim)
 if not top.any()or not bot.any()or occupied[top].min()>.35*p or occupied[bot].min()>.35*p:raise G.Unclear('attachment')
 extra=(mapped&(u*g<-.90*p)).reshape(maskdim)
 if extra.sum()<25:raise G.Unclear('extraSize')
 prevDist=distance(before,projection)/p
 rawDist=distance((occupied>.25*p)&foreground,projection)/p
 # Strict on k: directly use even unowned pixels, including ink of the k itself.
 bareDist=distance(foreground,extra)/p
 rawDarkDist=distance((occupied>.25*p)&(region<lum-.30*(lum-med)),projection)/p
 # Artificial pen-width vertical strokes: one centered in expected overhang region and one well below.
 plant=((abs(u+0.83)*g<=.5*p)&(v>=-1.05)&(v<=.12)).reshape(maskdim)
 off=((abs(u+0.83)*g<=.5*p)&(v>=1.25)&(v<=2.42)).reshape(maskdim)
 def test(obstruction):
  return distance(((foreground|obstruction)&(occupied>.25*p)),projection)/p>.125
 # Direct no-contact tests:
 pm=prevDist>.50;rm=rawDist>.125;bm=bareDist>.25
 q=int(round(a-2.6*g));r=int(round(b-2*g));w=int(round(4.9*g));h=int(round(4.9*g))
 s.update(reg=[round(float(f),4)for f in A],scale=round(float(ratio),4),
          projectedPixels=int(projection.sum()),addedArmPixels=int(extra.sum()),
          prevDistance=round(prevDist,5),allDistance=round(rawDist,5),bareDistance=round(bareDist,5),
          clearPrevious=pm,clearAll=rm,bareArmOK=bm,
          passJoint=pm and rm and (s['code'][-1]=='t' or bm),strictAll=rawDist>.50,rawDark=rawDarkDist>.125,penFull=prevDist>1.0 and rawDist>1.0,
          blockedWhenPlanted=not test(plant),clearWhenDisplaced=test(off),
          crop=[q,r,w,h],source=s['url'].replace('/full/full/',f'/{q},{r},{w},{h}/full/'))
 return s
def summarize(rows):
 used=[r for r in rows if 'reject' not in r]
 attrs=('clearPrevious','clearAll','bareArmOK','passJoint','strictAll','rawDark','penFull','blockedWhenPlanted','clearWhenDisplaced')
 avail=[r for r in used if r['clearAll']]
 return dict(total=len(rows),accepted=len(used),reject=dict(collections.Counter(r['reject']for r in rows if 'reject'in r)),
   leaves=len(set(r['leaf']for r in used)),metrics={key:sum(int(r[key])for r in used)for key in attrs},
   passLeaves=len(set(r['leaf']for r in used if r['passJoint'])),
   plantBase=len(avail),plantBlocked=sum(int(r['blockedWhenPlanted'])for r in avail),
   plantOffsetClear=sum(int(r['clearWhenDisplaced'])for r in avail))
def analyze(calibrate=False):
 refs=donors()
 bundle=[]
 for s,z in G.sources(calibrate):
  if z is not None:
   try:s=measure(s,z,refs[s['group']])
   except G.Unclear as e:s['reject']=str(e)
  bundle.append(s)
 results={}
 for tag in G.TRAIN:
  pack=[r for r in bundle if r['group']==tag]
  res=results[tag]={}
  for code in (['ot']if calibrate else ['lt','ot','ok','lk']):
   w=res[code]=summarize([r for r in pack if r['code']==code])
   print(tag,code,w,flush=True)
  if calibrate:continue
  groups=collections.defaultdict(lambda:collections.defaultdict(list))
  for s in pack:
   if s['code'][-1]!='k'or 'reject'in s:continue
   groups[json.dumps(s['cell'])][s['code']].append(s)
  cells=[]
  for key,h in groups.items():
   if not h['lk']or not h['ok']:continue
   # Keep first paired occurrences by locus order. Never choose by score.
   left=h['lk'][0];right=h['ok'][0]
   cells.append(dict(left=left['site'],right=right['site'],p1=left['passJoint'],p2=right['passJoint']))
  res['paired']=dict(n=len(cells),match=dict(collections.Counter(str(int(r['p1']))+str(int(r['p2']))for r in cells)),sites=cells)
  print('paired',len(cells),res['paired']['match'])
  test=[r for r in pack if r['code']=='lk'and 'reject'not in r]
  for k in [False,True]:
   test2=sorted((r for r in test if r['passJoint']==k),key=lambda s:G.sha(('kt-physical-view|'+s['site']).encode()))[:6]
   for r in test2:print('visual',k,r['site'],r['word'],r['source'])
 output={'summary':results,'records':bundle}
 return output
if __name__=='__main__':
 cal='--calibrate'in sys.argv;out=analyze(cal)
 blob=json.dumps(out,sort_keys=True,indent=1,default=lambda x:x.item())+'\n'
 dest=D/('calibration.json'if cal else 'test.json')
 if '--check'in sys.argv:assert dest.read_text()==blob
 else:dest.write_text(blob)
 print('SHA',G.sha(blob.encode()))

