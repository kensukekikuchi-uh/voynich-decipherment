"""Independent static reconstruction of the two archived BM screens.
No execution of third-party code. Inputs via sources.txt; SQLite in-memory,
read only. Basra's regex definitions remain in the archive, not vendored.
"""
import ast,hashlib,itertools,json,os,random,re,sqlite3,zipfile
from collections import Counter,defaultdict
from functools import lru_cache
from pathlib import Path
src=Path(os.environ['VOY_MARG_DATA'])
H=lambda s:hashlib.sha256(s).hexdigest()
def dump(key,x):Path(key+'.json').write_text(json.dumps(x,indent=2,ensure_ascii=False)+'\n')
def blobs():
    for line in Path('sources.txt').read_text().splitlines():
        group,n,h,u=line.split()
        if group=='core':assert H((src/n).read_bytes())==h,n
    old=zipfile.ZipFile(src/'m30kb2.zip')
    a=zipfile.ZipFile(src/'m30kb4.zip')
    files={'db':a.read('translation/voynich_v20_corpus.db'),
           'txt':old.read('references/medical_corpus/bhesajja_manjusa_reocr.txt')}
    for i,t in enumerate(['formula_null_suite','ordered_formula_suite']):
        files['py'+str(i)]=a.read('teamb/scripts/'+t+'.py')
        files['out'+str(i)]=a.read('teamb/outputs/'+t+'.json')
    return files
def compile_rules(b):
    node=next(s for s in ast.parse(b['py0']).body if isinstance(s,ast.Assign) and getattr(s.targets[0],'id','')=='CONCEPTS')
    table=ast.literal_eval(node.value)
    assert len(table)==24
    labels=sorted(table)
    compiled=[[(labels.index(k),re.compile('|'.join(v[side]),re.I)) for k,v in table.items()] for side in [0,1]]
    @lru_cache(None)
    def lookup(text,side):
        hay=' '.join(re.sub("[^0-9a-zāīūṛṝḷḹṃṁḥṅñṭḍṇśṣ'-]+"," ",text.lower()).split())
        return tuple(i for i,p in compiled[side] if p.search(hay))
    return labels,lookup
def decode_db(b):
    db=sqlite3.connect(':memory:');db.deserialize(b['db'])
    db.execute('PRAGMA trusted_schema=OFF');db.execute('PRAGMA query_only=ON')
    q="""SELECT folio,section,line_no,position,eva,
           coalesce(decoded_v20,decoded_v17,decoded_v15,''),coalesce(meaning_fixed,''),
           coalesce(meaning,''),coalesce(decoded_v17,'')
         FROM tokens ORDER BY folio,line_no,position"""
    lines=defaultdict(list)
    for r in db.execute(q):lines[(r[0],r[2],r[1])].append(r[3:])
    db.close()
    return lines
def bundle(look,seq,side):
    # Unit order is definition order, not alphabetical. seq = fields per token.
    units=tuple(look(w,side) for w in seq)
    whole=tuple(sorted(look(' '.join(seq),side)))
    mapped=tuple(k for k,g in itertools.groupby(itertools.chain(*units)))
    return whole,mapped,units
def prepare(b,look):
    lines=decode_db(b)
    variants={'archive':(2,3,4),'decode':(2,),'v17':(5,),'gloss':(3,4)}
    V={mode:{loc:bundle(look,[' '.join(t[j] for j in cols) for t in row],0) for loc,row in lines.items()} for mode,cols in variants.items()}
    T=b['txt'].decode(errors='ignore').splitlines()
    W={}
    # Three LF/FF-aware Python splitlines records. Scan once per non-blank unit.
    for i in range(len(T)-2):
        text=' '.join(T[i:i+3]);r=bundle(look,text.split(),1)
        if len(r[0])>=2 or len(r[1])>=3:W[i+1]=r
    return lines,T,V,W
def motifs(r,k,mode,strict=False):
    a,m,units=r
    if not strict:
        if mode=='U':return set(itertools.combinations(a,k))
        return {m[j:j+k] for j in range(len(m)-k+1)}
    good=set()
    for i in range(len(units)-k+1):
        w=units[i:i+k]
        if not all(len(t)==1 for t in w):continue
        y=tuple(t[0] for t in w)
        if mode=='U':
            if len(set(y))==k:good.add(tuple(sorted(y)))
        elif all(a!=b for a,b in zip(y,y[1:])):good.add(y)
    return good
def idx(D,k,m,strict=False):
    out=defaultdict(int)
    for i,v in enumerate(D.values()):
        for motif in motifs(v,k,m,strict):out[motif]|=1<<i
    return out
def mask(M,N):
    bits=0
    for q in N:bits|=M.get(q,0)
    return bits
def shift(motif,P,kind):
    a=tuple(P[i] for i in motif)
    return tuple(sorted(a)) if kind=='U' else a
def score(M,N,kind,inverse):
    b=0
    for motif in N:b|=M.get(shift(motif,inverse,kind),0)
    return b.bit_count()
def sim(Q,kind,obs,num):
    # Q = (V index per variant, W motifs). Permute V labels; B mask uses inverse.
    rng=random.Random(20260509)
    totals=[]
    for _ in range(num):
        P=list(range(24));rng.shuffle(P)
        totals.append(score(*Q,kind,[P.index(i) for i in range(24)]))
    return totals
def validation():
    r=((1,3,5),(1,3,1,5),((1,),(),(3,),(1,5)))
    s=((1,3,5),(3,1,5),((3,),(1,),(5,)))
    A=dict(enumerate([r,s,r]));B={0:s}
    for kind in ['O','U']:
        U=idx(A,3,kind);N=idx(B,3,kind)
        assert mask(U,N).bit_count()==3
        assert mask(idx(A,3,kind,True),idx(B,3,kind,True)).bit_count()==1
        for P in itertools.permutations(range(6)):
            f=score(U,N,kind,[P.index(i) for i in range(6)])
            brute=sum(any(shift(w,P,kind) in N for w in motifs(v,3,kind)) for v in A.values())
            assert f==brute
def ids(mask,D):return [t for i,t in enumerate(D) if (mask>>i)&1]
def paired(W,labels):
    n=Counter(k for whole,s,u in W.values() if len(whole)>=2 for k in whole)
    ix=sorted(range(len(labels)),key=lambda i:(n[i],i))
    pairs=list(zip(ix[::2],ix[1::2]))
    def perms():
        for bits in range(1<<len(pairs)):
            P=list(range(len(labels)))
            for j,(x,y) in enumerate(pairs):
                if bits&(1<<j):P[x]=y;P[y]=x
            yield P
    return [[(labels[i],n[i]) for i in pair] for pair in pairs],list(perms())
def profile(V,W,labels,b):
    p,perms=paired(W,labels)
    output={'inputs':{f:H(x) for f,x in b.items()},'pairs':p,'modes':{},'examples':{}}
    tests={'U':(3,4,5),'O':(3,4)}
    den={m:json.loads(b['out'+str(i)])['sources']['BM_SriLanka'] for i,m in enumerate(tests)}
    for name,D in V.items():
        out=output['modes'][name]={'V_all':len(D),'V_ge2':sum(len(r[0])>=2 for r in D.values()),'V_seq3':sum(len(r[1])>=3 for r in D.values()),'W_ge2':sum(len(r[0])>=2 for r in W.values()),'W_seq3':sum(len(r[1])>=3 for r in W.values())}
        for m,sizes in tests.items():
            for k in sizes:
                label=m+str(k)
                M,N=idx(D,k,m),idx(W,k,m)
                live=mask(M,N)
                strict=mask(idx(D,k,m,True),idx(W,k,m,True))
                assert not strict & ~live
                obj=out[label]={'lines':live.bit_count(),'strict_slots':strict.bit_count(),'common_motifs':len(set(M)&set(N))}
                if name=='archive' and k<=4:
                    target=den[m]['null']['ge'+str(k)+'_values']
                    scores=sim((M,N),m,live.bit_count(),len(target))
                    obj['historical']={'lines':den[m]['ge'+str(k)],'iterations':len(target),
                            'null_same_n':sum(a==b for a,b in zip(target,scores)),
                            'published_p':den[m]['empirical_p_ge'+str(k)],'computed_p':(1+sum(y>=live.bit_count() for y in scores))/(1+len(target))}
                if name!='gloss':
                    A=Counter(score(M,N,m,P) for P in perms)
                    obj['paired']={'n':len(perms),'min':min(A),'max':max(A),'mean':sum(k*v for k,v in A.items())/len(perms),
                                   'at_least_observed':sum(v for k,v in A.items() if k>=live.bit_count()),'fraction':sum(v for k,v in A.items() if k>=live.bit_count())/len(perms)}
                if name=='archive':print(name,label,obj,flush=True)
                else:print(name,label,obj['lines'],obj['strict_slots'],flush=True)
        if name=='archive':
            max_u=max(min(max(len(r[0]) for r in W.values()),max(len(r[0]) for r in D.values())),1)
            for k in range(max_u,0,-1):
                if mask(idx(D,k,'U'),idx(W,k,'U')):break
            for kind,n in [('U',k),('O',4 if out['O4']['lines'] else 3)]:
                M=idx(D,n,kind);N=idx(W,n,kind)
                pairs=[]
                for motif in sorted(set(M)&set(N)):
                    for loc in ids(M[motif],D):
                        for source in ids(N[motif],W):pairs.append((loc,source,[labels[i] for i in motif]))
                pairs.sort()
                if kind=='O' and n==3:pairs=pairs[:1]
                output['examples'][kind+str(n)]=pairs
    return output
def run():
    validation();b=blobs();labels,get=compile_rules(b);L,T,V,W=prepare(b,get)
    report=profile(V,W,labels,b)
    print(report['examples'])
    dump('replica',report)
if __name__=='__main__':run()
