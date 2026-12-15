"""Standalone audit. Read a pinned zip as data, never import, extract or execute downloaded code."""
from pathlib import Path
from collections import Counter,defaultdict
from fractions import Fraction as F
from zipfile import ZipFile
from hashlib import sha256
import ast,csv,functools,io,itertools,json,math,random,re,subprocess,sys

rev="4b5a0aca3d010a3c325829d92f5c01eae2105216"
src=Path(sys.argv[1])
dst=Path(sys.argv[2]);dst.mkdir(exist_ok=True,parents=True)
fetch='--fetch' in sys.argv[3:]
raw={
  "paper.zip":("https://codeload.github.com/Frederick-Stalnecker/VoynichPapers/zip/"+rev,"8bf688dd1154bcf0d1331600729bb873373fec16afba77b9e17ed16a7b339b0f"),
  "IT2a-n.txt":("https://www.voynich.nu/data/IT2a-n.txt","7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5"),
  "RF1b-e.txt":("https://www.voynich.nu/data/RF1b-e.txt","e7d3238e35743e06c63367a933909ec37b1e2de7ada3a1b449447eafa1918782"),
  "RF1b-er.txt":("https://www.voynich.nu/data/RF1b-er.txt","eb857a1f353b18983fbc25b954e1bbce227a26d99cefabfda9206ff9b57644d2"),
  "GC2a-n.txt":("https://www.voynich.nu/data/GC2a-n.txt","b09570cb6c993bc2d87134d115e60a978650a8a6495483ddbb1f6005a586096f"),
}
def get(name):
    p=src/name;url,sha=raw[name]
    if not p.exists() and fetch:
        src.mkdir(exist_ok=True,parents=True)
        b=subprocess.check_output(["curl","--proto","=https","--proto-redir","=https","-fsSL","--max-time","120","--retry","2",url])
        assert sha256(b).hexdigest()==sha,name
        with p.open('xb') as q:q.write(b)
    if not p.exists() and (Path(__file__).resolve().parent.parent/'calendar'/name).is_file():
        p=Path(__file__).resolve().parent.parent/'calendar'/name
    b=p.read_bytes();assert sha256(b).hexdigest()==sha,name
    return b
def tsv(name,lines):
    with (dst/(name+'.tsv')).open('w',encoding='utf-8',newline='') as f:
        w=csv.writer(f,delimiter='\t',lineterminator='\n')
        w.writerows(lines)
def summary(name,obj):
    (dst/(name+'.json')).write_text(json.dumps(obj,indent=2,sort_keys=True,ensure_ascii=False)+'\n')
def number(x): return round(float(x),8)
zf=ZipFile(io.BytesIO(get("paper.zip")))
base="VoynichPapers-"+rev+"/"
files={a.filename[len(base):]:a for a in zf.infolist() if not a.is_dir() and a.filename.startswith(base)}
def repo(name):
    rec=files[name];assert rec.file_size<2000000
    return zf.read(rec).decode('utf-8')
def table(s):return list(csv.DictReader(io.StringIO(s),delimiter='\t'))
def vals(s,k):
    # AST *only* for data literals
    return next(ast.literal_eval(a.value) for a in ast.walk(ast.parse(s))
                if isinstance(a,ast.Assign) and len(a.targets)==1 and
                isinstance(a.targets[0],ast.Name) and a.targets[0].id==k)
def digest():
    rows=[['path','n','sha256']]
    for name in sorted(files):
        if not (name in ('README.md','PRE_REGISTRATIONS.md','NEGATIVE_RESULTS.md','REPRODUCTION_REPORT.md','SUPPLEMENTARY_MATERIALS.md','LICENSE') or name.startswith(('paper/','scripts/','experiments/','pre_registrations/','data/'))):continue
        b=zf.read(files[name]);rows.append([name,len(b),sha256(b).hexdigest()])
    tsv('pinned',rows)
    absent=['code/decode_paper_v1.py','code/r_sweep_corrected.py','code/gl_sh_r9_confirmatory.py','code/section_r_sweep.py','experiments/audit_held_out_decode_2026-06-05.py']
    summary('route',dict(commit=rev,inputs=raw,missing_by_name={q:not any(x.split('/')[-1]==q.split('/')[-1] for x in files) for q in absent}))
digest()
RBASE="experiments/results/"
zl=repo("data/ZL3b-n.txt")
assert sha256(zl.encode()).hexdigest()=="bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc"
wcode=repo("scripts/1_cipher.py")
disk=vals(wcode,"DISK_POS")
ring=vals(wcode,"OUTER")
cribs=vals(wcode,"CRIBS")
seq=''.join(sorted(disk,key=disk.get))
assert seq=="oldrvxkmfstcapyIg"
assert len(ring)==17 and len(cribs)==9
core=tuple(ring[i] for i in range(17))
# Table 2 supplies e/i/n as direct extensions, no transliteration changes elsewhere.
extensions={'e':'e','i':'i','n':'n'}
jcode=repo("scripts/verify_f2v_kooiin_prereg.py")
jmap=vals(jcode,"EVA_TO_PHONEME_R14")|vals(jcode,"VOWEL_CLUSTERS")
jref=vals(jcode,"anchor_entries")
gram=re.compile('daiin|cth|ch|sh|ee|q')
def translate(word,r=14,values=core):
    return ''.join(values[(disk[c]+r)%17] if c in disk else extensions.get(c,'?') for c in word)
def decode(word):
    return translate(gram.sub('',word))
def july(t):
    t=t.strip().lower()
    suffix=t.endswith('iin') and len(t)>3
    if suffix:t=t[:-3]
    out=[]
    while t:
        for n in (3,2,1):
            if len(t)>=n and t[:n] in jmap:
                out.append(jmap[t[:n]]);t=t[n:];break
        else:
            out.append('?');t=t[1:]
    return ''.join(out)+('-in' if suffix else '')
def spellings(t,alphabet=core):
    # Existence, not a claim that such letters are at an actual locus. Empty optional units never help.
    u={''} | set(alphabet) | set(extensions.values());u.discard('')
    dp={0:[]}
    for i in range(len(t)):
        if i in dp:
            for s in sorted(u):
                if t.startswith(s,i):dp.setdefault(i+len(s),dp[i]+[s])
    return '|'.join(dp.get(len(t),[]))
def calibration():
    inp=[['input','disk','target','rotation','output_label','target_label']]
    for c,p,label,_ in cribs:
        inp.append([c,disk[c],p,(p-disk[c])%17,core[p],label])
    tsv('alignment',inp)
    res=[['R','slot_match','slot_match_after_cyclic_output_relabel','label_match','label_match_after_cyclic_output_relabel']]
    for r in range(17):
        b=[(disk[c]+r)%17 for c,p,label,_ in cribs]
        target=[p for _,p,_,_ in cribs];claims=[label for _,_,label,_ in cribs]
        m=sum(x==y for x,y in zip(b,target));n=sum(x==y for x,y in zip(b,target))
        lab=sum(core[x]==y for x,y in zip(b,claims));relab=sum(core[(x+1)%17]==y for x,y in zip(b,claims))
        res.append([r,m,n,lab,relab])
    tsv('wheel',res)
    assert res[15][1:]==[9,9,9,0]
    summary('conditional_null',dict(specified_9=17**-9,searched_9=17**-8,model='iid uniform among 17 offsets; not a data p-value',distinct_slots=len(set(p for _,p,_,_ in cribs))))
calibration()
plain={'ZL':zl,'IT':get('IT2a-n.txt').decode("latin1"),'RF':get('RF1b-e.txt').decode("latin1"),
       'RF-simple':get('RF1b-er.txt').decode("latin1"),'GC':get('GC2a-n.txt').decode('latin1')}
def ring_check():
    obs=[['edition','fields','eligible','forward_matches','best_matches','longest_run','orientation_start','steps_with_literal_mismatch','unknown_or_compound']]
    for edition,txt in plain.items():
        data=next(s.split('>',1)[1].strip() for s in txt.splitlines() if s.startswith('<f57v.3,'))
        terms=re.split(r'[.,]|<->',re.sub('<![^>]*>','',data))
        if len(terms)!=68 or edition=='GC':
            obs.append([edition,len(terms),'--','--','--','--','--','--','--']); continue
        known=[bool(re.fullmatch('[a-zA-Z]',x)) for x in terms]
        def stats(d,k):
            v=[eq and seq[(k+d*i)%17]==c for i,(c,eq) in enumerate(zip(terms,known))]
            nmax=max((len(list(g)) for e,g in itertools.groupby(v) if e),default=0)
            return sum(v),nmax
        best=max(stats(d,k) for d in [1,-1] for k in range(17))
        orientations=[f'{d}:{k}' for d in [1,-1] for k in range(17) if stats(d,k)==best]
        wrong=Counter(f'{1+i%17}:{c}!={seq[i%17]}' for i,c in enumerate(terms) if known[i] and seq[i%17]!=c)
        obs.append([edition,len(terms),sum(known),stats(1,0)[0],*best,','.join(orientations),';'.join(f'{q}x{n}' for q,n in sorted(wrong.items())),68-sum(known)])
    tsv('f57v',obs)
ring_check()
def p0(txt):
    for n,l in enumerate(txt.splitlines(),1):
        m=re.match(r'^<(f(\d+)[vr]\d*)\.(\d+),.P0>\s*(.*)',l)
        if m:yield m[1],int(m[2]),int(m[3]),m[4].removeprefix('<%>').removesuffix('<$>'),n
def firsts(txt):
    ans={}
    for side,f,ln,s,n in p0(txt):
        t=re.split(r'(\.|,|<->)',s,maxsplit=1)
        ans.setdefault(side,(ln,t[0],t[1] if len(t)>1 else 'end',n))
    return ans
def folios(txt): # Per author's batch629: local header state; IVTFF tags become spaces
    f=None;rows=[]
    for line in txt.splitlines():
        m=re.match(r'^<f(\d+)[rv]?\d*>',line)
        if m:f=int(m[1]);continue
        if line.startswith(('#','<%')) or f is None:continue
        for x in re.split('[., ]',re.sub('<[^>]+>',' ',line)):
            if re.fullmatch('[a-z]+',x.strip()):rows.append((f,x.strip()))
    return rows
words=folios(zl)
def collision():
    variants=Counter(w for f,w in words if re.fullmatch('k[a-z]*iin',w))
    fields=Counter(x for _,_,_,s,_ in p0(zl) for x in re.split(r'\.|<->',s) if re.fullmatch('k[a-z]*iin',x))
    tsv('class', [['word','batch629_all','dot_P0']]+[[w,variants[w],fields[w]] for w in sorted(set(variants)|set(fields))])
    summary('compression',dict(tokens=len(words),classes=sum(variants.values()),types=len(variants),robust_P0=sum(fields.values()),robust_P0_types=len(fields)))
collision()

# Edit-distance verifier. Myers bit vectors on exact Unicode codepoints; check against ordinary DP.
def lev(a,b):
    row=list(range(len(b)+1))
    for i,c in enumerate(a,1):
        now=[i]
        for j,d in enumerate(b,1):now.append(min(1+row[j],1+now[-1],row[j-1]+(c!=d)))
        row=now
    return row[-1]
def quality(a,b):
    return 1-F(lev(a,b),max(len(a),len(b),1))
s3=table(repo(RBASE+'batch620_plant_database_expanded.tsv'))
names=defaultdict(list)
for i,t in enumerate(s3):
    n=t['phonemic_name']; latin=t['latin_name']
    if n and latin:names[n].append(latin)
def mask(v):
    d=defaultdict(int)
    for i,c in enumerate(v):d[c]|=1<<i
    return d
def fast(q,chars,end,n):
    pp,nn=-1,0
    for x in q:
        eq=chars.get(x,0);d=eq|nn
        eq=(((eq&pp)+pp)^pp)|eq
        ph=nn|~(eq|pp);mh=eq&pp
        n+=(ph&end)!=0;n-=(mh&end)!=0
        ph=(ph<<1)|1;mh<<=1
        nn=ph&d;pp=mh|~(d|ph)
    return n
pat=[(w,len(w),mask(w),1<<(len(w)-1)) for w in names]
def top(q):
    # ties retained exactly; name frequency does not affect a top-1 result.
    bestn,bestd=2,1; ties=[]; a=len(q)
    for w,b,peq,end in pat:
        den=b if a<b else a
        if abs(a-b)*bestd>den*bestn:continue
        d=fast(q,peq,end,b)
        diff=d*bestd-bestn*den
        if diff<0:bestn,bestd,ties=d,den,[w]
        elif diff==0:ties.append(w)
    return 1-F(bestn,bestd),ties
def inited():
    testnames=list(names)
    a,b,c,d=0,0,0,0
    for v,(w,l,p,e) in enumerate(pat):
        for q in [w,w+'~',testnames[(37*v+1)%len(names)],'koubiin','']:
            assert fast(q,p,e,l)==lev(q,w)
        assert quality(w,w+'~')==F(l,l+1)
        a+=1
        if l>=4:b+=1
        if v%16==0:
            assert top(w)[0]==1
            c+=1
            assert top(w+'~')[0]==F(l,l+1)
            d+=1
    for q in ('anar','aanar','kaa','k','a','','x'*20,'tshug','shugaig'):
        scores={w:quality(q,w) for w in names}
        assert top(q)==(max(scores.values()),[w for w,x in scores.items() if x==max(scores.values())])
    summary('dictionary',dict(parsed_rows=len(s3),usable=sum(map(len,names.values())),unique_names=len(names),
        taxa=len(set(itertools.chain(*names.values()))),exact_bit_vs_dp=5*a,
        top1_controls_exact=c,top1_controls_one_edit=d,unambig_strings=sum(len(set(x))==1 for x in names.values())))
inited()
section6={
 'f2v':('kooiin', ['aanar','anar'],'Punica granatum',.75),
 'f6r':('foar', ['vacha','batlai'],'Acorus calamus',.75),
 'f3r':('tsheos', ['chuzi','lcum-rtsa'],'Rheum ',.75),
 'f17v':('oldaig', ['shugai'],'Artemisia sieversiana',.857),
 'f24v':('tchodar', ['kodar'],'Saussurea costus',.833),
 'f30r':('soiin', ['danshen'],'Salvia miltiorrhiza',.625)}
def s5table():
    rows={}
    for t in repo("SUPPLEMENTARY_MATERIALS.md").splitlines():
        cols=[x.strip() for x in t.strip('|').split('|')]
        if len(cols)==8 and cols[0] in ['f50r','f18v','f11v','f56v','f28v']:
            side,w,a14,_,s14,a9,_,s9=cols
            rows[side]=(w,{14:(a14,float(s14)),9:(a9,float(s9))})
    assert len(rows)==5
    return rows
s5=s5table()
def assigned():
    z=[['folio','EVA','residual_A','A_R14','B_July','candidate','S3_exact_name','can_any_wheel_output','A_literal_score','B_stem_score','reported','A_best_to_target_taxon','A_nearest_to_target_taxon','A_any_best','A_any_ties']]
    for f,(w,targets,latin,reported) in section6.items():
        output=decode(w); b=july(w); plain=b.replace('-in','')
        assert '?' not in output
        allbest,ties=top(output)
        sub={x:quality(output,x) for x in names if any(t.startswith(latin) for t in names[x])}
        assert sub
        for s in targets:
            z.append([f,w,gram.sub('',w),output,b,s,int(s in names),spellings(s) or 'no',number(quality(output,s)),number(quality(plain,s)) if '?' not in plain else '--',reported,number(max(sub.values())),','.join(t for t,x in sub.items() if x==max(sub.values())),number(allbest),','.join(ties)])
    tsv('names',z)
    j=[['key','score_vs_July_kaa','score_vs_reported_aanar']]+[[q,number(quality(q,july('kooiin').replace('-in',''))),number(quality(q,'aanar'))]for _,q in jref]
    tsv('july',j)
    test=[['folio','token','R','author_S5','author_best','score_S5_on_S3','S5_top_names','A_R14_only','exact_A','score_A_on_S3','A_top_names']]
    for f,(w,readings) in s5.items():
        for r,(s,p) in readings.items():
            best,ties=top(s);q=decode(w);x,y=top(q)
            test.append([f,w,r,s,p,number(best),','.join(ties),q if r==14 else '--',int(s==q) if r==14 else '--',number(x) if r==14 else '--',','.join(y) if r==14 else '--'])
    tsv('S5',test)
assigned()
def places():
    z=[['folio','EVA','edition','first_line','first_field','end_boundary','same','verbatim_token_lines_anywhere']]
    picked={f:a[0] for f,a in {**section6,**s5}.items()}
    for ed in ('ZL','IT','RF'):
        p=firsts(plain[ed])
        for side,w in picked.items():
            ln,first,edge,_=p[side]
            found=[str(l) for f,n,l,t,_ in p0(plain[ed]) if f==side and w in re.split(r'\.|<->',t)]
            z.append([side,w,ed,ln,first,edge,int(w==first),','.join(found)])
    tsv('loci',z)
places()
def summaries():
    s4=repo(RBASE+'t4_final_integrated_transcript.md')
    s1={t['folio']:t for t in table(repo(RBASE+'supplementary_S1_herbal_encyclopedia.tsv'))}
    s2=table(repo(RBASE+'supplementary_S2_f108r_full_decode.tsv'))
    js=json.loads(repo('data/botanical_dataset.json'))['plants']
    examples={f:x[0] for f,x in {**section6,**s5}.items()}|{'f29v':'kooiin'}
    z=[['folio','s1_short_name','s1_formula','s4_id_entry','s4_id_word','s4_first_or_named','s4_linenumber','s4_token_level_postposition','s4_tokenlevel_has_aanar_or_anar','s4_token_level_Punica_labeled_strings','json_taxon']]
    for f,t in examples.items():
        body=re.split('^### ',s4,flags=re.M)
        page=next(s for s in body if s.startswith(f+' ')); offset=s4[:s4.index('### '+page)].count('\n')+1
        words=[(offset+i,w,field) for i,s in enumerate(page.splitlines()) if not s.startswith('**L') for w,field in re.findall(r'`([a-z]+)`\s+([^·]+)',s)]
        ids=[(n,x) for n,w,x in words if w==t]
        pnames=[w for n,w,x in words if 'Punica granatum' in x]
        field=next((s.split(':**',1)[-1].strip() for s in page.splitlines() if s.startswith('**Plant/Content ID:')),'')
        r=s1.get(f,{})
        z.append([f,r.get('plant_id',''),r.get('formula_type',''),offset+1,
                    field.split(' [')[0].replace('**',''),t,','.join(str(n) for n,x in ids),
                    sum('postposition' in x for n,x in ids),sum('anar' in x for n,x in ids),','.join(pnames),js.get(f,{}).get('identification','').split(' (')[0]])
    tsv('layers',z)
    summary('layers',dict(S2_count=len(s2),S2_classes=dict(Counter(x['class']for x in s2)),S2_has_target=[w for w in sorted(set(examples.values())) if any(x['token']==w for x in s2)],plants_JSON_n=len(js),
      S1_count=len(s1)))
summaries()

# Exploratory within-table comparison after inspecting Appendix E. Does not infer
# its "phonemic" column is literally the preprint's intermediate decoder output.
def appendices():
    tab=table(repo(RBASE+'appendix_e_plant_database.tsv'))
    z=[['folio','EVA','phonemic','Mongolian_column','score_column','slashless','slash_hyphen_less','A_same_pair','A_eq_slashless']]
    for t in tab:
        f=t['folio']
        if f not in set(section6)|{'f29v'}:continue
        a=t['phonemic'].strip('/');b=t['mongolian']
        A=decode(t['first_token'])
        z.append([f,t['first_token'],t['phonemic'],b,t['score'],number(quality(a,b)),number(quality(a.replace('-',''),b)),
                  number(quality(A,b)),int(A==a)])
    tsv('appendix',z)
    # A literal uppercase/lowercase exact label vocabulary only.
    spec=[['input','R14_A','R9_literal','B_July']]+[[v,translate(v,14),translate(v,9),july(v)]for v in seq+'ein']
    tsv('maps',spec)
    tsv('july_units',[['unit','value']]+[[v,jmap[v]]for v in sorted(jmap)])
    # Explicit tally of dictionary words possible under the simplified wheel for ANY raw string.
    possible=[n for n in sorted(names) if spellings(n)]
    tsv('possible', [['spelling','one_witness_decomposition']]+[[n,spellings(n)] for n in possible])
    summary('vocabulary',dict(exactly_possible=len(possible),any_database_form=len(names),
         only_r_source=[x for x in core if 'r' in x],A_exact_written_targets=[n for n in possible if n in {s for _,targets,_,_ in section6.values() for s in targets}]))
appendices()

# Structural test. Do not silently postulate a reading for h. We need only
# determine whether *printed wheel units* already force a match.
def terminals():
    # (target marker, chosen ending, rotation, author section)
    tests=[('cth','chy',9,'H'),('ugcth','lk',14,'T'),('odcth','eos',11,'A'),
           ('dalsh','edy',0,'B'),('tng','ol',7,'S'),('ctha','or',9,'H')]
    rows=[['target_section','literal_target','ending','R','mode','set','n','hits','R14_hits','terminal_decoded_literal','terminal_decoded_After_grammar','hit_implied_by_ending']]
    def where(f):
        if f<=57:return 'H'
        if 67<=f<=74:return 'A'
        if 75<=f<=84:return 'B'
        if 87<=f<=102:return 'S'
        if 103<=f<=116:return 'T'
        return 'other'
    for marker,ending,r,sec in tests:
        groups=defaultdict(list)
        for f,w in words:
            if not w.endswith(ending):continue
            groups[where(f)].append(w)
            if f<=66:groups['H66'].append(w)
            if where(f)!=sec:groups['not_'+sec].append(w)
        groups[sec];groups['not_'+sec]
        groups['synthetic_289']=[a+b+ending for a,b in itertools.product(seq,repeat=2)]
        for group,toks in sorted(groups.items()):
            for mode in ['literal','grammar_first']:
                def pred(q,k):
                    s=q if mode=='literal' else gram.sub('',q)
                    return translate(s,k)
                rows.append([sec,marker,ending,r,mode,group,len(toks),sum(marker in pred(t,r) for t in toks),
                            sum(marker in pred(t,14) for t in toks),translate(ending,r),
                            translate(gram.sub('',ending),r),int(marker in pred(ending,r)) if mode=='literal' else '--'])
    tsv('terminals',rows)
    # Distinguish true endings from strings strictly internal to an input token.
    # Exploratory, no rescue of the stated suffix rule.
    tabs=[['section','N','has_lk','ends_lk','has_nonterminal_lk']]
    for g in ['T','not_T']:
        subset=[w for f,w in words if (where(f)=='T')==(g=='T')]
        tabs.append([g,len(subset),sum('lk' in w for w in subset),sum(w.endswith('lk')for w in subset),sum('lk'in w[:-1]for w in subset)])
    tsv('lk',tabs)
terminals()
def forward():
    pool=firsts(zl);excluded={int(f[1:-1]) for f in set(s5)|set(section6)|{'f29v'}}
    z=[['folio','line','observed','status','A','best','n_top_Latin_strings','tied_entries','unique_at_075']]
    keep=[];obs=[];reasons=Counter()
    for f,(ln,first,edge,_) in pool.items():
        m=re.fullmatch(r'f(\d+)[rv]',f)
        if not m or int(m[1])>57 or f=='f57v':continue
        if int(m[1]) in excluded:why='known_leaf'
        elif not re.fullmatch('[a-z]+',first) or edge not in ['.','end']:why='uncertain_field'
        elif gram.search(first) or re.search('^ok|^ot|edy$|eol$',first):why='grammar'
        elif '?' in translate(first):why='out_of_inventory'
        else:why='kept'
        reasons[why]+=1
        if why!='kept':
            z.append([f,ln,first,why]+['']*5);continue
        raw=translate(first);assert decode(first)==raw
        best,ties=top(raw)
        species=set(itertools.chain(*(names[t] for t in ties)))
        unique=int(len(species)==1 and best>=F(3,4))
        z.append([f,ln,first,why,raw,number(best),len(species),','.join(ties),unique])
        keep.append(first);obs.append(best)
    tsv('unseen',z)
    def stats(results):
        return (sum(x>=F(3,4) for x in results),number(sum(results)/len(results)))
    payload=dict(flow=dict(reasons),ge05=sum(x>=F(1,2) for x in obs),ge075=stats(obs)[0],mean=stats(obs)[1],unique_ge075=sum(row[-1] or 0 for row in z[1:]))
    print('P0',payload,flush=True)
    if len(keep)>=10:
        seed=149073;prng=random.Random(seed);means=[];draws=[['permutation','ge075','mean']]
        for i in range(999):
            a=list(core);prng.shuffle(a);sample=[top(translate(w,14,a))[0] for w in keep]
            means.append(sum(sample));draws.append([i+1,*stats(sample)])
        tsv('permutations',draws)
        extreme=[sum(x[1]>=stats(obs)[0] for x in draws[1:]),sum(x>=sum(obs) for x in means)]
        payload.update(seed=seed,n_keys=999,upper_unadjusted_plus_one=[(r+1)/1000 for r in extreme],
                       shuffled_counts=sorted(Counter(x[1] for x in draws[1:]).items()),shuffled_mean=sum(x[2] for x in draws[1:])/999,
                       endpoints=['ge075','mean'])
    summary('forward',payload)
    print(payload)
forward()

