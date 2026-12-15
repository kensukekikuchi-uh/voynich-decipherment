#!/usr/bin/env python3
"""Select whole nonoverlapping physical leaves and nonadjacent controls."""
from gather import *
from extract import key,leaf,tag,inside,st
sys.path.insert(0,str(PANEL))
from verify import precheck
def rd(k):return json.loads((HERE/k).read_text())
def neutral(l):
    return [i for i in inside(l) if l.seps[i]=='.' and l.words[i+1]]
def new():
    setup();st.FILES['ZL']=transfile(st.FILES['ZL'].name)
    Z=st.read();S={key(l):l for l in Z}
    cont={key(b) for a,b in zip(Z,Z[1:]) if st.cross(a,b)}
    C=rd('candidates.json');A=rd('decisions.json');H=rd('inspected.json')
    assert set(C)==set(A)==set(H)
    data=json.loads((PANEL/'counts.json').read_text());precheck(data)
    train={}
    for loc,v in data['main']['rows'].items():
        l=S[loc];idx=[j-1 for j in v['positions']];tags=[tag(l.words[j]) for j in idx]
        assert tags==v['prefixes']
        train[loc]=dict(B=tags[0],R=tags[1],I=tags[2],N=[tag(l.words[j]) for j in neutral(l)])
    # These counts are stored only for the descriptive analysis on the previous set.
    # Never use them to evaluate the new leaves.
    out={'train':train,'training_old':data['training'],'test':{},'audit':{}}
    for p,d in C.items():
        r='H1' if d['hand']=='1' and d['section']=='H' else ('Hother' if d['section']=='H' else 'Bath')
        audit=out['audit'].setdefault(r,co.Counter());hold=out['test'].setdefault(r,{})
        rows=[l for l in Z if l.page==p and '|' in l.seps]
        assert len(rows)==d['rows']
        assert leaf(p) not in set(leaf(k) for k in train)|{88,89}
        audit.update(interrupted=len(rows),raw_gaps=d['raw_gaps'],mapped=len(d['candidates']))
        other=[(s,j) for s in Z if s.page==p and key(s) in cont and '|' not in s.seps for j in neutral(s)]
        G=co.defaultdict(list)
        for g in d['candidates']:
            if g['name'].split('.')[1] in A[p][1]:
                audit.update(not_visible=1);continue
            audit.update(visible=1)
            if not g['agreement']:continue
            G[g['row']].append(g)
        for l in rows:
            loc=key(l);w=l.words
            if loc not in cont:audit.update(no_prior=1);continue
            if not w[0]:audit.update(no_first=1);continue
            if not G.get(l.no):audit.update(no_visual_consensus=1);continue
            ok=[g for g in G[l.no] if g['R']<len(w) and w[g['R']-1] and w[g['R']-2]]
            if not ok:audit.update(no_nonfinal=1);continue
            if not inside(l):audit.update(no_inside=1);continue
            g=min(ok,key=lambda g:g['R']);j=g['R']-1
            assert l.seps[j-1]=='|'
            other_eq=[(s,t) for s,t in other if len(s.words)-1-t==len(w)-1-j]
            control=None
            if other_eq:
                s,t=min(other_eq,key=lambda z:(abs(len(z[0].words)-len(w)),abs(z[0].no-l.no),z[0].no))
                control={'locus':key(s),'index':t+1,'total':len(s.words),'initial':s.words[t][0]}
            k=min(inside(l),key=lambda k:(abs(k-j),k))
            nn=neutral(l)
            hold[loc]=dict(hand=d['hand'],total=len(w),j=j+1,i=k+1,B=w[0][0],R=w[j][0],
                           I=w[k][0],N=[w[q][0] for q in nn],N_indices=[q+1 for q in nn],M=control)
            audit.update(used=1,with_N=int(bool(nn)),with_M=int(bool(other_eq)))
    return out
if __name__=='__main__':
    data=new()
    print(data['audit'])
    (HERE/'numbers.json').write_text(json.dumps(data,sort_keys=True,indent=1)+'\n')

