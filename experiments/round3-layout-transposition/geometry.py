"""Build the strip masks and two reversible fixed reading paths, using actual horizontal
coordinates given by Allen, not a fitted word alignment. No score is computed here.
"""
from __future__ import annotations
from pathlib import Path
from collections import Counter,defaultdict
from dataclasses import dataclass
import re,itertools,hashlib,json,os
import numpy as np
D=Path(__file__).resolve().parent
ROOT=Path(os.environ.get('VM_ROOT',D.parent))
Z=ROOT/'ZL3b-n.txt'
XY=ROOT/'round2-units'/'ink_features.npz'
def sha(file):return hashlib.sha256(file.read_bytes()).hexdigest()
def hash_obj(obj):return hashlib.sha256(json.dumps(obj,sort_keys=True).encode()).hexdigest()
def dump(obj,f):return (D/f).write_text(json.dumps(obj,indent=2)+'\n')
assert sha(Z)=='bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc'
assert sha(XY)=='29ed5e2c3d9064f05d46586a609f4b20d216505f11242557b7d097e007c83ed7'
@dataclass(frozen=True)
class Strip:
    section:str
    sheet:str
    page:str
    row:int
    # First the upper line then the lower. A token is (line-relative ordinal, literal EVA, twice its estimated midpoint).
    a:tuple
    b:tuple
    complete:bool
    @property
    def words(self):return tuple(v[1]for v in self.a+self.b)
    @property
    def zig(self):return sorted(range(len(self.words)),key=lambda j:((self.a+self.b)[j][2],j))
    def layout(self):
        return (self.section,self.sheet,self.page,self.row,self.complete,
            [(p,len(w),x)for p,w,x in self.a],[(p,len(w),x)for p,w,x in self.b],self.zig)
def readpositions():
    p=np.load(XY,allow_pickle=False)['points']
    # Each boundary carries identities and horizontal centers for the two adjacent letters.
    pos=defaultdict(dict)
    for pg,i,k,j,pair,x,y,kind in p[['page','no','word','j','pair','xc','xd','zl']].tolist():
        z=pos[pg,i,k]
        if j in z:assert z[j]==(pair[0],x)
        z[j]=(pair[0],x)
        if kind==0:
            if j+1 in z:assert z[j+1]==(pair[1],y)
            z[j+1]=(pair[1],y)
    return pos
def best_run(pg,row,txt,points):
    if '<->' in txt or '<~>'in txt:return (),False
    content=re.sub(r'<[^>]+>','',txt).strip().split('.')
    pieces=[];run=[]
    for k,s in enumerate(content[1:-1],2):
        pos=points[pg,row,k]
        u=pos.get(0);v=pos.get(len(s)-1)
        if re.fullmatch('[a-z]+',s) and u and v and u[0]==s[0] and v[0]==s[-1] and v[1]>=u[1]:
            x=u[1]+v[1]
            if run and x<=run[-1][2]:return (),False
            run.append((k,s,x))
        else:
            pieces.append(run);run=[]
    pieces.append(run)
    r=tuple(max(pieces,key=len))
    return r,len(r)==len(content)-2
def strips():
    xy=readpositions();stats=defaultdict(Counter);out=[];prev=None
    for line in Z.read_text('latin-1').splitlines():
        h=re.match(r'^<([^,.>]+)>',line)
        if h:
            prev=None
            z=dict(re.findall(r'\$(\w)=([^ >]+)',line));q=z['Q']
            sec='H' if q in 'ABCDEFGH'and z.get('I')=='H'else 'B'if q=='M'and z.get('I')=='B'else 'S'if q=='T'and z.get('I')=='S'else None
            group=q+'/'+z['B']
            continue
        m=re.match(r'^<([^.>]+)\.(\d+),(.)(..)>[ \t]*(.*)',line)
        if not m:continue
        pg,i,flag,kind,txt=m.groups();i=int(i)
        if kind!='P0'or sec is None:prev=None;continue
        if not(prev and prev[0]==i-1 and flag=='+' and '<$>'not in prev[1] and '<%>'not in txt):
            prev=(i,txt);continue
        j,upper=prev;prev=None
        stats[sec]['pairs']+=1
        a,c=best_run(pg,j,upper,xy);b,d=best_run(pg,i,txt,xy)
        if min(len(a),len(b))<3:continue
        stats[sec]['long_enough']+=1
        r=Strip(sec,group,pg,j,a,b,c and d)
        path=r.zig;switches=sum((t<len(a))!=(s<len(a))for t,s in zip(path,path[1:]))
        if switches<3:continue
        stats[sec]['strips']+=1;stats[sec]['slots']+=len(r.words)
        stats[sec]['complete']+=int(r.complete);stats[sec]['switches']+=switches
        out.append(r)
    return out,stats
if __name__=='__main__':
    rows,stats=strips()
    layout=[r.layout()for r in rows]
    for sec,x in stats.items():
        x['sheets']=len({r.sheet for r in rows if r.section==sec})
        x['pages']=len({r.page for r in rows if r.section==sec})
        print(sec,x)
    data=dict(counts=stats,layout=layout,geometry_hash=hash_obj(layout))
    dump(data,'geometry.json');print(sha(D/'geometry.json'))
