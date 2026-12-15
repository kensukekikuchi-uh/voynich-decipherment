#!/usr/bin/env python3
"""Independent reconstruction for R66. Special IVTFF/Stolfi boundaries are exact, not substitutions."""
from pathlib import Path
from itertools import pairwise
from collections import Counter, defaultdict
import gzip
import hashlib
import json
import re
import sys
import unicodedata

base, origin=map(Path,sys.argv[1:3])
assert hashlib.sha256((origin/'SHA256SUMS').read_bytes()).hexdigest()=='6a6fc10b968ab38f34829a16c3aa077b42cd4fb10f1347d2d06e26ecf6dba42e'
S=json.loads((origin/'sources.json').read_text())
B={x:(base/x).read_bytes() for x,j in S.items() if 'sha256' in j}
assert all(hashlib.sha256(v).hexdigest()==S[k]['sha256'] for k,v in B.items())

def text_rows(name):
    return B[name].decode('latin1').splitlines()

def corpus(name):
    if name=='H':
        for line in gzip.decompress(B['text16e6.evt.gz']).decode('latin1').splitlines():
            head, sep, body=line.partition('>')
            if not sep or not head.startswith('<f') or not head.endswith(';H'):
                continue
            id=head[1:-2]
            p= id.split('.')
            if len(p)!=3 or not p[1].startswith('P'):continue
            if not body.strip():continue
            body=body.strip().replace('!','').rstrip('-=')
            body=re.sub(r'[{](?:plant|crease|figure|fold)[^}]*[}]','|',body,flags=re.I)
            body=re.sub(r'[{][^}]*[}]','',body)
            yield id,re.sub(r'[-%]+','|',body)
    else:
        for line in text_rows(name):
            head, sep, body=line.partition('>')
            if not sep or not head.startswith('<f') or ',' not in head:
                continue
            id,locus=head[1:].split(',',1)
            if len(locus)<3 or locus[1]!='P':continue
            if not id.rsplit('.',1)[-1].isdigit():continue
            body=re.sub(r'<(?:[%$]|![^>]*)>','',body.strip())
            yield id,re.sub(r'<[^>]*>','|',body)

def check_pairs():
    out={}
    focal={'f115r.40','f115r.P.39','f39r.10','f39r.P.10','f105v.33','f105v.P.33'}
    for file in [k for k,v in S.items() if v['kind']=='ivtff']+['H']:
        rec=list(corpus(file))
        ans={'P_rows':len(rec),'focal':{i:x for i,x in rec if i in focal}}
        for mode in ['strong','split','join']:
            tally=Counter(); out2=defaultdict(list)
            for id, s in rec:
                if mode=='split':s=s.replace(',','.')
                if mode=='join':s=s.replace(',','')
                for x in s.split('|'):
                    t=x.strip('.').split('.')
                    tally.update(t)
                    for comb in pairwise(t):
                        if comb in {('aiir','ar'),('ar','aiir')}:
                            out2[' '.join(comb)].append(id)
            ans[mode]={'segments':sum(v for k,v in tally.items() if k), 'ar':tally['ar'],'aiir':tally['aiir'],
                        'aiirl':tally['aiirl'], 'same':out2['aiir ar'],'reverse':out2['ar aiir']}
        out[file]=ans
    return out

V='[aeio]*'
R='r{1,2}'
L='l{1,2}'
W='[uvbyo]'
P='[bfp]'
X='(?:x|xs|c|g|k|q|t|th|dz|ts)'
D='(?:dd?|th?)'
RULES={'ar': [V,'a',R,V], 'aiir':[V,'[ey]',V,R,V],
       'qokar':[V,'[ckq]',V,W,V,D,V,'a',R,V],
       '@peedain':[V,P,V,X,V,R,V,L,V,'o',V],
       'opchdain':[V,W,V,P,V,X,V,R,V,L,V,'o',V]}
ALT={'ar_insert_extra_vowel':[V,'a',V,R,V],
     'ar_add_y_as_us_is':[V,'a',R,V,'(?:us|is)'],
     'ar_add_y_as_S':[V,'a',R,V,'(?:ss?|z)'],
     'aiir_add_M':[V,'[ey]',V,R,V,'(?:m|n|gn|mn|mm|nn)',V],
     'aiir_add_S':[V,'[ey]',V,R,V,'(?:ss?|z)',V]}
SAMPLES='aer aera aere aeri aerem aeris aria area ara aries aris arius acutare pigrello petroleo'.split()

def simple(w):
    return ''.join(c for c in unicodedata.normalize('NFD',w.casefold()) if not unicodedata.combining(c))
def sound(w):
    return simple(w).translate(str.maketrans({'h':None,'j':'i'}))
def accepts(p,w):return bool(re.fullmatch(''.join(p),sound(w)))

def ww(d,k):
    by_type=defaultdict(list); malformed=[]
    for n,line in enumerate(text_rows(k),1):
        f=line.partition('--')[0].split()
        if not f:continue
        v=f[0]
        if v not in ('N','ADJ','V'):continue
        # INFLECTS position varies by word class, look up by class rather than CSV.
        ii={'N':6,'ADJ':7,'V':8}[v]
        j,nchar=map(int,f[ii:ii+2]); tail='' if not nchar else f[ii+2]
        if len(tail)!=nchar:
            malformed.append(n)
            continue
        restrictions=f[:ii]
        by_type[v].append((n,j,tail,restrictions))
    selected=defaultdict(list); surface=set()
    for n, line in enumerate(text_rows(d),1):
        f=line[76:100].split()
        if not f or f[0] not in by_type:continue
        v,cls,variant,g=f[:4]
        for l,j,tail,r in by_type[v]:
            if r[1] not in (cls,'0') or r[2] not in (variant,'0'):continue
            if not 1<=j<=4:continue
            if v=='N' and not (r[5]==g or r[5]=='X' or r[5]=='C' and g!='N'):continue
            if v=='ADJ' and not (g=='X' or r[6] in (g,'X')):continue
            stem=line[19*j-19:19*j].strip()
            if stem.lower() in ('','-','zzz'):continue
            w=(stem+tail).lower()
            if not re.fullmatch('[a-z]+',w):continue
            if w in ('acutare','pigrello','aria','aera','aerem','petroleo'):selected[w].append([n,l,v,r[3:]])
            if 'r' in w:surface.add(w)
    ans={t:sorted(x for x in surface if accepts(r,x)) for t,r in RULES.items()}
    return {'malformed_lines':malformed,'direct':selected,'possible_spellings':ans}

def ud():
    count=Counter(); lemmas=Counter(); nd=0; turns=Counter()
    words=set('aer aera aere aeri aerem aeris area aria aries acutare pigrello'.split())
    for fi in (k for k,v in S.items() if v['kind']=='UD'):
        at=[]
        for line in B[fi].decode().splitlines()+['']:
            if not line:
                turns.update(' '.join(x) for x in pairwise(at) if set(x)=={'aer','aria'})
                at=[]
                continue
            r=line.split('\t')
            if len(r)!=10 or not r[0].isdigit():continue
            nd+=1
            w=simple(r[1])
            at.append(w)
            if w in words:
                count[w]+=1
                lemmas[(w,r[2])]+=1
    return {'units':nd,'histogram':{x:count[x] for x in sorted(words)},
           'lemmas':{' '.join(k):v for k,v in lemmas.items()},'adjacent_aer_aria':dict(turns)}

out={'transcripts':check_pairs(),
     'formal_demo':{x:[w for w in SAMPLES if accepts(r,w)] for x,r in {**RULES,**ALT}.items()},
     'old':ww('m60hisDICTLINE.GEN','m60hisINFLECTS.LAT'),
     'later':ww('m38whitaker.txt','m38inflect.txt'),
     'UD':ud()}
print(json.dumps(out,sort_keys=True,indent=2))
