#!/usr/bin/env python3
"""Bounded length and adjacency test for JoJo_Jost's 2026 example; no decoder."""
import csv
from collections import Counter,defaultdict
from fractions import Fraction
from functools import lru_cache
from hashlib import sha256
from itertools import pairwise
from pathlib import Path
import re,sys

db,out=map(Path,sys.argv[1:3]);out.mkdir(parents=True,exist_ok=True)
v={'ZL3b-n':'bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc',
   'IT2a-n':'7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5',
   'VT0e-n':'e13ba5e073cae54722bc095db8eb9a1aa9c7105f45a70f66a0aad236077f2426'}
hold=('f24v','f37v','f54r','f81v','f87r','f100v','f105v','f113v')
radix=('qoch','chshy','qochchshy','ochchshy')
plain_map={'a':{1},'o':{1},'i':{1},'e':{1},'y':{1},'ch':{1},'sh':{1,2,3},
           'k':{1,2},'t':{1},'p':{1},'f':{1},'d':{1},'cph':{2},'ee':{2},'ii':{1,2}}
clusters=('ckh','cth','cph','cfh','ch','sh')
dit=(clusters+('ee','ii'))
token=re.compile('[a-z]+')
loc=re.compile(r'^<(f[0-9]+[rv][0-9]?)\.(\d+),[@+*=!?]?P0\s*>\s*(\S.*)$')
meta=re.compile(r'<(?:![^>]*|@H=[^>]*|%|\$)>')
splits=re.compile(r'<->|<~>|=')

def table(name, header, rows):
    with (out/name).open('w',encoding='utf-8',newline='') as f:
        w=csv.writer(f,delimiter='\t',lineterminator='\n')
        w.writerow(header)
        w.writerows(rows)

@lru_cache(None)
def gwidth(s,dbl):
    c=dit if dbl else clusters
    j=n=0
    while j<len(s):
        j+=next((len(a) for a in c if s.startswith(a,j)),1)
        n+=1
    return n

@lru_cache(None)
def allowed_lengths(s):
    if not s:
        return frozenset([0])
    poss=set()
    for a,lens in plain_map.items():
        if s.startswith(a):
            poss.update(a0+b0 for a0 in lens for b0 in allowed_lengths(s[len(a):]))
    return frozenset(poss)

def fields(s,weak):
    t=''.join(meta.sub('',s).split())
    for part in splits.split(t):
        n=re.split(r'[.,]' if weak else r'\.',part)
        run=[]
        for x in n:
            if token.fullmatch(x):
                run.append(x)
            elif x:
                if run:
                    yield tuple(run),0
                run=[]
                yield (),1
            else:
                # Leading/trailing editorial dots are harmless; a run is still per segment.
                continue
        if run:
            yield tuple(run),0

def select(f):
    return ('all','held' if f in hold else 'elsewhere',*( (f,) if f in hold else () ))

@lru_cache(None)
def measure(word,prefix):
    s=word[len(prefix):]
    return {
      'raw':(len(prefix)+len(s),len(s)),
      'eva-units':(len(prefix)+gwidth(s,False),gwidth(s,False)),
      'eva-digraphs-ee-ii':(len(prefix)+gwidth(s,True),gwidth(s,True)),
      'eva-one-prefix-unit':(1+gwidth(s,False),gwidth(s,False))
    }

def within(t):
    return tuple(next(r for r,other in fields(t[0],t[1]) if len(r)>1))

assert within(('qoch.chshy',False))==('qoch','chshy')
assert within(('qoch,chshy',True))==('qoch','chshy')
for tt,ww in [('qoch,chshy',False),('qoch.<->.chshy',False),('qoch.<~>.chshy',True),
              ('qoch.?.chshy',True),('qoch=chshy',True)]:
    assert not any(len(r)>1 for r,_ in fields(tt,ww))
assert allowed_lengths('chchshy')=={4,5,6}
assert allowed_lengths('eey')=={3}
assert allowed_lengths('iiy')=={2,3}
assert allowed_lengths('r')==set()
manual=[('Mensch','qochchshy','qoch|chshy'),('krank','qotrachk','not fixed; author raises split as a question')]
table('CALIBRATION.tsv','German_base source_base_raw source_plus_qo_raw EVA_raw EVA_concat_raw_width EVA_greedy_glyph_width EVA_group_status'.split(),
      [(g,len(g),len(g)+2,e,len(e),gwidth(e,False),s) for g,e,s in manual])
summary=[];hist=[];anchors=[];paired=[];bridge=[];sites=[];where=[]; matches=[]
for edition,digest in v.items():
    path=db/(edition+'.txt')
    raw=path.read_bytes()
    assert sha256(raw).hexdigest()==digest,(edition,sha256(raw).hexdigest())
    lines=[(f,int(n),t) for line in raw.decode('utf-8-sig').splitlines()
           if (m:=loc.match(line.strip())) for f,n,t in [m.groups()]]
    assert len({(f,n) for f,n,t in lines})==len(lines)
    for weak in [0,1]:
        sc=defaultdict(Counter); supports=defaultdict(Counter); pair_counts=defaultdict(Counter)
        pair_expect=defaultdict(Fraction); prefixes=defaultdict(lambda:defaultdict(Counter))
        seen_loci=defaultdict(list)
        for f,n,t in lines:
            group_scopes=select(f)
            for u in group_scopes:sc[u]['P0_lines']+=1
            for g,uncertain in fields(t,weak):
                if uncertain:
                    for u in group_scopes:sc[u]['other_groups']+=1
                    continue
                j=Counter(g)
                ab=sum(a==radix[0] and b==radix[1] for a,b in pairwise(g))
                ba=sum(a==radix[1] and b==radix[0] for a,b in pairwise(g))
                for u in group_scopes:
                    sc[u]['accepted']+=len(g)
                    pair_counts[u]['windows']+=max(0,len(g)-1)
                    pair_counts[u]['qoch.chshy']+=ab
                    pair_counts[u]['chshy.qoch']+=ba
                    pair_expect[u]+=Fraction(j[radix[0]]*j[radix[1]],len(g)) if g else 0
                    for arm in radix:
                        pair_counts[u][arm]+=j[arm]
                if (ab or ba or j[radix[2]] or j[radix[3]]):
                    sites.append((edition,weak,f,n,ab,ba,j[radix[2]],j[radix[3]]))
                for k,count in j.items():
                    pref=next((z for z in ('qo','o') if k.startswith(z) and len(k)>len(z)),None)
                    if pref is None:
                        continue
                    for u in group_scopes:
                        prefixes[u][pref][k[len(pref):]]+=count
                    if pref=='qo' and not weak:
                        ll=allowed_lengths(k[2:])
                        if ll and min(ll)>=6:
                            where.extend((edition,f,n,k,min(ll),max(ll),int(max(ll)<=7)) for _ in range(count))
                        if f in hold and len(k)>=8:
                            seen_loci[(f,k)].append(n)
        for u in ('all','held','elsewhere',*hold):
            s=sc[u]; p=pair_counts[u]; en=pair_expect[u]
            anchors.append((edition,weak,u,s['accepted'],p['windows'],*(p[k] for k in radix),
                            p['qoch.chshy'],p['chshy.qoch'],str(en)))
            pp=prefixes[u]
            tails=pp['qo'].keys() & pp['o'].keys()
            paired.append((edition,weak,u,len(pp['qo']),len(pp['o']),len(tails),
                        sum(pp['qo'][j] for j in tails),sum(pp['o'][j] for j in tails),
                        sum(pp['qo'][j] for j in tails if len(j)>=6),
                        sum(pp['o'][j] for j in tails if len(j)>=6)))
            for pre in ('qo','o'):
                c=pp[pre]; cnt=c.total(); ll=defaultdict(Counter)
                for suf,q in c.items():
                    for unit,index in measure(pre+suf,pre).items():
                        ll[unit][index]+=q
                for unit,l in ll.items():
                    summary.append((edition,weak,u,s['P0_lines'],s['accepted'],s['other_groups'],
                      pre,cnt,len(c),unit,sum(y for (cb,cs),y in l.items() if cb>=8),
                      sum(y for (cb,cs),y in l.items() if cb>=8>cs),max((t[0] for t in l),default=0)))
                    hist.extend((edition,weak,u,pre,unit,cb,cs,y)
                                for (cb,cs),y in sorted(l.items()))
            eligible=Counter((min(l),max(l)) for suf in pp['qo'] if (l:=allowed_lengths(suf)))
            for delta in (2,1):
                valids={suf:n for suf,n in pp['qo'].items() if allowed_lengths(suf)}
                def cond1(i):return min(allowed_lengths(i))+delta>=8
                def cond2(i):return cond1(i) and max(allowed_lengths(i))<8
                bridge.append((edition,weak,u,delta,pp['qo'].total(),len(pp['qo']),
                    sum(valids.values()),len(eligible),len(valids),
                    sum(n for suf,n in valids.items() if cond1(suf)),sum(cond1(suf) for suf in valids),
                    sum(n for suf,n in valids.items() if cond2(suf)),sum(cond2(suf) for suf in valids)))
        if not weak:
            matches.extend((edition,f,n,k,*tuple(measure(k,'qo')['eva-units'])) for (f,k),ns in seen_loci.items() for n in ns)
table('LENGTH-SUMMARY.tsv','edition weak_scope folio_scope lines accepted other_groups prefix prefix_tokens prefix_types count_units total_ge8 crossing_threshold max_width'.split(),summary)
table('LENGTH-COUNT.tsv','edition weak_scope folio_scope prefix count_units total_width bare_width tokens'.split(),hist)
table('PAIR-COUNT.tsv','edition weak_scope folio_scope valid_groups adj_slots qoch chshy joined_qochchshy o_analogue_ochchshy pair_qoch_chshy reverse_pair permuted_expectation'.split(),anchors)
table('PAIR-LOCI.tsv','edition weak_split folio line forward reverse joined o_analogue'.split(),sites)
table('MATCHED-TAILS.tsv','edition weak_scope folio_scope qo_types o_types shared_tail_types paired_qo_count paired_o_count qo_ge6_suffix_count o_ge6_suffix_count'.split(),paired)
table('SOURCE-BRIDGE.tsv','edition weak_scope folio_scope added_width all_qo_tokens all_qo_types eligible_tokens distinct_width_interval_count eligible_types over_threshold_tokens over_threshold_types necessarily_crossing_tokens necessarily_crossing_types'.split(),bridge)
table('SOURCE-BRIDGE-LOCI.tsv','edition folio line form min_plaintext max_plaintext necessarily_crosses_with_2'.split(),where)
table('HELD-LONG-LOCI.tsv','edition folio line form glyph_width suffix_glyph_width'.split(),matches)
print('Positive and negative synthetics passed. Wrote eight corpus tables plus CALIBRATION.')
