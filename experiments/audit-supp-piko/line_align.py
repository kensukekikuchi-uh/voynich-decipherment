#!/usr/bin/env python3
from pathlib import Path
from collections import defaultdict
from functools import lru_cache
from ctypes import CDLL,c_char_p,c_int
from itertools import product
import json,re,sys
from mechanical import rows,K49

def physical(root,ed,f,commas,p0=False):
    fn={'ZL':'ZL3b-n.txt','IT':'calendar/IT2a-n.txt','RF':'calendar/RF1b-er.txt'}[ed]
    for line in (root/fn).read_bytes().decode('latin1').splitlines():
        h,sep,body=line.partition('>')
        if not h.startswith(f'<f58{f}.') or not sep:continue
        pos,locator=h.rsplit('.',1)[-1].split(',',1)
        if locator[1:] not in (['P0'] if p0 else ['Pc','P0']):continue
        for sep in ['<->','<~>']:
            body=body.replace(sep,'.')
        s=re.sub('<[^>]*>','',body).strip()
        s=s.replace(',', '.' if commas else '')
        norm=' '.join(w if re.fullmatch('[a-z]+',w)else '?' for w in s.split('.')if w)
        yield int(pos),norm
def mapping(table,i):
    a=table[:]
    if i[0]:a[7]='g'
    if i[1]:a[16]='ii'
    if i[2]:a[3],a[11]=a[11],a[3]
    if i[3]:a[20],a[21]=a[21],a[20]
    return dict(zip(K49,a))
def projected(a,k,reverse,keep_spaces):
    for row in a:
        norm=' '.join(row.split())
        if reverse:norm=norm[::-1]
        yield ''.join(k.get(c,' ' if keep_spaces else '')for c in norm)
def calc(A,B,ed):
    # Each output row consumes one physical row. Keep states by omissions used so
    # only rows feasible by the fixed order enter the O(n * (m-n)) band.
    n,m=len(A),len(B)
    states={(0,0):{0:(1,())}}
    for j in range(m):
        for i in range(max(0,j-(m-n)),min(n,j)+1):
            v=states.get((j,i),{})
            if not v:continue
            def insert(I,S,C,P):
                q=states.setdefault((j+1,I),{})
                i0,p0=q.get(S,(0,P))
                q[S]=(i0+C,min(p0,P))
                # future deltas do not depend on preceding costs for this state
                for g in sorted(q)[2:]:del q[g]
            for score,(count,path)in list(v.items()):
                if m-j-1>=n-i:insert(i,score,count,path+(B[j][0],))
                if i<n:insert(i+1,score+ed(A[i],B[j][1]),count,path)
    z=states[m,n]; vals=sorted(z)
    s=vals[0];gone=z[s][1]
    kept=[(i,row)for i,row in B if i not in gone]
    assert len(kept)==n
    hits=[i for a,(i,b)in zip(A,kept)if a==b]
    return {'cost':s,'ways':z[s][0],'omitted':list(gone),'next_cost':vals[1]if len(vals)>1 else None,
        'equal_loci':hits,'counts':[n,m]}
def main(lib,root,pub,older,path):
    ed=CDLL(str(lib)).edit
    ed.argtypes=[c_char_p,c_char_p];ed.restype=c_int
    D=lru_cache(maxsize=120000)(lambda a,b:ed(a.encode('ascii'),b.encode('ascii')))
    assert D('hello','help')==2 and D('abc','abc')==0 and D('','xyz')==3
    k=json.loads((older/'key.json').read_text())['EVA']
    old=json.loads((older/'locations.json').read_text())
    result={}
    for f,n in [('r',25),('v',26)]:
        out={};a=rows(pub,n)
        for source,cm in product(('ZL','IT','RF'),(True,False)):
            b=list(physical(root,source,f,cm))
            tag=source+('split' if cm else 'join')
            vx=old[f][tag]
            cases=[]
            for i,choice in enumerate(product((False,True),repeat=4)):
                proj=mapping(k,choice)
                for space in (True,False):
                    b0=[(idx,w if space else w.replace(' ',''))for idx,w in b]
                    A=list(projected(a,proj,True,space))
                    val=calc(A,b0,D)
                    r,c,oracle=vx['sensitivity_16x2'][len(cases)]
                    assert (r,c)==(i,space)
                    assert (val['cost'],val['ways'],val['omitted'])==(oracle['cost'],oracle['count'],oracle['exemplar_omitted'])
                    cases.append(val)
            first=[False]*4
            forward=calc(list(projected(a,mapping(k,first),False,True)),b,D)
            base=cases[0]
            assert base['next_cost']==vx['reverse']['ranked'][1]['cost']
            assert forward['cost']==vx['raw']['ranked'][0]['cost']
            A0=list(projected(a,mapping(k,first),True,True))
            b0=list(physical(root,source,f,cm,True))
            p0=calc(A0,b0,D)
            assert p0['cost']==vx['P0']['ranked'][0]['cost']
            out[tag]=dict(primary=base,forward=forward,P0=p0,n_sensitivity=len(cases),ways_unique=sum(c['ways']==1 for c in cases),
                          unanimous_skips=sorted(set(tuple(c['omitted'])for c in cases)))
        result[f]=out
    path.write_text(json.dumps(result,indent=2,sort_keys=True)+'\n')
    for f,d in result.items():
        print(f,sum(z['ways_unique']for z in d.values()))
        print({k:(z['primary']['cost'],z['primary']['next_cost'],z['primary']['equal_loci'],z['primary']['omitted'],z['primary']['counts'])for k,z in d.items()if 'split'in k})
if __name__=='__main__':main(*map(Path,sys.argv[1:6]))
