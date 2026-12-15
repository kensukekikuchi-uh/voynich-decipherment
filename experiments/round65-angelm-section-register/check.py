#!/usr/bin/env python3
"""Exact visible groups, not vowels, phonemes, morphemes or words read in meaning."""
from argparse import ArgumentParser
from collections import Counter, defaultdict
from dataclasses import dataclass
from fractions import Fraction
from hashlib import sha256
import json
from pathlib import Path
import re

SOURCES = json.loads(Path(__file__).with_name('sources.json').read_text())
SECTIONS = 'ABCHPSTZ'
FORMATS = ('strict','split','join')
COMPARE = ('shedy','chedy','qokedy','qokeedy','daiin','ol')
GROUP = re.compile(r'[a-z]+\Z')
BODY = re.compile(r'^<([^,.>]+)\.([0-9]+),(.)([A-Z][a-z0-9])>\s+(.*)$')
FRONT = re.compile(r'^<(f[A-Za-z0-9]+)>\s*<!([^>]*)>\s*$')
META = re.compile(r'\$([A-Z])=([^ >]+)')
OVERRIDES = re.compile(r'<@([A-Z])=([^ >]*)>')
SKIP = re.compile(r'<![^>]*>|<%>|<\$>|<@[A-Z]=[^>]*>')
INTERRUPT = re.compile(r'<[-~]>')

@dataclass(frozen=True)
class Locus:
    f: str
    n: int
    locator: str
    type: str
    section: str
    hand: str
    lang: str
    source: str

    @property
    def leaf(self):
        m=re.match(r'^f([0-9]+)',self.f)
        return int(m[1]) if m else None

    @property
    def parity(self):
        return self.leaf%2 if self.leaf is not None else None

    def chunks(self, mode):
        text=SKIP.sub('',self.source)
        chunks=INTERRUPT.split(text)
        for i,z in enumerate(chunks,1):
            z=re.sub(r'<[^>]*>','?',z)
            if mode=='split':
                z=z.replace(',','.')
            if mode=='join':
                z=z.replace(',','')
            yield i,[w for w in z.strip().split('.') if w]


def read(b):
    loci=[]; state={}; here=None; odd=Counter()
    for row in b.decode('utf-8-sig').splitlines():
        if row.startswith('#') or not row.strip():
            continue
        if m:=FRONT.fullmatch(row):
            here=m[1]
            state=dict(META.findall(m[2]))
            continue
        if m:=BODY.fullmatch(row):
            f,n,level,t,body=m.groups()
            assert f==here,(f,here)
            if level=='!':
                odd['fabricated_loci_skipped']+=1
                continue
            for c,v in OVERRIDES.findall(body):
                state[c]=v
                odd['inline_'+c]+=1
            for a in re.findall(r'<[^>]*>',SKIP.sub('',body)):
                if a not in ('<->','<~>'):
                    odd['unfamiliar_markup:'+a]+=1
            loci.append(Locus(f,int(n),level,t,state.get('I','?'),state.get('H','?'),state.get('L','?'),body))
        elif m:=re.match(r'^<(f[A-Za-z0-9]+)>\s*$',row):
            here=m[1];state={}
        else:
            odd['outside_parser']+=1
    assert len({(l.f,l.n) for l in loci})==len(loci)
    return loci,odd


def descriptor(l):
    # Known Currier+hand groups only. Unsupported collations say unknown.
    return l.hand+'/'+l.lang if l.hand in ('1','2','3','4','5') and l.lang in ('A','B') else 'unknown'


def balance(rows, dest):
    p=Counter(); z=Counter()
    for s,k in rows.items():
        if s in 'HP':
            p.update(k)
        if s in dest:
            z.update(k)
    na=p['shedy']+p['chedy']
    nb=z['shedy']+z['chedy']
    return {'HP':[p['shedy'],p['chedy'],p['clean']],
            'other':[z['shedy'],z['chedy'],z['clean']],
            'share_HP':round(p['shedy']/na,8) if na else None,
            'share_other':round(z['shedy']/nb,8) if nb else None,
            'n_eligible': [na,nb],
            'at_least_five_each':na>=5 and nb>=5,
            'direction': (p['shedy']*nb>z['shedy']*na)-(p['shedy']*nb<z['shedy']*na) if na and nb else None}


def group_stats(rows, mode, register):
    distinct=defaultdict(set)
    kinds=Counter()
    sec=defaultdict(Counter)
    parity={0:defaultdict(Counter),1:defaultdict(Counter)}
    both=defaultdict(lambda:defaultdict(Counter))
    reps={w: {'pairs':0,'triples':0,'runs':0,'max_run':0,'expected_pairs':Fraction(0),'expected_triples':Fraction(0),
              'observed_pairs_in_fully_legible_chunks':0, 'observed_triples_in_fully_legible_chunks':0} for w in COMPARE}
    saved={'qokedy':{'pair':[],'triple':[]},'qokeedy':{'pair':[],'triple':[]}}
    totals=Counter()
    for l in rows:
        if register=='P0' and l.type!='P0':
            continue
        kinds[l.type]+=1
        k=sec[l.section]; both[descriptor(l)][l.section]['loci']+=1;k['loci']+=1
        for j,f in l.chunks(mode):
            if not f:
                continue
            totals['chunks']+=1
            totals['physical_edges']+=max(len(f)-1,0);totals['physical_triples']+=max(len(f)-2,0)
            good=[bool(GROUP.fullmatch(w)) for w in f]
            clean=sum(good)
            complete=all(good)
            totals['raw_slots']+=len(good);totals['legible_slots']+=clean
            totals['legible_edges']+=sum(a and b for a,b in zip(good,good[1:]))
            totals['legible_triples']+=sum(a and b and c for a,b,c in zip(good,good[1:],good[2:]))
            totals['all_legible_chunks']+=complete
            if complete:
                totals['fully_legible_chunk_edges']+=max(len(f)-1,0)
                totals['fully_legible_chunk_triples']+=max(len(f)-2,0)
            counts=Counter(w for w in f if w in COMPARE)
            wcounts=Counter({'slots':len(f),'clean':clean})
            wcounts.update(counts);k.update(wcounts)
            both[descriptor(l)][l.section].update(wcounts)
            if l.parity is not None:parity[l.parity][l.section].update(wcounts)
            for w,num in counts.items():
                distinct[l.section,w].add(l.f)
                if complete:
                    if len(f)>1:reps[w]['expected_pairs']+=Fraction(num*(num-1),len(f))
                    if len(f)>2:reps[w]['expected_triples']+=Fraction(num*(num-1)*(num-2),len(f)*(len(f)-1))
            for i,a in enumerate(f):
                if a not in reps:continue
                if i and a==f[i-1]:
                    continue
                n=1
                while i+n<len(f) and a==f[i+n]:n+=1
                d=reps[a];d['max_run']=max(d['max_run'],n)
                if n<2:continue
                d['runs']+=1
                d['pairs']+=n-1
                d['triples']+=max(n-2,0)
                if complete:
                    d['observed_pairs_in_fully_legible_chunks']+=n-1
                    d['observed_triples_in_fully_legible_chunks']+=max(n-2,0)
                if a in saved:
                    for nn,site in [(2,'pair'),(3,'triple')]:
                        for shift in range(n-nn+1):
                            # integer index is relative to the chunk, not necessarily aligned between editions
                            saved[a][site].append([l.f,l.n,j,i+1+shift,l.section,l.type])
    for w,d in reps.items():
        for k in ('expected_pairs','expected_triples'):
            v=d[k];d[k]={'exact':str(v),'decimal':round(float(v),8)}
    tab={}
    for p,k in sorted(sec.items()):
        q=dict(k)
        q['n_panels_with_exact_form']={w:len(distinct[p,w])for w in COMPARE}
        q['n_numbered_physical_leaves_with_exact_form']={
           w:len({m[1] for f in distinct[p,w] if (m:=re.match(r'^f([0-9]+)',f))})for w in COMPARE}
        q['unnumbered_panel_with_exact_form']={w:sum(not re.match(r'^f[0-9]',f) for f in distinct[p,w])for w in COMPARE}
        q['per_thousand_legible']={w:round(1000*k[w]/k['clean'],8)for w in COMPARE}if k['clean']else None
        tab[p]=q
    return {'register_locus_counts':kinds,'totals':totals,'sections':tab,
            'specific_C':balance(sec,'C'),'wide_CAZ':balance(sec,'CAZ'),
            'parity':{str(i):{'specific_C':balance(s,'C'),'wide_CAZ':balance(s,'CAZ')}for i,s in parity.items()},
            'known_hand_and_currier':{k:{'specific_C':balance(x,'C'),'wide_CAZ':balance(x,'CAZ')}for k,x in sorted(both.items())if k!='unknown'},
            'unknown_hand_or_currier':{'specific_C':balance(both['unknown'],'C'),'wide_CAZ':balance(both['unknown'],'CAZ')},
            'repetitions':reps,'locations':saved}


def locs(tab,token,arity):
    return Counter(tuple(z[:2]) for z in tab['locations'][token][arity])


def main():
    p=ArgumentParser();p.add_argument("sources",nargs=3,type=Path);args=p.parse_args()
    report={}
    for fs,n in zip(args.sources,SOURCES):
        raw=fs.read_bytes();assert sha256(raw).hexdigest()==SOURCES[n][1],fs
        t,m=read(raw)
        report[n]={'parse':dict(m),'loci':len(t),'modes':{k:{a:group_stats(t,k,a)for a in ['P0','all']}for k in FORMATS}}
    cross={}
    for t in ('qokedy','qokeedy'):
        cross[t]={}
        for a in ('pair','triple'):
            lead=[locs(report[e]['modes']['strict']['P0'],t,a)for e in SOURCES]
            shared=lead[0]&lead[1]&lead[2]
            def num(k):
                h=re.match(r'f([0-9]+)(.*)',k[0]);return (int(h[1]),h[2],k[1]) if h else (255,k[0],k[1])
            cross[t][a]=[list(k)+[shared[k]] for k in sorted(shared,key=num)]
    print(json.dumps({'scanned':report,'strict_P0_same_locus_at_least':cross},ensure_ascii=False,indent=1,sort_keys=True))

if __name__=='__main__':
    main()
