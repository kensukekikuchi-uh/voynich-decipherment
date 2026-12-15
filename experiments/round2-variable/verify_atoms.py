"""Independent stdlib check of assigned candidate graph units and H(next|current).
Recompute all manuscript counts and proof trees from raw ZL; no need for external texts.
External data and calibration fits require the full rerun as per README-JA.md.
"""
from verify_tree import *
from math import log2
MAP={'ch':'C','qo':'Q','sh':'S'}
REVERSE=str.maketrans({v:k for k,v in MAP.items()})
RULES={'raw':None,'raw_p0':None,
       'p0':r'(?<![a-z])(?:ch|qo|sh)(?=[a-z])','mixed_p0':r'ch|sh|(?<![a-z])qo(?=[a-z])',
       'strict_p0':r'ch|sh|(?<![a-z,])qo(?=[a-z])',
       'all_p0':r'ch|sh|qo','onset':r'(?<![a-z])(?:ch|qo|sh)(?=[a-z])','all':r'ch|sh|qo'}
def load(rows,mode,label):
    material=[]
    for pg,i,s,t,body in rows:
        if mode.endswith('p0') and t!='P0':continue
        if label=='robust' and ('g' in s or (pg,i)==('f68v2','2')):continue
        if label=='variant' and (pg,i)==('f68v2','2'):
            assert body.count('shckeey')==1
            body=body.replace('shckeey','shekeey')
        x=body if RULES[mode] is None else re.sub(RULES[mode],lambda m:MAP[m[0]],body)
        assert x.translate(REVERSE)==body
        material.append((pg,i,x.replace('.','').replace(',','')))
    return material
def test_entropy(rows,entry,solution):
    good=set(solution['leaf'])
    links=Counter();left=Counter();right=Counter();ln=[]
    assert entry['internal']==solution['internal']
    for pg,i,s in rows:
        x=[];buf=''
        for ch in s:
            buf+=ch
            if buf in good:x.append(buf);buf=''
        assert not buf and ''.join(x)==s
        ln.append(len(x))
        links.update(zip(x,x[1:]));left.update(x[:-1]);right.update(x[1:])
    n=links.total()
    assert ln==entry['lengths'] and n==entry['pairs'] and sum(ln)==entry['units']
    h=-sum(v*log2(v/left[a])for (a,b),v in links.items())/n
    h1=-sum(v*log2(v/n)for v in right.values())/n
    best=sum(max(links[a,b]for b in right)for a in left)/n
    for k,val in [('conditional',h),('next_entropy',h1),('best_successor',best)]:
        assert abs(entry[k]-val)<1e-10
    return h
def main2(path):
    rows=extract(path,detail=True);out={}
    folds=json.loads((D/'r2_folds.json').read_text())
    ent=json.loads((D/'entropy.json').read_text())
    for mode in RULES:
        for label in ('literal','variant','robust'):
            name=('tree_' if mode=='raw' else 'atoms_'+mode+'_')+label
            material=load(rows,mode,label)
            data=[s for pg,i,s in material]
            proof=json.loads((D/(name+'.json')).read_text())
            inventories=check(data,proof)
            counts=Counter(''.join(data))
            heldout=[r for r in material if folds[r[0]]['phase']=='test']
            table=ent[name]
            assert len(heldout)==table['lines'] and len(inventories)==len(table['details'])==table['possible']
            hs=[test_entropy(heldout,item,s)for item,s in zip(table['details'],proof['solutions'])]
            assert abs(min(hs)-table['min'])<1e-10 and abs(max(hs)-table['max'])<1e-10
            out[name]=dict(lines=len(data),units=counts.total(),alphabet=len(counts),
                ch=counts['C'],sh=counts['S'],qo=counts['Q'],dictionaries=len(inventories),
                longest=max(len(x)for ss in inventories for x in ss),test_lines=len(heldout),
                min_H=round(min(hs),9),max_H=round(max(hs),9))
    print(json.dumps(out,indent=2))
if __name__=='__main__':main2(Path(sys.argv[1]) if len(sys.argv)>1 else D.parent/'ZL3b-n.txt')
