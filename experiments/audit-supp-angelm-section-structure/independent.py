"""Independent replay of the exact surface-group comparison, with role/site sensitivity."""
import csv, hashlib, json, re, sys
from collections import Counter, defaultdict
from pathlib import Path
from fractions import Fraction
from functools import reduce

D=Path(__file__).resolve().parent
src=D.parent/'round65-angelm-section-register'
pins=json.loads((src/'sources.json').read_text())
old=json.loads((src/'results.json').read_text())['scanned']
cmp=('shedy','chedy','qokedy','qokeedy')
alphabet=set('abcdefghijklmnopqrstuvwxyz')
def records(raw):
    current=()
    meta={}
    for row in raw.splitlines():
        if not row.startswith('<f'):
            continue
        head, sep, payload = row[1:].partition('>')
        if ',' not in head:
            current=(head,)
            meta=dict(re.findall(r'\$(\w)=(\S)',payload))
            continue
        loc, tag=head.rsplit(',',1)
        panel, sep, position=loc.rpartition('.')
        if not (position.isdigit() and len(tag)==3 and tag[0]!='!' and current==(panel,)):
            continue
        for val in re.finditer(r'<@(\w)=(\w*)>',payload):
            meta[val[1]]=val[2]
        yield panel, int(position),tag[1:],tuple(meta.get(i,'?') for i in 'IHL'),payload.strip()
def tokenize(raw,shape,bridge=False):
    # Walk the markup pieces so cut boundaries, recognized zero-width edits,
    # and unknown glyphs stay distinct from a word separator.
    a=[]; chunk=''
    for unit in re.split(r'(<[^>]*>)',raw):
        if not unit.startswith('<'):
            chunk+=unit
        elif unit in ('<->','<~>'):
            if bridge:
                chunk+='.'
            else:
                a.append(chunk);chunk=''
        elif unit in ('<%>','<$>') or unit.startswith(('<!','<@')):
            continue
        else:
            chunk+='?'
    a.append(chunk)
    for c in a:
        if shape=='split':
            c=c.replace(',','.')
        elif shape=='join':
            c=c.replace(',','')
        out=[v for v in c.strip().split('.') if v]
        if out:
            yield out
def pure(s):
    return s and set(s)<=alphabet
def harvest(raw,shape,register,bridge=False):
    by=defaultdict(Counter)
    role=defaultdict(lambda:defaultdict(Counter))
    site=defaultdict(Counter)
    match={w:{2:Counter(),3:Counter()} for w in cmp}
    freq=Counter()
    observed=Counter()
    expected=defaultdict(Fraction)
    for panel,i,kind,meta,payload in records(raw):
        sec,h,l=meta
        if register=='P0' and kind!='P0':
            continue
        for c in tokenize(payload,shape,bridge=bridge):
            n=len(c)
            legible=[bool(pure(t)) for t in c]
            f=Counter(t for t in c if t in cmp)
            f['clean']=sum(legible)
            by[sec].update(f)
            role[kind][sec].update(f)
            site[sec,h,l,panel,kind].update(f)
            for k in (2,3):
                freq[k]+=sum(all(legible[j:j+k]) for j in range(max(n-k+1,0)))
                for j in range(max(n-k+1,0)):
                    if c[j] in cmp and c[j:j+k]==[c[j]]*k:
                        match[c[j]][k][(panel,i)]+=1
                        if all(legible):
                            observed[c[j],k]+=1
                if all(legible) and n>=k:
                    for t in cmp:
                        m=f[t]
                        expected[t,k]+=Fraction(m*(m-1),n) if k==2 else Fraction(m*(m-1)*(m-2),n*(n-1))
    return by,role,site,match,freq,observed,expected
def tri(a):
    return [a[i] for i in ('shedy','chedy','clean')]
def combine(table,names):
    count=Counter()
    for n in names:
        count.update(table[n])
    return count
def focus(sites,cat,h,l):
    z=Counter()
    for (kind,hh,ll,f,t),ct in sites.items():
        if kind in cat and hh==h and ll==l:
            z.update(ct)
    return z
def keyed(cnt):
    def panel(x):
        a=re.match(r'f(\d+)(.*)',x[0])
        return (int(a[1]),a[2],x[1]) if a else (999,x[0],x[1])
    return [[f,i,ct] for (f,i),ct in sorted(cnt.items(),key=lambda q:panel(q[0]))]
def main():
    assert len(sys.argv)==4
    out={}
    allstrict={}
    for (edition,(_,digest)),fn in zip(pins.items(),sys.argv[1:]):
        b=Path(fn).read_bytes()
        assert hashlib.sha256(b).hexdigest()==digest
        raw=b.decode('utf-8-sig')
        t={}
        for mode in ('strict','split','join'):
            summary={}
            for reg in ('P0','all'):
                by,role,site,loc,den,obs,ex=harvest(raw,mode,reg)
                ref=old[edition]['modes'][mode][reg]
                for s,v in by.items():
                    for w in (*cmp,'clean'):
                        assert v[w]==ref['sections'][s].get(w,0),(edition,mode,reg,s,w,v[w])
                for w in cmp:
                    for k in (2,3):
                        name='pairs' if k==2 else 'triples'
                        assert loc[w][k].total()==ref['repetitions'][w][name], (edition,mode,reg,w,k)
                        assert str(ex[w,k])==ref['repetitions'][w]['expected_'+name]['exact']
                        assert obs[w,k]==ref['repetitions'][w]['observed_'+name+'_in_fully_legible_chunks']
                assert den[2]==ref['totals']['legible_edges'] and den[3]==ref['totals']['legible_triples']
                summary[reg]={
                    'HP':tri(combine(by,'HP')), 'C':tri(by['C']), 'CAZ':tri(combine(by,'CAZ')),
                    'QOKEDY_pairs_triples':[loc['qokedy'][2].total(),loc['qokedy'][3].total()],
                    'adjacency_chances':[den[2],den[3]]}
                if mode=='strict' and reg=='all':
                    summary[reg]['per_role_HP_C']={r:[tri(combine(t1,'HP')),tri(t1['C'])] for r,t1 in sorted(role.items())}
                    summary[reg]['C_H2_B_sites']={f+'.'+t:tri(v) for (s,h,l,f,t),v in sorted(site.items()) if s=='C' and h+l=='2B'}
                    summary[reg]['same_role_H2_B_HP_C']={r:[tri(focus({k:v for k,v in site.items() if k[-1]==r},cat,'2','B')) for cat in ('HP','C')] for r in sorted(role)}
                    summary[reg]['H2_B_HP_C_totals']=[tri(focus(site,cat,'2','B')) for cat in ('HP','C')]
                    q14={'fRos','f85r1','f85r2','f86v3','f86v4','f86v5','f86v6'}
                    def subtotal(sections, where):
                        t=Counter()
                        for (s1,h,l,f,r),v in site.items():
                            if s1 in sections and where(f,r):
                                t.update(v)
                        return tri(t)
                    summary[reg]['outside_shared_Q14_bifolio']={cat:subtotal(cat,lambda f,r:f not in q14)
                                                               for cat in ('HP','C','CAZ')}
                    summary[reg]['P0_plus_P1']={cat:subtotal(cat,lambda f,r:r in ('P0','P1')) for cat in ('HP','C','CAZ')}
                    summary[reg]['raw_and_densest']={w:{'raw':sorted(s for s,c in by.items() if c[w]==max(x[w] for x in by.values())),
                                                          'density':max((s for s in by if by[s]['clean']),key=lambda s:Fraction(by[s][w],by[s]['clean']))} for w in ('shedy','chedy')}
                if mode=='strict' and reg=='P0':
                    allstrict[edition]=loc
                    _,_,_,bridge,bden,_,_=harvest(raw,mode,reg,bridge=True)
                    summary[reg]['counterfactual_keep_closeness_across_figure']={
                         'change_in_pairs':keyed(bridge['qokedy'][2]-loc['qokedy'][2]),
                         'change_in_triples':keyed(bridge['qokedy'][3]-loc['qokedy'][3]),
                         'actual_triples':keyed(loc['qokedy'][3]),
                         'qokedy_pairs_triples':[bridge['qokedy'][2].total(),bridge['qokedy'][3].total()],
                         'adjacency_chances':[bden[2],bden[3]]}
            t[mode]=summary
        out[edition]=t
    out['cross_edition_common_strict_P0']={w:{k:keyed(reduce(Counter.__and__,[e[w][k] for e in allstrict.values()])) for k in (2,3)} for w in ('qokedy','qokeedy')}
    print(json.dumps(out,indent=2,sort_keys=True))
if __name__=='__main__':main()
