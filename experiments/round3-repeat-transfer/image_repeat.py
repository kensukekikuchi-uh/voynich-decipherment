"""Hold fourth arc out. Neither manual-index geometry nor model tunings see its scores.
Data: public Yale IIIF; no manuscript images in bundle. See PLAN.md and README."""
from pathlib import Path
from PIL import Image,ImageDraw
from scipy.ndimage import gaussian_filter,shift,label,find_objects
from scipy.optimize import linear_sum_assignment
import numpy as np
from itertools import product
from argparse import ArgumentParser
import json,math,hashlib
HERE=Path(__file__).resolve().parent
H='69073530ff46dfee2924d6baa0e148c6ee61750b36ae7c5f2894825e0cbb7e5f'
S='https://collections.library.yale.edu/iiif/2/1006187/650,165,2100,2550/1850,/0/default.jpg'
TRAIN=np.array(json.loads((HERE/'training.json').read_text())['training_angles'])
PARAM=[(10,8),(12,12),(15,8),(18,12),(20,16),(24,16)]
STYLES=['square','uniform']
SHIFTS=[(0,0),(-2,0),(2,0),(0,-1),(0,1),(-2,-1),(2,1)]
CYCLIC=np.array([[(i+a)%17 for i in range(17)] for a in range(17)]+[[(a-i)%17 for i in range(17)] for a in range(17)])
def polar(file,a,b):
    p=Path(file)
    assert hashlib.sha256(p.read_bytes()).hexdigest()==H
    im=np.asarray(Image.open(p).convert('L'),dtype='f');h,w=im.shape
    th=np.deg2rad(np.arange(round((b-a)*5))/5+a)
    r=np.arange(750,903)[::-1]
    X=np.rint(960+.984*r[:,None]*np.sin(th)).astype(int)
    Y=np.rint(1132-r[:,None]*np.cos(th)).astype(int)
    use=(X>=0)&(X<w)&(Y>=0)&(Y<h)
    pano=np.full(X.shape,235,dtype='f')
    pano[use]=im[Y[use],X[use]]
    return pano
def cut_centers(centers,a,pano,margin=1.0):
    rad=[(centers[0]-.5*(centers[1]-centers[0]))]+list((centers[:-1]+centers[1:])/2)+[centers[-1]+.5*(centers[-1]-centers[-2])]
    nxt=[max(0,min(pano.shape[1],round((t-a)*5))) for t in rad]
    return [pano[:,max(0,i-round(margin)):min(pano.shape[1],j+round(margin))] for i,j in zip(nxt,nxt[1:])]
def prep(a,threshold,minarea,mode):
    ink=gaussian_filter(a,7)-gaussian_filter(a,.6)
    bb=ink>threshold
    lab,n=label(bb,np.ones((3,3),dtype='u1'))
    sizes=np.bincount(lab.ravel())
    good=np.zeros_like(bb)
    for i,(y,x) in enumerate(find_objects(lab),1):
        if sizes[i]<minarea or y.stop-y.start<3 or x.stop-x.start<2:continue
        if y.stop-y.start<=4 and x.stop-x.start>=a.shape[1]*.8:continue # horizontal ruling
        if float((y.start+y.stop)/2) <12 or float((y.start+y.stop)/2)>a.shape[0]-13:continue
        good |= (lab==i)
    if not good.any():return (np.zeros((48,24),dtype='f'),0,0,0)
    v,u=np.nonzero(good)
    dd=ink[min(v):max(v)+1,min(u):max(u)+1]*good[min(v):max(v)+1,min(u):max(u)+1]
    dd=np.maximum(dd,0)
    H,W=dd.shape
    pr=(Image.fromarray(np.rint(dd/dd.max()*255).astype('u1')))
    if mode=='square':
        ar=np.asarray(pr.resize((24,48),Image.Resampling.BILINEAR),dtype='f')/255
    elif mode=='uniform':
        scale=min(23/W,45/H);r=max(1,round(H*scale));c=max(1,round(W*scale))
        d=np.asarray(pr.resize((c,r),Image.Resampling.BILINEAR),dtype='f')/255
        ar=np.zeros((48,24),dtype='f');y=(48-r)//2;x=(24-c)//2;ar[y:y+r,x:x+c]=d
    else:raise ValueError(mode)
    return ar,len(v),H,W
def norms(vector):return np.sqrt(np.sum(vector**2,axis=(-1,-2)))
def score(a,b):
    # Optimize a small translation uniformly for every pair. blank/blank is
    # non-informative and cannot produce a positive score.
    A=np.array([v[0] for v in a]);B=np.array([v[0] for v in b]);cols=[]
    u=np.maximum(norms(B),.01)
    for j,r in enumerate(A):
        z=np.array([shift(r,t,order=1,prefilter=False) for t in SHIFTS])
        dot=(z[:,None]*B[None,:]).sum(axis=(2,3))
        cos=(dot/(np.maximum(norms(z),.01)[:,None]*u[None,:])).max(axis=0)
        cols.append(cos)
    return np.array(cols)
def test_train(file):
    group=[]
    for vec in TRAIN:
        a=vec[0]-3;b=vec[-1]+4
        group.append(cut_centers(vec,a,polar(file,a,b)))
    runs=[]
    for p,style in product(PARAM,STYLES):
        stage=[[prep(x,*p,style) for x in r] for r in group]
        if any(v[1]==0 for r in stage for v in r):continue
        stats=[]
        for h in range(3):
            S=np.mean([score(stage[h],b) for i,b in enumerate(stage) if i!=h],axis=0)
            ranks=(S>=np.diag(S)[:,None]).sum(axis=1)
            stats.append(dict(idx=h+1,top1=int((ranks==1).sum()),top3=int((ranks<=3).sum()),
                mean_true=float(np.diag(S).mean()),mean_rival=float(((S.sum(axis=1)-np.diag(S))/16).mean())))
        runs.append(dict(p=p,style=style,stats=stats))
    runs.sort(key=lambda o:(-sum(z['top1'] for z in o['stats']),-sum(z['top3'] for z in o['stats']),
                       -sum(z['mean_true']-z['mean_rival'] for z in o['stats']),o['p'],o['style']))
    pri=runs[0]
    # Predetermined start from a training-only relative curve; do not normalize
    # using the positions of letter strokes in the target.
    newstart=TRAIN[2,0]+((TRAIN[2,0]-TRAIN[1,0])+(360+TRAIN[0,0]-TRAIN[2,0])/2)/2
    rel=np.median((TRAIN-TRAIN[:,0,None])/np.array([TRAIN[1,0]-TRAIN[0,0],TRAIN[2,0]-TRAIN[1,0],
                   (360+TRAIN[0,0]-TRAIN[2,0])/2])[:,None],axis=0)
    loc=(newstart+(TRAIN[0,0]+360-newstart)*rel).tolist()
    out=dict(training_trials=runs,primary=pri,angles_blind=loc,
        note='Only first 3 runs are scored in this file. Positions are indexed as 1–17; no glyph identity read from gradients.')
    (HERE/'train-summary.json').write_text(json.dumps(out,indent=2,sort_keys=True)+'\n')
    return pri,group,loc
def image_out(stage,target,frames,write):
    im=Image.new('L',(17*26,4*50),235)
    for i,r in enumerate([*stage,target]):
        for j,x in enumerate(r):
            p=Image.fromarray(np.rint(x[0]*220).astype('u1'))
            im.paste(p,(j*26,i*50))
    im.save(write)
def summarize_matrix(S,rng):
    my=np.diag(S)
    ranks=(S>=my[:,None]-1e-9).sum(axis=1)
    s=[float(S[np.arange(17),p].mean()) for p in CYCLIC]
    perm=rng.permuted(np.tile(np.arange(17),(1999,1)),axis=1)
    null=S[np.arange(17),perm].mean(axis=1)
    actual=float(my.mean())
    # Selection budget: assignment that can match any footprint is an upper bound,
    # not a positive result. Improvement under phase search against its own null
    # calculated below.
    rid,cid=linear_sum_assignment(S,maximize=True)
    return dict(diag_score=actual,score_dihedral=s,n_D17_ge=sum(x>=actual-1e-9 for x in s),
             random_1999_at_least=int((null>=actual-1e-9).sum()),random_1999_mean=float(null.mean()),
             random_1999_max=float(null.max()),top1=int((ranks==1).sum()),top3=int((ranks<=3).sum()),
             per_slot_rank=ranks.tolist(),per_slot_best_slot=(S.argmax(axis=1)+1).tolist(),
             per_slot_diag=my.tolist(),arbitrary_assignment_mean=float(S[rid,cid].mean()),
             arbitrary_assignment=(cid+1).tolist())
def held(file,mapping,mont=None):
    a=json.loads((HERE/'train-summary.json').read_text())
    p=a['primary']['p'];style=a['primary']['style'];best=a['angles_blind'];preregistered=np.array(best)
    group=[]
    for vec in TRAIN:
        u=vec[0]-3;v=vec[-1]+4
        group.append(cut_centers(vec,u,polar(file,u,v)))
    stage=[[prep(x,*p,style) for x in y] for y in group]
    begin=preregistered[0]-16;end=preregistered[-1]+16
    crop=polar(file,begin,end)
    def matrix(vec):
        tgt=[prep(x,*p,style) for x in cut_centers(vec,begin,crop)]
        return np.mean([score(tgt,s) for s in stage],axis=0),tgt
    rng=np.random.default_rng(19261215)
    S,tgt=matrix(preregistered)
    out=dict(blind=summarize_matrix(S,rng),blind_angles=best)
    if mapping:
        manual=np.array(json.loads(Path(mapping).read_text())['target_angles'])
        assert len(manual)==17
        T,tgt2=matrix(manual)
        out['manual_held_center_sensitivity']=summarize_matrix(T,rng)
        out['held_angles']=manual.tolist()
        out['blind_angle_error']=(preregistered-manual).tolist()
        if mont:image_out(stage,tgt2,None,mont)
    # After frozen test, test adjustment across all phases/angles/reflections.
    # Common +-4° global shift and local registration amplitude +-4%. Apply
    # the whole maximization to every shuffled slot ordering, not just observed.
    mats=[];params=[]
    for delta,stretch in product(range(-4,5),(.96,.98,1,1.02,1.04)):
        v=preregistered[0]+delta+(preregistered-preregistered[0])*stretch
        T,_=matrix(v)
        mats.append(T);params.append((delta,stretch))
    mats=np.array(mats);max_by_phase=mats[:,np.arange(17),CYCLIC].mean(axis=-1).max(axis=0)
    P=rng.permuted(np.tile(np.arange(17),(1999,1)),axis=1)
    stress=mats[:,np.arange(17),P].mean(axis=2).max(axis=0)
    actual=float(max_by_phase[0])
    out['search_sensitivity']=dict(best_identity=actual,params=params[int(mats[:,np.arange(17),np.arange(17)].mean(axis=1).argmax())],
                 n_incorrect_dihedral_at_least=int((max_by_phase[1:]>=actual-1e-9).sum()),
                 random_1999_at_least=int((stress>=actual-1e-9).sum()),max_null_stress=float(stress.max()),
                 note='All nulls receive the same adjustment grid; unlike frozen test, held data choose offset.')
    (HERE/'image-result.json').write_text(json.dumps(out,indent=2,sort_keys=True)+'\n')
    print({k:({w:q[w] for w in ['diag_score','n_D17_ge','random_1999_at_least','top1','top3']} if 'diag_score' in q else q) for k,q in out.items()})
if __name__=='__main__':
    p=ArgumentParser()
    p.add_argument('image');p.add_argument('run',choices=['training','held']);p.add_argument('--annotations');p.add_argument('--montage')
    a=p.parse_args()
    if a.run=='training':
        q,_,b=test_train(a.image);print(q);print('target angles',[round(x,2) for x in b])
    else:held(a.image,a.annotations,a.montage)
