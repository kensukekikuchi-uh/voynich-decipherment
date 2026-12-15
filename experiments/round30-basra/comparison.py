"""R30. Literal tests on archived V17 and V20, not a semantic scoring function.
All line numbers here are 1-based. BM numbers index LF, not str.splitlines.
The print snippets are small diagnostics read from the sources in READERS.md.
"""
import re,zipfile,unicodedata,json,collections
from audit import inputs,dbdata,save,src
def norm(w):
    return ''.join(c for c in unicodedata.normalize('NFD',w.lower()) if not unicodedata.combining(c))
def words(text):
    # Do not strip prefixes or concatenate a hyphenated word across boundaries.
    return [t for t in re.findall(r"[^\W_]+(?:-[^\W_]+)*",text)]
def pairs(seq):
    return [(a,b) for a,b in zip(seq,seq[1:]) if a and b]
def cmp(A,B,fn,join=False):
    q=[fn(w) if w and '-' not in w else fn(w.replace('-','')) if join and w else None for w in A]
    t=[fn(w) if w and '-' not in w else fn(w.replace('-','')) if join and w else None for w in B]
    whole=[i+1 for i,w in enumerate(q) if w and w in t]
    inside=[i+1 for i,w in enumerate(q) if w and any(v and w!=v and w in v for v in t)]
    pair=[i+1 for i,(a,b) in enumerate(zip(q,q[1:])) if a and b and (a,b) in pairs(t)]
    return dict(eligible=sum(bool(w) for w in q),size=len(q),target_n=sum(bool(w) for w in t),whole_indices1=whole,proper_substring_indices1=inside,adjacent_pair_start_indices1=pair)
def jsoncheck(z):
    rows=json.loads(z.read('supplementary/BM_FORMULA_MATCHES_V25.json'))
    high=[r for r in rows if r['score']==4]
    counter=collections.Counter
    assert all(r['score']==len(r['hits']) for r in rows)
    k=[r for r in rows if 'sena' in r['hits']]
    s=counter(v for r in k for v in r['bm_text'].split() if 'sena' in v)
    # Isolate just the challenged token. Do not invent a revised scoring policy.
    flags=[bool(re.search(r'\bsena\b',r['bm_text'],re.I)) for r in k]
    return dict(n=len(rows),unique_vms=len(set(r['voynich'] for r in rows)),unique_bm=len(set(r['bm_text'].strip() for r in rows)),
        unique_line_and_trimmed_text=len(set((r['voynich'],r['bm_text'].strip()) for r in rows)),
        score_hist=counter(r['score'] for r in rows),top_n=len(high),
        top_vms_set=sorted(set(r['voynich'] for r in high)),top_source_labels=sorted(set(r['bm_line'] for r in high)),
        top_distinct_bm_except_exterior_spaces=len(set(r['bm_text'].strip() for r in high)),
        sena_in_hits=len(k),sena_whole=sum(flags),sena_start=sum(bool(re.search(r'\bsena',r['bm_text'],re.I)) for r in k),
        sena_in_longer_ocr_tokens=s, score_hist_suppress_only_nonwhole_sena=counter(r['score']-int('sena' in r['hits'] and not re.search(r'\bsena\b',r['bm_text'],re.I)) for r in rows))
def run():
    inputs({'core'})
    z2=zipfile.ZipFile(src/'m30kb2.zip'); z4=zipfile.ZipFile(src/'m30kb4.zip')
    _,R=dbdata(z4,20)
    S=z2.read('references/medical_corpus/bhesajja_manjusa_reocr.txt').decode().split('\n')
    assert len(S)==48979
    A={}
    A['dpd_headwords']={}
    heads={s.partition(',')[0] for s in zipfile.ZipFile(src/'m30dp.zip').read('dpd.txt').decode().splitlines()}
    for w in ['pesāca','pisāca','tiphala','rasa 2','rasa 3']:
        A['dpd_headwords'][w]={'present':w in heads,'normalized':norm(w)}
    assert all(x['present'] for x in A['dpd_headwords'].values())
    nheads={norm(h) for h in heads}
    A['manual_calibration']={w:{'present_raw':w in heads,'present_normalized':norm(w) in nheads,'normalized':norm(w)} for w in ('nāgā','pitubhūtapisācādi','nāga','piśācān','sappīmadhūhittiphalārasena','vilaṅgakakkena')}
    A['lexeme_control']={key:{b:{'literal':key in b,'unmarked':norm(key) in norm(b)} for b in ('pesāca','pisāca','pitubhūtapisācādi','piśācān','nāgā','nāga','sappīmadhūhittiphalārasena','vilaṅgakakkena')} for key in ['pesaca','pisāca','piśāca','nāga','sena','rasa','kakka','ena']}
    tests=[(44808,44810,253,['nāgā',None,'pitubhūtapisācādi'],['f113r.1','f113r.2']),
           (44951,44951,255,['nāga','piśācān'],['f113r.1','f113r.2']),
           (40285,40293,188,['sappīmadhūhittiphalārasena','vilaṅgakakkena',None,'kasāvo',None,'kasāvaṃ'],['f75r.44'])]
    A['windows']={}
    for i,j,p,B,locs in tests:
        assert '\n'.join(S[:i-1]).split('=== VOLUME 2')[-1].count('\f')+1==p
        T=words('\n'.join(S[i-1:j]))
        W=dict(pdf_page1=p,printed_page1=p-11,locs={})
        for loc in locs:
            rr=[r for r in R if r['folio']+'.'+str(r['line_no'])==loc]
            assert rr
            W['locs'][loc]={}
            for col in ['decoded_v17','decoded_v20']:
                Q=[r[col] for r in rr]
                W['locs'][loc][col]={}
                for channel,seq in [('ocr',T),('print_probe',B)]:
                    W['locs'][loc][col][channel]={'literal':cmp(Q,seq,str.lower),'unmarked':cmp(Q,seq,norm),'unmarked_join_hyphen':cmp(Q,seq,norm,True)}
        A['windows'][f'{i}:{j}']=W
    A['laga_to_naga']={
      'rows':sum(r['decoded_v17']=='laga' for r in R),
      'v20_renderings':collections.Counter(r['decoded_v20'] for r in R if r['decoded_v17']=='laga'),
      'naga_sources':collections.Counter(r['decoded_v17'] for r in R if r['decoded_v20']=='naga'),
      'f113r_lkchy':[{'line':t['line_no'],'position1':t['position']+1,'decoded_v17':t['decoded_v17'],'decoded_v20':t['decoded_v20']} for t in R if t['folio']=='f113r' and t['eva']=='lkchy']}
    A['V25_selected_rows_only']=jsoncheck(z4)
    save(A,'comparison')
    for window,w in A['windows'].items():
        for loc,d in w['locs'].items():
            for col,v in d.items():print(window,loc,col,*(k+':'+str(t['unmarked']['whole_indices1'])+'/'+str(t['unmarked']['proper_substring_indices1']) for k,t in v.items()))
    print(A['laga_to_naga'])
    print(A['V25_selected_rows_only'])
if __name__=='__main__':run()
