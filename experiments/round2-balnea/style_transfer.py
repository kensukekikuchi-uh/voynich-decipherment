"""Test whether an apparent post hoc style-reduced pair transfers to the corresponding chapter in a second witness."""
from pathlib import Path
import json
import numpy as np
from scipy.stats import rankdata
from style import M,A,V,ap,drop,m
def run():
    out={}
    for cond in [False,True]:
        key='GZ' if cond else 'free'
        P,counts=m.perm(V,61993+int(cond),cond)
        P=np.vstack((np.arange(19),P))
        R={}
        pvals=[]
        for chars in ['','adtecv','adtecvki','adtecvkigjp']:
            for key2,pages in [('M',M),('A',A)]:
                sim=np.array([[m.jac(v,t) for t in drop(pages,chars)] for v in drop(V,chars)])
                s=np.zeros(len(P))
                for i in range(len(pages)-18):s=np.maximum(s,sim[P,i+np.arange(19)].mean(axis=1))
                p=rankdata(-np.round(s,10),method='max')/len(s)
                pvals.append(p)
                R[(chars or 'all')+'_'+key2]=dict(score=float(s[0]),individual_p=float(p[0]))
        family=np.stack(pvals,axis=1).min(axis=1)
        out[key]=dict(block_sizes=counts,results=R,min_p=float(family[0]),adjusted_p=float((family<=family[0]).mean()))
    chars='adtecvkigjp';pairs=[]
    for x,y,z in zip(drop(V,chars),drop(M[7:],chars),drop(ap[7:],chars)):
        pairs.append(dict(V=x[1],M=y[1],A=z[1],M_J=m.jac(x,y),A_J=m.jac(x,z),shared_M=''.join(sorted(x[3]&y[3])),shared_A=''.join(sorted(x[3]&z[3]))))
    out['cross_witness']=dict(pairs=pairs,M_J=float(np.mean([x['M_J'] for x in pairs])),A_J=float(np.mean([x['A_J'] for x in pairs])),
       surviving_full_match_count=sum(x['M_J']==x['A_J']==1 for x in pairs))
    return out
if __name__=='__main__':
 d=run()
 Path('style_transfer.json').write_text(json.dumps(d,indent=2)+'\n')
 for k in ('free','GZ'):print(k,d[k]['min_p'],d[k]['adjusted_p'])
 print('transfer',d['cross_witness']['M_J'],d['cross_witness']['A_J'],d['cross_witness']['surviving_full_match_count'])

