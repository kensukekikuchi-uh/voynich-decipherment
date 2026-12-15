"""Pre-registered base-3 frame test. No plaintext recovery or generic language claim."""
from __future__ import annotations
from argparse import ArgumentParser
from collections import Counter
from dataclasses import dataclass
from hashlib import sha256
import itertools
import json
from pathlib import Path
import re

ABC='acdefghiklmnopqrst y'.replace(' ','')
assert len(ABC)==19 and len(set(ABC))==19
UNIT=re.compile(r'ckh|cth|cph|cfh|ch|sh|['+ABC+']')
GOOD=re.compile(r'['+ABC+r'.,]+\Z')
P_TYPES=set(('P0','P1','Pb','Pc','Pr','Pt'))
TAIL=set(('Pt','Pc','Pr'))
LOC=re.compile(r'^<(f[^.,>]+)\.(\d+),(\W)([A-Z][a-z0-9])>\s+(.*?)\s*$')
PAGE=re.compile(r'^<(f[^.,>]+)>\s*(?:<!(.*)>)?\s*$')
COMMENT=re.compile(r'<![^>]*>|<@[A-Z]=[^>]*>')
DRAW=re.compile(r'<[-~]>')
VAR=re.compile(r'\$([A-Z])=([^ >]+)')
MAP_5={'f':'id','m':'id','q':'ie','n':'i','g':'cd'}
MAP_10={**MAP_5,'r':'si','t':'ql','p':'qd','d':'ey','k':'il'}
MODES={'bare':{},'narrow':MAP_5,'broad':MAP_10,'broade':{**MAP_10,'f':'ide','p':'qde'}}
HOME=Path(__file__).resolve().parent

@dataclass(frozen=True)
class Locus:
    f:str; n:int; typ:str; sector:str; st:bool; en:bool; txt:str
    @property
    def id(self):
        return f'{self.f}.{self.n}'
    @property
    def part(self):
        return 'early' if int(re.match(r'^f(\d+)',self.f)[1])<=56 else 'held'

def logical_lines(text):
    pending=''
    for row in text.splitlines():
        if pending:
            assert row.startswith('/'),repr(row[:90])
            row=pending+row[1:].lstrip()
            pending=''
        if row.endswith('/') and not row.startswith('#'):
            pending=row[:-1].rstrip()
        else:
            yield row
    assert not pending

def read(text):
    all_loci=[]; here=''; meta={}; bad=Counter()
    for row in logical_lines(text):
        t=row.strip()
        if not t or t.startswith('#'):
            continue
        m=PAGE.fullmatch(t)
        if m:
            here=m[1]
            meta=dict(VAR.findall(m[2] or ''))
            continue
        m=LOC.fullmatch(t)
        if not m:
            bad['unrecognised row']+=1
            continue
        f,n,mark,typ,s=m.groups()
        if mark=='!':
            bad['invalid locus']+=1
            continue
        if not re.match(r'^f\d+',f):
            bad['unindexed folio']+=1
            continue
        assert f==here,(f,here)
        for var,val in re.findall(r'<@([A-Z])=([^>]+)>',s):
            meta[var]=val
        s=COMMENT.sub('',s).strip()
        st=s.startswith('<%>'); en=s.endswith('<$>')
        if st:s=s[3:]
        if en:s=s[:-3]
        all_loci.append(Locus(f,int(n),typ,meta.get('I','?'),st,en,s.strip()))
    return all_loci,bad

def words(rec,bridge):
    if not bridge and DRAW.search(rec.txt):
        return None
    s=DRAW.sub('.',rec.txt)
    if not GOOD.fullmatch(s):
        return None
    return s

def take(rec,typ,bridge):
    s=words(rec,bridge)
    if s is None: return None
    if typ=='eva':
        return list(s.replace('.','').replace(',',''))
    if typ=='bench_join':
        s=s.replace(',','')
    elif typ=='bench_split':
        s=s.replace(',','.')
    else:
        raise ValueError(typ)
    return [a for w in s.split('.') for a in UNIT.findall(w)]

def lines(items,mode):
    result=[]
    for item in items:
        if item.typ not in P_TYPES or mode=='plain' and item.typ!='P0':
            continue
        if mode=='physical' and item.typ=='Pt':
            if result:
                old=result[-1][-1]
                if old.f==item.f and old.n+1==item.n and not old.en and not item.st and old.typ!='Pt':
                    result[-1].append(item)
            continue
        result.append([item])
    return result

def paragraphs(items,tail):
    active=[]; result=[]; unfinished=0
    for i in items:
        if i.typ not in P_TYPES:
            if active:
                unfinished+=1
                active=[]
            continue
        if active and (i.f!=active[-1].f or i.n!=active[-1].n+1 or i.st):
            unfinished+=1
            active=[]
        if i.st or active:
            active.append(i)
        if i.en and active:
            group=active
            active=[]
            if tail=='trim':
                while group and group[-1].typ in TAIL:
                    group=group[:-1]
            if group:
                result.append(group)
    return result,unfinished+bool(active)

def key(items):
    return tuple(a.id for a in items)

def combine(items,typ,bridge):
    parts=[take(x,typ,bridge) for x in items]
    if not all(parts):
        return None
    return list(itertools.chain.from_iterable(parts))

def spell(symbol,mapping):
    if symbol not in mapping:
        return symbol
    return ''.join(spell(x,mapping) for x in mapping[symbol])

def expanded_length(items,mapping):
    # In the sensitivity mode the bench copy is counted as one token,
    # not as the Unicode length of its EVA representation.
    return sum(len(spell(s,mapping)) if len(s)==1 else 1 for s in items)

def rank3(vectors,n):
    basis={}
    for v0 in vectors:
        v=[i%3 for i in v0]
        for j,x in enumerate(v):
            if not x: continue
            if j not in basis:
                basis[j]=[(p*x)%3 for p in v]
                break
            v=[(a-x*b)%3 for a,b in zip(v,basis[j])]
    return len(basis)

def summary(items):
    residues=Counter(n%3 for n in items)
    return {'residues':[residues[x] for x in range(3)],'N':sum(residues.values()),
            'needs_at_least_one_insert':residues[1]+residues[2],
            'minimum_insert_digits':2*residues[1]+residues[2]}

def counts(groups,typ,bridge,mode):
    m=MODES[mode]
    values={}
    for g in groups:
        s=combine(g,typ,bridge)
        if s is not None:
            values[key(g)] = (expanded_length(s,m),g[0].part,g[0].sector)
    return values

def review(corpora):
    all_packets={}
    main={}
    definition={}
    witness_index={}
    for label,(items,diag) in corpora.items():
        groups={'line':lines(items,'physical'),'locus':lines(items,'raw'),'P0':lines(items,'plain')}
        groups['paragraph'],drops=paragraphs(items,'keep')
        groups['paragraph_trim'],drops_trim=paragraphs(items,'trim')
        assert drops==drops_trim
        witness_index[label]={a.id:a for a in items}
        definition[label]={'diagnostics':dict(diag),'total_p':Counter(i.typ for i in items if i.typ in P_TYPES),
                           'unclosed_started_paragraphs':drops,'groups':{n:len(g) for n,g in groups.items()}}
        by_test={}
        for gt,gset in groups.items():
            gt_summaries={}
            if gt in ('line','paragraph'):
                m={}
                for bridge in (False,True):
                    vectors={'early':[],'held':[]}
                    for group in gset:
                        s=combine(group,'eva',bridge)
                        if s is None: continue
                        c=Counter(s); vectors[group[0].part].append([c[x] for x in ABC])
                    m['join_drawing' if bridge else 'no_drawing']={p:{'rows':len(v),'rank':rank3(v,len(ABC)),
                                                                         'residue_vectors':3**(len(ABC)-rank3(v,len(ABC)))}
                                                                      for p,v in vectors.items()}
                gt_summaries['GF3']=m
            for t,b,mode in itertools.product(('eva','bench_split','bench_join'),(False,True),MODES):
                if gt not in ('line','paragraph') and (t,b,mode)!=('eva',False,'narrow'):
                    continue
                values=counts(gset,t,b,mode)
                gt_summaries[f'{t}/{int(b)}/{mode}']={
                    'all':summary(n for n,p,q in values.values()),
                    'early':summary(n for n,p,q in values.values() if p=='early'),
                    'held':summary(n for n,p,q in values.values() if p=='held'),
                    'by_sector':{q:summary(n for n,p,j in values.values() if q==j)
                                 for q in sorted({x[2] for x in values.values()})}}
                if (t,b,mode)==('eva',False,'narrow'):
                    main.setdefault(gt,{})[label]=values
            by_test[gt]=gt_summaries
        all_packets[label]=by_test
    common={}
    images={}
    keys=list(corpora)
    for gt,assignments in main.items():
        matching=set.intersection(*(set(v) for v in assignments.values()))
        bits={k:[assignments[label][k][0] for label in keys] for k in sorted(matching)}
        all_r=Counter(tuple(n%3 for n in nums) for nums in bits.values())
        agreement=[nums[0] for nums in bits.values() if len(set(n%3 for n in nums))==1]
        common[gt]={'shared_N':len(matching),'same_remainder':summary(agreement),
                    'differing_remainder':len(matching)-len(agreement),
                    'remainder_cross_counts':{''.join(map(str,k)):v for k,v in sorted(all_r.items())}}
        for part,is_held in [('early',False),('held',True)]:
            arr=[a[0] for k,a in bits.items()
                 if len(set(n%3 for n in a))==1 and ((int(re.match(r'f(\d+)',k[0])[1])>=57)==is_held)]
            common[gt][part]=summary(arr)
        if gt=='line':
            for f in ('f10r','f104v'):
                eligible=sorted((k for k,nums in bits.items()
                         if k[0].startswith(f+'.') and len(set(n%3 for n in nums))==1 and nums[0]%3!=0),
                         key=lambda k:int(k[0].partition('.')[2]))
                if eligible:
                    locus=eligible[0]
                    images[f]={'locus':locus,'lengths':dict(zip(keys,bits[locus])),
                               'EVA':{l:[witness_index[l][x].txt for x in locus] for l in keys}}
    return {'definitions':definition,'corpora':all_packets,'common':common,'planned_image_loci':images}

def calibration():
    trits=[''.join(x) for x in itertools.product('123',repeat=3)]
    key=dict(zip(trits,'ABCDEFGHIJKLMNOPQRSTUVWXYZ&'))
    rev={v:k for k,v in key.items()}
    nice=''.join(rev[x] for x in 'NICE')
    choose={'1':'ABC','2':'XYZ','3':'JKL'}
    woven=''.join(choose[n][i%3] for i,n in enumerate(nice))
    recover={c:n for n,letters in choose.items() for c in letters}
    def decode(xs):
        s=''.join(recover[x] for x in xs)
        return ''.join(key[s[i:i+3]] for i in range(0,len(s),3) if i+3<=len(s))
    def case(cuts):
        return {'length_summary':summary(map(len,cuts)), 'decode_across_lines':decode(''.join(cuts))}
    return {'gaines_syllables':'111113313','gaines_example_decode':''.join(key[w] for w in ('111','113','313')),
            'matlach_nice_trits':nice, 'matlach_as_symbols':woven,'matlach_nice_decoded':decode(woven),
            'complete_lines':case([woven[:6],woven[6:]]),
            'arbitrary_layout':case([woven[:5],woven[5:]]),
            'one_omission':case([woven[:6],woven[7:]])}

def main():
    p=ArgumentParser();p.add_argument('--inputs',type=Path,default=HOME.parent)
    args=p.parse_args()
    out={}
    for label,obj in json.loads((HOME/'sources.json').read_text()).items():
        if 'path' not in obj: continue
        raw=(args.inputs/obj['path']).read_bytes()
        assert sha256(raw).hexdigest()==obj['sha256'],label
        out[label]=read(raw.decode('utf-8-sig'))
    result=review(out)
    result['calibration']=calibration()
    result['alphabet']=ABC
    result['expansions']={mode:{c:spell(c,m) for c in ABC} for mode,m in MODES.items()}
    print(json.dumps(result,ensure_ascii=False,indent=2))

if __name__=='__main__':
    main()
