#!/usr/bin/env python3
"""Do the two spellings q+oX vs oX vary with the previous ending at matched positions?
No assumption of a separate sign, null, phonological rule or word meaning."""
from positional import *
def canonical(w):return w[1:] if w.startswith('qo') and len(w)>2 else w
@dataclass(frozen=True)
class Q:
    l:Line; body:str; marker:bool; i:int; u:str; v:str; z:str
    def main(self):return self.l.page,self.l.hand,self.body
def rows(ls):
    out=[]
    for l in ls:
        for i in range(2,len(l.words)-1):
            u,v,w,z=l.words[i-2:i+2]
            if not all((u,v,w,z)) or l.seps[i-2:i+1]!=('.','.','.'):continue
            if not re.fullmatch('q?o.+',w):continue
            out.append(Q(l,canonical(w),w[0]=='q',i,u,v,z))
    return out
def odds(rs,slot=None,B=3999):
    # Conditional permutation: every stratum retains count of Y and count of Q exactly.
    # Only strata with variation in both variables are informative.
    g=co.defaultdict(list);rng=np.random.default_rng(884005)
    for r in rs:g[r.main()+(() if slot is None else slot(r))].append(r)
    blocks=co.defaultdict(lambda:np.zeros(4));raw=np.zeros(4);obs=0;expected=0.;null=np.zeros(B)
    nr=0;ns=0;apps=0
    for key,v in g.items():
        n=len(v)
        q=sum(r.marker for r in v);y=sum(r.v.endswith('y') for r in v)
        if q in (0,n):continue
        apps+=n
        if y in (0,n):continue
        a=sum(r.marker and r.v.endswith('y') for r in v);b=y-a;c=q-a;d=n-a-b-c
        raw+=[a,b,c,d];obs+=a;expected+=q*y/n
        # For fixed numbers of q and y, their overlap is hypergeometric.
        null+=rng.hypergeometric(q,n-q,y,size=B)
        blocks[v[0].l.folio]+=[a*d/n,b*c/n,a-q*y/n,n]
        ns+=1;nr+=n
    if not blocks:return {'groups':len(g),'n':0}
    test=(int((null>=obs).sum())+1)/(B+1)
    a,b,c,d=raw;z=np.stack(list(blocks.values()));u=z.sum(0)
    sample=z[rng.integers(len(z),size=(4000,len(z)))].sum(1)
    ci=np.round(np.percentile(sample[sample[:,1]>0,0]/sample[sample[:,1]>0,1],[2.5,97.5]),3).tolist()
    return dict(groups=len(g),varied_markers=apps,informative_strata=ns,n=nr,folios=len(blocks),
                qo_after_y=[int(a),int(a+b)],qo_after_other=[int(c),int(c+d)],expected_overlap=round(float(expected),2),
                common_OR=round(float(u[0]/u[1]),4) if u[1] else None,CI_folio=ci,
                p_plus=round(float(test),6),positive_folios=int((z[:,2]>0).sum()))
def extras(rs,B=999):
    # Assess residual signal in neighbors other than the immediately preceding ending.
    # Features do not change when q labels are permuted: for all oX forms only,
    # use the corresponding stripped neighbor for each feature.
    g=co.defaultdict(list)
    for r in rs:g[r.main()+(r.v[-1],)].append(r)
    a=[r for v in g.values() if len({r.marker for r in v})>1 for r in v]
    rng=np.random.default_rng(7806);res={}
    features={'prev_last':lambda t:t.v[-1],
              'prev_penultimate':lambda t:canonical(t.v)[-2:-1] or '#',
              'prev_first':lambda t:canonical(t.v)[0],
              'prev2_last':lambda t:t.u[-1],
              'next_first':lambda t:canonical(t.z)[0],
              'next_last':lambda t:t.z[-1],
              'next_pair':lambda t:canonical(t.z)[0]+t.z[-1]}
    data={k:[(r,str(int(r.marker)),f(r)) for r in a] for k,f in features.items()}
    for k,v in data.items():
        res[k]=MI(v,B=B,keys=lambda r:r.main()+(r.v[-1],),get=lambda x,y:(x,y),rng=rng)
    return res
def collision(rs):
    g=co.defaultdict(list)
    for r in rs:g[r.main()+(r.v,)].append(r)
    conflicts=[v for v in g.values() if len(set(r.marker for r in v))>1]
    return dict(groups=len(g),variable=len(conflicts),cases=sum(len(v) for v in conflicts),
                same_line_groups=sum(1 for v in conflicts if len(set(r.l.no for r in v))==1))
def test(ls):
    z=rows(ls);out={'eligible':len(z),'collision':collision(z)}
    for mode,slot in [('any',None),('same_index',lambda r:(r.i,)),('same_line',lambda r:(r.l.no,)),
                      ('same_index_and_size',lambda r:(r.i,len(r.l.words)))]:
        out[mode]=odds(z,slot)
    out['hand']={h:odds([r for r in z if r.l.hand==h]) for h in '12345'}
    out['residual']=extras(z)
    return out
def main():
    data={}
    for s in ('ZL','IT','RF','VT','ZL_split'):
        ls=align(s) if s!='ZL_split' else align(split=True)
        r=test(ls);data[s]=r
        print(s,r['eligible'],r['collision'],flush=True)
        for k in ('any','same_index','same_line','same_index_and_size'):print(k,r[k])
        print('residual',[(k,a['n'],a['delta'],a['p_plus']) for k,a in r['residual'].items()])
        (HERE/'q_context.json').write_text(json.dumps(data,indent=2)+'\n')
if __name__=='__main__':main()
