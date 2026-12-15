"""Small component exact minimum vertex covers for pair conflicts; true alternatives and earlier witnesses as separate diagnostics."""
import collections, itertools, re, gzip, hashlib, json
from pathlib import Path
import recover, trace, burden

def cover(edges):
    # independent vertex cover witnesses; prove optimum by exhaustive bitset search in each small component.
    adj=collections.defaultdict(set)
    for i,j in edges:adj[i].add(j);adj[j].add(i)
    unseen=set(adj);ans=[]
    while unseen:
        start=min(unseen);s={start};frontier=[start]
        while frontier:
            u=frontier.pop()
            for v in adj[u]-s: s.add(v);frontier.append(v)
        unseen-=s;V=sorted(s);E=sorted([e for e in edges if e[0]in s]);n=len(V)
        assert n<=14
        mins=[]; hist=collections.Counter()
        for mask in range(1<<n):
            w={v for j,v in enumerate(V)if mask>>j&1}
            if all(u in w or v in w for u,v in E):
                hist[len(w)]+=1
                if not mins or len(w)<len(mins[0]):mins=[sorted(w)]
                elif len(w)==len(mins[0]):mins.append(sorted(w))
        assert min(hist)==len(mins[0])
        ans.append(dict(vertices=V,edges=E,min=min(hist),n_min=len(mins),min_witness=mins[0],hist=dict(hist)))
    return dict(edge_count=len(edges),minimum=sum(a['min']for a in ans),components=ans)
def prior():
    b=(trace.D/'text16e6.evt.gz').read_bytes()
    assert hashlib.sha256(b).hexdigest()=='d29491a847529ff0b5fcff8b51e707b59e093c9629ce0cf2e179c6c8d65d52da'
    source=collections.defaultdict(list)
    for n,s in enumerate(gzip.decompress(b).decode('latin1').splitlines(),1):
        m=re.match(r'^<(f\w+)\.(\w+)\.(\w+);(\w+)>\s*(.*)',s)
        if not m:continue
        f,seg,no,wit,body=m.groups()
        body=re.sub(r'\{label:([^{}]+)\}',r'.\1.',body)
        body=re.sub(r'\{[^{}]*\}','',body)
        body=re.sub(r'[ \-=]','.',body.replace('!',''))
        source[wit].append((f,n,seg,n,body))
    assert sum(map(len,source.values()))==17357
    return dict(source)
def oldtest(old,Z):
    patterns=[''.join(z['eva'].split())for z in Z]
    result={}
    for wit,rows in sorted(old.items()):
        sides=collections.defaultdict(list)
        for f,l,k,i,t in rows:sides[trace.side(f)].append(t)
        texts=[re.sub('[^a-z]','',''.join(v))for v in sides.values()]
        match=[i+1 for i,s in enumerate(patterns)if any(s in t for t in texts)]
        result[wit]=dict(rows=len(rows),sides=len(sides),lower_only=match,raw_bito=sum('bito'in t for f,l,k,i,t in rows))
    return result
def example(rows,faces,k):
    merged=collections.defaultdict(set);sizes={}
    for name,ss in sorted(rows.items()):
        sizes[name]=[]
        for f in faces:
            t='.'.join(t for ff,l,kind,i,t in ss if ff==f)
            cand=burden.windows(t,k)[k]
            merged[f].update(cand);sizes[name].append(dict(distinct=len(cand),with_unknown=sum('?'in c for c in cand)))
    a,b=faces
    n=0;nr=0
    for u,v in itertools.product(merged[a],merged[b]):
        n+=all(x==y or '?'in {x,y}for x,y in zip(u,v))
        nr+=all(x==y or '?'in {x,y}for x,y in zip(u,v[::-1]))
    return dict(k=k,faces=faces,sizes=sizes,union=[len(merged[a]),len(merged[b])],common=n,reverse=nr)
def main():
    A,B,Z=recover.data()
    d=json.loads(Path('burden.json').read_text())
    rows=d['all_alignments']
    out={};filters={'all':set(range(1,101)), 'clean':{z['id']for z in Z if not z['cross']},
        'direct_unseen':{z['id']for z in Z if z['adjoins_number']and not z['cross']and not z['seen']},'simple':set(d['simpleids'])}
    for name,allowed in filters.items():
        for mode in ['any','either']:
            G=sorted({(r['n'],r['m'])for r in rows if r['n']in allowed and r['m']in allowed and not r[mode]})
            res=cover(G);res['allow']=sorted(allowed)
            print(name,mode,len(allowed),len(G),res['minimum'])
            out[name+'_'+mode]=res
    docs={'zl':trace.read('ZL3b-n.txt'),'it':trace.read('calendar/IT2a-n.txt'),'rf':trace.read('calendar/RF1b-er.txt')}
    past=prior(); out['earlier']=oldtest(past,Z);print('Stolfi',[(w,d['lower_only'],d['raw_bito'])for w,d in out['earlier'].items()if d['lower_only']or d['raw_bito']])
    out['examples']=[]
    for a,b,k in [(6,40,2),(42,52,3)]:
        faces=[Z[a-1]['folio'],Z[b-1]['folio']]
        e=example(docs,faces,k);print('ex',e['union'],e['common'],e['reverse'])
        assert e['common']==e['reverse']==0
        e['plus_earlier']=example({**docs,**past},faces,k)
        print('plus',e['plus_earlier']['union'],e['plus_earlier']['common'],e['plus_earlier']['reverse'])
        out['examples'].append(e)
    # Direct counts of the focal published form; report all three spellings in B carrying bitig.
    out['lexical']={}
    for nm,ss in docs.items():
        def summary(w):
            return dict(loci_with_literal=sum(w in t for f,l,k,i,t in ss),clean_exact=sum(trace.words(t,'split').count(w)for f,l,k,i,t in ss),
                     soft=sum(w in ''.join(re.findall(r'[a-z]',t))for f,l,k,i,t in ss),
                     in_C=sum(z['eva'].split().count(w)for z in Z),B=[b['id']for b in B if b['left']==w])
        out['lexical'][nm]={w:summary(w)for w in ['bito','bity','pete','daiin','chor','ol']}
        print(nm,out['lexical'][nm]['bito'],out['lexical'][nm]['pete'])
    Path('cover.json').write_text(recover.dump(out))
if __name__=='__main__':main()
