#!/usr/bin/env python3
"""Ofengeim f75r: plain EVA strings, never performs a translation."""
from collections import Counter, defaultdict
from itertools import product
from pathlib import Path
import hashlib
import json
import random
import re
import sys

ROOT = Path(sys.argv[1])
HERE = Path(__file__).parent
FOLIOS = [f'f{n}{s}' for n in range(75,85) for s in 'rv']
INPUTS = dict(
    ZL=('ZL3b-n.txt','bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc'),
    IT=('calendar/IT2a-n.txt','7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5'),
    RF=('calendar/RF1b-er.txt','eb857a1f353b18983fbc25b954e1bbce227a26d99cefabfda9206ff9b57644d2'),
)
BEGIN = (1,0,1,1,2)
NEXT = (3,5,8)
EDH = re.compile(r'\[(.*?)\]')
LOC = re.compile(r'^<(f[0-9]+[rv][0-9]*)[.]([0-9]+),([@+*=~&/!])([A-Z][a-z0-9])(?:;[^>]+)?>\s*(.*)')
PAIR = re.compile(r'<[-~]>')

def digest(x): return hashlib.sha256(x.encode()).hexdigest()

def lines(path, pin):
    raw = (ROOT/path).read_bytes()
    assert hashlib.sha256(raw).hexdigest() == pin, path
    pages = defaultdict(list)
    last_loc = {}
    for line in raw.decode('latin-1').splitlines():
        if p:=LOC.match(line):
            page, n, locator, typ, txt = p.groups()
            if page not in FOLIOS:
                continue
            assert not txt.endswith('/'), (page,n)
            # All nine =P rows in the comparison have a preceding *L (exclude L);
            # no pairs of separately tabulated P loci need merging in this sample.
            if typ.startswith('P') and locator=='=':
                assert last_loc.get(page,'').startswith('L'), (page,n)
            last_loc[page]=typ
            if not typ.startswith('P') or locator=='!':
                continue
            pages[page].append((f'{page}.{n}',typ,txt))
    assert set(pages)==set(FOLIOS)
    return pages

def deformat(s):
    s=PAIR.sub('.',s)
    s=re.sub(r'<[^>]*>','',s).replace('{','').replace('}','')
    return re.sub(r'@[0-9]{3};','!',s).strip()

def readings(s):
    """One first editorial reading; all enumerated readings for sensitivity."""
    pieces, e, start = [], [], 0
    for m in EDH.finditer(s):
        pieces.append(s[start:m.start()])
        pieces.append(None)
        e.append(re.split('[:|]',m[1]))
        start=m.end()
    pieces.append(s[start:])
    for choice in product(*e):
        it=iter(choice)
        yield ''.join(next(it) if x is None else x for x in pieces)

def known_flat(s): return re.sub(r'[.,\s]','',s)

def literal(s): return s.count('qok')
def tolerant(s): return len(re.findall(r'(?=(q[oa][kt]))',s))

def metrics(txt):
    seq=list(readings(deformat(txt)))
    for s in seq:
        assert not re.search(r"[^a-z?.,!'\s]",s), s
    a=seq[0]
    words=[w for w in re.split(r'[.,\s]+',a) if w]
    base=known_flat(a)
    allflat=[known_flat(s) for s in seq]
    return dict(
        words=len(words), plain=words.count('qok'),
        in_word=sum(literal(w) for w in words),
        join_comma=sum(literal(w) for w in re.split(r'[.\s]+',a.replace(',',''))),
        no_spaces=literal(base),
        no_spaces_high=max(map(literal,allflat)),
        permissive_flavor=max(map(tolerant,allflat)),
        q_high=max(s.count('q') for s in allflat),
        unknown_slots=a.count('?'), high_ascii=a.count('!'),
        flat_len=len(base),
        starts=[i+1 for i in range(len(base)) if base[i:i+3]=='qok'],
    )

def align(aim, pg):
    """Scan five consecutive records only; allow one added e in author half when exact not met."""
    hit = []
    diagnostics = {}
    for i in range(len(pg)-4):
        checks = []
        for off,(loc,ty,tx) in enumerate(pg[i:i+5]):
            halves=PAIR.split(tx)
            if len(halves)!=2:
                checks.append((loc,'ne',None))
                break
            for side,half in enumerate(halves):
                alt,largo=aim[2*off+side]
                s=known_flat(next(readings(deformat(half))))
                exact=digest(s)==alt
                insert_at=[j+1 for j in range(len(s)+1) if digest(s[:j]+'e'+s[j:])==alt] if len(s)+1==largo else []
                checks.append((loc,'LR'[side], 'exact' if exact else insert_at))
        if len(checks)==10 and all(x[2] for x in checks):
            hit.append(pg[i][0])
            diagnostics[pg[i][0]]=checks
    return dict(starts=hit,comparisons=diagnostics)

def recurrence(s):
    return any(s[:2]) and all(s[i]==s[i-1]+s[i-2] for i in range(2,len(s)))

def windows(a,k):
    for i in range(len(a)-k+1):
        yield a[i:i+k]

def census(pages):
    got=defaultdict(list)
    windows_five=windows_eight=0
    h6=Counter()
    for page,raw in pages.items():
        ids=[loc for loc,_,_ in raw]
        z=tuple(metrics(txt)['in_word'] for _,_,txt in raw)
        windows_five+=max(0,len(z)-4)
        windows_eight+=max(0,len(z)-7)
        for i,w in enumerate(windows(z,5)):
            key=ids[i]
            if w==BEGIN: got['seed5'].append(key)
            if recurrence(w): got['any5'].append(key)
        for i,w in enumerate(windows(z,8)):
            key=ids[i]
            h6[w[5]]+=1
            if w[:5]==BEGIN: got['seed5_has8'].append((key,w[5:]))
            if w[5:]==NEXT: got['tail3'].append(key)
            if w==BEGIN+NEXT: got['seedPlusTail8'].append(key)
    return dict(pages=len(pages), lines=sum(map(len,pages.values())),
                n5=windows_five,n8=windows_eight,l6_distribution=dict(sorted(h6.items())),
                statistic={k:got[k] for k in ('seed5','any5','seed5_has8','tail3','seedPlusTail8')})

def shuffle(pages):
    rng=random.Random(75394)
    rows=[list(metrics(t)['in_word'] for _,_,t in v) for v in pages.values()]
    b=Counter()
    for i in range(10000):
        seen=set()
        for fixed in rows:
            z=fixed[:]
            rng.shuffle(z)
            z=tuple(z)
            for w in windows(z,5):
                if w==BEGIN: seen.add('seed5')
                if recurrence(w): seen.add('any5')
            for w in windows(z,8):
                if w[5:]==NEXT: seen.add('tail3')
                if w==BEGIN+NEXT: seen.add('seedPlusTail8')
        b.update(seen)
    return dict(seed=75394, runs=10000, hit_count={k:b[k] for k in ('seed5','any5','tail3','seedPlusTail8')})

def iid():
    v=list(product(range(3),repeat=5))
    yes=[s for s in v if s==(0,)*5 or recurrence(s)]
    matching_begin=[s for s in v if s[:2]==(1,0)]
    return dict(satisfying=yes, total=len(v), excluding_zero_count=[len(yes)-1,len(v)-1],
                begin10_count=[sum(map(recurrence,matching_begin)),len(matching_begin)],
                fixed_sequence_count=[v.count(BEGIN),len(v)])

def main():
    A=[(x[3],int(x[2])) for x in (l.split('\t') for l in (HERE/'ANCHORS.tsv').read_text().splitlines()[1:])]
    output={'iid_U0_to_2':iid(), 'versions':{}}
    for v,(fn,pin) in INPUTS.items():
        pg=lines(fn,pin)
        canon=pg.pop('f75r')
        metrics75={i:metrics(x) for i,_,x in canon}
        seq=tuple(m['in_word'] for m in metrics75.values())
        upper=tuple(m['no_spaces_high'] for m in metrics75.values())
        flavor=tuple(m['permissive_flavor'] for m in metrics75.values())
        # Each row count from a broader metric is an upper bound, not a fitted segmentation.
        u=(lambda a:[k+1 for k,w in enumerate(windows(a,3)) if all(x>=y for x,y in zip(w,NEXT))])
        same=tuple(metrics(t)['in_word'] for _,_,t in canon[:8])
        assert all(anno[1].startswith('P') for anno in canon)
        b={'align':align(A,canon), 'f75r_all':metrics75,
           'f75r_count_rows':len(canon),
           'f75r_P0_only':sum(x[1]=='P0' for x in canon),
           'discovery_and_prediction_word_in':same,
           'f75r_literal_triplet_starts':[i+1 for i,w in enumerate(windows(seq,3)) if w==NEXT],
           'f75r_upper_triplet_starts':u(upper),
           'f75r_o_a_k_t_upper_triplet_starts':u(flavor),
           'f75r_max_any_row':dict(normal=max(seq),upper=max(upper),flavor=max(flavor)),
           'other19':census(pg),
           'other19_normal_without_floating':census({p:[a for a in raw if a[1]!='Pb'] for p,raw in pg.items()})
        }
        if v=='ZL':
            b['other19_shuffle_all'] = shuffle(pg)
        output['versions'][v]=b
    print(json.dumps(output,sort_keys=True,indent=2))
if __name__=='__main__': main()
