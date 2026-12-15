"""Frozen settings and masked genuine-passage comparisons. No candidate word identities exported."""
from metrics import *
import gzip
def gzput(x,name):
    b=(json.dumps(x,sort_keys=True,separators=(',',':'))+'\n').encode()
    with (HERE/name).open('wb')as f:
        with gzip.GzipFile(fileobj=f,mode='wb',filename='',mtime=0)as q:q.write(b)
    print(name,len(b),sha(b),flush=True)
def gzread(name):return json.loads(gzip.decompress((HERE/name).read_bytes()))
def validate():
    ck(HERE/'PLAN.txt','332da363b0678526002704a12c8be5bdfaf8bdb618f9ad5bb626b06acff424c9')
    ck(HERE/'toy.json','b73238b6a7f3fd486fac326a15f76617d21866994444937dc21f1d4c99a91c7d')
    ck(HERE/'metrics.py','4aca378c35d99b553f23df2ea31e1be8accb3c00ab13d6180293bc91575cca52')
    ck(HERE/'donors.py','15a437a6cde6fd092b3c878e1be7647c070cca2c2561175ce981fa67284a663a')
    ck(HERE/'masks.json','5dceeced0745933dbb9de435e20943e518925e727b10465be2485c5a6dba2936')
    sources,files=corpus();texts=prepare()
    assert fetch('masks.json')==manifest(sources,files,texts)
    return sources,texts
def aliases(F,p,name,s):
    top=sorted(Counter(p[:F.nA]).items(),key=lambda q:(-q[1],q[0]))
    u,v=top[0][0],top[1][0]
    label=[];opaque={};inverse={};neg=[];conflict=Counter()
    for i,w in zip(F.idx,p):
        b=int(code(f'alias-draw-1|{name}|{s}|{i}'),16)%4
        j=max(0,b-1)
        def cid(t):
            z=code(f'opaque-word-1|{t}|{j}')
            assert opaque.setdefault(z,(t,j))==(t,j)
            return z
        a=cid(w);label.append(a)
        assert inverse.setdefault(a,w)==w
        neg.append(cid(u if w==v else w))
        if w in (u,v):conflict[w,j]+=1
    assert [inverse[c]for c in label]==p
    pf=features(F,p)
    out={}
    for tag,z in [('aliases',label),('merged',neg)]:
        c=features(F,z)
        score=trial(F,z,p,c,pf);answer=score['paired']
        if tag=='aliases':
            assert answer['aligned_min']==0 and max(score['bound'].values())==0
            assert answer['heldout_correct']==answer['heldout_known']
        else:
            assert answer['aligned_min']==sum(min(conflict[u,j],conflict[v,j])for j in range(3))
        out[tag]=dict(cipher=c[0],bound=score['bound'],paired=answer)
    return out
def main():
    sources,text=validate()
    actual={};settings={}
    for mask in ('ZL','IT','RF','same'):
        bundle=actual[mask]={}
        for name,rows in frame(text[mask]).items():
            F=Layout(rows);base=features(F,F.obs)
            unit=bundle[name]=dict(cipher=base[0],results={},too_short=[])
            if mask=='ZL'and '/'in name:settings[name]={}
            for source,stream in sources.items():
                if len(stream)<F.prefix:
                    unit['too_short'].append(source);continue
                records=[]
                for j in range(12):
                    at=start_at(source,name,j,len(stream),F.prefix);p=F.project(stream,at)
                    t=trial(F,F.obs,p,base)
                    records.append(dict(start0=at,visible_digest=code(' '.join(p)),**t))
                    if mask=='ZL'and '/'in name and j==0:
                        settings[name][source]=aliases(F,p,source,name)
                unit['results'][source]=records
            if mask=='ZL':print(name,'observed',base[0],flush=True)
        print('completed',mask,flush=True)
    assert len(settings)==11 and all(len(w)==8 for w in settings.values())
    gzput(actual,'all.json.gz');gzput(settings,'synthetic.json.gz')
if __name__=='__main__':main()
