#!/usr/bin/env python3
"""One prespecified secondary position match. No matching on scores."""
from harvest import *
from check import dist,stats,read,sha
from scipy.optimize import linear_sum_assignment
import numpy as np, math
def study():
    setup();st.FILES['ZL']=transfile('ZL3b-n.txt')
    Z=st.read();S={key(l):l for l in Z}
    cont={key(b) for a,b in zip(Z,Z[1:]) if st.cross(a,b)}
    C=rd('candidates.json');d=rd('numbers.json');W={}
    with zipfile.ZipFile(MAP) as z:
        for a in table(z,'words'):
            if a['page'] not in C:continue
            img='f94v+f95r' if a['page']=='f94v' else a['page']
            if a['image']!=img:continue
            if not a['ink_x0'].isdigit() or not a['ink_x1'].isdigit():continue
            W[a['word_id']]=(int(a['ink_x0']),int(a['ink_x1'])+1,a['reading'].replace('+','').replace(' ',''))
    def geom(l,i):
        n=len(l.words)
        if not l.words[-1] or '|' in l.seps[i:]:return None
        a=W.get(key(l)+'.w'+str(i+1));b=W.get(key(l)+'.w'+str(n))
        if not a or not b or a[2]!=l.words[i] or b[2]!=l.words[-1] or b[1]<=a[0]:return None
        return {'row':key(l),'j':i+1,'x':a[0],'span':b[1]-a[0],'initial':l.words[i][0]}
    out={}
    for k,rows in sorted(d['test'].items()):
        data={'eligible':0,'pairs':{}}
        for p in sorted(C):
            A=[];B=[];width=C[p]['width']
            for l in Z:
                if l.page!=p or key(l) not in cont or l.hand!=C[p]['hand']:continue
                if key(l) in rows:
                    q=geom(l,rows[key(l)]['j']-1)
                    if q is not None:A.append(q)
                for i in neutral(l):
                    q=geom(l,i)
                    if q is not None:B.append(q)
            data['eligible']+=len(A)
            if not A or not B:continue
            # cost per real assigned pair < 1, unmatched cost > total real cost
            cost=np.full((len(A),len(B)+len(A)),float(len(A)+1))
            for i,a in enumerate(A):
                for j,b in enumerate(B):
                    dx=abs(a['x']-b['x']);ds=abs(a['span']-b['span'])
                    if a['row']!=b['row'] and max(dx,ds)<=.055*width:cost[i,j]=(dx+ds)/width
            for i,j in zip(*linear_sum_assignment(cost)):
                if cost[i,j]>=1:continue
                data['pairs'][A[i]['row']]={'R':A[i],'X':B[j],'width':width}
        out[k]=data
    return out
if __name__=='__main__':
    assert sha('GEOMETRY.md')=='fada96e8f2d373e9cb812452426c4df23975e416722f4e5a305e57f57f386cc3'
    (HERE/'geometry.json').write_text(json.dumps(study(),indent=1,sort_keys=True)+'\n')

