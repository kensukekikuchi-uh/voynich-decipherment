"""Scope check only: compare an unconditional IVTFF <~> boundary on the same ZL.
Use the archived parser with exactly one input amendment. No solution-selected
changes, no new lexicon and no replacement of the frozen primary run."""
import collections
import json
import os
from pathlib import Path
import sys
from hashlib import sha256

base = Path(__file__).resolve().parents[1] / 'round38-lfvx'
os.chdir(base)
sys.path.insert(0,str(base))
from norm2 import parse, words, raw, score, grid
import checks38
from check import read_article
p = base/'checksum-settings.json'
assert sha256(p.read_bytes()).hexdigest()=='418915278351ecef3e3fcf52d5a89b00021423edbd7e310388ededece9ee8f76'
conf = json.loads(p.read_bytes())
raw_rows=raw('ZL')[0]
special={k:s for k,s in raw_rows.items() if '<~>' in s}
assert list(special)==[f'f34r.{i}' for i in range(4,10)]

def stats(rows):
    per_site=collections.Counter()
    windows=collections.Counter()
    def q(w): return w.startswith('qok')
    for k,t in rows.items():
        for i,w in enumerate(t):
            if not q(w): continue
            pos=3 if len(t)==1 else 0 if i==0 else 2 if i==len(t)-1 else 1
            L=t[i-1] if i and t[i-1] in conf['left'] else None
            R=t[i+1] if i+1<len(t) and t[i+1] in conf['right'] else None
            per_site[(k,w,pos,L,R)]+=1
            for n in (2,3):
                vv=t[i:i+n]
                if len(vv)==n and all(map(q,vv)):
                    windows[(k,vv)]+=1
    return per_site,windows

def update(table,changed):
    return {k:changed.get(k,v) for k,v in table.items()}

deltas={}
affected_count={}
scores={}
bounds={}
def necessities(table):
    index=collections.defaultdict(list)
    for k,t in table.items():
        for j,w in enumerate(t):
            if w.startswith('qok'): index[w].append((k,t,j,w))
    rows=[r for terms in index.values() for r in terms]
    allq=set(index)
    g={w:checks38.score38(occ,{w}) for w,occ in index.items()}
    goal=checks38.getgoal()
    return {name:checks38.necessary(rows,typ,g,goal)['fail'] for name,typ in
            [('primary',allq-set(conf['excluded'])),('overlap',allq)]}
for code in grid:
    before={k:words(v,code) for k,v in special.items()}
    after={k:words(v.replace('<~>','.'),code) for k,v in special.items()}
    b=stats(before);a=stats(after)
    if a!=b:
        deltas[code]=[sum(s.values()) for p,q in zip(b,a) for s in (p-q,q-p)]
    original=parse('ZL',code)
    target=update(original,after)
    scores[code]=score(target)
    if code in deltas: bounds[code]=necessities(target)
    if code in ('bbfjb','bbfjj'):
        affected_count[code]={w:[sum(r.count(w) for r in original.values()),sum(r.count(w) for r in target.values())] for w in ('daiin','qokedy')}
best=max(v['fit'] for v in scores.values())
kept_before={k:words(v,'bbfjb') for k,v in special.items()}
kept_after={k:words(v.replace('<~>','.'),'bbfjb') for k,v in special.items()}
# At these six loci neither @nnn; nor ? survives the first-alternative selection
# so this local proof also applies to the separately archived retain variant.
assert all(not(any(x in ' '.join(r) for x in '@?')) for r in kept_before.values())
assert all(not(any(x in ' '.join(r) for x in '@?')) for r in kept_after.values())
assert not (set(deltas) & {'bbfjb','bbfjj','bbfbj'})
assert affected_count['bbfjb']['daiin']==[851,852]
winners=[k for k in scores if scores[k]['fit']==best]
assert winners==['bbojb']
bbo=update(parse('ZL','bbojb'),{k:words(s.replace('<~>','.'),'bbojb') for k,s in special.items()})
bbo_lim=necessities(bbo)
ex=read_article(os.environ['LF_ART'])
matches=[i for i,(k,native,_) in enumerate(ex,1) if list(bbo[k])==native]
surviving={m:[c for c,v in bounds.items() if not v[m]] for m in ('primary','overlap')}
out=dict(retuned_winner_source_stats=scores['bbojb'],same_example_rows_retuned=matches,
         retuned_winner_necessary_fail=bbo_lim,changed_mode_bounds_not_ruled_out=surviving,
         loci=list(special), all_modes_checked=len(grid), changes_to_QOK_sufficient_signal=deltas,
         fit_winners=winners,metadata={k:scores[k]['metadata'] for k in ('bbfjb','bbfjj')},
         exact_word_counts=affected_count,
         certified='In each unchanged mode the 22 measures are invariant for every QOK type subset; changed modes received only the non-sufficient bound test.')
print(json.dumps(out,indent=2,sort_keys=True))
