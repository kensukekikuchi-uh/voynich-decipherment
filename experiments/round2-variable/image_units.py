"""Independent sensitivity suggested by graphic adjacency; deterministic transliteration, NOT sound values.
Do not create joins across confirmed or uncertain separators."""
from tree import *
from subset import robust
CODES={'ch':'C','qo':'Q','sh':'S'}
REV={y:x for x,y in CODES.items()}
def from_atoms(text):return ''.join(REV.get(v,v)for v in text)
def to_atoms(row,onset):
    mark={j for j,v in row.marks}
    comma={j for j,v in row.marks if v==','}
    s=row.raw;n=0;k=0;positions={};output=[]
    while n<len(s):
        positions[n]=k
        eligible=(n==0 or n in mark) and n+2<len(s) and n+2 not in mark
        if onset=='strict' and n in comma:eligible=False
        if s[n:n+2]in CODES and n+1 not in mark and (eligible or not onset or (onset in ("mixed","strict") and s[n:n+2] in ("ch","sh")) ):
            output.append(CODES[s[n:n+2]]);n+=2
        else:
            output.append(s[n]);n+=1
        k+=1
    positions[n]=k
    r=replace(row,raw=''.join(output),marks=tuple((positions[i],c)for i,c in row.marks))
    assert from_atoms(r.render())==row.render()
    return r
def convert(rows,onset=True):return [to_atoms(r,onset)for r in rows]
def p0(rows):
    from cipher import read
    tags={(p,i):t for p,i,t,ws in read()}
    return [r for r in rows if tags[r.page,r.loc]=='P0']
def modes(rows):
    subset=p0(rows)
    return {'raw_p0':subset,'p0':convert(subset),'mixed_p0':convert(subset,'mixed'),'strict_p0':convert(subset,'strict'),'all_p0':convert(subset,False),
            'onset':convert(rows),'all':convert(rows,False)}
if __name__=='__main__':
    for name,r in [('literal',take()),('variant',alternate(take())),('robust',robust(take()))]:
        for mode,x in modes(r).items():
            z=walk(x,node_budget=7500);show(name+' '+mode,z)
            print(name,mode,len(x),sum(len(rr.raw)for rr in x),C.Counter(s for rr in x for s in rr.raw),flush=True)
            write(HOME/('atoms_'+mode+'_'+name+'.json'),z)

