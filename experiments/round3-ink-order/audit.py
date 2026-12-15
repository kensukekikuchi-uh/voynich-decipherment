#!/usr/bin/env python3
"""Checks for sparse row coverage and reverse-screen contamination.
Crosscheck the mirrored shapes with train/test strips smoothed separately.
No corpus or image bytes are saved in this folder."""
from verso import *
from measure import ZONES
def split_pale(a,b):
    T,W=pale(a)
    R,G,B=channels(a)
    U=backmask(b,T.shape)
    stripes=(np.indices(W.shape)[0]//50%2==0)
    orig=np.clip(G-R+18,0.,18.)
    S=[]
    for hold in [stripes,~stripes]:
        w=W*hold
        Z=normav(orig,w,1.1)-normav(orig,w,12)
        S.append(corrgrid(Z,w,U))
    ij=np.unravel_index(S[0].argmax(),S[0].shape)
    return dict(dx=8*(int(ij[1])-20),dy=8*(int(ij[0])-20),train=r(S[0][ij]),test=r(S[1][ij]))
def bodycheck():
    base='VT0e-n.txt';sha='e13ba5e073cae54722bc095db8eb9a1aa9c7105f45a70f66a0aad236077f2426'
    fetch(transfile(base),'https://www.voynich.nu/data/'+base,sha,5000000)
    record={}
    for name in [*FILES,base]:
        q=parse(transfile(name))
        t=q['f79r.44']
        record[name]=dict(sha=digest(transfile(name)),first=t.words[0],length=len(t.words))
    return record
def main():
    pages=CASES+list(HELD)+[p[:-1]+'v' for p in HELD]
    photographs(pages)
    names,groups=subset(pages)
    info={p:dict(sha=names[p]['sha256'],source=names[p]['iiif_image']) for p in pages}
    data=json.loads((ROOT/'verso.json').read_text())
    layout=json.loads((ROOT/'layout.json').read_text())
    checks={};zones={}
    for p in ['f26r','f93r',*HELD]:
        a=native(p)
        v=p[:-1]+'v';b=native(v)
        d=split_pale(a,b);checks[p+'_'+v]=d
        print(p,d,flush=True)
        if p=='f26r':
            for t in ('f25v','f93v'):checks[p+'_'+t]=split_pale(a,native(t))
        target=data['items'][p]['match'] if p in HELD else data['controls'][p+'_'+v]
        m=backmask(b,channels(a).shape[1:]);z=shift(m,target['dx']//8,target['dy']//8)
        g=guard(z,a.shape);q=z.repeat(8,0).repeat(8,1)
        if p=='f93r':
            for k,box in ZONES.items():
                zones[k]=dict(in_mirrored_paint=r(prop(q,box)),in_guard=r(prop(g,box)))
        elif p in HELD:
            x,y,w,h=layout['items'][p]['base']['wide_painted_gaps'][0]['xywh']
            box=[x,y,x+w,y+h]
            zones[p]=dict(in_mirrored_paint=r(prop(q,box)),in_guard=r(prop(g,box)))
    notes=bodycheck()
    witnesses=[l['word'] for l in groups['f79r'][44]]
    result=dict(sources=info,readings=notes,valid_last_line_boxes=witnesses,
            split_smoothed=checks,reverse_impacts=zones)
    print(witnesses,notes,zones)
    (ROOT/'checks.json').write_text(json.dumps(result,indent=1,allow_nan=False)+'\n')
if __name__=='__main__':main()

