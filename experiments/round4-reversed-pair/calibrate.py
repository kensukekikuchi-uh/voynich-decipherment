"""Exploratory diagnostics only, NOT a change of primary test; see COUNTERPARTS.md."""
from pair import *
from itertools import combinations
import json
def diagnostic(data):
    lines,dx,npair,sl=select(data,True)
    slots=[r for L in sl.values()for r in L]
    prows=[(p,n,t,w)for p,n,t,w in rows(data)if G[p]['bifolium'].startswith('I/')]
    own=[(p,n,j,x,v)for p,n,t,w in prows for j,(x,v)in enumerate(zip(w,w[1:]),1)if x and v]
    xv=[(p,n,j,x,v)for p,n,j,x,v in own if isx(x)and isv(v)]
    assert len(xv)==npair
    count=Counter()
    for r in slots:
        if not r.x:continue
        for p,n,j,x,v in xv:
            if p!=r.p or n==r.n:continue
            count['all']+=1
            if v==r.v:count['same_v']+=1
            if x==r.x:count['same_x']+=1
            if v==r.v and x==r.x:count['same_v_and_x']+=1
    # Broad discovery flexibility, irrespective of spelling, word lengths, q, or order;
    # count one distinct pair of occurrences and both ways of designating a donor.
    loose=Counter()
    for a,b in combinations(own,2):
        if a[0]!=b[0] or a[1]==b[1]:continue
        loose['cross_line_pairs']+=1
        for x,y in [(a,b),(b,a)]:
            for rev in (False,True):
                target=y[3:][::-1] if rev else y[3:]
                loose['oriented_judgements']+=1
                # A one-letter prefix on either member of y; count no exact-copy or changes elsewhere.
                if any(len(target[j])>=2 and target[j][1:]==x[3+j] and target[1-j]==x[4-j]for j in (0,1)):
                    loose['printed_prefix_demonstrations']+=1
    def occurrences(discover):
        out=Counter()
        for p,n,t,w in rows(data):
            if G[p]['bifolium'].startswith('I/')!=discover:continue
            for y in 'ockhy','qockhy','chos':out[y]+=w.count(y)
            for a,b in zip(w,w[1:]):
                if (a,b)in (('chos','ockhy'),('qockhy','chos')):out[a+'.'+b]+=1
        for y in 'chos.ockhy','qockhy.chos':out.setdefault(y,0)
        return out
    _,bt,_,st=select(data,False)
    return dict(I_lines=sum(lines.values()),I_clean_adjacent_slots=len(own),
        I_P_panels=sorted(set(p for p,n,t,w in prows)),
        I_XV=npair,I_qV_interiors=len(slots),I_qV_with_X=sum(bool(r.x)for r in slots),
        I_XV_to_qVX_cross_line_comparisons=count,I_broad_space=loose,
        I_shapes=occurrences(True),other_quires_shapes=occurrences(False),
        qualifying_other_quires_seed_hits=[asdict(r)for L in st.values()for r in L
                if r.v=='ockhy'and r.x=='chos'and r.valid(r.v,bt)])
def power(r):
    h={int(t):w for t,w in r['reduced_hist'].items()}
    critical=min(t for t in h if 20*sum(w for s,w in h.items()if s>=t)<=sum(h.values()))
    blocks=defaultdict(list)
    for b in r['strata_nonzero']:blocks[G[b['block'][0]]['bifolium']].append(b)
    overall=Counter({(0,0,0):F(1)})
    S=0
    for bf,B in sorted(blocks.items()):
        local=Counter({(0,0):F(1)})
        mu=sum(F(b['expected']['exact'])for b in B)
        for b in B:
            H={int(j):m for j,m in b['reduced_hist'].items()}
            A=b['allowed_columns_zero_based'];n=len(A)
            free=[tuple(w)for w in A if 0<len(w)<n]
            fixed=sum(len(w)==n for w in A);m=len(free)
            assert len(set(free))<=1 and max(H)==m+fixed
            S+=m
            nxt=Counter()
            for k in range(m+1):
                # all active rows in one block exchangeable; choosing any k is feasible.
                weighted={t:w*comb(t-fixed,k)for t,w in H.items()if t>=k+fixed}
                Z=sum(weighted.values())
                for t,w in weighted.items():
                    for (a,d),q in local.items():nxt[a+k,d+t]+=q*F(w*comb(m,k),Z)
            local=nxt
        nxt=Counter()
        for (a,hits,pos),p in overall.items():
            for (b,v),q in local.items():nxt[a+b,hits+v,pos+int(v>mu)]+=p*q
        overall=nxt
    assert S==r['slots_with_variable_individual_success']
    tab=[]
    for k in range(S+1):
        N=comb(S,k)
        d={(t,b):q/N for (kk,t,b),q in overall.items()if kk==k}
        assert sum(d.values())==1
        if k==0:
            assert all(sum(q for (t,b),q in d.items()if t==s)==F(w,sum(h.values()))for s,w in h.items())
        p1=sum((v for (t,b),v in d.items()if t>=critical),F(0))
        p2=sum((v for (t,b),v in d.items()if t>=critical and b>=3),F(0))
        ex=sum(v*t for (t,b),v in d.items())
        tab.append(dict(k=k,expected_hits=probability(ex),count_only=probability(p1),count_and_bifolia=probability(p2)))
    return dict(variable_slots=S,threshold_count=critical,plies=tab)
def main(D):
    d=json.loads((HERE/'results.json').read_text())
    x={}
    for f,h in IVTFF.items():
        train=diagnostic(check(D/f,h).read_text('latin1').splitlines())
        print(f,train)
        q=power(d['other_quires'][f])
        print('Critical',q['threshold_count'],'zero_to_full',[round(t['count_and_bifolia']['decimal'],4)for t in q['plies']])
        x[f]=dict(availability=train,planted=q)
    write(HERE/'calibration.json',x)
if __name__=='__main__':main(Path(sys.argv[1]))
