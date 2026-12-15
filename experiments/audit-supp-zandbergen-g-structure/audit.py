"""Audit R70 independently of its execution code. Input bytes fixed in SOURCES.tsv."""
import argparse
from collections import Counter, defaultdict
import csv
from fractions import Fraction
from hashlib import sha256
import json
from math import comb,isclose
from pathlib import Path
import re

def digest(x): return sha256(x.read_bytes()).hexdigest()
def isword(t): return bool(t) and all('a'<=c<='z' for c in t)
def frames(source, canonical=False):
    meta={}
    out={}
    for raw in source.decode("latin-1").splitlines():
        first,end,tail=raw.partition(">")
        if not (end and first.startswith('<f')):
            continue
        key=first[1:]
        if '.' not in key:
            if tail.lstrip().startswith("<!"):
                meta[key]={a:b for a,b in re.findall(r'\$(\w)=([a-zA-Z0-9]+)',tail)}
            continue
        locus,kind=key.split(',')
        foil,row=locus.split('.')
        if not row.isdecimal():
            continue
        kind=kind[-2:]
        # Parse angle comments separately; uncertain literal characters and
        # commas remain part of occupied slots in strict mode.
        lit=[]
        for a in re.split(r'(<[^>]+>)',tail.strip()):
            if a in ('<->','<~>'): lit.append('.')
            elif not a.startswith('<'): lit.append(a)
        line=''.join(lit)
        if canonical:
            line=re.sub(r'\[([^\]]+)\]',lambda x:x[1].split(':')[0],line).lower()
            line=line.translate(str.maketrans('','','{}\','))
        seq=tuple(x for x in line.split('.') if x)
        m=meta.get(foil,{})
        assert (foil,int(row)) not in out
        out[foil,int(row)]=(kind,m.get('Q','?'),m.get('H','?'),m.get('L','?'),seq)
    return out

def flatten(edition):
    for (f,l),(kind,q,h,c,seq) in edition.items():
        for i,word in enumerate(seq):
            yield (f,l,i+1,len(seq),kind,q,h,c,word)

def corpus_summary(ww):
    okay=[w for w in ww if isword(w[8])]
    expected=dict(n_raw_slots=len(ww),n_clean_slots=len(okay),all_g=sum(w[8].count('g') for w in okay),
        terminal_g=sum(w[8].endswith('g') for w in okay), whole_g=sum(w[8]=='g' for w in okay),
        internal_g=sum(w[8][:-1].count('g') for w in okay))
    for letter in ('g','y','m','dg','dy','dd','ddy','gg'):
        hit=[w for w in okay if w[8].endswith(letter)]
        expected[letter]=[len(hit),sum(w[2]==w[3] for w in hit),
                          sum(sum(w[8][i:].startswith(letter) for i in range(len(w[8]))) for w in okay)]
    return expected

def label(w):
    return (w[0],w[1],w[2])

def direction(vals):
    aa,bb=vals
    if isclose(aa,bb,abs_tol=1e-12,rel_tol=0): return "tie"
    return "y" if aa>bb else "dy"

def rare_prob(n,k,d):
    if not (0<=k<=n and 0<=d<=n):
        raise ValueError((n,k,d))
    # Exact integer combinations, using equivalence of missed k successes.
    return Fraction(1)-Fraction(comb(n-d,k),comb(n,k))

def slot(p):
    return 'terminal' if p[2]==p[3] else 'internal'

def stratum(stem):
    return len(stem), stem.endswith('d')

def compare(groups,where,w,stem,pos):
    f,l,i,n,kind,quire,hand,currier,text=w
    if currier not in ('A','B') or quire=='?': return None
    suf=('y','dy')
    n=[]; c=[]
    for suffix in suf:
        z=groups[currier,*stratum(stem),suffix,pos]
        zz=where[currier,*stratum(stem),suffix,pos,quire]
        assert z.total()>=zz.total()
        n.append(z.total()-zz.total())
        c.append(z[stem]-zz[stem])
    m=min(n)
    return dict(N=n, matching=c, draw=m, score=[float(rare_prob(b,c,d=m)) for b,c in zip(n,c)] if m else None)

def dist(rows,key):
    pairs=[x[key] for x in rows if x[key] is not None]
    scores=[x['score'] for x in pairs if x['draw']>0]
    return dict(n=len(pairs),presence=dict(Counter(''.join('+' if z else '-' for z in x['matching']) for x in pairs)),
                both_pools=len(scores), expected=[sum(v[i] for v in scores) for i in (0,1)],
                direction=dict(Counter(direction(v) for v in scores)))

def main():
    p=argparse.ArgumentParser()
    for n in ('root','pack','full','cache','f14','f30','f90','f112'):
        p.add_argument(n,type=Path)
    p=p.parse_args()
    h={x['id']:x['sha256_or_key'] for x in csv.DictReader((p.pack/'SOURCES.tsv').open(), delimiter='\t')}
    snap={}
    for n,f in [('AUTHOR_DEV','m1_dev.html'),('AUTHOR_A2','s-c_hypotheses.html')]:
        x=p.cache/'primary'/f
        assert digest(x)==h[n]
        snap[n]=digest(x)
    from lxml.html import parse
    dev=parse(str(p.cache/'primary'/'m1_dev.html'))
    targets=[[[t.text_content().strip() for t in tr.xpath('./td')] for tr in x.xpath('.//tr')]
             for x in dev.xpath('//table')]
    selected=[[r[2],r[3],r[5],r[6]] for tab in targets for r in tab
              if len(r)==7 and r[5] in ('17897','165')]
    assert [r[2:] for r in selected]==[['17897','15456'],['165','156']]
    photograph_hashes={'f14v':p.f14,'f30v':p.f30,'f90v2':p.f90,'f112r':p.f112}
    anchors=list(csv.DictReader((p.pack/'ANCHORS.tsv').open(),delimiter='\t'))
    assert all(digest(photograph_hashes[a['id'].split('.')[0]])==a['sha256'] for a in anchors)
    im=json.loads((p.pack/'IMAGING.json').read_text())
    assert all(digest(p.cache/key)==v for key,v in im['anonymous_sha256'].items())

    locations={'RF':'calendar/RF1b-er.txt','IT':'calendar/IT2a-n.txt','VT':'structure/VT0e-n.txt','ZL':'ZL3b-n.txt'}
    raw={}
    for edition,path in locations.items():
        x=p.root/path
        assert digest(x)==h[edition]
        raw[edition]=x.read_bytes()
    tables={k:frames(v) for k,v in raw.items()}
    tables['RF_canonical']=frames(raw['RF'],canonical=True)

    original=json.loads(p.full.read_text())
    assert digest(p.full)=='3a5ca0a9c360c9630358d1ae9d67b59fd506e99f6bd5c0df9a6dc1d652f317b9'
    out=dict(primary_html=snap,anchors={k:digest(f) for k,f in photograph_hashes.items()},editions={},currier_and_quire={})
    complete={}
    for v,tab in tables.items():
        ww=list(flatten(tab))
        for s,ww1 in [('all',ww),('P0',[x for x in ww if x[4]=='P0']),('P_all',[x for x in ww if x[4].startswith('P')])]:
            if s not in original['editions'][v]:
                continue
            result=corpus_summary(ww1); old=original['editions'][v][s]
            for key in ('n_raw_slots','n_clean_slots','all_g','terminal_g','whole_g','internal_g'):
                assert result[key]==old[key],(v,s,key,result[key],old[key])
            for key in ('g','y','m','dg','dy','dd','ddy','gg'):
                b=old['adjacent_sequences'][key]
                assert result[key]==[b['end_group'],b['end_line'],b['within_all']],(v,s,key)
            out['editions'][f'{v}/{s}']=result
        if v=='RF_canonical': continue
        clean=[x for x in ww if x[4]=='P0' and isword(x[8])]
        compare_pool=[x for x in clean if x[5]!='?']
        constraints=defaultdict(Counter); subquire=defaultdict(Counter)
        controls=[x for x in compare_pool if x[7] in ('A','B')]
        for x in controls:
            _,_,_,_,_,q,h,c,word=x
            for ending in ('y','dy'):
                if len(word)<=len(ending) or not word.endswith(ending):
                    continue
                stem=word[:-len(ending)]
                key=(c,*stratum(stem),ending)
                for loc in (None,slot(x)):
                    constraints[key+(loc,)][stem]+=1
                    subquire[key+(loc,q)][stem]+=1
        candidates=[x for x in clean if x[8].endswith('g') and len(x[8])>1 and x[8].count('g')==1]
        ref={(c['folio'],c['line'],c['n_word']):c for c in original['cases'][v]}
        assert len(ref)==len(candidates)
        def at(w,s,pos): return compare(constraints,subquire,w,s,pos)
        main={}
        out['currier_and_quire'][v]=dict(cases=len(candidates),spelling_types=len({w[8] for w in candidates}))
        for x in candidates:
            key=label(x); w=x[8]; st=w[:-1]; old=ref[key]
            assert (x[5],x[6],x[7],w)==(old['quire'],old['hand'],old['currier'],old['word'])
            this=dict(main=at(x,st,None),at_same_position=at(x,st,slot(x)),word=w,
                      quire=x[5],hand=x[6],currier=x[7],line_position=slot(x))
            main[key]=this
            for mode in ('main','at_same_position'):
                a,b=this[mode],old[mode]
                if a is None:
                    assert b is None
                else:
                    assert {n:a[n] for n in ('N','matching','draw')} == {n:b[n] for n in ('N','matching','draw')}
                    if a['score'] is not None:
                        assert all(abs(i-j)<1e-12 for i,j in zip(a['score'],b['score']))
            def ordinary(m):
                checks={'all':lambda a:True,'currier':lambda a:a[7]==x[7],
                        'hand':lambda a:a[6]==x[6]}
                if x[5]=='?' or (m=='currier' and x[7]=='?') or (m=='hand' and x[6]=='?'):
                    return None
                tmp=Counter(a[8] for a in compare_pool if a[5]!=x[5] and checks[m](a))
                return [tmp[st+u] for u in original['qualifiers']]
            for tag in ('all','currier','hand'):
                assert ordinary(tag)==old['support_'+tag],(v,key,tag)
        complete[v]=main
        out['currier_and_quire'][v]['raw_comparison']=dist(main.values(),'main')
        out['currier_and_quire'][v]['condition_same_pos']=dist(main.values(),'at_same_position')
        cal=defaultdict(list)
        gstrata={(w[7],*stratum(w[8][:-1]),slot(w)) for w in candidates if w[7] in ('A','B')}
        for w in controls:
            x=w[8]
            if len(x)<2 or x=='dy' or not x.endswith('y'): continue
            end='dy' if x.endswith('dy') else 'y'
            s=x[:-len(end)]
            if (w[7],*stratum(s),slot(w)) not in gstrata: continue
            cal[end].append((at(w,s,None),at(w,s,slot(w))))
        for end in ('y','dy'):
            for iz,z in enumerate(('main','at_same_position')):
                rr=[j[iz] for j in cal[end]]
                px=original['masked_controls'][v][end][z]
                assert len(rr)==px['n']
                assert sum(x['matching'][('y','dy').index(end)]==0 for x in rr)==px['demonstrated_source_absent']
                assert Counter(direction(x['matching']) for x in rr)==Counter(px['raw'])
                score=[x['score'] for x in rr if x['score'] is not None]
                assert len(score)==px['n_length_balanced'] and Counter(map(direction,score))==Counter(px['balanced'])
        out['currier_and_quire'][v]['masked']=original['masked_controls'][v]
    g=complete['RF']
    q={ident:val for ident,val in g.items() if val['main'] is not None}
    dg_all={ident:val for ident,val in g.items() if val['word'].endswith('dg')}
    dg={ident:val for ident,val in dg_all.items() if val['main'] is not None}
    assert len(dg_all)==10 and len(dg)==9 and len(q)==103
    assert list(set(dg_all)-set(dg))==[('f68v2',5,8)]
    unique=defaultdict(list)
    for key,v in q.items():
        unique[(v['word'],v['currier'],v['quire'])].append((key,v))
    for rr in unique.values():
        assert len({tuple(v['main']['matching']) for k,v in rr})==1
    out['RF_extra']=dict(
        dg_cases=[dict(loc=k,**v) for k,v in dg_all.items()],
        dedup_word_currier_quire=dist([z[0][1] for z in unique.values()],'main'),
        clusters_with_multiple=len([x for x in unique.values() if len(x)>1]),
        known_quire_count=len({v['quire'] for v in q.values()}))
    for mode in ('main','at_same_position'):
        out['RF_extra'][mode]=dist(dg.values(),mode)
        out['RF_extra'][mode]['raw_y_hits_with_empty_dy_pool']=sum(v[mode]['matching'][0]>0 and v[mode]['N'][1]==0 for v in dg.values())
        out['RF_extra'][mode]['pool_nonempty_dy_locations']=[k for k,v in dg.items() if v[mode]['N'][1]>0]

    def neighbor_match(alt,w,both=False):
        f,l,i=alt
        ww=tables['RF'][f,l][-1]
        t=tables[w].get((f,l),(None,))[-1]
        if t is None or len(ww)!=len(t): return None
        have=[j for j in (i-2,i) if 0<=j<len(ww)]
        good=sum(isword(ww[j]) and t[j]==ww[j] for j in have)
        if not (good and (not both or good==len(have))): return None
        return t[i-1]

    old={label((r['folio'],r['line'],r['n_word'])): r for r in original['cases']['RF']}
    altobs={}
    for edition in ['IT','VT','ZL']:
        assert all(neighbor_match(k,edition)==old[k]['cross_edition'][edition] for k in g)
        for policy in ('one','bothAvailable'):
            alt={k:neighbor_match(k,edition,policy=='bothAvailable') for k in g}
            altobs[f'{edition}/{policy}']=dict(aligned=sum(x is not None for x in alt.values()),
                exact_group=sum(alt[k]==g[k]['word'] for k in g),
                ends_m=sum(bool(a) and a.endswith('m') for a in alt.values()),
                otherwise_same_ends_m=sum(a==g[k]['word'][:-1]+'m' for k,a in alt.items()),
                different_prefix_ends_m=[(k,g[k]['word'],a) for k,a in alt.items() if a and a.endswith('m') and a!=g[k]['word'][:-1]+'m'])
    out['RF_extra']['alternate_slots']=altobs
    all4=[k for k in g if all(neighbor_match(k,v)==g[k]['word'] for v in ('IT','VT','ZL'))]
    assert len(all4)==19
    out['RF_extra']['all4']=dist([g[k] for k in all4],'main')

    anchors_words={}
    for v in ('RF','ZL','IT','VT'):
        anchors_words[v]={'f14v.9':tables[v]['f14v',9][-1],'f30v.2':tables[v]['f30v',2][-1],
                          'f90v2.7':tables[v]['f90v2',7][-1],'f112r.39':tables[v]['f112r',39][-1]}
    out['transcribed_anchors']=anchors_words
    out['public_table_4_y_g']={'y':[17897,15456],'g':[165,156]}
    canonical_rows=list(flatten(tables['RF_canonical']))
    unread=[r[-1] for r in canonical_rows if not isword(r[-1])]
    assert len(unread)==88 and all('?' in a for a in unread)
    out['canonical_88_with_qmark']=len(unread)
    pair=[list(r) for r in flatten(tables['RF']) if r[-1] in ('ctholdg','ctholdy','ctholddy')]
    assert [(r[0],r[1],r[2],r[-1]) for r in pair]==[('f14v',9,2,'ctholdg'),('f30v',2,10,'ctholdy'),('f37r',3,4,'ctholdy')]
    out['cthold_anchor_matches']=pair
    print(json.dumps(out,indent=2,sort_keys=True,ensure_ascii=False))
if __name__=='__main__': main()
