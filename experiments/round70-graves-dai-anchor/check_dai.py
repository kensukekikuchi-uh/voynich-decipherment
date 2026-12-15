"""Independent bounded display / manuscript comparison: no claimed translation reproduced.
python -B check_dai.py display.json ZL3b-n.txt IT2a-n.txt RF1b-e.txt
"""
from collections import Counter, defaultdict
import hashlib, json, re, sys
from pathlib import Path

TOK=re.compile(r'^[a-z]+$')
PANEL=re.compile(r'^<(f\d+[rv]\d*)>\s*(.*)$')
LINE=re.compile(r'^<(f\d+[rv]\d*)\.(\d+),(.)(([A-Z])\w)>[ \t]*(.*)$')
INLINE=re.compile(r'<![^>]*>|<[$%]>|<@[^>]*>')
DRAWING=re.compile(r'<[-~]>')
SPEC=['ZL','IT','RF']
HASHES=(
'bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc',
'7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5',
'e7d3238e35743e06c63367a933909ec37b1e2de7ada3a1b449447eafa1918782')
MODES=('strict','comma_split','comma_join')
BODY=('all','P0')
VISUAL=('f1r','f2v','f3r','f4v','f7r','f69v','f75r','f68r1','f68r2','f68r3')
FAMILY=('dai','dair','dain','daiin','daiiin','qodair','qodain','qodaiin','qodaiiin')

def words(p,h):
    b=Path(p).read_bytes()
    assert hashlib.sha256(b).hexdigest()==h
    x=b.decode('utf-8')
    m={}; lits=defaultdict(list)
    for raw in x.splitlines():
        a=PANEL.fullmatch(raw)
        if a:
            m[a[1]]=dict(re.findall(r'\$(\w)=([^\s<>]+)',a[2]));continue
        a=LINE.fullmatch(raw)
        if not a or a[3]=='!':continue
        f,o,mark,kind,ptype,body=a.groups()
        assert f in m, f
        lits[f].append((int(o),kind,INLINE.sub('',body).strip()))
    return m,lits

def split_words(body,mode):
    for chunk in DRAWING.split(body):
        temp=[]
        if mode=='comma_split':chunk=chunk.replace(',','.')
        if mode=='comma_join':chunk=chunk.replace(',','')
        yield [w if TOK.fullmatch(w) else None for w in chunk.split('.')]

def score(xx, select, mode):
    detail=[]; stat=Counter(tokens=0,strict_exact_dai=0,dai_anywhere=0,dai_at_head=0,daiin_exact=0,qo_at_head_with_dai=0,dai_with_dy_at_end=0,across_one_space_only=0)
    for no, kind, b in xx:
        if select=='P0' and kind!='P0': continue
        for seg, ws in enumerate(split_words(b,mode),1):
            for pos,w in enumerate(ws,1):
                if not w: continue
                stat['tokens']+=1
                if w=='dai': stat['strict_exact_dai']+=1
                if 'dai' in w:
                    stat['dai_anywhere']+=1
                    stat['dai_at_head']+=w.startswith('dai')
                    stat['daiin_exact']+=w=='daiin'
                    stat['qo_at_head_with_dai']+=w.startswith('qo')
                    stat['dai_with_dy_at_end']+=w.endswith('dy')
                    if w in FAMILY:stat['form_'+w]+=1
                    detail.append((no,kind,seg,pos,w))
                if pos<len(ws) and (z:=ws[pos]) and 'dai' not in w and 'dai' not in z:
                    stat['across_one_space_only']+=any(w.endswith('dai'[:k]) and z.startswith('dai'[k:]) for k in (1,2))
    return dict(stat),detail

def out(one, m, l, display):
    Q={}
    for mode in MODES:
        Q[mode]={s:{f:score(lines,s,mode) for f,lines in l.items()} for s in BODY}
    S={}
    for mode in MODES:
        S[mode]={}
        for view,t in Q[mode].items():
            def coverage(want):
                present={f: t[f][0] for f in want if f in t and t[f][0]['tokens']}
                vals=len(present); attrs=('strict_exact_dai','dai_anywhere','dai_at_head','daiin_exact','across_one_space_only')
                return {'targets':len(want),'available_populated':vals,
                        'metadata_but_empty_in_view':sorted(f for f in want if f in m and f not in present),
                        'not_exact_panel_id':sorted(f for f in want if f not in m),
                        'possible_same_name_subpanels':{f:sorted(x for x in m if x.startswith(f) and x!=f)
                              for f in want if f not in m and any(x.startswith(f) for x in m)},
                        **{k:sum(a[k]>0 for a in present.values()) for k in attrs},
                        'dai_anywhere_zero_folios':[f for f,a in present.items() if not a['dai_anywhere']],
                        'dai_anywhere_or_join_some_space':sum(bool(a['dai_anywhere'] or a['across_one_space_only']) for a in present.values())}
            T0=display['cohort_first_20']; other=[f[:-1]+('r' if f[-1]=='v' else 'v') for f in T0]
            S[mode][view]={'display_first_20':coverage(T0),'paired_opposite_20':coverage(other),
                        'all_101_display':coverage(display['all_listed_folios'])}
            if mode=='strict':
                R=[]
                for f,g in zip(T0,other):
                    if all(z in t and t[z][0]['tokens'] for z in [f,g]):
                        R.append([f,g,t[f][0]['dai_anywhere']>0,t[g][0]['dai_anywhere']>0])
                S[mode][view]['matched_same_number_pairs']={'n':len(R),'rows':R,
                   'positive_in_both':sum(x==y==True for f,g,x,y in R),'negative_in_both':sum(x==y==False for f,g,x,y in R),
                   'target_only':sum(x and not y for f,g,x,y in R),'mate_only':sum(y and not x for f,g,x,y in R)}
                S[mode][view]['key_pages']={f:{'metadata':m[f],'metrics':t[f][0], 'diagnostic_hits':t[f][1]}
                      for f in VISUAL if f in t and f in m}
    groups=defaultdict(list)
    for f,a in m.items():
        if f not in Q['strict']['P0'] or not Q['strict']['P0'][f][0]['tokens']:continue
        r=Q['strict']['P0'][f][0]
        p=a.get('I','?');c=a.get('L','?');h=a.get('H','?')
        for k in [(p,'ALL','ALL'),(p,c,'ALL'),(p,c,h)]:groups[k].append((f,r))
    rates={}
    for key, rr in groups.items():
        if key[0] not in ('H','S','A','Z','P'):continue
        # Metrics reported both micro by token and coverage by page; ties in hand not pooled without declaration.
        big=Counter()
        for f,r in rr: big.update(r)
        rates['/'.join(key)]={'pages':len(rr),'tokens':big['tokens'],'dai_rate_per1000':1000*big['dai_anywhere']/big['tokens'],
                 'daiin_rate_per1000':1000*big['daiin_exact']/big['tokens'],
                 'pages_with_dai':sum(a['dai_anywhere']>0 for f,a in rr),
                 'pages_with_daiin':sum(a['daiin_exact']>0 for f,a in rr),'selected_family_counts':{w:big['form_'+w] for w in FAMILY},
                 'daiin_vs_other_family': {k:big[k] for k in ('strict_exact_dai','dai_at_head','dai_anywhere','daiin_exact','qo_at_head_with_dai','dai_with_dy_at_end')}}
    numeric={int(re.match(r'f(\d+)',f)[1]) for f in m}
    listed={int(re.match(r'f(\d+)',f)[1]) for f in display['all_listed_folios']}
    totals={}
    for s in BODY:
        rows=[a[0] for a in Q['strict'][s].values() if a[0]['tokens']]
        totals[s]={'available_panels':len(rows),'panels_with_dai':sum(x['dai_anywhere']>0 for x in rows),
                   'panels_with_exact_dai':sum(x['strict_exact_dai']>0 for x in rows),
                   'panels_with_exact_daiin':sum(x['daiin_exact']>0 for x in rows)}
    return {'known_numeric_panels_in_header':len(m),'unique_leaf_numbers_in_headers':len(numeric),
            'numbered_leaves_not_named_at_all':sorted(numeric-listed),
            'listed_numbers_without_any_panel':sorted(listed-numeric),
            'unstratified_fixed_corpus_totals':totals,'scored':S,'positional_sections_strict_p0':rates}

def main(document,*paths):
    d=json.loads(Path(document).read_text())
    assert d['june_main_sha256']=='1c0084037fbba71d073d4ebdc94e7708af13a684fc55edd797d81a1204b7e506'
    assert d['oct_main_sha256']=='c6b84adbc6312b811159731e4842c901aa667afaeff964a3c303914e0f9ef309'
    assert len(d['cohort_first_20'])==20 and all(k=='dai' for f,k in d['all_candidate_folios'])
    assert len(paths)==3
    outputs={}
    for n,p,h in zip(SPEC,paths,HASHES):
        m,l=words(p,h)
        outputs[n]=out(n,m,l,d)
    open_cases={}
    for f in d['cohort_first_20']:
        avail=[]
        for n,p in outputs.items():
            row=p['scored']['strict']['all']['display_first_20']
            if f not in row['metadata_but_empty_in_view'] and f not in row['not_exact_panel_id']:
                avail.append(f in row['dai_anywhere_zero_folios'])
        if len(avail)==3 and all(avail):open_cases[f]='dai_literal_absent_in_all_3'
    return {'first_20_consensus_absence':open_cases, 'editions':outputs}
if __name__=='__main__':print(json.dumps(main(*sys.argv[1:]),sort_keys=True,indent=2))
