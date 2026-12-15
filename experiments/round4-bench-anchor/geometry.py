from rows import first
from pathlib import Path
from statistics import median
from math import dist
import json
def method(coords,marks):
 ds=sorted((dist(coords,p),i+1) for i,p in enumerate(marks))
 return dict(winner=ds[0][1],margin=round(ds[1][0]-ds[0][0],2),distance=round(ds[0][0],2))
def score(r,fig,excluded=(),note=''):
 labels=r['positions']
 assert list(labels.values())==sorted(labels.values(),key=lambda a:a[0]+a[2])
 assert len(labels)==len(fig)
 h=median(b[3]-b[1] for b in labels.values())
 rr=[]
 for i,(site,(x0,y0,x1,y1)) in enumerate(labels.items()):
  ctr=[(x0+x1)/2,(y0+y1)/2]
  ax=method([ctr[0]],[[(a+c)/2] for a,b,c,d,u,v in fig])
  point=method(ctr,[(u,v) for a,b,c,d,u,v in fig])
  qualifies=site not in excluded and ax['winner']==point['winner']==i+1 and min(ax['margin'],point['margin'])>=h
  rr.append(dict(ordinal=i+1,site=site,center=ctr,horizontal=ax,attachment=point,eligible=qualifies))
 return dict(source=r,limits_and_join_xy=fig,height=h,contrasts=rr,notes=note)
def check(log,name):
 out=Path(name+'.json')
 s=json.dumps(log,indent=1,ensure_ascii=False)+'\n'
 if not out.exists():out.write_text(s)
 else:assert s==out.read_text()
 for g in log['contrasts']:print(g)
def one():
 # Four separate stems and roots, none of the Lf shows a connector. X and Y relative to region, visible extents only.
 return score(first(),[(598,154,1016,852,718,463),(897,157,1424,811,1124,449),(1251,184,1894,819,1550,472),(1500,225,2558,852,2152,454)],
 note='The 255,200 preview clipped the shoots and was superseded by y=0 before marking. Visible bounds in masked crop: bottom tips of 1 and 4 may project into the P0 text box. The isolated Lc left of plant 1 extends left of own data box but is not Lf. Nothing visible between Lf and plants is an unambiguous callout. Plant 4 combines a long lateral root below #3 and a recurved stem ending near the right edge.')
if __name__=='__main__':check(one(),'first')
