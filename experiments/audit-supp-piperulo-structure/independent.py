#!/usr/bin/env python3
"""Independent restricted witness counts, Latin corpus counts and WW table products."""
from argparse import ArgumentParser
from collections import Counter, defaultdict
from functools import lru_cache
import gzip
import hashlib
import json
from pathlib import Path
import re
from unicodedata import normalize, combining

FIRST, NEXT = 'pshodaiin', 'qoorar'
LOCK = '0cc362e5eb24c349fb541c2443fdbfc7f38e5a0e7c1464d871166ba135132cd6'
# Table 2, segmented per published EVA forms; liberties stated in audit README.
V = '[aeio]*'
ALTS = (
    ('[fp]','[fp][aeio]+r{1,2}','[vbuy]','l{1,2}','o'),
    ('[kqc]','[vbuy]','[vbuy]','r{1,2}','a','r{1,2}'),
)
MATCH = tuple(re.compile(V+V.join(bits)+V).fullmatch for bits in ALTS)
CONTROLS = ('piperulo','piper','piperque','cavaverare','cavavere','cavaverunt','cavare','excavavere','triuit','trivit')

def historical_string(w):
    return ''.join(c for c in normalize('NFD',w.lower()) if not combining(c))

def letters(w):
    return historical_string(w).replace('h','').replace('j','i')

def slots(txt):
    # Index of first comma/period/bar after each potential nonempty field is
    # retained; no rejoining across plants or file/line boundaries.
    return [(m[1], m[2]) for m in re.finditer(r'([^.,|]*)([.,|]|$)',txt.strip(' .|,')) if m[0]]

def witnesses(meta,data):
    sources = defaultdict(list)
    for k in meta:
        if k not in data: continue
        if meta[k]['kind']=='ivtff':
            for line in data[k].decode('latin-1').splitlines():
                if not line.startswith('<f'): continue
                head,sep,body=line[1:].partition('>')
                loc,divider,kind=head.partition(',')
                if not divider or not re.fullmatch(r'f[0-9]+[rv][0-9]*\.[0-9]+',loc): continue
                if not re.fullmatch(r'.[A-Za-z0-9]+',kind): continue
                body=re.sub(r'<(![^>]*|%|\$)>','',body.strip())
                sources[k].append((loc,body.replace('<->','|')))
        if meta[k]['kind']=='Stolfi':
            for line in gzip.decompress(data[k]).decode('latin-1').splitlines():
                if not line.startswith('<f'): continue
                head,sep,body=line[1:].partition('>')
                loc,divider,editor=head.partition(';')
                if len(editor)!=1 or not re.fullmatch(r'f[0-9]+[rv][0-9]*\.[A-Za-z0-9]+\.[0-9]+',loc) or not body.strip(): continue
                body=body.strip().replace('!','').replace('%','').rstrip('-=')
                body=re.sub(r'-?\{(?:plant|crease)[^}]*\}','|',body)
                sources['Stolfi-'+editor].append((loc,re.sub(r'\{[^}]*\}','',body)))
    answer={}
    for name, rows in sources.items():
        assert len({p for p,text in rows})==len(rows)
        rep=Counter()
        first=[]; second=[]
        for loc,txt in rows:
            result=slots(txt)
            rep['fields']+=sum(1 for glyph,_ in result if glyph)
            for i,(glyph,after) in enumerate(result):
                if glyph==FIRST:
                    following = result[i+1][0] if i+1<len(result) else ''
                    first.append([loc,i+1,after,following])
                    if after=='.' and following==NEXT: rep['pair']+=1
                    if after==',' and following==NEXT: rep['weak_pair']+=1
                if glyph==NEXT:
                    preceding, sep = result[i-1] if i else ('','')
                    second.append([loc,i+1,sep,preceding])
        answer[name]=dict(rows=len(rows),fields=rep['fields'],exact=[len(first),len(second),rep['pair']],
                            first_loci=first,second_loci=second,
                            weak_period_alternative_hits=rep['weak_pair'])
    return answer

def latin_corpora(meta,data):
    book={}
    examples=[]
    for key in meta:
        if meta[key]['kind']!='UD': continue
        counts=Counter()
        exact=Counter()
        for section in re.split(r'\n[ \t]*\n',data[key].decode('UTF-8')):
            rows=[]
            m=re.search(r'^# sent_id = (.*)$',section,re.M)
            for ln in section.splitlines():
                if ln.startswith('#'): continue
                f=ln.split('\t')
                if len(f)!=10 or not re.fullmatch('[0-9]+',f[0]): continue
                rows.append(f)
            counts['tokens']+=len(rows)
            counts['sentences_with_tokens']+=bool(rows)
            for f in rows:
                counts[f[3]]+=1
                w=historical_string(f[1])
                if w in CONTROLS: exact[w]+=1
                possibility=letters(w)
                if f[3]=='NOUN': counts['fit_NOUN']+=bool(MATCH[0](possibility))
                if f[3]=='VERB': counts['fit_VERB']+=bool(MATCH[1](possibility))
                if m and m[1]=='phi0972.phi001.perseus-lat1.xml@999' and f[0] in ('8','9','10','11','12'):
                    examples.append([f[0],f[1],f[3],f[5],f[6],f[7]])
            for x,y in zip(rows,rows[1:]):
                if (x[3],y[3])==('NOUN','VERB'):
                    counts['NOUN_VERB']+=1
                    counts['fit_pair']+=bool(MATCH[0](letters(x[1])) and MATCH[1](letters(y[1])))
                if historical_string(x[1])=='piperulo' and historical_string(y[1]) in ('cavavere','cavaverare'):
                    counts['exact_pair']+=1
        book[key]={
            k:counts[k] for k in ('tokens','sentences_with_tokens','NOUN','VERB','AUX','PUNCT','NOUN_VERB','fit_NOUN','fit_VERB','fit_pair','exact_pair')
        } | {'exact_control_surface':dict(exact)}
    nums=sum((Counter({k:v for k,v in vals.items() if isinstance(v,int)}) for vals in book.values()),Counter())
    return dict(totals=dict(nums),counts_by_file=book,perseus_999_clausal_rows=examples)

def word_rows(text):
    for n,l in enumerate(text.splitlines(),1):
        stem1=l[:19].strip().lower(); stem2=l[19:38].strip().lower()
        stem3=l[38:57].strip().lower(); stem4=l[57:76].strip().lower()
        data=l[76:100].split()
        if data and data[0] in ('N','V','ADJ'):
            yield n,(stem1,stem2,stem3,stem4),tuple(data[:4])

def inflection_rows(text):
    for no,l in enumerate(text.splitlines(),1):
        data=l.split('--')[0].split()
        if not data or data[0] not in ('N','ADJ','V'):continue
        p={'N':6,'ADJ':7,'V':8}[data[0]]
        key,length=int(data[p]),int(data[p+1])
        tail=data[p+2].lower() if length else ''
        if len(tail)!=length:
            assert no==242 and tail=='yos'
            continue
        yield no,tuple(data[:p]),key,tail

def compatible_kinds(k, suffix):
    if k[0]!=suffix[0] or (suffix[1]!='0' and suffix[1]!=k[1]) or (suffix[2]!='0' and suffix[2]!=k[2]):
        return False
    if k[0]=='ADJ':
        return k[3]=='X' or suffix[6] in ('X',k[3])
    if k[0]=='N':
        return suffix[5] in ('X',k[3]) or suffix[5]=='C' and k[3]!='N'
    return True

def lexicon(dictionary,inflections,affixes):
    stems_by_rule=defaultdict(set)
    lex_controls=[]
    aff=affixes.splitlines()
    for no in [723,726,729,759,762,765,768,906,909]:
        assert aff[no-1].split()[0]=='SUFFIX'
    # First index legal roots per target paradigm and required stem slot.
    # This is the reverse work order of adding all endings per lexical row.
    def good(stem): return stem not in ('zz','zzz') and re.fullmatch(r'[a-z]+',stem)
    endings=list(inflection_rows(inflections))
    known_paradigms=set()
    for n,stems,kind in word_rows(dictionary):
        pos,dec,var,gender=kind
        if pos in ('N','V'):
            for k,stem in enumerate(stems,1):
                if (pos=='N' and k>2) or not good(stem):continue
                stems_by_rule['ordinary_'+pos,kind,k].add(stem)
                known_paradigms.add(('ordinary_'+pos,kind))
        if (dec,var)==('9','8') or not good(stems[1]):continue
        for no in [723,726,729,759,762,765,768,906,909]:
            suffix=aff[no-1].split()[1]
            raw=aff[no].split()
            if raw[0] not in (pos,'X'): continue
            assert raw[1]=='2' and raw[-1]=='0'
            tar=tuple(raw[2:6])
            branch=('ar_'+tar[0] if suffix=='ar' else 'ul_ADJ' if tar[0]=='ADJ' else 'diminutive_gen')
            if branch=='diminutive_gen' and not (gender==tar[3] or gender=='C' and tar[3] in ('M','F')):continue
            for key in (0,1,2):
                stems_by_rule[branch,tar,key].add(stems[1]+suffix)
            known_paradigms.add((branch,tar))
            if n in (30590,30591) and branch=='diminutive_gen' and suffix=='ul':
                for num,pattern,k,end in endings:
                    if end=='o' and k in (0,1,2) and compatible_kinds(tar,pattern):
                        lex_controls.append([n,no,num,*pattern])
    result={x:set() for x in ('ordinary_N','diminutive_gen','ul_ADJ','ordinary_V','ar_N','ar_ADJ')}
    for inf_id,pat,key,suffix in endings:
        for route,paradigm in known_paradigms:
            if compatible_kinds(paradigm,pat):
                result[route].update(s+suffix for s in stems_by_rule.get((route,paradigm,key),()))
    out={}
    for name, forms in result.items():
        match= MATCH[0 if name in ('ordinary_N','diminutive_gen','ul_ADJ') else 1]
        pats=sorted(w for w in forms if match(w.replace('h','').replace('j','i')))
        out[name]={'forms':len(forms),'compatible':pats,'control_surfaces':sorted(forms.intersection(CONTROLS))}
    return {'branches':out,'piperulo_dative_ablative':sorted(lex_controls)}

def main():
    a=ArgumentParser()
    a.add_argument('parent_pack',type=Path)
    a.add_argument('inputs',type=Path)
    args=a.parse_args()
    source=args.parent_pack
    raw=(source/'SHA256SUMS').read_bytes()
    assert hashlib.sha256(raw).hexdigest()==LOCK
    for r in raw.decode().splitlines():
        s,n=r.split(maxsplit=1)
        assert hashlib.sha256((source/n).read_bytes()).hexdigest()==s,n
    meta=json.loads((source/'sources.json').read_text())
    data={k:(args.inputs/k).read_bytes() for k in meta if 'sha256' in meta[k]}
    for k,v in data.items():
        assert hashlib.sha256(v).hexdigest()==meta[k]['sha256'],k
    versions={
        '2016':('m60hisDICTLINE.GEN','m60hisINFLECTS.LAT','m60hisADDONS.LAT'),
        'later':('m38whitaker.txt','m38inflect.txt','m60whiadd'),
    }
    result={
        'verified_inputs':len(data),
        'witness_counts':witnesses(meta,data),
        'Latin_UD':latin_corpora(meta,data),
        'orthography':{w:[bool(m(letters(w))) for m in MATCH] for w in CONTROLS},
        'WW':{name:lexicon(*(data[k].decode('latin-1') for k in keys)) for name,keys in versions.items()},
    }
    original=json.loads((source/'results.json').read_text())
    for w,record in result['witness_counts'].items():
        other=original['witnesses'][w]
        assert record['exact']==other['exact'] and record['fields']==other['nonempty_fields'] and record['rows']==other['rows'],(w,record,other)
    for k in ('tokens','NOUN_VERB'):
        assert result['Latin_UD']['totals'][k]==original['UD']['combined'][k]
    for v,ww in result['WW'].items():
        for route,arr in ww['branches'].items():
            other=original['WW_'+v]['routes'][route]
            assert arr['forms']==other['vocab'] and arr['compatible']==other['compatible_surfaces'],(v,route,arr,other)
    print(json.dumps(result,indent=2,sort_keys=True))

if __name__=='__main__':
    main()
