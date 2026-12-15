"""R31 frozen post-hoc source-dependence controls. No external script execution."""
from replica import *
from key import key
def bypara(b):
    db=sqlite3.connect(':memory:');db.deserialize(b['db'])
    db.execute('PRAGMA trusted_schema=OFF');db.execute('PRAGMA query_only=ON')
    D=defaultdict(list);R=defaultdict(list)
    q="""select folio,line_no,section,paragraph,position,eva,
        coalesce(decoded_v20,decoded_v17,decoded_v15,''),coalesce(meaning_fixed,''),
        coalesce(meaning,''),coalesce(decoded_v17,''),token_id
        from tokens order by folio,line_no,position,token_id desc"""
    for row in db.execute(q):
        D[row[:4]].append(row[4:-1])
        R[row[:3]].append(row[4:-1])
    return D,R
def injective(tags,kmax=5):
    # Dynamic programming over distinct original token indices. A token may
    # supply at most one label, and no label is repeated in an unordered set.
    S=[set() for k in range(kmax+1)];S[0].add(frozenset())
    for unit in tags:
        if not unit:continue
        for k in range(kmax,0,-1):
            S[k].update(Y|{label} for Y in S[k-1] for label in unit if label not in Y)
    return S
def injective_index(D):
    Z=[defaultdict(int) for k in range(6)]
    for j,r in enumerate(D.values()):
        if len(r[0])<3:continue
        A=injective(r[2])
        for k in range(3,6):
            for m in A[k]:Z[k][tuple(sorted(m))]|=1<<j
    return Z
def check_inj():
    for units in [[(1,2,3),(4,),(5,)],[(1,),(2,),(3,),(4,),(5,),(6,)],[(1,2),(2,3),(),(3,4),(1,4),(2,5)]]:
        A=injective(units)
        for n in [3,4,5]:
            want={frozenset(z) for ss in itertools.combinations(units,n) for z in itertools.product(*ss) if len(set(z))==n}
            assert want==A[n]
def columns(look,D,cols):
    return {loc:bundle(look,[' '.join(r[c] for c in cols) for r in rows],0) for loc,rows in D.items()}
def labels_of(look,labels,row):
    return {k:[labels[i] for i in look(row[j],0)] for k,j in [('decoded',2),('fixed',3),('prior',4),('v17',5)]}
def redacted(L):
    p=re.compile(r'\b(?:BM\b|f\d+[rv]\d*)',re.I)
    return {loc:[r[:3]+tuple(p.split(x,maxsplit=1)[0] for x in r[3:5])+r[5:] for r in rows] for loc,rows in L.items()}
def active(D,W,mode,k,strict=False):
    return set(ids(mask(idx(D,k,mode,strict),idx(W,k,mode,strict)),D))
def profile2(L,V,W,paragraphs,reverse,labels,look):
    C=Counter(p[:3] for p in paragraphs)
    H={'archived_units':len(L),'grouped_by_paragraph':len(paragraphs),'with_collision':sum(x>1 for x in C.values()),'tokens_in_colliding_units':sum(len(rows) for k,rows in L.items() if C[k]>1)}
    Y=redacted(L);Y1=redacted(paragraphs)
    H['tokens_citation_truncation']=sum(r!=s for p in L for r,s in zip(L[p],Y[p]))
    H['f70v2_unit_lengths']={i[3]:len(v) for i,v in paragraphs.items() if i[:2]==('f70v2',1)}
    A=injective_index(W);H['tests']={};H['v17_joint_locations']=[]
    for name,c in [('archive',(2,3,4)),('decode',(2,)),('v17',(5,)),('gloss',(3,4)),('citation_truncated',(2,3,4))]:
        orig=V[name] if name in V else columns(look,Y,c)
        parts=columns(look,paragraphs if name in V else Y1,c)
        invert=columns(look,reverse,c) if name in V else None
        I=injective_index(orig);J=injective_index(parts)
        table=H['tests'][name]={}
        for m,k in [('U',3),('U',4),('U',5),('O',3),('O',4)]:
            a=active(orig,W,m,k);b=active(parts,W,m,k)
            c0=active(orig,W,m,k,True);c1=active(parts,W,m,k,True)
            together={p[:3] for p in b}
            row=table[m+str(k)]={'original':len(a),'split':len(b),'surviving_original_units':len(a&together),'new_original_units':len(together-a),
                   'collisions_among_original':sum(C[x]>1 for x in a),'strict_original':len(c0),'strict_split':len(c1)}
            if name=='v17' and m=='U' and k==4:H['v17_joint_locations']=sorted(a)
            if m=='U':
                row['injective_original']=mask(I[k],A[k]).bit_count()
                row['injective_split']=mask(J[k],A[k]).bit_count()
            elif invert is not None:
                anti=active(invert,W,m,k)
                row['reversed_tie_break_total']=len(anti)
                row['reversed_tie_break_symmetric_difference']=len(a^anti)
    return H
def analyze_line(parts,W,L,look,labels,loc,source,targets=None):
    line=[loc[0],loc[1]]
    match=sorted(set(W[source][0])&set(bundle(look,[' '.join(t[2:5]) for t in L[loc]],0)[0]))
    source_units=W[source][2]
    return {'loc':line,'source_line1':source,'shared_unordered':[labels[i] for i in match],
        'bm_source_positions':[[j+1,[labels[i] for i in u]] for j,u in enumerate(source_units) if u],
        'vms_source_positions':[{'paragraph':p[3],'position1':1+r[0],'eva':r[1],'v17':r[5],'decoded':r[2],
              'fields':labels_of(look,labels,r)} for p,rows in sorted(parts.items()) if p[:3]==loc for r in rows
              if set(look(' '.join(r[2:5]),0))&set(match if targets is None else targets)]}
def senna(W,V,T,labels,lookup,b):
    sen=labels.index('SENNA')
    out={'BM_windows_2plus':sum(sen in w[0] for w in W.values() if len(w[0])>=2),'OCR_words_matching':sum(sen in lookup(t,1) for t in b['txt'].decode().split())}
    rec=b['txt'].decode().splitlines(keepends=True)
    i=next(i for i,t in enumerate(T,1) if t.startswith('=== VOLUME 2'))
    for m in ('U','O'):
        for k in range(5,1,-1):
            I=idx(V,k,m);J=idx(W,k,m)
            Y=[(w,l,x) for x in set(I)&set(J) if sen in x for w in ids(J[x],W) if w>=i for l in ids(I[x],V)]
            if Y:
                w,l,x=min(Y)
                out[m]=dict(k=k,first_window=w,first_vo_line=l,labels=[labels[j] for j in x],
                 distinct_windows=sorted(set(y[0] for y in Y)),n_native_lines=len({y[1] for y in Y}),
                 pdf_page1=1+''.join(rec[:w-1]).split('=== VOLUME 2')[-1].count('\f'))
                break
    return out
def native(look,labels,b):
    f=key(zipfile.ZipFile(src/'m30kb2.zip'))
    want={labels.index(x) for x in ['MORINGA','HONEY','GHEE','ANTIDOTE']}
    out={}
    for line in Path('sources.txt').read_text().splitlines():
        group,n,h,url=line.split()
        if group!='ivtff':continue
        path=Path(os.environ.get('VOY_IVTFF','..'))/n
        assert H(path.read_bytes())==h
        X=out[path.stem]={}
        for split in [False,True]:
            found={};rings={};whole=set()
            for r in path.read_text(encoding='latin1').splitlines():
                t=re.fullmatch(r'<f70v2\.(\d+),.([^>]+)>\s*(.*)',r)
                if not t:continue
                k,g,s=t.groups()
                v=re.sub(r'<[^>]*>','',s.replace('<->','.')).replace('{','').replace('}','')
                if split:v=v.replace(',','.')
                words=[w if re.fullmatch('[a-z]+',w) else '?' for w in v.strip().split('.') if w]
                tags=[w for w in words if w!='?' and want&set(look(f(w),0))]
                hits=sorted({i for w in tags for i in look(f(w),0) if i in want})
                if hits:found[k]={'raw':tags,'names':[labels[i] for i in hits]}
                if g.startswith('Cc'):rings[k]={'n':len(words),'invalid_literal':words.count('?'),'hits':len(hits)}
                whole.update(hits)
            X['split' if split else 'strict']={'units':found,'rings':rings,'union_target_n':len(whole),'full_single':any(len(x['names'])==4 for x in found.values())}
    return out
def run():
    check_inj();b=blobs();labels,look=compile_rules(b);L,T,V,W=prepare(b,look);P,R=bypara(b)
    H=profile2(L,V,W,P,R,labels,look)
    for k,v in H['tests'].items():print(k,[(t,o['original'],o['split'],o.get('injective_original'),o.get('injective_split')) for t,o in v.items()],flush=True)
    H['SENNA']=senna(W,V['archive'],T,labels,look,b)
    print(H['SENNA'])
    H['named_examples']=[analyze_line(P,W,L,look,labels,loc,w) for loc,w in [(('f55r',11,'HERBAL'),3092),(('f103r',10,'RECIPE'),29634),(('f111r',16,'RECIPE'),3092),(('f44v',13,'HERBAL'),37477)]]
    H['v17_example']=analyze_line(P,W,L,look,labels,('f70v2',1,'COSMO'),46909,{labels.index(x) for x in ['MORINGA','HONEY','GHEE','ANTIDOTE']})
    H['f70v2_IVTFF']=native(look,labels,b)
    print({k:(v['strict']['union_target_n'],v['strict']['full_single']) for k,v in H['f70v2_IVTFF'].items()})
    dump('extent',H)
if __name__=='__main__':run()
