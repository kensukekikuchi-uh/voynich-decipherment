"""C27-H independent replay. No W negative search and no H reference file.
Synthetic tests precede processing authorized offline data. No source material is written.
"""
import itertools, sys, hashlib, io, gzip, json, re, unicodedata, math
import random, xml.etree.ElementTree as ET, zipfile
from collections import Counter, defaultdict
from functools import lru_cache
from pathlib import Path
assert __debug__
ED=('ZL','IT','RF')
KS=(11,16)
HORIZON=(16,32,64)
BR=tuple(itertools.product(ED,KS,'MA','+-'))
BN={b:i for i,b in enumerate(BR)}
WSHA='db1c0b9629d84b9362a5b673a47f7538b8131a56160a1f9848955569b1e3b6af'
RCNT=301041
FILES={k:(name,sha) for k,name,sha in [["ZL","ZL3b-n.txt","bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc"],["IT","IT2a-n.txt","7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5"],["RF","RF1b-er.txt","eb857a1f353b18983fbc25b954e1bbce227a26d99cefabfda9206ff9b57644d2"],["M","macer_complete.json","652b9ad8e415a1341b68cc40299c9f1eb881cb9894320a8801de7b726fcea2b6"],["A","alcorpus_0.4.0.zip","6600b39f7264ed136659e36bccef6ffa88faef49177baaa02a17f5bf74df70f1"]]}
LSHA={'M':'5e8520094184b1effbdfcb99eae53f70da26dc7f3a61c952980fd178de9ee86d',
      'A':'c07e55b0895a81ee6d3a66544b2573957b528bd6fa37718abdc15721a42e4bc8'}
P0={"IT":{"11":[2562,41,162,2412,106,175700,"7dc9ec9641536f5ecd91cf23515103a42ed4d96905b16f4c1a68291df43ca115",218038,70195,44],"16":[2123,63,199,1992,69,194089,"a355cb14724864a31b6274703fe4784f1bcc8a0f7d38ab3a42e703400fd00abe",250684,90339,67],"base":[278,33455,615,33383]},"RF":{"11":[2408,41,162,616,98,165512,"7b668a76d177bb2339b13a5a419ee539173702bc05153919bdb569c5be60589d",209033,66045,48],"16":[2012,64,201,279,59,184071,"21c7333052c877a57674030576f683cd8236992d65f3823d7a8813fb952f2e9a",242231,85607,67],"base":[280,33002,602,32425]},"ZL":{"11":[2024,45,168,3,85,136818,"edb601e86f0d4f61c965bc8c144314922648a0cf4f5351134c20432a349ea817",186892,55442,46],"16":[1701,73,216,0,55,151561,"a5e7cbcfd2c5e29df44183f95c42facd5b05db19ee728cf9f7fbbff46ceab121",215674,71953,66],"base":[280,31585,574,28491]}}
O0={"IT-11-A":[2459518660,37177251190007931647092508126975917431980032,35661286884294145960348518282785112639069508075520,2315520995,37177251190001352752903015568967395260235776,35661286884287833218917710077062056294880106250240],"IT-11-M":[20149928,37177251190007931647092508126975917431980032,54868116669279981064467323589520829747685803848,19004348,37177251190001352752903015568967395260235776,54868116669259028993246089228076278645328223610],"IT-16-A":[2037728855,259199838923040577401539518613788524069824509104881664,248555544718085994325028969833693423764600576017176555683840,1911990500,259199838923040542056105730674240976946379471185772544,248555544718085960419001857696213196294932434069807305850880],"IT-16-M":[12534088,259199838923040577401539518613788524069824509104881664,190988428458009733474044146337437486339789994803173374115,11766984,259199838923040542056105730674240976946379471185772544,190988428458009674167467376180058557627559206260726204058],"RF-11-A":[2311658235,472504431698059646317397108320038874261749760,453233897126638829564585109238275460820028662743040,591373600,351214587003138805724182285417197493813248,336904516565076792155906324152378816420317757440],"RF-11-M":[18675227,472504431698059646317397108320038874261749760,684769593903097867285303028320934925019858899181,5019693,351214587003138805724182285417197493813248,558595231022927693283746532626745149470766504],"RF-16-A":[1931163945,989858662829124182665954774339411463623553151878037504,949198952519371453800578179707083674594340982429965761904640,267803005,11418777741794787348671130597802945804440174592,10951721279612570438685474682742802632963884360663040],"RF-16-M":[11631125,989858662829124182665954774339411463623553151878037504,708975853578674611570884718006334480386806171033936397401,1741117,11418777741794787348671130597802945804440174592,12563041065253054886992076762343973015945874589279],"ZL-11-A":[1942965740,27709228077819843147686365965682269617563631616,26578005372581990984467723079426016499818731321425920,2880415,2255098348568576,2164753759600849715200],"ZL-11-M":[14998349,27709228077819843147686365965682269617563631616,36515834745122017533851338190537804567147402112352,29213,2255098348568576,15817837702615825046],"ZL-16-A":[1632604555,6344990683460302264122536384814198379571797702235090059264,6083637260499819228647342018402076940300350762275987579752939520,0,0,0],"ZL-16-M":[9274142,6344990683460302264122536384814198379571797702235090059264,3200864153767950575363821607812493860746132720359070502468297,0,0,0]}

def J(x):
    return (json.dumps(x,sort_keys=True,ensure_ascii=True,separators=(',',':'))+'\n').encode('ascii')

def S(b):
    return hashlib.sha256(b).hexdigest()

def seal(x):
    return S(J(x))

def label(b):
    return '/'.join(map(str,b))

def local_bytes(k):
    raw=(Path(sys.argv[1])/FILES[k][0]).read_bytes()
    assert S(raw)==FILES[k][1]
    return raw

def blocks(blob):
    out=[]
    curr=None
    seen=set()
    for line in blob.splitlines():
        if not line.startswith(b'<'):
            continue
        rec=re.fullmatch(rb'<(f[0-9]+[rv][0-9]*)[.]([^.,]+),.P0>(.*)',line)
        if rec is None:
            curr=None
            continue
        face,loc,text=rec.groups()
        assert (face,loc) not in seen
        seen.add((face,loc))
        if face!=curr:
            curr=face
            block=[]
            out.append(block)
        body=re.sub(rb'<[^>]*>',b'',text.replace(b'<->',b'.').replace(b'<~>',b'.'))
        for n,t in enumerate(re.findall(rb'[^.\s]+',body),1):
            block.append((face.decode('ascii')+'.'+loc.decode('ascii')+'.w'+str(n),
                          t if re.fullmatch(rb'[a-z]+',t) else None))
    return [b for b in out if b]

def macer(blob):
    chapters=[ch['text'] for ch in json.loads(blob.decode('utf-8'))['chapters']]
    chapters[-1]=chapters[-1].partition('About this digital edition')[0]
    return [re.findall('[a-z]+',''.join(c for c in unicodedata.normalize('NFD',t.lower())
                    if not unicodedata.combining(c)).replace('v','u').replace('j','i'))
             for t in chapters]

def tag(e):
    return e.tag.split('}')[-1]

def reading(e):
    here=tag(e)
    if here in ('note','sic'):
        return
    if here=='choice':
        for c in e:
            if tag(c)=='corr':
                yield from reading(c)
                break
        return
    if here=='lb':
        yield '\uffff' if e.get('break')=='no' else ' '
        return
    around=here in ('p','head')
    if around:
        yield ' '
    yield e.text or ''
    for c in e:
        yield from reading(c)
        yield c.tail or ''
    if around:
        yield ' '

def avic(blob):
    with zipfile.ZipFile(io.BytesIO(blob)) as z:
        member,=[n for n in z.namelist() if n.rsplit('/',1)[-1]=='Avic_Canon_la.xml']
        root=ET.fromstring(z.read(member))
    out=[]
    for e in root.iter():
        if tag(e)=='div' and e.get('type')=='liber':
            s=re.sub(r'\s*\uffff\s*','',''.join(reading(e)))
            out.append(re.findall(r'[^\W\d_]+',unicodedata.normalize('NFKC',s).casefold()))
    return out

def latin(k,blob):
    words=(macer if k=='M' else avic)(blob)
    sizes=list(map(len,words))
    if k=='M':
        assert len(sizes)==77 and sum(sizes)==13978
    else:
        assert sizes==[146680,137721,409231,202330,64458]
    assert seal(words)==LSHA[k]
    # Word equality only within a single book. Avoid repeated string comparisons.
    v={}
    return [tuple(v.setdefault(t,len(v)) for t in book) for book in words]

def windows(seq,k):
    # Two-pointer counter. Emit only the first right end for a maximal left end.
    lo=tot=0
    count=Counter()
    for hi,t in enumerate(seq):
        if t is not None:
            count[t]+=1
            tot+=count[t]==2
        while tot>=k:
            v=seq[lo]
            if v is not None:
                if count[v]==2:
                    assert tot==k and count[t]==2
                    yield lo,hi+1
                    tot-=1
                count[v]-=1
            lo+=1

def pair_stamp(chunk):
    first={}
    twice=set()
    pairs=[]
    for pos,t in enumerate(chunk):
        if t is not None and t not in twice:
            if t not in first:
                first[t]=pos
            else:
                pairs.append([first[t],pos])
                twice.add(t)
    return pairs

def signature(chunk):
    cnt=Counter(chunk)
    free=cnt.pop(None,0)
    reps=tuple(sorted(x for x in cnt.values() if x>1))
    return (len(chunk),reps),int(free==0),len(cnt)

@lru_cache(maxsize=1024)
def opportunities(n,reps,sizes):
    # Distinct singletons and individual wilds both contribute a linear factor.
    u=n-sum(reps)
    p=[math.comb(u,j) for j in range(u+1)]
    for d in reps:
        p.extend([0]*d)
        for j in range(len(p)-1,d-1,-1):
            p[j]+=p[j-d]
    allways=1<<(u+len(reps))
    assert len(p)==n+1 and sum(p)==allways and p==p[::-1]
    # Prefix moments avoid recomputing the entire polynomial for each chapter.
    z=tuple(itertools.accumulate(p))
    m=tuple(itertools.accumulate(j*x for j,x in enumerate(p)))
    base=weighted=0
    for L in sizes:
        d=L-n
        if d>=0:
            cap=min(n,d)
            base+=d+1
            weighted+=(d+1)*z[cap]-m[cap]
    return base,allways,weighted

def register(e,blob,sizes):
    bs=blocks(blob)
    base=[len(bs),sum(map(len,bs)),max(map(len,bs)),sum(t is not None for b in bs for _,t in b)]
    assert base==P0[e]['base']
    report={'base':base}
    data={}
    for k in KS:
        items=[]
        stamp=[]
        faces=set()
        hist=Counter()
        pure=distinct=rep_slots=peak=0
        for block in bs:
            ids,seq=zip(*block)
            for lo,end in windows(seq,k):
                chunk=seq[lo:end]
                ((n,reps),is_pure,types)=signature(chunk)
                pairs=pair_stamp(chunk)
                assert len(pairs)==len(reps)==k
                assert chunk.count(chunk[0])==chunk.count(chunk[-1])==2
                stamp.append([ids[lo],ids[end-1],n,pairs])
                faces.add(ids[lo].partition('.')[0])
                pure+=is_pure
                distinct+=types
                hist[(n,reps,is_pure)]+=1
                rep_slots+=sum(reps)
                peak=max(peak,sum(reps))
                items.append((ids[lo],ids[end-1],seq,lo,end))
        ns=[x[2] for x in stamp]
        check=[len(stamp),min(ns),max(ns),pure,len(faces),distinct,seal(stamp),sum(ns),rep_slots,peak]
        assert check==P0[e][str(k)]
        report[str(k)]=check
        for key in 'MA':
            c=[0]*6
            for (n,reps,pureflag),mult in hist.items():
                for j,x in enumerate(opportunities(n,reps,sizes[key])):
                    c[j]+=mult*x
                    c[j+3]+=mult*pureflag*x
            name=e+'-'+str(k)+'-'+key
            assert c==O0[name]
            report[name]=c
        data[e,k]=items
    return data,report

def spread_back(b,g):
    # Union of b shifted right by every amount 0..g.
    stride=1
    while g>=stride:
        b|=b>>stride
        g-=stride
        stride+=stride
    return b|(b>>g) if g else b

def spread_forward(b,g):
    stride=1
    while g>=stride:
        b|=b<<stride
        g-=stride
        stride+=stride
    return b|(b<<g) if g else b

class Segment:
    """Finite read-through of the same directed book, not a new chapter."""
    def __init__(self,words,cap):
        self.size=L=len(words)
        self.matches=([0]*L,[0]*L)
        self.by_delta=[]
        self.ranges={}
        cap=min(2*cap,L)
        for ix in (0,1):
            positions=defaultdict(list)
            for p in range(L-ix):
                positions[words[p:p+1+ix]].append(p)
            cm=self.matches[ix]
            a=[0]*(cap+1)
            for pp in positions.values():
                if len(pp)>1:
                    mask=sum(1<<p for p in pp)
                    for i,p in enumerate(pp):
                        cm[p]=mask
                        bit=1<<p
                        for q in pp[i+1:]:
                            if q-p>cap:
                                break
                            a[q-p]|=bit
            self.by_delta.append((a,[x<<i for i,x in enumerate(a)]))

    def matching(self,d):
        # Necessary individual matches, in both directions and for both widths.
        if d not in self.ranges:
            fwd=[]
            rev=[]
            for ix in (0,1):
                a,b=self.by_delta[ix]
                x=y=0
                for j in range(d+ix,min(2*d+ix,len(a))):
                    x|=a[j]
                    y|=b[j]
                fwd.append(x)
                rev.append(y)
            self.ranges[d]=(fwd,rev)
        return self.ranges[d]

class Window:
    def __init__(self,x):
        self.x=x
        self.n=len(x)
        self.c=Counter(x)
        self.rep={t for t,n in self.c.items() if t is not None and n>1}
        self.pure=int(None not in self.c)
        pos=[i for i,t in enumerate(x) if t in self.rep]
        self.m=m=len(pos)
        typ=[x[i] for i in pos]
        self.g=[i-j-1 for i,j in zip(pos,[-1]+pos)]
        self.tail=len(x)-1-pos[-1] if pos else len(x)
        self.lead=[[b'1'*(g-i)+b'2'*i for i in range(g+1)] for g in self.g]
        I=defaultdict(list)
        for j,t in enumerate(typ):
            I[t].append(j)
        self.prior=[0]*m
        self.future=[0]*m
        self.cols=[0]*m
        self.open=[()]*m
        for col,places in enumerate(I.values()):
            self.open[places[0]]=tuple(places[1:])
            for j in places:
                self.cols[j]=col
            for u,v in zip(places,places[1:]):
                self.prior[v]=self.future[u]=pos[v]-pos[u]
        self.outside_index={t:j for j,t in enumerate(self.c) if t is not None}

def prepare(window,seg):
    m=window.m
    masks=[None]*m
    # Project backwards along the occurrence chain. The last singletons
    # can always be consumed with all ones if the lower bound fits.
    for j in range(m-1,-1,-1):
        if j==m-1:
            a=(1<<max(0,seg.size-window.tail))-1
        else:
            gap=window.g[j+1]
            a=spread_back((a|b)>>(gap+1),gap)
        b=a>>1
        if window.prior[j]:
            x,y=seg.matching(window.prior[j])[1]
            a&=x
            b&=y
        if window.future[j]:
            x,y=seg.matching(window.future[j])[0]
            a&=x
            b&=y
        masks[j]=(a,b)
    return masks

def smallest(win,seg,masks,start):
    if start<0 or start+win.n>seg.size:
        return None
    if win.m==0:
        return b'1'*win.n
    # Gap totals increase in exactly the lexicographic order of their
    # unique least realizations (twos last). Repeated widths use 1 before 2.
    m=win.m
    gap=win.g
    cols=win.cols
    future=win.future
    later=win.open
    match=seg.matches
    digits=(2*seg.size+1).bit_length()
    dead=set()
    def visit(j,prev,allowed,live):
        # live stores one exact word/pair code per currently open type.
        key=(j,prev,live)
        if key in dead:
            return None
        dead.add(key)
        g=gap[j]
        low=prev+g
        a,b=allowed[j]
        bits=((a|b)>>low)&((2<<g)-1)
        while bits:
            one=bits&-bits
            bits-=one
            extra=one.bit_length()-1
            p=low+extra
            flag=1<<p
            for ix,domain in enumerate((a,b)):
                if not (domain&flag):
                    continue
                if j==m-1:
                    rest=b'1'*win.tail
                else:
                    nxt=allowed
                    live2=live
                    if later[j]:
                        same=match[ix][p]
                        if any(not (allowed[t][ix]&same) for t in later[j]):
                            continue
                        live2|=((same.bit_length()*2+ix)<<(digits*cols[j]))
                        # All later copies must use that exact tuple. A backward
                        # re-projection may prune, but cannot invent a completion.
                        nxt=allowed.copy()
                        highest=later[j][-1]
                        for t in range(highest,j,-1):
                            u,v=allowed[t]
                            if cols[t]==cols[j]:
                                u,v=(0,v&same) if ix else (u&same,0)
                            if t!=highest:
                                g2=gap[t+1]
                                r=spread_back(r>>(g2+1),g2)
                                u&=r
                                v&=r>>1
                            r=u|v
                            if not r:
                                break
                            nxt[t]=(u,v)
                        if not r:
                            continue
                    elif not future[j]:
                        # Distinct tuples of a given width have disjoint sets of
                        # starts and thus distinct maximum positions.
                        live2^=((match[ix][p].bit_length()*2+ix)<<(digits*cols[j]))
                    rest=visit(j+1,p+1+ix,nxt,live2)
                if rest is not None:
                    return win.lead[j][extra]+(b'2' if ix else b'1')+rest
        return None
    return visit(0,start,masks,0)

def dictionary(win,book,p,path):
    D={}
    assert len(path)==win.n
    begin=p
    for t,c in zip(win.x,path):
        q=p+c-48
        assert c in (49,50) and q<=len(book)
        if t is not None:
            phrase=book[p:q]
            assert D.setdefault(t,phrase)==phrase
        p=q
    return p-begin,D

def wrow(branch,rank,item,bookid,start,win,path,book):
    consumed,D=dictionary(win,book,start-1,path)
    row=[*branch,rank,*item[:2],bookid,start,win.n,win.pure,consumed,
         sum(len(v)==2 for v in D.values()),len(set(D.values())),
         len({D[t] for t in win.rep}),S(path)]
    return row,D

CH=[[math.comb(i,j) for j in range(i+1)] for i in range(65)]
CS=[list(itertools.accumulate(row)) for row in CH]

def sparse(events,U,budget):
    """A vertex is a hit after u free slots, k of them twos.
    The longest feasible chain gives the maximum hits. Its ordered hit list
    identifies a disjoint class of optimal paths: a path attaining such a
    chain cannot have an omitted extra hit. Between two vertices all choices
    are counted by the binomial coefficient; the least path uses late twos.
    Independently propagate exact-score reachability to get minimum hits.
    """
    nodes=[(0,0,0,1,0)]   # u,k,best,count,lexical free-slot bits
    support=[1]
    last=0
    cap=(2<<budget)-1
    for u,mask,_,_,_ in events:
        good=mask&cap
        if not good:
            continue
        reach=[0]*(len(support)+1)
        gap=u-last
        for s,prev in enumerate(support):
            v=(spread_forward(prev,gap) if gap else prev)&cap
            reach[s]|=v&~good
            reach[s+1]|=v&good
        support=reach
        last=u
        add=[]
        while good:
            low=good&-good
            good-=low
            k=low.bit_length()-1
            best=-1
            for u0,k0,s,a,code in nodes:
                dx=k-k0
                dn=u-u0
                if s<best or dx<0 or dx>dn:
                    continue
                val=(code<<dn)+(1<<dx)-1
                if s>best:
                    best=s
                    ways=a*CH[dn][dx]
                    lex=val
                else:
                    ways+=a*CH[dn][dx]
                    if val<lex:
                        lex=val
            add.append((u,k,best+1,ways,lex))
        nodes.extend(add)
    worst=next(i for i,z in enumerate(support) if z)
    best=-1
    for u,k,s,a,code in nodes:
        if s>=best:
            left=U-u
            mul=CS[left][min(left,budget-k)]
            val=code<<left
            if s>best:
                best=s
                ways=a*mul
                lex=val
            else:
                ways+=a*mul
                if val<lex:
                    lex=val
    return best,worst,ways,lex

def dense(events,U,budget):
    # Independent exact path DP when the hit graph would be large.
    states=[(0,0,1,0)]
    k=0
    for u,mask,_,_,_ in [*events,(U,0,0,False,False)]:
        while k<u:
            new=[]
            for j,(best,worst,n,code) in enumerate(states):
                if j==0:
                    new.append((best,worst,n,code<<1))
                else:
                    b,w,t,z=states[j-1]
                    if b>best:
                        new.append((b,min(w,worst),t,(z<<1)|1))
                    elif best>b:
                        new.append((best,min(w,worst),n,code<<1))
                    else:
                        new.append((b,min(w,worst),t+n,min(code<<1,(z<<1)|1)))
            if k<budget:
                new.append((best,worst,n,(code<<1)|1))
            states=new
            k+=1
        while mask:
            bit=mask&-mask
            mask-=bit
            j=bit.bit_length()-1
            if j<len(states):
                b,w,n,c=states[j]
                states[j]=(b+1,w+1,n,c)
    high=max(a for a,_,_,_ in states)
    low=min(b for _,b,_,_ in states)
    count=sum(n for a,_,n,_ in states if a==high)
    code=min(c for a,_,_,c in states if a==high)
    return high,low,count,code

def assess(template,unknown,events,room,known,again,required,h):
    size=len(template)
    head=[size,room,known,again]
    if size<h or required>room:
        return head+[-1,-1,0,0,-1,-1,-1,-1,'-'],None
    U=len(unknown)
    budget=min(U,room-required)
    allowed=CS[U][budget]
    if events:
        f=dense if sum(m.bit_count() for _,m,_,_,_ in events)>56 else sparse
        best,worst,count,code=f(events,U,budget)
    else:
        best=worst=code=0
        count=allowed
    assert 0<=worst<=best<=known and 1<=count<=allowed
    repeated=paired=types=hits=0
    for u,mask,t,isrep,ispair in events:
        if (1<<((code>>(U-u)).bit_count()))&mask:
            hits+=1
            repeated+=isrep
            paired+=ispair
            types|=1<<t
    assert hits==best
    out=template.copy()
    used=required+code.bit_count()
    assert used<=room
    while code:
        bit=code&-code
        code-=bit
        out[unknown[-bit.bit_length()]]=50
    return head+[known-best,known-worst,allowed,count,used,repeated,paired,
                 types.bit_count(),S(out)],types

def side(seq,book,edge,left,D,rep,ids,hs=HORIZON):
    # Only potential full-tuple matches enter the event graph; all other
    # known positions still consume their prescribed lengths, even if wrong.
    room=edge if left else len(book)-edge
    out=[]
    template=bytearray()
    unknown=[]
    events=[]
    known=again=required=0
    for h in hs:
        while len(template)<min(len(seq),h):
            pos=len(template)
            t=seq[pos]
            phrase=D.get(t)
            if phrase is None:
                unknown.append(pos)
                required+=1
                template.append(49)
                continue
            w=len(phrase)
            known+=1
            again+=t in rep
            template.append(48+w)
            u=len(unknown)
            n=min(u,room-required-w)
            if n>=0:
                base=edge-required-w if left else edge+required
                pos,stop=(base-n,base+1) if left else (base,base+n+1)
                good=0
                while pos<stop:
                    try:
                        found=book.index(phrase[0],pos,stop)
                    except ValueError:
                        break
                    if w==1 or book[found+1]==phrase[1]:
                        good|=1<<(base-found if left else found-base)
                    pos=found+1
                if good:
                    events.append((u,good,ids[t],t in rep,w==2))
            required+=w
        out.append((assess(template,unknown,events,room,known,again,required,h),
                    max(0,required-room) if len(template)==h else 0))
    return out

def hrow(w,win,item,book,D,hs=HORIZON):
    seq,lo,end=item[2:]
    left=side(seq[max(0,lo-hs[-1]):lo][::-1],book,w[8]-1,True,D,
              win.rep,win.outside_index,hs)
    right=side(seq[end:end+hs[-1]],book,w[8]-1+w[11],False,D,
               win.rep,win.outside_index,hs)
    pairs=[]
    short=[]
    for ((a,u),m),((b,v),n) in zip(left,right):
        size=-1 if u is None or v is None else (u|v).bit_count()
        pairs.append([a,b,size])
        short.append((m,n))
    return [w,sum(len(D[t])==2 for t in win.rep),*pairs],short

def brute_w(x,book,p):
    answer=[]
    for widths in itertools.product((1,2),repeat=len(x)):
        if p+sum(widths)>len(book):
            continue
        ptr=p
        emitted={}
        for t,w in zip(x,widths):
            q=tuple(book[j] for j in range(ptr,ptr+w))
            ptr+=w
            if t is not None:
                if t in emitted and emitted[t]!=q:
                    break
                emitted[t]=q
        else:
            answer.append(bytes(48+c for c in widths))
    return answer

def brute_h(seq,book,edge,left,D,rep,ids,h):
    x=seq[:h]
    room=edge if left else len(book)-edge
    k=sum(t in D for t in x)
    r=sum(t in rep for t in x)
    basic=[len(x),room,k,r]
    options=[(len(D[t]),) if t in D else (1,2) for t in x]
    records=[]
    need=max(0,sum(map(min,options))-room) if len(x)==h else 0
    if len(x)==h:
        for plan in itertools.product(*options):
            if sum(plan)>room:
                continue
            cursor=edge
            match=[]
            for t,w in zip(x,plan):
                if left:
                    cursor-=w
                    val=tuple(book[cursor+i] for i in range(w))
                else:
                    val=tuple(book[cursor+i] for i in range(w))
                    cursor+=w
                if D.get(t)==val:
                    match.append(t)
            records.append((k-len(match),plan,match))
    if not records:
        return (basic+[-1,-1,0,0,-1,-1,-1,-1,'-'],None),need
    err,plan,hit=min(records)
    maxerr=max(z[0] for z in records)
    count=sum(z[0]==err for z in records)
    hsh=hashlib.sha256(''.join(map(str,plan)).encode('ascii')).hexdigest()
    return (basic+[err,maxerr,len(records),count,sum(plan),sum(x in rep for x in hit),
                   sum(len(D[x])==2 for x in hit),len(set(hit)),hsh],
            sum(2**ids[x] for x in set(hit))),need

def synthetic():
    rng=random.Random(2026121627)
    trace=hashlib.sha256()
    samples=Counter()
    B=blocks(b'<f1r.2,@P0> aa<->bb<~>cc.d<tag>d.e,f? . [x] \n'
             b'#comment\n<f1r.3,+P0>z.\n<f1r.4,+P1>ignored\n'
             b'<f1r.5,+P0>a.b\n<f1v.1,+P0>x\n<f2v.1,+P0>\n')
    assert B==[[('f1r.2.w1',b'aa'),('f1r.2.w2',b'bb'),('f1r.2.w3',b'cc'),
                ('f1r.2.w4',b'dd'),('f1r.2.w5',None),('f1r.2.w6',None),('f1r.3.w1',b'z')],
               [('f1r.5.w1',b'a'),('f1r.5.w2',b'b')],[('f1v.1.w1',b'x')]]
    try:
        blocks(b'<f1r.1,@P0>a\n<f1r.1,+P0>b\n')
    except AssertionError:
        pass
    else:
        raise AssertionError
    assert macer(J({'chapters':[{'name':'no','text':'VéJ 33.'},
                                  {'text':'JúV About this digital edition remove'}]}))==[['uei'],['iuu']]
    buff=io.BytesIO()
    with zipfile.ZipFile(buff,'w') as tmp:
        tmp.writestr('toy/Avic_Canon_la.xml',
                     '<t xmlns="sy"><div type="liber"><head>A</head><p>V<note>rm</note>J '
                     '<choice><sic>bad</sic><corr>Good</corr><corr>later</corr></choice> '
                     'co <lb break="no"/> op<lb/>Solo<sic>rm</sic>!</p></div>'
                     '<div type="liber">XX</div></t>')
    assert avic(buff.getvalue())==[['a','vj','good','coop','solo'],['xx']]
    def qualifies(y,k):
        return sum(x is not None and n>=2 for x,n in Counter(y).items())>=k
    for i in range(650):
        x=tuple(rng.choice((None,0,1,2,3)) for _ in range(rng.randint(1,13)))
        for k in (1,2,3):
            direct=[(l,r) for r in range(1,len(x)+1) for l in range(r)
                    if qualifies(x[l:r],k) and not qualifies(x[l+1:r],k)
                    and not qualifies(x[l:r-1],k)]
            assert list(windows(x,k))==direct
            for l,r in direct:
                exp=[]
                for t in set(x[l:r])-{None}:
                    zz=[i for i,v in enumerate(x[l:r]) if t==v]
                    if len(zz)>=2:
                        exp.append(zz[:2])
                assert pair_stamp(x[l:r])==sorted(exp,key=lambda z:z[1])
            samples['window_checks']+=1
            trace.update(J(direct))
        (n,reps),_,_=signature(x)
        sizes=(0,1,n-1,n,n+1,2*n,3*n)
        ways=[x.count(t) for t in set(x)-{None}]+[1]*x.count(None)
        lengths=[sum(a*b for a,b in zip(ws,ways)) for ws in itertools.product((1,2),repeat=len(ways))]
        truth=(sum(max(0,L-n+1) for L in sizes),len(lengths),
               sum(max(0,L-z+1) for L in sizes for z in lengths))
        assert opportunities(n,reps,sizes)==truth
        samples['opportunity_checks']+=1
    def runw(x,book,start,expected=False):
        win=Window(x)
        seg=Segment(book,len(x))
        masks=prepare(win,seg)
        solution=smallest(win,seg,masks,start)
        truth=brute_w(x,book,start)
        if expected is not False:
            assert solution==expected
        assert solution==(truth[0] if truth else None)
        if truth:
            used,D=dictionary(win,book,start,solution)
            assert used==sum(c-48 for c in solution)
            assert len(D)==len(set(x)-{None})
            samples['w_yes']+=1
            samples['w_multiple']+=int(len(truth)>1)
        else:
            samples['w_no']+=1
        trace.update(J([len(truth),S(solution) if solution is not None else '-']))
    runw('aa',(1,2,1,2),0,b'22')
    runw('aa',(1,2,1,3),0,None)
    runw('aaa',(1,2,1,2,1,2),0,b'222')
    runw(('a',None,None,'a'),(1,2,2,2,1),0,b'1121')
    runw('aabb',(1,1,1,1),0,b'1111')
    runw('abab',(1,2,1,2,1),1,b'1111')
    runw('abab',(1,2,1,2,1),2,None)
    runw('aaba',(2,2,2,2,2,2,2,2),0,b'1111')
    for i in range(1600):
        x=tuple(rng.choice((None,0,1,2,3)) for j in range(rng.randint(1,9)))
        if i%2==0:
            d={}
            book=[]
            for t in x:
                v=tuple(rng.randrange(5) for _ in range(rng.randint(1,2)))
                book.extend(v if t is None else d.setdefault(t,v))
            shift=rng.randrange(4)
            book=(6,)*shift+tuple(book)+(7,)*rng.randrange(3)
        else:
            shift=rng.randrange(4)
            book=tuple(rng.randrange(3) for _ in range(rng.randint(1,21)))
        runw(x,book,shift)
        runw(x,book[::-1],shift)
    hs=(0,1,2,3,6,8)
    D={'a':(1,2),'b':(3,),'c':(2,),'d':(3,)}
    rep={'a','d'}
    ids={t:i for i,t in enumerate(D)}
    def runh(x,book,edge,left):
        actual=side(x,book,edge,left,D,rep,ids,hs)
        for h,r in zip(hs,actual):
            truth=brute_h(x,book,edge,left,D,rep,ids,h)
            assert r==truth
            vals=r[0][0]
            samples['h_sides']+=1
            samples['h_impossible']+=int(vals[4]<0)
            samples['h_nontrivial_extremes']+=int(vals[5]>vals[4])
            samples['h_multiple_best']+=int(vals[7]>1)
            trace.update(J(vals))
        return actual
    assert runh('a',(1,2),2,True)[1][0][0][4]==0
    assert runh('a',(2,1),2,True)[1][0][0][4]==1
    assert runh('ab',(2,1,3),0,False)[2][0][0][4]==1
    assert runh('xyb',(2,2,2,3),0,False)[3][0][0][7]==2
    assert runh('xxb',(2,2,2,3),0,False)[3][0][0][-1]==S(b'121')
    runh((None,'x',None,'x','a','d'),(2,)*10,1,True)
    for _ in range(1500):
        x=tuple(rng.choice((None,'x','x','a','b','c','d')) for _ in range(rng.randrange(11)))
        book=tuple(rng.randint(1,3) for j in range(rng.randrange(20)))
        e=rng.randint(0,len(book))
        runh(x,book,e,True)
        runh(x,book,e,False)
        runh(x,book[::-1],len(book)-e,rng.choice((True,False)))
    win=Window(tuple('aba'))
    item=('1','2',tuple('baabaabaa'),3,6)
    book=(1,2,3,1,2,1,2,3,1,2,1,2,3,1,2)
    w,d=wrow(BR[0],1,item,1,6,win,b'212',book)
    # Test the union with an explicit repeated type on both sides.
    item=('1','2',tuple('abaabaaba'),3,6)
    hr,_=hrow(w,win,item,book,d,(1,3))
    assert hr[1]==1 and hr[2][2]==1 and hr[3][2]==2 and hr[3][0][9:12]==[2,2,2]
    for U in (0,1,5,16,32,64):
        for _ in range(90):
            events=[]
            for u in sorted(rng.randint(0,U) for i in range(rng.randint(0,15))):
                mask=rng.randrange(1,2<<(u))
                events.append((u,mask,0,False,False))
            budget=rng.randint(0,U)
            truth=dense(events,U,budget)
            assert sparse(events,U,budget)==truth
            trace.update(J(truth))
            samples['path_method_checks']+=1
    dense_sample=side('x'*32+'b'*32,(3,)*128,0,False,D,rep,ids)[-1][0][0]
    assert dense_sample[4:9]==[0,0,2**32,2**32,64]
    long=side('x'*64,(1,)*128,0,False,D,rep,ids)[-1][0][0]
    assert long[4:9]==[0,0,2**64,2**64,64]
    assert long[-1]==S(b'1'*64)
    assert len(BR)==len(BN)==24
    testgroups=[[] if i%2==0 else [J([i,j]) for j in range(i)] for i in range(24)]
    each=[hashlib.sha256() for _ in BR]
    stream=hashlib.sha256()
    for i,g in enumerate(testgroups):
        for row in g:
            stream.update(row)
            each[i].update(row)
    assert S(b''.join(sum(testgroups,[])))==stream.hexdigest()
    assert all(S(b''.join(g))==obj.hexdigest() for g,obj in zip(testgroups,each))
    trace.update(stream.digest())
    return {'fixed_cases':'passed','samples':dict(samples),'trace':trace.hexdigest()}

def starts(data,corpora,registry,size=RCNT):
    cases=[[] for b in BR]
    prev=(-1,)
    for line in io.BytesIO(data):
        # IDs contain no comma by grammar. Only fields 1..5, 8, 9 supply
        # the question; don't decode or use any other witness field.
        x=line.split(b',',9)
        b=(x[0][2:-1].decode('ascii'),int(x[1]),x[2][1:-1].decode('ascii'),x[3][1:-1].decode('ascii'))
        i=BN[b]
        rank,key,pos=int(x[4]),int(x[7]),int(x[8])
        current=(i,rank,key,pos)
        assert prev<current
        prev=current
        assert 1<=rank<=len(registry[b[:2]])
        assert 1<=key<=len(corpora[b[2]])
        assert 1<=pos<=len(corpora[b[2]][key-1])
        cases[i].append((rank,key,pos))
    assert sum(map(len,cases))==size
    return cases

def orient(corpora,b):
    books=corpora[b[2]]
    return books if b[3]=='+' else [book[::-1] for book in books]

def for_item(item):
    _,_,s,l,r=item
    return Window(s[l:r])

def reconstruct(cases,books,items):
    # Batching is computational only. Store in the exact original indices;
    # checksums and comparisons below are streamed in canonical order.
    path=[None]*len(cases)
    jobs=defaultdict(list)
    for i,(r,k,p) in enumerate(cases):
        jobs[k,(p-1)//1024].append((i,r,p-1))
    for (k,_),group in jobs.items():
        nmax=max(items[r-1][4]-items[r-1][3] for i,r,p in group)
        low=min(p for i,r,p in group)
        stop=max(p for i,r,p in group)+2*nmax
        seg=Segment(books[k-1][low:stop],nmax)
        last=-1
        for i,r,p in group:
            if r!=last:
                win=for_item(items[r-1])
                masks=prepare(win,seg)
                last=r
            result=smallest(win,seg,masks,p-low)
            assert result is not None
            path[i]=result
    return path

def replay_w(raw,cases,corpora,registry):
    stream=io.BytesIO(raw)
    total=hashlib.sha256()
    rep={}
    paths=[]
    for i,b in enumerate(BR):
        books=orient(corpora,b)
        items=registry[b[:2]]
        path=reconstruct(cases[i],books,items)
        paths.append(path)
        regen=hashlib.sha256()
        original=hashlib.sha256()
        allr=set()
        purer=set()
        pure=paired=0
        last=-1
        for (rank,k,pos),digits in zip(cases[i],path,strict=True):
            if rank!=last:
                item=items[rank-1]
                win=for_item(item)
                last=rank
            w,D=wrow(b,rank,item,k,pos,win,digits,books[k-1])
            assert len(w)==16
            body=J(w)
            witness=stream.readline()
            assert body==witness
            original.update(witness)
            regen.update(body)
            total.update(body)
            allr.add(rank)
            if win.pure:
                purer.add(rank)
                pure+=1
            paired+=any(len(D[t])==2 for t in win.rep)
        assert original.digest()==regen.digest()
        rep[label(b)]={'sha':regen.hexdigest(),'starts':len(path),'windows':len(allr),
                       'pure':pure,'pure_windows':len(purer),'with_paired_repeated_type':paired}
    assert not stream.read(1) and total.hexdigest()==WSHA
    return {'branches':rep,'joined':total.hexdigest(),'rows':RCNT},paths

def tally():
    return {str(h):{'min':[0]*4,'max':[0]*4,'min_pass_details':[0]*5,
                    'MS_missing':[0]*4,'Latin_missing':[0]*4} for h in HORIZON}

def accumulate(stats,entry,short):
    pass32=False
    for h,(a,b,un),miss in zip(HORIZON,entry[2:],short,strict=True):
        s=stats[str(h)]
        for k,d in enumerate((a,b)):
            if d[0]<h:
                s['MS_missing'][k]+=1
                s['MS_missing'][2+k]+=h-d[0]
            elif miss[k]:
                s['Latin_missing'][k]+=1
                s['Latin_missing'][2+k]+=miss[k]
        if un<0:
            continue
        for ix,key in ((4,'min'),(5,'max')):
            n=s[key]
            n[0]+=1
            L=a[2]-a[ix]
            R=b[2]-b[ix]
            if L<1 or R<1:
                continue
            n[1]+=1
            if L+R<6:
                continue
            n[2]+=1
            if a[ix]+b[ix]>2:
                continue
            n[3]+=1
            if ix==4:
                x=s['min_pass_details']
                x[0]+=un>=3
                x[1]+=a[9]+b[9]>0
                x[2]+=a[10]+b[10]>0
                x[3]+=entry[0][10]
                x[4]+=entry[1]>0
                if h==32:
                    pass32=True
    return pass32

def replay_h(cases,paths,corpora,registry,repW):
    grand=hashlib.sha256()
    total=tally()
    report={}
    proof=[]
    whash=hashlib.sha256()
    for i,b in enumerate(BR):
        books=orient(corpora,b)
        items=registry[b[:2]]
        recheck=hashlib.sha256()
        bhash=hashlib.sha256()
        stats=tally()
        last=-1
        for (rank,k,pos),path in zip(cases[i],paths[i],strict=True):
            if rank!=last:
                item=items[rank-1]
                win=for_item(item)
                last=rank
            book=books[k-1]
            w,D=wrow(b,rank,item,k,pos,win,path,book)
            check=J(w)
            recheck.update(check)
            whash.update(check)
            record,short=hrow(w,win,item,book,D)
            row=J(record)
            bhash.update(row)
            grand.update(row)
            if accumulate(stats,record,short):
                proof.append([i+1,rank,k,pos,S(row)])
        assert recheck.hexdigest()==repW['branches'][label(b)]['sha']
        report[label(b)]={'sha':bhash.hexdigest(),'counts':stats}
        for h,fields in stats.items():
            for name,counters in fields.items():
                for j,val in enumerate(counters):
                    total[h][name][j]+=val
    assert whash.hexdigest()==repW['joined']==WSHA
    assert len(proof)==total['32']['min'][3]
    return {'branches':report,'joined':grand.hexdigest(),'total':total,
            'w_replay':whash.hexdigest(),'position_seal':seal(proof)},proof

def get_inputs(ram):
    g=Path(sys.argv[2]).read_bytes()
    raw=gzip.decompress(g) if g.startswith(b'\x1f\x8b') else g
    assert len(raw)==43119146 and raw.count(b'\n')==RCNT and S(raw)==WSHA
    ram['stream']=raw
    corpora=ram['corpora']={}
    sources=ram['sources']={}
    registry=ram['registry']={}
    pp={}
    for k in ('A','M',*ED):
        ram['stage']='read-'+k
        sources[k]=local_bytes(k)
        ram['stage']='parse-'+k
        if k in LSHA:
            corpora[k]=latin(k,sources[k])
        else:
            sizes={t:tuple(map(len,v)) for t,v in corpora.items()}
            records,checks=register(k,sources[k],sizes)
            pp[k]=checks
            registry.update(records)
    ram['stage']='key-only'
    ram['cases']=starts(raw,corpora,registry)
    receipts={'raw':{k:S(v) for k,v in sources.items()},'books':LSHA,'positions':pp,
              'stream':S(raw),'keys':seal(ram['cases'])}
    ram['receipts']=receipts
    return receipts

def main():
    assert synthetic()['fixed_cases']=='passed'
    ram={}
    rc=get_inputs(ram)
    assert rc['keys']=='c1b563cef1144e060b91244616026569ed8fa3a022661485560eedb072f44813'
    W,paths=replay_w(ram['stream'],ram['cases'],ram['corpora'],ram['registry'])
    assert W['joined']==WSHA and len(W['branches'])==24 and seal(W)=='fdfc438e158b7aca75496380216f2565abc32ca9d78a82ee9ab49b54ece0df5c'
    H,proof=replay_h(ram['cases'],paths,ram['corpora'],ram['registry'],W)
    assert seal(H)=='b0f2a842e78b194ec141808251db342c1c70a70e88e1491f451c2da244cbdfca' and H['joined']=='125031f58a614b2b096026479060a77f293bc2bec399e2827d46380bfdb25aa2'
    sys.stdout.buffer.write(J(H))
if __name__=='__main__':
    main()
