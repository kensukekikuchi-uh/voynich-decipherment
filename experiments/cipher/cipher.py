"""Cipher triage: broad/equivalent recognition and a real concealed-key data test.
Read README-JA.md. Caution: raw diagnostic strings are NOT a decipherment.
"""
from pathlib import Path
import csv,collections as C, re, hashlib, json, random, itertools, math
from functools import lru_cache
import numpy as np
from statistics import mean
import subprocess,io
ALPH='abcdefghilmnopqrstuvxyz' # 23 used by published tables: j,k,w normalized away
assert len(ALPH)==23
A=len(ALPH)
sha=lambda path:hashlib.sha256(Path(path).read_bytes()).hexdigest()
assert sha('folds.json')=='f1527169fc3ddb3da44bc5cbdf4cd1ca3c9238fdb199f9c86241d31dd1179d89'
D=json.loads(Path('folds.json').read_text())
source={'ZL':'ZL3b-n.txt','IT':'IT2a-n.txt','RF':'RF1b-e.txt'}
def read(which='ZL',clean='strict',prose=False):
    data=Path(source[which]).read_text(encoding='latin-1')
    for line in data.splitlines():
        mt=re.match(r'^<([^>,.]+)\.([^>]+),(.)(..)>[ \t]*(.*)$',line)
        if not mt:continue
        pg,idx,delimiter,typ,txt=mt.groups()
        if prose and not typ.startswith('P'):continue
        txt=re.sub(r'<[~-]>','.',txt)
        txt=re.sub(r'<[^>]*>','',txt)
        if clean!='strict':
            txt=re.sub(r'\[([^]:]+)[^]]*\]',r'\1',txt)
            txt=txt.lower().replace('{','').replace('}','').replace("'",'')
            txt=txt.replace(',','.' if clean=='split' else '')
        words=[w if re.fullmatch('[a-z]+',w) else '?' for w in txt.strip().split('.') if w]
        yield (pg,idx,typ,words)
def catalog():
    d=C.defaultdict(dict)
    for row in csv.DictReader(open('references/naibbe_tables.csv',encoding='utf-8-sig')):
        k,t,c=row['code'].split('_'); value=row['glyphs']
        if value in d[k]:assert d[k][value]==c
        d[k][value]=c
    assert set(d['unigram'].values())==set(ALPH)
    # Published v2 disallows concatenations colliding with a unigram or any other pair.
    b=C.defaultdict(list)
    for x,i in d['prefix'].items():
        for y,j in d['suffix'].items():
            b[x+y].append(i+j)
    z=dict(d['unigram'])
    for w,v in b.items():
        if w not in z and len(v)==1:z[w]=v[0]
    return d,b,z
tab,bigram,lex=catalog()
@lru_cache(None)
def split_count(w):
    # Minimum number of Naibbe tokens forming w, when any number of deleted boundaries allowed.
    n=len(w)
    dist=[0]+[math.inf]*n
    for i in range(n):
        if not math.isfinite(dist[i]): continue
        for j in range(i+1,n+1):
            if w[i:j] in lex: dist[j]=min(dist[j],1+dist[i])
    return dist[n]
def freqs(rows):
    cnt=C.Counter(w for pg,i,t,ws in rows for w in ws if w!='?')
    n=sum(cnt.values())
    return dict(loci=len(rows),pages=len(set(r[0] for r in rows)),tokens=n,
        ambiguous_or_unsupported=sum(w=='?' for pg,i,t,ws in rows for w in ws),
        types=len(cnt),clean_U=sum(c for w,c in cnt.items() if len(lex.get(w,''))==1),
        clean_B=sum(c for w,c in cnt.items() if len(lex.get(w,''))==2),
        directly_unambiguous=sum(c for w,c in cnt.items() if w in lex),
        form_ambiguous=sum(c for w,c in cnt.items() if w not in lex and w in bigram),
        compound_only=sum(c for w,c in cnt.items() if 1<split_count(w)<math.inf),
        unreachable=sum(c for w,c in cnt.items() if split_count(w)==math.inf),
        unreachable_types=sum(split_count(w)==math.inf for w in cnt),
        top_unreachable=[(w,c) for w,c in cnt.most_common() if split_count(w)==math.inf][:15],
        top137_share=sum(c for w,c in cnt.most_common(137))/max(n,1))
def phase(rows,what):
    return [row for row in rows if D[row[0]]['phase']==what]
def decode(rows):
    return [' '.join(lex.get(w,'?') for w in ws) for pg,i,t,ws in rows]
def controls(rows,language,seed):
    # use exact Greshko encoder, mapping plaintext by a single concealed random permutation
    # before calling, then rewrap into rows of exactly the same displayed token counts.
    from contextlib import redirect_stdout
    with redirect_stdout(io.StringIO()):import naibbe_v2 as nv
    random.seed(seed)
    p=list(ALPH); random.shuffle(p)
    perm=dict(zip(ALPH,p)); reveal=''.join(ALPH[p.index(c)] for c in ALPH)
    f='nathist_book16' if language=='la' else 'divina_commedia'
    raw=Path('input/examples/'+f+'.txt').read_text()
    txt=''.join(c for c in nv.clean_line(raw) if c in ALPH)[:51500]
    enc=nv.encrypt_naibbe(''.join(perm[x] for x in txt),nv.naibbe_tables,nv.placeholder_to_glyph,use_78=True)
    direct=[lex.get(w,'?') for w in enc]
    assert ''.join(direct).translate(str.maketrans(ALPH,reveal))==txt
    def into(tokens):
        ret=[]; pos=0
        for pg,i,typ,ws in rows:
            if pos>=len(tokens):break
            ret.append((pg,i,typ,tokens[pos:pos+len(ws)]));pos+=len(ws)
        return ret
    segments=into(enc)
    censored=[(pg,i,typ,[x if w in lex else '?' for w,x in zip(ref[-1],ws)]) for (pg,i,typ,ws),ref in zip(segments,rows)]
    noisy=into(nv.respace_line(' '.join(enc),0.03).split())
    return segments,censored,noisy,reveal,len(txt),len(enc)
def norm(s):
    import unicodedata
    s=unicodedata.normalize('NFD',s).lower().replace('æ','ae').replace('œ','oe')
    s=s.replace('w','uu').replace('j','i').replace('k','c')
    return ''.join(x for x in s if x in ALPH)
def lm_source(lang):
    if lang=='la':
        c=Path('pg218.txt').read_text().split('GALLIA est',1)[1].split('*** END OF',1)[0]
        d='\n'.join(s[9:] for s in Path('udante.txt').read_text().splitlines() if s.startswith('# text = '))
        t=norm(c)+norm(d)
    else:
        j=Path('pg45334.txt').read_text().split('Quel ramo del lago di Como',1)[1].split('*** END OF',1)[0]
        t=norm(j)
    return t
def lm(lang):
    t=lm_source(lang)
    aa=np.fromiter((ALPH.index(c) for c in t),dtype=np.int64)
    u=np.bincount(aa,minlength=A)+.2; u/=u.sum()
    b=np.bincount(aa[:-1]*A+aa[1:],minlength=A*A).reshape(A,A)+10*u
    b/=b.sum(axis=1,keepdims=True)
    tri=np.bincount(aa[:-2]*A*A+aa[1:-1]*A+aa[2:],minlength=A**3).reshape(A,A,A)+10*b
    tri/=tri.sum(axis=2,keepdims=True)
    return tuple(np.log2(x) for x in (u,b,tri))
def nt(f,decoded,mode='none',mask_seed=0):
    au=np.zeros(A,'d');ab=np.zeros(A*A,'d');at=np.zeros(A**3,'d')
    rng=random.Random(mask_seed)
    for d in decoded:
        for sub in d.split('?'):
            words=sub.split()
            if mode=='shuffle': rng.shuffle(words)
            if mode=='reverse':words=words[::-1]
            v=[ALPH.index(c) for c in ''.join(words)]
            for a in v:au[a]+=1
            for a,b in zip(v,v[1:]):ab[a*A+b]+=1
            for a,b,c in zip(v,v[1:],v[2:]):at[(a*A+b)*A+c]+=1
    return au,ab.reshape(A,A),at.reshape(A,A,A)
def cross(counts,model,key):
    p=np.asarray([ALPH.index(c) for c in key])
    assert len(set(p))==A
    return [float(-(table*lm[np.ix_(*([p]*table.ndim))]).sum()/max(table.sum(),1)) for table,lm in zip(counts,model)]
def solve(counts,model,seed,runs):
    buf=b''.join(x.astype('<f8').tobytes() for x in counts+model)
    result=subprocess.check_output(['./permute',str(seed),str(runs)],input=buf,text=False).decode().splitlines()
    return [(float(s.split()[0]),s.split()[1]) for s in result]
def shuffled_costs(decoded,model,key,reps):
    # Same contiguous decoded runs, only the order of words within each run changes:
    # letter pairs *inside* a decoded token remain fixed.
    ii={x:ALPH.index(key[ALPH.index(x)]) for x in ALPH}
    weights=model[2]
    runs=[[[ii[c] for c in w] for w in r.split()] for s in decoded for r in s.split('?') if len(r.replace(' ',''))>=3]
    r=random.Random(7878); costs=[]
    for j in range(reps+1):
        n=0;sm=0
        for run in runs:
            if j:r.shuffle(run)
            x=list(itertools.chain.from_iterable(run))
            for a,b,c in zip(x,x[1:],x[2:]):sm-=weights[a,b,c];n+=1
        costs.append(float(sm/max(1,n)))
    return {'test_trigrams':n, 'test_bpc':costs[0],'shuffle_bpc_mean':mean(costs[1:]),'order_gain_bits':mean(costs[1:])-costs[0],'shuffle_p_lower_tail':(1+sum(y<=costs[0] for y in costs[1:]))/len(costs)}
def attack(train,test,language,reveal=None,runs=10,seed=3100,reps=50):
    x=decode(train);y=decode(test)
    m=lm(language);a=nt(None,x);b=nt(None,y)
    sol=solve(a,m,seed,runs)
    s,k=max(sol)
    rep=dict(lang=language,key=k,runs=runs,
        train_bpc=cross(a,m,k)[2],fixed_table_bpc=cross(b,m,ALPH)[2],
        heldout_decoded_letters=int(b[0].sum()),**shuffled_costs(y,m,k,reps))
    if reveal:
        rep.update(reveal=reveal,intersecting_key_slots=sum(xx==yy for xx,yy in zip(k,reveal)),heldout_letter_accuracy=float(sum(n for n,xx,yy in zip(b[0],k,reveal) if xx==yy)/b[0].sum()),oracle_bpc=cross(b,m,reveal)[2])
    return rep
def write(name,data):
    Path(name).write_text(json.dumps(data,indent=2,ensure_ascii=False,allow_nan=False)+'\n')
if __name__=='__main__':
    stat={}; source_names=('ZL','IT','RF')
    for which in source_names:
        for clean in ['strict','split','joined']:
            rows=list(read(which,clean))
            for name,rr in [('all',rows),('test',phase(rows,'test')),('train',phase(rows,'train'))]:
                stat[which+'_'+clean+'_'+name]=freqs(rr)
    write('coverage.json',stat)
    rows=list(read())
    P={}
    for l in ('la','it'):
        a,b,c,reveal,n,m=controls(rows,l,10214 if l=='la' else 97562)
        for k,rr in [('clean',a),('censored',b),('drop3',c)]:
            h={'roundtrip_letters':n,'roundtrip_tokens':m,'coverage':freqs(rr)}
            if k!='drop3':h['attack']=attack(phase(rr,'train'),phase(rr,'test'),l,reveal=reveal,runs=10,reps=120)
            P[l+'_'+k]=h
            print(l,k,n,m,h.get('attack'),flush=True)
    write('positive.json',P)
    V={}
    for which in source_names:
        rows=list(read(which))
        for lang in ('la','it'):
            a=attack(phase(rows,'train'),phase(rows,'test'),lang,runs=16,reps=200)
            V[which+'_'+lang]=a
            print(which,lang,a,flush=True)
    write('attacks.json',V)

