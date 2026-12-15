from witnesses import *
import numpy as np
def total(ax):
 s=ax.shape
 c=np.meshgrid(*([np.arange(22)]*4),indexing='ij',sparse=True)
 legal=np.ones(s,dtype=bool)
 for x,y in itertools.combinations(c,2):legal&=x!=y
 count=ax[legal];assert count.size==175560
 m=int(count.max());arg=tuple(int(y)+1 for y in np.argwhere(legal&(ax==m))[0])
 return {'upper':m,'maximizers':int((count==m).sum()),'first':arg,'hist':np.bincount(count).tolist()}
def verify_one(sets,z):
 picked=0
 for t in sets:
  candidates=t['candidates'];idx=t['source']
  pair=[(idx.index(x),y)for x,y in zip(chosen,z['first'])if x in idx]
  if any(all(c[u]==v for u,v in pair)for c in candidates):picked+=1
 assert picked==z['upper']
def main():
 cases=build()
 d={}
 for tag,sets in cases.items():
  layers=np.zeros((2,2)+(22,)*4,dtype=np.int16)
  for t in sets:
   ix=t['source'];axis=[ix.index(x)if x in ix else None for x in chosen];q=layers[int(t['face']=='v'),t['selected']]
   values={tuple(c[j]-1 for j in axis if j is not None)for c in t['candidates']}
   for val in values:
    v=iter(val);subs=tuple(slice(None)if j is None else next(v)for j in axis)
    q[subs]+=1
  z={}
  for typ,arr,scope in [('both',layers.sum((0,1)),sets),('r',layers[0].sum(0),[t for t in sets if t['face']=='r']),('v',layers[1].sum(0),[t for t in sets if t['face']=='v']),('matched',layers[:,1].sum(0),[t for t in sets if t['selected']])]:
   z[typ]=total(arr);verify_one(scope,z[typ])
  d[tag]=z;print(tag,[(k,z[k]['upper'],z[k]['maximizers'])for k in z])
 save('project.json',d)
if __name__=='__main__':main()
