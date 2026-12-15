#!/usr/bin/env python3
"""Unsupervised connected-image units: learn without any glyph positions.
Use known coordinates ONLY to name learned clusters and score test results."""
from ink import *
from score import PILOT,HOLD,rn
from sklearn.cluster import MiniBatchKMeans
SZ=10
def pieces(fg,h):
    # No word segmentation or EVA labels enter this function.
    lab,n=ndimage.label(fg,np.ones((3,3),'bool'))
    box=ndimage.find_objects(lab)
    if not n:return None
    y0,x0,y1,x1=np.array([(q[0].start,q[1].start,q[0].stop,q[1].stop) for q in box],dtype='int32').T
    hh,ww=y1-y0,x1-x0
    y,x=np.nonzero(lab);ids=lab[y,x]-1
    mass=np.bincount(ids,minlength=n)
    ok=(mass>=.08*h*h)&(ww>=.24*h)&(hh>=.32*h)
    if not ok.any():return None
    xx=((x-x0[ids]+.5)*SZ/ww[ids]).astype('i4')
    yy=((y-y0[ids]+.5)*SZ/hh[ids]).astype('i4')
    grid=np.bincount(ids*SZ*SZ+yy*SZ+xx,minlength=n*SZ*SZ).reshape(n,-1)
    fill=(grid*(SZ*SZ)/(hh*ww)[:,None]).clip(0,1)
    stats=np.column_stack((np.log(ww/h),np.log(hh/h)))
    # Shape and aspect. No page, duration, grapheme, or estimated character count.
    features=np.column_stack((fill,stats)).astype('float32')
    return features[ok],np.column_stack((x0,y0,x1,y1))[ok]
def identify(L,center,it,rf,a,b):
    ind=np.flatnonzero((center>=a)&(center<b))
    if not len(ind) or len(ind)>8 or ind[-1]-ind[0]+1!=len(ind):return '?',-1,False
    first=int(ind[0]);last=int(ind[-1])
    if not np.all(np.diff(center[ind])>0):return '?',-1,False
    if any(k!=JOIN for k in L.mark[first:last]):return '#',first,False
    ok=bool((it[first:last]==JOIN).all() and (rf[first:last]==JOIN).all()) if last>first else False
    return L.letters[first:last+1],first,ok
def extract():
    setup()
    Z,I,R=[parse(transfile(k)) for k in FILES]
    z=zipfile.ZipFile(MAP);meta=read_allen(z)
    names=[n for n in z.namelist() if n.startswith('glyph-map/masks/') and n.endswith('.npz')]
    vectors=[];records=[];targets=[]
    # No pilot and no reverse side of any held-out leaf for training.
    for nn,n in enumerate(names):
        pg=Path(n).stem
        mo=re.match(r'f(\d+)',pg)
        if not mo:continue
        fol=int(mo[1])
        test=fol in HOLD
        if test and (pg not in SHEETS or fol in PILOT):continue
        raw=np.asarray(Image.open(DATA/'raw'/(pg+'.jpg')).convert('L')) if test else None
        with np.load(io.BytesIO(z.read(n)),allow_pickle=False) as m:
            for loc,img,X,Y in groups_mask(m):
                if loc not in Z or (test and img!=pg):continue
                L=Z[loc]
                if len(L.mark)<1:continue
                ans=measure_line(X,Y,raw,keep_fg=True)
                if ans is None:continue
                x0,h,dice,g=ans
                # All component candidates are extracted before aligning/transcribing.
                f=pieces(g['raw' if test else 'mask']['fg'],h)
                if f is None:continue
                V,B=f;vectors.append(V)
                center,trust,held=anchors(L,meta,img,co.Counter())
                center-=x0
                it,_=aligned(L,I.get(loc));rf,_=aligned(L,R.get(loc))
                for A,_,C,_ in B:
                    tag,j,ok=identify(L,center,it,rf,A,C)
                    records.append((fol,loc,j,tag,ok,test,x0+A,x0+C))
                # Every pair with both anchors visible counts in recall, connected or not.
                for j in range(len(center)-1):
                    if not (np.isfinite(center[j:j+2]).all() and center[j]<center[j+1]):continue
                    if L.mark[j]!=JOIN:continue
                    targets.append((fol,loc,j,L.letters[j:j+2],bool(it[j]==rf[j]==JOIN),test))
        if nn%40==0:print(nn,len(records),len(targets),flush=True)
    recdtype=[('folio','i2'),('loc','U16'),('slot','i2'),('tag','U8'),('ok','?'),('test','?')]
    r=np.array(records,dtype=recdtype+[('x0','i4'),('x1','i4')])
    y=np.array(targets,dtype=recdtype);v=np.vstack(vectors)
    assert len(r)==len(v)
    return v,r,y
def idx(z):return set(zip(z['loc'].tolist(),z['slot'].tolist()))
def summary(r,y,c,k):
    tr=~r['test'];test=~tr
    labels=[];detail=[]
    for u in range(k):
        i=(c==u)&tr;j=(c==u)&test
        a=co.Counter(r['tag'][i].tolist());b=co.Counter(r['tag'][j].tolist())
        if a:
            word,n=a.most_common(1)[0];frac=n/i.sum()
        else:word,n,frac='?',0,0
        labels.append(word)
        detail.append(dict(cluster=u,dominant=word,train_n=int(i.sum()),train_fraction=rn(frac),test_n=int(j.sum()),
                           train_top=a.most_common(5),test_top=b.most_common(5)))
    pred=np.asarray(labels)[c]
    report={}
    for tag in ['qo','ch','sh','ii','ee','ok','in','ai']:
        clusters=[u for u,w in enumerate(labels) if w==tag]
        teach=(pred==tag)&tr;tp=(pred==tag)&test
        actual=(r['tag']==tag)&test
        oracle=y[(y['tag']==tag)&y['test']]
        alltrue=idx(oracle);matched=idx(r[tp&actual])&alltrue
        agree=idx(oracle[oracle['ok']])
        score={'clusters':clusters,'train_pred':int(teach.sum()),'train_hit':int((teach&(r['tag']==tag)).sum()),
               'test_pred':int(tp.sum()),'test_hits_unique':len(matched),
               'truth_pairs':len(alltrue),'three_readings':len(agree),
               'max_two_anchor_component_hits':len(idx(r[actual])&alltrue),
               'precision':rn(len(matched)/tp.sum()) if tp.sum() else None,
               'recall_all_pairs':rn(len(matched)/len(alltrue)) if alltrue else None,
               'recall_if_three_readings':rn(len(matched&agree)/len(agree)) if agree else None}
        report[tag]=score
    return dict(k=k,query=report,clusters=detail)
def main():
    f=DATA/'blob.npz'
    if f.is_file(): 
        with np.load(f,allow_pickle=False) as q:v,r,y=q['features'],q['records'],q['targets']
    else:
        photographs();v,r,y=extract()
        np.savez_compressed(f,features=v,records=r,targets=y)
    tr=~r['test']
    assert not set(r['folio'][tr])&set(r['folio'][~tr])
    print('shape candidates',v.shape,int(tr.sum()),int((~tr).sum()),flush=True)
    results={'train_components':int(tr.sum()),'test_components':int((~tr).sum()),'train_leaves':len(set(r['folio'][tr])),'test_leaves':len(set(r['folio'][~tr]))}
    for k in (96,48,144):
        model=MiniBatchKMeans(n_clusters=k,random_state=88657,n_init=3,batch_size=2048,max_iter=100,reassignment_ratio=0.)
        model.fit(v[tr])
        c=model.predict(v)
        results[str(k)]=summary(r,y,c,k)
        if k==96:
            np.savez_compressed(HERE/'component_centers.npz',centers=model.cluster_centers_)
            np.savez_compressed(DATA/'membership.npz',cluster=c)
        print(k,results[str(k)]['query'],flush=True)
    (HERE/'components.json').write_text(json.dumps(results,indent=2,allow_nan=False)+'\n')
if __name__=='__main__':main()

