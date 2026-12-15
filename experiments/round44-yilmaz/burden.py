"""A repeated within-row source fragment must have the same nonempty image on both indicated sides.
This is a local necessary comparison, not a reconstruction of that image. See SUPPLEMENT_PLAN.md."""
from pathlib import Path
from collections import defaultdict,Counter
import itertools, random, re, functools, json
import recover
from trace import read, folded, side, words, sig

def lattice(t):
    # Commas are independently optional; dots are mandatory. Empty fragments do not count.
    edges=[];at=0
    for block in t.split('.'):
        pieces=[x for x in block.split(',') if x]
        for j in range(len(pieces)):
            cur=[]
            for q in range(j+1,len(pieces)+1):
                s=''.join(pieces[j:q])
                cur.append((at+q, s if re.fullmatch('[a-z]+',s) else '?'))
            edges.append(cur)
        at+=len(pieces)
    return edges
def windows(t,K):
    edges=lattice(t);L=len(edges)
    w=[set()for i in range(K+1)]
    def extend(i,prefix):
        if i==L or len(prefix)==K:return
        for j,b in edges[i]:
            u=prefix+(b,)
            w[len(u)].add(u)
            extend(j,u)
    for i in range(L):extend(i,())
    return w
def oracle(text,k):
    W=[set() for i in range(k+1)]
    for mask in itertools.product(['.', ''],repeat=text.count(',')):
        it=iter(mask); q=''.join(next(it)if c==','else c for c in text)
        ws=words(q,'split')
        for i in range(len(ws)):
            for n in range(1,min(k,len(ws)-i)+1):
                W[n].add(ws[i:i+n])
    return W
def index(s):
    # a bitset match means at least one candidate record agrees in all non-'?' slots 
    postings=defaultdict(int);n=len(s)
    for j,x in enumerate(s):
        m=1<<j
        for i,a in enumerate(x):postings[i,a]|=m
    return (1<<n)-1,dict(postings)
def possible(X,ix,rev=False):
    full,posts=ix
    for x in X:
        m=full
        if rev:x=x[::-1]
        for i,a in enumerate(x):
            if a!='?':m&=posts.get((i,a),0)|posts.get((i,'?'),0)
            if not m:break
        if m:return True
    return False
def validate():
    toy=['a.b.c','a,b.c,d','?,b.c.[d:e],a','ab,c,d.a,?','x.a,b,c,d.?.p','b,{ct},e.d,o']
    q={t:windows(t,4)for t in toy}
    for t in toy:
        assert q[t]==oracle(t,4)
        for u in toy:
            for k in range(1,5):
                for rev in [0,1]:
                    x=q[t][k];y=q[u][k]
                    truth=any(all(i==j or '?'in [i,j]for i,j in zip(r[::-1]if rev else r,s))for r in x for s in y)
                    assert possible(x,index(y),rev)==truth
    return len(toy)**2*4*2
def allpairs(Z):
    # enumerate *all* within-table repeat alignments, deduplicate by pair of rows and equal length
    byword=defaultdict(list)
    for z in Z:
        ws=z['eva'].split()
        for i in range(len(ws)):
            for j in range(i+1,len(ws)+1):
                byword[tuple(ws[i:j])].append((z['id'],i+1))
    pairs=defaultdict(list)
    for q,occ in byword.items():
        for (n,i),(m,j)in itertools.combinations(occ,2):
            if n!=m and folded(Z[n-1]['folio'])!=folded(Z[m-1]['folio']):pairs[n,m,len(q)].append((i,j))
    return pairs
def disjoint(rr):
    used=set();picked=[]
    for r in sorted(rr,key=lambda d:(-d['k'],d['n'],d['m'])):
        if not (r['n'] in used or r['m']in used):
            picked.append([r['n'],r['m'],r['k'],r['align'][0]])
            used.update([r['n'],r['m']])
    assert len(used)==2*len(picked)
    return picked
def solve():
    A,B,Z=recover.data(); rng=random.Random(440830)
    tests=validate()
    pairs=allpairs(Z);K=max(k for n,m,k in pairs)
    sources={'zl':'ZL3b-n.txt','it':'calendar/IT2a-n.txt','rf':'calendar/RF1b-er.txt'}
    docs={nm:read(path)for nm,path in sources.items()}
    faces={folded(z['folio'])for z in Z}
    W=defaultdict(set);zKinds=defaultdict(set);panels=defaultdict(set);gold=defaultdict(set)
    for ed,rows in docs.items():
        stream=defaultdict(list)
        for f,l,kind,li,t in rows:
            a=side(f)
            if a not in faces:continue
            stream[a].append(t)
            if ed=='zl':
                zKinds[a].add(kind);panels[a].add(f)
                w=words(t,'split')
                for k in range(3,K+1):
                    for i in range(len(w)-k+1):
                        ww=w[i:i+k]
                        if '?'not in ww:gold[ww].add(a)
        for f,tokens in stream.items():
            for k,bag in enumerate(windows('.'.join(tokens),K)):
                W[ed,f,k].update(bag)
                W['any',f,k].update(bag)
    for ed in [*sources,'any']:
        for f in faces:
            for k in range(1,K+1):
                W['real'+ed,f,k]=set(q for q in W[ed,f,k]if '?'not in q)
    ix={}
    def ok(ed,f,g,k,rev=False):
        if (ed,g,k)not in ix:ix[ed,g,k]=index(W[ed,g,k])
        return possible(W[ed,f,k],ix[ed,g,k],rev)
    def simple(z):
        f=z['folio']
        return bool(re.fullmatch(r'f\d+[rv]',f))and panels[f]=={f} and zKinds[f]<={'P0','Pt'}and not z['cross'] and z['adjoins_number'] and not z['seen']
    # True cross-face triplets without labels from the article; edition H is not used here.
    true=defaultdict(set);actual=defaultdict(int)
    for ww,sides in gold.items():
        if len(sides)<2:continue
        for f,g in itertools.combinations(sorted(sides),2):
            k=len(ww)
            assert ww in W['zl',f,k] and ww in W['zl',g,k] and ok('any',f,g,k)
            true[k].add((f,g));actual[k]+=1
    controls={}
    for k,pp in sorted(true.items()):
        controls[k]=dict(face_pairs=len(pp),witnesses=actual[k],positive=sum(ok('any',f,g,k) for f,g in pp),
                        positive_it=sum(ok('it',f,g,k)for f,g in pp),it_no_mask=sum(ok('realit',f,g,k)for f,g in pp))
    # Planted real words, arbitrary nonempty (1..3) images, one image per surface per draw.
    alphabet=sorted({q[0]for f in faces for q in W['realzl',f,1]})
    planted=0
    for (n,m,k),align in sorted(pairs.items()):
        if k<2:continue
        i,j=align[0]
        ws=Z[n-1]['eva'].split()[i-1:i-1+k]
        assert ws==Z[m-1]['eva'].split()[j-1:j-1+k]
        h={w:tuple(rng.choices(alphabet,k=1+rng.randrange(3)))for w in sorted(set(ws))}
        txt='.'.join(x for w in ws for x in h[w])
        X=windows('a.'+txt+'.b',k)[k];Y=windows('c,d.'+txt.replace('.',',')+'.e',k)[k]
        assert possible(X,index(Y));planted+=1
    out=[]
    for (n,m,k),align in sorted(pairs.items()):
        a=Z[n-1];b=Z[m-1]
        f=folded(a['folio']);g=folded(b['folio'])
        tab=dict(n=n,m=m,k=k,align=sorted(align),f=f,g=g,simple=simple(a)and simple(b))
        for ed in ['zl','it','rf','any','realany']:
            tab[ed]=ok(ed,f,g,k)
        tab['either']=tab['any']or ok('any',f,g,k,True)
        assert not any(tab[ed]for ed in ['zl','it','rf','realany'])or tab['any']
        out.append(tab)
    def stats(rr):
        result={}
        bypair=defaultdict(list)
        for r in rr:bypair[r['n'],r['m']].append(r)
        for rr0 in bypair.values():
            # If a pair is impossible for length k, every longer block also fails.
            for flag in ['any','either']:
                assert sorted((r['k']for r in rr0 if r[flag]))==list(range(1,1+sum(r[flag]for r in rr0)))
        for branch in ['any','either']:
            wrong=[r for r in rr if not r[branch]]
            ex=disjoint(wrong)
            result[branch]=dict(rows=len(set(sum(([r['n'],r['m']]for r in wrong),[]))),
                 incompatible_pairs=len({(r['n'],r['m'])for r in wrong}),disjoint=len(ex),certificate=ex)
        result.update(unique_pairs=len(bypair),lengths={})
        for k in range(1,K+1):
            b=[r for r in rr if r['k']==k]
            result['lengths'][k]=dict(count=len(b),**{ed:sum(r[ed] for r in b) for ed in ['zl','it','rf','any','realany','either']})
        return result
    full=stats(out);mini=stats([r for r in out if r['simple']])
    simpleids=[z['id']for z in Z if simple(z)]
    print('controls',controls,'planted',planted)
    for nm,q in [('all',full),('simple',mini)]:
        print(nm,len(simpleids)if nm=='simple'else len(Z), q['unique_pairs'],[ (q[b]['incompatible_pairs'],q[b]['disjoint'])for b in ('any','either')])
        print('example',q['either']['certificate'][:4]);print('k count/compatible/incl reversed',[(k,r['count'],r['any'],r['either'])for k,r in q['lengths'].items()])
    obj=dict(simpleids=simpleids,all=full,simple=mini,real_positives=controls,toy_cases=tests,planted=planted,all_alignments=out)
    Path('burden.json').write_text(json.dumps(obj,sort_keys=True,separators=(',',':'))+'\n')
if __name__=='__main__':solve()
