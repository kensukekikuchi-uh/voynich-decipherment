#!/usr/bin/env python3
"""Independent, read-only local audit. Python 3.12, no network or original-module import."""
from collections import Counter, defaultdict
from functools import lru_cache
import gzip, hashlib, itertools, json, math, re, sys, unicodedata
from pathlib import Path

o, srcdir = map(Path, sys.argv[1:3])
manifest_expect = 'da293bdbe766717c45b46b1ff3788a2fc6a4c6446e0ba2f8bfed7a312c99ee83'
sha = lambda b: hashlib.sha256(b).hexdigest()
assert sha((o / 'SHA256SUMS').read_bytes()) == manifest_expect
source_spec = json.loads((o / 'sources.json').read_bytes())
for row in (o / 'SHA256SUMS').read_text().splitlines():
    expected, f = row.split(None, 1)
    assert sha((o / f).read_bytes()) == expected, f
input_check = {}
for key, spec in source_spec.items():
    if 'sha256' in spec:
        got = sha((srcdir / key).read_bytes())
        assert got == spec['sha256'], key
        input_check[key] = got

@lru_cache(None)
def ld(name):
    b = (srcdir / name).read_bytes()
    if name.endswith('.gz'):
        b = gzip.decompress(b)
    return b.decode('utf-8' if name.endswith('.conllu') else 'latin1').splitlines()

example = ['kshar', 'shoky', 'opcheear', 'ofadain', 'opsheolaiin', 'opydaiin']
latin = ['adparare', 'fervidus', 'patratitare', 'sali', 'opportuno', 'pisello']
forms_of_interest = latin + ['phaselo', 'passello']
def macr(s):
    return ''.join(c for c in unicodedata.normalize('NFD', s.casefold()) if not unicodedata.combining(c))
def norm(s):
    return macr(s).translate(str.maketrans({'h': '', 'j': 'i'}))

W = {}
def segment(s, loose_spaces=False):
    return list(filter(None, re.split(r'[.,]' if loose_spaces else r'[.]', s)))
# The interlinear file offsets align empty columns; not Hamidullin's escape glyphs.
H = defaultdict(dict)
for row in ld('text16e6.evt.gz'):
    fst, sep, body = row.partition('>')
    if sep and fst.startswith('<f58r.P.'):
        p, wit = fst[8:].split(';')
        if p.isdecimal():
            H[wit][int(p)] = body.lstrip()
for wit,d in sorted(H.items()):
    raw = d[26]
    text = re.sub(r'^\{[^}]*\}', '', raw).replace('!', '').replace('%', '').rstrip('=-')
    W[wit] = dict(raw=raw, paragraph_starts=[1] + sorted(p + 1 for p,s in d.items() if s.endswith('=') and p+1 in d),
                  dots=segment(text)[:7], dots_commas=segment(text, True)[:7])
for f, meta in source_spec.items():
    if meta['kind'] == 'ivtff':
        witnesses = {int(line.split(',')[0].removeprefix('<f58r.')):line.split('>',1)[1].strip()
                     for line in ld(f) if line.startswith('<f58r.') and 'P0>' in line}
        raw = witnesses[26]
        text = raw.replace('<%>', '')
        W[f] = dict(raw=raw, paragraph_starts=[p for p,s in witnesses.items() if '<%>' in s],
                    dots=segment(text)[:7], dots_commas=segment(text,True)[:7])
assert set(W) == {'H','F','m47fixzl.txt','IT2a-n.txt','VT0e-n.txt','RF1b-e.txt'}
for record in W.values():
    record['six_surface_equal'] = [i for i,(a,b) in enumerate(zip(record['dots'], example),1) if a==b]
    record['split_stable'] = record['dots']==record['dots_commas']
    assert len(record['dots']) == 7 and record['dots'][6] == 'podaiir'

# Closed matching requirements only: the language of the one original
# relaxed comparison, not a complete implementation of the author's model.
VOWELS = r'[aeio]*'
COMPOUNDS = ('aiin','ain','ch','sh')
cons = {
    'k':['d','t'], 'p':['f','p'], 'f':['s','ss'], 'd':['l','ll'], 'r':['r','rr'],
    'e':['c','t'], 'o':['v','b','u','y'], 'l':['m','n'],
    'a':['a'],'ain':['i'],'aiin':['o']
}
def atom(x, terminal, mode):
    if x == 'sh':
        vv = '[aeio]+' if mode else VOWELS
        return '(?:f|p)' + vv + '(?:r|rr)'
    if x == 'ch':
        return '[gcxtkq]' + VOWELS + '(?:r|rr)'
    if x == 'y':
        return ('[aeiou]' if mode else 'u?') + '(?:s|ss)' if terminal else '(?:s|ss)'
    if not mode and x in ('a','ain','aiin'):
        return ''
    if x not in cons:
        raise ValueError(x)
    return '(?:' + '|'.join(cons[x]) + ')'
@lru_cache(None)
def pattern(glyphs,mode=True):
    tokens = []
    while glyphs:
        lead = next((s for s in COMPOUNDS if glyphs.startswith(s)), glyphs[0])
        glyphs = glyphs[len(lead):]
        try:
            v = atom(lead, not glyphs, mode)
            if v:
                tokens.append(v)
        except ValueError:
            return None
    return re.compile(VOWELS + VOWELS.join(tokens) + VOWELS)

perm = list(itertools.permutations(range(6)))
def evaluate(witness, mask, visible, readings=latin):
    matrix = []
    for pos, glyphs in enumerate(witness,1):
        if pos in mask and glyphs.startswith('o'):
            glyphs=glyphs[1:]
        pat=pattern(glyphs, visible)
        matrix.append(None if pat is None else [j for j,w in enumerate(readings,1) if pat.fullmatch(norm(w))])
    if None in matrix:
        return dict(each=matrix, unknown=[i+1 for i,m in enumerate(matrix) if m is None],
                    ordering_counts_if_unknown_is_unsatisfied=None)
    scores=Counter(sum(y+1 in matrix[t] for t,y in enumerate(path)) for path in perm)
    return dict(each=matrix, ordered=sum(i+1 in m for i,m in enumerate(matrix)),
                derangement_histogram=dict(sorted(scores.items())),
                complete_orders=[list(j+1 for j in path) for path in perm if all(path[i]+1 in m for i,m in enumerate(matrix))])
M={}
masks=[list(x) for k in range(5) for x in itertools.combinations(range(3,7),k)]
for label, arr in {'public':example, **{k:v['dots'][:6] for k,v in W.items()}}.items():
    M[label] = {'visible':{''.join(map(str,z)) or 'none':evaluate(arr,z,True) for z in masks},
                'omit_nonconsonants':{''.join(map(str,z)) or 'none':evaluate(arr,z,False) for z in masks}}

pat_bank=[pattern(x.lstrip('o') if i>=2 else x) for i,x in enumerate(example)]
pat_any=re.compile('|'.join('(?:'+p.pattern+')' for p in pat_bank))
@lru_cache(165000)
def to_slot(word):
    if not pat_any.fullmatch(word):
        return ()
    return tuple(i for i,p in enumerate(pat_bank) if p.fullmatch(word))

# Compile the flat text tables, evaluate allowed distinct word spellings and
# per-parse support for the published strings separately.
DIMS={'N':6,'ADJ':7,'V':8}
def tables(dic,inf,suff):
    suffix = []
    endings = defaultdict(list)
    bad=[]
    for i, s in enumerate(ld(inf),1):
        before, _, _ = s.partition('--')
        f = before.split()
        if not f or f[0] not in DIMS:
            continue
        d = DIMS[f[0]]
        e = '' if f[d+1]=='0' else f[d+2].lower()
        if len(e) != int(f[d+1]):
            bad.append((i, e))
            continue
        endings[f[0]].append((i,f[1:d],int(f[d]),e))
    lns=ld(suff)
    for j,x in enumerate(lns[:-1],1):
        if not x.startswith('SUFFIX '):
            continue
        _, mid, *_=x.split()
        f=lns[j].split()
        if len(f)>4 and ((f[0]==f[2]=='V') or (f[0]==f[2]=='N' and mid=='ell')):
            suffix.append((j,mid,f[0],int(f[1]),f[2:-1],int(f[-1])))
    @lru_cache(None)
    def rule_for(pos,dc,var,g):
        ans=[]
        for i,code,key,e in endings[pos]:
            if code[0] not in ('0',dc) or code[1] not in ('0',var):
                continue
            if pos=='N' and code[-1] not in (g,'X') and (code[-1] != 'C' or g=='N'):
                continue
            if pos=='ADJ' and g != 'X' and code[-1] not in (g,'X'):
                continue
            ans.append((i,code,key,e))
        return ans
    return bad,suffix,rule_for

def key_accept(left,right,allow_zero=True):
    return (right == left or right == 0) or (allow_zero and left == 0 and right in (1,2))

def words(dic,inf,suff,counts=True):
    bad,suffix,rule = tables(dic,inf,suff)
    unique = [defaultdict(set) for _ in example]
    evidence={form:[] for form in forms_of_interest}
    roots=Counter()
    def enter(s,group,trace):
        if s in evidence:
            evidence[s].append(dict(class_=group,**trace))
        if counts:
            for p in to_slot(norm(s)):
                unique[p][group].add(s)
    for i, s in enumerate(ld(dic),1):
        f=s[76:100].split()
        if not f or f[0] not in DIMS:
            continue
        pos,dc,v,g = f[:4]
        roots[pos]+=1
        st={j+1: s[j*19:(j+1)*19].strip().lower() for j in range(4)}
        if not counts and not any(z and any(t.startswith(z) for t in forms_of_interest) for z in st.values()):
            continue
        for x,a,k,e in rule(pos,dc,v,g):
            z=st[k]
            if z != 'zzz' and z.isalpha():
                f=z+e
                enter(f,'plain',dict(dictionary=i, inflect=x, surface=z+'+'+e, root_key=k, pos=pos, tag=a) if f in evidence else None)
        if dc=='9' and v=='8':
            continue
        for j,mid,root,rk,(p,c,n,suffix_gender,*_),targetkey in suffix:
            z=st[rk]
            if root!=pos or not z.isalpha() or z=='zzz':
                continue
            if pos=='N' and g not in (suffix_gender,'X','C'):
                continue
            for x,a,k,e in rule(p,c,n,suffix_gender):
                f=z+mid+e
                real=key_accept(targetkey,k)
                enter(f,'derived' if real else 'key_ignored',
                      dict(dictionary=i, addon=j, inflect=x, surface='+'.join((z,mid,e)), root_key=rk, target_key=targetkey,
                           part=p, inflect_key=k, tag=a, no_zero_exemption=key_accept(targetkey,k,False)) if f in evidence else None)
    ns=[]
    for row in unique:
        a,b,c=(row[x] for x in ('plain','derived','key_ignored'))
        ns.append([len(a),len(a|b),len(a|b|c)])
    return dict(dictionary_rows=dict(sorted(roots.items())), bad_ending_lengths=bad,
                suffix_rows=[r[0] for r in suffix], distinct_by_slot_plain_allowed_relaxed=ns if counts else None,
                support=evidence,
                alternatives_ignoring_keys=[sorted(set().union(*c.values())) for c in unique] if counts else None,
                independent_cartesian_upper_count=math.prod(p[2] for p in ns) if counts else None)
a=words('m38whitaker.txt','m38inflect.txt','m60whiadd')
b=words('m60hisDICTLINE.GEN','m60hisINFLECTS.LAT','m60hisADDONS.LAT',False)

def ud(split):
    files=[f for f, m in source_spec.items() if m['kind']=='UD' and f.endswith(f'-{split}.conllu')]
    n=0; exact=Counter(); per=Counter(); maxrun=0; hits=[]
    for f in files:
        sentence=None; last=set()
        for row in ld(f):
            if not row or row.startswith('# sent_id'):
                last=set()
                if row: sentence=row.split('=',1)[1].strip()
                continue
            fs=row.split('\t')
            if len(fs)!=10 or not fs[0].isdigit():
                continue
            n+=1; raw=macr(fs[1])
            if raw in latin: exact[raw]+=1
            slots=to_slot(norm(raw)) if raw.isascii() and raw.isalpha() else ()
            now={(g,1) for g in slots}
            for g in slots:
                now |= {(g,run+1) for ix,run in last if ix==g-1}
                per[g+1]+=1
                hits.append((f,sentence,fs[0],g+1,raw))
            maxrun=max(maxrun,max((v for _,v in now),default=0))
            last=now
    return dict(N=n, ordered_adjacent_max=maxrun, actual_exact={x:exact[x] for x in latin},
                accepted_slot_counts=dict(sorted(per.items())), accepted=hits)
U={s:ud(s) for s in ('train','test')}

# Validate the held visual control panels against the frozen transcriptions as
# a consistency check, not a new observation or a fit to predicted semantics.
locs=['r21.6','v25.1','r26.5','v24.2','v21.3','v21.1','v20.1','v35.2','v20.3','v35.1','r21.3','r26.4','r17.3','r26.6']
lookup={}
for f,meta in source_spec.items():
    if meta['kind'] != 'ivtff':
        continue
    local={}
    for line in ld(f):
        if not line.startswith(('<f58r.', '<f58v.')) or not 'P0>' in line:
            continue
        loc, tail=line[4:].split(',',1)
        local[loc] = segment(tail.split('>',1)[1].strip().replace('<%>',''),True)
    counts_v=[]
    for loc in locs:
        s,n=loc.split('.')
        w=local[s[0]+'.'+s[1:]][int(n)-1]
        assert (ma:=re.search('a(i+)n$',w)), (loc,f,w)
        counts_v.append(len(ma[1]))
    lookup[f]=counts_v
Control={'loc':locs,'version_terminal_i':lookup}
assert all(d == next(iter(lookup.values())) for d in lookup.values())

res=dict(verification={'frozen_manifest':manifest_expect, 'hashed_inputs':len(input_check)},
         transcription=W, mask_grid=M, substitution_control={v:evaluate(example,[3,4,5,6],True,latin[:5]+[v]) for v in ('phaselo','passello')}, current=a,old=b,suffix_visual_controls=Control,ud=U)
print(json.dumps(res,indent=2,ensure_ascii=False,sort_keys=True))
