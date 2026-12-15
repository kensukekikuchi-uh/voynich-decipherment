"""Use direct inspection of 35 versos, independent from the 30 available epigrams."""
import json,random,re
from pathlib import Path
from collections import Counter
from itertools import permutations
import bifolia as b
def data():
    r=json.loads(Path("sources_poems.json").read_text())
    random.Random("UV:poem:title:20528").shuffle(r)
    out={}
    for line in Path("headers.txt").read_text().splitlines():
        if not line or line.startswith('#'):continue
        num,word,heading=line.split()
        row=r[int(num)-1]
        k=int(re.findall(r'\d+',row['file'])[0])
        out[k]=dict(id=num,word=word,heading=heading,folio=str(k+1)+'v',url=row['reference'])
    assert len(out)==35
    return dict(sorted(out.items()))
def use(doc,seq,pars):
    return b.model([[doc[i]['word']] for i in seq],pars,ends=False)
def test():
    read=data();X=b.D['edition']['case'];q=list(map(int,X))
    assert all((read[i]['word']==read[j]['word'])==(X[str(i)][0]==X[str(j)][0]) for i in q for j in q)
    out=dict(inspection=read,paired_text_checks=len(q)*(len(q)-1)//2)
    out['rubrics']=dict(Counter(r['heading'] for r in read.values()))
    out['repeated']={k:[i for i,r in read.items() if r['word']==k] for k in ('Est','Inter','Balnea','Non')}
    print(out['repeated'])
    results={}
    for k,order in b.orders.items():
        includes=[[read[i]['word'] for i in order[j:j+19]] for j in range(len(order)-18)]
        need=[max(Counter(s).values()) for s in includes]
        results[k]=dict(max_equal_openings=need)
        print(k,'required: ',need)
        for src in b.P:
            # All 82 paragraph starts in four readings, no Latin-length constraint.
            if src=='RF':continue    # many wildcards; inconclusive in first scan; not claimed rejected here
            vals={}
            for r in b.readings:
                pars=[t for pg in b.pages(r) for t in b.P[src][pg]]
                vals[r]=use(read,order,pars)
            results[k][src]=vals
            print(k,src,[r for r,q in vals.items() if q['possible']],flush=True)
    out['chapter_openings']=results
    return out
if __name__=='__main__':
    out=test()
    Path('headers.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')

