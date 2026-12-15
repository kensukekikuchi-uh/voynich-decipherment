"""Diagnostic, NOT pre-registered or literal key recovery. Reconstruct published counts directly from historical input."""
from trial import write, anchors, article, matches, occurrences, books
from inputs import BOOKS,sha,ROOT,faceof,tolerant,rawjoined
from collections import Counter,defaultdict
import csv,gzip,hashlib,json,re,sys,tarfile,zipfile,math
from pathlib import Path
assert sha(ROOT/'ORIGIN.md')=='e2c6362a4df6de08752ae187e2464b7642cad31a2ac814e68ff0796dacdb5943'
assert sha(ROOT/'ORIGIN2.md')=='ad938f386980e0ff5604ad0acd2b8950f2b3fbf9bd58f8b6b1a1f68cf78e60c3'
BLOCK_EXP=re.compile(r'^<([^ >;]+);([^ >;]+)>\s*(.*?)\s*$')
def runs(s):return Counter(re.findall(r'[a-z]+',s))
def hfold(archive):
    raw=gzip.decompress(archive).decode('latin-1')
    # Six diagnostic paths applied in the initial discovery screen.
    lines=[s for s in raw.splitlines() if re.match(r'^<[^>]+;.>',s)]
    by='\n'.join(lines)
    payload=re.sub(r'<[^>]*>', '',by)
    nofill=re.sub('[!%]', '',payload)
    clear=re.sub('[!%]', '',re.sub(r'\{[^}]*\}', '',payload))
    Honly=re.sub('[!%]', '',re.sub(r'\{[^}]*\}', '',re.sub(r'<[^>]*>', '','\n'.join(s for s in lines if re.match(r'^<[^>]+;H>',s)))))
    return {'S0-all-sensitive':raw,'S1-tagged-lines-only':by,'S2-payload-with-comments':payload,'S3-as-S2-except-fillers':nofill,'S4-as-S3-except-comments':clear,'S5-as-S4-H-only':Honly,'S6-all-lowercased':raw.lower()}
def partition(s,lsi):
    parts={k:Counter() for k in ('nontranscription','pageheader','locustag','inline','payload')}
    w=defaultdict(Counter)
    evidence=defaultdict(list)
    for no,line in enumerate(s.splitlines(),1):
        if not line:continue
        m=BLOCK_EXP.match(line)
        def add(n,st):
            v=runs(st);parts[n].update(v)
            for word in v:
                if len(evidence[word])<3:evidence[word].append(no)
            return v
        if m:
            p,t,payload=m.groups()
            add('locustag',line.split('>',1)[0])
            rr=r'<[^>]*>' if lsi else r'\{[^}]*\}'
            add('inline',' '.join(re.findall(rr,payload)))
            v=add('payload',re.sub(rr,' ',payload))
            w[t].update(v)
        else:
            if not line.startswith(('#','<')):assert not line.strip(),line
            add('nontranscription' if line.startswith('#') else 'pageheader',line)
    assert sum(w.values(),Counter())==parts['payload']
    assert sum(parts.values(),Counter())==runs(s)
    return parts,w,evidence
def ivt0d(s):
    out=defaultdict(list)
    for line in s.splitlines():
        m=BLOCK_EXP.match(line)
        if not m:continue
        p,t,r=m.groups()
        p=p.split(',')[0]
        r=re.sub(r'<![^>]*>|<[%$]>|<@[^>]*>','',r)
        r=r.replace('<->','|').replace('!','').strip()
        assert re.fullmatch(r'[a-z?.%|,]*',r),(p,t,r)
        out[t].append((p.split('.')[0],p,r))
    return out
def key_count(d,n):
    return sum(n[k]==v for k,v in d.items() if v>0)
def main(data):
    files=json.loads((ROOT/'manifest.json').read_text())['files']
    for fn in ['lex.csv','text16e6.evt.gz','text16e6.zip','arch16e6.tgz','LSI_ivtff_0d.txt']:
        assert sha(data/fn)==files[fn]['sha256'],fn
    rows=list(csv.DictReader((data/'lex.csv').open(encoding='utf-8-sig')))
    raw={};rel={};note={};ids=defaultdict(list)
    for r in rows:
        k=r['EVA Token'];v=int(r['Abs Frequency Corrected']);q=float(r['Rel Frequency Corrected'])
        assert raw.get(k,v)==v and rel.get(k,q)==q
        assert (v>0)==(r['Attested in EVA']=='Yes')
        raw[k]=v;rel[k]=q;ids[k].append(r['ID']);note[k]=r['Notes']
    assert {round(raw[k]/rel[k]) for k in raw if raw[k]>0}=={243459}
    variants=hfold((data/'text16e6.evt.gz').read_bytes())
    with zipfile.ZipFile(data/'text16e6.zip') as z:
        assert len(z.namelist())==1
        variants['S7-zip']=z.read(z.namelist()[0]).decode('latin1')
    with tarfile.open(data/'arch16e6.tgz') as tf:
        ns=[m for m in tf.getmembers() if m.isfile()];units=[m for m in ns if not m.name.endswith('/UNITS')]
        assert len(ns)==766 and len(units)==765
        for tag,li in [('S8-archive-units',units),('S9-archive-units-and-index',ns)]:
            variants[tag]=b'\n'.join(tf.extractfile(m).read() for m in li).decode('latin1')
    doc=(data/'LSI_ivtff_0d.txt').read_bytes()
    # In chronological order: unchanged bytes, then recovery sensitivity after the residual n=+1.
    variants['V0-LSI-sensitive']=doc.decode('latin1')
    variants['V1-LSI-utf8-replace']=doc.decode('utf-8','replace')
    variants['V2-LSI-utf8-ignore']=doc.decode('utf-8','ignore')
    variants['V3-LSI-cp1252-replace']=doc.decode('cp1252','replace')
    # If the compiled pattern is used on bytes instead, prove the initially locked value is the same.
    assert runs(variants['V0-LSI-sensitive'])==Counter(t.decode('ascii') for t in re.findall(rb'[a-z]+',doc))
    counters={k:runs(s) for k,s in variants.items()}
    S,W,E=partition(variants['S0-all-sensitive'],False)
    V,T,M=partition(variants['V2-LSI-utf8-ignore'],True)
    for parent,U,Q in [('Stolfi',S,W),('LSI',V,T)]:
        counters[parent+'-payload-only-no-other-edit']=U['payload']
        counters[parent+'-H-only-no-other-edit']=Q['H']
    C=counters['S0-all-sensitive']
    Y=counters['V0-LSI-sensitive']
    Z=counters['V2-LSI-utf8-ignore']
    assert all(raw[k]==Z[k] for k in raw) and sum(Z.values())==243459
    out=[]
    for k,c in counters.items():
        n=sum(c.values())
        out.append(dict(model=k,total_runs=n,all_unique=len(c),positive_listed_key_exact=key_count(raw,c),
            zero_listed_key_exact=sum(c[w]==0==v for w,v in raw.items()),exact_relative_float_rows=sum(c[r['EVA Token']]/n==float(r['Rel Frequency Corrected']) for r in rows),
            relative_abs_error_below_1e_15=sum(abs(c[r['EVA Token']]/n-float(r['Rel Frequency Corrected']))<1e-15 for r in rows),
            max_abs_relative_error='%.12g'%max(abs(c[w]/n-rel[w]) for w in raw),
            n_count=c['n'],otcsdo_count=c['otcsdo']))
    write('origin-versions.tsv',out)
    diffs=[dict(key=k,row_ids=','.join(ids[k]),stolfi=C[k],listed=v,LSI_bytes=Y[k],LSI_UTF8_skip=Z[k]) for k,v in raw.items() if C[k]!=v or Y[k]!=v or Z[k]!=v]
    assert len(diffs)==44;write('origin-differences.tsv',diffs)
    changes=[]
    for i,line in enumerate(doc.splitlines(),1):
        a=runs(line.decode('latin1'));b=runs(line.decode('utf8','ignore'))
        if a!=b:
            changes.append(dict(line_id=i,is_hash_comment=int(line.startswith(b'#')),removed=' '.join((a-b).elements()),added=' '.join((b-a).elements()),dN=sum(b.values())-sum(a.values())))
    assert len(changes)==3 and all(c['is_hash_comment'] for c in changes)
    write('origin-encoding.tsv',changes)
    ash=[]
    for ed,A,B,D,Q in [('Stolfi',C,S,W,E),('LSI',Z,V,T,M)]:
        extras={k for k,v in raw.items() if A[k]>0 and not B['payload'][k]}
        for k in sorted(set(anchors)|{'f','n','p','r','otcsdo'}|extras):
            ash.append(dict(archive=ed,token=k,listed_frequency=raw.get(k,''),row_ids=','.join(ids[k]),review_note=note.get(k,'')=='Token to review',
                archive_runs=A[k],**{t:c[k] for t,c in B.items()},H_only=D['H'][k],first_file_lines=','.join(map(str,Q[k]))))
    write('origin-sections.tsv',ash)
    for ed,A,B,D in [('Stolfi',C,S,W),('LSI',Z,V,T)]:
        reg={k:v for k,v in raw.items() if A[k]==v and v>0 and not B['payload'][k]}
        print(ed,'linked_keys_no_payload',len(reg),'listed_runs',sum(reg.values()),'all_splits',{k:sum(q.values()) for k,q in B.items()})
    # LSI file diagnostic: distinguish an EVA word from an ASCII fragment of it; keep only a real tag at a time.
    claimed={w for f,i,w in occurrences(books(data))}
    wt=[]
    for tag,ls in sorted(ivt0d(variants['V2-LSI-utf8-ignore']).items()):
        hl,sl,jl=matches(ls,claimed|{article})
        pool=Counter(a for p,l,z in ls for a in tolerant(z))
        examples=[(l,z) for p,l,z in ls if faceof(p) in BOOKS]
        wt.append(dict(tag=tag,loci=len(ls),target_loci=len(examples),
            raw_AZ_run_qokedy=T[tag]['qokedy'],diplomatic_qokedy=pool['qokedy'],
            target_qokedy=sum(tolerant(z).count('qokedy') for _,z in examples),
            block_anywhere=sum(bool(hl[x])for x in claimed),block_anywhere_panel=sum(bool(sl[x]) for x in claimed),
            block_anywhere_joined=sum(bool(jl[x]) for x in claimed),article_joined=len(jl[article])))
    write('origin-lsi-witnesses.tsv',wt)
    # Do not claim all runs contributed to numerators: many runs, especially metadata, have no printed lexicon key.
    print('listed positive unique',sum(v>0 for v in raw.values()),'zero unique',sum(v==0 for v in raw.values()),'unlisted',len(Z.keys()-raw.keys()),sum(Z[k] for k in Z.keys()-raw.keys()))
if __name__=='__main__':main(Path(sys.argv[1]))

