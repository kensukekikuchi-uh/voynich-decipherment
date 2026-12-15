"""Independent Comegys comparison-table checks; no retrieval or input changes."""
import hashlib
import json
import re
import string
import sys
import unicodedata as ud
from collections import Counter, defaultdict
from functools import cache
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROUND = Path(sys.argv[1]) if len(sys.argv)>1 else HERE.parent/'round42-comegys'
DATA = Path(sys.argv[2]) if len(sys.argv)>2 else HERE.parent.parent/'voy_marginal'
ORIGINAL = '8a23c909e5f7a4b488dedee920f0af2aa530ce2e7571ed7d291298e1ea60a45f'
VERSIONS = 'ZL3b-n.txt', 'IT2a-n.txt'
# Manually transcribed left column of source PDF pp.5–10, not loaded from the author of round42.
# Printed p.6 f(m) is stored as one EVA f for this restricted hypothesis.
TABLE = {
    'a': ('a',), 'b': ('d',), 'c': ('c',), 'd': ('s',),
    'e': ('c',), 'f': ('ts',), 'g': ('ch',), 'h': ('r','i','ç'), 'i': ('i',),
    'j': ('s',), 'k': ('tl',), 'l': ('e',), 'm': ('ts',), 'n': ('o',),
    'o': ('o',), 'p': ('ts',), 'q': ('t',), 'r': ('l','r'),
    's': ('l',), 't': ('tl',), 'u': ('a~',), 'v': ('~',),
    'x': ('x',), 'y': ('y',), 'z': ('tl',),
}
A = set(TABLE)

def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def verify_inputs():
    assert sha(ROUND/'SHA256SUMS') == ORIGINAL
    rows = [x.split() for x in (ROUND/'SHA256SUMS').read_text().splitlines()]
    assert len(rows) == 19
    for digest, name in rows:
        assert sha(ROUND/name) == digest, name
    source = json.loads((ROUND/'inputs.json').read_text())
    assert len(source) == 86
    for name, record in source.items():
        assert sha(DATA/name) == record['sha256'], name
    return dict(original_manifest=ORIGINAL, original_files=len(rows), raw_files=len(source))

def target_letters(with_h=False):
    return set(''.join(v for values in TABLE.values() for v in values)) | ({'h'} if with_h else set())

@cache
def backform(term, with_h=False):
    paths = [set() for _ in range(len(term)+1)]
    paths[0].add('')
    for end in range(1,len(term)+1):
        for i in range(max(0,end-2),end):
            segment = term[i:end]
            for eva, choices in TABLE.items():
                possible = segment in choices or (with_h and segment=='h' and eva in ('r','s'))
                if possible:
                    paths[end].update(p+eva for p in paths[i])
    return frozenset(paths[-1])

def tokens(version):
    area = None
    for raw in (DATA/version).read_bytes().decode('latin1').splitlines():
        if not raw.startswith('<f') or '>' not in raw:
            continue
        label, tail = raw[1:].split('>',1)
        if ',' not in label and (mark:=re.search(r'\$I=(\w)',tail)):
            area=mark[1]
        if ',' not in label:
            continue
        locus,kind=label.split(',',1)
        if not re.fullmatch(r'f[^.]+\.\d+',locus) or len(kind)!=3 or locus=='f89v2.26':
            continue
        t=kind[-2:]
        tail=re.sub(r'<(?:![^>]*|%|\$)>','',tail.lstrip()).replace('<->','.')
        for ordinal, term in enumerate(tail.split('.'),1):
            if term:
                yield locus, ('ALL',) + (('H.P0',) if (area,t)==('H','P0') else ()) + (('P.Lf',) if (area,t)==('P','Lf') else ()), ordinal, term

def endpoints(pieces, tails):
    # Every interval between two hard-or-optional boundaries may be the word
    # that ends at that endpoint; count an endpoint only once.
    return sum(any(''.join(pieces[i:j]).endswith(tails) for i in range(j))
               for j in range(1,len(pieces)+1))

def eva_tables(version,tails):
    counts=defaultdict(Counter)
    lookup={key:defaultdict(set) for key in ('strict','joined')}
    delta=[]
    for locus,groups,ordinal,w in tokens(version):
        strict=set(w)<=A
        terminal=strict and w.endswith(tails)
        pieces=w.split(',')
        readable=set(w)<=A|{','} and not (set(w)&{'u','v'})
        medium=sum(p.endswith(tails) for p in pieces) if readable else len(pieces)
        cross=endpoints(pieces,tails) if readable else len(pieces)
        if medium != cross and 'H.P0' in groups:
            delta.append((locus,ordinal,w,medium,cross))
        for group in groups:
            counts[group].update(dict(
                hard=1, strict=int(strict), strict_tl=int(terminal),
                broad=len(pieces)*int(not strict or bool(set(w)&{'u','v'}) or terminal),
                medium=medium, medium_with_optional_joins=cross,
            ))
            if strict:
                lookup['strict'][group].add((locus,w))
            if set(w)<=A|{','}:
                for i in range(len(pieces)):
                    for j in range(i+1,len(pieces)+1):
                        x=''.join(pieces[i:j])
                        if x:
                            lookup['joined'][group].add((locus,x))
    return counts, lookup, delta

def folios(start):
    for n in range(start,start+10):
        yield str(n)+'r'
        yield str(n)+'v'

def get(prefix, folio, col):
    html=(DATA/f'{prefix}{folio}.html').read_text()
    metadata=json.loads(re.search(r'<script id="__NEXT_DATA__"[^>]*>(.*?)</script>',html,re.S)[1])
    payload=metadata['props']['pageProps']['data']
    assert str(payload['book_number'])=='11' and payload['folio']==folio
    rows=[r['markdown'] for r in payload['texts'].get(col+'_col',()) if r['type']=='transcription']
    assert len(rows) <= 1
    return rows[0] if rows else None

def segments(s,clean=False):
    if clean:
        s=re.sub(r'^\[\^.*$', '', s, flags=re.M)
        s=re.sub(r'\S*\[.*?\]\S*',' ',s,flags=re.S)
    # Preserve indices of separators, for independent adjacency check.
    text=ud.normalize('NFC',s.lower())
    masked=''.join(c if ud.category(c)[0]=='M' or c.isalpha() and 'LATIN' in ud.name(c,'') else ' ' for c in text)
    return text, list(re.finditer(r'[^ ]+',masked))

def historical():
    pool=Counter()
    summaries={}
    for start in (117,196):
        for col in ('nahuatl','spanish'):
            for clean in (False,True):
                cf=Counter()
                for folio in folios(start):
                    s=get('m42get',folio,col)
                    if s is None: continue
                    sequence=[m[0] for m in segments(s,clean)[1]]
                    cf.update(dict(pages=1,tokens=len(sequence),tl=sum(x.endswith('tl') for x in sequence),
                                   pages_with_tl=int(any(x.endswith('tl') for x in sequence))))
                    if col=='nahuatl' and not clean:
                        pool.update(sequence)
                summaries[f'{start}.{col}.{int(clean)}']=dict(cf)
    return pool,summaries

def indexed_matches(pool, lookups, with_h, typ, boundary):
    def maps(x):
        return (typ=='tl' and x.endswith('tl') or typ=='3+' and len(x)>=3) and backform(x,with_h)
    inverse=defaultdict(set)
    eligible=set()
    count=0
    for word,n in pool.items():
        codes=maps(word)
        if not codes: continue
        count+=n
        eligible.add(word)
        for code in codes:
            inverse[code].add(word)
    matches={}
    for group in ('ALL','H.P0','P.Lf'):
        result={}
        for code_set in tuple(lookups)+('common',):
            refs=lookups[code_set][boundary][group] if code_set in lookups else set.intersection(*(z[boundary][group] for z in lookups.values()))
            observed=[(loc,code,w) for loc,code in refs for w in inverse.get(code,())]
            result[code_set]={'place_count':len({(loc,code) for loc,code,w in observed}),
                        'types':sorted({w for loc,code,w in observed})}
            if group=='P.Lf' and code_set=='common':
                result[code_set]['exact']=sorted(observed)
        matches[group]=result
    return dict(types=len(eligible),tokens=count,encodings=sum(len(x) for x in inverse.values()),
                tests=matches)

def heldout():
    event=[]
    totals=Counter()
    absent=[]
    for start in (127,206):
        for folio in folios(start):
            s=get('m42x',folio,'nahuatl')
            if s is None:
                absent.append(folio)
                continue
            text,seq=segments(s)
            totals.update(pages=1,tokens=len(seq)); totals[f'{start}_words']+=len(seq)
            for j,m in enumerate(seq):
                if m[0]!='aio': continue
                pairs=[]
                for k in (j-1,j+1):
                    if not 0<=k<len(seq): continue
                    near=seq[k]
                    first,last=sorted((near,m),key=lambda x:x.start())
                    gap=text[first.end():last.start()]
                    valid=(len(near[0])>=3 and near[0]!='aio'
                           and bool(re.fullmatch(r'[ \t,]+',gap))
                           and not text[max(0,first.start()-1):first.start()]=='['
                           and not text[last.end():last.end()+1]==']')
                    possible=backform(near[0])
                    pairs.append(dict(side='left' if k<j else 'right', adjacent=near[0],gap=gap,
                                      valid=valid, codes=len(possible),
                                      missing_symbols=sorted(set(near[0])-target_letters())))
                    totals['pairs']+=valid; totals['covered_pairs']+=valid and bool(possible)
                event.append(dict(folio=folio,one_based_word=j+1,pairs=pairs))
    return dict(absent=absent,totals=dict(totals),events=event,
                transfer='not entered' if not totals['covered_pairs'] else 'requires execution')

def main():
    freeze=verify_inputs()
    tails=tuple(sorted(backform('tl'),key=lambda x:(len(x),x)))
    assert tails==('k','t','z','qr','qs')
    assert sum(x.endswith(tails) for x in ('q','r'))==0 < endpoints(['q','r'],tails)==1
    rows,lookups,join_delta={},{},{}
    for version in VERSIONS:
        rows[version],lookups[version],join_delta[version]=eva_tables(version,tails)
    pool,summary=historical()
    matches={}
    for h in (False,True):
        for b in ('strict','joined'):
            for t in ('tl','3+'):
                matches[f'{t}.{int(h)}.{b}']=indexed_matches(pool,lookups,h,t,b)
    hold=heldout()
    lexical=['auiacaxochitl','cahuitl','ocelotl','acatl','yehuatl','xochitl','chalchiuhocoxochitl']
    output=dict(freeze=freeze,tl_backform=list(tails),historical=summary,
                historical_fits={'all':sum(n for w,n in pool.items() if backform(w)),
                                 'all_with_h':sum(n for w,n in pool.items() if backform(w,True))},
                examples={w:len(backform(w)) for w in lexical},
                eva_rows=rows,join_delta=join_delta,matches=matches,heldout=hold,
                aio_codes=sorted(backform('aio')))
    # Lock cross-checks against the published aggregates without importing any round42 code.
    established=json.loads((ROUND/'counts.json').read_text())
    for version in VERSIONS:
        for g in ['H.P0','P.Lf','ALL']:
            n=rows[version][g]
            o=established['ms408'][version]['group'][g]
            for a,b in [('hard','units'),('strict','N'),('strict_tl','tl'),('broad','loose'),('medium','medium')]:
                assert n[a]==o.get(b,0),(version,g,a,n[a],o.get(b,0))
    for case in ('tl.0.strict','tl.0.joined','tl.1.strict','tl.1.joined'):
        assert all(not study['place_count'] for study in matches[case]['tests']['ALL'].values())
    k=matches['3+.0.strict']
    assert (k['types'],k['encodings'])==(197,14834)
    assert all(k['tests'][i]['common']['types']==['aio'] for i in ('ALL','H.P0','P.Lf'))
    assert [k['tests'][i]['common']['place_count'] for i in ('ALL','H.P0','P.Lf')]==[52,6,1]
    assert hold['absent']==['134r'] and hold['totals']['tokens']==3999
    print(json.dumps(output, sort_keys=True, indent=2, ensure_ascii=False))

if __name__=='__main__':
    main()
