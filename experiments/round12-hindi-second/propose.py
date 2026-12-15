"""Prediction from figure objects and published chart, never answer text."""
from pathlib import Path
import sys,collections,json,bisect,hashlib,itertools
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'round12-hindi-bridge'))
from revision import vkey,shift,CHART,nums
from cut import document
from predict import source,images,templ,signs,classify,RANKS
def sigmap(doc,pn,key):
    groups=collections.defaultdict(list)
    for k,x,y in sorted(images(doc[pn-1],55,389),key=lambda z:z[1]):groups[key[k]].append(k)
    return {n:(k,pos+1) for k,rr in groups.items() for pos,n in enumerate(rr)}
def order(p):
    return sorted(set(round(x['rect'].y0,1) for x in p.get_drawings() if x['rect'].height<1 and x['rect'].x0<125<x['rect'].x1))
def samples(doc):
    for pn in (23,24):
        p=doc[pn-1];sep=order(p);rows=collections.defaultdict(list)
        for n,x,y in sorted(images(p,101.4,199.4),key=lambda z:z[1]):rows[bisect.bisect(sep,y)].append(n)
        assert sorted(rows)==list(range(2,len(sep)))
        for row in sorted(rows):
            yield f'{pn}.{row-1:02d}',rows[row]
def training(d0,doc):
    k0=templ(d0);s0=sigmap(d0,32,k0)
    old=[z for p in [33,34,35] for z in signs(d0,p)]
    resolve,_=classify(d0,k0,[n for _,row in old for n in row])
    k2=vkey(doc);s2=sigmap(doc,22,k2)
    assert set(s0.values())==set(s2.values()) and len(s0)==len(s2)==108
    def prep(label,ids,s,key,chart):
        sigs=[s.get(a) for a in ids]
        ranks='.'.join(chart[key[x]].split('/')[0] if x in key else '?' for x in ids).split('.')
        return label,sigs,ranks
    for locus,refs in old:
        yield prep('old.'+locus,[resolve[a] for a in refs],s0,k0,RANKS)
    for pn in range(11,16):
        clusters=[]
        for z in sorted(images(doc[pn-1],55,555),key=lambda z:z[2]):
            if not clusters or z[2]-clusters[-1][-1][2]>9:clusters.append([])
            clusters[-1].append(z)
        for i,g in enumerate(clusters):
            yield prep(f'body.{pn}.{i+1}',[x[0] for x in sorted(g,key=lambda z:z[1])],s2,k2,CHART)
def rank_model(refs,k,model):
    if any(z not in k for z in refs):return '?'
    out=[]
    if model=='C':
        rr=list(refs)
        while rr:
            z=rr.pop(0)
            if z in (110,114) and rr and rr[0]==z:rr.pop(0)
            out.append('10' if z==110 else CHART[k[z]])
    else:
        out=[CHART[k[z]] for z in refs]
    ranks=bytes(map(int,'.'.join(out).split('.')))
    return nums(ranks if model=='A' else shift(ranks))
def calc(root,fetch=False):
    d0=source(root/'11180632.pdf',fetch);doc=document(root/'18404417.pdf',fetch)
    k=vkey(doc);sm=sigmap(doc,22,k)
    old=list(training(d0,doc))
    contains=lambda x,y:any(x[i:i+len(y)]==y for i in range(0,len(x)-len(y)+1))
    data=[]
    for label,refs in samples(doc):
        model={name:rank_model(refs,k,name) for name in 'ABC'}
        r={'id':label,'refs':refs,**model}
        if model['A']!='?':
            sigs=[sm[z] for z in refs]
            r['seen_chart']=[key for key,ss,rr in old if contains(ss,sigs)]
            r['seen_raw_rank']=[key for key,ss,rr in old if contains(rr,model['A'].split('.'))]
        data.append(r)
    assert len(data)==40
    return data
if __name__=='__main__':print(json.dumps(calc(Path(sys.argv[1]),'--fetch' in sys.argv),indent=1))
