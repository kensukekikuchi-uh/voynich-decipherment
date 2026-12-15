#!/usr/bin/env python3
"""Target f79r.44.w1. No synthetic pictures; linear control (mask dot product).
See TAIL-PLAN.md. Numerical outputs contain no masks or page transcriptions."""
from field import *
TRAIN='f75r f75v f76r f76v f77v f78v f80r f81r f82r f83r f84r'.split()
TEST='f79r'
def masks(pg,z,letters,valid):
    a=np.load(io.BytesIO(z.read(f'glyph-map/masks/{pg}.npz')),allow_pickle=False)
    word,images,idx,x,y,img=[a[k] for k in ('words','images','word','x','y','image')]
    letter=a['letter'];which=int(np.where(images==pg)[0][0])
    good=(img==which)&(letter>=0)&(idx>=0)
    k,ix,iy=idx[good],x[good],y[good]
    order=k.argsort(kind='stable');k=k[order];ix=ix[order];iy=iy[order];j=letter[good][order]
    for i,name in enumerate(word):
        name=str(name);ref=letters.get(name)
        if not ref or name.split('.w')[0] not in valid:continue
        n,l=ref
        if pg==TEST and int(name.split('.')[1])>=44:continue
        a1,a2=k.searchsorted([i,i+1]);last=(j[a1:a2]==n-1)
        if not last.any():continue
        X=ix[a1:a2][last];Y=iy[a1:a2][last];top=int(Y.min())
        Y=Y-top;above=Y<24
        left,right=map(int,[X[above].min(),X[above].max()])
        if not 18<=right-left+1<=40 or len(np.unique(Y[above]))<16:continue
        center=(left+right+1)//2
        X=X-center+32
        ok=(X>=0)&(X<64)&(Y<52)
        M=np.zeros((52,64),dtype='f');M[Y[ok],X[ok]]=1.
        yield dict(id=name,letter=l,x=center,y=top,mask=M)
def extract():
    with zipfile.ZipFile(MAP) as z:
        valid=parse(transfile('ZL3b-n.txt'))
        d={}
        for w in table(z,'words'):
            pg=w['image'];s=w['reading'].replace(' ','')
            if not s or not w['letters'].isdigit() or not (pg in TRAIN or pg==TEST):continue
            if s[-1] in ('ynr' if pg==TEST else 'y'):d[w['word_id']]=(int(w['letters']),s[-1])
        tr=sum((list(masks(p,z,d,valid)) for p in TRAIN),[])
        te=list(masks(TEST,z,d,valid))
    return tr,te
def query(X):
    return X[:24,14:50].ravel().astype(float)
def build_key(train):
    P=np.array([query(d['mask']) for d in train])
    P/=np.maximum(np.linalg.norm(P,axis=1,keepdims=True),1.)
    T=np.array([d['mask'][35:52,12:52] for d in train],dtype='d')
    def make(q):
        x=query(q)
        scores=P@(x/max(np.linalg.norm(x),1.))
        best=np.argsort(-scores,kind='stable')[:40]
        m=T[best].mean(0)
        kernel=np.zeros((17,64))
        kernel[:,12:52]=m
        kernel[:,:40]-=.5*m;kernel[:,24:64]-=.5*m
        kernel/=m.sum()
        assert np.isclose(kernel.sum(),0.)
        return kernel,dict(mean_upper_similarity=r(scores[best].mean()),max_similarity=r(scores[best].max()),
                           median_tail_ink_area_px=r(np.median(T[best].sum((1,2)))),mean_area=r(m.sum()),
                           support_with_any_lower_ink=int((T[best].sum((1,2))>0).sum()))
    return make
def quant(Z):
    return dict(n=len(Z),q05=r(np.quantile(Z,.05)),median=r(np.median(Z)),q95=r(np.quantile(Z,.95)),
                mean=r(np.mean(Z)),min=r(np.min(Z)),max=r(np.max(Z)))
def patch(g,x,y):return g[y:y+52,x-32:x+32]
def score(ker,g,x,y):
    # Weights sum to zero. Positive when the projected path is darker than both sides.
    return float((-ker*patch(g,x,y)[35:52]).sum())
def analyze():
    photographs([TEST]);tr,te=extract();K=build_key(tr)
    g=native(TEST)[:,:,1].astype('d')
    cx,cy=558,3042;q=patch(g,cx,cy)<127
    ker,sim=K(q);point=score(ker,g,cx,cy)
    ctl={x:r(score(ker,g,x,cy)) for x in range(478,743,8) if abs(x-cx)>30}
    V=np.array(list(ctl.values()));cut=np.quantile(V,.95)
    tests=co.defaultdict(list);local=co.defaultdict(list);masks0=[];scope=[]
    for d in te:
        x,y=d['x'],d['y'];p=patch(g,x,y)
        if p.shape!=(52,64):continue
        label='y' if d['letter']=='y' else 'nr';scope.append(d)
        tests[label].append(score(ker,g,x,y))
        matched,_=K(d['mask']);local[label].append(score(matched,g,x,y))
        if label=='y':masks0.append(d['mask'][35:52])
    def check(U):
        yy=np.asarray(U['y']);nn=np.asarray(U['nr']);diff=yy[:,None]-nn
        return dict(y=quant(yy),nr=quant(nn),auc_y_vs_nr=r(np.mean(diff>0)+.5*np.mean(diff==0)),
                    y_above_cutoff=r(np.mean(yy>cut)),nr_above_cutoff=r(np.mean(nn>cut)))
    clean=np.einsum('ijk,jk->i',np.asarray(masks0,dtype='d'),ker)*70.
    controls={}
    for alpha in [0.,.15,.3,.5,1.]:
        scores=V[None,:]+alpha*clean[:,None]
        controls[str(alpha)]=dict(positions=len(V),templates=len(clean),above_cutoff=r(np.mean(scores>cut)),median=r(np.median(scores)))
    meta=dict(train_n=len(tr),train_pages=TRAIN,test_n=len(scope),test_page=TEST,anchor=[cx,cy],
            training_neighbors=sim,target=r(point),bank_controls=ctl,bank=quant(V),controls_ge_target=int((V>=point).sum()),
            above_cutoff=bool(point>cut),sensitivity={str(i):r(score(ker,g,cx+i,cy)) for i in range(-4,5)},
            same_template_test=check(tests),per_query_template_test=check(local),
            linear_contrast_injection=controls)
    print(json.dumps({k:v for k,v in meta.items() if k!='bank_controls'},ensure_ascii=False))
    (ROOT/'tail.json').write_text(json.dumps(meta,indent=1,allow_nan=False)+'\n')
if __name__=='__main__':analyze()

