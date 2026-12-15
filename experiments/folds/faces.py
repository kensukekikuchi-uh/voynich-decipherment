"""Test book-mark visibility and exposed text edges at measured idealized widths.
This check supplements the plan's simple no-crossing test. It treats edge slivers
separately from fully exposed surfaces; counts are not posterior probabilities.
"""
from layout import *
from itertools import accumulate
def measured_faces(indices,widths,b):
    # All subsidiary hinges closed. x=0 spine, x>0 running out toward free edge.
    x=[0,*accumulate(((-1)**j)*widths[k] for j,k in enumerate(indices))]
    iv=[(min(u,v),max(u,v)) for u,v in zip(x,x[1:])]
    def visible(order,top):
        members=[];hidden=[]
        for j in reversed(order) if top else order:
            if not any(overlap(r,iv[j]) for r in hidden):
                members.append((SIDE[b^(j%2)^int(not top)][indices[j]],iv[j]))
            hidden.append(iv[j])
        return members
    for order in permutations(range(len(indices))):
        if foldable(x,order):
            yield dict(order=order,top=visible(order,True),bottom=visible(order,False))
def run():
    widths=json.loads((BASE/'widths.json').read_text())['mean_widths_per_height']
    w=tuple(round(x*1e6) for x in widths)
    out={}
    for s in [1,2]:
        for b in [0,1]:
            key=HINGES[s]+'/'+('B' if b else 'A')
            pairs=split(s,b)
            marks={}
            views=set();joint=0;last=0;allfaces=[]
            for l,r in product(*(measured_faces(ar,w,b) for ar in pairs)):
                for t in product(l['bottom'],l['top'],r['top'],r['bottom']):
                    v=tuple(q[0] for q in t)
                    views.add(v)
                    ok=(v[0]=='67r1' and v[2]=='68v2')
                    last_ok=v[3]=='67r1'
                    if not (ok or last_ok):continue
                    joint+=int(ok);last+=int(last_ok)
                    sub=marks.setdefault('/'.join(v),dict(windows=v,guarantees_f67_68=ok,q9=last_ok,
                            physical_spine_offsets_height=[q[1][0]/1e6 for q in t[1:3]],
                            co_visible_orders=[]))
                    sub['co_visible_orders'].append([l['order'],r['order']])
            out[key]=dict(n_exposures=len(views),pair_folio_orders=joint,quire_mark_orders=last,matching=marks)
            print(key,len(views),joint,last,list(marks))
    save('measured.json',dict(caution='A fully visible tile may be offset from the spine by a strip of an underlying panel.',mean_millionths_of_sheet_height=w,candidates=out))
if __name__=='__main__':run()
