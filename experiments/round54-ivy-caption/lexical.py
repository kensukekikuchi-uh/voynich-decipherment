#!/usr/bin/env python3
"""Text-only gate and literal IVTFF checks for the fixed f35v/f89r2.4 comparisons."""
import csv, json, re, sys
from collections import Counter
from hashlib import sha256
from pathlib import Path

P=Path(__file__).resolve().parent
CORPUS={'ZL': ('ZL3b-n.txt','bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc'),
 'IT':('IT2a-n.txt','7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5')}
ROWS=re.compile(r'^<(f\d+[rv]\d*|fRos)\.(\d+),.([A-Za-z0-9]{2})>\s*(.*)$')
CLEAN=re.compile(r'^[a-z]+$')
LOCAL=('f89r2.2','f89r2.3','f89r2.4','f89r2.5')
FIXED_ALIGNMENT_WIDTH={'ZL':1,'IT':2}

def digest(p):
    return sha256(p.read_bytes()).hexdigest()

def raw_rows(p):
    out={}
    for line in p.read_text('latin1').splitlines():
        m=ROWS.match(line)
        if not m:continue
        face,j,kind,text=m.groups()
        out[f'{face}.{j}']=(kind,re.sub(r'<![^>]*>|<[%$~]>', '', text))
    return out

def tokens(s):
    return s.split('.')

def local_test(ed, p):
    rows=raw_rows(p)
    relevant={loc:rows[loc] for loc in ('f35v.1',*LOCAL)}
    opcode=rows['f35v.1'][0]
    assert opcode=='P0' and all(rows[l][0]=='Lf' for l in LOCAL)
    open_chunks=tokens(rows['f35v.1'][1])[:FIXED_ALIGNMENT_WIDTH[ed]]
    h=rows['f89r2.4'][1]
    label_chunks=tokens(h)
    starter=open_chunks[0]
    assert all(CLEAN.fullmatch(x) for x in open_chunks+label_chunks)
    target_set={''.join(open_chunks),''.join(label_chunks),*open_chunks,*label_chunks}
    align={}
    for loc in LOCAL:
        units=tokens(relevant[loc][1])
        align[loc]={'label':relevant[loc][1], 'units_literal':units,
          'starter_exact_whole_label':int(units==[starter]),
          'starter_exact_component':int(starter in units),
          'corresponding_front_cluster_ignoring_these_segmentations':int(''.join(units)==''.join(open_chunks))}
    counts={x:{'exact_token':0,'unique_row':0,'exact_labeled_row':0,
        'exact_token_on_f35v':0,'exact_on_other_f89r2_label':0,'occurred_labeled_loci':[]} for x in sorted(target_set)}
    for loc,(tag,text) in rows.items():
        ts=tokens(text)
        for c,info in counts.items():
            count=ts.count(c)
            info['exact_token']+=count
            info['unique_row']+=bool(count)
            info['exact_token_on_f35v']+=(loc.startswith('f35v.') and count)
            if loc.startswith('f89r2.') and tag=='Lf' and loc!='f89r2.4':
                info['exact_on_other_f89r2_label']+=count
            if tag.startswith('L') and ts==[c]:
                info['exact_labeled_row']+=1
                info['occurred_labeled_loci'].append(loc)
    return {'f35v.roles':dict(Counter(kind for loc,(kind,_) in rows.items() if loc.startswith('f35v.'))),
       'f35v.1_type':opcode,'first_group':starter,'initial_graphic_group_alignment_ambiguous':open_chunks,
       'f89r2.4_type':rows['f89r2.4'][0],'f89r2.4_label':h,'target_counts':counts,'location_test':align}

def gate(row):
    if row['A']=='N' or row['W_final']=='N' or row['P']==row['B']=='N':
        return 'not_shown'
    if row['A']==row['W_final']=='Y' and 'Y' in (row['P'],row['B']):
        return 'shown'
    return 'uncertain'

def main():
    paths=dict(zip(CORPUS, map(Path,sys.argv[1:3])))
    doc=list(csv.DictReader((P/'observations.tsv').open(),delimiter='\t'))
    assert len(doc)==11
    gs={r['id']:gate(r) for r in doc}
    for r in doc:
        assert all(r[k] in ('Y','N','?','-') for k in ('A','W_reader1','W_masked','W_final','P','B'))
        assert r['W_final']==(r['W_reader1'] if r['W_masked'] in ('-',r['W_reader1']) else '?')
    ext_counts=Counter(gs[r['id']] for r in doc if r['set']=='external_named')
    foil_counts=Counter(gs[r['id']] for r in doc if r['set']=='external_foil')
    txt={}
    for ed,path in paths.items():
        assert digest(path)==CORPUS[ed][1]
        txt[ed]=local_test(ed,path)
    regs=int(gs['Yale-f35v']==gs['Yale-f89r2-fragment35']=='shown' and
              any(k.startswith('L') for k in txt['ZL']['f35v.roles']))
    print(json.dumps({'motif_gate':gs,'external_named':dict(ext_counts),'external_foil':dict(foil_counts),
             'registered_name_transfer_opportunities':regs,'literal':txt},
             ensure_ascii=False,sort_keys=True,indent=2))

if __name__=='__main__':
    main()
