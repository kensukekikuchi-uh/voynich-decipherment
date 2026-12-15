"""Exact preimage COUNTS, not candidate readings. No sampling."""
from string import ascii_lowercase
from collections import Counter
from functools import lru_cache
from codec37 import *
from apply37 import flatten,metrics,anchors
alphabet=tuple(ascii_lowercase)
emits=[(a,a)for a in alphabet]+list(d.items())
@lru_cache(None)
def preimage(w):
    # Polynomial in raw letter count / raw unit count. Previous singleton if any.
    @lru_cache(None)
    def count(i,prev):
        if i==len(w):return Counter({(0,0):1})
        out=Counter()
        for a,b in emits:
            if not w.startswith(b,i):continue
            if prev and prev+a[0] in d:continue
            for (l,k),v in count(i+len(b),a if len(a)==1 else '').items():
                out[l+len(a),k+1]+=v
        return out
    return count(0,'')
def proof():
    brute=defaultdict(Counter);n=0
    for length in (1,2,3):
        for a in itertools.product(alphabet,repeat=length):
            w=''.join(a)
            # Independent leftmost reference via regex, no use of codec's parser.
            pieces=re.findall('ch|sh|qo|ai|ee|ck|[a-z]',w)
            v=''.join(d.get(u,u)for u in pieces)
            brute[v][length,len(pieces)]+=1
            n+=1
    # Check over all possible output types length <= 3, including zero preimages.
    assert all(1<=len(y)<=3 for y in brute)
    inv=0
    for length in (1,2,3):
        for c in itertools.product(alphabet,repeat=length):
            w=''.join(c);p=preimage(w)
            small=Counter({key:v for key,v in p.items() if key[0]<=3})
            assert brute.get(w,{})==small
            inv+=sum(small.values())
    assert inv==n
    return dict(compared_inputs=n,compared_outputs=n,nonempty_outputs=len(brute),
                brief_examples={w:{str(a):v for a,v in preimage(w).items()}for w in ('kor','th','sh','shalom','theekar')})
def solve(words,raw,units,fixed):
    # For each word count polynomial, in dimensions raw letters and raw units.
    # Group consistently only when the reverse spelling is required to be fixed.
    factors=[]
    groups=(Counter(words).items()if fixed else ((w,1) for w in words))
    for w,m in groups:
        items={(l*m,k*m):v for (l,k),v in preimage(w).items()}
        if not items:return dict(total=0,empty_word_image=True)
        factors.append(items)
    minl=sum(min(a for a,b in q) for q in factors)
    maxl=sum(max(a for a,b in q) for q in factors)
    mink=sum(min(b for a,b in q) for q in factors)
    maxk=sum(max(b for a,b in q) for q in factors)
    bounds=[minl,maxl,mink,maxk]
    coeff=Counter({(0,0):1})
    for q in factors:
        minl-=min(a for a,b in q);maxl-=max(a for a,b in q)
        mink-=min(b for a,b in q);maxk-=max(b for a,b in q)
        nxt=Counter()
        for (l,k),v in coeff.items():
            for (dl,dk),ways in q.items():
                a,b=l+dl,k+dk
                if a+minl<=raw<=a+maxl and b+mink<=units<=b+maxk:nxt[a,b]+=v*ways
        coeff=nxt
    return dict(total=coeff[raw,units],minmax_raw_minmax_units=bounds,n_factors=len(factors))
def check(t,n,m):
    w=flatten(t)
    scalar=sorted(set(''.join(w)))
    maxinv=len(scalar)+len(d)
    return dict(sha=textdigest(t),letters=len(''.join(w)),printed_types=len(scalar),alphabet=''.join(scalar),
                max_inventory_by_singletons=maxinv,requested_letters=n,requested_units=m,
                unrestricted=solve(w,n,m,False),dictionary=solve(w,n,m,True))
def main():
    t=author();s=get_sources()['ITsplit'];p=dec(s,'left');ms=metrics(s)
    ex=check(p,ms['chars'],ms['units'])
    assert ex['unrestricted']['total']>0 and ex['max_inventory_by_singletons']>=ms['unit_types']
    wo=flatten(t)
    extra={
     'printed_affixes_nonempty':{k:{a:sum((w.endswith(a)if k=='suffix'else w.startswith(a)) and w!=a for w in wo)for a in opts[k]}for k in ('prefix','suffix')},
     'standalone_iin':wo.count('iin'),
     'positions_kor':[[i,j,w]for i,q in enumerate(s,1)for j,w in enumerate(q,1)if transform(w,'left')=='kor'],
     'test_nonreversibility':list(map(lambda w:[w,transform(w,'left')],['kor','qor','th','ch','sh'])),
     'standalone_shalom':[[i,j,w]for i,q in enumerate(s,1)for j,w in enumerate(q,1)if transform(w,'left')=='shalom']}
    print(json.dumps(dict(toy=proof(),author=check(t,opts['raw'][1],opts['raw'][2]),known=ex,diagnostics=extra),indent=2))
if __name__=='__main__':main()

