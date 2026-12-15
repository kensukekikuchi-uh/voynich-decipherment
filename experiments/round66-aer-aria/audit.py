"""R66 • 2024 key only. Compare adjacent forms, not independent translations."""
import os,re,hashlib,json,gzip,unicodedata
from collections import defaultdict,Counter
from functools import lru_cache
from pathlib import Path
inputs=Path(os.environ.get('VOY_MARG_DATA','inputs'))
src=json.loads(Path('sources.json').read_text())
digest=lambda b:hashlib.sha256(b).hexdigest()
assert digest(Path('PLAN.md').read_bytes())=='723a29c472e0870f9bef8828b64d4d686aa8863236c42688355ddadf3c906ae3'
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

paper='qokar aiir ar @peedain'.split()
latin='acūtāre āēr aria pigrellō'.split()
broad='qokar aiir ar opchdain'.split()
orders=['aiir.ar','ar.aiir']
def books():
    for k,v in src.items():
        if v['kind']!='ivtff':continue
        b={}
        for row in rows(k):
            m=re.match(r'<([^,>.]+\.\d+),.(P[A-Za-z0-9]+)>\s*(.*)',row)
            if not m:continue
            loc,kind,t=m.groups()
            assert loc not in b
            t=re.sub(r'<(?:[%$]|![^>]*)>','',t)
            b[loc]=(kind,re.sub('<[^>]+>','|',t))
        yield k,b
    st={}
    for row in gzip.decompress(get('text16e6.evt.gz')).decode('latin1').splitlines():
        m=re.match(r'<(f[0-9]+[rv]\d*\.(P\d*)\.\d+);H>\s+(\S.*)',row)
        if m:
            loc,kind,t=m.groups()
            # ! is padding. Missing percent stretches and any figure-break prevent search across.
            t=t.replace('!','').rstrip('-=')
            t=re.sub(r'-?\{(?:plant|crease|figure|fold)[^}]*\}|-+|%+','|',t)
            t=re.sub(r'\{[^}]*\}','',t)
            assert loc not in st
            st[loc]=(kind,t)
    yield 'Stolfi-H',st

def pages():
    out={}
    for key,b in books():
        st=key=='Stolfi-H'
        loc='f115r.P.39' if st else 'f115r.40'
        _,x=b[loc]; first=re.split('[.,|]',x)
        # 7th-10th as written, not substring search
        assert len(first)==10 and first[6:10]==broad,(key,x)
        root=x[x.index(first[6]):]
        counts=Counter(k for k,t in b.values())
        criteria={}
        for mode in ['strong','split','join']:
            n=0; totals=Counter()
            pairs={o:[] for o in orders}
            for li,(k,t) in b.items():
                # insensitive to weak spaces only under explicit alternate settings
                if mode=='split':t=t.replace(',','.')
                if mode=='join':t=t.replace(',','')
                for block in t.split('|'):
                    words=block.strip('.').split('.')
                    n+=sum(bool(w) for w in words)
                    totals.update(words)
                    for j,w in enumerate(words[:-1]):
                        if w not in ('ar','aiir'):continue
                        p=w+'.'+words[j+1]
                        if p in pairs:pairs[p].append([li,k,j+1])
            criteria[mode]=dict(nonempty_segments=n,groups={w:totals[w] for w in 'aiir ar aiirl aiiry aiirf arf ary aiirar araiir'.split()},pairs=pairs)
        def clip(loc):
            z=re.split('[.,|]',b[loc][1])
            return z[z.index('aiir')-1:z.index('aiir')+2]
        out[key]=dict(kinds=counts,loc=loc,line_final4=root,strong=root=='.'.join(broad),
          f39=clip('f39r.P.10' if st else 'f39r.10'), f105=clip('f105v.P.33' if st else 'f105v.33'),
          criteria=criteria)
    return out

# Compatibility ENVELOPES only. 'primary' retains adjacency after literal a,
# no h/j contrast and no quantitative test. W/D/X are deliberately supersets.
# A vowel sequence leading a word, e.g. a + ē, can be obtained by first gap + [I].
R='r{1,2}'
X='(?:x|xs|c|g|k|q|t|th|dz|ts)'
A=g+'a'+R+g
I=g+'[ey]'+g+R+g
W='[uvbyo]'
Q=g+'[ckq]'+g+W+g+'(?:dd?|th?)'+g+'a'+R+g
P=g+'[bfp]'+g+X+g+R+g+'l{1,2}'+g+'o'+g
primary={'ar':A,'aiir':I,'qokar':Q,'@peedain':P,'opchdain':g+W+P}
alternatives={'ar_extra_gap':g+'a'+g+R+g,
 'ar_read_ary_suffix':A+'(?:us|is)','ar_read_ary_S':A+'(?:ss?|z)',
 'aiir_expanded_I':g+'(?:i|y|e|ae)'+g+R+g,
 'aiir_read_aiiry_suffix':I+'(?:us|is)','arf':A+'(?:ss?|z)'+g,
 'aiirl':I+'(?:m|n|gn|mn|mm|nn)'+g}
allpat={**primary,**alternatives}
rx={k:re.compile(v) for k,v in allpat.items()}
def fits(k,w):return bool(rx[k].fullmatch(norm(w)))
target=set('aer aeris aera aerem aere aeri aes aria ariam ariae area aream areae ara aram ari arie aries arietis aerus aris arius acutare acutus acuta acutum pigrello pigrella piger pigro pigri'.split())
def surface():
    for k,l in zip(paper,latin):assert fits(k,l),(k,l)
    assert not fits('opchdain',latin[-1])
    assert not fits('ar','aer') and fits('ar_extra_gap','aer')
    assert not fits('ar','aries') and not fits('ar_read_ary_suffix','aries') and fits('ar_read_ary_S','aries')
    assert all(fits('ar',q) for q in ('aria','ara','area'))
    assert all(fits('aiir',q) for q in ('aer','aera','aere'))
    assert not fits('aiir','aerem') and not fits('aiir','aeris')
    return {k:sorted(q for q in target if fits(k,q)) for k in rx}
def lex(kd,ki):
    digs=list(records(rows(kd))); endings_all=endings(rows(ki))
    @lru_cache(None)
    def acceptable(tags):
        return [(n,e,idx,ending) for n,e,idx,ending in endings_all if declension(tags,e)]
    found=defaultdict(list);matches={k:defaultdict(set) for k in primary}
    for n,st,tag in digs:
        pos=tag[0]
        for ei,e,idx,ending in acceptable(tuple(tag[:4])):
            if not idx or idx>4 or st[idx-1] in ('','-','zzz'):continue
            w=st[idx-1]+ending
            if not re.fullmatch('[a-z]+',w):continue
            if w in target:found[w].append([n,ei,pos,' '.join(e[3:]),tag[3]])
            if 'm' in w or 'n' in w:continue
            v=norm(w)
            if not 'r' in v:continue
            for k in primary:
                if rx[k].fullmatch(v):matches[k][w].add(n)
    return {'regular_heads':Counter(t[0] for n,s,t in digs),'direct':{w:found[w] for w in sorted(target)},
       'matches':{k:{w:sorted(nos) for w,nos in val.items()} for k,val in matches.items()}}
def derive():
    lines=rows('m60hisADDONS.LAT')
    ell=[(i+1,' '.join(lines[i+1].split())) for i,l in enumerate(lines) if l.strip()=='SUFFIX ell']
    assert len(ell)==3 and all(str(q).startswith('N 2 N ') for i,q in ell)
    di=rows('m60hisDICTLINE.GEN')[30516]
    assert di[:19].strip()=='piger' and di[19:38].strip()=='pigr' and di[76:].strip().startswith('ADJ')
    # Counterfactually apply the author's proposed extension to the second stem.
    end=endings(rows('m60hisINFLECTS.LAT'))
    agree=[(n,' '.join(e),z) for n,e,i,z in end if e[0]=='ADJ' and e[1]=='1' and e[2] in ('0','1')
           and e[4]=='S' and e[6]=='POS' and z in ('o','ae','a','am')]
    return {'native_ell':ell,'adjective_control':agree}
def ud():
    freq=Counter();by=Counter();summ={};samples=defaultdict(list)
    pairs='acutare aer|aer aria|aria aer|aria pigrello|aer area|area aer|aer de fumo|aera loquentes|aerem verberans|ecce aries'.split('|')
    pm=defaultdict(list)
    for path,v in src.items():
        if v['kind']!='UD': continue
        n=0; sid=None;local=Counter();tail=[]
        for ln,row in enumerate(get(path).decode('utf-8').splitlines(),1):
            if not row:
                sid=None;tail=[];continue
            if row.startswith('# sent_id = '):sid=row[12:]
            r=row.split('\t')
            if len(r)!=10 or not r[0].isdigit(): continue
            n+=1; w=mac(r[1])
            if w in target:
                local[w]+=1; by[(w,r[2],r[3])]+=1
                if len(samples[w])<3:samples[w].append([path,ln,sid,r[0],r[1],r[2],r[5]])
            tail=(tail+[w])[-3:]
            if w in ('aer','area','aria','pigrello','fumo','loquentes','verberans','aries'):
                for m in (2,3):
                    p=' '.join(tail[-m:])
                    if len(tail)>=m and p in pairs:pm[p].append([path,ln,sid,r[0]])
        summ[path]=dict(integer_units=n,counts=local)
        freq.update(local)
    return dict(files=summ,total=sum(v['integer_units'] for v in summ.values()),
          counts={w:freq[w] for w in sorted(target)},lemmas={' '.join(k):v for k,v in by.items()},samples=samples,
          phrases={p:pm[p] for p in pairs})
def photos():
    b=json.loads(get('m65gbsb.json')); c=json.loads(get('m66cal.json'))
    ma={}
    for i,r in [(278,14),(521,39),(524,39),(628,60)]:
        x=b['sequences'][0]['canvases'][i-1]; k=f'm66g{i}.jpg'
        assert src[k]['url'].startswith(x['images'][0]['resource']['service']['@id']+'/')
        f=lambda j:int(b['structures'][j]['canvases'][0].split('/')[-1])
        assert f(r)<=i and (r+1==len(b['structures']) or f(r+1)>i)
        ma[k]=[x['label'],b['structures'][r]['label']]
    for i in [61,141,145,146]:
        x=c['sequences'][0]['canvases'][i-1]; k=f'm66c{i}f.jpg'
        assert src[k]['url'].startswith(x['images'][0]['resource']['service']['@id']+'/')
        ma[k]=[x['@id'],x['label']]
    return ma
def main():
    for k,v in src.items():
        if 'sha256' in v:get(k)
    a=pages()
    assert sum(p['strong'] for p in a.values())==5
    d=dict(readings=a,physical=photos(),surface=surface(),suffix=derive(),UD=ud())
    for label,kd,ki in (('WW2016','m60hisDICTLINE.GEN','m60hisINFLECTS.LAT'),('WWlater','m38whitaker.txt','m38inflect.txt')):
        d[label]=lex(kd,ki)
    print(json.dumps(d,ensure_ascii=False,sort_keys=True,indent=2))
if __name__=='__main__':main()

