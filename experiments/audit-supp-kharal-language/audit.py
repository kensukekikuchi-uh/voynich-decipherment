"""Audit R47 verified snapshots; independently parse, score and rerun boundaries."""
from argparse import ArgumentParser
from collections import Counter,defaultdict
from functools import lru_cache
from hashlib import sha256
from itertools import combinations,permutations,product
from pathlib import Path
from random import Random
from subprocess import run
from lxml import html
import re,unicodedata,json,fitz

S=Path(__file__).resolve().parent
P=ArgumentParser()
P.add_argument('root',type=Path)
P.add_argument('primary',type=Path)
P.add_argument('solver',type=Path)
X=P.parse_args()
PACK=X.root/'round47-kharal'
FILES={'ZL':X.root/'ZL3b-n.txt','IT':X.root/'calendar/IT2a-n.txt','RF':X.root/'calendar/RF1b-er.txt',
       'paper':X.primary/'47kh.htm','glossary':X.primary/'47D0.pdf','dictionary':X.primary/'47D2.pdf'}
FACES=('f1r','f34v','f88v')
IDS=((2,8,5,1,7,9,6),(10,11,6,3,7,4,12),(1,2,3,4,5,6,7))
def sha(b):return sha256(b).hexdigest()
def get(name):return json.loads((PACK/name).read_text())
def source():
    pp=html.HTMLParser(encoding='utf-8',no_network=True)
    root=html.fromstring(FILES['paper'].read_bytes(),parser=pp)
    tag=root.xpath("//div[@class='plain notranslate']")
    assert len(tag)==1
    vals=tag[0].text_content()
    assert sha(vals.encode())=='444f22ed74ef9b8711b1b3bf275452dd1fa9e3cccd66abbfa6029bf2218f0f60'
    sect=re.search(r'3\.2 Sentence and Paragraph-Level Decoding(.*?)3\.3 Grammar Validation',vals,re.S)[1]
    genera=re.search(r'3\.3 Grammar Validation(.*?)3\.4 Integration',vals,re.S)[1]
    native=re.findall(r'(?ms)^Folio (f[^ ]+)[^\n]*\n\s*^Voynich: ([a-z ]+)\u200b?$',sect)
    assert tuple(f for f,_ in native)==FACES and re.search(r'(?m)^Generated: ',genera)
    ids={};names={}
    for v,m in zip([native[i][1] for i in (2,0,1)],(IDS[2],IDS[0],IDS[1]),strict=True):
        for w,k in zip(v.split(),m,strict=True):
            assert (w not in ids or ids[w]==k) and (k not in names or names[k]==w)
            ids[w]=k;names[k]=w
    assert len(ids)==len(names)==12
    return {i:names[i] for i in sorted(names)}, {'native_loci':[[f,len(words.split())] for f,words in native],
              'generated_only':len(re.findall(r'(?m)^Generated: ',genera)),
              'author_segmentation': bool(re.search('manually transcribed and clustered',vals)),
              'f67r_dalsh_claim': 'dalsh repeated near crescent symbols' in vals}

ROW=re.compile(r'^<(f\d+[rv]\d*|fRos)\.(\d+),.(\w+)>\s+(.*)$')
MARK=re.compile(r'<[^>]*>')
def parse(v):
    out=defaultdict(list)
    for line in FILES[v].read_bytes().decode('latin1').splitlines():
        m=ROW.match(line)
        if not m:continue
        panel,locus,k,raw=m.groups()
        out[re.sub(r'(?<=[rv])\d+$','',panel)].append((panel,int(locus),k,raw))
    return out

def fragments(raw,mode):
    # The standard uses two types of drawing interruption. Do not confuse an
    # actual | with a synthetic delimiter. For the original parser compare separately.
    if mode=='original':
        return MARK.sub('',raw.replace('<->','|').replace('<!figure>','|')).split('|')
    return tuple(MARK.sub('',p) for p in re.split(r'<(?:-|~|!figure)>',raw))
def columns(records,join,style='corrected'):
    return [tuple(x for x in re.split(r'[.\s]+',p.replace(',','' if join else '.')) if x)
             for a,b,c,raw in records for p in fragments(raw,style)]
def win(seq):return [seq[i:i+7] for i in range(len(seq)-6)]
def concatenated(xs):return tuple(x for y in xs for x in y)
def uniform(sets):
    ab,ac,bc=sets
    def pick(c,ii):return tuple(c[i] for i in ii)
    # Compare complete candidate words, not original meanings.
    s6=[[pick(x,t) for x in s]for s,t in zip(sets,((6,4),(2,4),(5,6)))]
    sA=Counter(s6[0]);sB=Counter(s6[1])
    nAB=sum(n*sB[x]for x,n in sA.items())
    sC=Counter(bc)
    nABC=0
    for a,b in product(ab,ac):
        if (a[6],a[4])!=(b[2],b[4]):continue
        nABC+=sC[a[3],a[0],b[3],b[5],a[2],a[6],a[4]]
    return nAB,nABC

def wild(w):return w if re.fullmatch('[a-z]+',w) else '*'
def broad(records):
    # Separate implementation: build all independent choices per run of
    # uncertain boundaries, compose possible local windows from per-part edges.
    spans=[]; pending=[]
    for _,_,_,raw in records:
        for part in fragments(raw,'corrected'):
            pending += [tuple(t.split(',')) for t in part.split('.')if t]
    def visit(i,j,words):
        run=pending[i]
        for e in range(j+1,len(run)+1):
            nextwords=words+(''.join(run[j:e]),)
            if len(nextwords)==7:
                yield nextwords
            elif e<len(run):
                yield from visit(i,e,nextwords)
            elif i+1<len(pending):
                yield from visit(i+1,0,nextwords)
    return [v for i,x in enumerate(pending) for j in range(len(x)) for v in visit(i,j,())]

def projection(x,positions,r):
    return {tuple(w[k] for k in positions) for z in x for w in [z[::-1]if r else z]}

def word_test(parsed,vocab):
    q=get('groups.json'); cited=get('literals.json')
    ret={}
    bcs={}; extras={}
    targets=[tuple(vocab[k] for k in ids)for ids in IDS]
    for v,gr in parsed.items():
        ret[v]={}
        broadness=[broad(gr[f])for f in FACES]
        for sense,t in zip(FACES,broadness):
            assert len(t)>0
        bcs[v]=[len(broadness[0]),len(broadness[1]),len(broadness[2])]
        extras[v]={f:dict(records=len(gr[f]),marks=
                           {x:sum(row[-1].count(x)for row in gr[f])for x in ['<->','<~>','|','<!figure>']},
                          registers=Counter(row[2]for row in gr[f]))for f in (*FACES,'f67r')}
        for join in (False,True):
            k='join'if join else 'split'
            native=[columns(gr[f],join)for f in FACES]
            by_line=[concatenated([win(x) for x in face])for face in native]
            by_face=[win(concatenated(face)) for face in native]
            for s,vals in [('line',by_line),('face',by_face)]:
                sizes=list(map(len,vals)); ab,abc=uniform(vals)
                assert sizes==q[f'{v}/{k}/{s}']['windows'] and ab==abc==q[f'{v}/{k}/{s}']['perfect']==0
                ret[v][k+'/'+s]=dict(windows=sizes,AB=ab,ABC=abc)
            allc={}
            for sty in ('original','corrected'):
                ws={f:columns(rr,join,sty)for f,rr in gr.items()}
                idsct=Counter()
                lit=nplaces=ni=0
                for lines in ws.values():
                    w=concatenated(lines)
                    idsct.update(w)
                    ni+=len(w)
                    cand=win(w)
                    nplaces+=len(cand)
                    lit+=sum(p in targets for p in cand)
                assert lit==0
                allc[sty]={'n_token_positions':ni,'matches':lit,'candidate_windows':nplaces,
                           'column_exact_ids_with_any_occurrence':sum(bool(idsct[term])for term in vocab.values())}
                if sty=='original':
                    assert ni==cited[f'{v}/{k}']['n'],(v,k,ni,cited[f'{v}/{k}']['n'])
            ret[v][k+'/literal_all']=allc
        # Scope of "no literal dalsh at the indicated crescent convention".
        ret[v]['f67r_ID5_raw']={p: ''.join(concatenated(columns([row for row in gr['f67r']if row[0]==p],False))).count(vocab[5])
                                      for p in ['f67r1','f67r2']}
    masksets={key:([tuple(map(wild,w)) for w in broad(parsed[key][FACES[1]])],
                  [tuple(map(wild,w)) for w in broad(parsed[key][FACES[2]])]) for key in parsed}
    check={}
    for vb,vc in product(parsed,repeat=2):
        for b,c in product((0,1),repeat=2):
            s=projection(masksets[vb][0],(3,5,2,4),b)
            t=projection(masksets[vc][1],(2,3,5,6),c)
            n=sum(all(a==z or '*'in (a,z)for a,z in zip(xx,yy))for xx,yy in product(s,t))
            assert [len(s),len(t),n]==get('audit.json')['cross']['BC'][f'{vb}{b}/{vc}{c}']
            check[f'{vb}{b}/{vc}{c}']=[len(s),len(t),n]
    total=[2*sum(x[i]for x in bcs.values())for i in range(3)]
    assert total==q['broad/reversals']['windows'] and not any(n[-1]for n in check.values())
    return dict(by_ed=ret,broad_window_types=total,broad_BC=check,markers=extras)

def stream_parts(parsed,v,mode):
    def beam(word):
        if re.fullmatch('[a-z]+',word):return word
        y=re.sub(r'\[([^:\]]+)[^\]]*\]',r'\1',word)
        y=re.sub(r'@\d+;','?',y.translate(str.maketrans('','','{}')))
        y=''.join(c if 'a'<=c<='z' else '?' for c in y)
        return ('#'*max(1,len(y)) if mode=='strict'
                else y.replace('?','#')if mode=='first' else y)
    return tuple(''.join(beam(w)for row in columns(parsed[v][f],False)for w in row)for f in FACES)

def match(s,t):
    return len(s)==len(t) and all(c!='#' and (c==a or a=='?')for a,c in zip(s,t))
def matches(s,t):return [j for j in range(len(s)-len(t)+1)if match(s[j:j+len(t)],t)]
def naive(a,b,c,m):
    ok=set()
    for q in combinations(range(len(c)+1),8):
        z=tuple(c[i:j]for i,j in zip(q,q[1:]))
        if min(map(len,z))<m or '#' in ''.join(z):continue
        bseq=z[5]+z[2]+z[6]+z[3]
        if not any(2*m<=j<=len(b)-m-len(bseq)for j in matches(b,bseq)):continue
        mid=z[4]+z[0]+z[6]
        p,q6=matches(a,z[1]),matches(a,z[5])
        if p and q6 and any(p[0]+len(z[1])+m<=j<=q6[-1]-len(mid)-m for j in matches(a,mid)):ok.add(q)
    return ok

def morph(v,w):
    # Variant prefix recursion, consider source word order fixed to least free
    # constraint, enumerate exact infinite-domain bounded automatically by
    # suffixes. Distinct from the common substrings domain solver.
    equations=tuple(sorted(zip(v,w),key=lambda x:(len(x[1]),-len(x[0]),x)))
    def visit(n,x,k,j,d):
        if k==len(x[0]):
            if j!=len(x[1]):return
            if n+1==len(equations):yield d
            else:yield from visit(n+1,equations[n+1],0,0,d)
            return
        c=x[0][k]
        if c in d:
            u=d[c]
            if x[1].startswith(u,j):yield from visit(n,x,k+1,j+len(u),d)
        else:
            for z in range(j,len(x[1])+1):
                yield from visit(n,x,k+1,z,{**d,c:x[1][j:z]})
    yield from visit(0,equations[0],0,0,{})

def spaceless(parsed,vocab):
    rng=Random(911472)
    toys=[]
    for m in (1,2,3):
        for num in range(16):
            w=[''.join(rng.choice('aab')for _ in range(m+(num==0)))for k in range(12)]
            a,b,c=[''.join(w[i-1] for i in ids)for ids in IDS]
            if num%4==0:a=rng.choice('ab')+a[1:]
            if num%4==1:a=a[:2*m]+'?'+a[2*m+1:]
            if num%4==2:b=b[:4*m]+'#'+b[4*m+1:]
            if num%4==3:c=c[:3*m]+'#'+c[3*m+1:]
            toys.append((m,a,b,c))
    modes=[(v,i)for v in parsed for i in (['strict','first'] if v=='ZL'else ['strict','wildA'])]
    manifest=[(m,*stream_parts(parsed,v,k))for v,k in modes for m in (3,2,1)]
    stdin=''.join(f'{m} {a} {b} {c}\n' for m,a,b,c in toys+manifest)
    out=run([X.solver.resolve()],input=stdin,text=True,capture_output=True,check=True,timeout=110).stdout.splitlines()
    cc=[]
    for l in out:
        n,*z=map(int,l.split()); q={tuple(z[i:i+8])for i in range(0,len(z),8)}
        assert len(q)==n==len(z)//8
        cc.append(q)
    assert len(cc)==len(toys)+len(manifest)
    for a,z in zip(toys,cc[:len(toys)]):
        m,*t=a
        assert naive(*t,m)==z,(m,t,z)
    exp=get('spaceless.json');era=get('erasing.json');ext=get('extended.json')
    output={}; keys=Counter()
    for i,((m,a,b,c),cs) in enumerate(zip(manifest,cc[len(toys):],strict=True)):
        v,k=modes[i//3]; tag=v+'/'+k
        src=[a,b,c]; z=exp[tag]
        assert [len(t)for t in src]==z['lengths'] and [t.count('#')for t in src]==z['gaps'] and [t.count('?')for t in src]==z['wild']
        expected=z['scores'][i%3]
        x=output.setdefault(tag,{'sums':[sha(x.encode())for x in src],'lengths':z['lengths'],'scores':[]})
        p=Counter(z[-1]-z[0]for z in cs)
        # Comparisons still treat each cut tuple as one, irrespective of A/B multiplicity.
        assert len(cs)==expected['segmentations'] and len({a[0]for a in cs})==expected['distinctStarts']
        assert p=={int(k):v for k,v in expected['nCHist'].items()}
        x['scores'].append({'m':m,'cuts':len(cs),'starts':expected['distinctStarts'],'width':max(p,default=0)})
        if m==1:
            old={tuple(r[0]):(r[1],r[3])for r in era[tag]['cutLog']}
            assert set(old)==cs
            news=[]
            for zz in sorted(cs):
                words=tuple(c[j:n]for j,n in zip(zz,zz[1:]))
                v=tuple(vocab[i]for i in IDS[2])
                maps=list(morph(v,words))
                assert bool(maps)==old[zz][1] and tuple(old[zz][0])==words
                for d in maps:
                    z=[''.join(d[c]for c in vocab[i])for i in IDS[0]]
                    assert all(z) and not matches(a,''.join(z))
                    keys[' '.join(z)]+=1
                if maps:news.append((zz,len(maps)))
            assert news==[(tuple(r[0]),r[1]['A_no_occurrence'])for r in ext[tag]]
            x['pass_C_but_not_A']=news
    return dict(by_mode=output,unique_A_sequences=len(keys),all_conditional_map_instances=sum(keys.values()),small_bruteforce=len(toys))

def lex():
    with fitz.open(FILES['glossary']) as doc:
        t=[l for p in doc for l in p.get_text().splitlines()]
        def f(x):return ''.join(c for c in unicodedata.normalize('NFD',x.casefold())if not unicodedata.combining(c))
        rec={s:sum(bool(re.search(r'\b'+s+r'\b',f(l)))for l in t)for s in ['kal','leaf','leaves','foliage']}
        p78=doc[77].get_text()
        assert re.search(r'kal SWr Pl:',p78) and 'enclosure' in p78.lower()
        p120=doc[119].get_text()
        assert 'lär Pl: lär.'in p120 and 'yär SWr SCa SEb'in p120
    return dict(Brisco_folded_lines=rec, Nebel_visual_PDF_pages=[54,112,170,171])

if __name__=='__main__':
    pins=get('SOURCES.json')
    assert all(sha(p.read_bytes())==pins[k]['sha256']for k,p in FILES.items())
    vocab,scope=source()
    data={'scope':scope,'window_check':word_test({v:parse(v)for v in ('ZL','IT','RF')},vocab),
          'spaceless_check':spaceless({v:parse(v)for v in ('ZL','IT','RF')},vocab),'lexical':lex()}
    print(json.dumps(data,indent=2,ensure_ascii=False,sort_keys=True))
