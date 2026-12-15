"""Constructive free-edge-first folds as sufficient witnesses for the marked displays.
This subclass does not require sliding through a slit or turning an occupied hinge."""
from layout import *
def sequences(n):
    out={}
    for flags in product(('over','under'),repeat=n-1):
        a=(n-1,)
        for i,d in zip(range(n-2,-1,-1),flags):
            rev=tuple(reversed(a))
            a=(i,)+rev if d=='over' else rev+(i,)
        out[a]=flags
    return out
def run():
    t=json.loads((BASE/'measured.json').read_text());w=t['mean_millionths_of_sheet_height']
    out={}
    for hinge in [1,2]:
        key=HINGES[hinge]+'/A'; ws=split(hinge,0)
        byside=[[w[k] for k in ix] for ix in ws]
        assert all(p==sorted(p,reverse=True) for p in byside)
        out[key]={}
        for v,ob in t['candidates'][key]['matching'].items():
            seq=[]
            for l,r in ob['co_visible_orders']:
                proposals=[sequences(len(z)).get(tuple(z)) for z in (l,r)]
                if all(z is not None for z in proposals):seq.append(proposals)
            out[key][v]=dict(left_right_free_end_first=seq,weights_millionths=byside)
            print(key,v,seq)
    assert all(any(z['left_right_free_end_first'] for z in d.values()) for d in out.values())
    save('witnesses.json',out)
if __name__=='__main__':run()
