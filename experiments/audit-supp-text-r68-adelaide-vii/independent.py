"""Verbatim punctuation boundaries; independent counts and A7 coverage.
python -B independent.py TT-PagesH.txt /path/to/voynich-decipherment
Output JSON omits the transcribed corpus. The adjacent A7_POSITIONS.tsv is manually
keyed from the printed Appendix A.7; it does not come from the analyzed TT.
"""
import csv,hashlib,json,re,sys
from collections import Counter
from pathlib import Path
source=Path(sys.argv[1]); local=Path(sys.argv[2]); pkg=local/'round68-adelaide-vii'
hashrows={x['file']:x['sha256'] for x in csv.DictReader((pkg/'SOURCES.tsv').open(),delimiter='\t')}
def locked(p,k):
    content=p.read_bytes()
    assert hashlib.sha256(content).hexdigest()==hashrows[k],(p,k)
    return content
R={'TT_public_PagesH':[], 'ZL3b':[], 'IT2a':[], 'RF1b':[]}
marks=Counter(); table={}
for l in locked(source,'tt.txt').decode().splitlines():
    k,found,s=l.partition('>')
    if not (found and k.startswith('<f') and k.endswith(';H')): continue
    f,kind,locus=k[1:-2].split('.',2)
    for w in s.strip().split('.'):
        if not w:
            marks['blank_dot_slots']+=1
            continue
        assert all(ch=='*' or 'a'<=ch<='z' for ch in w), w
        if '*' in w: marks['groups_containing_unread_mark']+=1
        R['TT_public_PagesH'].append((f,kind,locus,w))
for n,p in [('ZL3b','ZL3b-n.txt'),('IT2a','calendar/IT2a-n.txt'),('RF1b','calendar/RF1b-e.txt')]:
    lout=[]
    for l in locked(local/p,p).decode().splitlines():
        k,found,s=l.partition('>')
        if not(found and k.startswith('<f') and ',' in k and '.' in k): continue
        fl,flag=k[1:].split(',',1)
        fol,ordinal=fl.split('.',1)
        if not re.fullmatch(r'f[0-9]+[a-z]*[0-9]*',fol): continue
        if not (ordinal.isdecimal() and len(flag)==3 and flag[0]!='!'):continue
        if not (flag[1].isupper() and (flag[2].islower() or flag[2].isdigit())): continue
        clean=re.sub(r'<![^>]*>|<[$%]>|<@[A-Z]=[^>]*>','',s).strip()
        for block in clean.replace('<->','|').replace('<~>','|').split('|'):
            for w in block.split('.'):
                if w and all('a'<=ch<='z' for ch in w):
                    lout.append((fol,flag[1:],ordinal,w))
    R[n]=lout
fnames=['aii','aiii']
con=csv.DictReader((Path(__file__).parent/'A7_POSITIONS.tsv').open(),delimiter='\t')
for r in con:
    q=r['printed_prefix']; ua=tuple(map(int,r['ordinal_positions_author_A7'].split()))
    vl=[i for i,(f,k,n,w) in enumerate(R['TT_public_PagesH'],1) if w.startswith(q)]
    assert list(ua)==vl,q
    table[q]={'paper':len(ua),'TT_ordinal_prefix':len(vl),'set_and_order_equal':list(ua)==vl}
report={'TT_parser_audit':dict(marks),'A7':{'verified_table':table,'printed_columns':len(table),
            'positions_in_11_columns':sum(x['paper'] for x in table.values()),
            'TT_unpublished_prefixes_that_fit_the_same_shape':{}},'candidate_units':{},'repeated_head_forms':{}}
for n,rec in R.items():
    recwords=[w for f,k,ln,w in rec]
    wcount=Counter(recwords)
    z={}
    for k in fnames:
        pp=[i for i,w in enumerate(recwords,1) if w.startswith(k)]
        exc=[(f,ln,w) for f,kind,ln,w in rec if w==k]
        z[k]=dict(exact=len(exc), exact_coords=exc, prefix=len(pp), contains=sum(k in w for w in recwords),
                  raw_hits=sum(sum(w.startswith(k,j) for j in range(len(w))) for w in recwords),
                  suffix=sum(w.endswith(k) for w in recwords),
                  complete_runs_at_head=sum(w==k or (w.startswith(k) and w[len(k)]!='i') for w in recwords),
                  prefix_first_and_last=([pp[0],pp[-1]] if pp else []))
        if n=='TT_public_PagesH':
            z[k]['character_types_beyond_prefix']=Counter(w for w in recwords if w.startswith(k)).most_common(8)
            z[k]['published_bounds_anchors']=[(i,rec[i-1][0],rec[i-1][1],rec[i-1][2],rec[i-1][3]) for i in [pp[0],pp[-1]]]
    report['candidate_units'][n]={'n':len(rec), 'aii_starts_that_are_also_aiii':sum(w.startswith('aiii') for w in recwords),'forms':z}
    f={}
    for a in (3,4):
        bins=Counter(w[:a] for w in recwords if len(w)>=a and len(set(w[1:a]))==1 and all('a'<=ch<='z' for ch in w[:a]))
        same={w:c for w,c in bins.items() if w[0]==w[-1]}
        diff={w:c for w,c in bins.items() if w[0]!=w[-1]}
        x=fnames[a-3]
        f[str(a)]=dict(n_distinct_head=len(diff),num_additional_all_same=len(same),max_repeat=max(diff.values()),
                        whole_same=same,rank_with_initial_distinct=1+sum(c>diff[x] for c in diff.values()),
                        rank_including_all_same=1+sum(c>bins[x] for c in bins.values()))
        if n=='TT_public_PagesH' and a==4:
            report['A7']['TT_unpublished_prefixes_that_fit_the_same_shape']={w:c for w,c in diff.items() if w not in table}
    report['repeated_head_forms'][n]=f
    assert report['candidate_units'][n]['n']=={'TT_public_PagesH':37042,'IT2a':37759,'ZL3b':32156,'RF1b':32197}[n],(n,len(rec))
    assert [z[k]['prefix'] for k in fnames]=={'TT_public_PagesH':[563,44],'IT2a':[570,44],'ZL3b':[390,38],'RF1b':[552,50]}[n]
    if n=='TT_public_PagesH':
        assert [z['aii']['prefix_first_and_last'],z['aiii']['prefix_first_and_last']]==[[534,36821],[5137,36523]]

parts=list(csv.DictReader((pkg/'a10.tsv').open(),delimiter='\t'))
phys=json.loads(locked(local/'round3-star-geometry/margins.json','round3-star-geometry/margins.json'))
assert len(phys)==23
report['star_check']={'independent_range':[min(map(len,phys.values())),max(map(len,phys.values()))],
    'independent_counts_for_exact_7_8':[sum(len(x)==t for x in phys.values()) for t in (7,8)],
    'author_rows_with_same_independent_total':sum(m['folio'] in phys and int(m['total'])==len(phys[m['folio']])
                                                for m in parts if m['total']!='-'),
    'hypotheses_from_other_phases_must_not_be_equated':True,
    'source_eligible_prefix_rows':{}}
for name,rowset in R.items():
    n=Counter(f for f,k,ln,w in rowset if k.startswith(('P','T')))
    out={}; fc={}
    for x in fnames:
        prefix=Counter(f for f,k,ln,w in rowset if k.startswith(('P','T')) and w.startswith(x))
        exact=Counter(f for f,k,ln,w in rowset if k.startswith(('P','T')) and w==x)
        goal=7 if x=='aii' else 8
        chosen={m['folio'] for m in parts if m['total']!='-' and n[m['folio']]>0}
        target={m['folio'] for m in parts if m['folio'] in chosen and goal in
                   (int(m['total']),int(m['white']),int(m['coloured']))}
        other=chosen-target
        a=sum(prefix[f]>0 for f in target);b=sum(prefix[f]>0 for f in other)
        out[x]={'target_n':len(target),'target_head_present':a,'other_n':len(other),'other_head_present':b,
                'target_exact_present':sum(exact[f]>0 for f in target),'other_exact_present':sum(exact[f]>0 for f in other)}
        fp={}
        for fr in sorted(f for f in chosen if f.endswith('r') and f[:-1]+'v' in chosen):
            fv=fr[:-1]+'v'
            if (fr in target)==(fv in target):continue
            g,h=(fr,fv) if fr in target else (fv,fr)
            fp[fr[:-1]]=[g,h,int(prefix[g]>0),int(prefix[h]>0),n[g],n[h]]
        fc[x]=fp
    report['star_check']['source_eligible_prefix_rows'][name]={'by_page':out,'posthoc_folio_pairs_admissible_different_target':fc}

W=list(csv.DictReader((pkg/'w170.tsv').open(),delimiter='\t'))
report['W170_left_column']={}
for s in W:
    a=s['red_left_column_numerals_in_row_order'].split()
    report['W170_left_column'][s['folio']]=dict(written=len(a),visibly_ruled=int(s['legible_ruled_row_count']),
        whole={x:a.count(x) for x in ('vii','viii')},
        contains={x:[t for t in a if x in t] for x in ('vii','viii')})
print(json.dumps(report,sort_keys=True,ensure_ascii=False,indent=2))
