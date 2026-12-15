#!/usr/bin/env python3
"""Permutation corrected pair MI and two-state layout instruments. See README."""
from structure import *
from dataclasses import replace

def MI(rows,B=1999,keys=lambda l: l.group(),get=lambda x,y:(x[-1],y[0]),rng=None):
    if len(rows)<3:return {}
    if rng is None:rng=np.random.default_rng(4215)
    ids=co.defaultdict(list)
    a=[];b=[]
    for l,x,y in rows:
        i,j=get(x,y)
        ids[keys(l)].append(len(a));a.append(i);b.append(j)
    xvals,x=np.unique(a,return_inverse=True);yvals,y=np.unique(b,return_inverse=True);nx=len(xvals);ny=len(yvals)
    n=len(x);y=y.astype('int32');x=(x*ny).astype('int32')
    def s(p):
        p=p[p>0]
        return (p*np.log2(p)).sum()
    const=(n*math.log2(n)-s(np.bincount(x//ny))-s(np.bincount(y)))/n
    lut=np.arange(n+1,dtype='float64')/n;lut[1:]*=np.log2(lut[1:]*n)
    obs=lut[np.bincount(x+y)].sum()+const
    null=[];bx=min(100,1000000//n)
    groups=[np.asarray(i) for i in ids.values() if len(i)>1]
    # Independent permutations within page x hand x boundary category. Singletons retained unchanged.
    for start in range(0,B,bx):
        m=min(bx,B-start);target=np.tile(y,(m,1))
        for j in groups:target[:,j]=rng.permuted(target[:,j],axis=1)
        target+=x;target+=np.arange(m,dtype='int32')[:,None]*(nx*ny)
        ns=np.bincount(target.ravel(),minlength=m*nx*ny).reshape(m,nx*ny)
        null.extend(list(lut[ns].sum(1)+const))
    null=np.array(null);mu=np.mean(null);sd=np.std(null,ddof=1)
    return dict(n=n,groups=len(ids),movable=sum(len(j) for j in groups),observed=round(float(obs),6),null=round(float(mu),6),delta=round(float(obs-mu),6),null_95=np.round(np.percentile(null,[2.5,97.5]),6).tolist(),z=round(float((obs-mu)/sd),3) if sd>1e-9 else None,p_plus=round((int((null>=obs-1e-10).sum())+1)/(B+1),6),p_minus=round((int((null<=obs+1e-10).sum())+1)/(B+1),6))
def yqo(rr):
    n=sum(x.endswith('y') for _,x,y in rr); m=len(rr)-n
    a=sum(x.endswith('y') and y.startswith('qo') for _,x,y in rr);b=sum(not x.endswith('y') and y.startswith('qo') for _,x,y in rr)
    return {'qo_after_y':[a,n],'qo_after_other':[b,m],'risk_ratio':round((a*m)/(n*b),4) if n*b>0 else None}
def matched(ls):
    # select one fully adjacent pair from the SAME physical line as every measured wrap, fix one chosen link per line.
    # Compare four boundary types for each eligible wrap; no post-hoc selection on word content.
    pp=co.defaultdict(list)
    for a,b in zip(ls,ls[1:]):
        if not cross(a,b) or not a.words[-1] or not b.words[0]:continue
        w=a.words;v=b.words
        if len(w)<4 or len(v)<4:continue
        valid=[i for i in range(1,len(w)-2) if w[i] and w[i+1] and a.seps[i]=='.']
        if not valid or not (w[-2] and a.seps[-1]=='.' and v[1] and b.seps[0]=='.'):continue
        idx=valid[int(hashlib.sha256((a.page+':'+str(a.no)).encode()).hexdigest(),16)%len(valid)]
        pp['mid'].append((a,w[idx],w[idx+1]))
        pp['before'].append((a,w[-2],w[-1]))
        pp['across'].append((a,w[-1],v[0]))
        pp['after'].append((a,v[0],v[1]))
    return pp
def margin(ls):
    # nonparagraph line starts, nonparagraph line ends, paragraph starts, paragraph ends, drawing before / after, interior
    res=co.defaultdict(list)
    for l in ls:
        for i,w in enumerate(l.words):
            if not w:continue
            if not i:name='par_start' if l.par else 'line_start'
            elif i==len(l.words)-1:name='par_end' if l.end else 'line_end'
            elif l.seps[i]=='|':name='pre_drawing'
            elif l.seps[i-1]=='|':name='post_drawing'
            else:name='interior'
            res[name].append(w)
    return {k:dict(n=len(v),mean_len=round(sum(map(len,v))/len(v),4),end_m=sum(w.endswith('m') for w in v),end_mg=sum(w[-1] in 'mg' for w in v),start_gallows=sum(w[0] in 'fptk' for w in v),start_qo=sum(w.startswith('qo') for w in v),starts=co.Counter(w[0] for w in v),ends=co.Counter(w[-1] for w in v)) for k,v in res.items()}
def main():
    result={}
    for tag,opts in [('ZL',{}),('ZL_split',dict(split=True)),('ZL_compound',dict(compounds=True)),('IT',dict(src='IT')),('VT',dict(src='VT')),('RF',dict(src='RF'))]:
        ls=align(**opts);pp=pairs(ls);rng=np.random.default_rng(15258)
        out={};result[tag]=out
        out['margin']=margin(ls)
        for k in ('within','line','drawing','uncertain','reverse','skip_one','vertical_left','vertical_right','line_RR','line_LL'):
            if k not in pp or (tag!='ZL' and k not in ('within','line','drawing','uncertain')):continue
            rr=pp[k]
            row=out[k]={'MI':MI(rr,1999 if tag=='ZL' else 499,rng=rng),'yqo':yqo(rr)}
            if tag=='ZL' and k in ('within','line','drawing'):
                for h in '12345':
                    g=[t for t in rr if t[0].hand==h]
                    if len(g)>10:row['hand'+h]=MI(g,1999,rng=rng)
            print(tag,k,row['MI'],row['yqo'])
        if tag in ('ZL','IT'):
            out['matched']={k:MI(v,1999,rng=rng) for k,v in matched(ls).items()}
            print('matched',out['matched'])
        if tag=='ZL':
            out['MI2']= {k:MI(pp[k],499,get=lambda x,y:(x[-2:],y[:2]),rng=rng) for k in ('within','line')}
            out['LL_firstfirst']=MI(pp['line_LL'],1999,get=lambda x,y:(x[0],y[0]),rng=rng)
            out['RR_lastlast']=MI(pp['line_RR'],1999,get=lambda x,y:(x[-1],y[-1]),rng=rng)
        (HERE/'boundaries.json').write_text(json.dumps(result,indent=2)+'\n')
if __name__=='__main__':main()
