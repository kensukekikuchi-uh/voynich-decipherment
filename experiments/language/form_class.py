"""Could an animate vs container contrast be recognized independently of the label format itself?
Two directions between target categories plus leave-one-folio-out (LOFO) classification.
"""
from visual_roles import *
def dataset(t,k,strict):
    meta,loc,_,_=corpus(t);a=[]
    for (p,i),(r,ws,raw) in loc.items():
        if r not in k or not ws:continue
        if strict and (len(ws)!=1 or re.search(r'[,.?@\[\]]',re.sub(r'<[^>]+>','',raw))):continue
        a.append((p,i,''.join(ws),int(r==k[0])))
    return a
def classified(a,b,cv=False):
    if cv:
        # Whole folio numbers (all panels) not held-out pages alone.
        f=lambda z:int(re.match('f([0-9]+)',z[0])[1])
        ids=[f(z) for z in b];ys=[z[3] for z in b];s=np.zeros(len(b))
        for k in sorted(set(ids)):
            train=[z for z in a if f(z)!=k]
            test=[z for z in b if f(z)==k]
            s[np.array(ids)==k]=fit([z[2] for z in train],[z[2] for z in test])([z[3] for z in train])
    else:
        s=fit([z[2] for z in a],[z[2] for z in b])([z[3] for z in a])
    return s,np.array([z[3] for z in b]),[z[0] for z in b],[z[0]+':'+str(len(pack(z[2]))) for z in b]
def one_run(t,strict):
    a=dataset(t,['Lf','Lc'],strict);b=dataset(t,['Ln','Lt'],strict);r={}
    for u,v,k,cv in ((a,b,'LfLc_to_LnLt',False),(b,a,'LnLt_to_LfLc',False),(a,a,'LfLc_cv',True),(b,b,'LnLt_cv',True)):
        s,y,pg,g=classified(u,v,cv);d={}
        for group,name in ((pg,'panel'),(g,'panel_len')):
            d[name]=cmauc(s,y,group)
            if not cv:
                d[name]['perm']=permtest(s[:,None],y[:,None],group,['role'],ns=9999)['role']['p_both_maxT']
        r[k]=d
        print(t,strict,k,d['panel']['auc'],d['panel']['comparable_pairs'],d['panel'].get('perm'),d['panel_len']['auc'],d['panel_len']['comparable_pairs'],d['panel_len'].get('perm'))
    return r
if __name__=='__main__':
    result={t:{str(strict):one_run(t,strict) for strict in (False,True)} for t in DIGEST}
    json.dump(result,open(ROOT/'form_class.json','w'),indent=2,default=float)
