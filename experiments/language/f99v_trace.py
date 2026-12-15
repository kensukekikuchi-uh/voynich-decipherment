"""Re-check the f99v.31 / f99v.34 sequence, and quantify position and selection effects.
No stemming or historical expansion. No new claimed discovery: prior work in README-ja.md.
"""
from local_rows import *
OTHER={'GC2a-n':'b09570cb6c993bc2d87134d115e60a978650a8a6495483ddbb1f6005a586096f',
       'VT0e-n':'e13ba5e073cae54722bc095db8eb9a1aa9c7105f45a70f66a0aad236077f2426'}
def stream(t):
    target='8oe7ap' if t=='GC2a-n' else 'doldam'
    DIGEST.update(OTHER)
    text=data(t);records=[];hits=[];loose=[];rawhits=[]
    for line in text:
        if not line.startswith('<'):continue
        h,raw=line[1:].split('>',1)
        if '.' not in h:continue
        locus,role=h.split(',')
        b=re.sub(r'<[^>]*>','',raw.strip())
        # Mark unresolved positions rather than dropping illegibles. First choice of a reading.
        s=re.sub(r'\[([^]:]*):[^]]*\]',r'\1',b)
        s=re.sub("[{},.'\\s]+",'',s)
        if target in s:
            hits.extend([locus]*s.count(target))
            rawhits.append([locus,role,b[-13:]])
        if re.search('[78]oe[78]ap' if t=='GC2a-n' else target,s):loose.append(locus)
        records.append((locus,role,s))
    assert hits==['f99v.31','f99v.34']
    return {'target':target,'lines':len(records),'within_locus_hits':hits,'including_line_breaks':''.join(z[2] for z in records).count(target),
        'includes_7_8_equivalents':loose if t=='GC2a-n' else None,'contexts_end':rawhits}
def endings(t):
    m,loc,p,labels=corpus(t)
    counts=defaultdict(Counter)
    for (pg,i),(r,ws,raw) in loc.items():
        if not r.startswith('P'):continue
        for j,w in enumerate(ws):
            counts['last_usable' if j==len(ws)-1 else 'other_usable'][w[-1]]+=1
        # Stricter test: use raw position, no words on a damaged line later treated as final.
        b=re.sub(r'<[^>]*>','',raw.replace('<->','.')).replace('{','').replace('}','').replace("'",'').replace(',','')
        allw=b.split('.')
        for j,w in enumerate(allw):
            if not re.fullmatch('[a-z]+',w):continue
            counts['last_unambiguous' if j==len(allw)-1 else 'other_unambiguous'][w[-1]]+=1
    rows=row_data(t)
    for pg,ri,ls,ws,q,b in rows:
        words=[w for _,r,w in ls if r=='Lf' and w]
        for j,w in enumerate(words):
            counts['group_last_Lf' if j==len(words)-1 else 'group_other_Lf'][w[-1]]+=1
    return {k:{'n':sum(v.values()),'m':v['m'],'fraction':v['m']/sum(v.values())} for k,v in counts.items()}
def assess(t):
    a=row_data(t);n=len(a);m,loc,para,labels=corpus(t)
    # Two tests: literal accepted word, and literal fixed sequence regardless of word divisions.
    # Count hits once per label even when the paragraph has multiple occurrences.
    # p-values are within the family of counts FOR THE EVALUATED PANELS, not for individual words.
    text=[]
    for (pg,i),(r,ws,raw) in loc.items():
        b=re.sub(r'<[^>]*>','',raw)
        b=re.sub(r'\[([^]:]*):[^]]*\]',r'\1',b)
        text.append((pg,i,re.sub("[{},.'\\s]+",'',b)))
    col=['word','sequence','rare_sequence','long_sequence','end_to_end','max_label_length','same_end_word']
    x=np.zeros((n,n,len(col)));hits=[]
    for i,(p,ri,ls,ws,q,b) in enumerate(a):
        lfs=[(k,w) for k,r,w in ls if r=='Lf' and w]
        for j,(p2,rj,_,W,_,(c,d)) in enumerate(a):
            if p!=p2:continue
            for u,(k,w) in enumerate(lfs):
                where=[(p0,ii,s) for p0,ii,s in text if p0==p2 and c<=ii<=d and w in s]
                rare=(sum(s.count(w) for _,_,s in text)==2)
                end=any(s.endswith(w) for _,_,s in where)
                longest=u==len(lfs)-1
                if where:hits.append([p,ri,k,w,rj,';'.join(str(v[1]) for v in where),int(i==j),int(w in W),int(rare),int(longest and end)])
                x[i,j,0]+=w in W;x[i,j,1]+=bool(where)
                x[i,j,2]+=bool(where) and rare;x[i,j,3]+=bool(where) and len(pack(w))>=6
                x[i,j,4]+=longest and end
                if where:x[i,j,5]=max(x[i,j,5],len(pack(w)))
                x[i,j,6]+=longest and w in W and end
    with open(ROOT/(t+'-literal.csv'),'w',encoding='utf-8-sig') as f:
        c=csv.writer(f);c.writerow(['panel','group','label_locus','label_string','paragraph','line_numbers','own_paragraph','whole_word','only_two_occurrences','both_ends']);c.writerows(hits)
    return permute(x,[z[0] for z in a],col,seed=408024,nsim=49999)
if __name__=='__main__':
    versions=list(DIGEST)
    result={'independent_schemes_not_independent_manuscripts':{t:stream(t) for t in versions+list(OTHER)},
        'position':{t:endings(t) for t in versions},'comparison':{t:assess(t) for t in versions}}
    print(json.dumps(result,indent=2));json.dump(result,open(ROOT/'f99v_trace.json','w'),indent=2)
