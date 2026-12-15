"""Literal V101 frequency-rank and sequence tests. Only named rank facts, no search for replacement keys."""
import re,itertools,hashlib,os,json,sys
from pathlib import Path
from collections import Counter
BASE=Path(os.environ.get('VM_ASC','inputs'))
H=Path(__file__).resolve().parent
PROVENANCE={'o':('i',1),'k':('m',10),'1':('t',5),'e':('s',6),'4':('c',11)}
PLACES={'4r.3':1,'5v.5':4,'9r.5':8,'13r.5':7}
VFILE='a39_gc.txt'
WORDS={'imtis':'ok1oe','cimtis':'4ok1oe','immitis':'okko1oe','cimmitis':'4okko1oe','imitis':'oko1oe'}
def digest(b):return hashlib.sha256(b).hexdigest()
def stream():
    b=(BASE/VFILE).read_bytes()
    assert digest(b)=='f278a451d873c520f7ab509c4af12152698a1d3efd2353924e177a565c17ba7e'
    raw=[line.decode('latin1') for line in b.splitlines()]
    assert all(re.fullmatch(r'<[^>]+>[^<>]+',s) for s in raw)
    return raw,[(line[1:].split('>',1)) for line in raw]
def interval(q,g):
    if not q[g]:return None
    return 1+sum(v>q[g] for v in q.values()),sum(v>=q[g] for v in q.values())
def ranks(chars):
    q=Counter(chars.translate({ord(x):None for x in '.?,=-\r\n'}))
    rt={}
    for g,(t,k) in PROVENANCE.items():
        p=interval(q,g)
        rt[g]=dict(goal=t,need=k,count=q[g],frequency=round(100*q[g]/q.total(),6),
                 rank=p,required_possible=p[0]<=k<=p[1],required_forced=p==(k,k))
    return q,dict(N=q.total(),alphabet=len(q),selected=rt)
def optional_words(u):
    bits=u.split(',')
    for b in itertools.product(('',' '),repeat=len(bits)-1):
        yield (bits[0]+''.join(a+x for a,x in zip(b,bits[1:]))).split()
def tokens(txt,comma):
    if comma=='join':txt=txt.replace(',','')
    groups=[(m.group(),m.start(),m.end()) for m in re.finditer('[^.,=-]+',txt)]
    if comma=='strict':return [w if txt[max(0,a-1):a]!=',' and txt[b:b+1]!=',' else None for w,a,b in groups]
    assert comma in ('split','join')
    return [w for w,a,b in groups]
def boundary_extrema(rows,term):
    lo,hi=0,0
    swings=[]
    for ind,(loc,s) in enumerate(rows,1):
        for blk in re.split('[.=-]+',s):
            if term not in blk.replace(',',''): continue
            cnt=Counter(w.count(term) for w in optional_words(blk))
            a,b=min(cnt),max(cnt)
            if a!=b:swings.append([ind,loc,blk,a,b])
            lo+=a;hi+=b
    return dict(minimum=lo,maximum=hi,variable=swings)
def query(rows,term):
    res={}
    for mode in ('split','join','strict'):
        hits=[]
        for i,(loc,s) in enumerate(rows,1):
            for j,w in enumerate(tokens(s,mode),1):
                if w==term:hits.append([loc,j,i])
        res[mode]=dict(n=len(hits),instances=hits)
    res['optional_comma']=boundary_extrema(rows,term)
    res['substring']=sum(s.count(term) for loc,s in rows)
    return res
def compare():
    raw,rows=stream()
    text=''.join(s for loc,s in rows)
    q,p=ranks(text)
    score={'main':p,'asciiCaseInsensitive':ranks(text.translate(str.maketrans('ABCDEFGHIJKLMNOPQRSTUVWXYZ','abcdefghijklmnopqrstuvwxyz')))[1],
       'locatorsIncluded':ranks(''.join(raw))[1]}
    dupes={k:v for k,v in Counter(x[0] for x in rows).items() if v>1}
    idx={};diagnostics=[]
    for i,(loc,s) in enumerate(rows,1):
        if loc in PLACES:
            j=PLACES[loc]-1
            assert loc not in idx
            idx[loc]=dict(n=j+1,row=i,words={k:tokens(s,k)[j] for k in ('split','join','strict')})
        for j,w in enumerate(tokens(s,'split'),1):
            if 'ok1oe' in w and w not in ('ok1oe','4ok1oe'):
                diagnostics.append([loc,j,w])
    assert idx.keys()==PLACES.keys()
    if not all(d['required_forced'] for d in p['selected'].values()):raise ValueError('No fixed key; do not interpret words.')
    show={x:''.join(PROVENANCE[c][0] for c in w) for x,w in WORDS.items()}
    assert all(s==v for s,v in show.items())
    # A prespecified 25-symbol cutoff and diagnosed 24-symbol cutoff. A blank is a separator.
    def blank(k):
        assert q.most_common(k+1)[k-1][1]>q.most_common(k+1)[k][1]
        good={g for g,n in q.most_common(k)}|set('.,=-')
        return [(loc,''.join(g if g in good else '.' for g in s)) for loc,s in rows]
    subs={w:query(rows,t) for w,t in WORDS.items()}
    blanks={k:{w:boundary_extrema(blank(k),t) for w,t in WORDS.items()} for k in (24,25)}
    pred={'original':subs,'blanked':blanks,'greedy_extra':diagnostics}
    for u in ('imtis','cimtis'):
        for k in (24,25):
            d=blanks[k][u];assert d['minimum']<=d['maximum']
    # Plain prefix-marginal fit discovered after the first counts; not a preregistered corpus filter.
    pred['negative_4_lookbehind']=sum(len(re.findall('(?<!4)ok1oe',s)) for loc,s in rows)
    assert pred['negative_4_lookbehind']==subs['imtis']['substring']-subs['cimtis']['substring']
    return dict(rows=len(rows),same_labels=dupes,ranks=score,places=idx,
            variants=pred,insertions_for_immitis_over_imtis=2)
if __name__=='__main__':print(json.dumps(compare(),ensure_ascii=True,indent=1))

