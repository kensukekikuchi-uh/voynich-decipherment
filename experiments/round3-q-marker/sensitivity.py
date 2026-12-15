from trial import *
import gzip
def physical(rows):
    measurements=gzip.decompress((ROOT/'round3-physical-edges'/'slots.json.gz').read_bytes())
    assert sha(measurements)=='2d7b9f35b7c5e82ae1066b9c9ffa70dbd49fe747df498599b4cc68a14dc2aa7b'
    wide={(r[3],r[4],r[5]+1)for r in json.loads(measurements)['slots']if r[7]=='wide'}
    assert len(wide)==999
    actual=[r for r in rows if r.block=='O'or (r.page,r.no,r.j)in wide]
    assert [sum(r.block==k for r in actual)for k in 'MT']==[113,324]
    q,_=run(actual,525607,3999)
    print('physical',compact(q),flush=True)
    return q
def plan(rows):
    cells=defaultdict(list)
    for i,r in enumerate(rows):
        cells[r.page,r.hand,r.j,r.a,r.x].append(i)
    groups=[]
    for key,ix in cells.items():
        m=sum(rows[i].bit for i in ix);n=len(ix)
        if m==0 or m==n:continue
        hit=[i for i in ix if rows[i].base[2:3]=='a'];miss=[i for i in ix if rows[i].base[2:3]!='a']
        k=list(range(max(0,m-len(miss)),min(m,len(hit))+1))
        odds={d:[math.comb(len(hit),x)*math.comb(len(miss),m-x)*d**x for x in k]for d in (1,4)}
        groups.append((hit,miss,m,k,odds))
    return groups
def reallocate(rows,groups,seed,odds):
    rng=random.Random(seed)
    new=list(rows)
    for hit,miss,m,ks,weights in groups:
        t=rng.choices(ks,weights[odds])[0]
        marked=set(rng.sample(hit,t)+rng.sample(miss,m-t));assert len(marked)==m
        for i in hit+miss:
            y=int(i in marked);r=rows[i]
            pair=decode(encode(r.base,y));assert pair==(r.base,y)
            new[i]=replace(r,bit=y)
    return new
def main():
    validate();obs,mask=entries(read('ZL'))
    assert mask==json.loads((D/'slots.json').read_text())['ZL']
    tr=Counter(r.base[2:3]for r in obs if r.block=='O');assert tr.most_common(1)==[('a',819)]
    groups=plan(obs);out=dict(physical=physical(obs),replant={})
    for d in (1,4):
        tests=[]
        for j in range(32):
            z=reallocate(obs,groups,988114+j,d)
            scores,_=run(z,988114+j+4419,999,True)
            tests.append(scores)
        q={k:sum(passrule(r[k])for r in tests)for k in 'MT'}
        q['both']=sum(all(passrule(r[k])for k in 'MT')for r in tests)
        out['replant'][d]=dict(summary=q,runs=tests)
        print('Replant',d,q,flush=True)
    dump(out,'sensitivity.json')
if __name__=='__main__':main()
