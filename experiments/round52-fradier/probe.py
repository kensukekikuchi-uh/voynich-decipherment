"""Read frozen public DOI descriptions and textual editions; no source code from the claims."""
import argparse, collections, hashlib, json, pathlib, re

p=argparse.ArgumentParser()
p.add_argument('input_dir',type=pathlib.Path)
p.add_argument('transcript_repo',type=pathlib.Path)
a=p.parse_args()
DATA=a.input_dir
BASE=a.transcript_repo
ROOT=pathlib.Path(__file__).resolve().parent
H=lambda f: hashlib.sha256(f.read_bytes()).hexdigest()
for name,expected in [('PLAN.md','7242a73775ef695e497e94f2c35f1017e09d3c67896b1dbbf58831fc506cf2bc'),
                     ('AMENDMENT.md',(ROOT/'AMENDMENT.sha256').read_text().split()[0])]:
    assert H(ROOT/name)==expected
doi_hash={
    '18307882':'51a96387370813146f855797707e67bc083c7950e4110c609386feb0e5e33b51',
    '18307880':'b564246a20d2b35965ac54b4c1e4e85b20bec3eb6ccf3183b8ddc3d3c416bbad',
    '18307160':'26226623033dba368966587cd5740e0ed4157fccb66f23f72cb6a60f25c2f535',
}
desc={}
for doi,dig in doi_hash.items():
    f=DATA/f'doi-{doi}.json'
    assert H(f)==dig
    m=json.loads(f.read_bytes())['data']['attributes']
    assert m['doi']==f'10.5281/zenodo.{doi}' and m['publicationYear']==2026
    ds=m['descriptions'][0]['description']
    assert m['creators'][0]['familyName'].casefold()=='fradier'
    desc[doi]=ds
main=desc['18307882']
assert 'daiin\nunité terminale / fermeture\ntoutes' in main
assert 'fermeture terminale\ntoutes sections' in desc['18307880']
assert 'Présence sur plusieurs pages distinctes' in main
claims={}
notes={}
for face,n in [('f18r',6),('f67v',7)]:
    txt=main.split(f'Exemple complet – page {"cosmologique " if face=="f67v" else ""}{face}',1)[1]
    tokenline=next(x for x in txt.splitlines() if ' – ' in x)
    s=tokenline.removeprefix('Mots dominants identifiés').removeprefix('Mots dominants').strip()
    toks=tuple(s.split(' – '))
    assert len(toks)==6 and all(re.fullmatch('[a-z]+',z) for z in toks),(face,toks)
    claims[face]=toks
    notes[face]=n
extra = desc['18307160']
tab=extra.split('Exemple de page',1)[1].split("\n3️⃣ Exemples d'utilisation page par page",1)[0].strip()
tab=[z.strip().splitlines() for z in re.split(r'\n{3,}',tab)]
targets={'f18r':('f18r',),'f67v':('f67v',),'f18r / f67v':('f18r','f67v')}
subtable=[(i,q[0],targets[q[3].strip()]) for i,q in enumerate((v for v in tab if len(v)==4),1)
          if q[3].strip() in targets]
assert len(subtable)==55 and any(w=='otararain' and len(fs)==2 for _,w,fs in subtable)
data_before=extra.split("\n3️⃣ Exemples d'utilisation page par page",1)[1].split('\n4️⃣ Utilisation pratique',1)[0]
seq={}
for face in ['f18r','f67v']:
    part=data_before.split('Exemple page '+face,1)[1]
    string=next(x for x in part.splitlines() if re.fullmatch('[a-z]+(?: [a-z]+){4,}',x.strip()))
    seq[face]=tuple(string.strip().split())
assert len(seq['f18r'])==11 and len(seq['f67v'])==7

HELD = {
    'herbal':('f21r','f21v','f49r','f49v'),
    'bathing':('f77r','f77v','f84r','f84v'),
    'stars':('f106r','f106v','f113r','f113v'),
}
VERS={
    'ZL3b':('ZL3b-n.txt','bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc'),
    'IT2a':('structure/IT2a-n.txt','7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5'),
}
TAG=re.compile(r'^<(f\d+[rv]\d*)\.(\d+),.([A-Z].)>\s*(.*)$')
WORD=re.compile(r'[a-z]+')
BASEF=re.compile(r'f\d+[rv]')
BARE=('daiin','aiin','chol')
def without_comments(raw):
    return re.sub(r'<(?!->)[^>]*>','',raw).strip()
def fields(raw, commas):
    # Preserve doubtful group positions: unknown cells are not silently removed.
    clean=without_comments(raw)
    segments=[]
    for j,segment in enumerate(clean.split('<->'),1):
        w=[x for x in re.split(r'[.,]' if commas else r'\.',segment.strip(' .')) if x]
        if w: segments.append((j,[(x if WORD.fullmatch(x) else None) for x in w],w))
    return segments
def gather(file):
    rows=[]
    for line in file.read_text(encoding='latin-1').splitlines():
        m=TAG.match(line)
        if not m:continue
        face,num,kind,raw=m.groups()
        rows.append((face,int(num),kind,raw))
    return rows
def canon(face):return BASEF.match(face)[0]
def parse(rows,changes):
    return [(face,n,kind,'<$>' in raw,fields(raw,changes)) for face,n,kind,raw in rows]
def where(parsed):
    occurrences=collections.defaultdict(list)
    for f,n,k,end,ss in parsed:
        for i,g,raw in ss:
            for pos,u in enumerate(g,1):
                if u is not None:occurrences[u].append((f,n,k,i,pos))
    return occurrences
def accounts(entries,oc):
    out={}
    for face, words in entries.items():
        h=[]
        for w in words:
            o=[(f,n,j) for f,n,k,i,j in oc.get(w,[]) if canon(f)==face]
            h.append((w,len(o),o))
        out[face]={'exact_witnesses':sum(bool(n) for w,n,o in h),'tested':len(h),'positions':h}
    return out
def LCS(a,b):
    row=[0]*(len(a)+1)
    for c in b:
        nxt=[0]
        for i,x in enumerate(a,1):nxt.append(row[i-1]+1 if x==c else max(nxt[-1],row[i]))
        row=nxt
    return row[-1]
def excerpt(parsed):
    out={}
    for face, sample in seq.items():
        panels=collections.defaultdict(list)
        full=[]
        best=0
        best_loci=[]
        for f,n,k,end,ss in parsed:
            if canon(f)!=face:continue
            for i,words,original in ss:
                panels[f]+=words
                for j in range(len(words)):
                    for m in range(len(sample)):
                        c=0
                        while j+c<len(words) and m+c<len(sample) and words[j+c]==sample[m+c]:
                            c+=1
                        if c==len(sample):full.append([f,n,i,j+1])
                        w=[f,n,i,j+1,m+1,c]
                        if c and c==best and w not in best_loci:best_loci.append(w)
                        if c>best:best,best_loci=c,[w]
        out[face]={'sample_length':len(sample),'full_exact_within_unbroken_locus':full,
                   'longest_exact_span_length':best,'span_positions':best_loci,
                   'ordered_subsequence_lengths':{f:LCS(sample,words) for f,words in sorted(panels.items())}}
    return out
sections_positions=('first','interior','last','p_end_last','other_last')
def tally(parsed, scope):
    cl={x:collections.Counter() for x in sections_positions}
    physical=0
    broken_end=0
    single=0
    marked=0
    for face,n,kind,end,ss in parsed:
        if face not in scope or kind!='P0':continue
        w=[z for i,t,raw in ss for z in t]
        physical+=1
        marked+=int(end)
        if len(w)<2:
            single+=1
            continue
        broken_end+=int(w[-1] is None)
        for i,u in enumerate(w):
            if u is None:continue
            b='first' if i==0 else ('last' if i==len(w)-1 else 'interior')
            keys=[b]+([('p_end_last' if end else 'other_last')] if b=='last' else [])
            for k in keys:
                cl[k]['denominator']+=1
                if u in BARE:cl[k][u]+=1
                if u.startswith('qo'):cl[k]['qo_initial_prefix']+=1
    metrics={
        k:{i:cl[k][i] for i in ('denominator',*BARE,'qo_initial_prefix')}
        for k in sections_positions}
    return {'physical_P0_lines':physical,'explicit_paragraph_end_marks':marked,
            'singleton_or_empty_lines_excluded':single,'unreadable_last_cell_of_multirow':broken_end,
            'metrics':metrics}
def tabcount(oc):
    total=collections.Counter()
    statuses=collections.Counter()
    cautious=[]
    for i,w,fs in subtable:
        if not WORD.fullmatch(w.lower()):
            statuses['not_lower_ascii_when_case_folded']+=1
            cautious.append((i,'not_ascii',fs))
            continue
        if w!=w.lower():statuses['case_only_normalized']+=1
        group=oc.get(w.lower(),[])
        for f in fs:
            n=sum(canon(r[0])==f for r in group)
            total[f,'tested']+=1
            total[f,'present']+=int(n>0)
        exact_faces=len({canon(r[0]) for r in group})
        statuses['strict_multi_face']+=int(exact_faces>=2)
        statuses['strict_single_face']+=int(exact_faces==1)
        statuses['strict_absent_all']+=int(exact_faces==0)
    return {
        'total_rows':len(subtable),
        'counts':{f:{q:total[f,q] for q in ('tested','present')} for f in claims},
        'extra_excluded_indices':cautious,'whole_manuscript_row_outcome':dict(statuses),
    }
result={'registered_fixed_faces':HELD,'sets':{}}
for v,(fn,hash0) in VERS.items():
    f=BASE/fn
    assert H(f)==hash0
    rows=gather(f)
    cfg={}
    for changes in [False,True]:
        pr=parse(rows,changes)
        oc=where(pr)
        goals={
            word:{'n':len(oc.get(word,[])),
                  'physical_numbered_leaves':len({canon(r[0])[:-1] for r in oc.get(word,[])}),
                  'example_visual_positions':[r for r in oc.get(word,[]) if canon(r[0]) in claims]}
            for word in ['otararain','darod']}
        pres=accounts(claims,oc)
        pdf_paths=(
            (face,n,kind,base,[x for idx,z,raw2 in ss for x in raw2 if (x.startswith(base) or x.endswith(base)) and x!=base])
            for face,n,kind,end,ss in pr if canon(face) in claims for base in ['darod','salal'])
        cautions=[(face,n,kind,base,w) for face,n,kind,base,w in pdf_paths if w]
        cfg['comma_as_space' if changes else 'strict']={
            'named_examples_presence':pres,
            'specific_example_baseline':goals,
            'candidate_larger_orthographies_not_matches':cautions,
            'table_example_attestations':tabcount(oc),
            'illustrative_sequence_checks':excerpt(pr),
            'held_positions_full':tally(pr,set(sum((list(x) for x in HELD.values()),[]))),
            'held_positions_by_section':{key:tally(pr,set(fs)) for key,fs in HELD.items()},
            'held_positions_by_face':{g:{f:tally(pr,{f}) for f in fs} for g,fs in HELD.items()},
        }
    result['sets'][v]=cfg
print(json.dumps(result,ensure_ascii=False,indent=2))
