"""R60: a six-word author's alignment, not a translation. Offline, Python 3.12."""
import os,re,hashlib,json,gzip,itertools,unicodedata,html
from collections import defaultdict,Counter
from functools import lru_cache
from pathlib import Path
inputs=Path(os.environ.get('VOY_MARG_DATA','inputs'))
src=json.loads(Path('sources.json').read_text())
digest=lambda b:hashlib.sha256(b).hexdigest()
assert digest(Path('PLAN.md').read_bytes())=='13a73e2c9be9e7e362df0160acc82a91f47715b15ea83a6c3fcdc65665b06bdb'
def get(k):
    b=(inputs/k).read_bytes()
    assert digest(b)==src[k]['sha256'],k
    return b
def rows(k):
    return get(k).decode('latin1').splitlines()
def mac(s):
    return ''.join(c for c in unicodedata.normalize('NFD',s.lower()) if not unicodedata.combining(c))
def norm(s):
    return mac(s).replace('h','').replace('j','i')
latin='Adparāre fervidus pātratitāre salī opportūnō pisellō'.split()
la=list(map(mac,latin))
w='kshar shoky opcheear ofadain opsheolaiin opydaiin'.split()
def samples():
    a=defaultdict(dict)
    for r in gzip.decompress(get('text16e6.evt.gz')).decode('latin-1').splitlines():
        m=re.fullmatch(r'<f58r\.P\.(\d+);(.)>\s*(.*)',r)
        if m:
            x,e,body=m.groups();a[e][int(x)]=body
    b={}
    for k,v in src.items():
        if v['kind']=='ivtff':
            b[k]={int(m[1]):m[2] for r in rows(k) if (m:=re.fullmatch(r'<f58r\.(\d+),.P0>\s*(.*)',r))}
    assert set(a)==set('HF')
    for e,record in {**a,**b}.items():
        if e in a:
            marks=[1]+[q+1 for q,x in record.items() if q+1 in record and x.endswith('=')]
            stars=[q for q,x in record.items() if re.match(r'\{\d+pt star\}',x)]
            clean=re.sub('[!%]','',re.sub(r'^\{[^}]+\}','',record[26])).rstrip('-=')
        else:
            marks=[q for q,x in record.items() if '<%>' in x]
            stars=[]
            clean=record[26].replace('<%>','')
        if marks:assert marks[:3]==[1,16,26],(e,marks)
        assert not set(clean)&set('<> \t')
        p=re.split('[.,]',clean)[:6]
        d=clean.split('.')[:6]
        yield e,{'paragraph_encoding':marks,'star_encoding':stars,'first_six':p,
                'equal_dot_only':p==d,'same_joined':''.join(p)==''.join(w),'first_six_complete':len(p)==6,
                'matched':[i+1 for i,(a1,b1) in enumerate(zip(p,w)) if a1==b1],
                'next_word':re.split('[.,]',clean)[6]}
# A necessary string projection. Gap vowels may be omitted anywhere except inside
# a doubled letter or the explicit compound. The αo / duration condition is relaxed.
def pattern(x,mode='visible'):
    # No ambiguity from segmentation on the current input: ch, sh, aiin, ain longest.
    req=mode=='visible'
    g='[aeio]*'
    D={'k':'[dt]','p':'[fp]','f':'s{1,2}','d':'l{1,2}','e':'[ct]',
       'a':'a' if req else '','r':'r{1,2}','o':'[vbuy]','l':'[mn]',
       'aiin':'o' if req else '','ain':'i' if req else '',
       'ch':'[gcxtkq]'+g+'r{1,2}',
       'sh':'[fp]'+('[aeio]+' if req else g)+'r{1,2}'}
    seq=[]
    while x:
        h=next((y for y in ('sh','ch','aiin','ain') if x.startswith(y)),x[0])
        x=x[len(h):]
        if h=='y':
            seq.append('s{1,2}' if x else ('[aeiou]s{1,2}' if req else 'u?s{1,2}'))
        elif h in D:
            if D[h]:seq.append(D[h])
        else:return None
    return re.compile(g+g.join(seq)+g)
def tests(text,escape=True,mode='visible'):
    p=[pattern(x[1:] if i>=2 and x.startswith('o') and escape else x,mode) for i,x in enumerate(text)]
    return p
def align(text,escape=True,mode='visible'):
    p=tests(text,escape,mode)
    c=[[j+1 for j,y in enumerate(la) if r is not None and r.fullmatch(norm(y))] for r in p]
    diag=[j in z for j,z in enumerate(c,1)]
    scores=Counter(sum(y in z for y,z in zip(order,c)) for order in itertools.permutations(range(1,7)))
    return {'unmapped':[i+1 for i,z in enumerate(p) if not z],
            'available':c,'diag':[i+1 for i,x in enumerate(diag) if x],
            'longest':max((len(list(t)) for k,t in itertools.groupby(diag) if k),default=0),
            'alignment_counts_out_of_720':dict(sorted(scores.items()))}
def position(text):
    return {'honor_marks_at_3_to_6':align(text),'read_all_o':align(text,False),
            'honor_marks_ignore_vowels':align(text,True,'consonant')}
P=tests(w)
assert all(b.fullmatch(norm(y)) for b,y in zip(P,la))
@lru_cache(maxsize=200000)
def matches(t):
    return tuple(i for i,b in enumerate(P) if b.fullmatch(t))
def variable_names():
    m=dict(samples())
    return {'witnesses':m,'test_of_publication':position(w),
            'test_by_transcription':{k:position(v['first_six']) for k,v in m.items()}}

def records(lines):
    for lnum,l in enumerate(lines,1):
        tags=l[76:100].split()
        if not tags or tags[0] not in ('N','ADJ','V'):continue
        stems=[l[i:i+19].strip().lower() for i in range(0,76,19)]
        yield lnum,stems,tags
def suffixes(lines):
    # All verb→verb rules and noun→noun ell. Structural reachability only.
    for n,l in enumerate(lines,1):
        if not l.startswith('SUFFIX '):continue
        s=l.split()[1]
        k=lines[n].split()
        if not ((k[0]=='V' and k[2]=='V') or (k[0]=='N' and s=='ell' and k[2]=='N')):continue
        assert len(l.split())==2
        yield n,s,k[0],int(k[1]),k[2:-1],int(k[-1])
def endings(lines):
    val=[]
    for n,l in enumerate(lines,1):
        k=l.split('--')[0].split()
        if not k or k[0] not in ('N','V','ADJ'):continue
        p={'N':6,'ADJ':7,'V':8}[k[0]]
        e=k[p+2] if int(k[p+1]) else ''
        if len(e)!=int(k[p+1]):
            # Nov 2016 non-target entry, N 2 7 GEN, length 2 conflicting with 'yos'.
            assert n==242 and k[:3]==['N','2','7'] and e=='yos'
            continue
        val.append((n,k[:p],int(k[p]),e.lower()))
    return val
def declension(tags,ending):
    pos,a,b,g=tags[:4]
    if ending[0]!=pos or ending[1] not in ('0',a) or ending[2] not in ('0',b):return False
    if pos=='N':return ending[5] in (g,'X') or (ending[5]=='C' and g!='N')
    if pos=='ADJ':return g=='X' or ending[6] in (g,'X')
    return True
def target_accepts(tk,ek):
    return tk==ek or ek==0 or (tk==0 and ek in [1,2])
def lexical(kd='m38whitaker.txt',ki='m38inflect.txt',ks='m60whiadd',restricted=False):
    inf=endings(rows(ki))
    suf=list(suffixes(rows(ks)))
    @lru_cache(None)
    def rules(tags):
        return tuple(q for q in inf if declension(tags,q[1]))
    nroots=Counter()
    ninst=Counter()
    seen=defaultdict(list)
    candidates={tag:[set() for _ in la] for tag in ('regular','extra_allowed','extra_join_only')}
    def put(category,form,tag):
        ninst[category]+=1
        if form in la:
            seen[form].append((category,tag))
        if not restricted:
            for i in matches(norm(form)):
                candidates[category][i].add(form)
    for n,stems,tags in records(rows(kd)):
        pos=tags[0]
        nroots[pos]+=1
        if restricted and not any(x and any(y.startswith(x) for y in la) for x in stems):continue
        for il,kk,ek,e in rules(tuple(tags[:4])):
            s=stems[ek-1]
            if not s or s=='zzz' or not s.isalpha():continue
            f=s+e
            put('regular',f,[n,il,' '.join(kk)] if f in la else None)
        if tags[1:3]==['9','8']:continue
        for sl,suff,pos0,sk,target,tk in suf:
            if pos0!=pos:continue
            s=stems[sk-1]
            if not s or s=='zzz' or not s.isalpha():continue
            # A noun diminutive inherits the gender of the noun.
            if pos0=='N' and tags[3] not in (target[3],'X','C'):continue
            for il,kk,ek,e in rules(tuple(target[:4])):
                accepted=target_accepts(tk,ek)
                f=s+suff+e
                put('extra_allowed' if accepted else 'extra_join_only',f,
                    [n,sk,s,sl,suff,tk,il,ek,e,' '.join(kk)] if f in la else None)
    def summarize(sets):
        return [{'forms':len(seq),'target_present':x in seq,
                 'other_examples':sorted(seq-{x})[:6]} for x,seq in zip(la,sets)]
    out={'rows':nroots,'published_forms':{t:seen[t] for t in la},
         'tested_suffix_rows':[x[0] for x in suf]}
    if not restricted:
        out.update({'candidate_instances':ninst,'regular':summarize(candidates['regular']),
          'with_allowed':summarize([a|b for a,b in zip(candidates['regular'],candidates['extra_allowed'])]),
          'disregarding_target_key':summarize([a|b|c for a,b,c in zip(*candidates.values())])})
    return out
def ud():
    # Never cross a sentence, or drop an intervening integer-ID token.
    allinfo={}
    most=[]
    for side in ['train','test']:
        ct=[Counter() for _ in la]
        longest=0
        streak=[]
        exact=[0]*6
        total=0
        examples=[]
        for k,a in src.items():
            if a['kind']!='UD' or not k.endswith('-'+side+'.conllu'):continue
            sent=''
            prev=[0]*7
            for line in get(k).decode('utf8').splitlines():
                if not line.strip() or line.startswith('# sent_id'):
                    prev=[0]*7
                    if line.startswith('# sent_id'):sent=line.split('=',1)[1].strip()
                    continue
                cols=line.split('\t')
                if len(cols)!=10 or not cols[0].isdigit():continue
                total+=1
                form=mac(cols[1])
                if form in la:exact[la.index(form)]+=1
                now=[0]*7
                if form.isascii() and form.isalpha():
                    for i in matches(norm(form)):
                        ct[i][form]+=1
                        now[i+1]=prev[i]+1
                        if now[i+1]>longest:longest=now[i+1];examples=[]
                        if now[i+1]==longest and len(examples)<4:
                            examples.append([k,sent,cols[0],i+1,form])
                prev=now
        allinfo[side]={'integer_ids':total,'authored_tokens':exact,
                         'longest_adjacent_ordered_subsequence':longest,
                         'example_endpoints':examples,'at_each_position':[
            {'types':len(c),'tokens':sum(c.values()),'frequent':c.most_common(5)} for c in ct]}
        if side=='train':most=[c.most_common(1)[0][0] if c else None for c in ct]
        else:allinfo[side]['matches_to_train_top']=[c[q] for c,q in zip(ct,most)]
    return allinfo

def ext():
    def web(k):
        return ' '.join(html.unescape(re.sub('<[^>]*>',' ',get(k).decode('latin1'))).lower().split())
    w1=web('m60apis.htm')
    w2=web('m60tlio.htm')
    vt=json.loads(get('m60vat.json'))
    assert vt['sequences'][0]['canvases'][64]['label']=='28r'
    assert vt['sequences'][0]['canvases'][65]['label']=='28v'
    assert 'liber quintus' in vt['structures'][8]['label']
    assert 'vulgariter dicitur piselli' in w2 and '*pisellum' in w2
    return {'online_apicius_v':dict(Counter(re.findall(r'\bpis[a-z]+',w1))),
            'tlio_reconstructed_and_vernacular':True,'manual_witnesses':['PISA','pisum','pisam','pisum']}
def pen():
    # No OCR; two first visual readings, before secret positions were revealed.
    order=['r21.6','v25.1','r26.5','v24.2','v21.3','v21.1','v20.1',
           'v35.2','v20.3','v35.1','r21.3','r26.4','r17.3','r26.6']
    votes=['212221111?1122','2122?111121122']
    expected=[]
    for p in order:
        side=p[0]
        loc,j=map(int,p[1:].split('.'))
        z=set()
        for k,value in src.items():
            if value['kind']!='ivtff':continue
            line,=[x for x in plain[k] if x.startswith(f'<f58{side}.{loc},')]
            whole=re.split('[.,]',line.split()[1].replace('<%>',''))[j-1]
            z.add(len(re.search('a(i+)n$',whole)[1]))
        assert len(z)==1
        expected.append(str(z.pop()))
    def score(v,avoid_p2=False):
        sub=[i for i in range(14) if i!=11 and not (avoid_p2 and i in (0,10,12))]
        return dict(N=len(sub),definite_correct=sum(v[i]==expected[i] for i in sub),
                    indefinite=sum(v[i]=='?' for i in sub),target12=v[11])
    return {'order':order,'four_versions_ending_count':''.join(expected),
            'target_in_F_is_instead':2,'votes':votes,'controls':[score(v) for v in votes],
            'excluding_P2_for_B':score(votes[1],True)}
def source_check():
    report={}
    for epoch,p,io in [('2016','m60his_','support_utils-addons_package.adb'),
                       ('later','m60_','support_utils-addons_package-suffix_entry_io.adb')]:
        z=rows(p+'words_engine-word_package.adb')
        checks=['function "<=" (Left, Right : Stem_Key_Type)','if Right = Left or else Right = 0 then',
                'Pdl_Key := Suffix.Entr.Target_Key;','((Pdl_Key <= Sl (I).IR.Key))',
                '((Pdl_Key = 0)','((Sl (I).IR.Key = 1) or (Sl (I).IR.Key = 2))']
        report[epoch]={q:[i+1 for i,v in enumerate(z) if q in v] for q in checks}
        assert all(report[epoch].values()),report
        assert any('Get (F, P.Target_Key)' in l for l in rows(p+io))
        assert any('Target_Key : Stem_Key_Type' in l for l in rows(p+'support_utils-addons_package.ads'))
    return report
if __name__=='__main__':
    plain={k:rows(k) for k,v in src.items() if v['kind']=='ivtff'}
    out={'latin':latin,'anonymous_clips':pen(),'not_consonantal_vowels':'aeio','transcription_and_patterns':variable_names(),
         'WW_source_lines':source_check(),'external':ext(),
         'WW2016':lexical('m60hisDICTLINE.GEN','m60hisINFLECTS.LAT','m60hisADDONS.LAT',restricted=True),
         'WW':lexical(),'UD':ud()}
    print(json.dumps(out,indent=2,ensure_ascii=False))

