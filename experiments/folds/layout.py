"""Exact small strip folds with zero panel thickness. No lexical model or geographic guesses."""
from itertools import permutations,product
from functools import lru_cache
from pathlib import Path
import json
from collections import Counter
BASE=Path(__file__).resolve().parent
A=('67v2','67v1','68r1','68r2','68r3i','68r3t')
B=('67r2','67r1','68v1','68v2','68v3i','68v3t')
SIDE=(A,B)
W=(10,10,10,10,10,6)  # tenths; i = spine-side part, t = terminal flap
HINGES={1:'prepared',2:'current',3:'control3',4:'control4',5:'control5'}
def save(name,obj):
    (BASE/name).write_text(json.dumps(obj,ensure_ascii=True,sort_keys=True,indent=2)+'\n')
def split(s,b):
    wings=(tuple(reversed(range(s))),tuple(range(s,6)))
    return tuple(reversed(wings)) if b else wings
def foldable(x,order):
    """x[j] is the boundary between blocks j-1,j; increasing order = bottom to top.
    Check that each turned hinge can connect its layers without intersecting a
    through-going block or interleaving another fold at the same position.
    A fold at x=0 cannot wrap the edge fixed to the rest of the book.
    """
    if min(x)<0:return False
    rank={v:i for i,v in enumerate(order)}
    hinges=[]
    for j in range(1,len(x)-1):
        a,b=sorted((rank[j-1],rank[j]))
        if x[j]==0 and a<rank[0]<b:return False
        for k in order[a+1:b]:
            if min(x[k],x[k+1])<x[j]<max(x[k],x[k+1]):return False
        for p,c,d in hinges:
            if p==x[j] and (a<c<b<d or c<a<d<b):return False
        hinges.append((x[j],a,b))
    return True
def masks(length,kind):
    if kind=='flat':yield (0,)*(length-1)
    elif kind=='closed':yield (1,)*(length-1)
    elif kind=='partly':yield from (m for m in product((0,1),repeat=length-1) if 0 in m and 1 in m)
    else:raise ValueError(kind)
def overlap(a,b):return min(a[1],b[1])>max(a[0],b[0])
def surface(order,tiles,b,top):
    # The first tile intersected from the chosen surface at the inner edge is
    # visible there. If obstructed anywhere by a nearer layer, it is not complete.
    obstruction=[]
    for k in reversed(order) if top else order:
        face=b^(k%2)^int(not top)
        for i,x0,x1 in tiles[k]:
            if x0==0:
                intact=not any(overlap(v,(x0,x1)) for v in obstruction)
                return (SIDE[face][i],intact)
            obstruction.append((x0,x1))
    raise AssertionError
@lru_cache(None)
def wing(indices,b,kind,widths=W):
    out=[]
    for mask in masks(len(indices),kind):
        blocks=[[indices[0]]]
        for m,i in zip(mask,indices[1:]):
            if m:blocks.append([])
            blocks[-1].append(i)
        x=[0];tiles=[]
        for j,bk in enumerate(blocks):
            u=x[-1];tiles.append([])
            for i in bk:
                v=u+(-1)**j*widths[i]
                tiles[-1].append((i,min(u,v),max(u,v)));u=v
            x.append(u)
        if min(x)<0:continue
        for order in permutations(range(len(blocks))):
            if foldable(x,order):
                out.append(dict(mask=''.join(map(str,mask)),x=x,bottom_to_top=order,
                            top=surface(order,tiles,b,True),bottom=surface(order,tiles,b,False)))
    return out
def window(a):
    n,full=a
    return n if full else n+'*'
def view(l,r):
    return tuple(window(t) for t in (l['bottom'],l['top'],r['top'],r['bottom']))
def family(s,b,kl,kr):
    L,R=split(s,b)
    grouped={}
    for left,right in product(wing(L,b,kl),wing(R,b,kr)):
        v=view(left,right)
        obj=grouped.setdefault(v,dict(window=v,example=[left,right],n_layer_orders=0))
        obj['n_layer_orders']+=1
    wins=list(grouped.values());p=Counter()
    for v in grouped:
        p['f67_front']+=v[0]=='67r1'
        p['f68_inner_right']+=v[2]=='68v2'
        p['both_folios']+=v[0]=='67r1' and v[2]=='68v2'
        p['q9_last_verso']+=v[3]=='67r1'
    return dict(n_windows=len(wins),possible_facing_pairs=sorted(set((v[1],v[2]) for v in grouped)),
        mark_compatible_windows=dict(p),windows=wins)
def q14():
    # Lower A view with vertical binding between the first and second panels.
    # Horizontal crease on top; printed geometry of top reverse compensates its flip.
    # For a column record (uppermost, lowermost) face after the horizontal fold.
    lower=('85r1','86v3','86v5');upper=('85r2','86v4','86v6')
    a_low=('Ros.SW','Ros.S','Ros.SE');a_high=('Ros.NW','Ros.N','Ros.NE')
    results=[]
    for forward,over in product((True,False),repeat=2):
        # If the top comes toward the viewer, upper B faces viewer. If it goes
        # behind the base then reverse sides touch and the exposed surfaces are A.
        top,bottom=(upper,lower) if forward else (a_low,a_high)
        # Moving the far-right stack left also swaps its upper and lower surfaces.
        v=(bottom[0],top[0],bottom[2] if over else top[1],bottom[1] if over else top[2])
        ok=(v[0]=='85r1',v[2]=='86v5',v[3]=='86v3')
        results.append(dict(top_toward_viewer=forward,far_right_over=over,exposed=v,mark_checks=ok,
            all_marks=all(ok),upright_external=forward))
    return results
def run():
    d={};all_intermediate={}
    for s,name in HINGES.items():
        for b in (0,1):
            key=name+'/'+('B' if b else 'A')
            d[key]={}
            for l,r in [('closed','closed'),('flat','flat'),('closed','flat'),('flat','closed'),('closed','partly'),('partly','closed')]:
                t=family(s,b,l,r)
                if not t['windows']:continue
                if s>2 and (l,r)!=('closed','closed'):continue
                d[key][l+'_'+r]=t
            item=d[key]['closed_closed']
            print(key,item['n_windows'],item['mark_compatible_windows'],item['possible_facing_pairs'])
    assert d['current/A']['closed_closed']['mark_compatible_windows']['both_folios']>0
    assert not d['prepared/A']['closed_closed']['mark_compatible_windows']['both_folios']
    assert d['prepared/A']['closed_closed']['mark_compatible_windows']['q9_last_verso']>0
    assert not d['current/A']['closed_closed']['mark_compatible_windows']['q9_last_verso']
    # Check flap size sensitivity under the otherwise equal width assumption.
    for s in [1,2]:
        for b in (0,1):
            L,R=split(s,b)
            vset=lambda widths:{view(l,r) for l,r in product(wing(L,b,'closed',widths),wing(R,b,'closed',widths))}
            assert vset(W)==vset((10,)*5+(4,))==vset((10,)*5+(9,))
    assert len([c for c in q14() if c['all_marks']])==1
    save('layout.json',dict(A=A,B_tile_order=B,dimensions=W,hinges=HINGES,q9=d,q14=q14(),
         columns=['outer_left_recto','inner_left_verso','inner_right_recto','outer_right_verso'],
         caution='* = not completely visible; i/t are parts of a single image. Counts are distinct exposures, not probabilities.'))
if __name__=='__main__':run()
