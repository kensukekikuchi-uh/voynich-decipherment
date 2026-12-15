#!/usr/bin/env python3
"""Independent test of Hauer–Kondrak 2016, §§3.2,5.2,5.4. Python 3.10+, stdlib.
No submitted translation is assumed true. Use public transcriptions and lexical controls.
First run: python probe.py --fetch; later: python probe.py
"""
import sys,re,random,json,io,hashlib,math,itertools,urllib.request,collections,zipfile,os,statistics
from pathlib import Path
from collections import Counter,defaultdict
from math import sqrt,log
import xml.etree.ElementTree as ET
HERE=Path(__file__).resolve().parent
D=Path(os.environ.get("VOY_SOURCE_DATA",HERE/"inputs"))
URLS={
'643b881b2937bae8193814d8ff5d6e99a48bf7c5.zip': ('https://codeload.github.com/sravanareddy/deciphervoynich/zip/643b881b2937bae8193814d8ff5d6e99a48bf7c5','c33644b563e4b3249c7c11a17b93d55390f499da33f9f7b79e31aa3f79672c91'),
'UDHR.zip': ('https://raw.githubusercontent.com/nltk/nltk_data/gh-pages/packages/corpora/udhr2.zip','0796c314b09a930c989c6f9d93d226af9af13feccd88496e196c743dd266c7f3'),
'db6c5c9b46b8f39346f10915ddb1a70dcd429901.zip': ('https://codeload.github.com/openscriptures/morphhb/zip/db6c5c9b46b8f39346f10915ddb1a70dcd429901','607f76d5def08654c2ef59ac1d318794cec7fcf6c9f3c6c445adfc9d35467c8a'),
'IT2a-n.txt': ('https://www.voynich.nu/data/IT2a-n.txt','7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5'),
'CD2a-n.txt': ('https://www.voynich.nu/data/CD2a-n.txt','edc18e6de699c50d575925d4f469685ccbbe22c9755b9b8a3b002f83253cbde5'),
'ZL3b-n.txt': ('https://www.voynich.nu/data/ZL3b-n.txt','bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc')
}
def fetch():
    D.mkdir(exist_ok=True,parents=True)
    for fn,(url,want) in URLS.items():
        src=D/fn
        if not src.exists(): src.write_bytes(urllib.request.urlopen(url, timeout=120).read())
        got=hashlib.sha256(src.read_bytes()).hexdigest()
        if got!=want: print('WARNING: changed input',fn,got,file=sys.stderr)

def flatten(rows):return [w for row in rows for w in row]
def bag(w):return ''.join(sorted(w))
def pattern(w):return tuple(sorted(Counter(w).values(),reverse=True))
def profile(ws):return Counter(map(pattern,ws))
def dist(x,y):
    bc=sum(sqrt(n*y[k]) for k,n in x.items())/sqrt(sum(x.values())*sum(y.values()))
    return -log(bc) if bc else float('inf')

def rks(name):
    with zipfile.ZipFile(D/'643b881b2937bae8193814d8ff5d6e99a48bf7c5.zip') as z:
        return z.read(next(s for s in z.namelist() if s.endswith('/'+name))).decode()
def rkpages(name):
    ann=rks(name+'.ann.wds')
    out=defaultdict(list)
    for ln in ann.splitlines():
        if not ln.startswith('<'):continue
        fol=ln[1:].split()[0]
        out[fol].extend(ln.split('>',1)[1].split())
    return out
def ivt(file,names=None,split=True):
    out=defaultdict(list)
    for ln in (D/file).read_text('latin1').splitlines():
        m=re.match(r'^<(f[^.>]+)\.([^>]+)>\s*(.*)$',ln)
        if not m: continue
        fol,code,p=m.groups()
        if names and fol not in names: continue
        p=re.sub(r'<[^>]+>','',p.replace('<->','.'))
        p=re.sub(r'\[([^:\]]+):[^\]]+\]',r'\1',p)
        p=re.sub(r'@\d+;','?',p)
        p=p.replace('{','').replace('}','').replace("'",'').replace(',','.' if split else '')
        out[fol].extend(x for x in p.split('.') if x)
    return out
def bench(w):
    for old,new in [('ckh','K'),('cth','T'),('cph','P'),('cfh','F'),('ch','C'),('sh','S')]:w=w.replace(old,new)
    return w
def udhr():
    out={}
    with zipfile.ZipFile(D/'UDHR.zip') as z:
        for k in z.namelist():
            if k.endswith('.txt'):
                ws=re.findall(r'[^\W_\d]+',z.read(k).decode().lower())
                if ws:out[Path(k).stem]=ws
    return out
def lexicon():
    out={}
    with zipfile.ZipFile(D/'db6c5c9b46b8f39346f10915ddb1a70dcd429901.zip') as z:
        for k in z.namelist():
            if '/wlc/' not in k or not k.endswith('.xml') or k.endswith('/VerseMap.xml'):continue
            root=ET.fromstring(z.read(k))
            # Retain ketiv; exclude notes and qere alternates. No morphology is used.
            vs=[]
            for v in root.findall('.//{*}verse'):
                ws=[re.sub('[^א-ת]','',x.text or '') for x in v.findall('./{*}w')]
                if ws:vs.append([w for w in ws if w])
            out[Path(k).stem]=vs
    assert len(out)==39 and len(out['Gen'])>1000
    return out
def co_occ(ws):
    # Invariant under bijective substitution and word-internal transposition.
    counts=Counter();pairs=Counter()
    for w in ws:
        unique=sorted(set(w));counts.update(unique);pairs.update(itertools.combinations(unique,2))
    n=len(ws); cells=[]
    for (a,b),nab in pairs.items():
        na,nb=counts[a],counts[b]
        if na>nb:na,nb=nb,na;a,b=b,a
        if na<.1*n or nb>=n:continue
        cells.append((nab/na-nb/n,a,b,nab,na,nb))
    if not cells:return None
    excess,a,b,nab,na,nb=max(cells)
    return dict(x=a,y=b,n=len(ws),co=nab,x_words=na,y_words=nb,
                y_given_x=nab/na,y_overall=nb/n,excess=excess)
def letter_profiles(words):
    d=defaultdict(list)
    for sym in sorted(set(''.join(words))):d[tuple(w.count(sym) for w in words)].append(sym)
    return d
def keys(cx,pt):
    c=letter_profiles(cx);p=letter_profiles(pt)
    if {k:len(v) for k,v in c.items()}!={k:len(v) for k,v in p.items()}:return []
    choices=[list(itertools.permutations(p[k])) for k in c]
    return [dict(zip(flatten(c.values()),flatten(p))) for p in itertools.product(*choices)]
def crib_upper(ws,key,labels):
    # Necessary, not sufficient: each unseen symbol may be assigned afresh per token (still injective within that token).
    # This optimistic bound does NOT require the key to be shared across words, except for known symbols.
    # Therefore coverage cannot be higher under a global injective extension.
    def residual(w,alphabet):
        seen=[a for a in w if a in alphabet]; unknown=[a for a in w if a not in alphabet]
        return bag(seen),pattern(unknown)
    possible=set()
    pt=set(key.values())
    for w in labels:possible.add(residual(w,pt))
    cols=Counter()
    seen_eligible=Counter()
    for w,n in Counter(ws).items():
        k=[key[c] for c in w if c in key];u=[c for c in w if c not in key]
        eligible=not u
        cond=(bag(k),pattern(u)) in possible
        group='fixed' if eligible else 'free'
        cols['n']+=n;cols[group]+=n;cols['max_dictionary_hits']+=cond*n
        cols[group+'_hits']+=cond*n
        if not cond:seen_eligible[w]+=n
    cols['upper']=cols['max_dictionary_hits']/cols['n']
    cols['fixed_rate']=cols['fixed_hits']/max(1,cols['fixed'])
    cols['bad']=seen_eligible.most_common(12)
    return dict(cols)
def simple_hit(ws,key,labels):
    return sum(n for w,n in ws.items() if bag([key[c] for c in w]) in labels)
def top4(ws,stats):
    s=profile(ws)
    return sorted((dist(s,y),k) for k,y in stats.items())[:4]
def group_proof(ws):
    seed=random.Random(87425)
    alphabet=sorted(set("".join(ws)))
    emitted=[]
    for w in ws:
        src=sorted(set(w))
        key=dict(zip(src,seed.sample(alphabet,len(src))))
        encoded=''.join(key[c] for c in w)
        emitted.append(encoded)
    assert profile(emitted)==profile(ws)
    return emitted
def run():
    r=defaultdict(dict);btxt=rks("voy.b.paged.wds")
    b=btxt.split();pages=rkpages("voy.b");allpages=rkpages("voy")
    assert (len(pages),len(b),len(btxt),len(set(''.join(b))))==(43,17597,95465,35)
    assert b==flatten(pages.values())
    r["data"]={'rk_b':dict(pages=len(pages),tokens=len(b),size=len(btxt),symbols=len(set(''.join(b))),types=len(set(b))),"sha256":{k:hashlib.sha256((D/k).read_bytes()).hexdigest() for k in URLS}}
    i=ivt('IT2a-n.txt',pages); it=flatten(i.values())
    assert {k:len(v) for k,v in i.items()}=={k:len(v) for k,v in pages.items()}
    u=udhr();u_stats={k:profile(ws) for k,ws in u.items()}
    r['data']['udhr_nonempty']=len(u)
    c=ivt('CD2a-n.txt')
    trans={'RK_B_Currier':b,'RK_IT_EVA':it,'RK_IT_EVA_bench':[bench(w) for w in it],
           'ZL_EVA_split':flatten(ivt('ZL3b-n.txt',pages,True).values()),
           'ZL_EVA_join':flatten(ivt('ZL3b-n.txt',pages,False).values()),
           'RK_225_all':flatten(allpages.values()), 'CD_native':flatten(c.values()),
           'RK_B_noise':group_proof(b)}
    for k,ws in trans.items():r['ranks'][k]=dict(tokens=len(ws),types=len(set(ws)),first4=top4(ws,u_stats),pair=co_occ(ws))
    # A control that preserves every token and every internal character, but destroys adjacency.
    t=b.copy();random.Random(20261215).shuffle(t)
    assert profile(b)==profile(t)
    # A control that discards all original letter identities independently per token.
    assert r['ranks']['RK_B_Currier']['first4']==r['ranks']['RK_B_noise']['first4']
    # Sample the sensitivity to which pages/tokens remain, using paired page bootstrap.
    rng=random.Random(6147); columns=['RK_B_Currier','RK_IT_EVA']
    for k,pg in zip(columns,[pages,i]):
        v=[profile(seq) for seq in pg.values()]
        deltas=[];n=1000
        for _ in range(n):
            f=Counter()
            for j in rng.choices(v,k=43):f.update(j)
            deltas.append(dist(f,u_stats['mly_arab'])-dist(f,u_stats['heb']))
        r['ranks'][k]['paired_languages_bootstrap']=dict(samples=n,heb_beats_mly=sum(x>0 for x in deltas),delta_2p5_97p5=[sorted(deltas)[24],sorted(deltas)[974]])
    # §5.4's example is D'Imperio (CD) text, **not** identical to Reddy's H entry.
    x='VAS92 9FAE AR APAM ZOE ZOR9 QOR92 9 FOR ZOE89'.split()
    assert c['f1r'][:10]==x
    # Reading the PDF visually, the 7th Hebrew token has het, not tav. 
    printed='המצות ועשה לה הכהן איש אליו לביחו ו עלי אנשיו'.split()
    edited=printed.copy();edited[6]='לביתו'
    rules=keys(x,edited)
    assert len(keys(x,printed))==0 and len(rules)==4 and len(keys(allpages['f1r'][:10],edited))==0
    r['crib']={'CD_f1r_7':x[6],'RK_f1r_7':allpages['f1r'][6],'literal_keys':len(keys(x,printed)),
      'if_tav':len(rules),'RK_if_tav':len(keys(allpages['f1r'][:10],edited)),
      'keys':rules,'first_and_seventh_common_cipher':sorted(set(x[0])&set(x[6])),
      'first_and_seventh_common_plain':sorted(set(printed[0])&set(printed[6]))}
    # Hebrew reference; reserve Genesis (Gen) for a true held-out control.
    heb=lexicon();htrain=flatten([flatten(v) for k,v in heb.items() if k!='Gen'])
    htest=flatten(heb['Gen']);hbag=Counter(map(bag,htrain));hfull=Counter(map(bag,htrain+htest))
    r['data']['WLC']=dict(train_tokens=len(htrain),holdout_genesis=len(htest),train_bag_types=len(hbag),all_bag_types=len(hfull))
    r['controls']={'WLC_all':co_occ(htrain+htest),'WLC_books':{k:co_occ(flatten(v)) for k,v in heb.items()},
       'UDHR_Hebrew':co_occ(u['heb']),'UDHR_Malay_Arab':co_occ(u['mly_arab']),
       'WLC_exact_train_heldout_anagram':sum(bag(w) in hbag for w in htest)/len(htest)}
    def rep(ws,labels):
        vals=[]
        for key in rules: vals.append(crib_upper(ws,key,labels))
        return vals
    testgroups={
      "CD_f1r_remainder":[w for w in c['f1r'][10:] if '?' not in w],
      "CD_other_pages":[w for k,v in c.items() if k!='f1r' for w in v if '?' not in w],
      "RK_B_no_star":[w for w in b if '*' not in w],
      "RK_others_no_star":[w for k,v in allpages.items() if k!='f1r' and k not in pages for w in v if '*' not in w]}
    for k,w in testgroups.items():r['bound'][k]=rep(w,hfull)
    ident={v:v for v in rules[0].values()}
    r['bound']['positive_genesis']=crib_upper(htest,ident,hbag)
    # Adjacent context: BOTH words must be made exclusively of known letters. No crossing lines in primary data.
    lines=[[w for w in ln.split('>',1)[1].split()] for ln in rks('voy.b.ann.wds').splitlines() if ln.startswith('<')]
    def pairs(rows):return [(a,b) for row in rows for a,b in zip(row,row[1:])]
    h_pairs={(bag(a),bag(b)) for k,v in heb.items() if k!='Gen' for a,b in pairs(v)}
    def transition(rows,key):
        ax=[(bag([key[z] for z in a]),bag([key[z] for z in b])) for a,b in pairs(rows) if all(z in key for z in a+b)]
        eligible=[q for q in ax if all(w in hbag for w in q)]
        ok=sum(q in h_pairs for q in eligible)
        perm=[];g=random.Random(441812);rev=[b for a,b in eligible]
        for _ in range(999):
            g.shuffle(rev)
            perm.append(sum((a,b) in h_pairs for (a,_),b in zip(eligible,rev)))
        return dict(fully_mapped_pairs=len(ax),two_lexicon_hits=len(eligible),attested_pair=ok,
          given_hit_fraction=ok/len(eligible) if eligible else None,
          shuffled_mean=statistics.mean(perm),shuffled_2p5_97p5=[sorted(perm)[24],sorted(perm)[974]],
          right_tail_p=(1+sum(z>=ok for z in perm))/(len(perm)+1))
    r['adjacency']={'RK_B':[transition(lines,key) for key in rules],
       'Genesis':transition(heb['Gen'],ident)}
    # More directly: repeat at a fixed projected alphabet without extending it.
    wcount=Counter(w for w in testgroups["RK_B_no_star"] if all(c in rules[0] for c in w))
    hits=[simple_hit(wcount,key,hfull) for key in rules]
    perm=[];rng=random.Random(73820)
    # Permute assignments of those SAME Hebrew letters, not the global inventory.
    # Per candidate is a descriptive calibration; no multiple-search significance claim.
    for _ in range(999):
        vs=list(rules[0].values());rng.shuffle(vs)
        perm.append(simple_hit(wcount,dict(zip(rules[0],vs)),hfull))
    r["partial_key_lexical_baseline"]={'eligible':sum(wcount.values()),'hits':hits,'median':statistics.median(perm),'p975':sorted(perm)[974],'max':max(perm)}
    (HERE/'results.json').write_text(json.dumps(r,indent=2,ensure_ascii=False,allow_nan=False)+'\n')
    print(json.dumps({k:r[k] for k in ('data','ranks','crib','adjacency','partial_key_lexical_baseline')},ensure_ascii=False))
    print({k:[(round(x['upper'],4),x['n'],x['fixed_hits'],x['fixed']) for x in v] if isinstance(v,list) else v for k,v in r['bound'].items()})
if __name__=='__main__':
    if '--fetch' in sys.argv:fetch()
    run()
