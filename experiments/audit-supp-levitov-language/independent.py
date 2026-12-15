#!/usr/bin/env python3
"""Independent audit; stats for literal EVA sequences, no assignment of language."""
import hashlib,json,re,sys
from collections import Counter
from pathlib import Path

A,S,T,Y=map(Path,sys.argv[1:5])
hash_file=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
pinned='5e640ee52818b94e834069d72b9302ca60ea5f4cd097266d9cf94fe069dfbb07'
assert hash_file(A/'SHA256SUMS')==pinned
for l in (A/'SHA256SUMS').read_text().splitlines():
    h,f=l.split()
    assert hash_file(A/f)==h,f
source_files={
 'Levitov1987_pdf':S/'levitov-author.pdf',
 'Levitov1987_ocr':S/'levitov-author-ocr.txt',
 'ZL3b':T/'ZL3b-n.txt',
 'IT2a':T/'structure/IT2a-n.txt',
 **{f:Y/(f+'.jpg') for f in ['f81r','f103r','f103v','f104r']}
}
additional={
 'VT0e':(T/'structure/VT0e-n.txt','e13ba5e073cae54722bc095db8eb9a1aa9c7105f45a70f66a0aad236077f2426'),
 'RF1b':(T/'structure/RF1b-e.txt','e7d3238e35743e06c63367a933909ec37b1e2de7ada3a1b449447eafa1918782')
}
checked={}
for item in json.loads((A/'sources.json').read_text()):
    k=item['id']
    if k in source_files:
        assert hash_file(source_files[k])==item['sha256'],k
        checked[k]=item['sha256']
for k,(f,h) in additional.items():
    assert hash_file(f)==h
    checked[k]=h
assert len(checked)==10

def read_ivt(f):
    D={}
    active=None
    for L in f.read_bytes().decode('latin1').splitlines():
        head,delim,body=L.partition('>')
        if delim and head.startswith('<f') and (',' in head):
            loc,tag=head[1:].split(',',1)
            if re.fullmatch(r'f\d+[rv]\d*\.\d+',loc) and re.fullmatch(r'.\w\w',tag):
                k=loc,tag
                assert k not in D,k
                D[k]=body.strip()
                active=k
                continue
        # Extend a literal, explicit continuation. All other lines end the attachment.
        if L.lstrip().startswith('/') and active:
            end=L.lstrip().lstrip('/').lstrip()
            if not end.startswith(('#','<f')):D[active]=D[active].rstrip('/')+end
        else:active=None
    return D

def forms(s,comma,image):
    if image:
        s=s.replace('<->','.').replace('<~>','.')
    s=re.sub(r'<[^>]*>','',s)
    s=re.sub(r'\[[^\]]*\]','?',s)
    s=s.translate(str.maketrans('','','!{}')).lower()
    if comma=='split':s=s.replace(',','.')
    elif comma=='join':s=s.replace(',','')
    return [z for z in s.split('.') if z and all('a'<=c<='z' for c in z)]

def count(L,role,comma,hard):
    W=Counter()
    exact=[]
    for (loc,tag),text in L.items():
        if role=='P0' and not tag.endswith('P0'):continue
        words=forms(text,comma,hard)
        W.update(words)
        if 'eses' in words:exact.append([loc,tag,words.count('eses')])
    return {'denominator':sum(W.values()),'ABAB_ASCII':sum(n for t,n in W.items() if len(t)==4 and t[:2]==t[2:] and t[0]!=t[1]),
            'exact_eses':W['eses'],'exact_loci':exact,'clean_len4':sum(n for t,n in W.items() if len(t)==4)}

ranges={1:(1,4),2:(5,9),7:(22,26),11:(36,38)}
copy_visual={1:[2,0,1,3],2:[3,2,2,3,2],7:[0,0,1,2,0],11:[5,3,2]}
p176_visual={1:[1,1,0,1,0,3],2:[2,1,2,1,1,3,2,0],7:[0,0,0,1,1,1,0],11:[4,2,2,2]}
editions={}
for e,f in {**{k:source_files[k] for k in ('ZL3b','IT2a')},**{k:v[0]for k,v in additional.items()}}.items():
    L=read_ivt(f)
    P={loc:t for (loc,tag),t in L.items() if tag.endswith('P0')}
    assert sum(loc.startswith('f81r.') for loc in P)==31
    assert P['f104r.1'].split('.')[3:6]==['qopchedy','ocphedy','qopchedy']
    ref={f:P[f'{f}.1'].split('.')[:3] for f in ('f103r','f103v','f104r')}
    nums={}
    for n,(a,b) in ranges.items():
        start=P[f'f104r.{a}']
        assert (e not in ('ZL3b','IT2a')) or '<%>' in start
        rows=[re.sub(r'<.*?>','',P[f'f104r.{i}']) for i in range(a,b+1)]
        count_any=[row.count('q') for row in rows]
        prefix_q=[sum(t.startswith('q') for t in re.split('[.,]',row.strip())) for row in rows]
        nums[str(n)]={'q_raw_by_row':count_any,'q_raw_total':sum(count_any),'q_starts_by_row':prefix_q}
    counts={}
    for comma in ['split','hold','join']:
        counts[f'published_style_P0_{comma}']=count(L,'P0',comma,False)
        counts[f'hard_figure_boundaries_P0_{comma}']=count(L,'P0',comma,True)
        counts[f'hard_figure_boundaries_ALL_{comma}']=count(L,'ALL',comma,True)
    editions[e]={'local_given_transcriptions':P['f81r.6'],'possible_face_first3_unnormalized':ref,
      'counts':counts,'recovered_passage_q':nums, 'f104r.1_cluster_only':P['f104r.1'].split('.')[3:6]}
    assert [v['q_raw_total'] for v in nums.values()]==[7,12,3,10]
assert [(editions['ZL3b']['counts'][f'published_style_P0_{m}']['exact_eses'],
         editions['ZL3b']['counts'][f'published_style_P0_{m}']['denominator']) for m in ('split','join')]==[(1,32382),(0,29994)]
assert editions['IT2a']['counts']['published_style_P0_split']['denominator']==32617

txt=source_files['Levitov1987_ocr'].read_text()
raw=txt.split('Transliteration of Lines 1, 2, 7, and 11',1)[1]
raw=raw[raw.index('THVITECH') : raw.index('\n176')]
sections=re.split(r'\n\s*\n',raw.strip())
assert 'Page 103 of the Voynich Manuscript' in txt and 'Page 103 of the Voynich is a starred page' in txt
assert len(sections)==4
ro={}
for n,s in zip(ranges,sections):
    row_values=[t.count('F') for t in s.splitlines()]
    assert row_values==p176_visual[n],(n,row_values)
    assert sum(copy_visual[n])==sum(row_values)
    tokenizing=re.findall("[A-Z]+",s,flags=re.ASCII)
    assert sum(w.startswith('F') for w in tokenizing)==sum(row_values)
    ro[n]={'p170_visual_four_shape_rows':copy_visual[n],'p176_visual_also_OCR_F_rows':row_values,
      'sum_in_each':sum(row_values)}
assert p176_visual[1][0]==1
assert re.search(r'VACH F[A-Z]+ WITEM',sections[0].splitlines()[0])
out={'input_pack_sha256':pinned,'source_hashes':checked,'separate_editions':editions,'printed_copy_and_roman':ro,
     'fixed_primary_unit':'one name candidate; four author-selected blocks on one folio',
     'same_aggregate_not_a_word_alignment':{'original_q_on_4_blocks':32,'copy_and_roman_total_each':31,
           'same_block_totals':3,'tests_of_unselected_meaning':0},
     'ref_corrected_foliation':{'Levitov_printed':'Page 103','original_number_on_visible_f104r':'104',
         'explanation_not_determined':True}}
print(json.dumps(out,ensure_ascii=False,indent=2,sort_keys=True))
