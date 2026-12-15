"""Bounded literal claims, not an attempted translation. Python 3.10+."""
from pathlib import Path
from collections import Counter, defaultdict
from itertools import groupby
from fetch import run as verify
import sys, json, re

D=Path(sys.argv[1])
verify(D)
FACES=['f'+str(n)+s for n in [108,111,112,113,114,115,116] for s in 'rv']
FILES=['voynich_'+f[1:]+'_raw.txt' for f in FACES]
Y='ytedy'
MORPHS='ytedy chedy ar ol sandara'.split()
TERMS=MORPHS+'sandar sand tosang ambor ytol dar olytedy dairar qodand crodand ckeckedy kar polairy'.split()
PHRASES={'published115r':'ytedy dar olytedy chedy ytedy ar ytedy dar sandara',
         'split115r':'ytedy dar ol ytedy chedy ytedy ar ytedy dar sandara',
         'README':'ytedy dar ol','notebook104v':'qodand crodand ckeckedy sandar kar',
         'positive104v':'chckhdy dairar otar','positive115r':'qotchdy qokedy qokar',
         'positive26r':'chedy ytedy', 'exploratory81v':'ytedy ytedy dar', 'aux_pair':'ytedy ytedy', 'aux_two':'ytedy dar'}
WANTED={'f102r1':('sandara','L'),'f102r2':('sandara','L'),'f104v':('sandar','P'),
        'f105v':('sand','P'),'f115r':('ytedy','P')}
def words(s):
    return [w.lower().translate(str.maketrans('','','★.,;:!?-')) for w in s.split()]
def streak(w):
    return max((len(list(g)) for k,g in groupby(w) if k==Y),default=0)
def measures(w):
    S=''.join(w)
    return {'tokens':len(w),'ytedy':w.count(Y),'ytedy_run':streak(w),
            't':S.count('t'),'kfpt':sum(S.count(v) for v in 'kfpt')}
def subcount(s,t): # placements, including overlaps
    i=c=0
    while True:
        i=s.find(t,i)
        if i<0:return c
        i+=1;c+=1
def phrase_count(words,phrase):
    return subcount(' '+ ' '.join(words)+' ',' '+phrase+' ')
def subseq(s,t):
    i=iter(s)
    return all(c in i for c in t)
def auth():
    script=(D/'analyze_top_words.py').read_text(encoding='utf8')
    actual=re.findall(r'"(voynich_\w+_raw.txt)"',script.split('RECIPE_FILES = [')[1].split(']')[0])
    assert actual==FILES
    pages=[(D/p).read_text(encoding='utf8') for p in FILES]
    alltext='\n'.join(pages)
    w=list(filter(bool,words(alltext)))
    target=json.loads((D/'top_10_analysis_results.json').read_text(encoding='utf8'))
    top={s:w.count(s) for s in target}
    for token,count in top.items():
        assert target[token]['count']==count and target[token]['frequency_pct']==count/len(w)*100
    C=Counter()
    for line in alltext.splitlines():
        ts=words(line); raw=line.split()
        for i,t in enumerate(ts):
            if t!=Y:continue
            C['initial' if i==0 else ('final' if i==len(ts)-1 else 'medial')]+=1
            lo=max(0,i-3)
            C['pair']+=ts[max(0,i-1):i]==[Y]
            C['triple']+=ts[max(0,i-2):i]==[Y,Y]
            C['pair_after']+=ts[i+1:i+2]==[Y]
            C['triple_after']+=ts[i+1:i+3]==[Y,Y]
            C['within3']+=Y in ts[lo:i]+ts[i+1:i+4]
            C['star_before']+=any('★' in word for word in raw[lo:i])
            C['star_after']+=any('★' in word for word in raw[i+1:i+4])
    pub=target[Y]['patterns']
    assert all(C[k]==v for k,v in pub['position_dist'].items())
    assert C['pair']==pub['words_before'][Y]==C['pair_after']==pub['words_after'][Y]
    assert C['triple']==pub['bigrams_before'][Y+' '+Y]==C['triple_after']==pub['bigrams_after'][Y+' '+Y]
    for p,q in [('repetitions','within3'),('star_before_count','star_before'),('star_after_count','star_after')]:
        if p in pub:assert C[q]==pub[p]
    out={'n_with_headers':len(w),'top_counts':top,'ytedy_percentage':top[Y]/len(w)*100,
         'positions_and_overlapping_windows':dict(C),'recorded_images':{},'f115r_examples':{}}
    allbody=[]; body0=[]
    for i,(face,page) in enumerate(zip(FACES,pages)):
        assert 'Raw Voynichese text extracted by Claude Vision API' in page
        pid=re.search(r'Image ID: *(\d+)',page)[1]
        assert int(pid)==1006264+i
        text=page.split('=== TEXT (line by line) ===')[1].split('=======')[0]
        body0.extend(filter(bool,words(text)))
        rows=[list(filter(bool,words(re.sub(r'\[.*?\]','',s)))) for s in text.splitlines()]
        rows=list(filter(bool,rows))
        p=[w for r in rows for w in r]
        allbody.extend(p)
        out['recorded_images'][face]={'image':pid,'nonempty_body_rows':len(rows),'tokens':len(p),
            'ytedy':p.count(Y),'max_inline_run':max(streak(r) for r in rows)}
        if face=='f115r':
            out['f115r_examples']={'body_row_'+str(ix+1):measures(rows[ix]) for ix in [0,5,-1]}
            out['f115r_examples']['body_row_last']=out['f115r_examples'].pop('body_row_0')
            out['f115r_ytedy_distribution_by_row']=dict(Counter(r.count(Y) for r in rows))
            out['f115r_term_counts']={t:p.count(t) for t in TERMS}
            out['f115r_phrases_flattened']={k:phrase_count(p,v) for k,v in PHRASES.items()}
            out['f115r_phrases_bare_letters']={k:subcount(''.join(p),v.replace(' ','')) for k,v in PHRASES.items()}
            tr=(D/'PAGES_115r_115v_COMPLETE_TRANSLATION.md').read_text(encoding='utf8')
            lines=re.findall(r'\*\*Voynichese:\*\*\s*'+'```'+r'\s*([^\n]+)',tr)
            out['translation_examples_match_first_last']=[words(lines[0])==rows[0],words(lines[1])==rows[-1]]
            out['translation_last_example_omits_opening_Y']=(rows[-1][0]==Y and words(lines[1])==rows[-1][1:])
    out['body_with_bracket_notes']={'total':len(body0),'ytedy':body0.count(Y)}
    out['body_no_bracket_notes']={'total':len(allbody),'ytedy':allbody.count(Y),'yt_prefix':sum(t.startswith('yt') for t in allbody),
        'yt_prefix_types':len(set(t for t in allbody if t.startswith('yt'))),'table_words':{t:allbody.count(t) for t in MORPHS},
        'table_substrings_in_words':{t:sum(subcount(w,t) for w in allbody) for t in MORPHS}}
    return out


def read_edition(name,version=None):
    """Leave ambiguous fields intact. Do not choose [alt:alt], C-H ligatures or @ codes."""
    records=defaultdict(list)
    for row in (D/name).read_bytes().decode('latin-1').splitlines():
        if not row.startswith('<') or '.' not in row.split('>',1)[0]:continue
        m=re.fullmatch(r'<([^.>]+)\.([^,>]+),([^;>]+)(?:;([^>]+))?>\s*(.+)',row)
        assert m, row
        f,n,kind,hand,s=m.groups()
        if hand!=version:continue
        s=re.sub(r'<(?:![^>]*|%|\$|@[^>]*)>','',s.strip()).strip()
        if hand:s=s.replace('!','')
        s=s.replace('<->','|').replace('<~>','|')
        assert '<' not in s and not re.search(r'\s',s)
        records[f].append((f+'.'+n,kind,s))
    return records
def strict(s):
    # Reject a full dot field if it contains a comma, figure or other ambiguity.
    return [t if re.fullmatch('[a-z]+',t) else '#' for t in s.split('.')]
def plain(s):
    return s.replace('.','').replace(',','').replace('|','')
def y_stats(sets):
    locs=[rec for r in sets.values() for rec in r]
    W=[t for _,_,s in locs for t in strict(s) if t!='#']
    bare=[plain(s) for _,_,s in locs]
    summary={'faces':len(sets),'loci':len(locs),
      'certain_dot_fields':len(W),'yt_prefix':sum(t.startswith('yt') for t in W),
      'yt_prefix_types':len(set(t for t in W if t.startswith('yt'))),
      'strict_exact':W.count(Y),
      'raw_substring':sum(subcount(s,Y) for _,_,s in locs),
      'joined_locus':sum(subcount(s,Y) for s in bare),
      'joined_panel':sum(subcount(''.join(plain(s) for _,_,s in lines),Y) for lines in sets.values()),
      'strict_loci':[idx for idx,_,s in locs if Y in strict(s)],
      'joined_locus_diagnostic':[idx for idx,_,s in locs if Y in plain(s)],
      'joined_o_y_eplus':sum(len(re.findall('(?=[oy]te+dy)',t)) for t in bare),
      't':sum(s.count('t') for s in bare),
      'kfpt':sum(sum(s.count(v) for v in 'kfpt') for s in bare),
      'doubt_counts':{c:sum(t.count(c) for t in bare) for c in '?@*[{'},
      'lowercase_EVA_characters':sum(len(re.findall('[a-z]',s)) for s in bare),
      'max_t_single_locus':max((s.count('t') for s in bare),default=None),
      'max_in_line_exact_run':max((streak(strict(s)) for _,_,s in locs),default=None),
      'max_tall_one_locus':max((sum(s.count(c) for c in 'kfpt') for s in bare),default=None)}
    return summary
def whole(sets):
    words=[w for rs in sets.values() for idx,kind,s in rs for w in strict(s) if w!='#']
    return {t:{'exact':words.count(t),'anywhere_in_certain_fields':sum(subcount(w,t) for w in words),
               'anywhere_in_raw':sum(subcount(s,t) for recs in sets.values() for _,_,s in recs),
               'joined_locus':sum(subcount(plain(s),t) for recs in sets.values() for _,_,s in recs),
               'joined_panel':sum(subcount(''.join(plain(s) for _,_,s in part),t) for part in sets.values())}
            for t in TERMS}
def phrases(sets):
    out={}
    for label,t in PHRASES.items():
        out[label]={'within_locus':[idx for rows in sets.values() for idx,_,s in rows if phrase_count(strict(s),t)],
          'across_rows':[f for f,rows in sets.items() if phrase_count([w for _,_,s in rows for w in strict(s)],t)],
          'across_rows_joined':[f for f,rows in sets.items() if t.replace(' ','') in ''.join(plain(s) for _,_,s in rows)]}
    return out
def chain(sets):
    ans={}
    for f,(target,role) in WANTED.items():
        if f not in sets:ans[f]=None;continue
        roles=[r for r in sets[f] if r[1][1:2]==role]
        ans[f]={'expected':target,'locus_type':role,'n_roles':len(roles),
        'role_exact':[idx for idx,k,s in roles if target in strict(s)],
        'role_joined':[idx for idx,k,s in roles if target in plain(s)],
        'role_subsequence':[idx for idx,k,s in roles if subseq(s,target)],
        'whole_panel_substrings':{t:subcount(''.join(plain(s) for _,_,s in sets[f]),t)
                                  for t in 'sandara sandar sand ambor tosang ytedy'.split()}}
    return ans
def trial(sets):
    answer={'all':y_stats(sets),'author_faces':y_stats({f:sets[f] for f in FACES if f in sets}),
            'first_115r':y_stats({f:sets[f] for f in ['f115r'] if f in sets}),
            'whole_corpus':whole(sets),'phrases':phrases(sets),'chain':chain(sets),'line_check':{}}
    for f in FACES:
        records=sets.get(f,[])
        vals=y_stats({f:records})
        answer.setdefault('faces',{})[f]={k:vals[k] for k in
                               ('loci','certain_dot_fields','strict_exact','raw_substring','joined_locus','t','kfpt')}
    ids={'f26r.2','f104v.23','f104v.22','f105v.1','f102r1.1','f102r1.2','f102r2.1','f115r.1','f115r.6'}
    for recs in sets.values():
        for idx,kind,s in recs:
            if idx not in ids|{'f81v.13','f84r.32','f108v.41','f113r.45','f115v.7','f116r.20'}: continue
            item={'locus_type':kind,'IVTFF_payload_clean':s}
            if idx=='f104v.23':
                item['nonadjacent_sandar_subsequence']=subseq(s,'sandar')
                item['contains_dairar']='dairar' in strict(s)
            if idx.startswith('f115r.'):
                item.update(t=s.count('t'),kfpt=sum(s.count(v) for v in 'kfpt'))
            answer['line_check'][idx]=item
    answer['missing_author_faces']=[f for f in FACES if not sets.get(f)]
    answer['author_faces_present_no_loci']=[f for f in FACES if f in sets and not sets[f]]
    return answer
editions={n:(n+'.txt',None) for n in ['ZL3b-n','IT2a-n','RF1b-e','RF1b-er','VT0e-n']}
editions.update({'LSI-'+k:('LSI_ivtff_0d.txt',k) for k in 'HF'})
if __name__=='__main__':
    print(json.dumps({'raw':auth(),'editions':{name:trial(read_edition(*pair)) for name,pair in editions.items()}},
        sort_keys=True,indent=2,ensure_ascii=False))
