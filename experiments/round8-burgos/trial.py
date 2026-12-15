"""A source-provenance test, not a proposed translation. No lexicon is used to identify a source match."""
from inputs import *
from collections import Counter,defaultdict
from itertools import chain
from pathlib import Path
import csv,sys,json,subprocess,xml.etree.ElementTree as ET,zipfile,math
anchors=tuple('daiin chedy shedy chol qokedy'.split())
article=tuple('shedy qokedy chol daiin'.split())
def write(name,recs):
    path=Path(name)
    with path.open('w',newline='',encoding='utf8') as f:
        w=csv.DictWriter(f,fieldnames=list(recs[0]),delimiter='\t',lineterminator='\n')
        w.writeheader();w.writerows(recs)
def uhash(w):
    return hashlib.sha256('.'.join(w).encode()).hexdigest()
def lineset(edition, data,ivt):
    return list(stolfi(data) if edition=='H' else iv(ivt,edition))
def check_tables(d,data):
    records=[]
    for f,(i,fn,n,h) in BOOKS.items():
        path=data/(fn+'.pdf')
        pages=ET.fromstring(subprocess.check_output(['pdftotext','-bbox',str(path),'-'])).findall('.//{*}page')
        with fitz.open(path) as pdf:
            assert len(pages)==len(pdf)
            for pi,(p,t) in enumerate(zip(pdf,pages)):
                cells=p.find_tables().tables[0].rows
                all_words=[]
                for z in t.findall('.//{*}word'):
                    x1,y1,x2,y2=[float(z.attrib[k]) for k in ['xMin','yMin','xMax','yMax']]
                    all_words.append((round((y1+y2)/2,2),(x1+x2)/2,z.text))
                for j,row in enumerate(cells):
                    if not pi and j<2:continue
                    def inside(pos):
                        l,u,r,b=row.cells[pos]
                        return tuple(v for y,x,v in sorted(all_words) if l<=x<r and u<=y<b)
                    num=int(inside(0)[0]);w=inside(1); expected,_,page=d[f][num]
                    assert w==expected and page==pi+1,(f,pi,num,w,expected)
                    records.append(dict(appendix=i,face=f,pdf_page=pi+1,block=num,letters=sum(map(len,w)),words=len(w),
                        qokedy=w.count('qokedy'),source_column_x0_y0_x1_y1=','.join('%.2f'%x for x in row.cells[1]),
                        exact_match_Poppler_and_PyMuPDF=1,token_sequence_SHA256=uhash(w)))
    assert len(set((r['face'],r['block']) for r in records))==len(records)==135
    write('source-columns.tsv',records)
def flat(seqs):
    return tuple(chain.from_iterable(seqs))
def occurrences(d):
    return [(f,i,b[0]) for f,v in d.items() for i,b in v.items()]
def matches(lines,windows):
    # A hit within a single IVTFF/EVT locus; position is 1-based dot-field.
    # Cross-line position instead counts 1-based soft token within the printed panel order.
    # Joined position counts 1-based stripped symbols including one '#' for an uncertain glyph.
    hardloc=defaultdict(list); softloc=defaultdict(list); joinedloc=defaultdict(list)
    parts=defaultdict(list)
    sizes=set(map(len,windows))
    def matchwords(a,loc,d):
        for n in sizes:
            for i in range(len(a)-n+1):
                w=a[i:i+n]
                if w in windows:d[w].append((loc,i+1))
    for panel,loc,s in lines:
        parts[panel].append(s)
        matchwords(hard(s),loc,hardloc)
    bykey=defaultdict(set)
    for w in windows:bykey[''.join(w)].add(w)
    for panel,seqs in parts.items():
        soft=flat(tolerant(s) for s in seqs)
        matchwords(soft,panel,softloc)
        r=''.join(rawjoined(s) for s in seqs)
        for k,ws in bykey.items():
            start=0
            while (i:=r.find(k,start))>=0:
                for w in ws:joinedloc[w].append((panel,i+1))
                start=i+1
    return hardloc,softloc,joinedloc
def local(hits,f):
    return any(faceof(p.split('.')[0])==f for p,i in hits)
def fullstock(lines):
    return Counter(flat(tolerant(s) for p,l,s in lines))
def stok(stat):
    return dict(total=sum(stat.values()),clean=sum(stat.values())-stat['#'],unknown=stat['#'],
        types=len(stat.keys()-{'#'}),**{w:stat[w] for w in anchors},qokeedy=stat['qokeedy'])
def tally(d,ed,lines):
    allw=occurrences(d)
    ss={w for f,i,w in allw}|{article}
    windows=ss|{('qokedy',)}
    realctrl={}
    for f,v in d.items():
        L=[(p,l,s) for p,l,s in lines if faceof(p)==f]
        for n in sorted({len(z[0]) for z in v.values()}|{4}):
            # One genuine, uncontested full-locus control per tested length on each face, if present.
            realctrl[f,n]=next(((loc,w) for p,loc,s in L for w in subseqs(hard(s),n)),None)
            if realctrl[f,n]:windows.add(realctrl[f,n][1])
    hardloc,softloc,rawloc=matches(lines,windows)
    scored=[];ledger=[];controls=[];quant=[]
    for f,v in d.items():
        L=[(p,l,s) for p,l,s in lines if faceof(p)==f]
        claimed=[a[0] for a in v.values()]
        actual=fullstock(L)
        exp=Counter(flat(claimed))
        # Count matches by block, not by number of locations. Duplicates are not independent.
        metrics=[sum(int(local(D[w],f)) for w in claimed) for D in (hardloc,softloc,rawloc)]
        anyloc=[sum(bool(D[w]) for w in claimed) for D in (hardloc,softloc,rawloc)]
        cap=sum((exp&actual).values())
        prefix=0;seq=flat(tolerant(s) for p,l,s in L)
        for x,y in zip(flat(claimed),seq):
            if x==y:prefix+=1
            else:break
        char_total=sum(len(rawjoined(s)) for _,_,s in L)
        bypanel=defaultdict(str)
        for p,l,s in L:bypanel[p]+=rawjoined(s)
        cc=Counter(''.join(bypanel.values()))
        req=Counter(''.join(flat(claimed)))
        stock_bound=min(cc[z]//mult for z,mult in Counter('qokedy').items())
        # "#": one placeholder in this encoded stream. No finite bound presumed for missing manuscript passages.
        scored.append(dict(edition=ed,face=f,panels=','.join(dict.fromkeys(p for p,l,s in L)),loci=len(L),blocks=len(v),
            unique_blocks=len(set(claimed)),claimed_tokens=sum(exp.values()),claimed_qokedy=exp['qokedy'],
            line=metrics[0],panel=metrics[1],joined=metrics[2],any_line=anyloc[0],any_panel=anyloc[1],any_joined=anyloc[2],
            exact_prefix_tokens=prefix,bag_ceiling_clean=cap,bag_ceiling_if_1_per_unclear=min(sum(exp.values()),cap+actual['#']),
            **stok(actual),joined_qokedy=sum(s.count('qokedy') for s in bypanel.values()),
            raw_q_letters=cc['q'],raw_qokedy_letter_upper_if_known=stock_bound,raw_chars_incl_markers=char_total,required_chars=sum(req.values())))
        for x in sorted(set(anchors)|set(exp.keys())|{'qokeedy'}):
            quant.append(dict(edition=ed,face=f,entry=x,claim=exp[x],certain=actual[x],unknown_tokens=actual['#'],max_exact_assignments=min(exp[x],actual[x])))
        for i,(w,lit,pg) in v.items():
            ledger.append(dict(edition=ed,face=f,appendix=BOOKS[f][0],pdf_page=pg,block=i,token_sequence_SHA256=uhash(w),
                line_hits=';'.join(f'{loc}:{k}' for loc,k in hardloc[w]),panel_hits=';'.join(f'{loc}:{k}' for loc,k in softloc[w]),joined_hits=';'.join(f'{loc}:{k}' for loc,k in rawloc[w])))
    for (f,n),c in realctrl.items():
        if not c:
            controls.append(dict(edition=ed,face=f,size=n,from_locus='no eligible locus',line='',panel='',joined=''));continue
        loc,w=c
        vals=[int(local(D[w],f)) for D in (hardloc,softloc,rawloc)]
        assert vals==[1,1,1],(ed,f,loc,w,vals)
        controls.append(dict(edition=ed,face=f,size=n,from_locus=loc,line=vals[0],panel=vals[1],joined=vals[2]))
    x=stok(fullstock(lines))
    counts=dict(edition=ed,loci=len(lines),panels=len({p for p,l,s in lines}),**x,
       qokedy_joined=len(rawloc.get(('qokedy',),[])),
       distinct_claims=len(ss-{article}),article_strict=len(hardloc[article]),article_panel=len(softloc[article]),article_joined=len(rawloc[article]),
       article_appendixD=int(article in set(subseqs(flat(v[0] for v in d['f1r'].values()),4))))
    return scored,ledger,controls,quant,counts

def historical_controls(data,d):
    # Extra diagnostics: permit Stolfi % fillers, commas as optional edges, and line wrap.
    # Never splice different witnesses or images. A witness may lack physical lines.
    witnesses=defaultdict(list)
    raw=gzip.decompress((data/'text16e6.evt.gz').read_bytes()).decode('latin1')
    for line in raw.splitlines():
        m=re.match(r'^<([^ >;]+);([^ >;]+)>\s*(.*?)\s*$',line)
        if not m:continue
        loc,tag,s=m.groups()
        s=re.sub(r'\{[^}]*\}','',s).replace('!','').replace('%','').replace(',','.')
        s=re.sub(r'[-=]$','',s).replace('-','|').replace('=','|')
        witnesses[tag].append((loc.split('.')[0],loc,s))
    recs=[]
    q=('qokedy',);qq=('qokedy','qokedy');anchors2={article,q,qq}
    req={w for f,i,w in occurrences(d)}
    fourarg=set(BOOKS)
    for tag,lines in sorted(witnesses.items()):
        hardloc,softloc,rawloc=matches(lines,req|anchors2)
        def target(ps):return sum(faceof(p.split('.')[0]) in fourarg for p,i in ps)
        def hit(z):return sum(bool(z[w]) for w in req)
        recs.append(dict(tag=tag,loci=len(lines),target_loci=sum(faceof(p) in fourarg for p,l,s in lines),
            total_qokedy=len(softloc[q]),target_qokedy=target(softloc[q]),target_joined_qokedy=target(rawloc[q]),
            adj_qq_corpus=len(softloc[qq]),adj_qq_target=target(softloc[qq]),adj_qq_joined_corpus=len(rawloc[qq]),
            article_corpus=len(softloc[article]),article_joined_corpus=len(rawloc[article]),
            any_reported_block_distinct_strict=hit(hardloc),any_reported_block_distinct_soft=hit(softloc),any_reported_block_distinct_joined=hit(rawloc)))
    write('witnesses.tsv',recs)
def lexcheck(data,lines,d):
    r=list(csv.DictReader((data/'lex.csv').open(encoding='utf-8-sig')))
    by=defaultdict(list)
    for z in r:by[z['EVA Token']].append(z)
    source=fullstock(lines);source.pop('#',None)
    allclaims=Counter(flat(w for f,i,w in occurrences(d)))
    conflict=sum(len({z['Abs Frequency Corrected'] for z in vals})>1 for vals in by.values())
    def freqs(keys):
        return sum(int(by[k][0]['Abs Frequency Corrected']) for k in keys) if not conflict else 'n/a'
    tokens_total=sum(source.values())
    r0=dict(rows=len(r),unique_exact_keys=len(by),keys_multiple_rows=sum(len(v)>1 for v in by.values()),
        keys_with_different_literal_gloss_strings=sum(len({a['Romance Latin'] for a in v})>1 for v in by.values()),
        blank_gloss_rows=sum(not x['Romance Latin'].strip() for x in r),
        unresolved_review_rows=sum(x['Notes']=='Token to review' for x in r),
        generic_ritual_variant_rows=sum(x['Romance Latin']=='ritual word (variant)' for x in r),
        declared_absent_rows=sum(x['Attested in EVA']=='No' for x in r),conflicting_frequency_keys=conflict,
        summed_freq_once_each_exact_key=freqs(by),H_clean=tokens_total,H_types=len(source))
    for label,keys in [('any',set(by)),('nonreview',{x['EVA Token'] for x in r if x['Notes']!='Token to review'}),
                       ('nonreview_nonempty_unique_literal',{k for k,v in by.items() if len({x['Romance Latin'] for x in v})==1 and any(x['Notes']!='Token to review' and x['Romance Latin'] for x in v)})]:
        r0['types_'+label]=len(set(source)&keys);r0['tokens_'+label]=sum(source[x] for x in keys)
    Path('lexicon.json').write_text(json.dumps(r0,indent=2)+'\n')
    recs=[]
    for k in sorted(set(allclaims)|set(anchors)):
        entries=by.get(k,[])
        recs.append(dict(word=k,claimed_D_to_G=allclaims[k],found_H=source[k],dictionary_rows=','.join(x['ID'] for x in entries),
          dictionary_frequency=','.join(sorted({x['Abs Frequency Corrected'] for x in entries})),
          gloss_variants=len({x['Romance Latin'] for x in entries}),marked_review=sum(x['Notes']=='Token to review' for x in entries)))
    write('lexicon-anchors.tsv',recs)
    return r0
def check_blind(data,ivt):
    hashes={'candidate.tsv':'d5f36f8ac7ca61c03a296f1676e9aee012b8376961e7ef3df1d60c482e3bc564',
        'answer.tsv':'5245d7ef35887dd1641606e67d942d79b64c241e7fb1b6d63f70a4c51cef6ff0',
        'blind-results.tsv':'30df32a2ea169cd6ab315a06cb56e8e460d37771d3b06f4128bed564fa969793'}
    def keyed(name):
        path=(ROOT/'blind' if name.startswith('blind-') else data)/name
        assert sha(path)==hashes[name]
        return {x['id']:x for x in csv.DictReader(path.open(),delimiter='\t')}
    key=keyed('answer.tsv');cand=keyed('candidate.tsv');scored=keyed('blind-results.tsv')
    assert set(key)==set(cand)==set(scored) and len(scored)==294
    reference={n[:2]:side_windows(iv(ivt,n),range(3,19)) for n in list(IV)[:2]}
    totals=defaultdict(Counter);uniq=defaultdict(set)
    for cid in key:
        r=scored[cid];v=tuple(cand[cid]['sequence'].split('.'));f=cand[cid]['face'];group=key[cid]['class']
        for edition in reference:
            assert int(r[edition])==(v in reference[edition][f,len(v)])
        a,b=map(int,(r['IT'],r['ZL']))
        for tag in [(f,group),('all',group)]:
            totals[tag].update(dict(total=1,IT=a,ZL=b,either=max(a,b),both=min(a,b)))
            uniq[tag].add((f,v))
    recs=[dict(face=f,group=g,unique_face_and_sequence=len(uniq[f,g]),**s) for (f,g),s in sorted(totals.items())]
    write('blinded.tsv',recs)
def parts(data):
    res=[]
    for name in ('lex.xlsx','colloc.xlsx','stat.xlsx'):
        with zipfile.ZipFile(data/name) as z:
            w=ET.fromstring(z.read('xl/workbook.xml')).findall('.//{*}sheet')
            rel=ET.fromstring(z.read('xl/_rels/workbook.xml.rels'))
            names={k.attrib['Id']:k.attrib['Target'] for k in rel}
            for s in w:
                fn=names[s.attrib['{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id']]
                root=ET.fromstring(z.read(fn[1:] if fn.startswith('/') else ('xl/'+fn)))
                res.append(dict(package=name,sheet=s.attrib['name'],dimension=root.find('{*}dimension').attrib['ref'],rows=len(root.findall('.//{*}row'))))
    write('package-structure.tsv',res)
def markers(d):
    # Diagnostics, not a claim that author's unstated stanza boundaries are table rows.
    rows=[]
    for f,blocks in d.items():
        b=list(blocks.values())
        x=Counter(flat(z[0]for z in b));y=Counter(re.findall('[a-z]+',' '.join(z[1]for z in b)))
        assumed=('herba','radix','folia')
        rows.append(dict(appendix=BOOKS[f][0],face=f,daiin=x['daiin'],block_end_daiin=sum(z[0][-1]=='daiin' for z in b),
            literal_amen=y['amen'],block_end_amen=sum(bool(re.search(r'\bamen\W*$',z[1])) for z in b),
            raw_chedy=x['chedy'],literal_radix=y['radix'],literal_facit=y['facit'],
            literal_cluster_same_block=sum(set(assumed)<=set(re.findall('[a-z]+',z[1])) for z in b)))
    write('marker-check.tsv',rows)
def main(data,ivt):
    for fn,r in json.loads((ROOT/'manifest.json').read_text())['files'].items():
        if r.get('scope')!='origin-only':assert sha((ivt if fn.endswith('.txt') else data)/fn)==r['sha256'],fn
    d=books(data)
    check_tables(d,data);parts(data);markers(d)
    check_blind(data,ivt)
    historical_controls(data,d)
    results=[[],[],[],[],[]]
    for ed in ['H']+list(IV):
        lines=lineset(ed,data,ivt)
        if ed=='H':print(lexcheck(data,lines,d))
        q=tally(d,ed,lines)
        for i,x in enumerate(q):results[i].extend(x if isinstance(x,list) else [x])
    for name,rows in zip(['audit','occurrences','positive','stock','manuscript'],results):
        write(name+'.tsv',rows)
    for x in results[-1]:print(x)
if __name__=='__main__':
    main(*map(Path,sys.argv[1:]))

