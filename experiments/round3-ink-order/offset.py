#!/usr/bin/env python3
"""Can a whole mirrored leaf silhouette transfer to a visible/processed photo
of f26r? A negative here does NOT rule out a small partial contact transfer.
This exploratory broad template is not a pixel segmentation of Davis's offset.
The Lazarus Project and The Chester F. Carlson Center for Imaging Science at
Rochester Institute of Technology. See README.md."""
from verso import *
LAZ26='https://drive.usercontent.google.com/download?id=1ASjKW1ChHmYjXslaMv1f8vxGtWg5uCGn&export=download'
SHA26='b25f53a0e04e70a01aa1870799e7bb6e48b85bce628c1694c324a8625c48f6ec'
def load26():
    p=fetch(CACHE/'26r-mnf.jpg',LAZ26,SHA26,24000000)
    with Image.open(p) as f:
        assert f.size==(6132,8176) and f.getexif().get(274)==1
        f.draft('RGB',(3066,4088))
        b=np.asarray(f)
    assert b.shape==(4088,3066,3)
    return native('f26r'),b

def onblocks(B,M,sz):
    y,x=np.indices(sz)
    G=M@np.stack([(x*8+3.5).ravel(),(y*8+3.5).ravel(),np.ones(x.size)])
    return np.stack([nd.map_coordinates(c.astype('f'),(G[1],G[0]),order=1,mode='constant').reshape(sz)
                     for c in B.transpose(2,0,1)])
def check(Y,W,M):
    even=(np.indices(W.shape)[0]//50%2==0)
    trials=[]
    for i,K in enumerate(Y):
        Z=normav(K,W,1.1)-normav(K,W,12)
        scores=corrgrid(Z,W*even,M);idx=np.unravel_index(abs(scores).argmax(),scores.shape)
        sg=float(np.sign(scores[idx]));v=sg*corrgrid(Z,W*~even,M)[idx]
        trials.append(dict(channel='RGB'[i],sign=sg,dx=(int(idx[1])-20)*8,dy=(int(idx[0])-20)*8,
                        train=r(abs(scores[idx])),test=r(v)))
    return max(trials,key=lambda l:l['train'])
def main():
    src=['f26r','f26v','f25v','f93v']
    photographs(src)
    a,b=load26();q,A,B,tr,te,M=reg(a,b)
    e=errs(M,te);V=channels(a);_,W=pale(a);F=onblocks(b,M,W.shape)
    rb,guard0=relation(a,native('f26v'))
    print('reverse baseline',rb)
    notback=1-nd.maximum_filter(guard0,size=11)
    print('excluded',np.mean(notback<1))
    tests={}
    for tag in ('f26v','f25v','f93v'):
        v=native(tag)
        for mirrored in (True,False):
            name=tag+('_mirrored' if mirrored else '_as_is')
            m=backmask(v if mirrored else v[:,::-1],W.shape)
            out={}
            for method,Z in [('visible',V),('processed',F)]:
                out[method]=check(Z,W,m)
                if tag!='f26v':out[method+'_no_reverse']=check(Z,W*notback,m)
            tests[name]=out
            print(name,out,flush=True)
    result=dict(source=LAZ26,sha256=SHA26,transform=np.round(M,10).tolist(),fit_n=len(tr),check_n=len(te),
                check_median_error_px=r(np.median(e)),check_p90_error_px=r(np.quantile(e,.9)),
                median_corr=r(np.median(te[:,4])),reverse_exclusion_fraction=r(np.mean(notback<1)),tests=tests)
    (ROOT/'offset.json').write_text(json.dumps(result,indent=1,allow_nan=False)+'\n')
if __name__=='__main__':main()

