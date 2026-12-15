"""Exact page-stratified randomization for Lc vs Lf body echo. No duplicate-as-translation inference."""
from pathlib import Path
from collections import Counter
from math import comb
from fractions import Fraction
import json
Q=json.loads(Path("loci.json").read_text())
def usable(p):
 for t in p["labels"]:
  if len(t['words'])==1 and t['words'][0][0] and len(t['span'])==1:
   yield t['t'],t['words'][0],t['span'][0]
def table(q):
 records={}
 for k,p in q.items():
    n=Counter(t['t'] for t in p['labels']);L=Counter(t for t,w,i in usable(p))
    lines=Counter(t['t'] for t in p['labels'] for j in t['span'])
    records[k]=dict(labels=n,lines=lines,clear_single=L,body_tokens=len(p['text']))
 return records
def overlap(q,index=0,match_len=False,drop89=False):
    # H0 random assignment with exact roles retained inside page (or page and exact glyph-string length).
    groups=[];nLc=nLf=hitsC=hitsF=0;by_page={};hit_ids=[]
    for k,p in q.items():
        if drop89 and k=='f89v2': continue
        words=set(w[index] for w in p['text'])
        rows=list(usable(p))
        if not words or len({s for s,w,i in rows})<2:continue
        cells={}
        for s,w,i in rows:
            hit=w[index] in words
            g=w[1] if match_len else 0
            cells.setdefault(g,Counter())[s,hit]+=1
            if hit:hit_ids.append((k,i,s))
        for g,c in cells.items():
            a,b,x,y=c['Lc',True],c['Lc',False],c['Lf',True],c['Lf',False]
            nLc+=a+b;nLf+=x+y;hitsC+=a;hitsF+=x
            by_page.setdefault(k,[]).append([g,a,b,x,y])
            groups.append((a+b+x+y,a+x,a+b))
    dist=[Fraction(1)]
    for n,h,c in groups:
        out=[Fraction(0)]*(len(dist)+min(h,c))
        for z in range(max(0,c-n+h),min(h,c)+1):
            p=Fraction(comb(h,z)*comb(n-h,c-z),comb(n,c))
            for j,q0 in enumerate(dist):out[j+z]+=q0*p
        dist=out
    assert sum(dist)==1
    lo=sum(dist[:hitsC+1]);hi=sum(dist[hitsC:])
    return dict(panels=len(by_page),nLc=nLc,nLf=nLf,hitsC=hitsC,hitsF=hitsF,expected_hitsC=round(sum(i*float(p) for i,p in enumerate(dist)),6),
                p_low=round(float(lo),8),p_high=round(float(hi),8),p_two=round(float(min(1,2*min(lo,hi))),8),
                groups=by_page,hit_ids=hit_ids)
def test(q):
    labels={t:[w[0] for p in q.values() for s,w,i in usable(p) if s==t] for t in ('Lc','Lf')}
    freq={t:dict(clear=len(a),distinct=len(set(a)),pairs=sum(comb(h,2) for h in Counter(a).values()),coincidences=[[(k,i) for k,p in q.items() for s,w,i in usable(p) if s==t and w[0]==r] for r,h in Counter(a).items() if h>1]) for t,a in labels.items()}
    return dict(panels=table(q),repeat=freq,full=overlap(q),length=overlap(q,match_len=True),avoid89v2=overlap(q,drop89=True),prefix3=overlap(q,index=2))
if __name__=='__main__':
    values={s:test(q) for s,q in Q.items()}
    for s,q in values.items():
        print(s,q['repeat']['Lc'],[(k,q[k]['nLc'],q[k]['nLf'],q[k]['hitsC'],q[k]['hitsF'],q[k]['p_two']) for k in ['full','length','avoid89v2','prefix3']])
    Path('label_counts.json').write_text(json.dumps(values,separators=(',',':'))+'\n')

