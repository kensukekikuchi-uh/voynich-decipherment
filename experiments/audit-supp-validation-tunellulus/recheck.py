#!/usr/bin/env python3
"""Independent, bounded R63 replication with Python standard library.

Use only the finite slots of the audited necessary-condition proposal. This
is not a generic EVA translator or an invocation of the Whitaker engine.
"""
import argparse
from collections import Counter, defaultdict
from functools import cache
import gzip
import itertools
import json
from pathlib import Path
import re
import unicodedata

SLOT = (
 ('f54r.1', 'f54r.P.1', 0),
 ('f54r.2', 'f54r.P.2', -2),
 ('f58r.26', 'f58r.P.26', 5),
 ('f82v.1', 'f82v.L1.1', 0),
 ('f99v.14', 'f99v.L2.0', 0),
 ('f102r1.8', 'f102r1.P.4', 0),
 ('f89v1.5', 'f89v1.P1.1', 0),
)
JARS = tuple(zip(('f99v.1','f99v.14','f99v.25','f99v.36'),
                 ('f99v.L1.0','f99v.L2.0','f99v.L3.0','f99v.L4.0')))
AUTH = 'podaiin ockhody pydaiin techdy koldody pshodaiin'.split()
LAT = 'puello hydrulis pisello annotatorellus tunellulus piperulo'.split()
AT = (2,3,4)
PAIR = ('koldal','tunellam')
ALT = ('teeedy', 'otaramy', 'okaramy', 'akaramy', 'darolaly', 'oralas', 'dralas')
SEG = {
 'podaiin':'p o d aiin',
 'ockhody':'o ckh o d Y',
 'pydaiin':'p y d aiin',
 'techdy':'t e ch d Y',
 'koldody':'k o l d o d Y',
 'pshodaiin':'p sh o d aiin',
 'koldal':'k o l d a l',
 'sockhody':'s o ckh o d Y',
 'opydaiin':'o p y d aiin',
 'otechdy':'o t e ch d Y',
 'okoldody':'o k o l d o d Y',
 'akaldody':'a k a l d o d Y',
 'teeedy':'t e e e d Y',
 'otaramy':'o t a r a m Y',
 'okaramy':'o k a r a m Y',
 'taramy':'t a r a m Y',
 'karamy':'k a r a m Y',
 'akaramy':'a k a r a m Y',
 'darolaly':'d a r o l a l Y',
 'oralas':'o r a l a S',
 'ralas':'r a l a S',
 'dralas':'d r a l a S',
}
FREE = '[aeio]*'
BITS = {
 'p':'f|p','o':'v|b|u|y','d':'ll?','aiin':'o','ckh':'[dt][aeio]*rr?',
 'Y':'[aeiou]ss?','y':'ss?','t':'[mn][aeio]*[mn]', 'e':'[ct]',
 'ch':'[gcxtkq][aeio]*rr?','k':'[dt]','l':'[mn]','sh':'[fp][aeio]+rr?',
 'a':'a','s':'[xgc]','S':'[aeiou][mn]','r':'rr?','m':'rr?[aeiou]ss?',
}
R = {x:re.compile(FREE+FREE.join(f'(?:{BITS[b]})' for b in seg.split())+FREE)
     for x,seg in SEG.items()}

def mac(x):
    return ''.join(c for c in unicodedata.normalize('NFD',x.lower())
                   if not unicodedata.combining(c))

def canonical(x):
    return mac(x).replace('h','').replace('j','i')

def hit(eva,latin):
    return bool(R[eva].fullmatch(canonical(latin)))

def matrix(forms):
    cells = [tuple(int(hit(eva,t)) for t in LAT) for eva in forms]
    scores = [sum(cells[i][j] for i,j in enumerate(p))
              for p in itertools.permutations(range(len(LAT)))]
    return {'forms':forms,'matrix':cells,'identity':sum(cells[i][i] for i in range(len(LAT))),
            'permutation_hist':dict(sorted(Counter(scores).items()))}

def ivt(p):
    result={}
    for raw in p.read_text(encoding='latin-1').splitlines():
        header, sep, contents=raw.partition('>')
        if not sep or not re.fullmatch(r'<f[0-9]+[rv][0-9]*\.[0-9]+,[^>]*',header):
            continue
        label=header[1:].split(',',1)[0]
        # Preserve uncertainty syntax in the selected records and retain raw.
        body=re.sub(r'<![^>]*>', '',contents.strip()).replace('<%>','').replace('<$>','')
        result[label]=(contents.strip(), re.split(r'\.|,|<->',body))
    return result

def old(p):
    result=defaultdict(dict)
    for raw in gzip.decompress(p.read_bytes()).decode('latin-1').splitlines():
        header, sep, contents=raw.partition('>')
        if not sep or not re.fullmatch(r'<f[0-9]+[rv][0-9]*\.[A-Za-z0-9]+\.[0-9]+;.',header):
            continue
        label, witness=header[1:].split(';')
        body=contents.strip().replace('-{plant}','.')
        body=re.sub(r'\{[^}]*\}', '',body)
        body=body.replace('!','').replace('%','').rstrip('-=.')
        result[witness][label]=(contents.strip(),re.split('[.,]',body))
    return result

def sample(pick,index):
    out={}
    for tag,board in pick.items():
        words=[]
        for key in SLOT:
            groups=board.get(key[index],('',[]))[1]
            words.append(groups[key[-1]] if len(groups) >= max(key[-1]+1,-key[-1]) else None)
        o={'tokens':words,'raw_l54r2':board[SLOT[1][index]][0]}
        o['f54r2_exact_ockhody_any_group']=(AUTH[1] in board[SLOT[1][index]][1])
        if tag in ('H','C','F'):
            o['raw_l54r1']=board[SLOT[0][index]][0]
        if all(x in R for x in words[:6]):
            o['literal']=matrix(words[:6])
            o['conditional_at']=matrix([w[1:] if j in AT and w.startswith('o') else w
                                        for j,w in enumerate(words[:6])])
        out[tag]=o
    return out

def transcripts(p):
    versions=('m47fixzl.txt','IT2a-n.txt','VT0e-n.txt','RF1b-er.txt','RF1b-e.txt')
    pick={name:ivt(p/name) for name in versions}
    historic=old(p/'text16e6.evt.gz')
    r=sample(pick,0)
    r.update(sample({k:historic[k] for k in ('H','C','F')},1))
    zl=pick[versions[0]]
    r['ZL_exact_ockhody_loci']=[[loc,i] for loc,(_,groups) in zl.items()
                               for i,w in enumerate(groups,1) if w==AUTH[1]]
    r['jar_labels_ZL']=[(loc, zl[loc][1][0], hit(zl[loc][1][0],LAT[4]),
                         hit(zl[loc][1][0].removeprefix('o'),LAT[4])) for loc,_ in JARS]
    r['f82v_alt_teeedy_matches_annotatorellus']=hit('teeedy',LAT[3])
    return r

def text(p):
    return p.read_text(encoding='latin-1').splitlines()

def read_nouns(path):
    for n,row in enumerate(text(path),1):
        tags=row[76:].split()
        if tags and tags[0]=='N':
            yield n, tuple(tags[1:4]), tuple(row[a:a+19].strip().lower() for a in (0,19))

def read_ends(path):
    endings=[]
    ignored=[]
    for i,row in enumerate(text(path),1):
        f=row.partition('--')[0].split()
        if not f or f[0]!='N':
            continue
        pos, a, b, case, num, gen, key, length, *tail=f
        k=int(key); size=int(length)
        end=tail[0].lower() if size else ''
        if size!=len(end):
            ignored.append([i,a,b,case,end,size])
            continue
        if k in (1,2):
            endings.append((i,a,b,case,num,gen,k,end))
    return endings,ignored

def read_suffix(path):
    lines=text(path); rules=[]
    for i,line in enumerate(lines):
        f=line.split()
        if f not in (['SUFFIX','ell'],['SUFFIX','ul']):
            continue
        target=lines[i+1].split()
        if target[0]==target[2]=='N':
            root,rootkey,pos,a,b,gender,join,targetkey=target
            assert rootkey=='2' and targetkey=='0' and 'gender of root' in lines[i+2]
            rules.append((i+1,f[1],(a,b,gender)))
    return rules

def usable(st):
    return st and st.isascii() and st.isalpha() and st not in ('zz','zzz')

def lex(files):
    dictp,ends_p,suf_p=files
    roots=list(read_nouns(dictp))
    ends,ignored=read_ends(ends_p)
    suffix=read_suffix(suf_p)
    @cache
    def terms(tags):
        a,b,gen=tags
        return tuple(e for e in ends if e[1] in ('0',a) and e[2] in ('0',b) and
                     (e[5] in ('X',gen) or e[5]=='C' and gen!='N'))
    forms={a:set() for a in ('ordinary','diminutive_gen','diminutive_no_gen')}
    traces=defaultdict(set)
    paired=defaultdict(lambda:defaultdict(set))
    pair_pattern=R[PAIR[0]]
    nom_pattern=R[AUTH[4]]
    selected=set(LAT+['tunellam','tunellum','tunellus','tunellula','thymelaeam','thymelaeulus'])
    for n,source,(st1,st2) in roots:
        for i,a,b,case,num,gen,k,ext in terms(source):
            st=(st1,st2)[k-1]
            if not usable(st): continue
            w=st+ext
            forms['ordinary'].add(w)
            if w in selected:
                traces[w].add(('ordinary', n, st, source, 0, i, case, num, gen))
            if source[-1]=='F' and case=='ACC' and num=='S' and pair_pattern.fullmatch(canonical(w)):
                paired['ordinary'][(st,n)].add(w)
        if not usable(st2) or source[:2]==('9','8'): continue
        for j,unit,target in suffix:
            keep=source[-1]==target[-1] or source[-1]=='C' and target[-1] in ('M','F')
            branches=('diminutive_gen','diminutive_no_gen') if keep else ('diminutive_no_gen',)
            for i,a,b,case,num,gen,k,ext in terms(target):
                w=st2+unit+ext
                for branch in branches:
                    forms[branch].add(w)
                    if w in selected:
                        traces[w].add((branch,n,st2,source,j,i,case,num,gen))
                    if target[-1]=='M' and case=='NOM' and num=='S' and nom_pattern.fullmatch(canonical(w)):
                        paired[branch][(st2,n)].add(w)
    out={}
    for branch,vocab in forms.items():
        out[branch]={'distinct':len(vocab),'counts6':[sum(bool(R[e].fullmatch(canonical(w)))
                         for w in vocab) for e in AUTH],
                     'listed_targets_reachable':[int(w in vocab) for w in LAT],
                     'pair_forms':[[st,n,sorted(ws)] for (st,n),ws in sorted(paired[branch].items())]}
        if branch!='ordinary':
            out[branch]['shared_lemma_spelling']=sorted({k[0] for k in paired[branch]} &
                                                       {k[0] for k in paired['ordinary']})
            out[branch]['shared_rows']=sorted(set(paired[branch]) & set(paired['ordinary']))
    return {'roots':len(roots),'ignored_ending_length_errors':ignored,
            'suffix_line_map':suffix,'branch':out,'pair_and_targets_trace':{k:sorted(v) for k,v in traces.items()}}

def ud(p):
    counters=Counter(); checked=[]
    for fn in sorted(p.glob('la_*-ud-*.conllu')):
        if (fn.name.split('-')[0] not in ('la_ittb','la_llct','la_perseus','la_proiel','la_udante') or
            (not fn.name.endswith('-train.conllu') and not fn.name.endswith('-test.conllu'))):
            continue
        seen=Counter()
        for raw in fn.read_text(encoding='utf-8').splitlines():
            f=raw.split('\t')
            if len(f)==10 and f[0].isdigit():
                seen['token_count']+=1
                name=mac(f[1])
                if name in LAT+[PAIR[1]]:
                    seen[name]+=1
        checked.append([fn.name, dict(seen)])
        counters.update(seen)
    assert len(checked)==10, len(checked)
    return {'by_file':checked,'sum':dict(counters)}

def run(p):
    versions={
      '2016':('m60hisDICTLINE.GEN','m60hisINFLECTS.LAT','m60hisADDONS.LAT'),
      'later':('m38whitaker.txt','m38inflect.txt','m60whiadd'),
    }
    return {'author_grid':matrix(AUTH), 'transcripts':transcripts(p),
            'independent_nominal':{k:lex(tuple(p/x for x in v)) for k,v in versions.items()},
            'independent_ud_count':ud(p)}

if __name__=='__main__':
    ps=argparse.ArgumentParser(description=__doc__)
    ps.add_argument('inputs',type=Path)
    print(json.dumps(run(ps.parse_args().inputs),sort_keys=True,indent=2))
