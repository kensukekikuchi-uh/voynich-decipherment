from tokens import *
def collect():
    z=json.loads(Path('tiles.json').read_text())
    assert [list(x) for x in centers()]==z['cases']
    lab=json.loads(Path('readers.json').read_text())
    raw={k:''.join(v).replace(' ','') for k,v in lab.items()}
    assert len(raw)==2 and all(len(x)==200 and set(x)<={'R','D','H','?'}for x in raw.values())
    places=defaultdict(list)
    for i,(f,n,_,_) in enumerate(z['cases']):places[f,n].append(i)
    dup=[[i+1 for i in idx]for idx in places.values()if len(idx)>1]
    checks={k:sum(x[a-1]==x[b-1]for a,b in dup)for k,x in raw.items()}
    diff={i+1:a+b for i,(a,b)in enumerate(zip(raw['S'],raw['G']))if a!=b}
    def consensus(vals):
        x=set(vals)
        return x.pop()if len(x)==1 else '?'
    def collapse(a):return a.translate(str.maketrans('DR','SS'))
    def panel(keys,opt):
        out={}
        for f in X:
            row=''
            for i in range(1,len(X[f])+1):
                vals=''.join(raw[k][pos]for k in keys for pos in places[f,i])
                if opt=='binary':vals=collapse(vals)
                if opt=='strict':vals=vals.translate(str.maketrans('DR','?S'))
                row+=consensus(vals)
            out[f]=row
        return out
    c={key:panel(k,o)for key,k,o in [('both','SG','binary'),('Ronly','SG','strict'),
             ('detail','SG','detail'),('readerS','S','binary'),('readerG','G','binary')]}
    return dict(colors=c,duplicates=dup,duplicateAgreements=checks,differences=diff,
                counts={k:Counter(''.join(d.values()))for k,d in c.items()})
def match(arr,pattern):
    # All ordered injections, consuming one visible marker for the special tag too.
    N=0;lowest=len(pattern)+1;best=None;freq=Counter()
    for t in combinations(range(len(arr)),len(pattern)):
        errors=[j+1 for j,i in enumerate(t)if pattern[j]!='*'and arr[i]!='?'and arr[i]!=pattern[j]]
        z=len(errors);freq[z]+=1;N+=1
        if z<lowest:
            best=dict(stars=[i+1 for i in t],errors=errors,seen=''.join(arr[k]for k in t))
            lowest=z
    return dict(total=N,matches=freq[0],minimum=lowest,best=best,hist=freq)
def match_dp(x,p):
    d=[0]+[9999]*len(p)
    for c in x:
        d=[0]+[min(d[i],d[i-1]+int(c!='?'and ch!='*'and c!=ch)) for i,ch in enumerate(p,1)]
    return d[-1]
def cover(x,p):
    # '?' acts as any observation; also supply hard upper limit over choices via all completions.
    report=match(x,p)
    assert report['minimum']==match_dp(x,p)
    return report
def stats(x):
    return dict(first=x[:len(x)//3],last=x[-(len(x)//3):],
         topByHeight=''.join(c for c,y in zip(x,starY['f103r'])if y-28<420),
         bottomByHeight=''.join(c for c,y in zip(x,starY['f103r'])if y-28>=840),
         counts=Counter(x))
def main():
    verify()
    d=collect()
    _,p=article()
    d['model']=p
    assert match(p.replace('*','H'),p)['matches']==1
    assert match(('S'+p[1:]).replace('*','S'),p)['minimum']==1
    d['f103r']={}
    for k,r in d['colors'].items():
        if k=='detail':continue
        x=r['f103r'];d['f103r'][k]=dict(stars=x,gradient=stats(x),forward=cover(x,p),reverse=cover(x[::-1],p))
    print(d['colors']['both'],d['differences'],d['duplicateAgreements'])
    print(d['counts']);print(d['f103r']['both'])
    store('colors.json',d)
if __name__=='__main__':main()
