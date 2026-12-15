"""Independently enumerate the older deposited DB. Never import archive code."""
from collections import Counter, defaultdict
from itertools import combinations, permutations
import argparse
import hashlib
import io
import json
import math
from pathlib import Path
import re
import sqlite3
import sys
from zipfile import ZipFile

p=argparse.ArgumentParser()
p.add_argument('frozen',type=Path,help='Frozen round31-basra-plants directory')
p.add_argument('archive_dir',type=Path,help='Directory of the five pinned public archive files')
args=p.parse_args()
R=args.frozen.resolve()
D=args.archive_dir.resolve()
h=lambda x: hashlib.sha256(x).hexdigest()
assert h((R/'SHA256SUMS').read_bytes())=='19280cfb59e98c145ecba2b6f3e1008cd16bb84a7d2f8c18ec20990568ba4952'
for line in (R/'SHA256SUMS').read_text().splitlines():
    sig,name=line.split('  ',1)
    assert h((R/name).read_bytes())==sig,name
input_hashes={}
for line in (R/'sources.tsv').read_text().splitlines():
    kind,name,sig,url=line.split('\t')
    if kind in ('core','check'):
        f=(D/name) if kind=='core' else (R.parent/name)
        input_hashes[name]=h(f.read_bytes())
        assert input_hashes[name]==sig,name
at=D/'m30kb4.zip'
manifest=(D/'m30manifest7.md').read_text()
p7=(D/'m30paper7.md').read_text().splitlines()
assert 'V28 DB' in p7[439] and 'ch-uga' in p7[447] and '×2' in p7[447]
assert all(q in p7[1102] for q in ('choky/chokchy','57 tokens','all sections','f49v','f29r'))
assert all(q in p7[1101] for q in ('chololy','f3r','RECIPE'))
assert all(q in p7[1117] for q in ('chykchy','7 tokens'))
v28=re.search(r'DB SHA256:\*\*\s*([a-f0-9]{64})',manifest).group(1)
db_version={}
def from_bytes(buf):
    d=sqlite3.connect(':memory:')
    d.deserialize(buf)
    d.execute('PRAGMA trusted_schema=OFF')
    d.execute('PRAGMA query_only=ON')
    d.row_factory=sqlite3.Row
    assert d.execute("SELECT type FROM sqlite_schema WHERE name='tokens'").fetchone()[0]=='table'
    return d
q0='SELECT token_id,folio,section,paragraph,line_no,position,eva,decoded_v17,decoded_v19,decoded_v20,meaning,meaning_fixed,evidence_tier,is_label FROM tokens ORDER BY token_id'
with ZipFile(at) as z4, ZipFile(D/'m30kb2.zip') as z2, ZipFile(D/'m30supp6.zip') as zs:
    raw=z4.read('translation/voynich_v20_corpus.db')
    db_version={'member':'translation/voynich_v20_corpus.db','member_sha256':h(raw),
                'v7_declared_sha256':v28,'same_bytes':h(raw)==v28,
                'v7_explained_db_revision':'V28 on V20-format corpus (paper_v7 L30; f88v visual section L440, L448)',
                'v7_commit':re.search(r'DB commit:\*\*\s*([a-f0-9]+)',manifest).group(1)}
    nested_names={}
    for z,n in ((z2,'V2 ZIP'),(z4,'V4 ZIP'),(zs,'suppV6 ZIP')):
        outer=z.namelist()
        sources=outer[:]
        for nm in outer:
            if nm.lower().endswith('.zip'):
                with ZipFile(io.BytesIO(z.read(nm))) as zz:
                    sources.extend(nm+'!'+m for m in zz.namelist())
        nested_names[n]={'members_including_one_nested_level':len(sources),
                         'hits':[x for x in sources if x.lower().split('/')[-1]=='canonical_plant_identifications.md']}
    db_version['query_doc_search']=nested_names
    db=from_bytes(raw)
    allrows=[dict(r) for r in db.execute(q0)]
    v2raw=z2.read('translation/voynich_v17_corpus.db')
    v2db=from_bytes(v2raw)
    v2cols={r['name'] for r in v2db.execute('PRAGMA table_info(tokens)')}
    v2brief={'sha256':h(v2raw),'n':v2db.execute('SELECT count(*) FROM tokens').fetchone()[0],'cols':sorted(v2cols)}
    if 'decoded_v17' in v2cols:
        v2brief['exact_target']={k:v2db.execute('SELECT count(*) FROM tokens WHERE decoded_v17=?',(k,)).fetchone()[0] for k in ('ch-uga','ch-aga','ch-ulula')}
    # Separately use the local clean-room dependency; the original author archive
    # is passed as dictionary bytes, never as executable Python or dynamic SQL.
    sys.path.insert(0,str(R.parent/'round33-sinhala'))
    from key import key
    vocab=key(z2)
    no_vocab=key()
    all_ev={r['eva'] for r in allrows}
    a={w:vocab(w) for w in all_ev}
    b={w:no_vocab(w) for w in all_ev}
    interests={'ch-uga','ch-aga','ch-ulula'}
    series={}
    for label,d in [('v2_vocab',a),('standalone',b)]:
        series[label]={'all_rows_compared':len(allrows),
            'all_row_exact_difference_count':sum(d[r['eva']]!=r['decoded_v17'] for r in allrows),
            'target_labels_difference_ids':[r['token_id'] for r in allrows if d[r['eva']]!=r['decoded_v17'] and ({d[r['eva']],r['decoded_v17']} & interests)],
            'target_membership_set_difference_ids':[r['token_id'] for r in allrows if (d[r['eva']] in interests)!=(r['decoded_v17'] in interests)]}
    source_path='supplementary/PHARMA_EXHAUSTIVE_ANALYSIS.md'
    ph_source=zs.read(source_path).decode().splitlines()
    # Round31 uses the same first row of the first group; use the declared
    # source table lines without substituting a better aligned alternate.
    ph_claims=[]
    for i in range(294,307):
        m=re.match(r'^\|\s*(L[123])\s*\|\s*(\d+)\s*\|\s*([^|]*?)\s*\|',ph_source[i])
        assert m and m.group(3)
        ph_claims.append((i+1,m.group(1),int(m.group(2)),m.group(3)))

assert len({r['token_id'] for r in allrows})==len(allrows)==36633
Fname='fig-tree (Ficus racemosa)'
U=[r for r in allrows if r['decoded_v17']=='ch-uga']
assert len(U)==81
fixed_flags=0
for i,r in enumerate(U):
    if r['meaning_fixed']==Fname:
        fixed_flags|=1<<i
def by(rows,value): return dict(sorted(Counter(x[value] for x in rows).items()))
fixed=[x for x in U if x['meaning_fixed']==Fname]
rawgloss=[x for x in U if x['meaning']==Fname]
literal=[x for x in U if x['eva'] in ('choky','chokchy')]
literal_fixed=[x for x in literal if x['meaning_fixed']==Fname]
assert sum(fixed_flags>>i&1 for i in range(len(U)))==len(fixed)
Usection=sorted(set(r['section'] for r in U))
assert Usection==['ASTRO','BALNEO','COSMO','HERBAL','PHARMA','RECIPE']
sites=['f29r','f49v','f88v']
groups={k:sum(1<<i for i,r in enumerate(U) if r['section']==k) for k in Usection}
fols={k:sum(1<<i for i,r in enumerate(U) if r['folio']==k) for k in sites}
bound=(1<<len(U))-1
w=sorted(set(r['eva'] for r in U))
weights={k:sum(1<<i for i,r in enumerate(U) if r['eva']==k) for k in w}
matrix={k:{j:(weights[k]&v).bit_count() for j,v in (groups|fols).items()}|{'whole':weights[k].bit_count()} for k in w}
selector_masks=[(0,())]
for word in w:
    selector_masks.extend([(bits|weights[word], picked+(word,))for bits,picked in selector_masks.copy()])
assert len(selector_masks)==len({v for v,_ in selector_masks})==2**11
def valid(bits, sections, check88):
    return (bits&fols['f49v']).bit_count()==4 and bool(bits&fols['f29r']) and (
        (not check88) or (bits&fols['f88v']).bit_count()==2) and all(bits&groups[k] for k in sections)
section_bit={g:1<<i for i,g in enumerate(Usection)}
f29_bit=1<<len(Usection)
def free_dp(check88, sections, cardinality):
    """Direct weighted row-class DP. No inclusion–exclusion from frozen code."""
    needed=f29_bit + sum(section_bit[g] for g in sections)
    classes=Counter()
    for r in U:
        f=r['folio']
        cls=(int(f=='f49v'),int(check88 and f=='f88v'), (int(f=='f29r')*f29_bit+section_bit[r['section']])&needed)
        classes[cls]+=1
    tab={(0,0,0,0):1}
    for (a,b,m),num in classes.items():
        nxt=defaultdict(int)
        combs=[math.comb(num,j) for j in range(num+1)]
        for (tot,x,y,flags),count in tab.items():
            lim=min(cardinality-tot,num,(4-x) if a else num,(2-y) if b else num)
            for k in range(lim+1):
                key=(tot+k,x+a*k,y+b*k,flags | (m if k else 0))
                nxt[key]+=count*combs[k]
        tab=nxt
    return tab[cardinality,4,2*check88,needed]

def site_summary(rs):
    return {'n':len(rs),'folios':len({r['folio'] for r in rs}),'by_section':by(rs,'section'),
            'specified_folios':{f:sum(r['folio']==f for r in rs) for f in sites},'by_eva':by(rs,'eva')}
def ids(mask):
    return [U[i]['token_id'] for i in range(len(U)) if (mask>>i)&1]
def check(check88):
    assigned=[(x,s) for x,s in selector_masks if valid(x,Usection,check88)]
    n_min=min(x.bit_count() for x,_ in assigned)
    hist={str(k):v for k,v in sorted(Counter(x.bit_count() for x,_ in assigned).items())}
    ex=set()
    direction=Counter()
    for x,_ in selector_masks:
        if x.bit_count() not in (56,58):continue
        for i,r in enumerate(U):
            y=x^(1<<i)
            if y.bit_count()==57 and valid(y,Usection,check88):
                ex.add(y)
                direction[(r['token_id'],'addition' if y>>i&1 else 'removal')]+=1
    swaps={}
    # Preserve 57; check fewest fixed-gloss row replacements.
    for k in (0,1,2):
        n=0
        ins=tuple(i for i in range(len(U)) if fixed_flags>>i&1)
        outs=tuple(i for i in range(len(U)) if not fixed_flags>>i&1)
        lost=[sum(1<<i for i in ss)for ss in combinations(ins,k)]
        gain=[sum(1<<i for i in ss)for ss in combinations(outs,k)]
        n=sum(valid(fixed_flags^a^b,Usection,check88) for a in lost for b in gain)
        swaps[str(k)]=n
        if n:break
    return {
        'fixed_selectors_qualify_without_n':len(assigned),'min_n':n_min,
        'min_examples':[s for x,s in assigned if x.bit_count()==n_min],
        'size_histogram':hist,
        'fixed_selectors_qualify_with_n57':int(hist.get('57',0)),
        'no_BALNEO_with_n57':sum(x.bit_count()==57 and valid(x,[g for g in Usection if g!='BALNEO'],check88) for x,_ in selector_masks),
        'no_topics_with_n57':sum(x.bit_count()==57 and valid(x,[],check88) for x,_ in selector_masks),
        'one_token_flip_distinct_n57':len(ex),
        'flip_sites_details':[dict(token_id=r['token_id'],direction=d,n=v,folio=r['folio'],eva=r['eva'],section=r['section']) for (i,d),v in sorted(direction.items()) for r in U if r['token_id']==i],
        'occurrence_based_n57_dp':free_dp(check88,Usection,57),
        'gloss_preserving_size_valid_swaps_by_k':swaps,
        'n57_exists_but_never_validated_semantically':bool(ex),
    }
boards={'main':check(False),'plus_f88v_sensitivity':check(True)}
# Independent §8.6 Terminalia and comparator readback.
by_targets={v:[x for x in allrows if x['decoded_v17']==v]for v in ['ch-uga','ch-aga','ch-ulula']}
T=by_targets['ch-ulula']
z_l=[(r['token_id'],r['folio'],r['eva'],r['section'],r['evidence_tier'])for r in T]
recipeT=Counter(r['decoded_v17'] for r in allrows if r['section']=='RECIPE' and 'terminalia bellirica' in str(r['meaning_fixed']).lower())
captions=[r for r in allrows if r['folio']=='f89v2' and r['is_label']==1]
ph=[]
for ln,g,n,v in ph_claims:
    same=[r for r in captions if r['line_no']==n and r['decoded_v17']==v]
    assert len(same)==1
    d=same[0]
    ph.append({'source_line':ln,'table_group':g,'database_group':d['paragraph'],'number0':n,'db_id':d['token_id'],'group_match':g==d['paragraph']})
G=['L1','L2','L3']
pm={','.join(X):sum(r['database_group']==X[G.index(r['table_group'])] for r in ph)for X in permutations(G)}
real_label_group=Counter((r['folio'],r['paragraph'],r['line_no']) for r in allrows)
binders={ 'exact_address_valid':sum(r['group_match']for r in ph), 'relaxed_unique_including_distinct_ids':len({r['db_id'] for r in ph}),
         'global_permutations':pm, 'claimed_colliding_addresses':[(k,n,v)for (k,n),v in Counter((g,n)for _,g,n,_ in ph_claims).items() if v>1],
         'crosswalk':ph,'label_definition_mismatch_n':sum((r['is_label']==1)!=(real_label_group[r['folio'],r['paragraph'],r['line_no']]==1)for r in allrows)}
# Evaluate frozen results only after, using independent upstream calculation.
previous=json.loads((R/'selector.json').read_text())
for k,old in (('main','main'),('plus_f88v_sensitivity','main_plus_f88v')):
    v=boards[k];o=previous[old]
    assert v['min_n']==o['strict']['minimum_with_topic_and_folio_only']
    assert v['size_histogram']==o['strict']['qualified_by_size']
    assert v['occurrence_based_n57_dp']==o['strict']['free_row_subsets']
    assert v['one_token_flip_distinct_n57']==o['strict']['one_exception_distinct_selections']
    assert v['no_BALNEO_with_n57']==o['no_B']['eligible_at_n']
addr_prev=json.loads((R/'address.json').read_text())
assert binders['exact_address_valid']==addr_prev['exact'] and binders['relaxed_unique_including_distinct_ids']==addr_prev['sameNumberUnique'] and pm==addr_prev['claimedGroupsReplacedBy']

print(json.dumps(dict(pins=input_hashes,db_version=db_version,v2_diagnostic=v2brief,v17_crosscheck=series,
    n_old_rows=len(allrows),diagram_groups=binders, n_selectors=len(selector_masks),
    exact_ready=site_summary(U),raw_gloss_within_U=site_summary(rawgloss),
    species_gloss_anywhere=int(sum(x['meaning_fixed']==Fname for x in allrows)),
    n_fixed=site_summary(fixed),n_exact_written=site_summary(literal),n_exact_written_fixed=site_summary(literal_fixed),
    tier_per_label={k:by(v,'evidence_tier')for k,v in by_targets.items()},
    t_species_related_recipe_fixed=dict(sorted(recipeT.items())),minimum_test=boards,matrix=matrix,
    exact_ch_ulula_loci=z_l, exact_ch_aga_eva=by(by_targets['ch-aga'],'eva'),old_fixed_empty=sum(not (x['meaning_fixed'] or '').strip() for x in allrows)
), sort_keys=True,indent=2))
