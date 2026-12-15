"""Evaluate the frozen hypotheses on every advertised line; no flexible offsets."""
from aggregate import *
import sys
def grade(ref,records,d):
    y=[v[0] for v in records]
    literal={i:h[1:-1] for i,h in enumerate(ref) if h.startswith('[') and h.endswith(']')}
    equal=len(ref)==len(y)
    matching=[];diff=[];covered=[];echo=[];wrong=[]
    prov=Counter(v[1]+';'+v[2] for v in records)
    if equal:
        for k,w in enumerate(y):
            if k in literal:
                if w==literal[k]: matching.append(k+1)
                else: diff.append(k+1)
            if w in d:
                covered.append(k+1)
                if d[w][0]=='[':echo.append(k+1)
                if ref[k]!=d[w]:wrong.append(k+1)
    ok=equal and not diff
    unique=Counter(y)
    chance=Fraction(prod(perm(unique[x],n) for x,n in Counter(literal.values()).items()),perm(len(y),len(literal))) if ok and literal else None
    return dict(m=len(ref),n=len(y),echoes=len(literal),eq=equal,lit_ok=ok,both=bool(ok and not wrong),
          yes=len(matching),diff=diff,cov=len(covered),cov_echo=len(echo),wrong=wrong,
          wrong_old_echo=sum(i in echo for i in wrong),
          contributors=prov,opportunity=str(chance) if chance else None)
def summary(rows):
    stats=Counter();chance=Fraction(1)
    for s in rows:
        stats.update(rows=1,published=s['m'],predicted=s['n'],echoes=s['echoes'],
           rows_informative=s['echoes']>0,len_eq=s['eq'],literal_ok=s['lit_ok'],
           strong=s['both'],literal_ok_info=s['lit_ok'] and s['echoes']>0,
           strong_info=s['both'] and s['echoes']>0,
           length_matched_slots=s['m'] if s['eq'] else 0,
           len_eq_echoes=s['echoes'] if s['eq'] else 0,lit_agree=s['yes'],
           primary_aligned_slots=s['m'] if s['lit_ok'] else 0,
           strong_slots=s['m'] if s['both'] else 0)
        if s['eq']:
            for field in ['cov','cov_echo','wrong_old_echo']:
                stats[field]+=s[field]
            stats['wrong_slots']+=len(s['wrong'])
        if s['lit_ok']:
            stats['cov_lit_ok']+=s['cov'];stats['cov_echo_lit_ok']+=s['cov_echo']
            stats['wrong_lit_ok']+=len(s['wrong'])
            stats['wrong_old_echo_lit_ok']+=s['wrong_old_echo']
            stats['primary_echoes']+=s['echoes']
            stats['multi_witness']+=len({p.split(';')[1] for p in s['contributors']})>=2
            stats['multi_segment']+=len({p.split(';')[0] for p in s['contributors']})>=2
            stats['has_label']+=any(p.startswith('L;') for p in s['contributors'])
        if s['opportunity']:
            stats['perm_rows']+=1
            chance*=Fraction(s['opportunity'])
    stats['perm_fraction']=str(chance)
    stats['perm_log10']=round(log10(chance.numerator)-log10(chance.denominator),4)
    return stats
def groups(ref):
    return {'pilot':[p for p in ref if p[0]=='f75r' and p[1]<=6],
            'sameface':[p for p in ref if p[0]=='f75r' and p[1]>6],
            'verse':[p for p in ref if p[0]=='f75v'],
            'f76r':[p for p in ref if p[0]=='f76r'],
            'f78r':[p for p in ref if p[0]=='f78r'],
            'unseen_leaves':[p for p in ref if p[0] in ('f76r','f78r')],
            'all_held':[p for p in ref if not (p[0]=='f75r' and p[1]<=6)],
            'all':list(ref)}
def main():
    assert freeze()==json.loads((P/'INPUT.json').read_text())
    ref,meta=obtain()
    raw=source();primary=merged(raw);pilot=learn(ref,primary)
    result={}
    for mode in MODES:
        rows=merged(raw,mode)
        scoring={k:grade(t,rows.get(k,[]),pilot) for k,t in ref.items()}
        result[mode]={g:summary(scoring[k] for k in ks) for g,ks in groups(ref).items()}
        result[mode]['extra_folio_rows']=[k for k in rows if k[0] in SHOW and k not in ref]
        if mode!='index': continue
        result[mode]['per_line']={f+'.'+str(n):t for (f,n),t in scoring.items()}
        result[mode]['first_nonP_literal']=[]
        for k in groups(ref)['unseen_leaves']:
            q=scoring[k]
            if not q['lit_ok'] or not any(x[1]=='P' for x in primary[k]):continue
            for i,x in enumerate(primary[k]):
                if x[1]!='P' and ref[k][i].startswith('['):
                    result[mode]['first_nonP_literal'].append([*k,i+1,x])
                    break
        result[mode]['first_nonP_literal']=result[mode]['first_nonP_literal'][:5]
        evidence={};inverse=defaultdict(set)
        for w,t in pilot.items():inverse[t].add(w)
        for g,ks in groups(ref).items():
            seen=Counter();amb=Counter();exact={};evid=set();known=set()
            for k in ks:
                if not scoring[k]['lit_ok']:continue
                for pos,(x,t) in enumerate(zip(primary[k],ref[k]),1):
                    w=x[0]
                    if w not in pilot or pilot[w][0]=='[':continue
                    known.add(w)
                    if pilot[w]==t:
                        seen[w]+=1
                        if len(inverse[t])>1:amb[w]+=1
                        evid.add(t)
                        exact[w]=len(inverse[t])
            evidence[g]=dict(available_types=len(known),matched_types=len(seen),
                matched_occurrences=sum(seen.values()),ambiguous_among_matched=sum(amb.values()),
                classes=len(evid),dictionary_multiplicities=Counter(exact.values()))
        result[mode]['inverse']=evidence
    print(json.dumps(result,indent=1,ensure_ascii=False))
if __name__=='__main__':main()
