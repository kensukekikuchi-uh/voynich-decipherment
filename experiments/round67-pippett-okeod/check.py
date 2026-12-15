"""Literal transcript and editorial-list cardinality checks. No decryption."""
import argparse,collections,csv,hashlib,itertools,json,re
from pathlib import Path
D=Path(__file__).resolve().parent
SHA={'ZL':'bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc',
     'IT':'7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5'}
ORDER=list(range(4,32))
def tsv(name):
    with (D/name).open(encoding='utf8', newline='') as f:
        return list(csv.DictReader(f,delimiter='\t'))
def exact(path,ed):
    b=path.read_bytes()
    assert hashlib.sha256(b).hexdigest()==SHA[ed]
    found={}
    for line in b.decode('latin1').splitlines():
        m=re.match(r'^<f69v\.(\d+),[&@+]Ri>\s*(.*)$',line)
        if not m: continue
        n=int(m[1])
        assert n not in found
        raw=re.sub(r'<![^>]*>','',m[2]).strip()
        found[n]=raw if re.fullmatch(r'[a-z]+(?:\.[a-z]+)*',raw) else None
    assert sorted(found)==ORDER
    return [found[n] for n in ORDER]
def collisions(tokens):
    g=collections.defaultdict(list)
    for i,x in enumerate(tokens,4):
        if x is not None: g[x].append(i)
    return {k:v for k,v in g.items() if len(v)>1}
def frames(x,names):
    assert len(x)==len(names)==28
    good=0
    for off,sign in itertools.product(range(28),(1,-1)):
        table={}
        ok=True
        for i,key in enumerate(x):
            out=names[(off+sign*i)%28]
            if key is None: continue  # maximally favorable treatment of unresolved slots
            if key in table and table[key]!=out:
                ok=False
                break
            table[key]=out
        if ok: good+=1
    return good
def summarize(xs,names,ctx):
    dup=collisions(xs)
    known=[t for t in xs if t is not None]
    with_ctx=[None if t is None else (t,ctx[i])
              for i,t in enumerate(xs,4)]
    return dict(total_records=28, strict_complete=len(known), upper_bound_distinct_inputs=len(set(known))+(28-len(known)),
                identical_complete_groups=dup,
                all_rotations_directions_context_free_fit=frames(xs,names),
                all_rotations_and_directions_with_coarse_context_fit=frames(with_ctx,names),
                upper_bound_distinct_inputs_with_coarse_context=len(set(with_ctx)-{None})+with_ctx.count(None),
                context_qualified_group=[(n,ctx[n]) for n in dup.get('okeod',[])])
def output(a):
    namesrc=tsv('history.tsv')
    names=[x['A_lowercase_name_sha256'] for x in namesrc]
    names2=[x['B_lowercase_name_sha256'] for x in namesrc]
    assert len(names)==len(set(names))==len(set(names2))==28
    caps=json.loads((D/'geometry.json').read_text())
    ctx={n['n']:n['band'] for n in caps['cap_order']}
    xs={ed:exact(path,ed) for ed,path in (('ZL',a.zl),('IT',a.it))}
    st={ed:summarize(v,names,ctx) for ed,v in xs.items()}
    for ed in ('ZL','IT'):
        assert st[ed]['identical_complete_groups']=={'okeod':[14,18,27]}
    assert [st[x]['strict_complete'] for x in ('ZL','IT')]==[22,28]
    case_ok=[f'UNIQUE{i:02d}' for i in range(28)]
    case_cross=case_ok.copy(); case_cross[14-4]=case_cross[27-4]='LABEL'
    case_same=case_ok.copy(); case_same[14-4]=case_same[18-4]='LABEL'
    controls={'all_unique':frames(case_ok,names),'repeat_across_context_position_free':frames(case_cross,names),
              'repeat_same_context_with_type':frames([(c,ctx[i]) for i,c in enumerate(case_same,4)],names),
              'repeat_across_context_with_type':frames([(c,ctx[i]) for i,c in enumerate(case_cross,4)],names)}
    assert controls=={'all_unique':56,'repeat_across_context_position_free':0,
                      'repeat_same_context_with_type':0,'repeat_across_context_with_type':56}
    return dict(
        by_transcription=st,
        historical_comparand={
          'lowercase_name_counts':[len(names),len(names2)],
          'distinct_names_in_either_index':[len(set(names)),len(set(names2))],
          'spelling_disagreements_at_ordered_positions':[i for i,(x,y) in enumerate(zip(names,names2),1) if x!=y],
          'parse_sources_are_same_edition_not_independent':True},
        synthetic_controls=controls,
        photo_adjudication='compatible with shared set of forms, exact collision not independently certified',
        separate_folio_lexical_tests=0, lexical_key=None
    )
if __name__=='__main__':
    pa=argparse.ArgumentParser()
    pa.add_argument('--zl',type=Path,required=True)
    pa.add_argument('--it',type=Path,required=True)
    print(json.dumps(output(pa.parse_args()),sort_keys=True,indent=2))
