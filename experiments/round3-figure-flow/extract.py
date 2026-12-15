#!/usr/bin/env python3
"""Extract only initial-sign statistics, with figure review and leaf holdouts fixed.
No word-level equivalence assigned. See README for input acknowledgements."""
from collect import PAGES,EXTRA,HERE,setup,transfile,parse,digest
from pathlib import Path
from collections import Counter,defaultdict
import sys,re,json
sys.path.insert(0,str(HERE.parent/'structure'))
import structure as st
def tag(w):
    return (w+'$')[:2]
def leaf(s):
    return int(re.match(r'^f(\d+)',s)[1])
def key(l):
    return f'{l.page}.{l.no}'
def inside(l):
    return [i for i in range(1,len(l.words)-1) if l.seps[i-1]=='.' and l.words[i-1] and l.words[i]]
def labels():
    for s in transfile('ZL3b-n.txt').read_text(encoding='latin1').splitlines():
        m=re.match(r'^<(f[^.>]+)>',s)
        if m:
            pg=m[1];props=dict(re.findall(r'\$(\w)=(.)',s));hand=props.get('H','?')
            continue
        h=re.search(r'<@H=(.)>',s)
        if h:hand=h[1]
        m=re.fullmatch(r'<(f[^.>]+\.\d+),.(L\w)>\s*(.*)',s)
        if not m or hand!='1':continue
        locus,kind,t=m.groups()
        assert pg==locus.split('.')[0]
        t=re.sub('<[^>]*>','',t.replace('<~>','?').replace('<->','|'))
        x=re.split(r'[.|]',re.sub("[{},']",'',t))[0]
        yield props.get('I','?'),locus,kind,(x if re.fullmatch('[a-z]+',x) else '')
def ext():
    setup()
    all_l={}
    for src in ['ZL','IT','RF']:
        st.FILES[src]=transfile(st.FILES[src].name)
        # Compare with the original geometry parser's stricter edge handling.
        lines=st.read(src);r=parse(st.FILES[src])
        for l in lines:
            assert l.words==tuple('' if w=='?' else w for w in r[key(l)].words)
        all_l[src]={key(l):l for l in lines}
    D=json.loads((HERE/'candidates.json').read_text())
    A=json.loads((HERE/'decisions.json').read_text())
    H=json.loads((HERE/'inspected.json').read_text())
    assert set(D)==set(A)==set(H)==set(PAGES+EXTRA)
    Z=all_l['ZL'];txt=list(Z.values())
    continuation=set(key(b) for a,b in zip(txt,txt[1:]) if st.cross(a,b))
    hold={leaf(s) for s in PAGES}|{11,17}
    trainrows=[];freq={k:Counter() for k in ['B','I','L']};ptest={}
    for loc,l in Z.items():
        if l.hand!='1':continue
        if l.ill=='H' and l.folio not in hold and loc in continuation and '|' not in l.seps and l.words[0] and inside(l):
            trainrows.append(loc)
            freq['B'][tag(l.words[0])]+=1
            freq['I'].update(tag(l.words[i]) for i in inside(l))
        elif l.ill=='P' and l.folio in [99,100,101,102]:
            d=ptest.setdefault(l.page,{'I':Counter(),'Lc':Counter(),'Lf':Counter()})
            d['I'].update(tag(l.words[i]) for i in inside(l))
    unused=Counter();labelrows=[];herbs={};f49=Counter()
    for s,loc,typ,x in labels():
        if s=='H':
            if loc.startswith('f49v.'):f49[typ]+=1
            else:herbs[loc]={'kind':typ,'prefix':tag(x) if x else None}
        if s!='P' or typ not in ('Lc','Lf'):continue
        if not x:
            unused[typ]+=1;continue
        if leaf(loc) in [88,89]:
            labelrows.append(loc);freq['L'][tag(x)]+=1
        elif leaf(loc) in [99,100,101,102]:
            ptest[loc.split('.')[0]][typ][tag(x)]+=1
    assert len(herbs)==4 and sum(f49.values())==26 and all(leaf(s) not in hold for s in trainrows+labelrows)
    assert not ({leaf(s) for s in labelrows}&{leaf(s) for s in ptest})
    # One eligible triple per row. Keep a separate less restrictive sensitivity where
    # only boxes, not exact Allen word readings, are required at that gap.
    gaps=defaultdict(list);audit=Counter()
    for p in PAGES:
        for g in D[p]['candidates']:
            loc=f"{p}.{g['row']}"
            if g['name'].split('.')[1] in A[p][1]:
                audit['not_clear_from_photo']+=1;continue
            assert Z[loc].seps[g['R']-2]=='|'
            gaps[loc].append(g)
        audit['raw_gaps']+=D[p]['raw_gaps']
        audit.update(D[p]['excluded'])
    audit['visible_gaps']=sum(map(len,gaps.values()))
    raw=[loc for loc,l in Z.items() if l.page in PAGES and '|' in l.seps]
    def take(strict):
        rows={};reason=Counter();eligibleGaps=0
        for loc in raw:
            l=Z[loc]
            if l.page=='f49v':reason['reserved49']+=1;continue
            if not gaps.get(loc):reason['no_visible_mapped_gap']+=1;continue
            if loc not in continuation:reason['no_prior_continuation']+=1;continue
            if not l.words[0]:reason['unclear_first']+=1;continue
            G=[g for g in gaps[loc] if not strict or g['agreement']]
            if not G:reason['mapping_disagreement']+=1;continue
            ok=[g for g in G if g['R']<len(l.words) and l.words[g['R']-1] and l.words[g['R']-2]]
            if not ok:reason['right_final_or_unreadable_neighbor']+=1;continue
            ii=inside(l)
            if not ii:reason['no_inner_control']+=1;continue
            eligibleGaps+=len(ok)
            g=min(ok,key=lambda g:g['R']);r=g['R']-1
            i=min(ii,key=lambda k:(abs(k-r),k))
            assert 0<r<len(l.words)-1 and r!=i and 0<i<len(l.words)-1
            def agrees(src):
                u=all_l[src].get(loc)
                if not u or u.seps!=l.seps:return False
                return all(u.words[k][:1]==l.words[k][0] for k in (0,r,i))
            a,b=g['bounds']
            rows[loc]={'positions':[1,r+1,i+1],'prefixes':[tag(l.words[k]) for k in (0,r,i)],
                       'width':g['stop']-g['start'],'dy':b[3]-a[3],'IT':agrees('IT'),'RF':agrees('RF')}
        assert len(raw)==sum(reason.values())+len(rows)
        return {'rows':rows,'eligible_gaps':eligibleGaps,'excluded_rows':reason}
    return dict(holdout_herbal_leaves=sorted(hold),training=freq,train_rows=trainrows,train_labels=labelrows,
                label_controls=ptest,labels_unreadable=unused,herbal_other=herbs,f49v=f49,
                gaps=audit,raw_rows=len(raw),main=take(True),without_reading_agreement=take(False))
if __name__=='__main__':
    result=ext()
    (HERE/'counts.json').write_text(json.dumps(result,indent=1,sort_keys=True)+'\n')
    for k in ['gaps','raw_rows','f49v','labels_unreadable']:print(k,result[k])
    print({k:sum(c.values()) for k,c in result['training'].items()})
    print(len(result['main']['rows']),result['main']['excluded_rows'])

