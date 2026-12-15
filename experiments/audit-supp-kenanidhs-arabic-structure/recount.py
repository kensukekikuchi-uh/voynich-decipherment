#!/usr/bin/env python3
"""Independent recheck of surface anchors, graphic distributions and Arabic controls."""
from pathlib import Path
from collections import Counter
from functools import lru_cache
import hashlib
import json
import re
import sys

from lxml.html import fromstring

FILES={
 'ZL3b-n.txt':('ZL3b','bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc'),
 'calendar/IT2a-n.txt':('IT2a','7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5'),
 'calendar/RF1b-e.txt':('RF1b','e7d3238e35743e06c63367a933909ec37b1e2de7ada3a1b449447eafa1918782'),
 'calendar/RF1b-er.txt':('RF1b-reduced-sensitivity','eb857a1f353b18983fbc25b954e1bbce227a26d99cefabfda9206ff9b57644d2'),
}
HASH0='72e0595812f27eae02d7de519f76a0d4b76dd0b143bffe7278f9b81db849c0a7'
HASH_ACADEMIA='9efd18b4a216f85c7a96f8c10583dadccb1ef0280913bf124d48dc29975fe70f'
HASH_TANZIL='228df2a717671aeb9d2ff573002bd28d6b3f973f4bc7153554e3a81663d67610'
DATA=re.compile(r'<(f(?:[0-9]+[rv][0-9]*|Ros))\.(\d+),.([A-Za-z][A-Za-z0-9]+)>\s+(.*)')
QLINE=re.compile(r'^\d+\|\d+\|')
ALPHA=re.compile(r'[a-z]+')
SYMBOLS=re.compile(r'c(?:[kftp]h|h)|sh|[a-z]')
SAFE_MAP=dict(zip('ustTanqSθΘi',('q','o','k','t','d','y','a','ii','n','in','i')))
CALIBRATION=dict(zip('dble rhk'.replace(' ',''),('l','ch','r','ee','e','sh','s')))
PAIRS={
 'st_qist':[(p,'aiin') for p in ('ok','ot','qok','qot')],
 'brk_qist':[('ches','aiin')],
 'usten_lqist':[(p,'raiin') for p in ('qokeey','qoteey')],
 'full_usten_kqd_lqist':[(p,'sal','raiin') for p in ('qokeey','qoteey')],
}
COMPACT_SET={'okaiin','otaiin','qokaiin','qotaiin'}
BLIND_LOC={'f35v','f66v','f71r'}
CANDIDATES_56=('f56r','f56v','f28v','f29v')
P56_POSITIONS=[
 (1,'special','with_T',('chchsty',)),(1,'special','no_T',('chchsy',)),
 (4,'head','merged_author_prose',('qot','chor','chor','chokor')),
 (4,'head','split_author_appendix',('qot','chor','chor','chok','or')),
 (10,'tail','split_author',('r','ok','aiin')),(10,'tail','merged_recension',('r','okaiin')),
 (12,'whole','appendix_line',('sh','cho','kchey','qokokchy')),
 (13,'head','literal_author_app',('okchy','chokch','eo')),
 (17,'head','author_line',('chokeey','qokcheey')),
 (19,'whole','T_in_author_appendix',('otchey','keol','daiin')),
 (19,'whole','t_in_author_prose',('okchey','keol','daiin')),
]

def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()

@lru_cache(maxsize=None)
def glyphs(w):
    return tuple(SYMBOLS.findall(w))

def decode(t):
    return ''.join({**SAFE_MAP,**CALIBRATION}[v] for v in t)

def source_check(p):
    assert sha(p)==HASH_ACADEMIA
    text=fromstring(p.read_bytes()).xpath('//div[contains(concat(" ",normalize-space(@class)," ")," plain ") and contains(concat(" ",normalize-space(@class)," ")," notranslate ")]')[0].text_content()
    normalized=' '.join(text.split())
    app=text[text.index('Letters in brackets ( )'):]
    for s in ('usT bsl bsl bst sl','nTbsl sTbn bst nT brn l st qSθ','h bs tbrn uststbn','sTbrn trsd aqiΘ'):
        assert s in app
    for s in ('usT bsl bsl bstsl','stbrn trsd aqiΘ','stbadads','stban','brk qSθ','usten kqd lqSθ'):
        assert s in normalized
    assert 'bbk(T)n' in normalized and 'right leg of a much lengthened T' in normalized
    return {
        'p56_4_author_variants':{v:[decode(w) for w in ("usT bsl bsl "+v).split()] for v in ('bstsl','bst sl')},
        'p56_19_author_variants':{v:[decode(w) for w in (v+" trsd aqiΘ").split()] for v in ('stbrn','sTbrn')},
        'p78_surface':{v:decode(v) for v in ('stbadads','stban')},
        'p82_surface':{v:[decode(w) for w in v.split()] for v in ('brk qSθ','usten kqd lqSθ','usten lqSθ')},
        'p82_post_hoc_tall_T_sensitivity':{'usTen lqSθ':[decode(w) for w in 'usTen lqSθ'.split()]},
    }

def corpus_rows(path,mode,fix):
    for n,raw in enumerate(path.read_text(encoding='utf-8').splitlines(),1):
        m=DATA.fullmatch(raw)
        if not m:continue
        f,i,k,b=m.groups()
        def repl(m):
            z=m[0]
            return '|' if (z.startswith('<-') or (fix and z=='<~>')) else ''
        b=re.sub(r'<[^<>]*>',repl,b)
        if mode=='split': b=b.replace(',','.')
        if mode=='join': b=b.replace(',','')
        b=''.join(b.split())
        yield (f,int(i),k,[tuple(v for v in x.split('.') if v) for x in b.split('|')])

def point(part,rule,words):
    if rule=='special':return part[1:2]==words
    if rule=='whole':return part==words
    if rule=='head':return part[:len(words)]==words
    if rule=='tail':return part[-len(words):]==words
    raise ValueError(rule)

def tally(path,mode,fix):
    c=Counter()
    checks={f:{} for f in CANDIDATES_56}
    z={}
    transfer_exact=[]
    pp={}
    nearby={}
    for f,i,k,groups in corpus_rows(path,mode,fix):
        if k=='P0':
            if f in CANDIDATES_56:
                for i1,pos,label,ps in P56_POSITIONS:
                    if i==i1:
                        a=groups[-1] if pos=='tail' else groups[0]
                        if point(a,pos,ps):checks[f][f'{i}-{label}']=True
            for n,g in enumerate(groups):
                c.update(s for s in g if ALPHA.fullmatch(s))
                for lab, xs in PAIRS.items():
                    for seq in xs:
                        locations=[j+1 for j in range(len(g)) if g[j:j+len(seq)]==seq]
                        z[lab]=z.get(lab,0)+len(locations)
                        if f in ('f82r','f82v') and locations:
                            nearby.setdefault(lab,[]).append([f,i,n+1,locations,list(seq)])
        if f in ('f56r','f78r','f82r'):
            if (f=='f56r' and i in (1,4,10,13,19)) or (f=='f78r' and i in (1,2,)) or (f=='f82r' and i in (24,26,30)):
                if k=='P0' or k.startswith('L'):
                    pp[f+'.'+str(i)]={'type':k,'first_part':list(groups[0]),'number_of_parts':len(groups)}
        if f in BLIND_LOC and (k=='P0' or k.startswith('L')):
            w=[x for p in groups for x in p]
            k='P0' if k=='P0' else 'L'
            tag=f+':'+k
            t=transfer_exact
            for j,g in enumerate(groups,1):
                t.extend([f,i,k,j,n+1,s] for n,s in enumerate(g) if s in COMPACT_SET)
            count=nearby.setdefault('transfer_slots',Counter())
            count[tag]+=len(w)
    pfx={}
    for char in ('q','d','o','y'):
        taken=[w for w in c if glyphs(w)[0]==char and len(glyphs(w))>=2]
        with_unit=[w for w in c if char in glyphs(w)]
        pfx[char]={'head_multi_tokens':sum(c[w] for w in taken),
            'head_multi_types':len(taken),'tokens_with_any':sum(c[w] for w in with_unit),
            'tokens_with_noninitial':sum(c[w] for w in with_unit if char in glyphs(w)[1:]),
            'tokens_with_existing_remainder':sum(c[w] for w in taken if w[1:] in c),
            'types_with_existing_remainder':sum(w[1:] in c for w in taken)}
    ending=Counter()
    for a,n in c.items():ending[glyphs(a)[-1]]+=n
    return {'matches56':checks,'three_leaf_context':pp,'p82_target_sequence_locations':nearby,
        'transfer_exact':transfer_exact,'p0definite_groups':sum(c.values()),
        'p0_groups_compacted':sum(c[x] for x in COMPACT_SET),
        'ending_focus':{x:ending[x] for x in ('f','p','y')},
        'p0_frequency_checks':pfx,'p0_pair_counts':z}

def arabic(path):
    assert sha(path)==HASH_TANZIL
    verses=[QLINE.sub('',l) for l in path.read_text(encoding='utf-8').splitlines() if l.strip() and not l.lstrip().startswith('#')]
    alpha=lambda x:''.join(re.findall(r'[\u0621-\u064a]',x))
    data=[[alpha(t) for t in row.split()] for row in verses]
    cc=Counter(w[-1] for line in data for w in line if w)
    return {'verses':len(verses), 'words':sum(cc.values()), 'final_nun':cc['ن'], 'final_mim':cc['م'],
       'diacritic_nunation':sum(bool(re.search(r'[ًٌٍ]',w)) for row in verses for w in row.split()),
       'explicit_title_plus_justice':sum(a=='ست' and b in ('قسط','القسط') for row in data for a,b in zip(row,row[1:]))}

def main(root,docs,ar,orig):
    assert sha(orig/'SHA256SUMS')==HASH0
    old=json.loads((orig/'results.json').read_text())
    assert old['core']==SAFE_MAP and old['calibrated_secondary']==CALIBRATION
    ctrl=arabic(ar)
    assert ctrl==old['tanzil_simple_clean']
    out={'literal_author_forms':source_check(docs),'tanzil':ctrl,'reproduction_and_sensitivities':{}}
    for f,(ed,h) in FILES.items():
        p=root/f
        assert sha(p)==h
        res={}
        for c in ('as_frozen','IVTFF_drawing_boundaries'):
            modes={}
            for m in ('retain','split','join'):
                a=tally(p,m,c=='IVTFF_drawing_boundaries')
                if c=='as_frozen' and ed in old['transcriptions']:
                    pub=old['transcriptions'][ed][m]
                    ref=pub['p0_all']
                    assert a['p0definite_groups']==ref['groups']
                    assert a['p0_pair_counts']==pub['all_p0_sequences_count']
                    assert all(a['ending_focus'][g]==ref['ends'].get(g,0) for g in 'fpy')
                    assert a['p0_groups_compacted']==sum(ref['stem_occurrence_exact'][w] for w in COMPACT_SET)
                    for g,a0 in a['p0_frequency_checks'].items():
                        ref2=ref['prefix_comparisons'][g]
                        assert a0['head_multi_tokens']==ref['first_multiglyph'][g]
                        for new,cli in [('head_multi_types','types'),('tokens_with_any','occurrence_anywhere_in_glyph_token'),
                                      ('tokens_with_noninitial','not_initial_but_present'),
                                      ('tokens_with_existing_remainder','matched_tokens_global'),
                                      ('types_with_existing_remainder','matched_types_global')]:
                            assert a0[new]==ref2[cli]
                    for loc in BLIND_LOC:
                        bins=a['p82_target_sequence_locations'].get('transfer_slots',{})
                        assert bins.get(loc+':P0',0)==pub['sources'][loc]['p0_groups_literal']
                        assert bins.get(loc+':L',0)==pub['sources'][loc]['label_groups_literal']
                modes[m]=a
            res[c]=modes
        out['reproduction_and_sensitivities'][ed]=res
    return out

if __name__=='__main__':
    print(json.dumps(main(*(Path(x) for x in sys.argv[1:5])),indent=2,sort_keys=True,ensure_ascii=False))
