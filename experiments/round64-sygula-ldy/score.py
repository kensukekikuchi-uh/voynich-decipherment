#!/usr/bin/env python3
"""Fixed-pattern transfer and separately annotated Latin controls. No decoding of unknown stems."""
import argparse, collections, hashlib, json, pathlib, re
ap=argparse.ArgumentParser()
ap.add_argument('inputs',type=pathlib.Path)
ap.add_argument('--without-verify',action='store_true',help='test construction only')
args=ap.parse_args()
root=args.inputs
if not args.without_verify:
    for line in (pathlib.Path(__file__).parent/'INPUTS.tsv').read_text().splitlines():
        if line and not line.startswith('#'):
            use, name, expected, _=line.split('\t')
            if use=='core':
                assert hashlib.sha256((root/name).read_bytes()).hexdigest()==expected, name
books=['ZL3b-n.txt','IT2a-n.txt','RF1b-er.txt','VT0e-n.txt']
tests=[('f30v','sheoldy'),('f99v','oldy'),('f99v','otoldy'),('f99v','okoldy'),('f99v','okoldody')]
known={w for f,w in tests if w.endswith('ldy')}
excluded={30,99}
row=re.compile(r'^<(f(?P<folio>[0-9]+)[rv][0-9]*\.[0-9]+),.(?P<class>[A-Za-z0-9]+)>\s*(?P<body>.*)$')
clear=re.compile(r'^[a-z]+$')
def read(book, strategy):
    rows=[]
    ids=set()
    for ln in (root/book).read_bytes().decode('latin1').splitlines():
        m=row.fullmatch(ln)
        if not m: continue
        loc=m.group(1); typ=m['class']; folio=int(m['folio']); face=loc.partition('.')[0]
        assert loc not in ids,(book,loc)
        ids.add(loc)
        s=m['body'].replace('<->','.')
        s=re.sub(r'<[^<>]*>','',s)
        if strategy=='soft':
            s=re.sub(r'\[([^]:|]*)(?:[:|][^]]+)\]',r'\1',s)
            s=s.replace(',','.')
        groups=[x for x in s.strip().split('.') if x]
        for i,g in enumerate(groups,1):
            rows.append((folio,face,loc,typ,i,g))
    return rows
def summary(rows):
    c=collections.Counter(r[-1] for r in rows)
    return {'text_eligible_n':len(rows),'text_eligible_types':len(c),
            'suffix_n':sum(n for g,n in c.items() if g.endswith('ldy')),
            'suffix_types':sum(g.endswith('ldy') for g in c),
            'exact_attested_training_form_n':sum(c[g] for g in known),
            'exact_attested_training_form_types':sum(g in c for g in known)}
def start_sites(rows):
    selectable=[r for r in rows if r[-1] in known and r[0] not in excluded]
    same=bool(selectable)
    if not same: selectable=[r for r in rows if r[-1].endswith('ldy') and r[0] not in excluded]
    out=[]
    for r in selectable:
        if r[0] not in {o[0] for o in out}: out.append(r)
        if len(out)>=2: break
    return {'exact_whitelisted':same,'sites':out}
def analyse_book(path,strategy):
    raw=read(path,strategy)
    a=[r for r in raw if clear.fullmatch(r[-1])]
    suffix=[r for r in a if r[-1].endswith('ldy')]
    subsets={'all':a,'P0':[r for r in a if r[3]=='P0'],
        'exact_exposure_faces':[r for r in a if r[1] in {'f30v','f99v'}],
        'source_physical_leaves':[r for r in a if r[0] in excluded],
        'reserved_physical_leaves':[r for r in a if r[0] not in excluded],
        'reserved_P0':[r for r in a if r[0] not in excluded and r[3]=='P0'],
        'label_L_classes':[r for r in a if r[3].startswith('L')]}
    return {'before_clear_n':len(raw),'testing':{k:summary(v) for k,v in subsets.items()},
      'cited_positions':{f+':'+w: [r for r in a if r[1]==f and r[-1]==w] for f,w in tests},
      'types':dict(sorted(collections.Counter(r[-1] for r in suffix).items())),
      'suffix_faces':len({r[1] for r in suffix}),
      'suffix_class':dict(sorted(collections.Counter(r[3] for r in suffix).items())),
      'known_transfer':{w:[r for r in suffix if r[0] not in excluded and r[-1]==w] for w in sorted(known)},
      'first_by_rule':start_sites(a)}
def morphology(treebank):
    tails=['lentibus','entibus','ntibus','ibus']
    exact=['lentibus','olentibus','colentibus','ovulentibus','oculenti','oculentum','bovinum','bobium']
    splits={}
    sc=collections.Counter()
    signset={t:set() for t in tails}
    knownforms=collections.defaultdict(set)
    e=collections.defaultdict(list)
    suffix_proofs=collections.defaultdict(list)
    total=0
    for sp in ('train','dev','test'):
        path=root/f'la_{treebank}-ud-{sp}.conllu'
        if not path.is_file():continue
        n=0
        sentid=''
        for lineno,line in enumerate(path.open(encoding='utf8'),1):
            if line.startswith('# sent_id = '):sentid=line.strip().removeprefix('# sent_id = ')
            x=line.rstrip('\n').split('\t')
            if len(x)!=10 or not x[0].isdigit():continue
            _,w,lemma,upos,_,f,_,rel,_,_=x
            n+=1
            w=w.casefold();lemma=lemma.casefold(); fvs={}
            if f!='_': fvs={k:v.split(',') for k,v in (p.split('=',1) for p in f.split('|'))}
            ca=set(fvs.get('Case',[]));nums=set(fvs.get('Number',[]))
            target=bool(ca & {'Abl','Dat'} and 'Plur' in nums)
            confident=target and ca <= {'Abl','Dat'} and nums=={'Plur'}
            if target:sc['contains_dat_abl_plur']+=1
            if confident:sc['only_dat_abl_plur']+=1
            ref=(path.name,lineno,sentid,x[0],w,lemma,upos,f,rel)
            for t in tails:
                if w.endswith(t):
                    sc[t+'_all']+=1
                    signset[t].add(w)
                    if target:sc[t+'_contains_dat_abl_plur']+=1
                    if confident:sc[t+'_only_dat_abl_plur']+=1
                    if t=='lentibus':
                        suffix_proofs[w].append(ref)
                    knownforms[t].add(lemma)
            if w in exact: e[w].append(ref)
        splits[sp]=n;total+=n
    return {'total_syntactic_tokens':total,'by_split':splits,'counts':dict(sorted(sc.items())),
            'distinct':{k:{'forms':len(signset[k]),'lemma_annotations':len(knownforms[k])} for k in tails},
            'lentibus_forms':dict(sorted(suffix_proofs.items())), 'cited_words':{w:e[w] for w in exact}}
b={path[:2]:{kind:analyse_book(path,kind) for kind in ('strict','soft')} for path in books}
result={'books':b,'historical_Latin':{x:morphology(x) for x in ('udante','ittb')}}
print(json.dumps(result,ensure_ascii=False,indent=2))
