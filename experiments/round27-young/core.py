"""Static, independently implemented reproduction of Young 2025's published Latin path.
No upstream Python is executed. Parameters checked against saved JSON files and static tables.
"""
from pathlib import Path
import hashlib, re, csv, ast, json, os, statistics as S, itertools as it, fitz
from collections import Counter,defaultdict
D=Path(os.environ.get('VOY_MARG_DATA','inputs'))
H=Path(__file__).resolve().parent
C='c7c3b66fe6c4e5ea8c172df4c607befeae823740'
prefix='m27yt-'
def path(name):return D/(prefix+name.replace('/','_'))
def raw(name):return path(name).read_text(encoding='utf-8',errors='replace')
def rows(name):
    csv.field_size_limit(10000000)
    with path(name).open(encoding='utf-8',newline='') as f: return list(csv.DictReader(f))
def data(name):
    t=rows(name)
    a={row['folio']:row for row in t}
    assert len(a)==len(t)
    return a
def verify():
    m=json.loads((H/'pinned.json').read_text())
    for k,x in m['files'].items():
        b=path(k).read_bytes()
        assert hashlib.sha1(f'blob {len(b)}\0'.encode()+b).hexdigest()==x['git_blob'],k
        assert hashlib.sha256(b).hexdigest()==x['sha256'],k
    assert m['git_tree']==C
def const(filename):
    # Literal data from particular constant assignments only. No imports, exec or eval from author source.
    d={}
    for a in ast.parse(raw(filename)).body:
        if not isinstance(a,ast.Assign) or not isinstance(a.targets[0],ast.Name):continue
        name=a.targets[0].id;v=a.value
        if name in ('CLAUSE_ANCHOR','EVA_WORD','SEED','SEED_PATTERNS','TAG_FOLIO','PAGE_HASH','PAGE_EQ','FALLBACK'):
            d[name]=re.compile(ast.literal_eval(v.args[0]),re.I if len(v.args)>1 else 0)
        if name in ('CTX','STOP_ONCE','MED_LEX','EVA_ANCHORS','BAD','BAD_WORDS','BASE_UNITS'):d[name]=ast.literal_eval(v)
    return d
A=const('voynich_pipeline.py')
B=const('build_full_voynich_csv_strict.py')
K=sorted(A['BASE_UNITS'],key=lambda t:-len(t))
maps={c:json.loads(raw('output/mapping_'+c+'.json'))for c in ['botanical','astral','baths','poultice','closing']}
lex=A['MED_LEX']
verbs={'fac','usa'}
def ctx(pg):
    for x in ['astral','poultice','baths','closing']:
        if pg in A['CTX'][x]:return x
    return 'botanical'
def clean(s):
    s=re.sub(r'<[^>]+>',' ',s)
    s=re.sub(r'\[[^\]]+\]',' ',s)
    return ' '.join(re.sub(r'[^A-Za-z.\s]',' ',s).lower().split())
def passes(s):
    w=re.findall('[^.\\s]+',s)
    return len(w)>0 and 5*sum(bool(A['EVA_WORD'].match(x))for x in w)>=4*len(w) and not A['BAD'].intersection(s.split())
def clean_field(s):
    lines=[clean(x)for x in s.splitlines()if A['SEED'].search(x)and passes(clean(x))]
    return ' '.join(lines)if lines else clean(s)if passes(clean(s))else ''
def build(source='input/LSI_ivtff_0d.txt'):
    # Keep all source lines so that the origin of multiple text readings is explicit.
    res=defaultdict(list);loc=None
    assert A['BAD']==B['BAD_WORDS']
    for n,line in enumerate(raw(source).split('\n'),1):
        if line.startswith('#'):continue
        label=next((x for k in ('TAG_FOLIO','PAGE_HASH','PAGE_EQ') if (x:=B[k].search(line))),None)
        if label or loc is None:
            label=label or B['FALLBACK'].search(line)
            if label:loc=label[1].lstrip('0')+label[2].lower()
            continue
        if not B['SEED_PATTERNS'].search(line):continue
        t=clean(line)
        if not passes(t)or not any(a in t for a in B['EVA_ANCHORS']):continue
        m=re.match(r'\s*<([^<>;]+);([A-Z])>',line)
        ident=m[1]if m else f'unknown{n}'
        reader=m[2]if m else '?'
        res[loc].append((n,ident,reader,t))
    return res
def first_only(records):
    seen=set();out=[]
    for n,l,r,t in records:
        if l not in seen:
            seen.add(l);out.append(t)
    return ' '.join(out)
def translate_text(p,section):
    m=maps[section];mm=m['unit_map'];cm=m['char_map']
    assert set(mm)==set(K)
    result=[]
    while p:
        key=next((k for k in K if p.startswith(k)),None)
        if key:
            result.extend(mm[key].split());p=p[len(key):]
        else:
            v=cm.get(p[0])
            if v:result.append(v)
            p=p[1:]
    return result
def command(a):return ['fac' if set(a)&{'quando','tempus','coquere','clavis'} else 'usa']
def decode(text,section):
    seen=[];out=[]
    for rawfrag in A['CLAUSE_ANCHOR'].split(' '.join(text.split())):
        if not rawfrag.strip():continue
        found=set();vals=[]
        for t,g in it.groupby(translate_text(rawfrag,section)):
            if t in A['STOP_ONCE'] and t in found:continue
            found.add(t);vals.append(t)
        if not vals:continue
        vals.extend(command(vals)); cls=set(vals)
        if any(25*len(cls&s)>=22*len(cls|s) for s in seen):continue
        out.append(vals);seen.append(cls)
    if not out and text.strip():
        v=translate_text(' '.join(text.split()[:6]),section)
        if v:out.append(v+command(v))
    return out
def texts(f,original,rr):
    mapped=sorted(k for k,v in maps[ctx(f)]['char_map'].items()if v)
    rev=iter(reversed(re.findall('[a-z]+',original)))
    yield 'given',original
    yield 'reverse',re.sub('[a-z]+',lambda m:next(rev),original)
    yield 'shift',original.translate(str.maketrans(''.join(mapped),''.join(mapped[1:]+mapped[:1])))
    if f in rr and ' '.join(r[-1]for r in rr[f])==original:yield 'single',first_only(rr[f])
def latin(clauses):return ' '.join(it.chain.from_iterable(clauses))
def score(clauses):
    text=latin(clauses).split();n=len(text);m=len(clauses)
    assert all(c[-1]in verbs and all(w in lex for w in c[:-1]) for c in clauses)
    assert sum(t in lex for t in text)==n-m
    return {'n':n,'commands':m,'LexAl':round((n-m)/(n or 1),4)}
def run():
    verify()
    v=data('input/voynich_full_transcription.csv')
    out=data('output/decoded_folios.csv');met=data('output/metrics.csv')
    assert set(v)==set(out)==set(met)
    rr=build()
    for f,row in v.items():
        ev=clean_field(row['text'])
        dec={a:decode(t,ctx(f))for a,t in texts(f,ev,rr)}
        yield f,ev,rr[f],dec,out[f],met[f]
def print_table():
    t=fitz.open(path('output/Voynich_Decipherment.pdf'));rows={}
    for i in range(2,8):
        for g in re.finditer(r'(?m)^(\d+[rv])\s+([a-z]+)\s+(\d\.\d+)\s+',t[i].get_text()):
            assert g[1]not in rows
            rows[g[1]]=(i+1,g[2],float(g[3]))
    return rows
def report():
    table=print_table();per={};lexemes={};obs=Counter();live=Counter();al=Counter();aliases=Counter()
    for k,m in maps.items():
        vocab=set(m['char_map'].values())-{''}
        for s in m['unit_map'].values():vocab.update(s.split())
        lexemes[k]=dict(nonempty=len(vocab),extra=sorted(vocab-lex))
    for f,ev,records,dec,stored,met in run():
        given=dec['given'];summary={k:score(v)for k,v in dec.items()}
        ok={'source':' '.join(r[-1]for r in records)==ev,'eva':ev==stored['eva'],
            'context':ctx(f)==stored['context']==met['context'],'latin':latin(given)==stored['latin'],
            'nclauses':len(given)==int(met['clauses_kept']),'lex':summary['given']['LexAl']==float(met['lexicon_alignment']),
            'print':f in table and table[f][1]==ctx(f)and table[f][2]==float(met['lexicon_alignment'])}
        if ok['source']:
            layer=defaultdict(list);rr=Counter()
            for n,l,r,t in records:
                layer[l].append((r,t));rr[r]+=1
            dups=sum(len(set(r for r,t in v))>1 for v in layer.values())
            discrep=sum(len(set(t for r,t in v))>1 for v in layer.values())
            live.update(rr);al.update(dict(pages=1,lines=len(records),loci=len(layer),multi=dups,distinct_text=discrep,
                 multi_page=int(dups>0),changed=int(latin(given)!=latin(dec['single']))))
            aliases.update(Counter(len(v) for v in layer.values()))
        obs.update({k:int(v) for k,v in ok.items()})
        per[f]=dict(verify=ok,results=summary)
    agg={}
    for k in ['given','reverse','shift','single']:
        x=[p['results'][k] for p in per.values() if k in p['results']]
        base=[p['results']['given']for p in per.values()if k in p['results']]
        agg[k]=dict(npages=len(x),empty=sum(a['n']==0 for a in x),mean=round(S.mean(a['LexAl']for a in x),8),
               gt=sum(a['LexAl']>b['LexAl']for a,b in zip(x,base)),eq=sum(a['LexAl']==b['LexAl']for a,b in zip(x,base)),
               ntotal=sum(a['n']for a in x),commands=sum(a['commands']for a in x))
    rawm=data('output/metrics.csv');old=data('output/voynich_translations.csv')
    return dict(version=C,lexicon_size=len(lex),mapped=lexemes,nfolio=len(per),nprint=len(table),counts=obs,streams=live,
             composition=al,multiplicity=aliases,metrics=agg,mean_reported_csv=round(S.mean(float(v['lexicon_alignment']) for v in rawm.values()),8),
             old=dict(rows=len(old),mean_coherence=round(S.mean(float(v['coherence'])for v in old.values()),5)),
             unmatched_print=sorted(set(table)^set(per)),by_folio=per)
if __name__=='__main__':print(json.dumps(report(),indent=2,ensure_ascii=False))

