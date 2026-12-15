#!/usr/bin/env python3
"""Exploratory changed-line orientation and opener tests. No biological/semantic assignment."""
from boundaries import *
import difflib, itertools, os, zipfile, subprocess,io
DATA=Path(os.environ.get('VM_CONTROLS',str(HERE/'.controls')))
REF='956a7c4fc39981f4d116fa3f4edfccce6d065571'
FINGERPRINT='309c04f9df8467d727a45b0389f8c11bec0a586494435e0cd326506d119b2f32'
def digest(data):
    h=hashlib.sha256()
    for name,buf in sorted(data.items()):
        h.update(name.encode()+bytes([0])+hashlib.sha256(buf).digest())
    return h.hexdigest()
def ensuredata():
    # Box coordinates are JSON even though the suffix is .js. Never execute them.
    present={f.name:f.read_bytes() for ext in ('f*.js','*.tess') for f in DATA.glob(ext)}
    if digest(present)==FINGERPRINT:return
    if present:raise ValueError('Unexpected controls in VM_CONTROLS. Select a fresh directory.')
    url='https://codeload.github.com/lrozanova/voynich-units/zip/'
    b=subprocess.check_output(['curl','-fsSL','--retry','2','--max-time','150',url+REF])
    z=zipfile.ZipFile(io.BytesIO(b))
    if z.comment.decode()!=REF:raise ValueError('Wrong control revision')
    data={}
    for s in z.namelist():
        if (s.endswith('.js') and 'voynichese_boxes/' in s) or (s.endswith('.tess') and ('latin/caesar.' in s or 'herbal/pliny_the' in s)):
            data[Path(s).name]=z.read(s)
    if digest(data)!=FINGERPRINT:raise ValueError('Wrong control data')
    DATA.mkdir(exist_ok=True,parents=True)
    for name,buf in data.items():
        with (DATA/name).open('xb') as f:f.write(buf)
def geom():
    ensuredata();output={};sums=co.Counter()
    for pg,gl in groupby(align('VT'),key=lambda l:l.page):
        ls=list(gl);f=DATA/(pg+'.js')
        if not f.exists():continue
        vals,box=json.loads(f.read_text());tgt=[vals[v][0] for v,x,y,w,h in box];src=[tok for l in ls for tok in l.words]
        seq=difflib.SequenceMatcher(a=src,b=tgt,autojunk=False);ids={i+j:k+j for i,k,n in seq.get_matching_blocks() for j in range(n)}
        sums['positions']+=len(src);sums['matched']+=len(ids);sums['pages']+=1
        wi=np.median([w/len(vals[v][0]) for v,x,y,w,h in box if len(vals[v][0])>1]);i=0
        for l in ls:
            if i in ids:
                idx=ids[i];v,x,y,w,h=box[idx];output[(pg,l.no)]=(vals[v][0],x,y,w,h,float(wi))
            i+=len(l.words)
    return output,sums
def summary(v,nperm=1999):
    obs=float(v[0]);null=v[1:];mu=float(np.nanmean(null));sd=float(np.nanstd(null,ddof=1))
    return dict(obs=round(obs,6),mu=round(mu,6),z=round((obs-mu)/sd,4) if sd>1e-9 else None,p2=round(float(((np.abs(null-mu)>=abs(obs-mu)-1e-12).sum()+1)/(len(null)+1)),6),lo_hi=np.round(np.nanpercentile(null,[2.5,97.5]),6).tolist())
def vertical(ls,pos=0,lag=1,mode='page',boxes=None,nperm=1999,initial=True):
    good=[(i,l) for i,l in enumerate(ls) if not l.par and len(l.words)>=(pos+1 if pos>=0 else -pos) and l.words[pos]]
    gg={};pcount=0
    for i,l in enumerate(ls):
        if i==0 or not cross(ls[i-1],l):pcount+=1
        gg[i]=pcount
    inds={i:j for j,(i,l) in enumerate(good)}
    adj=[(inds[i],inds[i+lag]) for i,l in good if i+lag in inds and gg[i]==gg[i+lag]]
    xx,yy=np.asarray(adj).T
    # For out-of-paragraph-head rows, shuffle entire read-outs, not independent edges.
    groups=co.defaultdict(list)
    for j,(i,l) in enumerate(good):
        k=(l.page,l.hand,l.end) if mode=='page' else (l.page,l.hand,gg[i])
        groups[k].append(j)
    tags=[l.words[pos][0 if initial else -1] for i,l in good]
    c=np.asarray([ord(a)-97 for a in tags],dtype='int8')
    rng=np.random.default_rng(419987);mat=np.tile(c,(nperm+1,1))
    for ids in groups.values():mat[1:,ids]=rng.permuted(mat[1:,ids],axis=1)
    X=mat[:,xx];Y=mat[:,yy]
    out=dict(n=len(adj),repeat=summary((X==Y).mean(1)))
    def cycle(X,Y,raw=False):
        d,q,y=3,16,24
        f=((X==d)&(Y==q))|((X==q)&(Y==y))|((X==y)&(Y==d))
        b=((X==q)&(Y==d))|((X==y)&(Y==q))|((X==d)&(Y==y))
        num=f.sum(1);tot=num+b.sum(1)
        if raw:return num/np.maximum(tot,1)
        heads=co.Counter(chr(a+97)+chr(b+97) for a,b in zip(X[0],Y[0]))
        return dict(forward=int(num[0]),total=int(tot[0]),counts={a:heads[a] for a in ['dq','qy','yd','qd','yq','dy']},share=summary(num/np.maximum(tot,1)),signed=summary((num*2.-tot)/X.shape[1]))
    out['cycle']=cycle(X,Y)
    out['qq']=summary(((X==16)&(Y==16)).sum(1))
    if boxes is not None:
        dist=[];vv=[]
        for j,k in adj:
            a=good[j][1];b=good[k][1];g=boxes.get((a.page,a.no));h=boxes.get((b.page,b.no))
            if g is None or h is None or g[0][0]!=a.words[0][0] or h[0][0]!=b.words[0][0]:dist.append(np.inf);vv.append(np.inf);continue
            dist.append(abs(g[1]-h[1])/g[-1]);vv.append((h[2]+h[4]/2-g[2]-g[4]/2)/g[-1])
        d=np.array(dist);v=np.asarray(vv);ok=np.isfinite(d)&(v>0)&(v<12)
        out['geo_n']=int(ok.sum());out['geo_quartiles_glyphs']=np.round(np.percentile(d[ok],[25,50,75,90]),3).tolist()
        for k,z in [('aligned',d<=1),('offset',d>1),('far',d>3)]:
            z=z&ok;a=X[:,z];b=Y[:,z]
            out[k]=dict(n=int(z.sum()),repeat=summary((a==b).mean(1)),cycle=cycle(a,b))
        z=ok&(d<=1);w=ok&(d>1)
        out['diff_align_offset_raw']=summary(cycle(X[:,z],Y[:,z],1)-cycle(X[:,w],Y[:,w],1))
    return out
def class11(w):
    d={'q':'Q','s':'S','o':'O','i':'O','a':'A','k':'K','t':'K','p':'K','f':'K','K':'C','T':'C','P':'C','F':'C','C':'C','S':'C','e':'E','d':'D','y':'Y','l':'L','r':'L','m':'L','n':'N','g':'N'}
    w=re.sub('i+n','n',w)
    return ''.join(d.get(z,'?') for z in w)
def compact():
    ls=read(compounds=True);pp=pairs(ls);result={}
    for name in ('line','within','drawing'):
        rr=[(l,class11(x),class11(y)) for l,x,y in pp[name] if '?' not in (class11(x)[-1],class11(y)[0])]
        result[name]={'all':MI(rr,1999)}
        for h in '12345':
            r=[(l,x,y) for l,x,y in rr if l.hand==h]
            if len(r)>10:result[name][h]=MI(r,999)
    return result
def main():
    geo,counts=geom();out={'mapped':counts}
    for s in ('ZL','IT','VT','RF'):
        ls=align(s);res={};out[s]=res
        for mode in (['page','paragraph'] if s in ('ZL','IT') else ['page']):
            for pos,lag,initial in ([(0,1,True),(0,2,True),(0,3,True),(1,1,True),(-1,1,False)] if mode=='page' and s in ('ZL','IT') else [(0,1,True)]):
                x=vertical(ls,pos,lag,mode,geo if pos==0 and lag==1 else None,1999,initial)
                tag=f'{mode}_pos{pos}_lag{lag}'
                print(s,tag,x['n'],x['repeat'],x['cycle']['share'])
                res[tag]=x
    out['class11']=compact()
    (HERE/'positional.json').write_text(json.dumps(out,indent=2)+'\n')
if __name__=='__main__':main()
