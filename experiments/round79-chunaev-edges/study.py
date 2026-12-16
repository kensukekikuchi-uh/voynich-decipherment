from pathlib import Path
import argparse, hashlib, json, re, unicodedata
from collections import Counter, defaultdict
import numpy as np

WINS=(5,25,100,250)
RULES=['exact','ins_mid_e','del_mid_e','ins_beg_o','del_beg_o','sub_end_n_to_r','sub_end_r_to_n']
BIT={k:1<<i for i,k in enumerate(RULES)}
METRICS=[1,30,2,4,8,16,32,64]
NAMES=['exact','any_named_edit']+RULES[1:]
roles=['first','mid','last','short']
EVAS=['ZL','IT','RF']

def signature(u,v):
    if u==v:return 'exact'
    p=0
    while p<min(len(u),len(v)) and u[p]==v[p]:p+=1
    s=0
    while s<min(len(u),len(v))-p and u[~s]==v[~s]:s+=1
    a=u[p:len(u)-s];b=v[p:len(v)-s]
    k='beg' if not p else 'mid' if s else 'end'
    if not a:return 'ins_'+k+'_'+b
    if not b:return 'del_'+k+'_'+a
    return 'sub_'+k+'_'+a+'_to_'+b

def grams(w):
    return frozenset(w[i:i+2] for i in range(len(w)-1))

def passes(x,y):
    a=grams(x);b=grams(y)
    return bool(a|b) and 20*len(a&b)>=3*len(a|b)

def selftest():
    assert signature('daiin','aiin')=='del_beg_d'
    assert signature('daiin','odaiin')=='ins_beg_o'
    assert signature('daiin','daiiin')=='ins_mid_i'
    assert signature('daiin','daiir')=='sub_end_n_to_r'
    assert signature('cheey','chey')=='del_mid_e'
    assert signature('eo','eeo')=='ins_mid_e'
    assert signature('e','ee')=='ins_end_e'
    assert signature('ok','ook')=='ins_mid_o'
    assert passes('daiin','odaiin') and not passes('ne','ee')
    assert signature('ee','ee')=='exact'
selftest()

def strip_acc(s):
    return ''.join(c for c in unicodedata.normalize('NFKD',s) if not unicodedata.combining(c)).lower()

def readings(path,weak):
    panel={}
    for ln in path.read_bytes().decode('latin1').splitlines():
        m=re.match(r'<(f\d+[rv])\.(\d+),[+*=@-]P0>\s*(.*)$',ln)
        if not m:continue
        f,t,x=m.groups()
        x=re.sub(r'<[^>]*>','',x.replace('<->','.'))
        edges=re.split(r'[.,]' if weak else r'\.',x)
        w=[(z if re.fullmatch('[a-z]+',z) else '') for y in edges if (z:=y.strip())]
        if w:panel.setdefault(f,[]).append((f+'.'+t,w))
    return panel

def plain_text(rows):
    return [re.findall('[a-z]+',strip_acc(row)) for row in rows if not row.lstrip().startswith('#')]

def plain_rows(path):
    return plain_text(path.read_text().splitlines())

def file_digest(p):
    raw=p.read_bytes()
    return [hashlib.sha256(raw).hexdigest(),len(raw),hashlib.sha1(('blob '+str(len(raw))+'\0').encode()+raw).hexdigest()]

def integer_arrays(panels):
    # Retain every token slot, including an editor-uncertain empty string.
    labels=[];locations=[];side=[];role=[];rowid=[];W=[]
    for j,(name,rs) in enumerate(panels.items()):
        for lid,toks in rs:
            r=len(labels);labels.append(lid)
            for i,w in enumerate(toks):
                k=3 if len(toks)<3 else 0 if i==0 else 2 if i==len(toks)-1 else 1
                W.append(w);rowid.append(r);side.append(j);role.append(k);locations.append([lid,i+1,w])
    v=['']+sorted(set(W)-{''});which={w:i for i,w in enumerate(v)}
    S=np.array([which[w] for w in W],dtype=np.int32)
    F=np.array(side,dtype=np.int32);L=np.array(rowid,dtype=np.int32);R=np.array(role,dtype=np.int8);X=np.arange(len(S))
    start=np.maximum.accumulate(np.where(np.r_[True,np.diff(F)!=0],X,0)) if len(S) else X
    finish=np.minimum.accumulate(np.where(np.r_[np.diff(F)!=0,True],X,len(S))[::-1])[::-1] if len(S) else X
    return dict(S=S,F=F,R=R,L=L,left=X-start,right=finish-X,words=W,norm=v,wi=which,locations=locations,faces=list(panels))

def make_matrix(v, idx):
    n=len(v);M=np.zeros((n,n),dtype=np.uint8)
    a=np.arange(1,n);M[a,a]=1
    for j,long in enumerate(v):
        if not j:continue
        options=set()
        if long.startswith('o') and len(long)>1:options.add(long[1:])
        for i in range(1,len(long)-1):
            if long[i]=='e':options.add(long[:i]+long[i+1:])
        alt={'n':'r','r':'n'}.get(long[-1])
        if alt:options.add(long[:-1]+alt)
        for short in options:
            i=idx.get(short)
            if not i or not passes(short,long):continue
            name=signature(short,long)
            if name in BIT:
                M[i,j]=BIT[name]
                M[j,i]=BIT[signature(long,short)]
    return M

def precandidates(a,W):
    f=a['F'];n=len(f)
    return [f[:-d]==f[d:] for d in range(1,min(W+1,n))]

def window(M,S,op, reverse=False, known=True):
    flag=np.zeros(len(S),dtype=np.uint8)
    N=np.zeros(len(S),dtype=np.uint16) if known else None
    for d,g in enumerate(op,1):
        src,dst,out=(S[d:],S[:-d],slice(None,-d)) if reverse else (S[:-d],S[d:],slice(d,None))
        z=M[src,dst]
        flag[out] |= np.where(g,z,0).astype(np.uint8,copy=False)
        if known:N[out] += g & (src>0) & (dst>0)
    return flag,N

def eligible(a,W,reverse=False):
    return (a['S']>0)&(a['R']<3)&((a['right'] if reverse else a['left'])>=W)

def arates(flag,good,r,opp=None):
    r0=[];r1=[];r2=[]
    for j in range(3):
        sel=good&(r==j);n=int(sel.sum())
        r0.append(n);r1.append([int(((flag[sel]&i)>0).sum()) for i in METRICS])
        if opp is not None:r2.append(int(opp[sel].sum()))
    return {'target':r0,'hits_by_role':r1,**({'known_source_slots':r2} if opp is not None else {})}

def contrast(res):
    a=np.array(res['hits_by_role'],np.float64)
    n=np.array(res['target'],np.float64)
    with np.errstate(invalid='ignore',divide='ignore'):
        d=a/n[:,None]
    return np.array([d[0,0]-d[1,0],d[2,0]-d[1,0],d[0,1]-d[1,1],d[2,1]-d[1,1]])

def who_moves(a,strict):
    g=defaultdict(list);v=a['norm']
    for i,(w,f,r) in enumerate(zip(a['S'],a['F'],a['R'])):
        if not w:continue
        word=v[w];extra=(word[0],word[-1]) if strict else ()
        g[(int(f),int(r),len(word),*extra)].append(i)
    ar=[]
    for xx in g.values():
        if len(xx)>1 and len(set(a['S'][xx]))>1:ar.append(np.array(xx,dtype=np.int32))
    return ar

def permute(a,M,op,obs,good,reps,strict):
    group=who_moves(a,strict)
    v=np.zeros((reps,4),np.float64);t=a['S']
    r=np.random.default_rng(426121602)
    for j in range(reps):
        s=t.copy()
        for ix in group:s[ix]=r.permutation(t[ix])
        f,_=window(M,s,op,known=False);v[j]=contrast(arates(f,good,a['R']))
    low=(1+np.sum(v<=obs[None,:],axis=0))/(1+reps)
    h=np.zeros(4);seen=0
    for r,i in enumerate(np.argsort(low)):
        seen=max(seen,min(1,(4-r)*low[i]));h[i]=seen
    return dict(n=reps,groups=len(group),mobile=sum(map(len,group)),all_known=int((a['S']>0).sum()),
                mean=v.mean(axis=0).tolist(),min=v.min(axis=0).tolist(),max=v.max(axis=0).tolist(),
                lo=np.quantile(v,.025,axis=0).tolist(),hi=np.quantile(v,.975,axis=0).tolist(),
                one_tail=low.tolist(),holm=h.tolist())

def pair_by_distances(a,M):
    by={};S=a['S'];L=a['L'];F=a['F']
    for d in range(1,6):
        rowdelta=L[d:]-L[:-d];code=M[S[:-d],S[d:]]
        known=(F[:-d]==F[d:])&(S[:-d]>0)&(S[d:]>0)
        vals={}
        for k,scope in enumerate((rowdelta==0,rowdelta==1,rowdelta>1)):
            z=code[known&scope];vals[['same_row','next_row','far_rows'][k]]=[len(z),*[int(((z&j)>0).sum()) for j in METRICS]]
        by[str(d)]=vals
    return by

def physical_examples(a,M):
    S=a['S'];L=a['L'];F=a['F'];loc=a['locations']
    out=[]
    for d in range(1,6):
        bits=M[S[:-d],S[d:]]
        for ii in np.nonzero(((bits&6)>0)&(F[:-d]==F[d:]))[0]:
            i=int(ii);k=0 if L[i]==L[i+d] else 1
            if L[i+d]-L[i]>1:continue
            out.append([*loc[i],*loc[i+d],d,['same','across'][k]])
    return out

def run_voy(pans,reps,phys=False,compact=False):
    a=integer_arrays(pans);S=a['S'];R=a['R'];F=a['F']
    M=make_matrix(a['norm'],a['wi']);op=precandidates(a,250)
    out={'slots':len(S),'unique':len(a['norm'])-1,'uncertain':int((S==0).sum()),'faces':len(pans),'records':len(set(a['L'].tolist()))}
    for w in WINS:
        flag,n=window(M,S,op[:w]);good=eligible(a,w)
        out['past'+str(w)]=arates(flag,good,R,n)
        if w!=25:continue
        out['contrast']=contrast(out['past25']).tolist()
        ff,nf=window(M,S,op[:25],True);gf=eligible(a,w,True)
        out['future25']=arates(ff,gf,R,nf)
        out['intersection']= {'past':arates(flag,good&gf,R,n),'future':arates(ff,good&gf,R,nf)}
        fs=np.array([int(m[1:-1])%2 for m in a['faces']],np.int8)[F]
        out['parity']={}
        for parity in (0,1):
            subset=good & (fs==parity)
            c=arates(flag,subset,R,n)
            sign=np.zeros((4,3),dtype=int)
            eligible_faces=0
            for j in np.unique(F[subset]):
                t=arates(flag,subset&(F==j),R,n)
                if min(t['target'])<5:continue
                eligible_faces+=1
                for i,s in enumerate(np.sign(np.round(contrast(t),14)).astype(int)):sign[i,s+1]+=1
            c['per_face_sign_negative_zero_positive']=sign.tolist()
            c['eligible_face_count_for_sign']=eligible_faces
            out['parity'][str(parity)]=c
        if reps:
            out['slot_length_null']=permute(a,M,op[:25],contrast(out['past25']),good,reps,False)
            if not compact:out['also_first_and_last_glyph']=permute(a,M,op[:25],contrast(out['past25']),good,39,True)
    out['pair_by_d']=pair_by_distances(a,M)
    examples=physical_examples(a,M) if phys else None
    return out,examples,[x if x else '' for x in a['words']]

def blocks(ww):
    def f(i):
        return 'block_'+str(i+1)
    return {f(i):[(f(i)+'.0',ww[i*200:i*200+200])] for i in range(len(ww)//200)}

def flattened(ww):return [x for row in ww for x in row]

def common_photos(e1,e2):
    e2=set(map(tuple,e2));seen=[r for r in e1 if tuple(r) in e2]
    def key(r):
        f,t=r[3].split('.')
        return (int(f[1:-1]),f[-1]!='r',int(t),r[4],r[6],r[0],r[1])
    limits={};ex=[]
    used=set()
    for r in sorted(seen,key=key):
        n=key(r)[0]
        a=(n%2,r[-1])
        if limits.get(a,0)>=2 or (a,n) in used:continue
        ex.append(r);used.add((a,n));limits[a]=limits.get(a,0)+1
    return dict(shared=len(seen),choices=ex)

def ctrl(w):
    B=blocks(w);a=integer_arrays(B);M=make_matrix(a['norm'],a['wi']);S=a['S'];op=precandidates(a,25)
    flag,N=window(M,S,op)
    good=(a['left']>=25)&(S>0);f=flag[good]
    out={'total':len(w),'kept':len(S),'unknown_in_kept':int((S==0).sum()),'blocks':len(B),'target':int(good.sum()),'source_pairs':int(N[good].sum()),
         'flag_any':{k:int(((f&i)>0).sum()) for k,i in zip(NAMES,METRICS)}}
    dpair={}
    for d in (1,5,25):
        by=M[S[:-d],S[d:]][(S[:-d]>0)&(S[d:]>0)&op[d-1]]
        dpair[str(d)]=[len(by),*[int(((by&i)>0).sum()) for i in METRICS]]
    out['pairs_with_d']=dpair
    return out

def paired_control(cipher,respaced,pliny):
    if len(cipher)!=len(respaced) or any(len(a)!=len(b) for a,b in zip(cipher,respaced)):
        return {'admissible':False,'lines_cipher':len(cipher),'lines_respaced':len(respaced),
             'unequal_line_slots':sum(len(a)!=len(b) for a,b in zip(cipher,respaced))}
    c=flattened(cipher);r=flattened(respaced);p=flattened(pliny)
    if ''.join(r)!=''.join(p):
        return {'admissible':False,'reason':'concatenation of paired plaintext does not equal input','lines_cipher':len(cipher),'lines_respaced':len(respaced),
              'plain_char_count':[len(''.join(r)),len(''.join(p))]}
    a=integer_arrays(blocks(c));M=make_matrix(a['norm'],a['wi']);S=a['S'];F=a['F']
    rw=np.array(r[:len(S)])
    out={}
    for d in range(1,6):
        code=M[S[:-d],S[d:]]
        valid=(S[:-d]>0)&(S[d:]>0)&(F[:-d]==F[d:])
        eq=rw[:-d]==rw[d:]
        for k,bit in zip(NAMES,METRICS):
            use=valid & ((code&bit)>0)
            bucket=out.setdefault(k,[0,0])
            bucket[0]+=int(use.sum());bucket[1]+=int((use&eq).sum())
    return {'admissible':True,'lines':len(cipher),'tokens_total':len(c),'tokens_kept':len(S),'paired_char_count':len(''.join(r)),
            'relation_matched_counts_and_same_plain_chunk':out}

def main():
    p=argparse.ArgumentParser()
    p.add_argument('data',type=Path)
    p.add_argument('voy',type=Path)
    p.add_argument('--draws',type=int,default=199)
    a=p.parse_args()
    base=a.data;root=a.voy
    src={'ZL':root/'ZL3b-n.txt','IT':root/'calendar/IT2a-n.txt','RF':root/'calendar/RF1b-er.txt'}
    compare={'Naibbe':base/'naibbe.txt','Pliny-input':base/'pliny.txt','Pliny-respaced':base/'respaced.txt','Timm-export':base/'timm.txt'}
    out={'input':{k:file_digest(v) for k,v in (src|compare).items()},'metric_columns':NAMES,'contrast_columns':['exact first-mid','exact final-mid','edit first-mid','edit final-mid'],
         'manuscript':{},'blocks':{}}
    spec={}
    for k,v in src.items():
        data,e,ws=run_voy(readings(v,False),a.draws,phys=k in ('IT','ZL'),compact=k!='ZL')
        out['manuscript'][k]=data
        spec[k]=e
        out['blocks'][k]=ctrl(ws)
    out['manuscript']['ZL_weak_split']=run_voy(readings(src['ZL'],True),0,compact=True)[0]
    out['photo_examples']=common_photos(spec['ZL'],spec['IT'])
    rows={k:plain_rows(path) for k,path in compare.items()}
    for k,w in rows.items():
        out['blocks'][k]=ctrl(flattened(w))
    out['naibbe_aligned_control']=paired_control(rows['Naibbe'],rows['Pliny-respaced'],rows['Pliny-input'])
    print(json.dumps(out,ensure_ascii=False,indent=2))
if __name__=='__main__':main()
