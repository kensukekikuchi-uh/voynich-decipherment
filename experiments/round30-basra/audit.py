"""Archive/IVTFF cross-check. No author scripts run. Python 3.11+, standard library."""
import itertools,re,zipfile,os,json,sqlite3,hashlib,collections
from pathlib import Path
from functools import lru_cache
from key import key
from order import src,read
def H(b):return hashlib.sha256(b).hexdigest()
def save(obj,name):
    Path(name+'.json').write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n')
def inputs(kind):
    p=Path('sources.txt')
    for r in p.read_text().splitlines():
        what,name,h,url=r.split()
        if what not in kind:continue
        p0=(src/name if what!='ivtff' else Path(os.environ.get('VOY_IVTFF','..'))/name)
        assert H(p0.read_bytes())==h, name
def dbdata(z,n):
    path=f'translation/voynich_v{n}_corpus.db'
    b=z.read(path);conn=sqlite3.connect(':memory:')
    conn.deserialize(b);conn.execute('PRAGMA trusted_schema=OFF');conn.execute('PRAGMA query_only=ON')
    conn.row_factory=sqlite3.Row
    sel='token_id, folio, line_no, position, eva, decoded_v17, meaning_fixed'+(', decoded_v20' if n==20 else '')
    return H(b),[dict(r) for r in conn.execute('select '+sel+' from tokens order by token_id')]
def summary(rows):
    return {'n':len(rows),'types':{f:len({t[f] for t in rows if t[f]}) for f in ('eva','decoded_v17')},
            'empty':{f:sum(not str(t[f] or '').strip() for t in rows) for f in ('decoded_v17','meaning_fixed')},
            'pesaca':sum(t['decoded_v17']=='pesaca' for t in rows)}
def cover(got,want):
    n=len(want)
    direct=[i+1 for i,v in enumerate(want) if len(got)<=i or got[i]!=v]
    positions=[i+1 for i in range(len(got)-n+1) if got[i:i+n]==want]
    # minimum-sized diagnostic: count exact ordered paths incl gapped alignments.
    # Never used for literal pass. Record indices only when unique.
    @lru_cache(None)
    def paths(i,j):
        if j==n:return 1,[]
        c=0;P=[]
        for k in range(i,len(got)-n+j+1):
            if got[k]==want[j]:
                t,q=paths(k+1,j+1)
                if t:c+=t;P=[k+1]+q
        return c,P
    cnt,p=paths(0,0)
    return dict(source_n=len(got),printed_n=n,accepted_initial_exact_n=direct[0]-1 if direct else n,
        full_line=got==want,contiguous_start_indices1=positions,alignment_count_gaps_allowed=cnt,unique_indices1=p if cnt==1 else None)
def samples():
    L=(src/'m30paper7.md').read_text().splitlines()
    f=None; rows={}
    for s in L[1132:1183]:
        m=re.match(r'\*\*(f\d+[vr]) L(\d+) ',s)
        if m:
            f=f"{m[1]}.{m[2]}"; rows[f]=[]
        if f and s.startswith('| '):
            cols=[x.strip() for x in s.split('|')[1:-1]]
            if cols[0]!='Token':
                assert cols[0]==cols[1];rows[f].append(cols[1])
    assert {k:len(v) for k,v in rows.items()}=={'f113r.1':5,'f112v.45':10,'f75r.44':9}
    return rows
def check_anchors(L,decode):
    return {tag:cover([decode(t) for t in L[tag]],vals) for tag,vals in samples().items()}
def tak(z):
    # Reproduce parsing on the old Takahashi source (for loci in question).
    L={}; skipped=[]
    for s in z.read('data/voynich_eva_transcription.txt').decode('latin1').split('\n'):
        m=re.match(r'<(f\d+[rv]\d*)\.P\w*\.(\d+[A-Za-z]*);H>\s+(.*)',s)
        if not m:continue
        f,n,raw=m.groups()
        if not n.isdigit():skipped.append(f+'.'+n);continue
        raw=re.sub(r'[-=]',' ',re.sub(r'\{[^}]*\}|[*!?]','',raw))
        L.setdefault(f+'.'+n,[w.strip() for w in raw.split('.') if re.fullmatch('[a-z]+',w.strip())])
    return L,skipped
def IVTFF(m,split):
    L={};N=collections.defaultdict(list)
    for s in m.read_text(encoding='latin1').splitlines():
        r=re.fullmatch(r'<(f\d+[vr]\d*)\.(\d+),.P[^>]*>\s*(.*)',s)
        if not r:continue
        f,n,t=r.groups()
        t=re.sub('<[^>]*>','',re.sub('<![^>]*>','',t).replace('<->','.')).replace('{','').replace('}','')
        if split:t=t.replace(',','.')
        A=[w if re.fullmatch('[a-z]+',w) else '?' for w in t.strip().split('.') if w]
        if A:L[f+'.'+n]=A; N[f].append(f+'.'+n)
    return L,N
def display(L,O,dec):
    misses=[];blank=[]
    for p,(word,_) in O.items():
        t=L.get(p+'.1') or ['?']
        if t[0]=='?':blank.append(p)
        if dec(t[0])!=word:misses.append(p)
    return {'opener_pass':len(O)-len(misses),'opener_differences':misses,'unknown_openers':blank}
def run():
    inputs({'core','ivtff'})
    z={k:zipfile.ZipFile(src/f'm30kb{k}.zip') for k in (2,3,4)}
    X={}
    X['v2_script_sha256']={p:H(z[2].read(p)) for p in ['scripts/'+k+'_decoder.py' for k in ['h12','v14','v15','v16','v17']]}
    assert all(H(z[3].read(k))==v for k,v in X['v2_script_sha256'].items())
    X['archive_v4_named_decoder_files']=[p for p in z[4].namelist() if p.endswith('_decoder.py')]
    X['target_db_sha256']=re.search(r'\b[0-9a-f]{64}\b',(src/'m30manifest7.md').read_text())[0]
    h2,rows2=dbdata(z[2],17);h4,rows=dbdata(z[4],20)
    X['V2']={'DB_SHA256':h2,**summary(rows2)};X['V7_archive_v4']={'DB_SHA256':h4,**summary(rows)}
    X['exact_source_rows_and_field_across_releases']=sum(all(a[k]==b[k] for k in ('token_id','folio','line_no','position','eva','decoded_v17')) for a,b in zip(rows2,rows))
    X['V20differs']=sum(t['decoded_v20']!=t['decoded_v17'] for t in rows)
    X['ambiguity']={}
    for field in ('decoded_v17','decoded_v20'):
        M=collections.defaultdict(set);V=collections.defaultdict(set);G=collections.defaultdict(set)
        for t in rows:
            k=t[field]
            if not k:continue
            M[k].add(t['eva']);V[t['eva']].add(k)
            if t['meaning_fixed']:G[k].add(t['meaning_fixed'])
        X['ambiguity'][field]=dict(nonempty_forms=len(M),forms_with_multiple_eva=sum(len(v)>1 for v in M.values()),tokens_with_multiple_eva=sum(len(M[t[field]])>1 for t in rows if t[field]),eva_with_multiple_outputs=sum(len(v)>1 for v in V.values()),forms_with_distinct_nonblank_glosses=sum(len(v)>1 for v in G.values()),
            relevant={w:{'tokens':sum(t[field]==w for t in rows),'eva_types':len(M[w]),'distinct_nonblank_glosses':len(G[w])} for w in ['pesaca','ch-aga','naga','laga','sena','geda','tea','pedala']})
    f0=key();f1=key(z[2])
    X['reproduction_checks']={}
    for name,F in [('default_no_lexicon',f0),('v2_translation_cli',f1)]:
        probe=['daiin','daiiin','qokeedy','qolchedy','chol','shol']
        expected=['gena','gena','q-keda','q-leda','ch-ula','mula']
        mismatches=[t for t in rows if F(t['eva'])!=t['decoded_v17']]
        X['reproduction_checks'][name]=dict(lexicon_sizes=F.vocab,six_example_matches=[F(w)==v for w,v in zip(probe,expected)],
            n=len(rows),literal_matches_including_empty=len(rows)-len(mismatches),nonempty_matches=sum(bool(t['decoded_v17']) and F(t['eva'])==t['decoded_v17'] for t in rows),
            n_differing_inputs=len({t['eva'] for t in mismatches}),most_frequent_mismatch=collections.Counter(t['eva'] for t in mismatches).most_common(5),
            mismatch_table=[(t['token_id'],t['eva'],t['decoded_v17'],F(t['eva'])) for t in mismatches] if len(mismatches)<20 else None)
    def dec(w):return f1(w) if w!='?' else '?'
    O=read();P=samples()
    X['archive_matches']={}
    for field in ['eva','decoded_v17','decoded_v20']:
        L=collections.defaultdict(list)
        for t in rows:
            loc=t['folio']+'.'+str(t['line_no'])
            L[loc].append(t[field])
        if field=='eva':E=L
        transform=dec if field=='eva' else lambda s:s
        X['archive_matches'][field]={'samples':check_anchors(L,transform),**display(L,O,transform)}
        if field!='eva':
            X['archive_matches'][field]['f113r_naga_indices']={p:[i+1 for i,t in enumerate(L[p]) if t=='naga'] for p in ('f113r.1','f113r.2')}
    T,skipped=tak(z[2]); X['H_source']={'identical_three_lines':{p:T[p]==E[p] for p in P},'skipped_numbering_f112v':[p for p in skipped if p.startswith('f112v.')],**display(T,O,dec)}
    X['external']={}
    for n in ['ZL3b-n.txt','structure/IT2a-n.txt','structure/VT0e-n.txt','structure/RF1b-e.txt']:
        for split in (False,True):
            L,N=IVTFF(Path(os.environ.get('VOY_IVTFF','..'))/n,split)
            R={};heads={p:L[N[p][0]] if N[p] else ['?'] for p in O}
            for p,w in P.items():
                f,i=p.split('.');ordinal=N[f][int(i)-1] if len(N[f])>=int(i) else None
                # Physical f112v.46 = H.45 by registered extra '44a'. Never scores for direct.
                alt=p if p!='f112v.45' else 'f112v.46'
                R[p]={'direct':cover(list(map(dec,L.get(p,[]))),w),
                    'ordinal_locus':ordinal,'ordinal':cover(list(map(dec,L.get(ordinal,[]))),w),
                    'H_locus':alt,'H_locus_coverage':cover(list(map(dec,L.get(alt,[]))),w),
                    'H_locus_eva_positional_agreement':[a==b for a,b in itertools.zip_longest(L[alt],T[p])]}
            X['external'][Path(n).stem+('_split' if split else '_strict')]={**display(L,O,dec),
              'first_prose_ordinal':display({p+'.1':v for p,v in heads.items()},O,dec),'samples':R,
              'f113r_first_output':dec(L['f113r.1'][0]),'pesaca_count_prose':sum(dec(w)=='pesaca' for line in L.values() for w in line)}
    X['f113r_spelling_test']={t:dec(t) for t in ['pchesfchy','pcheskchy']}
    save(X,'audit')
    for heading,v in X['external'].items():print(heading,v['opener_pass'],v['opener_differences'],v['f113r_first_output'],v['pesaca_count_prose'])
    for k,d in X['archive_matches'].items():print(k,d['opener_pass'],{tag:(b['accepted_initial_exact_n'],b['unique_indices1']) for tag,b in d['samples'].items()})
    print(X['exact_source_rows_and_field_across_releases'],X['H_source'])
if __name__=='__main__':
    run()
