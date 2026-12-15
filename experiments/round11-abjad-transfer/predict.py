"""Rank projections from signs in Aboulfotouh Zenodo 11180632, Table 2.
Input bound to the given PDF binary, source never executed. Python 3.12.
"""
from pathlib import Path
import re,sys,json,hashlib,bisect,collections,itertools,subprocess
import fitz
import numpy as np
from PIL import Image

URL='https://zenodo.org/records/11180632/files/H-Aboulfotouh-Decoding-MS-408-11-5-2024%5B1%5D.pdf'
SHA='2855e704178c259740cd9d71471d5c5afe27e03f868e52c55eeca500d489ee34'
TABLE=['1.1.7','1.2','2.1','2.5',
'2.25','3.1','3.5','3.6',
'3.17/19','6.1','7.1','7.5',
'7.6','7.5.1','8.7.1','9.7/7.9',
'10.2/2.7.3','10.1/8.2.1','10.6/8.2.6','11.1.7',
'12.2/13','15.5/13.2.5','15.6/13.2.6','15.2.5',
'16.2/17','17.2/18','22.1','28.4/4.28']
assert len(TABLE)==28
RANKS=[None]+[str(i) for i in range(1,29)]+TABLE
# Table 2 on p32. Y of bottom borders, then x of vertical separators.
Y=[119.3,166.3,202.,237.9,273.4,309.,344.6,392.1,427.6,463.6,499.9,535.4,570.8,606.5]
X=[126.3,203.8,299.8]
def sha(data):return hashlib.sha256(data).hexdigest()
def source(infile,fetch=False):
    if fetch and not infile.exists():
        raw=subprocess.check_output(['curl','-fsSL','--proto','=https','--proto-redir','=https','--max-time','125',URL])
        assert sha(raw)==SHA
        infile.parent.mkdir(exist_ok=True,parents=True)
        infile.write_bytes(raw)
    assert sha(infile.read_bytes())==SHA
    return fitz.open(infile)
def images(page,left,right):
    out=[]
    for v in page.get_image_info(xrefs=True):
        x,y,u,w=v['bbox']
        if left<(x+u)/2<right:out.append((v['xref'],(x+u)/2,(y+w)/2))
    return out
def templ(doc):
    lookup={}
    for ref,x,y in images(doc[31],54,378):
        cell=1+bisect.bisect(Y,y)*4+bisect.bisect(X,x)
        assert 1<=cell<=56 and ref not in lookup
        lookup[ref]=cell
    assert set(lookup.values())==set(range(1,57)) and len(lookup)==108
    return lookup
def mask(d,xref):
    p=fitz.Pixmap(d,xref)
    assert p.n in [1,3]
    b=np.frombuffer(p.samples,dtype=np.uint8).reshape((p.height,p.width,p.n)).mean(axis=2)<128
    y,x=np.where(b);c=b[y.min():y.max()+1,x.min():x.max()+1]
    s=np.asarray(Image.fromarray(c.astype('uint8')*255).resize((64,64),Image.Resampling.BILINEAR))>127
    return c.shape,c.tobytes(),s
def classify(doc,lookup,refs):
    key={n:mask(doc,n) for n in lookup}; cls={};diag=[]
    for n in sorted(set(refs)):
        seen=mask(doc,n)
        exact=[k for k in key if key[k][:2]==seen[:2]]
        scores=sorted(((int(np.sum(seen[2]&m[2]))/int(np.sum(seen[2]|m[2])),k) for k,m in key.items()),reverse=True)
        (a,k),(b,t)=scores[:2]
        if n in key:result=n;kind='object'
        elif len(exact)==1:result=exact[0];kind='mask'
        elif a>=.85 and a-b>=.08:result=k;kind='visual'
        else:result=None;kind='unknown'
        cls[n]=result
        diag.append([n,kind,result or '?',RANKS[lookup[result]] if result else '?',k,f'{a:.6f}',t,f'{b:.6f}'])
    return cls,diag
def signs(doc,page):
    p=doc[page-1]
    lines=sorted(set(round(x['rect'].y0,1) for x in p.get_drawings() if x['rect'].height<1 and x['rect'].x0<123<x['rect'].x1))
    lines=lines[1:] if page==33 else lines
    rows=collections.defaultdict(list)
    for n,x,y in images(p,95.8,161.8):
        i=bisect.bisect(lines,y)
        rows[i].append((x,n))
    assert sorted(rows)==list(range(1,len(lines))) and len(rows)=={33:22,34:22,35:12}[page]
    return [(str(page)+'.'+str(i).zfill(2),tuple(n for x,n in sorted(rows[i]))) for i in sorted(rows)]
def rankset(ids,lookup):
    if None in ids:return ['?']
    vals=[RANKS[lookup[k]].split('/') for k in ids]
    return list(dict.fromkeys('.'.join(x) for x in itertools.product(*vals)))
def sensitivity(ids,lookup):
    if None in ids:return ['?']
    def comp(z):
        if not z:yield ();return
        if z[0]==140:
            yield from comp(z[1:])
            if z[:2]==(140,140):
                for t in comp(z[2:]):yield (123,)+t
        for t in comp(z[1:]):yield (z[0],)+t
    def contract(items):
        if not items:yield ();return
        if items[:2]==('1','1'):yield from contract(items[1:])
        for tail in contract(items[1:]):yield (items[0],)+tail
    return sorted({'.'.join(a) for v in comp(ids) for l in rankset(v,lookup) for a in contract(tuple(l.split('.')))})
def write(path,rows):
    path.write_text(''.join('\t'.join(map(str,r))+'\n' for r in rows))
def main():
    doc=source(Path(sys.argv[1]),'--fetch' in sys.argv)
    dest=Path(sys.argv[2]);dest.mkdir(exist_ok=True,parents=True)
    key=templ(doc)
    write(dest/'table2.tsv',[['cell','object','ranks']]+[[v,k,RANKS[v]] for k,v in sorted(key.items(),key=lambda a:(a[1],a[0]))])
    groups=[signs(doc,j) for j in [33,34,35]]
    cls,diag=classify(doc,key,[n for g in groups for _,ns in g for n in ns])
    write(dest/'masks.tsv',[['xref','type','maps_to','ranks','best','overlap','runner','second']]+diag)
    for n,rows in [('control.tsv',groups[0]),('prediction.tsv',groups[1]+groups[2])]:
        trial=[['id','objects','matched_objects','first','permitted','sensitivity']]
        for idx,refs in rows:
            ids=tuple(cls[ref] for ref in refs)
            p=rankset(ids,key);w=sensitivity(ids,key)
            assert set(p).issubset(set(w))
            trial.append([idx,','.join(map(str,refs)),','.join(str(k or '?') for k in ids),p[0],'/'.join(p),'/'.join(w)])
        write(dest/n,trial)
    print('training',len(groups[0]),'test',len(groups[1])+len(groups[2]),'rows')
if __name__=='__main__':main()
