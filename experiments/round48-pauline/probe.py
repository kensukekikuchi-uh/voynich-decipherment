#!/usr/bin/env python3
"""Fixed partial M0 and spelling statistics. No trajectory decoding or guessed keys."""
from collections import Counter,defaultdict
from pathlib import Path
import hashlib,json,math,random,re,sys,unicodedata as U
import numpy as np

P,T,R=map(Path,sys.argv[1:4])
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
plan='16956b0fe8782dc708d1502d538b705407407b629142433c72c970db236f3d4f'
assert sha(P/'PLAN.md')==plan
required={
 'JokK.tsv':'b05756f11f1f6c8ffbe0000501d95aa41260c7e66802b3571b1e4b1ca3c9b729',
 'MunchK.tsv':'d03d12d917e306b5c6d1a5007f65896946ff72d2173082d35a0de435069bc19a',
 'JordK.tsv':'d20132d122abd83361e4e358747d339d0a8d22e696e98f29a7193edc720a5177',
 'latin.conllu':'010188e77944e87d959b578fb746b29c33c1b067dcc5652cbe13c60b40a6d0f6',
 'claim.html':'2d99d7b370f957b8150eec95086f28d78d6d7cbebc292cfa42a99a2725f7efd2'}
for n,h in required.items():
    # The mutable author-page metadata is provenance only, not a model input.
    if n=='claim.html' and not (R/n).exists():continue
    assert sha(R/n)==h,n
trans={'ZL':('ZL3b-n.txt','bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc'),
       'IT':('structure/IT2a-n.txt','7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5')}
for f,h in trans.values():assert sha(T/f)==h,f
M=dict(q.split(':') for q in 'a:a o:o e:e i:i y:j d:d k:k t:t l:l r:r n:n m:m s:s ch:cs sh:sz q:k th:t kh:k ph:p fh:f'.split())
assert len(M)==20
names=list(sorted(M))
alpha='abcdefghijklmnopqrstuvwxyz'
V='aeio'
ix={s:i for i,s in enumerate(names)}
runnable=['all','onset_residual','vowel_consonant']
seed=46240
Ns=10000
classes0=[[i for i in range(20)]]
classes1=[[ix[v]for v in names if v in grp]for grp in [{*V},set(M)-set(V)]]
classes2=[[ix[v]for v in names if v in grp]for grp in [{*V},set('nmrly'),set(M)-set(V)-set('nmrly')]]
outs=np.array([[alpha.index(M[s][0]),alpha.index(M[s][-1])]for s in names],dtype=np.int32)

def prepare_null(classes,bump):
    rng=random.Random(seed+bump)
    p=np.tile(np.arange(len(names),dtype=np.int32),(Ns,1))
    choices=[list(q) for q in classes]
    for i in range(Ns):
        for cl in choices:
            z=list(cl)
            rng.shuffle(z)
            p[i,cl]=z
    return outs[p]

nulls={k:prepare_null(c,j) for j,(k,c) in enumerate(zip(runnable,[classes0,classes2,classes1]))}
wordre=re.compile(r"^[^\W\d_]+$",flags=re.UNICODE)
latinflag="# source = Jerome's Vulgate, Matthew "
def fold(x):
    t=U.normalize('NFD',x.casefold())
    t=''.join(ch for ch in t if U.category(ch)!='Mn')
    return t if re.fullmatch(r'[a-z]+',t) else ''
def load_history(name):
    t=(R/(name+'.tsv')).read_text(encoding='utf-8-sig').splitlines()
    m=re.match(r'@locus = (\d+) ',t[0]);assert m
    n=int(m[1]); words=[]
    for i,row in enumerate(t[1:],2):
        k=row.split('\t')
        if len(k)<n+2:continue
        x=U.normalize('NFC',k[n+1].strip().casefold())
        if wordre.fullmatch(x):
            words.append((x,k[n],k[:n],k[-1],i))
    return words
hist={n:load_history(n)for n in ['JokK','MunchK','JordK']}
def latin():
    out=[]; in_matthew=False
    for l in (R/'latin.conllu').read_text().splitlines():
        if l.startswith('# source ='):
            in_matthew=l.startswith(latinflag)
            continue
        if l.startswith('#') or not in_matthew:continue
        t=l.split('\t')
        if len(t)==10 and t[0].isdecimal() and t[3]!='PUNCT' and wordre.fullmatch(t[1]):
            out.append(U.normalize('NFC',t[1].casefold()))
    assert len(out)>=6888,len(out)
    return out
La=latin()
N=3444
data={}
for n,hs in hist.items():
    ws=[fold(x)for x,*z in hs if fold(x)]
    assert len(ws)>=2*N,(n,len(ws))
    data[n]=(ws[:N],ws[N:2*N])
Lat=[fold(x) for x in La if fold(x)]
assert len(Lat)>=2*N
data['Vulgate_Matthew']=(Lat[:N],Lat[N:2*N])
allwords={n:{x for x,*z in h}for n,h in hist.items()}
words_folded={n:set(filter(bool,(fold(x)for x,*z in h)))for n,h in hist.items()}
books={}
Lm=[]
def mark(u):
    return [alpha.index(x)for x in u]
def matrices(tokens):
    C=np.zeros((26,26),dtype=np.float64)
    for t in tokens:
        s=mark(t)
        for a,b in zip(s,s[1:]): C[a,b]+=1.
    sm=C+.5
    return np.log2(sm/sm.sum(axis=1,keepdims=True)),int(C.sum())
for n,(train,test) in data.items():
    lm,den=matrices(train)
    C=Counter((a,b)for w in test for a,b in zip(mark(w),mark(w)[1:]))
    count=sum(C.values())
    assert len(train)==len(test)==N and count>0
    books[n]={'n_train':len(train),'n_test':len(test),'train_internal_letter_pairs':den,
                   'test_internal_letter_pairs':count,'self_next_slice_score':round(sum(lm[a,b]*mul for (a,b),mul in C.items())/count,8)}
    Lm.append(lm)

faces_pilot={'f1r','f2r','f3r','f50r','f50v'}
hold={n:{f'f{n}{i}'for i in 'rv'}for n in [22,83,111]}
allheld=set.union(*hold.values())
header=re.compile(r'^<(f\d+[rv]\d*)\.(\d+),.P0>\s*(.*)$')
def mine(f,sep):
    out=defaultdict(list);unknown=Counter()
    for l in f.read_bytes().decode('latin1').splitlines():
        m=header.fullmatch(l)
        if not m:continue
        k,n,s=m.groups()
        s=s.replace('<->','.').replace('<~>','.')
        s=re.sub(r'\[[^\]]*\]|@\d+;','?',re.sub(r'<[^>]*>','',s))
        if sep=='split':s=s.replace(',','.')
        for w in s.split('.'):
            w=w.strip()
            if not w:continue
            if not re.fullmatch(r'[a-z]+',w):
                unknown[k]+=1;continue
            out[k].append(w)
    return out,unknown
def regex_tokens(form,lab):
    dig='ch|sh|th|kh|ph|fh'
    if lab=='gallows_compounds_distinct':
        dig='cth|ckh|cph|cfh|'+dig
    return re.findall(dig+r'|[a-z]',form)
assert regex_tokens('cthy','author_digraph')==['c','th','y']
assert regex_tokens('cthy','gallows_compounds_distinct')==['cth','y']

def stats(W,mode):
    cw=Counter(W)
    C=Counter()
    hist=Counter()
    for w,y in cw.items():
        glyph=regex_tokens(w,mode)
        hist.update({g:c*y for g,c in Counter(glyph).items()})
        C.update({q:c*y for q,c in Counter(zip(glyph,glyph[1:])).items()})
    use={q:c for q,c in C.items()if set(q)<=set(names)}
    found=sum(use.values())
    if not found:return None
    X=[ix[a]for a,b in use]
    Y=[ix[b]for a,b in use]
    freq=np.array(list(use.values()),dtype=np.float64)/found
    r={}
    for n,lm in zip(data,Lm):
        real=float(np.sum(lm[outs[X,1],outs[Y,0]]*freq))
        rankings={}
        for k,arr in nulls.items():
            scores=np.sum(lm[arr[:,X,1],arr[:,Y,0]]*freq,axis=1)
            higher=int(np.sum(scores>=real-1.e-12))
            rankings[k]={'at_least_as_high':higher,'plus1_p':round((higher+1)/(Ns+1),8),
                         'delta_bits_better_than_null_mean':round(real-float(np.mean(scores)),8),
                         'null_q95':round(float(np.quantile(scores,.95)),8)}
        r[n]={'observed_bits_per_adjacent_decodable_edge':round(real,8),'nulls':rankings}
    return {'n_exact_words':sum(cw.values()),'n_whole_M0_eligible':sum(cnt for w,cnt in cw.items()if all(g in M for g in regex_tokens(w,mode))),
            'n_all_glyph_pairs':sum(C.values()),'n_scored_adjacent_edges':found,
            'opaque_symbols_counts':{a:b for a,b in hist.most_common()if a not in names},'reference_scores':r}

HU='aáeéiíoóöőuúüű'
front=set('eéiíöőüű')
back=set('aáoóuú')
def info(x):
    n=sum(x.values())
    if not n:return None
    a=Counter();b=Counter()
    for (i,j),k in x.items():a[i]+=k;b[j]+=k
    return round(sum(k/n*math.log2(k*n/(a[i]*b[j]))for (i,j),k in x.items()),8)
def mi(W,vowels,token=None,collapse=False):
    exact=Counter(W)
    d={}
    for base in ['tokens','types']:
        C=defaultdict(Counter)
        for w,n in exact.items():
            if base=='types':n=1
            t=regex_tokens(w,token)if token else list(w)
            seen=None
            for k,ch in enumerate(t):
                if ch not in vowels:continue
                if seen is not None:
                    a,j=seen
                    b=ch
                    if collapse:a,b=('front'if t0 in front else 'back'for t0 in (a,b))
                    z=(a,b)
                    C['all'][z]+=n
                    C['next_char' if k==j+1 else 'spans_other_sign'][z]+=n
                seen=ch,k
        d[base]={name:{'opportunities':sum(C[name].values()),'MI_bits':info(C[name]),
                      'ai_or_ai_reversed':C[name]['a','i']+C[name]['i','a']}for name in ('all','next_char','spans_other_sign')}
    return d
analysis={}
same_names=['daiin','ol','chedy','aiin','ar','chol','qokeey']
fixed_outputs={w:''.join(M[g] for g in regex_tokens(w,'author_digraph')) for w in same_names}
for n,(file,h) in trans.items():
    by_sep={}
    for sep in ['strict','split']:
        ww,unknown=mine(T/file,sep)
        pts={'all_P0':set(ww),'pilot':faces_pilot,'held_all':allheld,**{f'held_f{k}':v for k,v in hold.items()}}
        assert all(set(v)<=set(ww) for v in pts.values())
        out={}
        for name,L in pts.items():
            W=[w for k in sorted(L)for w in ww[k]]
            vdiag=mi(W,V,'author_digraph')
            # A compound is made only of non-vowel signs. Splitting those signs
            # cannot change whether a vowel pair is directly adjacent.
            assert vdiag==mi(W,V,'gallows_compounds_distinct')
            out[name]={'faces':len(L),'words_per_face_if_few':{f:len(ww[f])for f in sorted(L)} if name!='all_P0' else {},
                     'excluded_uncertain_groups':sum(unknown[f]for f in L),
                     'M0':{x:stats(W,x)for x in ('author_digraph','gallows_compounds_distinct')},
                     'EVA_vowel_MI':vdiag,
                     'literal_author_7_counts':dict(Counter(w for w in W if w in same_names))}
        by_sep[sep]=out
    analysis[n]=by_sep

h_results={}
examples={}
for n,data1 in hist.items():
    W=[x for x,*z in data1]
    g={(x,a,tuple(loc),tag)for x,a,loc,tag,i in data1[:500]if x in ['tőrben','világban','házában','kezdetében','mennyben'] and '.Ine' in tag}
    if n=='JokK':
        assert any(x=='tőrben' and p[2][0]=='1'for p in g for x in [p[0]])
        assert any(x=='világban' and p[2][0]=='2'for p in g for x in [p[0]])
    examples[n]=[{'editor_reading':x,'diplomatic_form':a,'location':loc,'label':tag}for x,a,loc,tag in sorted(g)]
    h_results[n]={'n_annotated_normal_forms_any':len(W),
                  'historical_vowel_MI_first_3444_no_accent_folding':mi(W[:N],HU),
                  'historical_front_back_MI_first_3444_no_accent_folding':mi(W[:N],HU,collapse=True),
                  'n_annotated_acc_or_plural_with_final_tk':sum(('.Acc'in tag and x.endswith('t'))or ('.Pl'in tag and x.endswith('k')) for x,a,loc,tag,i in data1),
                  'n_all_wordforms_ending_ascii_t_k':sum(x.endswith(('t','k')) for x in W),
                  'lexical_exact_counts_one_of_7':{w:W.count(v)for w,v in fixed_outputs.items()}}
h_results['Vulgate_Matthew']={'MI_for_first_3444':mi(Lat[:N],'aeiouy')}
final={'plan_sha256':plan,'source_SHA256':required,'official_eva_records':trans,
       'M0_as_printed':M,'M0_20_of_article_25':len(M),
       'equal_3444_word_lm_data':books,'normalization':'NFC then casefold; accent folding solely for shared a-z scoring; no gap bridging',
       'real_medieval_inessive_examples':examples,'ref_level_diagnostics':h_results,
       'literal_7_predictions':fixed_outputs,
       'n_draws_each':Ns,'null_fixed_seed_as_above':seed,
       'min_empirical_p_with_1000_draws_plus1':1/1001,
       'sites':analysis}
print(json.dumps(final,ensure_ascii=False,indent=2,sort_keys=True))
