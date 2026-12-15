#!/usr/bin/env python3
"""Sensitivity check for switch.py: closest prior-row left edge instead of ordinal position.
VT is the coordinate source. Policies compared only on identical two-way matchable tokens.
This does not test semantics, true pen placement, or writing direction."""
from switch import *
def locs(lines):
    ensuredata();result={}
    for pg,gl in groupby(lines,key=lambda l:l.page):
        rows=list(gl);f=DATA/(pg+'.js')
        if not f.exists():continue
        vals,box=json.loads(f.read_text())
        tgt=[vals[v][0] for v,x,y,w,h in box]
        orig=[(l.page,l.no,i) for l in rows for i in range(len(l.words))]
        src=[w for l in rows for w in l.words]
        seq=difflib.SequenceMatcher(a=src,b=tgt,autojunk=False)
        wi=float(np.median([w/len(vals[v][0]) for v,x,y,w,h in box if len(vals[v][0])>1]))
        for ix,ij,n in seq.get_matching_blocks():
            for d in range(n):
                v,x,y,w,h=box[ij+d]
                assert vals[v][0]==src[ix+d]
                if src[ix+d] and wi>0:result[orig[ix+d]]=(x/wi,(y+h/2)/wi)
    return result
def dataset():
    ls=align('VT');boxes=locs(ls);L={(l.page,l.no):l for l in ls}
    names=[];z=dat(ls,index=names)
    info=[]
    for k,(pg,n,i) in enumerate(names):
        a=L[pg,n-1];q=(pg,n,i)
        if q not in boxes:continue
        x,y=boxes[q];items=[]
        for j,w in enumerate(a.words):
            key=(pg,n-1,j)
            if key not in boxes:continue
            x1,y1=boxes[key]
            if 0<y-y1<12:items.append((abs(x-x1),j))
        if not items:continue
        gap,j=min(items)
        if j>=len(a.words)-1 or (i==0)!=(j==0) or not a.words[j]:continue
        v={'o':1,'q':-1}.get(a.words[j][0],0)
        info.append((k,i,j,gap,v))
    return z,np.array(info,dtype=[('k','i4'),('i','i4'),('j','i4'),('gap','f8'),('v','i4')])
def main():
    z,u=dataset()
    out={'source':'VT','eligible':len(z),'variants':{}}
    for cut in [1.5,.75]:
        a=u[u['gap']<=cut]
        orig=z[a['k']];xx=orig.copy();xx['V']=a['v']
        result={'same_index':int((a['i']==a['j']).sum()),'changed_V':int((orig['V']!=xx['V']).sum())}
        for name,data in (('ordinal',orig),('x',xx)):
            d=predict(data,'leaf')
            result[name]={k:d[k] for k in ('coefficients','all','head','inner')}
            print(cut,name,result['same_index'],result['changed_V'])
            for key in ['all','head','inner']:
                row=d[key]
                print(key,row['n'],row['switch_vs_same'],row['free_vs_switch'])
            print('free beta V inner',[r['free'][3] for r in d['coefficients'].values()])
        out['variants'][str(cut)]=result
    (HERE/'geometry_switch.json').write_text(json.dumps(out,indent=2)+'\n')
if __name__=='__main__':main()
