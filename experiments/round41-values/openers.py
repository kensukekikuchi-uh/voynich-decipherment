"""Reliteralization of public APPLY-03 methods; two declared segmentations."""
import collections as co,hashlib,re,json,os
from pathlib import Path
D=Path(os.environ['VOY_MARG_DATA'])
witness='ZL_ivtff_2b ZL3b-n IT2a-n RF1b-e VT0e-n GC2a-n'.split()
starts='vxmi'
hdr=r'^<(f\d+[rv]\d*)>'
loc=r'^<((f\d+[rv]\d*)\.\d+),([@*+=][a-zA-Z][a-zA-Z0-9]*)>\s*(.*)'
def scan(w,strict):
    data=(D/(w+'.txt')).read_bytes().decode('latin1').splitlines()
    assert 'Eva' in data[0]
    panels=[]; tokens=[]; n=0
    for ln in data:
        q=re.match(hdr,ln)
        if q:panels.append(q[1])
        m=re.match(loc,ln)
        if not m:continue
        n+=1
        id,fo,kind,txt=m.groups()
        assert fo==panels[-1]
        if strict:
            txt=txt.replace('<->','.')
        txt=re.sub(r'<[^>]*>','',txt).replace('{','').replace('}','')
        if not strict:
            txt=re.sub(r'\[([^]:]*)(?::[^]]*)?\]',r'\1',txt).replace('?','')
        for i,x in enumerate(re.split(r'\.' if strict else '[.,]',txt),1):
            x=x.strip()
            if not x or re.fullmatch(r'@\d+;',x):continue
            if strict and not re.fullmatch('[a-zA-Z]+',x):continue
            tokens.append((fo,id,kind,i,x))
    return tokens,panels,n
def summarize(tokens,panels,n):
    def count(els):
        c=co.Counter(x[-1][0] for x in els)
        return {s:c[s] for s in 'vVxXmMiI' if c[s]}
    hits=[x for x in tokens if x[-1][0].lower() in starts]
    per=co.Counter(x[0] for x in hits)
    return dict(panels=len(panels),loci=n,tokens=len(tokens),hit_panels=len(per),hits=len(hits),openers=count(hits),
        singleton=count(x for x in hits if len(x[-1])==1),f57v3=count(x for x in hits if x[1]=='f57v.3'),
        f57v_rest=count(x for x in hits if x[0]=='f57v' and x[1]!='f57v.3'),
        other_panels=count(x for x in hits if x[0]!='f57v'),
        per_panel=dict(per.most_common()),
        multi_P=[(l,t) for f,l,k,i,t in hits if k[1]=='P' and len(t)>1 and f!='f57v'])
def prior():
    N=11746;num=[9,7,6,1];den=[9,8,9,3];ratios=[31.5,27.5,20.9,10.5]
    ok={s:[n for n in range(1,N) if abs(a*N/(b*n)-r)<.0500001] for s,a,b,r in zip(starts,num,den,ratios)}
    return dict(N=N,app=num,total=den,nonapp=[t-a for t,a in zip(den,num)],possible_den_if_pooled_OE=ok,common_den=sorted(set.intersection(*map(set,ok.values()))))
def go():
    out={'rounded_probe07':prior(),'APPLY-03':{},'conservative':{}}
    for strict,lane in enumerate(['APPLY-03','conservative']):
        for w in witness[:-1]:
            out[lane][w]=summarize(*scan(w,strict))
            print(lane,w,*(out[lane][w][k] for k in ['panels','loci','tokens','hit_panels','hits','openers','singleton','f57v3','f57v_rest','other_panels']))
    c=co.Counter(y for d in out['conservative'].values() for y in set(d['multi_P']))
    out['overlap']=[(l,t,c[l,t]) for l,t in out['conservative'][witness[0]]['multi_P'] if c[l,t]>=2]
    print(out['rounded_probe07'])
    print('strict variants overlap',out['overlap'])
    print('ZL2b top panels',list(out['APPLY-03'][witness[0]]['per_panel'].items()))
    return out
if __name__=='__main__':
    out=go()
    print('===JSON===')
    print(json.dumps(out,ensure_ascii=False,indent=1))

