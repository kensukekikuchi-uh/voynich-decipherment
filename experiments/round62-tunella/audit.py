"""R62: image-linked Tunellam aceseam and its second textual locus, not a translation. Offline, Python 3.12."""
import os,re,hashlib,json,gzip,unicodedata,html
from collections import defaultdict,Counter
from functools import lru_cache
from pathlib import Path
inputs=Path(os.environ.get('VOY_MARG_DATA','inputs'))
src=json.loads(Path('sources.json').read_text())
digest=lambda b:hashlib.sha256(b).hexdigest()
assert digest(Path('PLAN.md').read_bytes())=='fb6785ee6ae15228e8071b3af6503adb8eea8e76531a1f0f912cb742127bd6ab'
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
g='[aeio]*'
def pattern(token,consonants=False):
    req=not consonants
    P='[fp]';K='[kqc]';C='[xgc]';X='[gcxtkq]';D='[dt]'
    S='s{1,2}';R='r{1,2}';M='[mn]'
    B='[aeiou]' if req else 'u?'
    d={'k':D,'t':M+g+M,'d':'l{1,2}','l':M,'p':P,'f':S,'r':R,'q':K,'e':'[ct]',
       'x':'(?:z|ss)','o':'[vbuy]','ch':X+g+R,'sh':P+('[aeio]+' if req else g)+R,
       'm':R+B+S,'cth':M+g+M+g+R,'ckh':D+g+R,'cfh':S+g+R,'cph':P+R,
       'cthh':M+g+M+g+C+g+R,'ckhh':D+g+C+g+R,'cfhh':S+g+C+g+R,'cphh':P+g+C+g+R,
       'oin':'u','oi':'u'}
    for t,z in {'a':'a','ai':'i','aii':'o','aiii':'e','an':'a','ain':'i','aiin':'o','aiiin':'e','oiin':'io'}.items():
        d[t]=z if req else ''
    seq=[]
    keys=sorted(d,key=len,reverse=True)
    rest=token
    while rest:
        a=next((i for i in keys if rest.startswith(i)),rest[0])
        first=rest==token;rest=rest[len(a):]
        if a=='y':
            if first and rest:seq.append(K+('[ou]' if req else 'u?')+M)
            elif not rest:seq.append(B+S)
            else:seq.append(S)
        elif a=='s':seq.append(C if rest else B+M)
        elif a in d:
            if d[a]:seq.append(d[a])
        else:return None
    return re.compile(g+g.join(seq)+g if seq else g)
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
def target_accepts(tk,ek):
    return tk==ek or ek==0 or (tk==0 and ek in [1,2])

words=['koldal','sfal','okoraldy','okaraldy','qoky','oteees','kol','dal','cfhoy','cfhey']
testlatin='tunellam tonellam aceseam acesis acesim acesin'.split()
patterns={v:pattern(v) for v in words}
assert all(patterns.values())
def fit(v,latin):return bool(patterns[v].fullmatch(norm(latin)))
# Table 1 explicit c constraint for sfal; ae in E and oe in soft. 
# Keep all g and x. No quantity / prosody inference.
def soft_sf(latin):
    return fit('sfal',latin) and bool(re.match('[aeio]*(?:[gx]|c(?=e|i|ae|oe))',norm(latin)))
def sample():
    out={}
    def write(tag,groups):
        found={a:[] for a in ['koldal','sfal','koldal sfal','kol dal']}
        for label,text in groups.items():
            for i,y in enumerate(text):
                for name,log in found.items():
                    cmp=name.split()
                    if text[i:i+len(cmp)]==cmp:log.append((label,i+1))
        # Exact rows in the same textual layer; absent ≠ failed.
        def takes(a,i,j):
            return next((groups[k][i:j] for k in a if k in groups),None)
        g1=takes(['f89v1.5','f89v1.P1.1'],0,4)
        g2=takes(['f52r.2','f52r.P.2'],3,6)
        g3=takes(['f89v1.1','f89v1.t.1'],0,1)
        if not (g1 or g2 or g3 or any(found.values())):return
        out[tag]={'rows':len(groups),'locations_1based':found,'f89v1_leading_groups':g1,
            'f52r_groups_4th_to_6th':g2,'f89v1_first_label':g3}
    for k,v in src.items():
        if v['kind']!='ivtff':continue
        g={}
        for row in rows(k):
            m=re.match(r'<(f\d+[rv]\d*\.\d+),.[A-Za-z0-9]+>\s*(.*)',row)
            if not m:continue
            ident,t=m.groups()
            t=re.sub(r'<(?:[%$]|![^>]*)>','',t)
            t=t.replace('<->','.#.')
            g[ident]=re.split('[.,]',t)
        write(k,g)
    s=defaultdict(dict)
    for line in gzip.decompress(get('text16e6.evt.gz')).decode('latin1').splitlines():
        m=re.match(r'<(f[0-9]+[rv]\d*\.[A-Za-z0-9]+\.\d+);(.)>\s+(\S.*)',line)
        if m:
            loc,e,raw=m.groups()
            body=re.sub('[!%]','',raw).rstrip('-=').replace('-{plant}','.#.')
            s[e][loc]=re.split('[.,]',body)
    for e,groups in sorted(s.items()):write(e,groups)
    return out
def lex(kd,ki,ka,kw):
    def release_check():
        s=' '.join(get(kw).decode('latin1').lower().split())
        for literal in ('pdl_key := suffix.entr.target_key;', 'pdl_key = 0','pdl_p = adj','ir.key = 2','when adj =>'):
            assert literal in s,literal
        return True
    release_check()
    ending=endings(rows(ki))
    # Subset of ordinary declension forms, including C common gender.
    general=[(i,x,ek,e) for i,x,ek,e in ending if x[0] in ('N','ADJ') and x[3:5]==['ACC','S'] and
             x[5] in ('C','F','X') and (x[0]=='N' or x[6] in ('POS','X')) and ek in (1,2)]
    aff=rows(ka)
    se=[(n,aff[n].split()) for n,line in enumerate(aff,1) if line.split()==['SUFFIX','e'] and aff[n].split()[0]=='N']
    assert se==[(591,'N 2 ADJ 1 1 POS 0'.split())]
    sl,rule=se[0]
    rk=int(rule[1]);tk=int(rule[-1]);t=tuple(rule[2:-1])
    @lru_cache(None)
    def ir(tags):
        return [a for a in general if declension(tags,a[1])]
    seen=defaultdict(set);links=defaultdict(list)
    def add(group,w,trace):
        seen[group].add(w)
        if w in testlatin+['thymelaeam','caesiam','exosam']:links[w].append((group,*trace))
    def ok(s):return s and s not in ('zzz','zz') and s.isalpha()
    for n,st,tags in records(rows(kd)):
        pos=tags[0]
        if pos not in ('N','ADJ'):continue
        if pos=='N' and tags[3] in ('F','C') or pos=='ADJ' and tags[3] in ('POS','X'):
            for il,x,ek,e in ir(tuple(tags[:4])):
                stem=st[ek-1]
                if ok(stem):
                    add(pos,stem+e,(n,stem,il,ek,e))
        if pos=='N' and tags[1:3]!=['9','8'] and ok(st[rk-1]):
            for il,x,ek,e in ir(t):
                if target_accepts(tk,ek):
                    add('N-e-ADJ',st[rk-1]+'e'+e,(n,rk,st[rk-1],sl,tk,il,ek,e))
    res={}
    for group,forms in sorted(seen.items()):
        compatible={v:sorted(x for x in forms if fit(v,x)) for v in words}
        compatible['sfal_soft']=[x for x in compatible['sfal'] if soft_sf(x)]
        res[group]={'type_count':len(forms),'fits':compatible}
    compare={}
    for word in ['sfal','sfal_soft','oteees','qoky']:
        p1=res['N']['fits']['koldal']
        p2=(set(res['ADJ']['fits'][word])|set(res['N-e-ADJ']['fits'][word]))
        compare[word]={'N_adj_types':len(p1)*len(p2),'tunellam_x':len(p2) if 'tunellam' in p1 else 0}
    return {'ordinary_and_derived':res,'pair_counts':compare,'morphology':dict(links)}

def strokes():
    # Diagnostic after both readings; not additional independent linguistic evidence.
    data='p f t p p t f p k k k f t f k p ? k'.split()
    out={}
    for reader in ['A','B']:
        seq='B+ R+ B- B+ ?+ B- R+ B+ R- R- R- R+ B- R+ R- B+ R- R-'.split()
        # B's B+/R+ choices for 7,8,14,18 were explicitly tentative.
        expected={'p':'B+','f':'R+','k':'R-','t':'B-'}
        hold={14,15,17}
        off=[i for i,w in enumerate(data,1) if i not in hold and seq[i-1]!=expected[w]]
        assert off==[5] and len(seq)==len(data)==18
        out[reader]={'forms':seq,'controls':15,'control_identical':15-len(off),'retained_unknown':off,
                     'targets':{str(i):seq[i-1] for i in sorted(hold)}}
    return out

@lru_cache(maxsize=200000)
def tags(form):
    w=norm(form)
    return tuple(k for k,p in patterns.items() if p.fullmatch(w))
def ud():
    res={}
    for k,v in src.items():
        if v['kind']!='UD':continue
        a={w:Counter() for w in words};m={w:Counter() for w in words}
        literal=Counter();pair=Counter();ngram=Counter();total=0
        prev='';sid='';nprev=False
        for l in get(k).decode('utf-8').splitlines():
            if not l.strip() or l.startswith('# sent_id'):
                prev='';nprev=False
                if l.startswith('# sent_id'):sid=l.partition('=')[2].strip()
                continue
            f=l.split('\t')
            if len(f)!=10 or not f[0].isdigit():continue
            total+=1
            word=mac(f[1]); pos=f[3];features=f[5].split('|')
            if word in testlatin+['thymelaeam','caesiam','exosam','tunella','tunelle','thymelaea']:literal[word]+=1
            fits=tags(word) if word.isascii() and word.isalpha() else ()
            acc=all(j in features for j in ['Case=Acc','Number=Sing','Gender=Fem'])
            for x in fits:
                a[x][word]+=1
                if acc and pos==('NOUN' if x=='koldal' else 'ADJ'):m[x][word]+=1
            if prev and 'koldal' in tags(prev) and 'sfal' in fits:
                pair[prev+' '+word]+=1
                if nprev and acc and pos=='ADJ':ngram[prev+' '+word]+=1
            prev=word if fits else ''
            nprev=acc and pos=='NOUN'
        res[k]={'tokens':total,'exact':literal,'koldal_adjacent_sfal':pair,
                'both_tagged_acc_fem_sing':ngram,'koldal_types':dict(a['koldal']),
                'sfal_types':dict(a['sfal']),'koldal_as_N':m['koldal'],'sfal_as_ADJ':m['sfal'],
                'pattern_hits':{t:sum(z.values()) for t,z in a.items()}}
    s=['exact','koldal_adjacent_sfal','both_tagged_acc_fem_sing','koldal_types','sfal_types','koldal_as_N','sfal_as_ADJ','pattern_hits']
    return {'all_tokens':sum(v['tokens'] for v in res.values()),
        'combined':{field:sum((Counter(v[field]) for v in res.values()),Counter()) for field in s},
        'individual':res}
def record():
    contexts={}
    for i in range(3):
        k=f'm62deed{i}.htm'
        page=get(k).decode()
        p=' '.join(re.sub('<[^>]+>',' ',page).split())
        y=re.search('Date: (.*?) Date type: ([A-Za-z., ]*)',p)
        c={'year':y.group(1),'tunellam_vini':p.count('tunellam vini'),
           'tunella_vini':p.count('tunella vini'),'tunella_cervisie':p.count('tunella cervisie'),
           'aceseam':p.lower().count('aceseam')}
        if i==1:assert 'portare tunellam vini' in p and src['m62deed0.htm']['url'] in page
        contexts[k]=c
        h=get(f'm62mor{i}.htm').decode()
        assert 'barrel' in h and src[f'm62mor{i}.jpg']['url'].split('/')[-1] in h
        get(f'm62mor{i}.jpg')
    p=get('m62pliny33.htm').decode('latin1')
    assert 'medici acesim appellant' in p.split('NAME="92"')[1].split('NAME="93"')[0]
    c=[q for q in json.loads(get('m59pbase.json'))['sequences'][0]['canvases'] if q['label']=='[679]']
    assert len(c)==1 and c[0]['@id'].endswith('/20855855')
    get('m62pl679.jpg')
    lo=get('m62lon.htm').decode('utf8')
    assert "Chamelaeam et Thymelaeam" in lo.split('id="s038b"')[1].split('id="s039a"')[0]
    assert "1565." in lo[:4500] and 'loni038b.jpg' in get('m62lonframe.htm').decode('latin1')
    get('m62lonreal.jpg')
    return contexts
def labels():
    t=defaultdict(list)
    for row in rows('m47fixzl.txt'):
        m=re.match(r'<(f89v1\.\d+),.([A-Za-z0-9]+)>\s*(.*)',row)
        if not m:continue
        q,kind,r=m.groups()
        parts=re.split('[.,]',re.sub(r'<[^>]*>','',r))
        for v in parts:
            p=pattern(v)
            if p:
                for l in testlatin+['thymelaeam']:
                    if p.fullmatch(norm(l)):t[l].append([q,kind,v])
    return dict(t)
def main():
    for k,v in src.items():
        if v.get('kind')=='Yale':get(k)
    terms=testlatin+['thymelaeam','caesiam','cassam']
    old=lex("m60hisDICTLINE.GEN","m60hisINFLECTS.LAT","m60hisADDONS.LAT","m60his_words_engine-word_package.adb")
    new=lex("m38whitaker.txt","m38inflect.txt","m60whiadd","m60_words_engine-word_package.adb")
    uy=ud()
    r={'records':record(),'samples':sample(),'same_panel_tests_ZL':labels(),
       'patterns_and_lexical_hits':{v:[p.pattern,[t for t in terms if fit(v,t)]] for v,p in patterns.items()},
       '2016':old,'later':new,'attestation':uy}
    assert r['records']['m62deed1.htm']['tunellam_vini']==1
    for e in (old,new):
        bb=e['ordinary_and_derived']
        assert bb['N']['fits']['koldal']==['thymelaeam','tunellam']
        assert 'aceseam' in bb['N-e-ADJ']['fits']['sfal_soft']
        assert 'aceseam' not in bb['ADJ']['fits']['sfal_soft']
        assert 'cassam' not in bb['ADJ']['fits']['sfal_soft']
        assert e['pair_counts']['sfal_soft']['N_adj_types']==20
    assert not uy['combined']['koldal_types'] and not uy['combined']['exact']
    r['strokes']=strokes()
    return r
if __name__=='__main__':print(json.dumps(main(),indent=2,ensure_ascii=False,sort_keys=True))

