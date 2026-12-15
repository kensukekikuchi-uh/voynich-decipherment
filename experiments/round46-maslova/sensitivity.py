#!/usr/bin/env python3
"""Bound substitutions for the absent 22-token inventory; no linguistic inference."""
import argparse, contextlib, io, json, pathlib, runpy, sys
from collections import Counter
p=argparse.ArgumentParser()
p.add_argument('here',type=pathlib.Path)
p.add_argument('corpus',type=pathlib.Path)
a=p.parse_args()
old=sys.argv[:]
sys.argv=[str(a.here/'probe.py'),str(a.here),str(a.corpus)]
with contextlib.redirect_stdout(io.StringIO()):
    q=runpy.run_path(str(a.here/'probe.py'))
sys.argv=old
cache={}
for ed,(rel,_) in q['files'].items():
    modes={}
    for split in [False,True]:
        meta,rows=q['parse'](a.corpus/rel,commas=split)
        groups={}
        for role in ['all_roles','P0_only']:
            seen=[y for _,_,r,ps in rows
                  if role=='all_roles' or r.endswith('P0') for y in q['flatten'](ps)]
            freq=Counter(y for y in seen if y is not None)
            n=len(seen); unknown=n-sum(freq.values()); fixed=q['A']|q['B']
            rank=sorted(freq,key=lambda w:(-freq[w],w))
            plus=([w for w in rank if w not in fixed])[:8]
            uncon=rank[:22]
            fixed_count=sum(freq[w] for w in fixed)
            max14plus8=fixed_count+sum(freq[w] for w in plus)
            max22=sum(freq[w] for w in uncon)
            assert len(plus)==8 and len(uncon)==22 and max14plus8<=max22<=n-unknown
            groups[role]={'groups':n,'known_groups':n-unknown,'opaque_groups':unknown,
                    'observed_named_14_hits':fixed_count,
                    'max_22_if_includes_named_14':max14plus8,
                    'max_22_unconstrained':max22,
                    'fraction_known_max_22_if_includes_named_14':max14plus8/(n-unknown),
                    'fraction_known_max_22_unconstrained':max22/(n-unknown),
                    'fraction_all_max_22_including_opaque_if_includes_named_14':(max14plus8+unknown)/n,
                    'fraction_all_max_22_including_opaque_unconstrained':(max22+unknown)/n,
                    'maximizing_additional_type_counts':{w:freq[w] for w in plus},
                    'maximizing_unconstrained_type_counts':{w:freq[w] for w in uncon}}
        modes['explicit_comma_split' if split else 'dots_with_opaque_comma']=groups
    cache[ed]=modes
print(json.dumps(cache,sort_keys=True,indent=2))
