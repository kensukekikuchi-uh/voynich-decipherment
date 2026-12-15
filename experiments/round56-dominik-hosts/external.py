"""A known-answer illustration on Chaucer rather than a putative Voynich key.
The literal word locations are the reference the Voynich has not supplied."""
import hashlib
import itertools
import json
import re
import sys
from pathlib import Path

def sha(b):return hashlib.sha256(b).hexdigest()
def read(f):
    b=Path(f).read_bytes()
    assert sha(b)=='53372c14cd5127f9a1af443dffb51695f254821e477472b7ecaf684cd6a2237d'
    s=b.decode('utf-8-sig')
    a=s.index('HERE BIGINNETH THE DESCRIPCION OF THE ASTROLABIE.')
    t=s[a:]
    items={n:re.findall(r"[a-z]+",p.lower()) for n,p in re.findall(r'^  ([12])\. (.*?)(?=^  [23]\. )',t,re.M|re.S)[:2]}
    return items
def supports(items):
    targets={'ring','turet','moder'}
    marked={k:[(i+1,w)for i,w in enumerate(v) if w in targets]for k,v in items.items()}
    assert [w for _,w in marked['1']]==['ring'] and [w for _,w in marked['2']]==['ring','turet','moder']
    A=[w for g in marked.values() for i,w in g]
    exemplar=sorted(targets)
    tested=[]
    for p in itertools.permutations(exemplar):
        mapping=dict(zip(exemplar,p))
        seq=[mapping[w]for w in A]
        assert (A[0]==A[1])==(seq[0]==seq[1])
        tested.append(dict(mapping=mapping,agreement=sum(x==y for x,y in zip(seq,A))))
    return dict(marked_words=marked,repeat_under_all_mappings=len(tested),all_literal_named_values_recovered=sum(t['agreement']==len(A)for t in tested),tested=tested)
if __name__=='__main__':
    print(json.dumps(supports(read(sys.argv[1])),indent=2,sort_keys=True))
