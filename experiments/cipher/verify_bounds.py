"""Integer certificate verifier for U or P+S fixed-table bounds, standard library only.
Run with python verify_bounds.py; never use -O, which strips assertions.
Input folder: see inputs.json; no input language model or LP solver required.
"""
from collections import Counter
from pathlib import Path
from functools import lru_cache
import csv, re, hashlib, json, itertools
if not __debug__:raise SystemExit('Do not use python -O; the verifier requires assertions')
def words(fn,mode='strict'):
    candidates=[Path(fn),Path('..')/fn]
    path=next(p for p in candidates if p.is_file())
    digest=hashlib.sha256(path.read_bytes()).hexdigest()
    assert digest==json.loads(Path('inputs.json').read_text())[fn]['sha256']
    for row in path.read_text(encoding='latin-1').splitlines():
        m=re.match(r'^<[^>,.]+\.[^>]+,...>\s*(.*)$',row)
        if not m:continue
        t=re.sub(r'<[~-]>','.',m[1]); t=re.sub(r'<[^>]*>','',t)
        if mode!='strict':
            t=re.sub(r'\[([^]:]+)[^]]*\]',r'\1',t).replace('{','').replace('}','').replace("'",'').lower()
            t=t.replace(',','.' if mode=='split' else '')
        for s in t.strip().split('.'):
            if s:yield s if re.fullmatch(r'[a-z]+',s) else '?'
def rf(joined=True):
    original=words('RF1b-er.txt','joined')
    for word in original:
        x=word.translate(str.maketrans({'g':'y','j':'d','x':'s','v':'a','z':'ch','u':'an','b':'y'}))
        if joined:
            yield x
            continue
        last=0
        for j in range(1,len(x)):
            left,right=x[j-1:j+1]
            if left in 'lmnr' or (left=='i' and right not in 'ilmnr') or (left in 'oay' and right not in 'ilmnrktfp' and x[j-1:j+1]!='oe'):
                yield x[last:j]
                last=j
        yield x[last:]
def verify(data,fn,caps=None):
    z=json.loads(Path(fn).read_text());s=z['summary'];scale=s['integer_scale']
    assert scale==10**6
    assert len(data)==s['types'] and sum(data.values())==s['tokens']
    U,P,S=Counter(),Counter(),Counter()
    n=0
    for j,w in enumerate(sorted(data)):
        v=z['credits'][j]
        assert type(v)==int and 0<=v<=data[w]*scale
        U[w]=v
        for i in range(1,len(w)):
            x=z['edge_credit'][n]
            assert type(x)==int and 0<=x<=v
            P[w[:i]]+=x
            S[w[i:]]+=v-x
            n+=1
    assert n==len(z['edge_credit']) and len(data)==len(z['credits'])
    def score(cap):
        best=[sum(t for k,t in c.most_common(b)) for c,b in zip((U,P,S),cap)]
        return max(0,(sum(U.values())-sum(best)+scale-1)//scale),best
    cap0=s['capacities'];minimum,b=score(cap0)
    assert b==s['credits_by_role'] and sum(b)==s['upper_covered_credit']
    assert sum(U.values())==s['sum_credits'] and minimum==s['unrepresentable_at_least']
    return minimum,{'x'.join(map(str,c)):score(c)[0]for c in (caps or [])}
def fixed():
    # Most permissive dictionary: ALL concatenations, even if ambiguous, ANY number of joins.
    path=Path('references/naibbe_tables.csv')
    if not path.exists():return None
    assert hashlib.sha256(path.read_bytes()).hexdigest()==json.loads(Path('inputs.json').read_text())[str(path)]['sha256']
    entries=list(csv.DictReader(path.open(encoding='utf-8-sig')))
    U,P,S=[set(r['glyphs'] for r in entries if r['code'].startswith(k+'_')) for k in ('unigram','prefix','suffix')]
    allc=U|{p+s for p in P for s in S}
    @lru_cache(None)
    def reach(x):
        return not x or any(x[:i] in allc and reach(x[i:])for i in range(1,len(x)+1))
    checks={}
    for source in ('ZL3b-n.txt','IT2a-n.txt','RF1b-e.txt'):
        c=Counter(words(source));c.pop('?',None)
        checks[source]={'observations':sum(c.values()),'unreachable_all_collisions_and_joins':sum(n for w,n in c.items() if not reach(w))}
    return checks
def restricted():
    checks={}
    def path_for(name):
        p=Path(name) if Path(name).exists() else Path('..')/name
        assert hashlib.sha256(p.read_bytes()).hexdigest()==json.loads(Path('inputs.json').read_text())[name]['sha256']
        return p
    def strict_loci(name):
        d={}
        for line in path_for(name).read_text(encoding='latin-1').splitlines():
            m=re.fullmatch(r'<([^>,.]+)\.([^>]+),...>\s*(.*)',line)
            if not m:continue
            key=m[1],m[2]
            assert key not in d
            s=re.sub(r'<[^>]*>','',re.sub(r'<[~-]>','.',m[3])).strip()
            d[key]=Counter(x if re.fullmatch(r'[a-z]+',x)else '?'for x in s.split('.')if x)
        return d
    meta={}
    for line in path_for('ZL3b-n.txt').read_text(encoding='latin-1').splitlines():
        m=re.match(r'^<(f[^>.]+)>\s+<!',line)
        if m:meta[m[1]]=dict(re.findall(r'\$(\w)=([^ >]+)',line))
    z,i,r=[strict_loci(src)for src in ('ZL3b-n.txt','IT2a-n.txt','RF1b-e.txt')]
    shared=Counter()
    for k in z.keys()&i.keys()&r.keys():shared.update(z[k]&i[k]&r[k])
    shared.pop('?',None)
    b,_=verify(shared,'witness_ipm_shared.json')
    checks['same_locus_multiset_min_3_transcriptions']=dict(tokens=sum(shared.values()),types=len(shared),min_uncovered=b)
    for code,d in [('ZL',z),('IT',i)]:
        slots=sum(v.total()for v in d.values())
        for field,groups in [('L','AB'),('H','12345')]:
            total=0;by={}
            for group in groups:
                sub=Counter()
                for (pg,j),c in d.items():
                    if meta[pg].get(field)==group:sub.update(c)
                sub.pop('?',None)
                b,_=verify(sub,f'witness_ipm_multi_{code}_{field}_{group}.json')
                by[group]=dict(tokens=sub.total(),min_uncovered=b)
                total+=b
            checks[code+'_'+field]=dict(by_group=by,min_uncovered=total,all_slots=slots,min_joins_only=total/(slots+total),
                min_split_join_or_spelling=total/(2*slots-total))
    return checks
def assess():
    out={}
    for tag in ['ZL_strict_138_138_138','ZL_strict_138_108_30','ZL_strict_138_30_108','IT_strict_extra','RFeR_whole','RFeR_blocks']:
        if tag.startswith('RF'):seq=rf(tag=='RFeR_whole')
        elif tag.startswith('IT'):seq=words('IT2a-n.txt')
        else:seq=words('ZL3b-n.txt')
        c=Counter(seq);slots=sum(c.values());c.pop('?',None)
        extended=[(x,x,x)for x in (156,210)] if tag=='ZL_strict_138_138_138' else []
        b,alt=verify(c,'witness_ipm_'+tag+'.json',extended)
        out[tag]=dict(clean_occurrences=sum(c.values()),types=len(c),min_uncovered=b,
                uncovered_fraction=b/sum(c.values()),extra_from_same_witness=alt)
        if tag!='RFeR_blocks':
            out[tag].update(slots_incl_unknowns=slots,min_deleted_fraction_only_if_slots_and_joins_exact=b/(b+slots),min_split_join_or_spelling=b/(2*slots-b))
    summary={'unlimited_fixed':fixed(),'restricted':restricted(),'integer_bounds':out}
    print(json.dumps(summary,indent=2))
    return summary
if __name__=='__main__':assess()

