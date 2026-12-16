"""R68. Explicit checks, not a semantic reading model."""
import os,re,hashlib,json,gzip,unicodedata
from collections import defaultdict,Counter
from functools import lru_cache
from pathlib import Path
inputs=Path(os.environ.get('VOY_MARG_DATA','inputs'))
src=json.loads(Path('sources.json').read_text())
digest=lambda b:hashlib.sha256(b).hexdigest()
assert digest(Path('PLAN.md').read_bytes())=='c557a87a3c2cf4b78bd9bddf8eaec35e6856f3cc8d0aef9235240c7e833c5908'
assert digest(Path('CASE.md').read_bytes())=='930965bee428a14b72876e4a4879f419756ed8ecef4eb49b0c12fde663b5ae14'
assert digest(Path('EXTRA.md').read_bytes())=='1d02044dc9428d0dfb809efaf1d1327e59c43df7364778f66f4cedb4746433c3'
def get(k):
    base=Path(os.environ.get("ZOD_DIR",str(inputs))) if src[k]["kind"] in ("positional","image") else inputs
    b=(base/k).read_bytes()
    assert digest(b)==src[k]['sha256'],k
    return b
def rows(k):
    return get(k).decode('latin1').splitlines()
def mac(s):
    return ''.join(c for c in unicodedata.normalize('NFD',s.lower()) if not unicodedata.combining(c))
def norm(s):
    return mac(s).replace('h','').replace('j','i')
g='[aeio]*'
def records(lines):
    for lnum,l in enumerate(lines,1):
        tags=l[76:100].split()
        if not tags or tags[0] not in ('N','ADJ','V'):continue
        stems=[l[i:i+19].strip().lower() for i in range(0,76,19)]
        yield lnum,stems,tags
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


# Surface test deliberately overgenerates, but ALL consonants mandatory.
# Stricter sensitivity: no elided a immediately before [M] (alternatives below);
# terminals -um and -o interpreted as literal case endings, no following vowels.
M='(?:gn|mn|mm|nn|m|n)'
W='[uvbyo]'
unrestricted={'lol':g+M+g+W+g+M+g,'lain':g+M+g+'o'+g}
# [#] cannot end in a before [M] if the rule is read as literal adjacency.
# A closing group of ae is NOT a final a; a(h)e-n- keeps this distinction.
g_preM='(?:[aeio]*[eio])?'
s3={'lol':g_preM+M+g+'um','lain':g_preM+M+g+'o'}
variants={'wide':unrestricted,'no_a_M_case_end':s3,
    'no_doubled_no_a_M_case_end':{k:p.replace(M,'(?:gn|mn|m|n)') for k,p in s3.items()}}
rx={name:{k:re.compile(p) for k,p in pairs.items()} for name,pairs in variants.items()}
targets='aenum ahenum aeno aheno annum anno anum ano navem nivem novem meum meo igneum igneo aegrellam'.split()
def compatible(w):return {name:[k for k,r in pairs.items() if r.fullmatch(norm(w))] for name,pairs in rx.items()}
def lex(kd,ki):
    d=list(records(rows(kd)));ei=endings(rows(ki))
    @lru_cache(None)
    def acc(t):
        return [(n,e,index,end) for n,e,index,end in ei if declension(t,e)]
    val={name:{k:defaultdict(set) for k in pairs} for name,pairs in variants.items()}
    forms=defaultdict(list);heads={}
    for n,s,t in d:
        for sn,e,index,end in acc(tuple(t[:4])):
            if not index or index>4 or s[index-1] in ('','-','zzz'):continue
            w=s[index-1]+end
            if ('n' not in w and 'm' not in w) or not re.fullmatch('[a-z]+',w):continue
            if w in targets:forms[w].append([n,sn,e])
            v=norm(w)
            if re.search('[^aegiomnuvby]',v):continue
            for name,pairs in rx.items():
                for k,r in pairs.items():
                    if r.fullmatch(v):
                        val[name][k][n].add(w);heads[n]=[s[:2],t[:4]]
    out={}
    for name,pairs in val.items():
        both=sorted(pairs['lol'].keys() & pairs['lain'].keys())
        out[name]={'pairs':{n:[heads[n],sorted(pairs['lol'][n]),sorted(pairs['lain'][n])]for n in both}}
        for k,ww in pairs.items():
            out[name][k]={'records':len(ww),'spellings':len({w for words in ww.values() for w in words}),'pos':dict(Counter(heads[n][1][0] for n in ww)),'forms':{n:sorted(w) for n,w in ww.items()}}
    return {'row_count':len(d),'targets':{w:forms[w] for w in targets},'compatibility':out}

def raw(key):
    if key.endswith('.gz'):
        for row in gzip.decompress(get(key)).decode('latin1').splitlines():
            m=re.match(r'<([^;>]+);H>\s+(\S.*)',row)
            if not m:continue
            tag,s=m.groups(); face=tag.split('.')[0]
            s=s.rstrip().split('%')[0].strip()
            s=re.sub(r'-?\{[^}]*\}', '.', s)
            yield (face,tag,tag.split('.')[1],'?','?',False,s.endswith('='),s.replace('!','').rstrip('-='))
    else:
        q=h='?'
        for row in rows(key):
            if re.match(r'<([^,.>]+)>\s+<!',row):
                meta=dict(re.findall(r'\$([A-Z])=([^> ]+)',row))
                q,h=meta.get('Q','?'),meta.get('H','?')
            m=re.match(r'<([^,>.]+\.\d+),.(\w+)>\s*(.*)',row)
            if not m:continue
            tag,kind,s=m.groups()
            face=tag.split('.')[0]
            for hh in re.findall(r'<@H=([^>]+)>',s):h=hh
            s=re.sub('<![^>]*>|<@H=[^>]*>','',s)
            yield (face,tag,kind,q,h,'<%>' in s,'<$>' in s,s.replace('<%>','').replace('<$>','').replace('<->','.').strip())

def tokenize(s,weak):
    return [w for w in (s.replace(',','.') if weak else s).split('.') if w]
def table(items):
    return dict(sorted(Counter(items).items()))
def stats(lines,weak):
    labels=defaultdict(list);v={'lol':[],'lain':[]}
    for f,t,b,q,h,start,end,s in lines:
        words=tokenize(s,weak)
        if b.startswith('L'):
            labels[b].extend(words)
        for i,w in enumerate(words,1):
            if w in v:
                v[w].append([t,b,i,words[i-2] if i>1 else None,words[i] if i<len(words) else None])
    same=sorted({x[0] for x in v['lol']} & {x[0] for x in v['lain']})
    faces=sorted({x[0].split('.')[0] for x in v['lol']} & {x[0].split('.')[0] for x in v['lain']})
    return {'hits':v, 'same_tag':same,'same_face':faces,
        'byclass':{w:table(x[1] for x in values) for w,values in v.items()},
        'label_fields':{b:len(a) for b,a in sorted(labels.items())}}
def hashword(w):return digest(w.encode())
def project(words,signs=False):
    # Maps normalized EVA to likely author substitutes; inverse h remains h.
    for w in words:
        a=w.replace('ch','ee')
        if signs:a=re.sub('sh|s',lambda m:'ese' if m[0]=='sh' else 'z',a)
        yield a
def anchor(lines,h,article):
    index={t:s for f,t,k,q,hand,start,end,s in lines}
    labels=['f83r.W.1','f83r.W.2','f83r.X.32','f83r.X.33','f83r.X.34','f83r.Y.6','f83r.Y.7'] if h else ['f83r.'+str(i) for i in range(45,52)]
    single=['f37r.P.9' if h else 'f37r.9']
    ret={}
    for f,loci in [('f83r',labels),('f37r',single)]:
        wordblocks=[tokenize(index[tag],False) for tag in loci]
        words=sum(wordblocks,[])
        author=article[f]['anchor_sha']
        def differences(data,o):
            vv=list(data)
            # local #3 of f83r and #7 of f37r have @ where printed o is seen.
            starts={'f83r':[3],'f37r':[7]}
            for i in starts[f]:
                if o and len(vv)>=i and vv[i-1].startswith('o'):vv[i-1]='@'+vv[i-1][1:]
            # Do not move words across gaps to improve position. Check collapsed stream separately.
            comp=[i for i in range(1,max(len(vv),len(author))+1) if i>len(vv) or i>len(author) or hashword(vv[i-1])!=author[i-1]]
            return {'n':len(vv),'corresponding_mismatches':comp,
                    'stream_equal':hashword(''.join(vv).replace('@','o'))==article[f]['anchor_joined_at_to_o']}
        counts={'raw':differences(words,False),'ch_ee_at_o':differences(project(words),True),'plus_signs':differences(project(words,True),True)}
        ret[f]={'tags':loci,'blocks':list(map(len,wordblocks)),'positions_lol':[i+1 for i,w in enumerate(words) if w=='lol'],
                'loldaiin':[i+1 for i,w in enumerate(words) if w=='loldaiin'],'comparisons':counts}
    return ret
def runTranscript(key,article):
    lines=list(raw(key))
    return dict(lines=len(lines),strong=stats(lines,False),split=stats(lines,True),anchor=anchor(lines,key.endswith('.gz'),article))

def edgepatterns(lines,h,mode):
    def segment(s):
        if mode=='joined':s=s.replace(',','')
        return tokenize(s,mode=='split')
    selected=[(tag,segment(s)) for f,tag,b,q,hand,start,end,s in lines if b==('P' if h else 'P0')]
    def edge(t):
        return (t[0]=='lol',t[-1]=='lol')
    rows=[(tag,w) for tag,w in selected if 'lol' in w]
    def slots(control):
        # One row contributes one count per strict target occurrence.
        # Duplicated targets use the same conditional expectation times multiplicity.
        total=0;n=0;seen=set();others=other_edges=other_rows=chosen_edges=0;expected_except=0
        for tag,w in rows:
            k=w.count('lol');j=[i for i,v in enumerate(w) if control(v)]
            assert len(j)>=k
            total+=k*sum(i in (0,len(w)-1) for i in j)/len(j)
            n+=len(j)
            jj=[i for i in j if w[i]!='lol']
            if jj:
                other_rows+=1;others+=len(jj);other_edges+=sum(i in (0,len(w)-1) for i in jj)
                chosen_edges+=sum(x=='lol' and i in (0,len(w)-1) for i,x in enumerate(w))
                expected_except+=k*sum(i in (0,len(w)-1) for i in jj)/len(jj)
            seen.update(w[i] for i in j)
        return {'eligible':n,'n_forms':len(seen),'expected_edges':round(total,5),'rows_with_other_options':other_rows,'other_positions':others,'other_edges':other_edges,'observed_in_these_rows':chosen_edges,'expected_excluding_target_in_these_rows':round(expected_except,5)}
    ctrl={'all':lambda v:True,'3latin':lambda v:re.fullmatch('[a-z]{3}',v),'central_o':lambda v:re.fullmatch('[a-z]o[a-z]',v),'outer_l':lambda v:re.fullmatch('l[a-z]l',v)}
    c=Counter();e=Counter()
    for tag,w in selected:
        if not w:continue
        for i,t in enumerate(w):
            if re.fullmatch('[a-z]{3}',t):
                c[t]+=1
                if i in (0,len(w)-1):e[t]+=1
    comp=[k for k in c if c[k]>=c['lol']]
    high=[k for k in comp if e[k]*c['lol']>=e['lol']*c[k]]
    return {'n':c['lol'],'edge':e['lol'],'start':sum(edge(w)[0] for _,w in rows),'end':sum(edge(w)[1] for _,w in rows),'byrow':[[tag,w.index('lol')+1,len(w)] for tag,w in rows],'double':[t for t,w in rows if w.count('lol')>1],
            'controls':{k:slots(control) for k,control in ctrl.items()},'other_3latin_types_at_least_as_frequent':len(comp)-1,
            'at_least_same_fraction_including_lol':{k:[e[k],c[k]] for k in sorted(high)},
            'f80r':{t:w[:2] for t,w in selected if t in ['f80r.'+str(i) for i in (24,27,50,53)]+['f80r.P.'+str(i) for i in (14,17,40,43)]},
            'f116r':{t:w[3:6]for t,w in selected if t in ('f116r.17','f116r.P.17')}}
def zod():
    z=json.loads(get('f72v3.json'))
    boxes=z['words'][23:27]
    import math
    def phi(b):
        a,b,c,d=b
        return round(math.degrees(math.atan2((b+d)/2-1758,(a+c)/2-2293)),2)
    return {r[0]:phi(r[2]) for r in boxes}

def paradigm(kd,ki):
    # Stem ambiguity check AFTER the literal two-form audit. Positive adj only.
    # Ordinary six cases, neuter. No locatives, no assignment of "Voynich" forms to other endings.
    ref={('aen','N'):('2','2','N'),('aen','ADJ'):('1','1','POS'),('me','ADJ'):('1','1','POS')}
    dd=defaultdict(dict);eds=endings(rows(ki))
    for n,s,t in records(rows(kd)):
        if ref.get((s[0],t[0]))!=tuple(t[1:4]) or s[0]!=s[1]: continue
        for row,k,j,e in eds:
            if not declension(t,k) or j not in (1,2):continue
            if k[5] not in ('N','X') or k[3] not in ('NOM','GEN','DAT','ACC','ABL','VOC'):continue
            dd[(k[3],k[4])].setdefault(s[0]+'/'+t[0],{})[e]=[n,row,s[j-1]+e]
    d={}
    for ck,v in sorted(dd.items()):
        if set(v)!= {'aen/N','aen/ADJ','me/ADJ'}:continue
        d[' '.join(ck)]={e:{w:y[e] for w,y in v.items()} for e in sorted(set.intersection(*(set(x)for x in v.values())))}
    assert len(d)==12 and all(d.values())
    return d
def supplement():
    tests={}
    for k,v in src.items():
        if v['kind']=='ivtff' or k.endswith('.evt.gz'):
            data=list(raw(k));tests[k]={mode:edgepatterns(data,k.endswith('.gz'),mode) for mode in ('strong','split','joined')}
    addons=rows('m60hisADDONS.LAT')
    assert all(addons[j-1].strip()=='SUFFIX ell' for j in (723,726,729))
    return {'f72v3_angle':zod(),'edge_exploratory':tests,'ell_noun_derivation':{i:addons[i-1].split() for i in (724,727,730)}}

def articleCheck():
    d=json.loads(Path('article.json').read_text())
    assert [(f,{'lol':v['hits']['lol']}) for f,v in d.items() if 'lol' in v['hits']]==[('f37r',{'lol':[61]}),('f83r',{'lol':[8]})]
    assert d['f37r']['aligned']['61']=='aēnum' and d['f83r']['aligned']['8']=='Aēnum'
    assert not any('lain' in v['hits'] for v in d.values())
    prior=Path('../round65-movemus/ends.json')
    if prior.exists():
        e=json.loads(prior.read_text())
        assert len(d)==len(e)==10 and all(d[k]['sha256']==e[k]['sha256'] for k in d)
    return d
def witnesses():
    for k,v in src.items():
        if v.get('kind') in ('image','photo'):get(k)
    z=json.loads(get('f72v3.json'))
    boxes=[(w[0],w[2],w[3]) for w in z['words'][23:27]]
    locators=['1.118','2.287','7.274','7.279','7.282','7.771','7.801','7.847']
    corpus=rows('m68ovU.htm')
    def last(k):
        ln,= [r for r in corpus if '"lat'+k+'"' in r]
        return re.sub('<[^>]*>','',ln).strip()
    ovid={k:{'words':[w for w in re.findall('[a-z]+',last(k).lower()) if w in targets],
             'line_sha':hashword(last(k))} for k in locators}
    num=rows('m60hisDICTLINE.GEN')[28043]; cardinal=rows('m60hisINFLECTS.LAT')[3123]
    assert num[:19].strip()=='novem' and num[76:90].split()[:3]==['NUM','2','0'] and cardinal.split()[:9]==['NUM','2','0','X','X','X','CARD','1','0']
    return {'f72v3_boxes':boxes,'uva_edition':ovid,'numeral_cardinal_novem':[28044,3124]}
def main():
    a=articleCheck()
    keys=[k for k,v in src.items() if v['kind']=='ivtff' or k.endswith('.evt.gz')]
    full={'extra':supplement(),'transcript':{k:runTranscript(k,a) for k in keys},'form_compatibility':{w:compatible(w) for w in targets},
          'witnesses':witnesses(),'WW':{}}
    for kd,ki in [('m60hisDICTLINE.GEN','m60hisINFLECTS.LAT'),('m38whitaker.txt','m38inflect.txt')]:
        full['WW'][kd]=lex(kd,ki)
        full['WW'][kd]['neuter_cells']=paradigm(kd,ki)
    print(json.dumps(full,ensure_ascii=False,indent=1))
if __name__=='__main__':main()

