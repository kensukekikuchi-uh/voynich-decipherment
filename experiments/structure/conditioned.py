#!/usr/bin/env python3
"""Check whether neighboring line-start choices still vary for the *same* remainder."""
from opener import *
def family(w,fam):
    m=re.match(r'^(d|y|)(ch.*|sh.*)$',w) if fam=='bench' else re.match(r'^(qo|o|y|)([kt].*)$',w)
    return m.groups() if m else ('#','#')
def vertical_fixed_base(ls,fam,group='quire',B=3999):
    # Row positions (including all non-candidate starts), assigned bases and order stay fixed.
    # Reassign the candidates' markers among qualifying positions that have the exact same residue.
    # Any resulting upstream *and* downstream edges are recomputed.
    rng=np.random.default_rng(1231221)
    c=np.array([(ord(l.words[0][0])-97) if l.words[0] else -1 for l in ls],dtype=np.int8)
    rows=co.defaultdict(list);ix=[];starts=co.Counter()
    for i,l in enumerate(ls):
        if not i or not cross(ls[i-1],l) or ls[i-1].par or not ls[i-1].words[0] or not l.words[0]:continue
        label,body=family(l.words[0],fam)
        if body=='#':continue
        ix.append(i);starts[label]+=1
        k=(l.page if group=='page' else (l.quire if group=='quire' else 'all'),l.hand,body)
        rows[k].append(i)
    m=np.tile(c,(B+1,1));movable=[];n_strata=0
    for k,z in rows.items():
        if len(set(c[z]))>1:
            m[1:,z]=rng.permuted(m[1:,z],axis=1);movable.extend(z);n_strata+=1
    def metrics(sub):
        x=m[:,np.asarray(sub)-1];y=m[:,sub]
        d,q,j=3,16,24
        f=((x==d)&(y==q))|((x==q)&(y==j))|((x==j)&(y==d))
        b=((x==q)&(y==d))|((x==j)&(y==q))|((x==d)&(y==j))
        repeat=summary((x==y).sum(1))
        return dict(n=len(sub),repeat=repeat,forward=int(f[0].sum()),backward=int(b[0].sum()),cycle=summary(f.sum(1).astype(float)-b.sum(1)))
    return dict(strata=len(rows),variable=n_strata,labels=starts,all=metrics(ix),movable=metrics(movable))
def echo(ls,fam,group='quire',B=1999):
    rng=np.random.default_rng(57714)
    mid=co.defaultdict(co.Counter);heads=[];ids=co.defaultdict(list)
    for l in ls:
        for i,w in enumerate(l.words):
            if not w:continue
            if 0<i<len(l.words)-1 and l.seps[i-1]==l.seps[i]=='.':
                mid[l.group()][w]+=1
            if i or l.par or not l.seps or l.seps[0]!='.':continue
            label,body=family(w,fam)
            if not label or label=='#':continue
            # Compare in-page body repeats vs original token repeats after exchanging ONLY
            # equal-length first tokens, same prefix, residual head(s), hand, and quire / illustration.
            k=(l.quire if group=='quire' else l.ill,l.hand,label,body[:2] if fam=='bench' else body[:1],len(body))
            ids[k].append(len(heads));heads.append((l,w,body))
    observed=np.zeros((B+1,2));matched=0
    for k,g in ids.items():
        if len(set(heads[z][0].page for z in g))<2 or len(set(heads[z][1] for z in g))<2:continue
        matched+=len(g)
        block=np.array([[(int(mid[heads[i][0].group()][heads[j][1]]>0),int(mid[heads[i][0].group()][heads[j][2]]>0)) for j in g] for i in g])
        z=np.tile(np.arange(len(g)),(B+1,1));z[1:]=rng.permuted(z[1:],axis=1)
        observed+=block[z[0],z].sum(1)
    return dict(n=len(heads),matched=matched,full=summary(observed[:,0]),stripped=summary(observed[:,1]),delta=summary(observed[:,1]-observed[:,0]))
def main():
    result={}
    for s in ('ZL','IT'):
        ls=align(s);r={};result[s]=r
        for group in ['page','quire']:
            for mark in ['d','q','y','qo']:
                rec=erosion(ls,mark,group=group,condition=True)
                r['conditioned_'+group+'_'+mark]=rec
                if rec:print(s,group,mark,rec['openers'],rec['diff'],rec['p_plus'])
        for fam in ['bench','kt']:
            for group in ['page','quire','hand']:
                v=vertical_fixed_base(ls,fam,group);r['fixed_'+fam+'_'+group]=v
                print(s,group,fam,v['movable'])
            for group in ['quire','illustration']:
                e=echo(ls,fam,group);r['echo_'+fam+'_'+group]=e;print(s,'echo',fam,group,e)
        (HERE/'conditioned.json').write_text(json.dumps(result,indent=2)+'\n')
if __name__=='__main__':main()
