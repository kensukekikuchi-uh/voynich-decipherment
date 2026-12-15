#!/usr/bin/env python3
"""Independent, read-only audit of R41 and equivalent checks printed as JSON."""
from collections import Counter, defaultdict
from decimal import Decimal as D, ROUND_HALF_UP
from hashlib import sha256
import json
from pathlib import Path
import re
import sys

here = Path(__file__).resolve().parent
artifact = Path(sys.argv[1]) if len(sys.argv) > 1 else here.parent / 'round41-values'
data = Path(sys.argv[2]) if len(sys.argv) > 2 else here.parent.parent / 'voy_marginal'
want = 'ac8a675029cab2fb22700aab7be1132d41c2b31fb93341c2f41937c2a0e1e0bd'

def digest(p):
    return sha256(p.read_bytes()).hexdigest()

def check_hashes():
    assert digest(artifact/'SHA256SUMS') == want
    packed = [row.split('  ', 1) for row in (artifact/'SHA256SUMS').read_text().splitlines()]
    for s, name in packed:
        assert digest(artifact/name) == s, name
    inputs = json.loads((artifact/'inputs.json').read_text())
    for name, meta in inputs.items():
        assert digest(data/name) == meta['sha256'], name
    return len(packed), len(inputs)

def panels(fn):
    """Parse panel, locus and body header independently; no import from R41."""
    lines = fn.read_bytes().decode('iso-8859-1').splitlines()
    p, loci = [], defaultdict(list)
    for ln in lines:
        if not ln.startswith('<'):
            continue
        tag, sep, rhs = ln[1:].partition('>')
        if not sep:
            continue
        before, comma, klass = tag.partition(',')
        surface, dot, lin = before.partition('.')
        if not re.fullmatch('f[0-9]+[rv][0-9]*', surface):
            continue
        if not dot and not comma:
            p.append(surface)
        if dot and comma and lin.isdecimal() and re.fullmatch(r'[@*+=][a-zA-Z][a-zA-Z0-9]*', klass):
            assert p[-1] == surface
            loci[surface].append((before, klass[1:], rhs))
    assert len(p) == len(set(p))
    return lines[0], p, loci

def strip_tags(s, plant_break_boundary=False):
    parts = s.split('<')
    out = [parts[0]]
    for q in parts[1:]:
        lang, sep, suffix = q.partition('>')
        if sep:
            if plant_break_boundary and lang == '-':
                out.append('.')
            out.append(suffix)
    return ''.join(out).translate(str.maketrans('', '', '{}'))

def pieces(t, strict=False):
    z = strip_tags(t, plant_break_boundary=strict)
    if strict:
        src = z.split('.')
    else:
        src = []
        for i, part in enumerate(z.split('[')):
            if not i:
                src.append(part)
            else:
                alt, end, tail = part.partition(']')
                src.append(alt.split(':', 1)[0] + tail if end else '[' + part)
        src = ''.join(src).replace('?', '').replace(',', '.').split('.')
    for tok in src:
        tok = tok.strip()
        if (tok and (not tok.startswith('@') or not tok.endswith(';') or not tok[1:-1].isdecimal())
            and (not strict or (tok.isalpha() and tok.isascii()))):
            yield tok

def parse(fn, strict=False):
    head, p, l = panels(fn)
    assert 'Eva' in head
    return p, [(face, line, k, s) for face in p for line,k,body in l[face] for s in pieces(body, strict)]

def appearance(p, tokens):
    vowels = [(a, b, t) for a, b, k, t in tokens if t[0].lower() in 'vxmi']
    per = Counter(a for a, b, t in vowels)
    key = (vowels, set(per))
    return key, dict(panels=len(p), tokens=len(tokens), hits=len(vowels),
                     opener_counts=dict(sorted(Counter(t[0] for _, _, t in vowels).items())),
                     hit_panels=len(per), top=per.most_common(2),
                     f57v_single=sum(a=='f57v' and len(t)==1 for a,b,t in vowels),
                     f57v_multi=[t for a,b,t in vowels if a=='f57v' and len(t)>1],
                     f57v_3=sum(b=='f57v.3' for a,b,t in vowels),
                     nonf57v_single=sum(a!='f57v' and len(t)==1 for a,b,t in vowels),
                     nonf57v_multi=sum(a!='f57v' and len(t)>1 for a,b,t in vowels))

def numbers():
    # Rounded O/E conditional on one simple pooled denominator.
    N=11746
    rv = {}
    for g,num,den,r in [('v',9,9,'31.5'),('x',7,8,'27.5'),('m',6,9,'20.9'),('i',1,3,'10.5')]:
        rv[g] = [p for p in range(1,N) if (D(num*N)/D(den*p)).quantize(D('.1'),rounding=ROUND_HALF_UP)==D(r)]
    return rv, sorted(set.intersection(*(set(v) for v in rv.values())))

def pad_value(x):
    if x.isdecimal():
        return int(x)
    if x.endswith('?'):
        return None
    return sum(dict(i=1,v=5,x=10)[c] for c in x)

def main():
    n1,n2 = check_hashes()
    ff = 'ZL_ivtff_2b ZL3b-n IT2a-n RF1b-e VT0e-n'.split()
    fp = lambda name: data/(name+'.txt')
    p, full = parse(fp(ff[0]))
    _, conservative = parse(fp(ff[0]),True)
    (a, presence), headline = appearance(p,full)
    _, strict = appearance(p,conservative)
    assert headline['panels']==226 and headline['tokens']==38010 and headline['hit_panels']==29 and headline['hits']==59
    assert headline['top']==[('f57v',23),('f66r',4)]
    assert headline['f57v_single']==21 and headline['f57v_3']==13 and headline['f57v_multi']==['vs','vo']
    assert strict['hit_panels']==17 and strict['top'][0]==('f57v',21)
    _,_,raw = panels(fp(ff[0]))
    t = next(b for line,k,b in raw['f57v'] if line=='f57v.3')
    line = strip_tags(t).strip().replace('[d:j]','d')
    repeat = re.split(r'@172;\.?', line)
    assert repeat[-1] == ''
    cyc = [x.strip('.').split('.')+['@172;'] for x in repeat[:-1]]
    assert len(cyc)==4 and all(len(s)==17 for s in cyc)
    cyc_pos={n:[s[n-1] for s in cyc] for n in (3,5,6,8,9,16)}
    assert cyc_pos[5]==['v']*4 and cyc_pos[6]==['x']*4 and cyc_pos[8]==['m']*4 and cyc_pos[16]==['I','c','c','c']

    # Verification that slightly different EVAs still give f17r.10/mol;
    # retain identical line anchors and check the match is final and unique on each.
    variants={}
    pools=[]
    for fn in ff:
        pp, rr = parse(fp(fn),True)
        final=[s for f,l,k,s in rr if l=='f17r.10']
        assert final[-1]=='mol' and final.count('mol')==1
        hist=Counter(s for f,l,k,s in rr if l=='f57v.3')
        variants[fn]=dict(f17r10_final=final[-1], f57v3_vxmkI={x:hist[x] for x in 'vxmkI'})
        pools.append({(l,s) for f,l,k,s in rr if f!='f57v' and k.startswith('P') and len(s)>1 and s[0].lower() in 'vxmi'})
    common=set.intersection(*pools)
    first=next((l,s) for f,l,k,s in conservative if (l,s) in common)
    assert first==('f17r.10','mol')
    assert 'v101' in panels(fp('GC2a-n'))[0]

    dots, common_n = numbers()
    assert not common_n
    v = json.loads((artifact/'readers.json').read_text())
    learned=[tuple(map(pad_value,q)) for q in v['locked_train']]
    held={n:tuple(map(pad_value,x[1:])) if isinstance(x,list) else None
          for n,x in v['heldout'].items()}
    known=[x for x in held.values() if x is not None]
    assert len(held)==8 and len(known)==5
    assert not (set(learned) & set(known))
    assert all(x[:3] not in [q[:3] for q in learned] for x in known[-3:])
    as3_first = sum(x[0]==3 for x in known)
    partial3 = sum(any(x[:3]==y[:3] for y in learned) for x in known)
    assert as3_first==3 and partial3==2
    return dict(package=want, source_files_checked=n1, input_files_checked=n2,
                headline=headline, conservative=strict, f57v3_lengths=[len(s) for s in cyc],
                f57v3_positions=cyc_pos, original_APPLY03_lower_bound_content_panels=len(presence)-18,
                conditional_rounding=dots, common_probed_denominator=common_n,
                alternate_transcripts=variants, all5_first_common=first, all5_common_count=len(common),
                historical_calibration_integer=learned, historical_heldout_integer=held,
                historical_exact_4=0, historical_after_z_removal=partial3, historical_a_3=as3_first)

if __name__ == '__main__':
    print(json.dumps(main(), ensure_ascii=False,indent=2))
