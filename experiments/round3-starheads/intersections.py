"""Compute all predeclared target matches; store only intersections, row positions and coarse matching strata."""
from freeze_labels import *
from collections import defaultdict
KEYS=('exact','replace_first','replace_last','extra_initial','prefix3')
def compare_index(candidates):
    ids=defaultdict(set);keys=[defaultdict(set) for _ in KEYS]
    for i,w in enumerate(candidates):
        g=glyphs(w)
        ids[g].add(i);keys[0][g].add(i)
        if len(g)>=5:
            keys[1][g[1:]].add(i);keys[2][g[:-1]].add(i)
        if len(g)>=4:keys[3][g].add(i)
        if len(g)>=3:keys[4][g[:3]].add(i)
    def hits(w):
        g=glyphs(w)
        hits=[ids.get(g,set()),keys[1].get(g[1:],set())-ids.get(g,set()),keys[2].get(g[:-1],set())-ids.get(g,set()),
              keys[3].get(g[1:],set()),keys[4].get(g[:3],set())]
        return [sorted(z) for z in hits]
    return hits
def get_starts():
    return {(z[0],z[1]):('<%>' in z[4]) for row in source('ZL') if (z:=parse(row)) and z[0] in STAR and z[3]=='P0'}
def run(s,insert=None):
    a,bg=layout(s);F=json.loads((B/'frozen_lists.json').read_text())[s]
    C=[r for r in a if r[2]=='Lc']; L=[r for r in a if r[2]=='Lf']
    assert F==individual(s)
    V=[r[3] for r in C+L];lookup=compare_index(V)
    align=get_starts()
    rows=[];by={k:Counter() for k in STAR};covered=set()
    planted=0
    for row in source(s):
        z=parse(row)
        if z is None or z[0] not in STAR or z[3]!='P0': continue
        k,n,sep,t,v=z
        if (k,n) not in align: continue
        assert (k,n) not in covered;covered.add((k,n))
        b=align[k,n];by[k]['P0']+=1;by[k]['tag']+=int(b)
        for j,w in enumerate(words(v)):
            role=0 if b and j==0 else 1 if j==0 else 2
            if not w:
                by[k]['bad'+str(role)]+=1;continue
            if insert is not None and not role and planted<len(insert):
                w=V[insert[planted]];planted+=1
            g=glyphs(w);h=lookup(w)
            by[k]['valid'+str(role)]+=1
            if j and not any(h):continue
            rows.append([k,n,j,role,g[0],fb(bg[w]),lb(len(g)),h])
    return dict(pages=by,rows=rows)
if __name__=='__main__':
    x={s:run(s) for s in meta}
    Path('intersections.json').write_text(json.dumps(x,separators=(',',':'))+'\n')
    print('transcripts',len(x))
