"""CorwinFrPerso: branch-specific fingerprint and literal locus check. Python 3.12."""
from collections import Counter, defaultdict
from pathlib import Path
import os, re, sys, json, zipfile, math, hashlib, random, urllib.request, ast

COMMIT = "953a6acb42ea2990f59802c83577cc7a3af57b7f"
FOLDER = "Voynich-" + COMMIT + "/"
E = {'ZL':'m47fixzl.txt','IT':'IT2a-n.txt','VT':'VT0e-n.txt','RF':'RF1b-e.txt'}
SPEC = [
 ('f48v',10,[7,10],7, 'piper', 'acetum'),
 ('f48v',8,[2,7],7, 'oleum', 'sal'),
 ('f9v',2,[3,4],40, 'oleum', 'acetum'),
 ('f28r',4,[2,5],41, 'piper', 'acetum'),
]
S = 'project_hope/session_14/'
PLAN='1d174b7e127f0f3450fa05e0b64dd8157c925bca78aa5f925a0153ad1b0f93e5'
def sha(data): return hashlib.sha256(data).hexdigest()
def material(d):
    assert sha(Path('PLAN.md').read_bytes()) == PLAN
    sources = json.loads(Path('sources.json').read_text())
    raw_zip = d/'m55c.zip'
    out = {}
    for f,meta in sources['commit_blobs'].items():
        if raw_zip.exists():
            with zipfile.ZipFile(raw_zip) as z:
                data = z.read(FOLDER+f)
        else:
            path = d/('clement-'+f.replace('/','--'))
            if not path.exists() and '--get' in sys.argv:
                data = urllib.request.urlopen(meta['url'],timeout=120).read()
                assert sha(data) == meta['sha256'], f
                path.write_bytes(data)
            data = path.read_bytes()
        assert sha(data) == meta['sha256'], f
        out[f] = data.decode()
    for f,meta in sources['other'].items():
        if '--numeric' in sys.argv and f not in E.values(): continue
        path = d/f
        if not path.exists() and '--get' in sys.argv:
            path.parent.mkdir(parents=True, exist_ok=True)
            data = urllib.request.urlopen(meta['url'],timeout=120).read()
            assert sha(data) == meta['sha256'], f
            path.write_bytes(data)
        assert sha(path.read_bytes()) == meta['sha256'], f
    return out

def ivtff(d,suffix):
    for ln,t in enumerate((d/suffix).read_text(encoding='latin1').splitlines(),1):
        m=re.fullmatch(r'<(f[^, >]+\.\d+),.(..)>(.*)',t)
        if not m: continue
        loc,kind,s=m.groups()
        s=s.replace('<->','|').replace('<~>','|')
        s=re.sub(r'<[^>]*>','',s).strip()
        s=re.sub(r'\[([^\]:]+):[^\]]+\]',r'\1',s)
        s=s.translate(str.maketrans('','','{}!\'')) # unknowns retained
        yield loc,kind,s,ln

def units(s):
    return [w for w in re.split(r'[.|\s]+',s.replace(',','')) if w]

def formdict(source,key):
    # The variable is a literal dict; no author code is evaluated.
    val=re.search(r'(?ms)^'+key+r'\s*=\s*(\{.*?^\})',source)[1]
    out=ast.literal_eval(val)
    assert all(type(k)==type(v)==str for k,v in out.items())
    return out

def lineit(vms,f):
    for b in vms.get(f,{}).get('blocks',[]):
        yield from b['lines']

def wit(vms,f):
    for line in lineit(vms,f):
        for w in line['words']:
            yield w

def root(w): return (w.get('morphology') or {}).get('root') or ''
def tokens(t): return re.findall('[a-zA-Z]+',t.lower())
def places(full,part):
    return [i+1 for i in range(len(full)-len(part)+1) if full[i:i+len(part)]==part]
def ingredients(forms,w,clitic=False):
    t=forms.get(w)
    if clitic and t is None:
        for suff in ('que','ve'):
            if w.endswith(suff):
                t=forms.get(w[:-len(suff)])
                if t: break
    if t and not t.startswith('Q_'): return t
def sets(forms,c,clitic=False):
    return {t for w in tokens(c['text']) if (t:=ingredients(forms,w,clitic))}

def pairs(forms,c,a,b,clitic=False):
    pos={a:[],b:[]}
    for i,section in enumerate(re.split(r'[.;!?]+',c['text']),1):
        for j,w in enumerate(tokens(section),1):
            k=ingredients(forms,w,clitic)
            if k in (a,b): pos[k].append((i,j,w))
    fwd = [(i,j,l) for i,j,w in pos[a] for k,l,y in pos[b] if i==k and 0<l-j<=11]
    rev = [(i,l,j) for i,j,w in pos[a] for k,l,y in pos[b] if i==k and 0<j-l<=11]
    return dict(hits=pos,both=all(pos.values()),same_10_forward=fwd,same_10_reverse=rev,
                any_forward=any(p[:2]<q[:2] for p in pos[a] for q in pos[b]))
def check_lines(d,src,vms,chapters,forms,key):
    readme=src['README.md'].splitlines()
    eva=[line.split()[1:] for line in readme if line.startswith('EVA:')]
    quotes=[re.search(r'\*"(.*?)"\*',line)[1] for line in readme if 'Macer' in line and '*"' in line]
    assert len(eva)==len(quotes)==4
    ed={code:{loc:(s,n) for loc,kind,s,n in ivtff(d,name)} for code,name in E.items()}
    confirmed=formdict(src[S+'final_hypothesis_decode.py'],'CONFIRMED')
    results={}
    for (f,l,ids,ch,a,b),ref,q in zip(SPEC,eva,quotes):
        loc=f+'.'+str(l)
        target=[ref[i-1] for i in ids]
        rec=dict(positions=ids,target=target,README_words=len(ref))
        def read(words):
            ij=[(i+1,j+1) for i,x in enumerate(words) for j,y in enumerate(words)
                if x==target[0] and y==target[1] and i<j]
            return dict(n=len(words),line=words==ref,pair=ij,
                        target_columns=[words[i-1] if len(words)>=i else None for i in ids],
                        not_in_row=[t for t in target if t not in words])
        rec['editions']={}
        for code,t in ed.items():
            s,n=t[loc]
            data=read(units(s))
            regions=[index for index,part in enumerate(s.split('|')) for _ in units(part)]
            data.update(line_number=n,weak=',' in s,
                        weak_split_line=units(s.replace(',','.'))==ref,
                        marked_breaks=len(s.split('|'))-1,
                        breaks_in_ordered_pair=[regions[j-1]-regions[i-1] for i,j in data['pair']])
            rec['editions'][code]=data
        words,=[line['words'] for line in lineit(vms,f) if line['line_num']==l]
        codewords=[dict(index=i,eva=w['eva_primary'],root=root(w),label=key[root(w)],
                        in_five=root(w) in confirmed,i_count=(w.get('morphology') or {}).get('i_count'))
                   for i,w in enumerate(words,1) if root(w) in key]
        rec['structured']=dict(**read([w['eva_primary'] for w in words]),table_hits=codewords)
        aa,bb='I_'+a,'I_'+b
        chunks=[tokens(s) for s in q.split('...')]
        parts = {i:[places(tokens(c['text']),sub) for sub in chunks] for i,c in enumerate(chapters,1)}
        ordered_quotes=[i for i,pp in parts.items() if all(pp) and
                        (len(pp)==1 or min(pp[0])+len(chunks[0])<=max(pp[1]))]
        rec['Macer']=dict(chapter=ch,name=chapters[ch-1]['name'],expected=[a,b],
              quote_parts={i:pp for i,pp in parts.items() if any(pp)},ordered_quotes=ordered_quotes)
        for mode in [False,True]:
            trial={i:pairs(forms,c,aa,bb,mode) for i,c in enumerate(chapters,1)}
            rec['Macer']['clitic' if mode else 'strict']=dict(
               current=trial[ch],corpus_both=[i for i,x in trial.items() if x['both']],
               corpus_fwd10=[i for i,x in trial.items() if x['same_10_forward']])
        results[loc]=rec
    return results

def chapter_rows(anchors,chapters):
    byname={ch["name"].lower():i for i,ch in enumerate(chapters,1)}
    kept=[]
    missing=Counter()
    for anchor in anchors:
        parts=[part for k in ['species','common'] for part in re.split(r"[/\s,]",(anchor.get(k) or '').lower()) if len(part)>=4]
        candidates={n:[x for x in parts if x in n or n in x] for n in byname}
        matches={n:o for n,o in candidates.items() if o}
        if not matches:
            missing["unmatched"]+=1
            continue
        n=next(iter(matches)); i=byname[n]
        if chapters[i-1]["n_ingredients"]<2:
            missing["first_hit_under_two"]+=1
            continue
        kept.append(dict(folio=anchor['folio'],chosen=i,name=n,matched=matches,
                         confidence=anchor.get('confidence',0),source_species=anchor.get('species')))
    return kept,dict(missing),{k:[i for i,c in enumerate(chapters,1) if c['name'].lower()==k]
               for k,v in Counter(c['name'].lower() for c in chapters).items() if v>1}

def invert(rowsets,pred=lambda x:True):
    full=defaultdict(list)
    for i,s in enumerate(rowsets):
        for w in sorted(s):
            if pred(w):full[w].append(i)
    return {k:tuple(v) for k,v in full.items() if len(v)>=2}

def transpose(fp):
    d=defaultdict(list)
    for key,subset in fp.items():d[subset].append(key)
    return {k:sorted(v) for k,v in d.items()}

def perm(n,allr,alli,observed):
    rs={s for s,l in allr.items() if len(l)==1}
    sizes=Counter(map(len,rs))
    its=[s for s,l in alli.items() if len(l)==1 and len(s) in sizes]
    rng=random.Random(551215)
    count=Counter()
    for _ in range(99999):
        order=list(range(n))
        rng.shuffle(order)
        score=sum(tuple(sorted(order[i] for i in s)) in rs for s in its)
        count[score]+=1
    expected=sum(sizes[len(s)]/math.comb(n,len(s)) for s in its)
    return dict(root_singletons=dict(sizes),ingredient_singletons=dict(Counter(len(s) for s,l in alli.items() if len(l)==1)),
                perm_assignment='old Latin chapter row i moves to order[i]',ntests=sum(count.values()),
                dist=dict(sorted(count.items())),ge=sum(v for k,v in count.items() if k>=observed),
                p_plus=(1+sum(v for k,v in count.items() if k>=observed))/100000,
                exact_first_moment=expected,empirical_mean=sum(k*v for k,v in count.items())/99999,
                selected_pair_only=1/math.comb(n,2))

def fp_check(anchors,chapters,forms,key,vms,saved,editions):
    rows,excluded,dup=chapter_rows(anchors,chapters)
    pages=[r['folio'] for r in rows]
    def ids(indices):
        return [pages[i] for i in indices]
    logos=set('o l d r v x k m f t y c s sh p ch air h'.split())
    corpus=Counter(root(w) for f in vms for w in wit(vms,f) if len(root(w))>=2)
    roots=[{root(w) for w in wit(vms,f) if w['eva_primary'] not in logos and len(root(w))>=2} for f in pages]
    for i,r in enumerate(rows):
        r['ZL_section']=editions.get(r['folio'])
        r['candidate_roots']=sorted(roots[i]&set(key))
    R=invert(roots,lambda x:corpus[x]>=3)
    rr=transpose(R)
    out=dict(anchors=len(anchors),retained=len(rows),distinct_herb_titles=len({r['chosen'] for r in rows}),
             distinct_folios=len(set(pages)),excluded=excluded,chapter_names_overwritten=dup,
             sections=dict(Counter(r['ZL_section'] for r in rows)),retained_rows=rows,
             root_fingerprints=len(R),all_author_cht_instances=corpus['cht'])
    for mode in [False,True]:
        ings=[sets(forms,chapters[r['chosen']-1],mode) for r in rows]
        I=invert(ings)
        ii=transpose(I)
        exact=[dict(roots=rr[k],ingredients=ii[k],folios=ids(k),unique=len(rr[k])==len(ii[k])==1)
               for k in sorted(set(rr)&set(ii))]
        uniq=[dict(root=x['roots'][0],ingredient=x['ingredients'][0],n_folios=len(x['folios']),
                   folios=x['folios'],freq=corpus[x['roots'][0]]) for x in exact if x['unique']]
        checks={}
        for r,gloss in key.items():
            g='I_'+gloss
            rv={i for i,x in enumerate(roots) if r in x}
            iv={i for i,x in enumerate(ings) if g in x} if g in forms.values() else None
            checks[r]=dict(root_folios=ids(sorted(rv)),target=gloss,latin_folios=None if iv is None else ids(sorted(iv)),
                         TP_FP_FN=None if iv is None else [len(rv&iv),len(rv-iv),len(iv-rv)],
                         global_freq=corpus[r])
        summary=dict(ingredient_fingerprints=len(I),exact=exact,unique=uniq,seven=checks)
        if not mode:
            summary['stored_equivalent']=(uniq==saved['unique_matches'] and
                [len(rows),len(R),len(I)]==[saved[x] for x in ['n_anchors','n_root_fps','n_ingr_fps']])
            summary['permutation']=perm(len(rows),rr,ii,len(uniq))
        out['clitic' if mode else 'strict']=summary
    return out

def main():
    d=Path(os.environ.get("VOY_MARG_DATA","sources"))
    d.mkdir(parents=True,exist_ok=True)
    src=material(d)
    key={x[0]:x[1] for x in re.findall(r'(?m)^\| ([a-z]+) \| ([a-z]+) \([^\n]+? \| \d+ \| \d+ \| [0-9.]+ \|$',src['README.md'])}
    assert key == dict(cth='acetum',yk='mel',cht='piper',shocthy='mastix',shotch='nigella',chk='oleum',otoly='sal'),key
    vms=json.loads(src['project_hope/vms/vms_structured.json'])['folios']
    anchors=json.loads(src[S+'extended_anchors.json'])['anchors']
    chapters=json.loads(src[S+'macer_complete.json'])['chapters']
    saved=json.loads(src[S+'macer77_fingerprint.json'])
    forms=formdict(src[S+'parse_full_macer.py'],'PHARMA_SUBSTANCES')
    sections=dict(re.findall(r'(?m)^<(f[^ >]+)>\s+<![^>]*?\$I=(.)', (d/E['ZL']).read_text('latin1')))
    mismatch=[i for i,c in enumerate(chapters,1) if set(c['ingredients'])!=sets(forms,c)]
    assert not mismatch, mismatch
    words={k:[w for w,i in forms.items() if i=='I_'+k] or None for k in key.values()}
    clitics={i:sorted(sets(forms,c,True)-sets(forms,c)) for i,c in enumerate(chapters,1) if sets(forms,c,True)!=sets(forms,c)}
    rows=check_lines(d,src,vms,chapters,forms,key)
    fp=fp_check(anchors,chapters,forms,key,vms,saved,sections)
    needle=tokens('Gramina si rutae jungas huic salque piperque cumque mero')
    related={i:places(tokens(c['text']),needle) for i,c in enumerate(chapters,1) if places(tokens(c['text']),needle)}
    out=dict(table=key,dict_forms=words,saved_latin_sets_reproduced=len(chapters)-len(mismatch),
             sal_piper_mero_location=related,clitic_additions_by_chapter=clitics,rows=rows,fp=fp)
    print(json.dumps(out,indent=2,ensure_ascii=False))

if __name__=='__main__':main()

