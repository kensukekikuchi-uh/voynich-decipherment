"""Standard-library verifier for real manuscript scores and exact conditional null means.
Input is the frozen index, not downloaded research text. Monte Carlo simulation, re-extracting
image coordinates and historical controls require the full regeneration.
"""
from pathlib import Path
import sys,json,re,itertools,hashlib,math
from collections import Counter,defaultdict
from functools import lru_cache
D=Path(__file__).resolve().parent
if not __debug__:raise SystemExit('Assertions required')
def read(fname):return json.loads((D/fname).read_text())
def verify_slots(path):
    text=path.read_bytes()
    assert hashlib.sha256(text).hexdigest()=='bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc'
    assert hashlib.sha256((D/'geometry.json').read_bytes()).hexdigest()=='0a349539a2cb7d2e97d0d60dd29ecbc7d2035a49b63581fe05ce8d7aa6401d22'
    loc={};seen=set();out=[]
    for line in text.decode('latin-1').splitlines():
        m=re.match(r'^<([^.>]+)\.(\d+),(.P0)>\s*(.*)',line)
        if m:
            p,i,kind,body=m.groups()
            loc[p,int(i)]=(kind,body)
    for section,sheet,page,row,full,a,b,zipped in read('geometry.json')['layout']:
        cells=[];ranks=[];indices=[]
        for lane,run in enumerate((a,b)):
            key=page,row+lane
            assert key not in seen;seen.add(key)
            kind,body=loc[key]
            assert not lane or kind=='+P0'
            assert '<->' not in body and '<~>'not in body
            raw=re.sub('<[^>]*>','',body).split('.')
            assert len(run)>=3 and all(t[0]==s[0]+1 and t[2]>s[2]for s,t in zip(run,run[1:]))
            if full:assert len(run)==len(raw)-2
            for offset,(j,n,x)in enumerate(run):
                assert 1<j<len(raw)
                w=raw[j-1];assert len(w)==n and re.fullmatch('[a-z]+',w)
                cells.append(w);ranks.append((x,lane))
                indices.append((sheet,lane,j,n,offset not in (0,len(run)-1)))
        assert zipped==sorted(range(len(cells)),key=lambda ix:ranks[ix])
        assert sum(ranks[s][1]!=ranks[t][1]for s,t in zip(zipped,zipped[1:]))>=3
        out.append((section,full,cells,indices,dict(row=list(range(len(cells))),x=zipped)))
    return out
def edges(rows,path):
    es=[];offset=0
    for section,full,cells,indices,orders in rows:
        step=orders[path.replace('back_','')]
        if path.startswith('back_'):step=step[::-1]
        es.extend((i+offset,j+offset)for i,j in zip(step,step[1:]))
        offset+=len(cells)
    return es
def flat(rows):return [t for r in rows for t in r[2]]
def estimator(training,path):
    x=flat(training);e=edges(training,path)
    counts=[]
    for u in (0,1,2):
        q=Counter((x[i][-u:],x[j][:u]if u else x[j])for i,j in e)
        a=Counter();b=Counter()
        for (v,w),n in q.items():a[v]+=n;b[w]+=n
        counts.append((a,b,q,len(e)+.5*(len(b)+1)))
    @lru_cache(None)
    def value(v,w):
        ans=[]
        for u,(a,b,q,n)in enumerate(counts):
            l=v[-u:];r=w[:u]if u else w
            prior=(b[r]+.5)/n
            p=(q[l,r]+8*prior)/(a[l]+8)
            ans.append(math.log2(p/prior))
        return tuple(ans)
    return value
def expected(training,testing,path,mode):
    v=estimator(training,path);x=flat(testing);e=edges(testing,path)
    keys=[];groups=defaultdict(list)
    for tag,row in enumerate(testing):
        for sheet,lane,j,n,middle in row[3]:
            if mode=='lane':group=(tag,lane,None if middle else j)
            elif mode in ('endpoints','strict'):
                word=x[len(keys)];group=(sheet,lane,j if mode=='strict'else None,word[0],word[-1])
            else:group=(sheet,lane,j,n if mode=='length'else 0)
            groups[group].append(len(keys));keys.append(group)
    @lru_cache(None)
    def mean_cost(g,h):
        # Distinct exchange groups are independently shuffled; identical ones draw without replacement.
        a=groups[g];b=groups[h]
        total=len(a)*len(b)-(len(a)if g==h else 0)
        sums=[0.0,0.0,0.0]
        for i in a:
            for j in b:
                if i==j:continue
                p,q,w=v(x[i],x[j])
                sums[0]+=p;sums[1]+=q;sums[2]+=w
        return tuple(x/total for x in sums)
    obs=[v(x[i],x[j]) for i,j in e]
    costs=[mean_cost(keys[i],keys[j]) for i,j in e]
    orig=[math.fsum(col)/len(e) for col in zip(*obs)]
    mean=[math.fsum(col)/len(e) for col in zip(*costs)]
    v.cache_clear();mean_cost.cache_clear()
    return orig,mean
def main(path):
    rows=verify_slots(path);out={}
    estimates=read('tests.json')['manuscript_real']
    for name in ('lane','endpoints','strict'):
        estimates[name]=read(name+'.json')['manuscript_real']
    for mode,results in estimates.items():
        out[mode]={}
        for section,actual in results.items():
            select=lambda sec:[r for r in rows if r[0]==sec and (mode!='complete'or r[1])]
            train=select('H');test=select(section)
            assert not {q[3][0][0]for q in train}&{q[3][0][0]for q in test}
            values={};mx=0.;channels={}
            for name,t in actual['scores'].items():
                v,w=expected(train,test,name,mode);a=sum(v)/3;b=sum(w)/3
                channels[name]=[i-j for i,j in zip(v,w)]
                assert abs(a-t['observed'])<1e-10
                mx=max(mx,abs(b-t['permuted_mean']));values[name]=a-b
            signed=(values['x']+values['back_x']-values['row']-values['back_row'])/2
            assert abs(signed-actual['primary']['excess'])<=2*mx+1e-10
            parts={label:(channels['x'][j]+channels['back_x'][j]-channels['row'][j]-channels['back_row'][j])/2 for j,label in enumerate(['whole_word','one','two'])}
            assert abs(sum(parts.values())/3-signed)<1e-10
            out[mode][section]=dict(real_minus_exact_null=values,ordinal_merge_advantage=signed,max_path_mc_discrepancy=mx,
                 unweighted_component_delta=parts,components_by_direction=channels)
    print(json.dumps(out,indent=2))
if __name__=='__main__':main(Path(sys.argv[1])if len(sys.argv)>1 else D.parent/'ZL3b-n.txt')
