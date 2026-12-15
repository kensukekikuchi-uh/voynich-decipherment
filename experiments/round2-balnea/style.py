"""Exploratory sensitivity to architectural and graphic-style conventions. Not a new confirmatory search."""
from pathlib import Path
import json
import match as m
def drop(rows,chars):return [(u,v,w,t-set(chars)) for u,v,w,t in rows]
V=[r for _,r in sorted(m.rows('V').items()) if r[1]!='V76r.jpg']
A=list(map(m.rows('A').get,range(1,36)))
M=list(map(m.rows('M').get,range(1,31)))
ap=[A[k['A']-1] for k in json.loads(Path('topics.json').read_text())]
def reduced(a,b,dropchars,seed,scan=True):
    v=m.test(drop(a,dropchars),drop(b,dropchars),seed,scan)
    return dict(best=v['maximum'],offset=v['best_offset'],strong=v['qualifying_pairs'],all_strong=v['even_with_no_order_qualifying_pairs'],free=v['null']['free']['details']['p'],GZ=v['null']['same_GZ']['details']['p'])
if __name__=='__main__':
 data={}
 for ignore in ['adtecv','adtecvki','adtecvkigjp']:
    result={'positive':reduced(M,ap,ignore,9130,False),'M':reduced(V,M,ignore,11095),'A':reduced(V,A,ignore,11195)}
    data[ignore]=result
    print(ignore,result)
 Path('style.json').write_text(json.dumps(data,indent=2)+'\n')

