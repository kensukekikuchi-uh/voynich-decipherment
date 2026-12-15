#!/usr/bin/env python3
"""MS 408 quire 20 terminal layout, physical marks & coordinate diagnostics.
Rectangles are approximate measured positions in Yale full IIIF JPEGs; report observable
pixels, not automatic identification of holes, ink composition, author, date or text."""
import anchor as A
import controls as C
from PIL import Image
import numpy as np
from scipy.ndimage import label,find_objects
from collections import Counter
import re,json,itertools
JPGS=list(range(1006255,1006278,2))+[1006270,1006272,1006274,1006276]
URLS={str(i)+'.jpg':f'https://collections.library.yale.edu/iiif/2/{i}/full/full/0/default.jpg' for i in JPGS}
URLS['ZL3b-n.txt']=A.URLS['ZL3b-n.txt']
URLS['mccrone.pdf']='https://library.yale.edu/sites/default/files/2026-06/voynich_analysis.pdf'
def text():
    rows={};p=None
    for line in (A.D/'ZL3b-n.txt').read_text(encoding='latin1').splitlines():
        if re.match('<f[^.>]+>',line):
            p=line.split('>')[0][1:] if '$Q=T' in line and 'f116v' not in line else None
            if p:rows[p]=dict(n=0,marks=[],ends=[])
        elif p:
            z=rows[p]
            if line.startswith('#') and ('star' in line and 'point' in line):z['marks'].append(z['n']+1)
            if re.match(r'<f[^.]+\.\d+,',line):
                z['n']+=1
                if '<$>' in line:z['ends'].append(z['n'])
    for z in rows.values():
        z['tail']=z['n']-z['marks'][-1]
        z['unmarked_paragraphs']=[n+1 for n in z['ends'] if n+1 not in z['marks'] and n+1<=z['n']]
    return dict(pages=rows,side_count=len(rows),marker_records=sum(len(z['marks']) for z in rows.values()),
                other_tails=Counter(z['tail'] for p,z in rows.items() if p!='f116r'))
def components(a,x,y,u,v,t):
    b=a[y:v,x:u];q,n=label(b<t)
    out=[]
    for j,(sy,sx) in enumerate(find_objects(q)):
        pix=q[sy,sx]==j+1;k=int(pix.sum())
        if k>=10:
            out.append(dict(area=k,xyxy=[x+sx.start,y+sy.start,x+sx.stop,y+sy.stop]))
    return sorted(out,key=lambda z:-z['area'])[:5]
def pixels():
    results={}
    for i in sorted(JPGS):
        a=np.asarray(Image.open(A.D/f'{i}.jpg'))[:,:,1]
        folio=103+(i-1006254)//2+2*(i>=1006266)
        box=(2050,2820,2260,2940) if i%2 else (380,2820,630,2940)
        results['f'+str(folio)+('v' if i%2 else 'r')]=dict(oid=i,xyxy=box,
                                largest={t:components(a,*box,t) for t in [45,55,60,65,75]})
    return results
def sample16():
    # McCrone Table 1: 6.9 from top and 2.9 from left (cm). Contrast a *hypothetical* swap.
    # Current catalogue scale approx 22.5×16cm; earlier 23.5×16.2 unreliable, used only as sensitivity.
    a=np.asarray(Image.open(A.D/'1006277.jpg'))[:,:,1];r=[]
    for height,width in [(22.5,16),(23.5,16.2)]:
        for cmx,cmy in [(2.9,6.9),(6.9,2.9)]:
            centers=[]
            for x0,x1,y0,y1 in itertools.product((292,370),(2470,2540),(120,190),(3375,3510)):
                centers.append((round(x0+(x1-x0)*cmx/width),round(y0+(y1-y0)*cmy/height)))
            xx,yy=zip(*centers);box=(min(xx)-30,min(yy)-30,max(xx)+30,max(yy)+30)
            r.append(dict(size_hw_cm=[height,width],left_top_cm=[cmx,cmy],region_plus30=box,
               largest={t:components(a,*box,t) for t in [90,110,125]}))
    return r
def side():
    # Conditional: do not equate the adjacent German phrase with Voynich.
    cases=[]
    for f in A.EVA:
        raw=A.raw(f)['f66r.82'][1]
        for s in [False,True]:
            v=A.prep(raw,s)
            if v not in cases:cases.append(v)
    readings=[['der','mus','del'],['der','mus','mel'],['der','mus','teil'],['der','nem','musmel'],
              ['der','nem','musmel','vnd'],['der','nem','musmel','vnd','bolayn']]
    result=[]
    for inp,o in itertools.product(cases,readings):
        if len(inp)!=len(o):continue
        cnt=Counter()
        for k in range(4):
            v=[C.tv(x,k) for x in inp]
            cnt['tried']+=1
            cnt['forward']+=int(A.solutions(v,o)!=None)
            cnt['forward_with_deletion']+=int(C.backward(v,o))
            cnt['reverse_with_deletion']+=int(C.backward(o,v))
        result.append(dict(ev=inp,target=o,counts=cnt))
    return result
if __name__=='__main__':
    f=A.files(URLS)
    out=dict(inputs=f,markers=text(),dark=pixels(),sample16=sample16(),f66r=side())
    (A.HERE/'layout.json').write_text(json.dumps(out,indent=2)+'\n')
    print(out['markers']['marker_records'],out['markers']['other_tails'])
    print([(x['left_top_cm'],x['region_plus30'],[i['area'] for i in x['largest'][110]]) for x in out['sample16']])
    print(out['f66r'])

