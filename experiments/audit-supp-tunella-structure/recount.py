#!/usr/bin/env python3
"""Independent R62 replay. Python 3.11+, no third-party modules, no source writes."""
import argparse
from collections import Counter
from functools import lru_cache
import gzip
from hashlib import sha256
import json
from pathlib import Path
import re
from unicodedata import normalize, combining

p=argparse.ArgumentParser()
p.add_argument('frozen', type=Path, help='original round62-tunella folder')
p.add_argument('public_inputs', type=Path, help='directory with sources.json names')
a=p.parse_args()
meta=json.loads((a.frozen/'sources.json').read_text())
def load(name):
    b=(a.public_inputs/name).read_bytes()
    assert sha256(b).hexdigest()==meta[name]['sha256'],name
    return b

target=('koldal','sfal','koldal sfal','kol dal')
def tally(lookup):
    hits={t:[] for t in target}
    for loc,tokens in lookup:
        for t in target:
            pat=t.split(); n=len(pat)
            for i in range(len(tokens)-n+1):
                if tokens[i:i+n]==pat:
                    hits[t].append([loc,i+1])
    return hits

def modern(raw,include_ros,comma_split=True):
    for s in raw.splitlines():
        if not s.startswith(('<f','<r')) or ',' not in s or '>' not in s:
            continue
        header,_,text=s[1:].partition('>')
        key, _, role=header.partition(',')
        if not (re.fullmatch(r'f\d+[rv]\d*\.\d+',key) or
                (include_ros and re.fullmatch(r'fRos\.\d+',key))):
            continue
        if not role:
            continue
        body=re.sub(r'<[%$]>|<![^>]*>','',text.strip()).replace('<->','.#.')
        if not comma_split:body=body.replace(',','')
        yield key,re.split('[.,]',body),role[1:]

def stolfi(raw,bang_split,include_other=False):
    for l in raw.splitlines():
        if not l.startswith('<f') or '>' not in l:
            continue
        lh, _, body=l[1:].partition('>')
        loc,_,who=lh.partition(';')
        if not who or not re.fullmatch(r'f\d+[rv]\d*\.[A-Za-z0-9]+\.\d+',loc):
            continue
        s=body.strip().rstrip('-=').replace('%','').replace('-{plant}','.#.')
        s=s.replace('!' ,'.' if bang_split else '')
        yield who,loc,re.split('[.,]',s)

V='[aeio]*'
parts={'koldal':('[dt]','[vbuy]','[mn]','l{1,2}','a','[mn]'),
       'sfal':('[xgc]','s{1,2}','a','[mn]'),
       'qoky':('[kqc]','[vbuy]','[dt]','[aeiou]','s{1,2}'),
       'oteees':('[vbuy]','[mn]','[mn]','[ct]','[ct]','[ct]','[aeiou]','[mn]'),
       'kol':('[dt]','[vbuy]','[mn]'),
       'dal':('l{1,2}','a','[mn]'),
       'okoraldy':('[vbuy]','[dt]','[vbuy]','r{1,2}','a','[mn]','l{1,2}','[aeiou]','s{1,2}'),
       'okaraldy':('[vbuy]','[dt]','a','r{1,2}','a','[mn]','l{1,2}','[aeiou]','s{1,2}')}
P={k:re.compile(V+V.join(v)+V).fullmatch for k,v in parts.items()}
def no_marks(x):
    return ''.join(ch for ch in normalize('NFD',x.casefold()) if not combining(ch))
@lru_cache(maxsize=None)
def norm(x):
    return no_marks(x).translate(str.maketrans('j','i','h'))
def fit(word,form):
    return bool(P[word](norm(form)))
def softc(form):
    w=norm(form)
    index=next((i for i,ch in enumerate(w) if ch not in 'aeio'),len(w))
    return w[index:index+1] in ('x','g') or (w[index:index+1]=='c' and w[index+1:].startswith(('e','i','ae','oe')))
def hardt(form):
    w=norm(form)
    index=next((i for i,ch in enumerate(w) if ch not in 'aeio'),len(w))
    return w[index:index+1]=='d' or (w[index:index+1]=='t' and w[index+1:index+2] in ('a','o','u'))

def dictionary(dict_name, infl_name, add_name):
    endings=[]
    for row in load(infl_name).decode('latin1').splitlines():
        x=row.partition('--')[0].split()
        if len(x)<9 or x[0] not in ('N','ADJ') or x[3:5]!=['ACC','S']:
            continue
        pos,c,v,_,_,g,*ext=x
        if g not in ('C','F','X'):
            continue
        degree=ext.pop(0) if pos=='ADJ' else '-'
        key,L=int(ext[0]),int(ext[1])
        if key not in (1,2) or degree not in ('-','X','POS'):
            continue
        suffix=ext[2].lower() if L else ''
        assert len(suffix)==L
        endings.append((pos,c,v,g,degree,key,suffix))
    addons=load(add_name).decode('latin1').splitlines()
    e_rules=[addons[i+1].split() for i,line in enumerate(addons)
             if line.split()==['SUFFIX','e'] and addons[i+1].split()[0]=='N']
    assert e_rules==[['N','2','ADJ','1','1','POS','0']]
    words={k:set() for k in ('N','ADJ','N-e-ADJ')}
    # Separate root records, suffix/termination constraints; alternative implementation.
    for row in load(dict_name).decode('latin1').splitlines():
        stems=tuple(row[i:i+19].strip().lower() for i in (0,19))
        tags=row[76:100].split()
        if len(tags)<4 or tags[0] not in ('N','ADJ'):
            continue
        pos,cl,var,gd=tags[:4]
        for ending_pos,c,v,gen,deg,k,end in endings:
            if ending_pos==pos and c in (cl,'0') and v in (var,'0'):
                noun_ok=pos=='N' and gd in ('F','C') and gen in (gd,'C','X')
                adj_ok=pos=='ADJ' and gd in ('POS','X') and (gd=='X' or deg in (gd,'X'))
                body=stems[k-1]
                if (noun_ok or adj_ok) and body.isalpha() and body not in ('zz','zzz'):
                    words[pos].add(body+end)
            base=stems[1]
            if (pos=='N' and (cl,var)!=('9','8') and ending_pos=='ADJ'
                and c in ('1','0') and v in ('1','0') and k in (1,2)
                and base.isalpha() and base not in ('zz','zzz')):
                words['N-e-ADJ'].add(base+'e'+end)
    out={}
    for k,forms in words.items():
        out[k]={'form_count':len(forms)}
        for seq in parts:
            out[k][seq]=sorted(f for f in forms if fit(seq,f))
        out[k]['sfal_soft']=list(filter(softc,out[k]['sfal']))
        out[k]['koldal_hardt']=list(filter(hardt,out[k]['koldal']))
    return out

def main():
    hashes={n:sha256(load(n)).hexdigest() for n in meta if 'sha256' in meta[n]}
    current={}
    for n,s in meta.items():
        if s['kind']!='ivtff':continue
        raw=load(n).decode('latin1')
        extended=list(modern(raw,True))
        orig=list(modern(raw,False))
        collapsed=list(modern(raw,True,False))
        def summary(rows):
            ts=tally((i,w) for i,w,role in rows)
            return {'count':len(rows),'matches':ts}
        current[n]={'numeric_faces':summary(orig),'includes_fRos':summary(extended),
        'includes_fRos_join_commas':summary(collapsed),
        'panel_start':[[i,w[:2],role] for i,w,role in extended if i in {
          'f89v1.1','f89v1.2','f89v1.3','f89v1.4','f89v1.5','f52r.2'}]}
    legacy={}
    old=gzip.decompress(load('text16e6.evt.gz')).decode('latin1')
    for split in (False,True):
        docs={}
        for who,loc,v in stolfi(old,split):
            docs.setdefault(who,[]).append((loc,v))
        legacy[str(split)]={who:{'count':len(rows),'matches':tally(rows),
            'f89v1.P1.1':next((r[1][:3] for r in rows if r[0]=='f89v1.P1.1'),None)}
            for who,rows in sorted(docs.items()) if who in ('H','L','F','C','G','U','V')}
    lex={}
    for tag,names in {'2016':('m60hisDICTLINE.GEN','m60hisINFLECTS.LAT','m60hisADDONS.LAT'),
                      'later':('m38whitaker.txt','m38inflect.txt','m60whiadd')}.items():
        lex[tag]=dictionary(*names)
    match_words='tunellam tonellam aceseam acesis acesim acesin thymelaeam caesiam cassam'.split()
    attested=Counter(); formhits=Counter(); ftypes=Counter()
    ud_d={}
    for n,rec in meta.items():
        if rec['kind']!='UD':continue
        count=Counter()
        for line in load(n).decode().splitlines():
            col=line.rstrip().split('\t')
            if len(col)!=10 or not col[0].isdigit():
                continue
            count['integer_ids']+=1
            if col[3]=='PUNCT':count['punct']+=1
            raw=no_marks(col[1])
            if raw.isascii() and raw.isalpha():
                count['orthographic_letter_only']+=1
                if fit('koldal',raw):formhits[raw]+=1
                if fit('sfal',raw):ftypes[raw]+=1
                if raw in match_words:attested[raw]+=1
        ud_d[n]=dict(count)
    ud_tot=dict(sum(map(Counter,ud_d.values()),Counter()))
    result={'source_sha_verified':len(hashes),'modern':current,'stolfi_bang_sensitivity':legacy,
            'dictionary':lex,'ud':{'by_input':ud_d,'totals':ud_tot,'literal':dict(attested),
              'koldal_types':dict(formhits),'sfal_types':dict(ftypes)},
            'word_fits':{w:[f for f in match_words if fit(w,f)] for w in parts}}
    print(json.dumps(result,ensure_ascii=False,indent=2,sort_keys=True))
if __name__=='__main__':
    main()
