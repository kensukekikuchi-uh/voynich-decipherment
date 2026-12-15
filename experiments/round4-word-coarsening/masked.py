"""All donor starts: add the query's exact edge mask. Follow-up to ENVELOPE.txt."""
from envelope import *
def marks(rows):
    active=[]
    for r in rows:
        active.extend([int(z=='.'and bool(a and b))for a,b,z in zip(r.words,r.words[1:],r.marks)])
        active.append(0)
    return active
def cross(text,e):
    q=len(e);n=len(text);m=n-q+1
    score=[0]*m;last=[-2]*m
    for j in range(n-1):
        if text[j]!=text[j+1]:continue
        for i in range(max(0,j-q+2),min(j+1,m)):
            if e[j-i]and last[i]!=j-1:
                score[i]+=1;last[i]=j
    return score
def dynamic(text,e,i):
    prev=pp=0
    for k in range(len(e)-1):
        hit=int(e[k]and text[k+i]==text[k+i+1])
        pp,prev=prev,max(prev,pp+hit)
    return prev
def main():
    oracle=fetch('envelope.json')['by_group']
    inputs,files=corpus();groups=prepare()
    assert manifest(inputs,files,groups)==fetch('masks.json')
    inputs['F120plus']=rawg()
    records=json.loads(gzip.decompress((HERE/'all.json.gz').read_bytes()))
    summary={};count=0;checks=0
    for label,setting in oracle.items():
        mask,subset=label.split('_')
        zone,side=subset[0],subset[1:]
        rows=[l for l in frame(groups[mask])[zone] if not side or lower(l)==(side=='A')]
        e=marks(rows)
        C=[w for r in rows for w in r.words]
        assert len(e)==setting['quota'] and dynamic(C,e,0)==setting['observed']
        doc=summary[label]=dict(active=sum(e),observed=setting['observed'],sources={})
        for source,env in setting['sources'].items():
            if 'maximum' not in env:continue
            text=inputs[source]
            score=cross(text,e);high=max(score);i=score.index(high)
            assert len(score)==env['starts'] and high<=env['maximum']and dynamic(text,e,i)==high
            count+=len(score);checks+=1
            if not side and source!='F120plus':
                for rec in records[mask][zone]['results'][source]:
                    assert score[rec['start0']]==rec['donor']['adj'];checks+=1
            doc['sources'][source]=dict(maximum=high,first0=i,n_maxima=score.count(high),starts=len(score),
                min_exception=max(0,setting['observed']-high),not_ruled_out=sum(v>=setting['observed']for v in score))
        if mask in ('ZL','same'):
            print(label,setting['observed'],[(k,r['maximum'],r['not_ruled_out'])for k,r in doc['sources'].items()])
    tiny=0
    for n in range(1,8):
        for S in itertools.product(range(2),repeat=n):
            for q in range(1,n+1):
                for z in itertools.product(range(2),repeat=q-1):
                    e=z+(0,);assert cross(S,e)==[dynamic(S,e,i)for i in range(n-q+1)]
                    tiny+=1
    assert count==fetch('envelope.json')['n_windows_with_reuse']
    put(dict(by_group=summary,n_windows_with_reuse=count,crosschecks=checks,binary_masks=tiny),'masked.json')
    print(count,checks,tiny,flush=True)
if __name__=='__main__':main()

