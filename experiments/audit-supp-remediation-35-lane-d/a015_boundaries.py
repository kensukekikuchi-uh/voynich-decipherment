#!/usr/bin/env python3
"""Independent Syon boundary ablation; no candidate lexical scoring and no 2021 data."""
import csv,hashlib,importlib.util,json,pathlib,sys
case=pathlib.Path(sys.argv[1]).resolve(); pd=pathlib.Path(sys.argv[2]).resolve()
spec=importlib.util.spec_from_file_location('pinned_layout',case/'gate.py')
g=importlib.util.module_from_spec(spec);spec.loader.exec_module(g);g.D=pd
f=json.loads((case/'gate.json').read_text())
assert hashlib.sha256((case/'gate.py').read_bytes()).hexdigest() == 'ded22a12b488ef4f4d0223ba83e57d406d052fd9e78cc0f1570a5cc3aaa43fc8'
for n,v in f['sources'].items():assert hashlib.sha256((pd/n).read_bytes()).hexdigest()==v['sha256']
plants={v[1] for v in g.list_data()[0].values()}
rows=list(g.cells('syon',87,216))
import re
seqs={}
for policy in ('skip_ambiguous','stop_unreadable','stop_any_nonqualifier'):
    links=[];heads=[];candidate=None;page=None;discard=[];lost=[]
    for p,idx,(number,left,right) in rows:
        if page!=p: page=p;candidate=None
        bs=' '.join(left);br=' '.join(right)
        if len(number)!=1 or not re.fullmatch(r'\d+\.?',number[0]):
            candidate=None
            continue
        row_label=number[0].removesuffix('.')
        if 'Π' in bs:
            candidate=None
            if not bs.startswith('Π'):continue
            lead=g.one(bs[1:]); other=g.one(br.split(',')[0])
            if lead and lead==other:
                candidate=(lead,p,row_label);heads.append(candidate)
            continue
        if candidate is None:continue
        l,r=g.one(bs),g.one(br)
        suitable=l and r and len(l)>=3 and len(r)>=3 and l!=candidate[0] and r!=candidate[0]
        if suitable:
            links.append((*candidate,row_label));candidate=None;continue
        ambiguous=not(l and r)
        if policy=='stop_any_nonqualifier' or (policy=='stop_unreadable' and ambiguous):
            discard.append((p,row_label,'empty-or-multiple' if ambiguous else 'single-but-nonqualifying'))
            candidate=None
    u=set(q[0]for q in heads)
    seqs[policy]={'heads':heads,'links':links,'drop_multiline':discard,'common_head':sorted(u&plants),
                   'common_pair':sorted({v[0]for v in links}&plants)}
registered=seqs['skip_ambiguous'];strict=seqs['stop_unreadable'];tough=seqs['stop_any_nonqualifier']
assert len(registered['heads'])==len(strict['heads'])==len(tough['heads'])==79
assert len(registered['links'])==37 and len(strict['links'])==26
assert all(data['common_head']==['centaurea','leuisticum'] and not data['common_pair'] for data in seqs.values())
lost_set=sorted(set(map(tuple,registered['links']))-set(map(tuple,strict['links'])),key=lambda r:(r[1],r[2],r[3]))
o={name:{'qualifying_heads':len(d['heads']),'aliases':len(d['links']),
         'ambiguous_or_nonqualifying_intermediate_stops':len(d['drop_multiline']),
         'overlap_heads':d['common_head'],'overlap_aliases':len(d['common_pair'])}for name,d in seqs.items()}
o['lost_old_pairs_only_positions']=[dict(pdf_page=p,heading_row=h,alias_row=r)for _,p,h,r in lost_set]
o['lexical_tests_performed']=0;o['gate_minimum']=f['threshold'];o['version']='Vatne 2022; Syon edition PDF pages 87–216'
print(json.dumps(o,ensure_ascii=False,indent=2,sort_keys=True))

