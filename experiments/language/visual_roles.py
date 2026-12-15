"""Voynich: a label is a presentation role, not a demonstrated gloss.
Hold out quire 19 when learning from quire 15. Evaluate all three editions.
Dependencies: python 3, numpy, scipy + scikit-learn.
"""
from plant_bridge import *
from sklearn.linear_model import LogisticRegression
from sklearn.feature_extraction.text import CountVectorizer
from scipy.stats import rankdata
from collections import defaultdict
# Compact transcription-independent feature codes; derived from J. Stolfi's interlinear notes
# at https://www.voynich.nu/q15/f088r_tr.txt and files with corresponding folio numbers in q15, q19.
# Positive descriptor mention does NOT imply a ground-truth plant property. See README-ja.md.
# Each bracket pair maps IVTFF locus (not word) to a set of terms independently mentioned in the
# matching line of the older scholarly catalogue. Rows use Stolfi's plant indices (not IVTFF order).
# R: root(s), L: leaf or leaves, F: flower, D: dark, I: light, S: stem. Hyphen = no mention.
# Some ambiguous dual labels are excluded (e.g. f99v 3,2) to avoid duplicated guesses.
D={
'88r':[(range(2,7),'RI RDI RDIS RDI RLDI'),(range(13,18),'RFDI RDIS F RLDI RL'),([24,25],'RL RLFDI')],
'88v':[(range(2,6),'RLD RLD RFD RLD'),(range(12,15),'RFD RFDI RLDI'),(range(28,31),'RLDI RLDI RLDI')],
'89r1':[(range(2,6),'RI RLDIS RFDS RLI'),(range(12,15),'RLD RI RD'),(range(25,28),'RLDI RFDI RFDI')],
'89r2':[(range(2,6),'RLDI RFDS RLDI RLD'),([10,11],'RFD RLDI'),(range(17,22),'RLDI RLDI RLDI RLD RLFDI'),(range(31,35),'RLD LD LI RFD')],
'89v2':[(range(2,7),'RLD RLDI RDI RLI RLD'),([12,13,14],'RLD RLFDI RFD'),([24,25,27,28],'RFI RFD RFD RFD')],
'89v1':[(range(2,5),'RLD RLDIS RLD'),(range(22,25),'RFDI RFDI RLD')],
'99r':[([2,3,4,5,8,9,10,11],'RI RD RD RD RI R RD RI'),([12,13,14],'RD RD RI'),([20,21,22,23,24,27],'RD RI RD R RD RI'),([35,36,37,38,39,40],'RD RI RI RD RI RLDI')],
'99v':[(range(2,10),'RI RIS R RLD R R RD RI'),(range(15,21),'RI RDI RD RI RI RD'),([29,30,31],'RD RD RDI')],
'100r':[(range(1,6),'D LDS LD LD FD'),(range(6,12),'LD LDS LD LD LD RLD'),([16,19,21,20],'LFD RLDIS RLDI RL')],
'100v':[(range(1,5),'RLD RLFDI RLD LDS'),(range(5,10),'RLDI RLDI RLD RLD LDIS'),(range(10,14),'RLDIS LDI RLDI RLDI')],
'101v':[(range(1,10),'RL RLF RL RL RLD RLD RLDIS RLFD RLD'),(range(10,19),'L L RL RLFI LDI RLDIS RLD RLDI RLD')],
'102v2':[(range(3,10),'L L RL RDI LDI L L'),(range(10,17),'F L L LIS L L L'),(range(25,30),'RLIS RDIS LDIS RL RL')],
'102v1':[(range(2,7),'RLDIS RI LF RL RL'),(range(16,19),'R R RL')]}
def fit(train,test):
    # Only glyph shape sequences, no page, hand, text coordinates or picture features.
    vector=CountVectorizer(analyzer='char',ngram_range=(1,3),lowercase=False,binary=True)
    X=vector.fit_transform(['^'+pack(w)+'$' for w in train])
    T=vector.transform(['^'+pack(w)+'$' for w in test])
    def score(y):
        model=LogisticRegression(C=0.25,solver='liblinear',class_weight='balanced',random_state=408)
        model.fit(X,y)
        return model.decision_function(T)
    return score
def groups(g):return [np.flatnonzero(np.array(g)==v) for v in sorted(set(g))]
def cmauc(s,y,g):
    n=0; num=0.; blocks=0;idsok=[]
    for ids in groups(g):
        a=y[ids].sum()
        if a>0 and a<len(ids):
            n+=int(a*(len(ids)-a))
            num+=np.dot(rankdata(s[ids]),y[ids])-a*(a+1)/2
            idsok.extend(ids.tolist());blocks+=1
    return {'auc':round(num/n,5) if n else None,'comparable_pairs':n,'strata':blocks,'tokens_in_strata':len(idsok)}
def permtest(scores,ys,g,testnames,ns=19999):
    rng=np.random.default_rng(408001)
    idxgroups=groups(g)
    n,m=scores.shape
    R=np.zeros_like(scores)
    for ids in idxgroups:R[ids,:]=rankdata(scores[ids,:],axis=0)-(len(ids)+1)/2
    obs=(R*ys).sum(0)
    rand=np.zeros((ns,m))
    for ids in idxgroups:
        if len(ids)<=1:continue
        # Preserve joint feature distribution, counts and all text; shuffle only within display row.
        for k in range(0,ns,512):
            pm=ids[np.argsort(rng.random((min(512,ns-k),len(ids))),axis=1)]
            rand[k:k+512]+=np.einsum('ij,kij->kj',R[ids],ys[pm])
    st=stats(obs,rand,testnames)
    mu=rand.mean(axis=0);sd=rand.std(axis=0);sd=np.where(sd>1.e-10,sd,1.)
    zmax=np.max(np.abs((rand-mu)/sd),axis=1)
    for i,k in enumerate(testnames):st[k]['p_both_maxT']=float((1+np.count_nonzero(zmax>=abs((obs[i]-mu[i])/sd[i])-1.e-10))/(len(rand)+1))
    for j,h in enumerate(testnames):
        st[h].update(cmauc(scores[:,j],ys[:,j],g))
        st[h]['positive']=int(ys[:,j].sum());st[h]['n']=len(ys)
    return st
def register_strict(meta,loc):
    train=[];test=[]
    for (pg,i),(role,ws,raw) in loc.items():
        if meta[pg].get('I')!='P' or not (role=='Lf' or role.startswith('P')):continue
        if role=='Lf' and (len(ws)!=1 or re.search(r'[,.?@\[\]]',re.sub(r'<[^>]+>','',raw))):continue
        if role.startswith('P') and not ws:continue
        for w in ws:
            (train if meta[pg]['Q']=='O' else test).append((pg,role,w,int(role=='Lf')))
    def lit(a,b):
        X={w for pg,r,w,y in a};sc=fit([w for _,_,w,_ in a],[w for _,_,w,_ in b])
        s=sc([y for pg,r,w,y in a]);y=np.asarray([y for pg,r,w,y in b])
        g=[pg+':'+str(len(pack(w))) for pg,r,w,_ in b]
        unseen=np.array([w not in X for pg,r,w,y in b])
        ps=sorted(set(x[0] for x in b));j=[]
        for page in ps:
            other=np.array([pg!=page for pg,r,w,targ in b])
            j.append(cmauc(s[other],y[other],np.array(g)[other])['auc'])
        return {'n_train':len(a),'n_test':len(b),'pos_train':sum(z[3] for z in a),'pos_test':int(y.sum()),'same_panel_length':cmauc(s,y,g),'novel_panel_length':cmauc(s[unseen],y[unseen],np.array(g)[unseen]),'leave_panel_out_auc_range':[min(j),max(j)]}
    return {'Q15_to_Q19':lit(train,test),'Q19_to_Q15':lit(test,train)}
def run(t):
    meta,loc,para,labels=corpus(t)
    def group(p):return meta[p]['Q']
    rng=np.random.default_rng(408155)
    train=[];test=[];newimg=[]
    for (pg,i),(r,ws,raw) in loc.items():
        if not ws:continue
        if r in ('Lf','Lc'):
            (train if group(pg)=='O' else test).append((pg,i,r,''.join(ws)))
        elif r in ('Ln','Lt','Lz','Ls'):newimg.append((pg,i,r,''.join(ws)))
    ans={'single_clear_labels':register_strict(meta,loc)}
    # Learn to distinguish Lf labels from ordinary paragraphs, then compare label and paragraph
    # words only when written in the same panel and having the same glyph-unit length.
    for task in ['label_vs_text','container_vs_fragment']:
        def dataset(lst):
            if task=='label_vs_text':
                return [(pg,r,w,int(r=='Lf')) for pg,i,r,w in lst if r=='Lf']+[(pg,'P',w,0) for pg in sorted(set(z[0] for z in lst)) for w in para[pg]]
            else:return [(pg,r,w,int(r=='Lc')) for pg,i,r,w in lst]
        a,b=dataset(train),dataset(test)
        X={w for pg,r,w,y in a}
        raw=fit([w for pg,r,w,y in a],[w for pg,r,w,y in b])
        s=raw([y for pg,r,w,y in a])
        y=np.asarray([y for pg,r,w,y in b])
        g=[pg for pg,r,w,targ in b];glen=[pg+':'+str(len(pack(w))) for pg,r,w,targ in b]
        unseen=np.array([w not in X for pg,r,w,targ in b])
        answer={'n_train':len(a),'n_test':len(b),'n_pos_test':int(y.sum()),'same_panel':cmauc(s,y,g),'same_panel_length':cmauc(s,y,glen),'novel_panel_length':cmauc(s[unseen],y[unseen],np.array(glen)[unseen])}
        if task=='container_vs_fragment':
            answer['test']=permtest(s[:,None],y[:,None],glen,['Lc'])
        else:
            # Paired randomization null for prose-label scores within page-length;
            # no assumption that repeated observations are independent folds.
            answer['per_panel']={p:cmauc(s[np.array(g)==p],y[np.array(g)==p],np.array(glen)[np.array(g)==p]) for p in sorted(set(g))}
        ans[task]=answer
    # Descriptive terms in codicological notes, equivalent of a semantic test without plant ID.
    visual=[]
    for p,rows in D.items():
        p='f'+p
        for row,(ids,codes) in enumerate(rows):
            assert len(ids)==len(codes.split()),(p,row)
            for i,code in zip(ids,codes.split()):
                r,ws,raw=loc[p,i];assert r=='Lf'
                if ws:visual.append((p,row,i,''.join(ws),code))
    a=[z for z in visual if group(z[0])=='O'];b=[z for z in visual if group(z[0])=='S']
    names=['R','L','F','D','I','S']
    raw=fit([z[3] for z in a],[z[3] for z in b])
    scores=np.column_stack([raw([int(k in z[4]) for z in a]) for k in names])
    y=np.array([[int(k in z[4]) for k in names] for z in b])
    g=[z[0]+':'+str(z[1]) for z in b];pg=[z[0] for z in b]
    ans['traits']={'Q15':len(a),'Q19':len(b),'same_row':permtest(scores,y,g,names),'same_page':permtest(scores,y,pg,names)}
    with open(ROOT/(t+'-traits.csv'),'w',encoding='utf-8-sig') as f:
        c=csv.writer(f);c.writerow(['IVTFF','table_row','label','descriptor_codes','Q','score_R','score_L','score_F','score_D','score_I','score_S'])
        for p,row,i,w,code in a:c.writerow([p+'.'+str(i),row+1,w,code,'train_Q15'])
        for j,(p,row,i,w,code) in enumerate(b):c.writerow([p+'.'+str(i),row+1,w,code,'test_Q19']+list(np.round(scores[j],4)))
    print(t,ans['label_vs_text']['same_panel_length'],ans['label_vs_text']['novel_panel_length'],ans['container_vs_fragment']['same_panel_length'])
    print(t,'traits',len(a),len(b),{k:(d['auc'],d['p_maxT'],d['comparable_pairs']) for k,d in ans['traits']['same_row'].items()})
    json.dump(ans,open(ROOT/(t+'-roles.json'),'w'),indent=2,default=float)
if __name__=='__main__':
    for t in DIGEST:run(t)
