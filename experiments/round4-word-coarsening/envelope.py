"""All donor starts, preserving even adjacent disjoint pairs across mask gaps in donor only."""
from donors import *
from functools import lru_cache
import gzip
class Index:
    def __init__(self,S):
        self.n=len(S);self.lo=[];self.hi=[];self.prefix=[0]
        for k,it in itertools.groupby(S):
            z=sum(1 for _ in it);lo=len(self.lo)
            self.lo.extend([lo]*z);self.hi.extend([lo+z]*z)
            self.prefix.extend([self.prefix[-1]+j//2 for j in range(1,z+1)])
        # Independent oracle: start at every adjacent repeat edge; earliest feasible
        # next edge maximizes available space and minimizes last endpoint for fixed start.
        edges=[j for j in range(self.n-1)if S[j]==S[j+1]]
        self.cost={0:0};self.intervals=defaultdict(list)
        for j,a in enumerate(edges):
            k=0;used=-1
            for b in edges[j:]:
                if b<=used:continue
                used=b+1;k+=1;span=b+2-a
                self.intervals[k].append((a,b+2))
                self.cost[k]=min(self.cost.get(k,self.n+1),span)
        assert max(self.cost)==self.prefix[-1]
    def span(self,a,b):
        lo,hi=self.lo,self.hi
        if lo[b-1]==lo[a]:return (b-a)//2
        return (hi[a]-a)//2+self.prefix[lo[b-1]]-self.prefix[hi[a]]+(b-lo[b-1])//2
    @lru_cache(None)
    def envelope(self,q):
        assert 0<q<=self.n
        scores=[self.span(i,i+q)for i in range(self.n+1-q)]
        high=max(scores);earliest=scores.index(high)
        assert high==max(k for k,s in self.cost.items()if s<=q)
        oracle=0 if high==0 else min(max(0,b-q)for a,b in self.intervals[high]if b-a<=q)
        assert oracle==earliest
        return dict(starts=len(scores),maximum=high,first0=earliest,n_maxima=scores.count(high))
    @lru_cache(None)
    def needed(self,k):
        j=0;best=self.n+1
        if k==0:return 0
        for t in range(1,self.n+1):
            while j<t and self.span(j,t)>=k:
                best=min(best,t-j);j+=1
        value=best if best<=self.n else None
        assert value==self.cost.get(k)
        return value
def direct(s):
    if len(s)<2:return 0
    return max(int(s[0]==s[1])+direct(s[2:]),direct(s[1:]))
def checks():
    total=0
    for n in range(1,10):
        for S in itertools.product(range(2),repeat=n):
            I=Index(S);t={0:0}
            for q in range(1,n+1):
                scores=[direct(S[i:i+q])for i in range(n+1-q)]
                high=max(scores);d=I.envelope(q)
                t.setdefault(high,q)
                assert d==dict(starts=n+1-q,maximum=high,first0=scores.index(high),n_maxima=scores.count(high))
                total+=1
            for k in range(n+1):assert I.needed(k)==t.get(k)
    return total
def rawg():
    doc=ET.parse(ck(E/'F120.xml',GER['F120']))
    return [val[1]for token in doc.iter('token')for w in token.findall('tok_anno')if (val:=germ_word(w))]
def run():
    ck(HERE/'ENVELOPE.txt','21b8a0d957a94873e54c7e53ec1f8f19352e61cc594dde7451c13aa8d5eadc7c')
    sources,f=corpus();m=prepare();assert manifest(sources,f,m)==fetch('masks.json')
    main=json.loads(gzip.decompress((HERE/'all.json.gz').read_bytes()))
    d0=rawg();sources['F120plus']=d0
    ix={s:Index(v)for s,v in sources.items()}
    big={};calls=0
    for tag,rows in m.items():
        for section in ('M','T'):
            ls=frame(rows)[section]
            for suffix in ('','A','B'):
                q=sum(len(l.words)for l in ls if not suffix or lower(l)==(suffix=='A'))
                seen=main[tag][section]['cipher']['adj'+suffix]
                part=big[tag+'_'+section+suffix]=dict(quota=q,observed=seen,sources={})
                for name,I in ix.items():
                    area=dict(stream_length=I.n,stream_capacity=I.prefix[-1],shortest=I.needed(seen))
                    if q<=I.n:
                        area.update(I.envelope(q))
                        area.update(min_exception=max(0,seen-area['maximum']))
                        calls+=area['starts']
                    part['sources'][name]=area
    doc=dict(by_group=big,all_checks=checks(),n_windows_with_reuse=calls,F120plus=dict(n=len(d0),sha=code(' '.join(d0))))
    put(doc,'envelope.json')
    for label,x in big.items():
        if label.startswith(('ZL','same')):
            print(label,x['quota'],x['observed'],[(s,v.get('maximum'),v['stream_capacity'],v['shortest'])for s,v in x['sources'].items()])
    print('checks',doc['all_checks'],'window attempts',calls,flush=True)
if __name__=='__main__':run()

