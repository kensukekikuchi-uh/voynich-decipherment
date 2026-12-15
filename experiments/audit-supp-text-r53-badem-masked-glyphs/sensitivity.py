#!/usr/bin/env python3
"""R53 independent literal loci, old variants, and context/form baselines. No semantic completion."""
from pathlib import Path
import re,sys,json
from hashlib import sha256,sha1
from collections import Counter
from lxml import html

INPUTS={'badem-v3.html':'96013a047ac523f238020d0a16302e89a01822b012e2ad520dad9535faa169d4',
        'IT2a-n.txt':'7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5',
        'ZL3b-n.txt':'bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc',
        'RF1b-er.txt':'eb857a1f353b18983fbc25b954e1bbce227a26d99cefabfda9206ff9b57644d2',
        'VT0e-n.txt':'e13ba5e073cae54722bc095db8eb9a1aa9c7105f45a70f66a0aad236077f2426',
        'IT_ivtff_1a.txt':'db624a731114f26854bbfe3a59d40827fa8911be46d086b6c558d99e557241ee',
        'ZL_ivtff_2b.txt':'c7ffff9e1f3ecbec174e234c04f056b2bec14f8d722726c456f108e2c7060db5',
        'interlinear16e6.evt':'309e717d0dcc13115eace006eb40ece6c0ac89faab48f1569dcb9732d26b02f0',
        'LSI_ivtff_0d.txt':'3f3f2af18cde10efe75c582f49b07b651c3397022fcbfa5854fecc424c121afa'}
IT=('IT2a-n.txt','ZL3b-n.txt','RF1b-er.txt','VT0e-n.txt')
A=re.compile(r'[a-z]+\Z')
MODERN=re.compile(r'^<(f\d+[rv]\d*)\.(\d+),([@+*=])P0>')
ANGLE=re.compile(r'<[^<>]+>')
EXCLUDE={'f39r','f39v','f43r','f43v'}
S=(('f43r',3,8,'olor','ytch?y','kaiin','ytchdy'),('f43r',5,2,'ykor','ch?dy','shekody','chedy'))

def split_modern(s):
    # preserve drawing interruptions as separators; don't join over drawings, alternate spellings, or unknown characters
    u=ANGLE.sub(lambda m:'.#.' if m[0]=='<->' or m[0].lower().startswith('<!plant') else '',s.strip())
    return tuple(w for w in u.split('.') if w)

def study_part(s,name,next_heading):
    s=s.split(name,1)[1].split(next_heading,1)[0]
    groups={}
    for l in s.splitlines():
        m=re.match(r'^\s*\[L\.(\d+)\]\s+([a-z?.]+)',l)
        if m:groups[int(m[1])]=tuple(m[2].split('.'))
    assert list(groups)==[1,2,3,4,5]
    return groups

def source(X):
    D=html.fromstring(X,parser=html.HTMLParser(encoding='utf-8'))
    q=[o.text_content() for o in D.xpath('//div[contains(concat(" ",normalize-space(@class)," ")," plain ")]') if 'Original EVA Transcription' in o.text_content()]
    assert len(q)==1 and 'Version: 3' in q[0] and 'November 6, 2026' in q[0]
    s=q[0]
    old=study_part(s,'Original EVA Transcription (Folio 39r, Paragraph 1)','Masked Test Sequence')
    mask=study_part(s,'Masked Test Sequence with Five Representative Gaps (?)','How the Reconstruction Works')
    out=[]
    for i,ref in old.items():
        assert len(mask[i])==len(ref)
        for n,(a,b) in enumerate(zip(ref,mask[i]),1):
            if a==b:continue
            assert b.count('?')==1 and re.fullmatch(re.escape(b).replace(r'\?','[a-z]'),a)
            out.append(('f39r',i,n,ref[n-2] if n>1 else None,b,ref[n] if n<len(ref) else None,a))
    assert len(out)==5
    part=s.split('Practical Application to Real Parchment Defects',1)[1].split('The Primacy of Mechanics and Explicit Overall Falsification',1)[0]
    for fol,i,n,l,b,r,a in S:
        assert re.search(re.escape(f'(<{fol}.{i}>)')+r'[^\n]+?'+re.escape(f'{l} . {b} . {r}'),part)
        assert re.search(r'→\s*'+re.escape(a)+r'(?=[, )])',part)
    return old,out

def trans(X):
    d={}
    for l in X.decode('latin-1').splitlines():
        m=MODERN.match(l)
        if m:
            k=(m[1],int(m[2]));assert k not in d
            d[k]=(m[3],split_modern(l[m.end():]))
    return d

def hist(X,old):
    q={}
    for line in X.decode('latin-1').splitlines():
        m=re.match(r'^<f43r\.P\.([35]);([A-Z])>\s*' if old else r'^<f43r\.([35]),\+P0;([A-Z])>\s*',line)
        if not m:continue
        tail=line[m.end():].strip().rstrip('-=')
        tail=ANGLE.sub('',tail)
        words=[k.replace('!','') for k in re.split('[.,]',tail) if k]
        if m[1]=='3':
            o=[list((a,w,b)) for a,w,b in zip(words,words[1:],words[2:]) if a.endswith('olor') and b=='kaiin']
            assert len(o)==1; trip=o[0]
        else:trip=words[:3]
        ref=S[0 if m[1]=='3' else 1]; l,b,r,a=ref[3:]
        q.setdefault(m[1],{})[m[2]]={'literal_triple':trip,'center_matches_author':trip[1]==a,
            'complete_left_center_right_matches_author':trip==[l,a,r],
            'position_has_old_uncertainty_marker':('*' if old else '?') in trip[1]}
    return q

def freq(d,cases,equals,span):
    rows=[(f,i,t) for (f,i),(st,t) in d.items() if f not in EXCLUDE and (equals or st!='=')]
    F=Counter(w for f,i,ws in rows for w in ws if A.fullmatch(w))
    out=[]
    for f,n,k,a,m,b,g in cases:
        pat=re.compile(re.escape(m).replace(r'\?',span)+r'\Z')
        viable=[w for w in F if pat.fullmatch(w)]
        plain=[(w,F[w]) for w in viable if F[w]==max(F[v] for v in viable)] if viable else []
        cx=Counter();cl=Counter();cr=Counter()
        for f2,i,ws in rows:
            for t,w in enumerate(ws):
                if not A.fullmatch(w) or not pat.fullmatch(w):continue
                aa=ws[t-1] if t>0 else None;bb=ws[t+1] if t+1<len(ws) else None
                if a is not None and a==aa:cl[w]+=1
                if b is not None and b==bb:cr[w]+=1
                if a is not None and b is not None and a==aa and b==bb:cx[w]+=1
        out.append({'source_position':[f,n,k],'printed_mask':m,'printed_target':g,'accepted_shape_types':len(viable),
                    'frequency_of_target':F[g],'frequency_winners':dict(sorted(plain)),
                    'strict_dot_neighbors_in_other_folios':{
                       'two_sided_available_at_source':a is not None and b is not None,
                       'same_left_candidate_count':sum(cl.values()),'same_right_candidate_count':sum(cr.values()),
                       'same_left_and_right':dict(sorted(cx.items())) if a is not None and b is not None else None}})
    return {'unambiguous_ascii_token_count':sum(F.values()),'eligible_rows':len(rows),'cases':out}

def main():
    P=Path(sys.argv[1]); D={k:(P/k).read_bytes() for k in INPUTS}
    for k,b in D.items():assert sha256(b).hexdigest()==INPUTS[k],k
    orig,masks=source(D['badem-v3.html']); cases=masks+list(S)
    x={}
    for nm in INPUTS:
        if nm in ('badem-v3.html','interlinear16e6.evt','LSI_ivtff_0d.txt'):continue
        d=trans(D[nm]);eq=[(f,n) for (f,n),(st,t) in d.items() if st=='=']
        row39={i:d[('f39r',i)][1] for i in range(1,6)}
        g={'f39r_exact_unmasked_lines':[i for i,w in orig.items() if w==row39[i]],
           'target_triplets_f43r':{str(i):d[(f,i)][1][k-2:k+1] for f,i,k,a,m,b,t in S},
           'n_equal_paragraph_style_rows_total':len(eq),'n_equal_paragraph_style_rows_other_folios':sum(f not in EXCLUDE for f,n in eq)}
        if nm in IT:
            g.update(measured_original_row_scope=freq(d,cases,False,r'[a-z]'),
                     same_rule_adding_equal_p0=freq(d,cases,True,r'[a-z]'),
                     alternative_allow_zero_to_two_codepoints=freq(d,cases,True,r'[a-z]{0,2}'))
        x[nm]=g
    EVT=D['interlinear16e6.evt']
    o={'f39r_input_row_digest':sha256(('\n'.join('.'.join(w) for w in orig.values())+'\n').encode()).hexdigest(),
       'f39r_artificial_locations_masks_and_known_targets':[[f,i,k,m,a] for f,i,k,l,m,r,a in masks],
       'same_image_transcribers_not_independent_manuscript_witnesses':x,
       'old_format':hist(EVT,True),'derived_old_IVTFF_conversion':hist(D['LSI_ivtff_0d.txt'],False),
       'public_EVT_copy_SHA1_git_blob':sha1(b'blob '+str(len(EVT)).encode()+b'\0'+EVT).hexdigest()}
    print(json.dumps(o,indent=1,ensure_ascii=False))
if __name__=='__main__':main()
