#!/usr/bin/env python3
"""Independent finite-string coverage, IVTFF boundary/label sensitivity, and null geometry."""
from argparse import ArgumentParser
from collections import Counter
from hashlib import sha256
from itertools import permutations
import json
from pathlib import Path
import re

EDITIONS = {'ZL':'m47fixzl.txt','IT':'IT2a-n.txt','RF':'RF1b-e.txt','VT':'VT0e-n.txt'}
UNREAD = re.compile(r'[a-z]+\Z',re.ASCII)
TAG = re.compile(r'<([^>]+)>')
ALT = re.compile(r'\[([^\[\]]+)\]')


def hexdigest(p):
    return sha256(p.read_bytes()).hexdigest()


def edition(p):
    raw=p.read_text(encoding='latin-1').splitlines()
    # No physical line continuations are present in these four exact editions.
    assert all(not line.startswith('/') for line in raw)
    for row in raw:
        if not row.startswith('<f'):
            continue
        loc, sep, body = row[1:].partition('>')
        loc, comma, code = loc.rpartition(',')
        if not comma:
            continue
        assert sep and len(code)==3 and loc.split('.')[-1].isdecimal() and not body.endswith('/')
        yield loc,code[1:],body.strip()


def tokens(body, weak_space=False, empty_alt=False):
    # IVTFF both <-> and <~> imply space; both are kept even though other tags are removed.
    s=TAG.sub(lambda m:'.' if m[1] in {'-','~'} else '',body)
    def pick(m):
        a,sep,b=m[1].partition(':')
        return a if sep and (empty_alt or (a and b)) else m[0]
    s=ALT.sub(pick,s).translate(str.maketrans('','','{}!\''))
    return [x for x in s.replace(',', '.' if weak_space else '').split('.') if x]


def entries(path):
    raw=path.read_text()
    try:
        obj=json.loads(raw)
    except json.JSONDecodeError:
        # In this exact distributed data, the only non-JSON lines are // comments.
        obj=json.loads('\n'.join(line for line in raw.splitlines() if not line.lstrip().startswith('//')))
    rows=obj['morphemes']
    keys=[tuple(sorted(set(r)&{'eva','suffix'})) for r in rows]
    assert all(len(x)==1 for x in keys)
    s={r['eva'] for r in rows if 'eva' in r}; tails={r['suffix'] for r in rows if 'suffix' in r}
    assert len(s)+len(tails)==len(rows) and s.isdisjoint(tails) and all(UNREAD.fullmatch(ch) for ch in s|tails)
    return s,tails,obj['recursion_cap']


def follow(text, stock):
    # Non-greedy prefix reachability computed recursively from the left.
    pref=tuple(sorted((x for x in stock if text.startswith(x)),key=len))
    return pref


def reachable_word(stock):
    byfirst={a:tuple(w for w in stock if w.startswith(a)) for a in set(w[0] for w in stock)}
    def parser(word):
        stack=[0]
        seen={0}
        while stack:
            i=stack.pop()
            for w in byfirst.get(word[i], ()):
                if not word.startswith(w,i):
                    continue
                j=i+len(w)
                if j==len(word):
                    return True
                if j not in seen:
                    seen.add(j);stack.append(j)
        return False
    return parser


def coverage(fs, root, tails, cap):
    allparse=reachable_word(root|tails)
    rx=re.compile('(?:'+'|'.join(sorted(root))+')(?:'+'|'.join(sorted(tails))+'){0,'+str(cap)+r'}\Z',re.ASCII)
    good=Counter()
    used=Counter()
    for tok,n in fs.items():
        matches=(True,tok in root,bool(rx.fullmatch(tok)),allparse(tok))
        assert matches[1] <= matches[2] <= matches[3]  # acceptances nested
        for col,m in zip(('all','exact','plus_suffix','unlimited'),matches):
            if m:
                good[col]+=n;used[col]+=1
    return {k:{'tokens':good[k],'types':used[k]} for k in ('all','exact','plus_suffix','unlimited')}


def diagnostic_editions(d, original, pos, root, tails, cap, compounds):
    out={}
    loose=reachable_word(root|tails)
    P=pos['panels']
    all_labels={}
    for ed,f in EDITIONS.items():
        rows=list(edition(d/f))
        out[ed]={'header':(d/f).read_text(encoding='latin-1').splitlines()[0],
                 'intralocus_breaks':{sym:sum(x[2].count(sym) for x in rows) for sym in ('<->','<~>')}}
        for pol,weak,empty_alt in [('weak_join',False,False),('weak_split',True,False),
                                   ('weak_join_allow_empty_first_alternative',False,True)]:
            fs=Counter(); body=Counter(); unknown=0; labels={};hits={}
            kinds=Counter(); ros=Counter(); ros_singles=Counter()
            for loc,kind,raw in rows:
                if loc=='f89v2.26':
                    continue
                page=loc.split('.')[0]
                ws=tokens(raw,weak,empty_alt)
                for w in ws:
                    if UNREAD.fullmatch(w):
                        fs[w]+=1
                        if kind.startswith('P'):
                            body[w]+=1
                    else:
                        unknown+=1
                if page in P:
                    kinds[kind]+=1
                    if kind=='Lz':
                        assert loc not in labels
                        labels[loc]=ws
                if page=='fRos':
                    ros[kind]+=1
                    if kind.startswith('L') and len(ws)==1:
                        ros_singles.update(ws)
            rs=coverage(fs,root,tails,cap)
            body_only=coverage(body,root,tails,cap)
            if pol=='weak_join':
                o=original['editions'][ed]['counts']['m53p50.txt']
                assert all(rs[k]==o[k] for k in rs),(ed,rs,o)
                assert unknown==original['editions'][ed]['non_ascii_lower_or_unclear']
                assert kinds==original['editions'][ed]['panel_kinds']
            six={w:[fs[w],sum(v*k.count(w) for k,v in fs.items())] for w in compounds}
            a=rs['unlimited']['tokens']; n=rs['all']['tokens']
            blocked=Counter({k:v for k,v in fs.items() if not loose(k) and not follow(k,root|tails)})
            out[ed][pol]={
                'counts':rs,'paragraph_unlimited':[body_only['unlimited']['tokens'],body_only['all']['tokens']],
                'unclear_tokens':unknown,'optimistically_covered_if_all_unclear_count':[a+unknown,n+unknown],
                'top_no_public_piece_at_start':sorted(blocked.items(),key=lambda r:(-r[1],r[0]))[:6],
                'compounds_in_release_order_exact_or_fragment_tallies':six,
                'compounds_aggregate_exact_or_fragment_tallies':[sum(z[i] for z in six.values()) for i in (0,1)],
                'zodiac_types':dict(kinds),'rosettes_types':dict(ros),
                'nine_exact_single_rosettes_labels':{r[1]:ros_singles[r[1]] for r in pos['stars'] if ros_singles[r[1]]},
            }
            all_labels.setdefault(pol,{})[ed]=labels
    return out,all_labels


def sign_test(labels,pos):
    keys=labels['ZL'].keys()&labels['IT'].keys()
    agree={k:labels['ZL'][k] for k in keys if labels['ZL'][k]==labels['IT'][k]}
    panels=pos['panels']
    words=[r[1] for r in pos['stars']]
    expected=[r[2] if r[-1] else None for r in pos['stars']]
    candidates={w:sorted(k for k,ws in agree.items() if ws==[w]) for w in words}
    forms=[{panels[k.split('.')[0]] for k in candidates[w]} for w in words]
    unique=Counter(); any_sign=Counter()
    for order in permutations(range(9)):
        perm=[expected[j] for j in order]
        unique[sum(s is not None and f=={s} for s,f in zip(perm,forms))]+=1
        any_sign[sum(s is not None and s in f for s,f in zip(perm,forms))]+=1
    return {
        'shared':len(keys),'agreed':len(agree),'agreed_one':sum(len(x)==1 for x in agree.values()),
        'loci':candidates, 'unique_obs':sum(s is not None and f=={s} for s,f in zip(expected,forms)),
        'unique_null':dict(sorted(unique.items())),
        'allow_other_signs_obs':sum(s is not None and s in f for s,f in zip(expected,forms)),
        'allow_other_signs_null':dict(sorted(any_sign.items())),
    }


def main():
    ap=ArgumentParser();ap.add_argument('data',type=Path);ap.add_argument('frozen',type=Path);arg=ap.parse_args()
    d,src=arg.data,arg.frozen
    sources=json.loads((src/'sources.json').read_text())
    assert all(hexdigest(d/name)==v['sha256'] for name,v in sources.items())
    pub=entries(d/'m53p50.txt'); side=entries(d/'m53p0.txt')
    pos=json.loads((src/'POSITIONS.json').read_text()); original=json.loads((src/'result.json').read_text())
    compounds=[json.loads(x.strip().rstrip(','))['eva'] for x in (d/'m53p0.txt').read_text().splitlines()[53:59]]
    counts, labels=diagnostic_editions(d,original,pos,*pub,compounds)
    z={p:sign_test(l,pos) for p,l in labels.items()}
    actual=z['weak_join']; raw=original['consensus']
    assert actual['loci']==raw['single_locus']
    assert (actual['shared'],actual['agreed'],actual['agreed_one'])==tuple(raw[key] for key in ('shared','agreed','agreed_one'))
    assert actual['unique_obs']==raw['score']['main']['unique'] and actual['unique_null']=={int(k):n for k,n in raw['score']['main']['histogram'].items()}
    geom=src.parent/'round4-zodiac-layers'/'geometry.json'
    g=json.loads(geom.read_text())
    out=dict(stock={'public_key':len(pub[0]),'side':len(side[0]),
                    'joint':len(pub[0]|side[0]),'shared_unique':len(pub[0]&side[0]),
                    'suffixes':sorted(pub[1]),'cap':pub[2]}, editions=counts, zodiac=z,
             geometry_sha256=hexdigest(geom), same_panel_names=set(g['data'])==set(pos['panels']))
    print(json.dumps(out,ensure_ascii=False,sort_keys=True,indent=2))


if __name__=='__main__':
    main()
