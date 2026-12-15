"""Apply stricter bounds only on ZL cases surviving the all-order necessary condition."""
from all_orders import *
def check():
    R=data()
    out={}
    for src in ['ZL','ZL_split']:
        q=b.P[src];hist={}
        for layout in ('sequential','nested'):
            rec=[]
            for left in permutations(range(75,80)):
                fols=([f for i in left for f in (i,159-i)] if layout=='sequential'
                      else list(left)+[159-i for i in left[::-1]])
                pars=[p for f in fols for side in 'rv' for p in q[f'f{f}{side}']]
                seq=[p[1] for p in pars]
                W=[R[num]['word'] for num in b.orders['M']]
                if fit(W,seq) is None:continue
                docs=[b.D['edition']['case'].get(str(i),[]) for i in b.orders['M']]
                basic=b.model([[w] for w in W],pars,False)
                assert basic['possible']
                rec.append(dict(order=fols,with_length=b.model(docs,pars,False)['possible'],with_length_and_ends=b.model(docs,pars,True)['possible']))
            hist[layout]=rec
            print(src,layout,len(rec),sum(v['with_length'] for v in rec),sum(v['with_length_and_ends'] for v in rec))
        out[src]=hist
    return out
if __name__=='__main__':
    Path('survivors.json').write_text(json.dumps(check(),indent=2)+'\n')

