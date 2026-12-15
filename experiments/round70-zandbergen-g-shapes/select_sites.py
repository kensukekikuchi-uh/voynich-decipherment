#!/usr/bin/env python3
"""Select R70 photo sites using pre-set strata and hashes, not raw photos."""
import json,re,sys
from hashlib import sha256
from pathlib import Path
from random import Random
from measure import load_sources, iter_rows, words, other_edition, PHOTO_EXCLUDE

root=Path(sys.argv[1])
data=load_sources(root)
books={k:iter_rows(t) for k,t in data.items()}
rf=books['RF']

def leaf(w):
    a=re.match(r"f(\d+)",w.folio)
    if not a:return 999
    return 85 if a.group(1) in ("85","86") else int(a.group(1))


def priority(w):
    return sha256(f"R70A2|{w.folio}.{w.line}#{w.n_word}".encode()).hexdigest()


def versions(w):
    return {k:other_edition(w,rf,b) for k,b in books.items() if k!='RF'}


all_rf=[w for w in words(rf) if w.clean and w.role=='P0' and leaf(w) not in PHOTO_EXCLUDE]
named={}
for w in all_rf:
    if w.word.count('g')!=1 or len(w.word)<2: continue
    kind='dg' if w.word.endswith('dg') else 'plain-g' if w.word.endswith('g') else 'within-g'
    v=versions(w)
    n_present=sum(x is not None for x in v.values())
    has_dissent=any(x is not None and x!=w.word for x in v.values())
    item={**w.__dict__,"position":w.position,"group":kind,"cross":v,
          "number_aligned":n_present,"dissent":has_dissent,"priority":priority(w)}
    named.setdefault(kind,[]).append((w,item))
used=set()
picked=[]
for kind in ('dg','plain-g','within-g'):
    options=sorted(named[kind],key=lambda r:(-r[1]["number_aligned"],r[1]["priority"]))
    ts=[]
    slots=['dissent','terminal','internal'] if kind=='plain-g' else ['dissent','exact','free']
    for need in slots:
        def pred(o):
            w,x=o
            if o in ts:return False
            if need=='dissent': return x['dissent']
            if need=='exact': return x['cross'].get('ZL')==w.word
            if need=='free': return True
            return x['position']==need
        choices=[o for o in options if pred(o)] or [o for o in options if o not in ts]
        if not choices:continue
        choice=min(choices,key=lambda o:(leaf(o[0]) in used,-o[1]["number_aligned"],o[1]["priority"]))
        ts.append(choice)
        used.add(leaf(choice[0]))
    picked.extend(x for _,x in ts)
shape_targets=picked[:]
control_names=['y','y','dy','dy','m','m','d']
def prior_c(w,control):
    return len(w.word)>len(control) and w.word.endswith(control) and not (control=='y' and w.word.endswith('dy'))
for j,control in enumerate(control_names):
    target=shape_targets[j%len(shape_targets)]
    candidates=[]
    for w in all_rf:
        if not prior_c(w,control) or leaf(w) in used:
            continue
        vs=versions(w)
        if any(x!=w.word for x in vs.values()):
            continue
        candidates.append((w,vs))
    if not candidates:
        continue
    rank=lambda r: (r[0].hand!=target['hand'],r[0].currier!=target['currier'],
                    r[0].position!=target['position'],abs(len(r[0].word)-len(target['word'])),priority(r[0]))
    w,v=min(candidates,key=rank)
    used.add(leaf(w))
    picked.append({**w.__dict__,"position":w.position,"group":"control_"+control,"cross":v,
                   "number_aligned":3,"dissent":False,"priority":priority(w)})
Random(700216).shuffle(picked)
for i,x in enumerate(picked,1):x['label']=f'{i:02d}'
print(json.dumps(picked,sort_keys=True,indent=2))
