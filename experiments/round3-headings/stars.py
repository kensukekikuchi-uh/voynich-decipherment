"""Auxiliary contrast: does a p/t pair of initial types encode the color split of marginal stars?
Photographs: Yale University Library. Raw pixels not redistributed.
"""
from context import *
import os
from scipy import ndimage
def positions(D):
    v=D/'ZL3b-n.txt';a,_,_=vms(v);fit,test,s=assign(a['Q20'],'Q20')
    strict={r.key:(name,r.words[0][:1])for name,rs in [('fit',fit),('test',test)]for r in rs if len(r.words)>=15}
    g=getgroups();targets=set(k for k,v in g.items()if v['bifolium']in s['groups'])
    marks=[];prev=None;serial=0;lines=check(v,IVTFF['ZL3b-n.txt']).read_text('latin1').splitlines()
    for line in lines:
        if line.startswith('#')and re.search(r'\bstar\b',line,re.I):serial+=1;prev=line;continue
        m=re.fullmatch(r'<(f[0-9]+[rv]\.[0-9]+),.(P.)>\s*(.*)',line)
        if line.startswith('<f')and not m:prev=None
        if not m:continue
        loc=m[1];pg=loc.split('.')[0]
        if pg in targets and prev and prev.startswith('# Light star,') and 'dotted?'not in prev:
            label=s['groups'][g[pg]['bifolium']]
            kind,initial=strict.get(loc,(label,''))
            assert label==kind
            marks.append(dict(loc=loc,serial=serial,page=pg,label=label,initial=initial if initial in ('p','t')else 'other',eligible=loc in strict,
                              dot=int('dotted'in prev),red=None))
        prev=None
    return marks
def read_red(marks,photo_dir):
    data=open_data('margins.json.gz');pinned=open_data('clearance.json.gz')['pages']
    for pg,rows in data.items():
        rs=[r for r in marks if r['page']==pg]
        if not rs:continue
        raw=np.asarray(Image.open(check(photo_dir/(pg+'.jpg'),pinned[pg]['sha256'])))
        byid={r['loc']:r for r in rows}
        for z in rs:
            r=byid.get(z['loc'])
            if r is None:continue
            x=r['x1']or r['extent1'];h=r['h'];y=r['y']
            left=max(0,round(x-7.5*h));right=min(raw.shape[1],round(x-.6*h));u=max(0,round(y-2.7*h));d=min(raw.shape[0],round(y+2.7*h))
            if right-left<.8*h or d-u<.8*h:continue
            f=raw[u:d,left:right].astype('int16');a,b=f[...,0],f[...,1]
            cc,n=ndimage.label(((a-b)>34)&(a>1.36*(b+1))&(b<145),np.ones((3,3)))
            mx=int(np.bincount(cc.ravel())[1:].max(initial=0))
            z.update(red=int(mx>=.11*h*h),max_color_patch_h2=round(mx/(h*h),5))
    return marks
def quality(rows):
    a=Counter((r['dot'],r['red'])for r in rows)
    return dict(dotted_red=a[1,1],dotted_no_red=a[1,0],plain_red=a[0,1],plain_no_red=a[0,0],missing=a[0,None]+a[1,None])
def test(rows,cue,seed):
    use=[r for r in rows if r['eligible']and r['initial']in ('p','t')and r[cue]!=None]
    a=Counter((x['initial'],x[cue])for x in use)
    B=50000;rng=np.random.default_rng(seed);draws=np.zeros(B);value=0.;npage=0;vpage=0;meta={}
    for pg in sorted(set(x['page']for x in rows)):
        rs=[r for r in rows if r['page']==pg and r[cue]!=None]
        idx=[i for i,r in enumerate(rs)if r['eligible']and r['initial']in ('p','t')]
        if not idx:continue
        x=np.array([rs[i]['initial']=='p'for i in idx],float);y=np.array([r[cue]for r in rs],float)
        seq=np.array([np.roll(y,i)[idx]for i in range(len(y))]);b=(seq-seq.mean(1,keepdims=True))@(x-x.mean())
        value+=b[0];draws+=b[rng.integers(0,len(b),size=B)]
        npage+=1;vpage+=int(np.ptp(b)>1.e-8)
        meta[pg]=dict(n=len(idx),score=float(b[0]),informative=bool(np.ptp(b)>1.e-8))
    return dict(n=len(use),p_dot=a['p',1],p_plain=a['p',0],t_dot=a['t',1],t_plain=a['t',0],pages=npage,informative=vpage,
                correct_max=max(a['p',1]+a['t',0],a['p',0]+a['t',1]),constant=max(a['p',1]+a['p',0],a['t',0]+a['t',1]),
                score=float(value),rotations=B,p_abs=(1+int((np.abs(draws)>=abs(value)-1.e-10).sum()))/(B+1),by_page=meta)
def adjacency(rows,cue):
    # Descriptive post hoc control: literal neighbors in the ZL star-annotation order only.
    # Do not bridge missing red measurements, omitted stars or page turns.
    out={}
    for pg in sorted({r['page']for r in rows}):
        rs=[r for r in rows if r['page']==pg and r[cue]!=None]
        edges=[(a,b)for a,b in zip(rs,rs[1:])if b['serial']==a['serial']+1]
        n=len(rs);k=sum(r[cue]for r in rs)
        out[pg]=dict(stars=n,positive=k,pairs=len(edges),alternations=sum(a[cue]!=b[cue]for a,b in edges),
                shuffled_mean=len(edges)*2*k*(n-k)/(n*(n-1)) if n>1 else 0)
    fields=['stars','positive','pairs','alternations','shuffled_mean']
    return {field:sum(v[field]for v in out.values())for field in fields}|{'by_page':out}
def stats(rows):
    out={}
    for k,subset in [('f107r',[r for r in rows if r['page']=='f107r']),('without_f107r',[r for r in rows if r['page']!='f107r']),('all',rows)]:out[k]=quality(subset)
    for label in ('fit','test'):
        ss=[r for r in rows if r['label']==label]
        out[label]={key:test(ss,key,415)for key in ('dot','red')}
        print(label,{k:{a:b for a,b in v.items()if a!='by_page'}for k,v in out[label].items()})
    out['adjacent']={cue:adjacency(rows,cue)for cue in ('dot','red')}
    print('adjacent',{k:{x:v for x,v in vals.items()if x!='by_page'}for k,vals in out['adjacent'].items()})
    print(out['f107r'],out['without_f107r'])
    return out
if __name__=='__main__':
    marks=read_red(positions(Path(sys.argv[1])),Path(os.environ['VM_INK'])/'raw')
    write(HOME/'stars.json',dict(results=stats(marks),measurements=marks))
