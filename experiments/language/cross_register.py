"""Role vs meaning: test pharmaceutical label classifier on non-pharmaceutical folios.
Single clear label criterion and features identical to visual_roles.register_strict.
"""
from visual_roles import *
SETS={'plant_fragment':('Lf','P','P'),'nymph':('Ln','B','P'),'tub_tube_other':('Lt','B','P'),
      'zodiac':('Lz','Z','C'),'star_circle':('Ls','A','C'),'star_prose':('Ls','A','P'),'cosmological_other':('L0','C','P')}
def get_corpus(t):
    meta,loc,para,labels=corpus(t)
    a={}
    for typ,(role,section,neg) in SETS.items():
        rows=[]
        for (p,i),(r,ws,raw) in loc.items():
            if meta[p].get('I')!=section:continue
            if r==role:
                if len(ws)!=1 or re.search(r'[,.?@\[\]]',re.sub(r'<[^>]+>','',raw)):continue
                rows.append((p,i,ws[0],1))
            elif r.startswith(neg):
                rows.extend((p,i,w,0) for w in ws)
        # Keep only panels with both label and surrounding non-label text.
        ok={p for p,i,w,y in rows if y}&{p for p,i,w,y in rows if not y}
        a[typ]=[z for z in rows if z[0] in ok]
    return a
def test(A,B):
    train=[z[2] for z in A];test=[z[2] for z in B];X=set(train)
    if not A or not B:return {}
    y=np.array([z[3] for z in B]);g=np.array([p+':'+str(len(pack(w))) for p,i,w,yy in B])
    novel=np.array([w not in X for w in test]);seen=~novel
    ps=np.array([p for p,i,w,yy in B]);d={}
    for name,fe in (('full',pack),('no_ends',lambda w:pack(w)[1:-1])):
        scores=fit([fe(w) for w in train],[fe(w) for w in test])([z[3] for z in A])
        res=cmauc(scores,y,g)
        res['novel']=cmauc(scores[novel],y[novel],g[novel]) if novel.any() else None
        res['by_page']={p:cmauc(scores[ps==p],y[ps==p],g[ps==p]) for p in sorted(set(ps))}
        res['by_page_wins']=sum(1 for r in res['by_page'].values() if r['auc'] and r['auc']>0.5)
        res['by_page_comparable']=sum(1 for r in res['by_page'].values() if r['auc']!=None)
        d[name]=res
    return dict(train_labels=sum(z[3] for z in A),train_paragraph=sum(1-z[3] for z in A),test_labels=int(y.sum()),test_nonlabels=len(y)-int(y.sum()),**d)
def main(t):
    A=get_corpus(t);train=A['plant_fragment'];d={}
    for kind,rows in A.items():
        if kind=='plant_fragment' or not rows:continue
        res=test(train,rows);d[kind]=res
        print(t,kind,res['test_labels'],res['test_nonlabels'],res['full']['auc'],res['full']['comparable_pairs'],res['full']['novel']['auc'],res['no_ends']['auc'],res['full']['by_page_wins'],res['full']['by_page_comparable'])
    json.dump(d,open(ROOT/(t+'-cross.json'),'w'),indent=2,default=float)
if __name__=='__main__':
    for t in DIGEST:main(t)
