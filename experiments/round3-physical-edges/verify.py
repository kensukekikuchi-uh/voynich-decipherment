"""Standard-library crosscheck from index and ZL: glyphs, thresholds, direct predictions,
conditional null means. No image download, resampling, or claim of independent recollation.
"""
from collections import defaultdict,Counter
import re,math,json,gzip,sys,hashlib
from pathlib import Path
D=Path(__file__).resolve().parent
def sh(b):return hashlib.sha256(b).hexdigest()
def collate(z):
    b=z.read_bytes();assert sh(b)=='bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc'
    text={};sheet={}
    for line in b.decode('latin1').splitlines():
        m=re.match(r'^<([^,.>]+)>',line)
        if m:
            tags=dict(re.findall(r'\$(\w)=([^ >]+)',line));sheet[m[1]]=tags['Q']+'/'+tags['B']
        m=re.match(r'^<([^.>]+)\.(\d+),.P0>\s*(.*)',line)
        if m:
            p,n,s=m.groups();text[p,int(n)]=re.sub('<[^>]*>','',s.replace('<->','.').replace('<~>','?')).strip().split('.')
    return text,sheet
def inputs(z):
    text,sheet=collate(z)
    b=gzip.decompress((D/'slots.json.gz').read_bytes())
    raw=json.loads(b)
    rows=[];seen=set();ix=defaultdict(list)
    for cell in raw['slots']:
        r=dict(zip(raw['names'],cell))
        p,n,k,j=[r[g]for g in ('page','no','k','j')]
        assert r['sheet']==sheet[p]and(p,n,k,j)not in seen
        seen.add((p,n,k,j))
        words=text[p,n];w=words[k-1];c=r['kind'];ok=bool(r['train'])
        ix[('train.'if ok else 'test.')+c].append(r['i'])
        assert r['loc']==min(2,int(3*(k-.5)/len(words)))
        if c=='inside':
            assert re.fullmatch('[a-z]{2,}',w)and 1<k<len(words)
            assert j==int(sh(f'edge-v1|{p}|{n}|{k}'.encode()),16)%(len(w)-1)
            pair=w[j:j+2]
            assert r['it']==r['rf']==0
        elif c=='comma':
            assert not ok and w[j+1]==','and re.fullmatch('[a-z]+,[a-z]+',w)
            assert r['it'] in (0,1)and r['rf']in (0,1)
            pair=w[j]+w[j+2]
        else:
            assert re.fullmatch('[a-z]+',w) and re.fullmatch('[a-z]+',words[k])
            assert j==len(w)-1 and r['it']==r['rf']==1
            pair=w[-1]+words[k][0]
        if not ok:
            h,dice,g,d,l,i1,i2,i3,x,y=cell[-1]
            assert dice>=.7 and y>x and min(g,d,l)>=0
            if c in ('wide','other_space'):
                okgap=min(g,d,l)>=.75 and i1==i2==i3==0
                assert okgap==(c=='wide')
                assert r['strong']==(okgap and min(g,d,l)>=1.)
            if c=='inside':assert max(g,d,l)<.525
            assert r['band']==sum(g>=v for v in (.525,.75,1.,1.5))
        r['a'],r['b']=pair;rows.append(r)
    index=json.loads((D/'index.json').read_text())
    for k,vals in ix.items():assert sh(','.join(map(str,vals)).encode())==index[k]['hash']
    training={r['sheet']for r in rows if r['train']}
    testing={r['sheet']for r in rows if not r['train']}
    assert not training&testing and len(training)==35 and len(testing)==13
    return [r for r in rows if r['train']],[r for r in rows if not r['train']]
def fit(train,cat):
    pairs=Counter(r['a']+r['b']for r in train if r['kind']==cat)
    assert pairs==json.loads((D/'tables.json').read_text())[cat]
    a=Counter();b=Counter()
    for (x,y),n in pairs.items():a[x]+=n;b[y]+=n
    def one(x,y):
        prior=(.5+b[y])/(pairs.total()+13)
        p=(pairs[x+y]+8*prior)/(a[x]+8)
        return math.log2(p/prior),math.log2(p)
    return {(chr(i),chr(j)):one(chr(i),chr(j))for i in range(97,123)for j in range(97,123)}
def annotate(model,sub):
    return [model[r['a'],r['b']]for r in sub]
def check(v,expected):
    assert abs(v-expected)<1e-7,(v,expected)
    return round(v,8)
def main(z):
    train,test=inputs(z);results={}
    fitters={k:fit(train,k)for k in ('space','inside')}
    avg=lambda seq:math.fsum(seq)/len(sub)
    for name,group in json.loads((D/'scores.json').read_text()).items():
        if name in ('wide','comma','inside','other_space'):sub=[r for r in test if r['kind']==name]
        elif name=='without_y_or_q':sub=[r for r in test if r['kind']=='wide'and r['a']!='y'and r['b']!='q']
        else:sub=[r for r in test if r['kind']=='wide'and r[name]]
        assert len(sub)==group['n']
        out=results[name]=dict(n=len(sub))
        means={}
        for label,M in fitters.items():
            values=annotate(M,sub);gain=avg(q[0]for q in values);means[label]=avg(q[1]for q in values)
            q=out[label]=dict(direct=check(gain,group['trained'][label]['lift']['average']))
            for mode in ('line','position'):
                counts=defaultdict(Counter)
                def key(r):return (r['page'],r['no'])if mode=='line'else(r['page'],r['band'],r['loc'])
                for r in sub:counts[key(r)][r['b']]+=1
                def cost(r):
                    t=counts[key(r)];return math.fsum(M[r['a'],y][0]*n for y,n in t.items())/t.total()
                gap=gain-avg(cost(r)for r in sub)
                q[mode]=check(gap,group['conditional'][mode]['results'][label]['excess']['average'])
        out['direct_log2_ratio']=check(means['space']-means['inside'],group['space_vs_inside_actual_log2_likelihood_ratio']['average'])
    print(json.dumps(results,indent=2,sort_keys=True))
if __name__=='__main__':
    if not __debug__:raise SystemExit('assertions required')
    main(Path(sys.argv[1])if len(sys.argv)>1 else D.parent/'ZL3b-n.txt')
