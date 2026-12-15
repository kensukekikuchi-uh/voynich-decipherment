#!/usr/bin/env python3
"""Witness pairs against deterministic local restoration of q.
Same transcription locus, token position, target and raw neighbors across inventories."""
from q_context import *
def common():
    files={src:{(r.l.page,r.l.no,r.i,r.v,r.body,r.z,r.marker):r for r in rows(align(src))} for src in FILES}
    joint=sorted(set.intersection(*(set(d) for d in files.values())))
    policy={
       'hand_variety_index':lambda r:(r.l.hand,r.l.lang,r.i,r.v,r.body,r.z),
       'hand_variety':lambda r:(r.l.hand,r.l.lang,r.v,r.body,r.z),
       'same_page':lambda r:(r.l.page,r.l.hand,r.v,r.body,r.z)}
    result={}
    for src,keys in [('intersection',joint)]+[(s,list(f)) for s,f in files.items()]:
        out=result[src]={'records':len(keys)};d=files['ZL' if src=='intersection' else src]
        for name,f in policy.items():
            sets=co.defaultdict(list)
            for k in keys:
                r=d[k];sets[f(r)].append(r)
            eligible=[a for a in sets.values() if len(a)>1]
            conflicts=[a for a in eligible if len({r.marker for r in a})>1]
            def one(r):
                return dict(page=r.l.page,line=r.l.no,position=r.i+1,code=r.l.ill,hand=r.l.hand,
                            variety=r.l.lang,trigram=list(r.l.words[r.i-1:r.i+2]))
            out[name]=dict(groups=len(sets),repeated=len(eligible),conflicting=len(conflicts),
                           examples=[[one(r) for r in a] for a in conflicts])
    return result
if __name__=='__main__':
    r=common()
    print(r['intersection'])
    (HERE/'q_triples.json').write_text(json.dumps(r,indent=2)+'\n')
