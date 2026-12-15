"""Predeclared geometry screen. Neither transcribed text nor guessed taxa enter."""
from itertools import permutations
from math import lcm, ceil
from pathlib import Path
from operator import itemgetter
from statistics import mean
import json

ROOT=Path(__file__).resolve().parent
codes={}
for fname in ('yale','egerton','sloane'):
    codes.update({k:set(v[0]) for k,v in json.loads((ROOT/(fname+'_codes.json')).read_text()).items()})
windows={
 'V':'V33v V34r V34v V35r V35v V36r V36v V37r V37v',
 'Vfold':'V34v V39r V39v V35r V35v V38r V38v V36r V36v',
 'E':'E36rR E36vL E36vR E37rL E37rR E37vL E37vR E38rL E38rR',
 'S':'S37vR S38rP S38rD S38vL S38vR S39rT S39rB S39vL S39vR',
 'Splants':'S37vL S37vR S38rP S38vL S38vR S39rB S39vL S39vR S40rL',
 # alternative if winged dragon read before main illustrated stalk
 'Sswap':'S37vR S38rD S38rP S38vL S38vR S39rT S39rB S39vL S39vR',
}
traits="ABCDEFGHIJKLMNOPQR"
assert all(ss<=set(traits) for ss in codes.values())
scale=lcm(*range(1,len(traits)+1))
perms=[itemgetter(*(i*8+idx for i,idx in enumerate(order))) for order in permutations(range(8))]
def dist(x,y,drop=''):
    a,b=codes[x]-set(drop),codes[y]-set(drop)
    union=len(a|b)
    return len(a&b)*scale//union if union else 0
def fraction(n): return round(n/scale,6)
def apply(a,b):
    X,Y=windows[a].split(),windows[b].split()
    assert len(X)==len(Y)==9
    ax,ay=X.pop(4),Y.pop(4)
    vals=[dist(x,y) for x in X for y in Y]
    null=sorted(sum(pick(vals)) for pick in perms)
    actual=sum(perms[0](vals))
    tail=sum(t>=actual for t in null)
    p=tail/len(null)
    grid=[vals[i:i+8] for i in range(0,64,8)]
    def placement(k,i):return 1+sum(u>k for u in i)
    diagonal=[]
    mutual=[]
    for i,x in enumerate(X):
        for j,y in enumerate(Y):
            m=grid[i][j]
            row=grid[i]
            col=[r[j] for r in grid]
            if row.count(m)==col.count(m)==1 and m==max(col)==max(row):
                mutual.append([x,y,fraction(m)])
            if i==j:diagonal.append([x,y,fraction(m),placement(m,row),placement(m,col)])
    omit={}
    for f in traits:
        sub=[dist(x,y,f) for x in X for y in Y]
        seen=sum(perms[0](sub))
        omit[f]=round(sum(sum(get(sub))>=seen for get in perms)/len(perms),7)
    return dict(rows=X,columns=Y,
        selected_anchor_excluded=[ax,ay,fraction(dist(ax,ay))],
        ordered=[*diagonal],order_free_unique_mutual_maxima=mutual,
        matrix=[[fraction(t) for t in r] for r in grid],
        observed=fraction(actual/8),null_mean=fraction(mean(null)/8),
        null_q99=fraction(null[ceil(.99*len(null))-1]/8),
        greater_or_equal=tail,permutations=len(null),raw_p=round(p,8),
        bonferroni_two_V_orders=round(min(p*2,1),8) if a.startswith('V') else None,
        omission_raw_p=omit)
if __name__=='__main__':
   result={}
   for a in ('V','Vfold','E'):
     for b in ('E','S','Splants','Sswap'):
        if a==b:continue
        k=a+'-'+b
        r=result[k]=apply(a,b)
        print(k,*(r[t] for t in ('observed','null_mean','null_q99','greater_or_equal','raw_p')),
              'sensitivity',min(r['omission_raw_p'].values()),max(r['omission_raw_p'].values()))
        if b in ('E','S'):print(r['ordered'],r['order_free_unique_mutual_maxima'])
   (ROOT/'order_result.json').write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n')
