#!/usr/bin/env python3
"""Literal formula audit. Never infers any Voynich plaintext or key.
Usage: python -B study.py EVALOC [PHOTOS_AND_PAL] > results.json
EVALOC has IT2a-n.txt and ZL3b-n.txt. Additional inputs optional (see README).
"""
from pathlib import Path
import json, sys, re, hashlib, itertools, functools, collections, html
import numpy as np
H=Path(__file__).resolve().parent
SOURCES=json.loads((H/'INPUTS.json').read_text())
def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()
def check(p):
    assert sha(p)==SOURCES[p.name]['sha256'],f"changed input {p.name}"

NAMES={'pi':'f70v2','le':'f72v3','sa':'f73v','ca':'f72r3','ge':'f72r2','li':'f72v1','sc':'f73r'}
NUMS=(('le',(8,5,4)), ('sa',(9,8,2)), ('pi',(22,3,7)))
# All offsets zero-based. The two sides may have different actual lengths.
TESTS={'fire':('le','sa',17,(10,),16,(),(10,6)),
       'water':('ca','pi',17,(),17,(),(17,)),
       'air':('ge','li',16,(),17,(3,),(3,13)),
       'air_skip_ac_both':('ge','li',16,(12,),17,(3,13),(3,9,3))}
# Additional sensitivity: ac not written on the Gemini side at all.
TESTS['air_no_ac_ge']=('ge','li',15,(),17,(3,13),(3,9,3))
FISH='ST...DM..D..D...D....ST.DM.'
assert len(FISH)==27
assert {x:[i for i,y in enumerate(FISH) if y==x] for x in 'STDM'}=={
    'S':[0,21],'T':[1,22],'D':[5,9,12,16,24],'M':[6,25]}
# A/B: offsets jointly rederived from the two editions; introduction discarded.
for seq in ('sunt stelle # id # de magnitudine * # de * # de * et # de * item extra formam sunt stelle # de magnitudine *',):
    assert ''.join(dict(sunt='S',stelle='T',de='D',magnitudine='M').get(t,'.') for t in seq.split())==FISH

def controls(where):
    # Capture only the varying constellation counts, not a copy of the editions.
    forms={'t':[], 'g':[]}
    nums={'novem':9,'octo':8,'due':2}
    def to_n(s): return int(s) if s.isdigit() else nums[s]
    pref={'t':('Leonis stelle sunt 27','Sagittarii stelle sunt 31','Piscium stelle sunt 34'),
          'g':('Illarum ergo 27 stellarum in magnitudine prima','Harum 31 stellarum in magnitudine secunda','Harum ergo trigintaquattuor stellarum in magnitudine tertia')}
    for tag in forms:
        for (sign,gold),term in zip(NUMS,pref[tag]):
            f=where/(tag+('7' if sign=='le' else '8')+'.html')
            s=html.unescape(re.sub('<[^>]*>','',f.read_text())).replace('\xa0',' ')
            lines=[' '.join(r.split()) for r in s.splitlines() if term in r]
            assert len(lines)==1,(tag,sign,lines)
            reg=(r'quarte (\w+), quinte (\w+), sexte (\w+)' if tag=='t' else
                 r'in quarta (\w+), in quinta (\w+), in sexta (\w+)')
            match=re.search(reg,lines[0]); assert match
            ns=tuple(map(to_n,match.groups())); assert ns==gold
            forms[tag].append((sign,ns))
    return forms

def whole(w):
    return w if w.isalpha() and w.islower() else '?'
def choices(s,mode):
    m=re.search(r'\[([^]]+)\]',s)
    if m:
        for sel in m.group(1).split(':'):
            yield from choices(s[:m.start()]+sel+s[m.end():],mode)
        return
    joins={'join':[''],'split':['.'],'both':['','.']}[mode]
    parts=s.split(',')
    for splits in itertools.product(joins,repeat=len(parts)-1):
        line=parts[0]+''.join(a+b for a,b in zip(splits,parts[1:]))
        yield tuple(t for t in line.split('.') if t)

def load(tpath,mode):
    ring={key:[] for key in NAMES}
    stream={key:set() for key in NAMES}
    for l in tpath.read_text(encoding='latin-1').splitlines():
        m=re.match(r'<(f\w+)\.([0-9]+),@Cc>\s*(.*)',l)
        if not m or m[1] not in NAMES.values(): continue
        key=next(k for k in NAMES if NAMES[k]==m[1])
        s=re.sub(r'<![^>]*>','',m[3]).replace('<->',',').strip()
        s=re.sub(r'@\d+;','?',s).replace('{','').replace('}','')
        assert not re.sub(r"[a-z,.?\[\]:']",'',s),s
        q=set()
        for option in choices(s,mode):
            q.add(tuple(map(whole,option)))
            stream[key].add(re.sub('[^a-z]','?',''.join(option)))
        ring[key].append(tuple(sorted(q)))
    assert {k:len(v) for k,v in ring.items()}=={k:4 if k=='ca' else 3 for k in NAMES}
    return {k:tuple(v) for k,v in ring.items()},stream

def rot(v,n):
    if n<=len(v):
        vv=v+v
        yield from (vv[i:i+n] for i in range(len(v)))
@functools.lru_cache(maxsize=350)
def windows(panel,n,drop=()):
    if drop:
        return sorted(set(tuple(t for i,t in enumerate(w) if i not in drop)
                          for w in windows(panel,n)))
    return sorted(set(w for ring in panel for v in ring for w in rot(v,n)))

def best(a,b):
    # Two scores: matches confirmed at the selected parsed spellings (not '?');
    # and all uncertain words allowed to match any single word.
    if not a or not b: return [0,len((a or b)[0])]
    d={'?':0}
    def ar(lst):
        return np.asarray([[d.setdefault(k,len(d)) for k in row] for row in lst],dtype=np.int32)
    u=ar(a);v=ar(b)[None,:,:];wk=v==0
    g=h=0
    for i in range(0,len(a),96):
        x=u[i:i+96,None,:]; mask=wk|(x==0); same=x==v
        g=max(g,int((same&~mask).sum(axis=2).max()))
        h=max(h,int((same|mask).sum(axis=2).max()))
    return [g,h]

def bag(panel):
    # Total of per-ring maximal multiplicities may exceed realizable multiplicity.
    out=collections.Counter()
    for ring in panel:
        cnt=collections.Counter()
        for v in ring:
            cnt|=collections.Counter(v)
        out+=cnt
    return out
def commonchars(x,y):
    # Fixed unsegmented diagnostic excludes all unknowns.
    def possible(st,n): return {s for v in st for s in rot(v,n) if '?' not in s}
    n=1;old=[]
    while True:
        cur=possible(x,n)&possible(y,n)
        if not cur: return dict(n=n-1,ties=len(old),forms=sorted(old)[:10])
        n+=1;old=cur

def seams(bounds,pieces,extra):
    # Every true cross-ring alignment partitions the common runs at its seams.
    # Giving each piece free rings, free origins, and allowing reuse gives an upper bound.
    @functools.lru_cache(None)
    def go(todo,c,j):
        if not todo:return 0
        head=todo[0];tail=todo[1:]
        ans=bounds[head][j]+go(tail,c,j)
        if c:
            for i in range(1,head):
                ans=max(ans,bounds[i][j]+go((head-i,)+tail,c-1,j))
        return ans
    return [go(pieces,extra,j) for j in (0,1)]

def legalcuts(panel,n,drop):
    # Any whole internal ring has to be traversed first. Capture all distinct
    # partitions of the surviving word positions by such **physical** cuts.
    opt=set()
    for count in range(1,len(panel)+1):
        for rings in itertools.permutations(range(len(panel)),count):
            span=[{len(s) for s in panel[i]} for i in rings]
            for lengths in itertools.product(*span):
                if count==1:
                    if n<=lengths[0]:opt.add(())
                    continue
                rem=n-sum(lengths[1:-1])
                for i in range(max(1,rem-lengths[-1]),min(rem-1,lengths[0])+1):
                    cuts=tuple(itertools.accumulate((i,)+lengths[1:-1]))
                    opt.add(tuple(sorted({c-sum(t<c for t in drop) for c in cuts})))
    return sorted(opt)
def physical(left,n,a,right,m,b,blocks,tally,unknown):
    l=legalcuts(left,n,a);r=legalcuts(right,m,b)
    cuts=set(itertools.accumulate(blocks))
    shapes=set()
    for one,two in itertools.product(l,r):
        div=sorted({0,*cuts,*one,*two})
        shapes.add(tuple(v-u for u,v in zip(div,div[1:])))
    assert shapes
    scores=tuple(max(sum(tally[k][j] for k in div) for div in shapes) for j in (0,1))
    return dict(cut_sets=[len(l),len(r)],shapes=len(shapes),min_required_run=min(max(s) for s in shapes),
                loose=scores,upper=min(scores[0]+unknown,scores[1]))

def paired(vers,st,te,memo):
    x,y,n,a,m,b,blocks=TESTS[te]
    left=vers[x];right=vers[y]
    assert sum(blocks)==(n-len(a))==(m-len(b))
    gap=len(left)+len(right)-2
    lo=bag(left);hi=bag(right)
    u=lo.pop('?',0)+hi.pop('?',0)
    known=sum((lo&hi).values())
    w=windows(left,n,a);z=windows(right,m,b)
    onering=best(w,z)
    tally=memo.setdefault((x,y),{})
    for k in range(1,max(blocks)+1):
        if k not in tally: tally[k]=best(windows(left,k),windows(right,k))
    f=seams(tally,blocks,gap)
    phys=physical(left,n,a,right,m,b,blocks,tally,u)
    ceiling=min(known+u,f[0]+u,f[1],phys['upper'])
    ans=dict(physical=phys,signs=x+'-'+y,needs=sum(blocks),aligned_single=onering,window_pairs=len(w)*len(z),
             seams=gap,seam_dp=f,any_order_bag=[known,known+u],unknown_budget=u,
             all_rings_upper=ceiling,runs=list(blocks),longest_known_unbroken=max([i for i in tally if tally[i][0]==i] or [0]),
             longest_generous_unbroken=max([i for i in tally if tally[i][1]==i] or [0]))
    if te in ('fire','air','water'):
        ans.update(shared_known_bag=dict(sorted((lo&hi).items())),length_scores=[tally[i] for i in sorted(tally)],
                   unspaced_exact=commonchars(st[x],st[y]))
    return ans

def prime(claim, val, allow):
    if val=='?':return claim if allow else None
    if claim=='?' or claim==val:return val
    return None

@functools.lru_cache(maxsize=140)
def slice_pool(ring,k,full):
    return tuple(sorted({w for v in ring if not full or len(v)==k for w in rot(v,k)}))
def fish(panel,pattern,allow,ret=False):
    # Free rotations and all orders. First segment a suffix at an arbitrary origin,
    # intermediate rings must be complete, final segment a prefix at a free origin.
    # '?' is unresolved; full native text is never emitted.
    @functools.lru_cache(None)
    def part(ri,offset,k,full):
        sol=set()
        relevant=[(i,'STDM'.index(ch)) for i,ch in enumerate(pattern[offset:offset+k]) if ch!='.']
        if not relevant:
            return {('?',)*4} if any(len(v)==k or (not full and len(v)>k) for v in panel[ri]) else set()
        for span in slice_pool(panel[ri],k,full):
            y=['?']*4
            for i,j in relevant:
                y[j]=prime(y[j],span[i],allow)
                if y[j] is None:break
            else:sol.add(tuple(y))
        return sol
    @functools.lru_cache(None)
    def bytoken(ri,offset,k,full):
        rows=part(ri,offset,k,full)
        idx=[collections.defaultdict(list) for _ in range(4)]
        for s in rows:
            for z,t in enumerate(s):idx[z][t].append(s)
        return idx
    def feasible(ri,offset,k,full,record):
        rows=part(ri,offset,k,full)
        if len(rows)<10 or record==('?',)*4:return rows
        idx=bytoken(ri,offset,k,full)
        col=min((len(idx[i].get(t,()))+len(idx[i].get('?',())),i)
                for i,t in enumerate(record) if t!='?')[1]
        return itertools.chain(idx[col].get(record[col],()),idx[col].get('?',()))
    @functools.lru_cache(None)
    def go(rest,offset,record):
        size=len(pattern)-offset; found=set()
        for ri in rest:
            other=tuple(r for r in rest if r!=ri)
            if not offset:
                lengths=range(1,min(size,max(map(len,panel[ri])))+1)
            else:
                lengths={min(len(v),size) for v in panel[ri]}
            for k in lengths:
                if k<size and not other:continue
                for sig in feasible(ri,offset,k,bool(offset and k<size),record):
                    mix=tuple(t if u=='?' else u if t=='?' or t==u else None for t,u in zip(sig,record))
                    if None in mix:continue
                    if k==size:found.add((1,mix))
                    else:found.update((r+1,c) for r,c in go(other,offset+k,mix))
        return found
    ans=go(tuple(range(len(panel))),0,('?',)*4)
    if ret:return {c[:3] for r,c in ans}
    return {str(i):len({c for r,c in ans if r==i}) for i in range(1,len(panel)+1)}

def fish_battery(panel):
    d={}
    for name,p in [('full',FISH),('pairs_only',FISH[:2]+'.'*19+'ST'+'....'),
                   ('both_pairs_no_other_de','ST...DM' + '.'*14 + 'ST.DM.')]:
        assert len(p)==27
        d[name]=[fish(panel,p,allow) for allow in (False,True)]
    return d

def unify(a,b):
    r=tuple(t if u=='?' else u if t=='?' or t==u else None for t,u in zip(a,b))
    return None if None in r else r
def hits(panel,pattern,allow):
    keys=sorted(set(pattern)-{'.'})
    ans=set()
    for s in windows(panel,len(pattern)):
        d={k:'?' for k in keys}
        for p,x in zip(pattern,s):
            if p=='.':continue
            d[p]=prime(d[p],x,allow)
            if d[p] is None:break
        else:ans.add(tuple(d[k] for k in keys))
    return ans
def meet2(a,b):
    left={x for x in a if '?' in x};right={y for y in b if '?' in y}
    return (a&b)|{r for aa,bb in ((left,b),(a,right)) for x in aa for y in bb
                   if (r:=unify(x,y)) is not None}
def shared(vers,names,pattern,allow):
    return functools.reduce(meet2,(hits(vers[k],pattern,allow) for k in names))
def keep(cands):
    return dict(n=len(cands),forms=[' '.join(c) for c in sorted(cands)])
def multi(vers):
    res={}
    for pat,names in [('AB',('le','sa')),('AB',('pi','le')),('AB',('pi','sa')),
                      ('AB',('pi','le','sa')),('ABCD',('pi','le')),
                      ('A.B.C.',('pi','le','sa')),('PA.PB.PC.',('pi','le','sa'))]:
        res[pat+'|'+'-'.join(names)]=[keep(shared(vers,names,pat,allow)) for allow in (False,True)]
    return res

def repeated(vers,te):
    # Same in, die, nocte even just internally. S,T,D used purely as indices.
    left,right,n,a,m,b,blocks=TESTS[te]
    def project(omit):
        return ''.join(ch for i,ch in enumerate('....ST.SD..ST.D..') if i not in omit)
    lhs=project({'sa':(10,),'ge':(3,13) if te=='air_no_ac_ge' else (3,)}.get(left,()))
    rhs=project({'sa':(10,)}.get(right,()))
    assert len(lhs)==n and len(rhs)==m
    out={}
    for allow in (False,True):
        aa=fish(vers[left],lhs,allow,True)
        bb=fish(vers[right],rhs,allow,True)
        out['generous' if allow else 'known']={'left':len(aa),'right':len(bb),'shared':keep(meet2(aa,bb))}
    return out

def unordered(vers):
    """Post hoc robustness; a necessary bound even if ordinary word order is discarded.
    Start with Sagittarius because neither transcription has a whole wildcard there.
    """
    order=('sa','pi','le','ca','ge','li')
    bags=[bag(vers[q]) for q in order]
    budgets=tuple(b.pop('?',0) for b in bags)
    assert not budgets[0]
    pool=sorted(bags[0])
    keep={(0,)*len(bags):0}
    for t in pool:
        temp=keep.copy()
        for n in range(1,bags[0][t]+1):
            cost=[max(0,n-b[t]) for b in bags]
            for k,v in keep.items():
                nk=tuple(u+c for u,c in zip(k,cost))
                if all(j<=z for j,z in zip(nk,budgets)):
                    temp[nk]=max(temp.get(nk,0),v+n)
        keep=temp
    out=dict(order=order,budgets=budgets,bag_bound=max(keep.values()))
    slots=[t for t in pool if all(b[t]+u>=2 for b,u in zip(bags,budgets))]
    def viable(items):
        want=collections.Counter(items)
        return all(sum((want-b).values())<=u for b,u in zip(bags,budgets))
    triples=[t for t in slots if viable([t]*3)]
    tri_pair=[(t,u) for t in triples for u in slots if viable([t]*3+[u]*2)]
    tri_two_pairs=[(t,u,v) for t,u in tri_pair for v in slots if viable([t]*3+[u]*2+[v]*2)]
    out.update(known_capacities={t:[b[t] for b in bags] for t in slots},
               in3=triples,in3_plus_one_pair=tri_pair,in3_plus_two_pairs=tri_two_pairs)
    return out


def chars(tpath):
    # Retain the ring of each spelling, irrespective of word boundaries.
    st={k:[] for k in NAMES}
    for l in tpath.read_text(encoding='latin-1').splitlines():
        m=re.match(r'<(f\w+)\.([0-9]+),@Cc>\s*(.*)',l)
        if not m or m[1] not in NAMES.values():continue
        k=next(k for k in NAMES if NAMES[k]==m[1])
        s=re.sub(r'<![^>]*>','',m[3]).replace('<->',',').strip()
        s=re.sub(r'@\d+;','?',s).replace('{','').replace('}','')
        st[k].append(sorted({re.sub('[^a-z]','?',''.join(w)) for w in choices(s,'join')}))
    return st

def factor(st,pat,floor=1):
    """Check whether the same letter variables denote nonempty equal code strings.
    Other words may have unrelated codes, including a collision with any variable."""
    @functools.lru_cache(None)
    def walk(o,u,vals):
        if o==len(pat):return u==len(st)
        key=pat[o]
        p='STD'.index(key) if key!='.' else -1
        var=vals[p] if p>=0 else ''
        maximum=len(st)-u-sum((len(vals['STD'.index(t)]) or floor) if t!='.' else floor for t in pat[o+1:])
        for k in ([len(var)] if var else range(floor,maximum+1)):
            if k>maximum:continue
            given=st[u:u+k]
            nextval=list(vals)
            if p>=0:
                if var:
                    merged=unify(var,given)
                    if merged is None:continue
                    given=''.join(merged)
                nextval[p]=given
            if walk(o+1,u+k,tuple(nextval)):return True
        return False
    return walk(0,0,('','',''))

def unspaced(lhs,rhs,who):
    # Post hoc, deliberately generous: '?' can match ANY single EVA character.
    # Each arc can start anywhere. Match until either ring hits an arbitrarily
    # chosen seam; then change to any unused ring at any position.
    # There are always at least 50 EVA chars/ring here. Thus the first 31
    # characters of any run admit at most one seam per panel. The one-to-one
    # bound <=30 implies no 31-character common run at all, even with >2 rings.
    def prep(A,B):
        d={};maxlen=0;bind=set()
        for i,ri in enumerate(A):
            for j,rj in enumerate(B):
                for a,b in itertools.product(ri,rj):
                    aa=np.array(list(a))[:,None];bb=np.array(list(b))[None,:]
                    eq=(aa==bb)|(aa=='?')|(bb=='?')
                    m=np.zeros(eq.shape,np.int32);c=eq
                    while c.any():
                        m+=c;c=np.roll(c,(-1,-1),axis=(0,1))&eq
                    d[i,j,a,b]=m;mx=int(m.max())
                    if mx>maxlen:maxlen=mx;bind=set()
                    if mx==maxlen:
                        for u,v in zip(*np.where(m==mx)):
                            bind.add(((a+a)[u:u+mx],(b+b)[v:v+mx]))
        return d,maxlen,sorted(bind)
    pattern={'water':'....ST.SD..ST.D..','air':'ST.SD..ST.D..','fire':'....S..S..'}[who]
    floor=2 if who=='fire' else 1
    needlen=floor*len(pattern)
    def first(d,A,B):
        # In this order, left panel switches first:
        #   A1 | A2 ... A2
        #   B1 ... B1 | B2
        # The middle interval is A2 vs B1, length k, possibly zero.
        # Prefix on B1 must be supported by A1 != A2, suffix on A2 by B2 != B1.
        vals=set()
        @functools.lru_cache(None)
        def piece(which,ban,request):
            if not request:return ('',)
            options=A if which==0 else B
            ol=set()
            for idx,slots in enumerate(options):
                if idx==ban:continue
                for st in slots:
                    for val in rot(st,len(request)):
                        u=unify(request,val)
                        if u is not None: ol.add(''.join(u))
            return tuple(sorted(ol))
        def record(p,q,r,ii,jj):
            for u,v in zip(ii,jj):
                middle=unify((a+a)[u:u+q],(b+b)[v:v+q])
                pre=piece(0,i,(b+b)[v+len(b)-p:v+len(b)])
                post=piece(1,j,(a+a)[u+q:u+q+r])
                for prefix,suffix in itertools.product(pre,post):
                    vals.add(prefix+''.join(middle)+suffix)
        mx=0
        for (i,j,a,b),m in d.items():
            ends=np.zeros(len(b),np.int32);begins=np.zeros(len(a),np.int32)
            for (u,v,c,e),f in d.items():
                if u!=i and v==j and e==b:
                    pre=f.max(axis=0)
                    for size in range(1,int(pre.max())+1):
                        ends[np.roll(pre>=size,size)]=np.maximum(ends[np.roll(pre>=size,size)],size)
                if u==i and v!=j and c==a:
                    begins=np.maximum(begins,f.max(axis=1))
            mx=max(mx,int(ends.max()+begins.max()))
            for k in range(1,int(m.max())+1):
                ii,jj=np.where(m>=k)
                mx=max(mx,int((ends[jj]+k+begins[(ii+k)%len(a)]).max()))
            for q in range(int(m.max())+1):
                for p in range(int(ends.max())+1):
                    possible=np.where(ends>=p)[0]
                    need=max(0,needlen-p-q)
                    if not len(possible):continue
                    vv=np.roll(begins,-q)
                    for r in range(need,int(begins.max())+1):
                        valid=np.where(vv>=r)[0]
                        if not len(valid):continue
                        ia,ib=np.where(m[np.ix_(valid,possible)]>=q)
                        if len(ia):record(p,q,r,valid[ia],possible[ib])
        return mx,vals
    data,longest,spellings=prep(lhs,rhs)
    short=min(len(s) for panel in (lhs,rhs) for ring in panel for s in ring)
    x,y=first(data,lhs,rhs)
    w,z=first({(j,i,b,a):m.T for (i,j,a,b),m in data.items()},rhs,lhs)
    upper=max(x,w)
    pool=y|z
    assert not pool or max(map(len,pool))==upper
    sizes=collections.Counter(map(len,pool))
    passed=sorted(a for a in pool if factor(a,pattern,floor))
    hits=collections.Counter(len(a) for a in passed)
    assert upper<=3*longest and upper+1<short
    # A middle ring cannot wrap around more than once, because all candidates
    # have length strictly smaller than the shortest participating ring.
    return dict(one_ring=longest,forms=spellings,shortest_ring=short,
                any_order_crossing=upper,pattern=pattern,min_code_length=floor,common_count=sizes,factorable=hits,survivors=passed)
def transfer(data,stream,parallel,pattern):
    # Direct unsegmented fit of the one water candidate. All rings are longer
    # than this string, so only one crossing inside the string is possible.
    def locate(rings,seq):
        assert min(len(s) for rt in rings for s in rt)>len(seq)
        def pieces(w):
            return sorted({(i+1,k+1,v) for i,rt in enumerate(rings) for s in rt
                            for k,v in enumerate(rot(s,len(w))) if unify(v,w) is not None})
        a=pieces(seq)
        b=[(i,l,r) for i in range(1,len(seq)) for l in pieces(seq[:i]) for r in pieces(seq[i:]) if l[0]!=r[0]]
        return {'single':a,'split':b}
    x=parallel['fire']['unspaced_one_char_wild']
    assert x['shortest_ring']>2*x['any_order_crossing']+1
    assert x['one_ring']==10
    prefix=pattern[:6]+'?'+pattern[7:9]+'?'
    assert prefix=='edyote?te?'
    firecompatible=[(a,b) for a,b in x['forms'] if unify(unify(a,b),prefix) is not None]
    slots={k:locate(stream[k],pattern) for k in ['ca','pi','sc']}
    return {'candidate':pattern,'placements':slots,
            'fire':dict(first_ten_minimum=prefix,possible=firecompatible,
                        suffix_core=pattern[11:16],
                        unbroken_suffix_count={k:len(locate(stream[k],pattern[11:16])['single']) for k in ('le','sa')})}

def scorp(data):
    q=data['sc'];p='ST...DM'
    full={}
    for gap in range(7,25):
        z=p+'.'*gap+p
        full[gap]=[fish(q,z,a) for a in (False,True)]
    def signatures(sl):
        return sl[:2]+sl[5:7]
    # Arbitrary distance, both 7-word spans independently intact and disjoint.
    # Same ring: compatible single parse; distinct rings: no restriction on parse.
    def twin(wild):
        common=set();older=set()
        for ring in q:
            here=set()
            for v in ring:
                slots=[(i,signatures(w)) for i,w in enumerate(rot(v,7))
                       if wild or '?' not in signatures(w)]
                here.update(x for _,x in slots)
                for (i,x),(j,y) in itertools.combinations(slots,2):
                    if 7<=j-i<=len(v)-7:
                        hit=unify(x,y)
                        if hit is not None:common.add(hit)
            common.update(meet2(here,older));older.update(here)
        return keep(common)
    return {'gap7_24':full,'local_twins':[twin(a) for a in (False,True)],
            'pisces_to_scorpio':{pat:[keep(shared(data,('pi','sc'),pat,z)) for z in (False,True)]
                                 for pat in ['AB...CD','ABCDE']}}

def sanity():
    # Controls from the London photographs, not translations of the EVA.
    ln='huius triplicitatis domini sunt in die A in nocte B particeps in die ac nocte est C'
    gold={}
    for i,j,u in [('le','sa','sol iupiter saturnus'),('ca','pi','venus mars luna'),('ge','li','saturnus mercurius iupiter')]:
        full=tuple(dict(zip('ABC',u.split())).get(x,x) for x in ln.split())
        for k in (i,j):
            drop={'sa':10,'ge':3}.get(k)
            gold[k]=((tuple(x for p,x in enumerate(full) if p!=drop),),)
    assert unordered(gold)['bag_bound']==12
    assert ('in','die','nocte') in unordered(gold)['in3_plus_two_pairs']
    checks={'shared_bag':12}
    for te in ('fire','water','air'):
        x,y,n,a,m,b,blocks=TESTS[te]
        checks[te]=best(windows(gold[x],n,a),windows(gold[y],m,b))
        assert checks[te]==[sum(blocks)]*2
        assert ('in','die','nocte') in {tuple(z.split()) for z in repeated(gold,te)['known']['shared']['forms']}
    # Ordinary prose control at the identified slot; the three different
    # magnitude rows repeat the grammatical form, not the values.
    syntax={}
    for lang,fmt in [('t','quarte {} quinte {} sexte {}'),('g','in quarta {} in quinta {} in sexta {}')]:
        control={k:((tuple(fmt.format(*ns).split()),),) for k,ns in NUMS}
        syntax[lang]={pat:keep(shared(control,('pi','le','sa'),pat,False))
                     for pat in ('A.B.C.','PA.PB.PC.')}
    # A-B-C unconstrained collisions; compare the actual matching patterns.
    assert syntax['t']['A.B.C.']['n'] and syntax['g']['PA.PB.PC.']['n']
    # Constructed consistency tests only. The longitudinal test must preserve
    # all seven equalities and handle the skipped word in the fire analogue.
    z='edyoteoteyoteteos'; mask='....ST.SD..ST.D..'
    assert factor(z,mask) and not factor(z[:11]+'c'+z[12:],mask)
    assert not factor(z,mask,2)
    assert factor(''.join(c+c for c in z),mask,2)
    assert factor(z[:11]+'?'+z[12:],mask)
    # Unit tests for a crossing of both joins, seeded only as software QA.
    seq=tuple(k if k!='.' else str(i) for i,k in enumerate(FISH))
    tiny=tuple(((part[1:]+part[:1]),) for part in [seq[0:6],seq[6:15],seq[15:]])
    assert fish(tiny,FISH,False)['3']>0
    assert not any(fish((((tuple(map(str,range(40)))),),),FISH,True).values())
    return {'normalized_london':checks,'PAL_magnitude_syntax':syntax}

def main():
    p=Path(sys.argv[1]);out={}
    if len(sys.argv)>2:
        s=Path(sys.argv[2])
        for f in SOURCES:
            check((s if SOURCES[f]['kind'] in ('lexical-control','comparative-image') else p)/f)
        assert controls(s)=={'t':list(NUMS),'g':list(NUMS)}
    out['control']=sanity()
    out['control']['counts_4_5_6']=dict(NUMS)
    for fname in ('ZL3b-n.txt','IT2a-n.txt'):
        check(p/fname)
        output=out[fname]={}
        stream=chars(p/fname)
        for mode in ('both','split','join'):
            data,st=load(p/fname,mode)
            sizes={k:[[min(map(len,r)),max(map(len,r)),len(r)] for r in v] for k,v in data.items()}
            memo={};pairs={t:paired(data,st,t,memo) for t in TESTS}
            if mode=='both':
                for t in ('fire','air','water'):
                    x,y=TESTS[t][:2]
                    pairs[t]['unspaced_one_char_wild']=unspaced(stream[x],stream[y],t)
            probe={}
            if mode=='both':probe=dict(crosscheck=transfer(data,stream,pairs,'edyoteoteyoteteos'),stars=scorp(data))
            output[mode]=dict(probe=probe,unordered=unordered(data),internal={k:repeated(data,k) for k in TESTS},rings=sizes,parallel=pairs,fish=fish_battery(data['pi']),lexical=multi(data))
    pat=json.loads((H/'pelling.json').read_text())['patterns']
    ppis=tuple((tuple(str(t) if t else '?' for t in r),) for r in pat)
    out['pelling']=fish_battery(ppis)
    print(json.dumps(out,ensure_ascii=False,sort_keys=True,indent=1))
if __name__=='__main__':main()

