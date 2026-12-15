"""Independent positional and count audit. Reuse frozen raw token loaders, not scorers."""
from donors import *
import gzip
from bisect import bisect_left
from itertools import accumulate,chain,zip_longest
def captured(name):
    return json.loads(gzip.decompress((HERE/name).read_bytes()))
def stats(tokens,marks,split):
    lines=[];raw=possible=0;inside=[]
    for row,signs in zip(tokens,marks):
        prev=pp=0
        for i in range(1,len(row)):
            ok=signs[i-1]=='.'and row[i-1]is not None and row[i]is not None
            edge=int(ok and row[i]==row[i-1])
            possible+=int(ok);raw+=edge
            pp,prev=prev,max(prev,pp+edge)
        lines.append(prev)
        inside.append(sum(count//2 for count in Counter(t for t in row if t is not None).values()))
    A=Counter(t for row in tokens[:split]for t in row if t is not None)
    B=Counter(t for row in tokens[split:]for t in row if t is not None)
    total=A+B;n=total.total()
    l1=sum(abs(A[k]-B[k])for k in total)
    seen=n-A.total()-sum(B[k]for k in (B.keys()-A.keys()))
    fmt=dict(n=n,nA=A.total(),nB=B.total(),types=len(total),adj=sum(lines),adjA=sum(lines[:split]),
            adjB=sum(lines[split:]),raw_adjacencies=raw,n_possible=possible,line=sum(inside),
            lineA=sum(inside[:split]),lineB=sum(inside[split:]),cross=(n-l1)//2,B_seen=seen)
    rank=list(accumulate(sorted(total.values(),reverse=True)))
    # floor(freq/k) = number of thresholds k, 2k, 3k, ... met.
    hist=sorted(total.values());hi=hist[-1]
    above=[len(hist)-bisect_left(hist,j)for j in range(hi+1)]
    pack=[sum(above[k::k])for k in range(2,hi+1)]
    return fmt,lines,inside,rank,pack
def check_bound(cs,ps):
    c,r,u,f,g=cs;p,s,v,h,k=ps
    out={key:max(0,c[key]-p[key])for key in ('adj','line','cross','adjA','adjB')}
    out['types']=max(0,p['types']-c['types'])
    out['rank']=max([0]+[a-b for a,b in zip_longest(f,h,fillvalue=c['n'])])
    out['packing']=max([0]+[a-b for a,b in zip_longest(g,k,fillvalue=0)])
    out['bag_lower']=max(out[x]for x in('types','rank','packing'))
    out['pooled_lower']=max(out[x]for x in('adj','line','cross','bag_lower'))
    out['same_lines_adj']=sum(x-y for x,y in zip(r,s)if x>y)
    out['same_lines']=sum(x-y for x,y in zip(u,v)if x>y)
    out['max_lower']=max(out.values())
    return out
def pairinfo(c,p,na):
    cap=Counter(zip(c,p));training=Counter(zip(c[:na],p[:na]))
    by=Counter(a for a,b in cap)
    def winners(row):
        keys={};wins=0
        for (a,b),n in row.items():
            if a not in keys or (-n,b)<keys[a]:keys[a]=(-n,b)
        return {a:b for a,(n,b)in keys.items()},-sum(n for n,b in keys.values())
    key,w=winners(training);_,v=winners(cap)
    yes=sum(key.get(a)==b for a,b in zip(c[na:],p[na:]));known=sum(a in key for a in c[na:])
    return dict(aligned_min=len(p)-v,train_min=na-w,collision_types=sum(n>=2 for n in by.values()),
             context_max=max(by.values()),heldout_known=known,heldout_correct=yes)
def slotmap(words):
    return [[w or None for w in r.words]for r in words]
def flat(table):return [t for r in table for t in r if t is not None]
def replaceobs(d,seq):
    it=iter(seq);new=[[next(it)if w else None for w in r]for r in d]
    assert next(it,None)is None
    return new
def test():
    streams,files=corpus();m=prepare();assert manifest(streams,files,m)==fetch('masks.json')
    real=captured('all.json.gz');synthetic=captured('synthetic.json.gz')
    total=synth=0
    for mask,data in m.items():
        for group,rows in frame(data).items():
            assert sorted(set(r.sheet for r in rows))==sorted(set(r.sheet for r in rows if lower(r)))
            lo={s:min(fnum(r.page)for r in rows if r.sheet==s)for s in set(r.sheet for r in rows)}
            split=sum(fnum(r.page)==lo[r.sheet]for r in rows)
            assert all((i<split)==(fnum(r.page)==lo[r.sheet])for i,r in enumerate(rows))
            cm=slotmap(rows);cc=flat(cm);marks=[r.marks for r in rows]
            quota=sum(map(len,cm));na=len(flat(cm[:split]));cx=stats(cm,marks,split)
            doc=real[mask][group];assert doc['cipher']==cx[0]
            assert set(doc['too_short'])=={k for k,d in streams.items()if len(d)<quota}
            assert set(doc['results'])==set(streams)-set(doc['too_short'])
            for source,draws in doc['results'].items():
                stream=streams[source]
                assert len(draws)==12
                for t,record in enumerate(draws):
                    i=int(sha(f'coarsen-20261215|{source}|{group}|{t}'.encode()),16)%(len(stream)+1-quota)
                    assert i==record['start0']
                    reader=iter(stream[i:i+quota]);pm=[]
                    for r in cm:
                        p0=[next(reader)for w in r]
                        pm.append([w if old is not None else None for w,old in zip(p0,r)])
                    assert next(reader,None)is None
                    pp=flat(pm);assert code(' '.join(pp))==record['visible_digest']
                    px=stats(pm,marks,split)
                    assert record['donor']==px[0]
                    assert record['bound']==check_bound(cx,px)
                    assert record['paired']==pairinfo(cc,pp,na)
                    total+=1
                    if mask=='ZL'and '/' in group and not t:
                        freqs=Counter(pp[:na]);a,b=sorted(freqs,key=lambda x:(-freqs[x],x))[:2]
                        branches=[(0,0,1,2)[int(code(f'alias-draw-1|{source}|{group}|{j}')[-1],16)%4]
                            for j,h in enumerate(chain.from_iterable(cm)) if h]
                        for tag in ('aliases','merged'):
                            cc1=[(a if tag=='merged' and x==b else x,j)for x,j in zip(pp,branches)]
                            tab=replaceobs(cm,cc1);q=stats(tab,marks,split)
                            test=synthetic[group][source][tag]
                            assert test['cipher']==q[0]and test['bound']==check_bound(q,px)
                            assert test['paired']==pairinfo(cc1,pp,na)
                            assert (test['paired']['aligned_min']==0)==(tag=='aliases')
                            synth+=1
        print('OK',mask,total,synth,flush=True)
    return dict(passages=total,synthetic=synth)
def photo():
    data=gzip.decompress((ROOT/'round3-physical-edges'/'slots.json.gz').read_bytes())
    assert sha(data)=='2d7b9f35b7c5e82ae1066b9c9ffa70dbd49fe747df498599b4cc68a14dc2aa7b'
    m=prepare();zl={(r.page,r.no):r for r in m['ZL']};s={(r.page,r.no):r for r in m['same']}
    four=[];vt=ck(ROOT/'structure'/'VT0e-n.txt','e13ba5e073cae54722bc095db8eb9a1aa9c7105f45a70f66a0aad236077f2426')
    for path in (ROOT/'ZL3b-n.txt',ROOT/'structure'/'IT2a-n.txt',ROOT/'structure'/'RF1b-e.txt',vt):
        line,=[x for x in path.read_text('latin1').splitlines()if x.startswith('<f104v.27,+P0>')]
        w=re.sub(r'<[^>]*>','',line).strip().split('.')
        assert w[2:5]==['sheol']*3
        four.append(dict(source=path.name,slots=len(w)))
    out={};loc=[]
    for x in json.loads(data)['slots']:
        if x[7]!='wide' or x[1]or (x[3],x[4])not in zl:continue
        h,d,g,e,f,i,j,k,xc,xd=x[-1];assert d>=.7 and min(g,e,f)>=.75 and i==j==k==0
        assert x[14]==x[15]==1
        a=(x[3],x[4]);u=x[5];l=zl[a]
        assert l.marks[u-1]=='.' and l.words[u-1]and l.words[u]
        r=out.setdefault(l.block,dict(n=0,same_n=0,repeated=0,same_repeated=0))
        equal=l.words[u-1]==l.words[u];both=bool(s[a].words[u-1]and s[a].words[u])
        r['n']+=1;r['same_n']+=int(both);r['repeated']+=int(equal);r['same_repeated']+=int(both and equal)
        if a==('f104v',27)and u in(3,4):
            assert equal and not both
            loc.append(dict(after_word=u,h=h,px=round(g*h),min_px=round(min(g,e,f)*h),max_px=round(max(g,e,f)*h)))
    assert [x['after_word'] for x in loc]==[3,4]
    return dict(counts=out,page='f104v',line=27,words1=[3,4,5],readings=four,spaces=loc)
if __name__=='__main__':
    img=photo();print(img,flush=True)
    put(dict(verification=test(),photo=img),'audit.json')

