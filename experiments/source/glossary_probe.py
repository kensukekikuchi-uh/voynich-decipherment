#!/usr/bin/env python3
"""Test the word, page and context claims of Schechter's Voynich proposal.
Run with python3 glossary_probe.py --fetch. No foreign code is run; data only.
"""
import os,sys,re,json,random,statistics,hashlib,itertools,urllib.request,zipfile,html,unicodedata
from collections import Counter,defaultdict
from pathlib import Path
from math import comb
from fractions import Fraction
HERE=Path(__file__).resolve().parent
D=Path(os.environ.get("VOY_SOURCE_DATA",HERE/"inputs"))
REVS=['bc906cd9b2206081f3d41276ae46d768f7f57094','71f2f3c91e9113d285ab21e024f1dd70c1f43c44']
URLS={s+'.zip':'https://codeload.github.com/scott-schechter/voynich-decoded/zip/'+s for s in REVS}
URLS.update({str(i)+'_.html':'https://penelope.uchicago.edu/Thayer/L/Roman/Texts/Celsus/'+str(i)+'*.html' for i in range(2,9)})
def fetch():
    D.mkdir(exist_ok=True,parents=True)
    for fn,url in URLS.items():
        if not (D/fn).exists():(D/fn).write_bytes(urllib.request.urlopen(url,timeout=90).read())

def read_data(rev):
    with zipfile.ZipFile(D/(rev+'.zip')) as z:
        assert z.comment.decode()==rev
        def get(n):return z.read(next(p for p in z.namelist() if p.endswith('/'+n))).decode('utf-8')
        g=json.loads(get('glossary-export.js').split('=',1)[1].strip().rstrip(';'))
        return g,get('eva_takahashi.txt')

def strip(w):
    # Replicate the tokenizer in decode.js, not a blanket deletion of substrings.
    return ''.join(t for t in re.findall('cth|cph|cfh|ckh|sh|ch|ii|ee|.',re.sub(r'[.<>%$\s]','',w)) if t not in {'cth','cph','cfh','ckh'})

def lines(txt,prose=False):
    for l in txt.splitlines():
        m=re.match(r'^<(f\d+[rv]\d?)\.(\d+),([^>]+)>\s+(.+)',l)
        if not m:continue
        p,n,typ,raw=m.groups()
        if prose and not typ.startswith(('+P','@P')):continue
        raw=re.sub(r'<[^>]*>|\{[^}]*\}','',raw.replace('<->','.'))
        words=[re.sub(r'[<>%$?*!{}\[\]()]','',w).strip() for w in re.split(r'\.+',raw) if re.sub(r'[?*!]','',w).strip()]
        if words:yield p+'.'+n,words
def leaf(l):return int(re.search(r'\d+',l)[0])
def p_all(pop,counts,n):
    """Exact chance of drawing at least one of EACH named class in n positions,
    when labels are permuted over a fixed population of word slots without replacement.
    This is an illustrative null, not a p-value for an after-the-fact word selection."""
    den=comb(pop,n)
    return float(sum(Fraction((-1)**j*comb(pop-sum(sub),n),den)
                     for j in range(len(counts)+1) for sub in itertools.combinations(counts,j)))

def plant(pg,rows,gl):
    names=['THUS','FUMUM','TARTARUM','FILUM','FOCAR','AMARA','OLEUM','LAIN']
    out={}
    for group,pp in [('all',pg),('first_56_numeric',{k:v for k,v in pg.items() if leaf(k)<=56})]:
        counts=sum(pp.values(),Counter())
        n=sum(pp['f33v'].values())
        by={}
        for m in [3,5,8]:
            t=names[:m]
            seen=[k for k in pp if all(x in pp[k] for x in t)]
            by[m]=dict(terms=t,pages=seen,slot_shuffle_f33v=p_all(sum(counts.values()),[counts[x] for x in t],n),
                       expected_matching_pages=sum(p_all(sum(counts.values()),[counts[x] for x in t],sum(r.values())) for r in pp.values()))
        out[group]=dict(n=len(pp),tokens=sum(counts.values()),f33v_size=n,counts={x:counts[x] for x in names},tests=by)
    targets=['BAIN','GARUM','AURUM']
    out['negative_terms_first_six']={k:{t:pg[k][t] for t in targets} for k in 'f1v f2v f3v f33v f38r f15r'.split()}
    out['loci']=[[k,i+1,w,gl[w]] for k,ws in rows.items() for i,w in enumerate(ws)
        if (k.startswith('f33v.') and gl[w] in names[:5]) or (k.startswith('f38r.') and gl[w] in targets)]
    return out
def coverage(rev,prose=False):
    g,txt=read_data(rev)
    rows=dict(lines(txt,prose))
    f=Counter(w for l in rows.values() for w in l)
    base={w:strip(w) for w in f}
    gl={w:g.get(w,g.get(base[w])) for w in f}
    pg=defaultdict(Counter)
    for k,ws in rows.items():pg[k.split('.')[0]].update(gl[w] for w in ws)
    def hits(keys):return sum(f[w] for w in f if w in keys or base[w] in keys)
    def places(w):return next((k,ws.index(w)+1) for k,ws in rows.items() if w in ws)
    best=dict(f.most_common(len(g)))
    # Opaque labels, same keys. Coverage cannot depend on a proposed meaning.
    labels=list(g.values());rng=random.Random(331155);rng.shuffle(labels)
    blind=dict(zip(g,labels))
    randomized={w:blind.get(w,blind.get(base[w])) for w in f}
    assert hits(g)==sum(f[w] for w in f if randomized[w])
    eligible=[w for w in f if w in g and w!=base[w] and base[w] in g]
    bad=[w for w in eligible if g[w]!=g[base[w]]]
    d=dict(revision=rev,prose_only=prose,dictionary=len(g),distinct_glosses=len(set(g.values())),pages=len(pg),
           lines=len(rows),types=len(f),tokens=sum(f.values()),direct=sum(f[w] for w in f if w in g),
           entries_seen=sum(w in f for w in g),covered=hits(g),fully_covered_lines=sum(all(gl[w] for w in l) for l in rows.values()),
           direct_top_k=sum(best.values()),top_k_plus_fallback=hits(best),shuffled_covered=hits(blind),
           changed_glosses_at_tokens=sum(f[w] for w in f if gl[w]!=randomized[w]),
           null_strips_comparable=len(eligible),null_strips_occurrences=sum(f[w] for w in eligible),
           contradictory_strips=len(bad),contradictory_occurrences=sum(f[w] for w in bad),
           examples=[(w,g[w],places(w),base[w],g[base[w]],places(base[w]),f[w]) for w in bad if base[w] in f])
    d['parity']={}
    for parity in (0,1):
        train=Counter(w for k,v in rows.items() if leaf(k)%2==parity for w in v)
        test=f-train
        top=dict(train.most_common(len(g))) # ties: first seen in training, never test frequency
        d['parity']['train_' + ('odd' if parity else 'even')]=dict(train_size=sum(train.values()),
            train_types=len(train),test_size=sum(test.values()),test_types=len(test),
            known_type_only=sum(n for w,n in test.items() if w in train),
            top_k_exact=sum(n for w,n in test.items() if w in top),
            top_k_plus_fallback=sum(n for w,n in test.items() if w in top or base[w] in top))
    if not prose:d['botanical']=plant(pg,rows,gl)
    return d,rows,gl
# Context check against the Latin of Celsus. Use only forms present both in the
# reference and as proposed glosses. No dependency on particular word glosses being guessed true.
def norm(word):
    return unicodedata.normalize('NFKD',word or '').lower().replace('v','u').replace('j','i').replace('æ','ae').replace('œ','oe')
def latin(i):
    h=(D/(str(i)+'_.html')).read_text(encoding='utf8')
    h=h.split('</H1>',1)[1].split('<HR CLASS="endnotes">',1)[0]
    h=re.sub(r'<!--.*?-->',' ',h,flags=re.S)
    h=re.sub(r'<A CLASS="(?:sec|subsec|chapter)"[^>]*>.*?</A>|<SPAN CLASS="pagenum">.*?</SPAN>',' ',h,flags=re.S)
    h=html.unescape(re.sub('<[^>]+>',' ',h))
    return re.findall('[a-z]+',norm(h))
def context(rows,gl):
    books={i:latin(i) for i in range(2,9)}
    train=[x for i,x in books.items() if i not in (5,6)]
    controls=[x for i,x in books.items() if i in (5,6)]
    bypage=defaultdict(list)
    for k,row in rows.items():bypage[k.split('.')[0]].extend(norm(gl[w]) for w in row)
    vocab=set(norm(w) for w in gl.values()) & set(w for page in train for w in page)
    # Keep exact-length gaps for words outside the matched vocabulary. No bridging.
    def chunks(seq):
        return [[w if w in vocab else None for w in row[i:i+120]] for row in seq for i in range(0,len(row),120)]
    def pair_tables(seqs,win):
        return {(a,b) for row in seqs for i,a in enumerate(row) if a in vocab for b in row[i+1:i+1+win] if b in vocab}
    def test(seq,win):
        ref=pair_tables(train,win)
        if win>1:ref=ref|{(b,a) for a,b in ref}
        # Preserve page/short block membership, gaps and the tested vocabulary multiset in every shuffle.
        blocks=chunks(seq);gold=[];obs=[]
        for row in blocks:
            ids=[i for i,w in enumerate(row) if w is not None]
            edges=[(k,h) for k,i in enumerate(ids) for h in range(k+1,min(len(ids),k+1+win)) if ids[h]-i<=win]
            if not edges:continue
            obs.append([row[i] for i in ids])
            gold.append(edges)
        def score():return sum((ws[i],ws[j]) in ref for ws,e in zip(obs,gold) for i,j in e)
        actual=score()
        rng=random.Random(788834);draw=[]
        for _ in range(499):
            for ws in obs:rng.shuffle(ws)
            draw.append(score())
        den=sum(len(e) for e in gold)
        return dict(eligible_pairs=den,real_hits=actual,rate=actual/den,shuffled_mean=statistics.mean(draw),
                    shuffled_2p5_97p5=[sorted(draw)[12],sorted(draw)[486]],upper_tail=(1+sum(x>=actual for x in draw))/500)
    return dict(reference_sizes={i:len(q) for i,q in books.items()},common_vocabulary=len(vocab),
                comparisons={name:{k:test(v,win) for k,v in [('glossed',bypage.values()),('positive',controls)]}
                for name,win in [('ordered_neighbors',1),('unordered_window_8',8)]})
if __name__=='__main__':
    if '--fetch' in sys.argv:fetch()
    out=dict(inputs={n:dict(url=u,sha256=hashlib.sha256((D/n).read_bytes()).hexdigest()) for n,u in URLS.items()})
    for tag,rev in zip(['initial','later'],REVS):
        d,rows,gl=coverage(rev)
        out[tag]=d
        out[tag+'_prose']=coverage(rev,True)[0]
        if tag=='initial':
            assert d['covered']==33247 and d['tokens']==37886 and d['dictionary']==3648
            out['latin']=context(rows,gl)
        print(tag,{k:v for k,v in d.items() if k not in ('botanical',)})
    print('Latin controls',out['latin'])
    (HERE/'glossary_results.json').write_text(json.dumps(out,ensure_ascii=False,indent=2,allow_nan=False)+'\n')
