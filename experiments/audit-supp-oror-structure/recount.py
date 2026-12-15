#!/usr/bin/env python3
"""Independent frozen-source positional count; reads author artifacts as data."""
from collections import Counter
from functools import lru_cache
from pathlib import Path
import gzip
import hashlib
import json
import re
import sys

CANDIDATE='oror'
FILES={'ZL':'m47fixzl.txt','IT':'IT2a-n.txt','RF':'RF1b-e.txt','VT':'VT0e-n.txt'}
REQUIRED_POS=('f100r.17','f100r.18','f102v2.1','f102v2.2','f102v2.3',
              'f102v2.12','f102v2.25','f102v2.26','f102v2.27','f102v2.28','f102v2.29','f116v.1')

def raw_rows(path):
    all_lines=path.read_text(encoding='latin1').splitlines()
    pattern=re.compile(r'<(f[^. ,<>]+)\.(\d+),(.)([A-Z0-9a-z]{2})>\s*(.*)')
    for k,line in enumerate(all_lines,1):
        m=pattern.fullmatch(line)
        if m:
            fol,idx,loc,role,s=m.groups()
            yield (f'{fol}.{idx}',loc,role,s,k)

def drop_tags(s):
    return re.sub(r'<(?:[-~])>|<[^<>]+>',lambda m: '.' if m.group() in ('<->','<~>') else '',s)

def preprocess(s):
    # Statement of frozen convention: first alternative if explicitly spelled,
    # structural ligature wrappers and alignment marks removed.
    s=drop_tags(s).strip()
    s=re.sub(r'\[([^:\]]+):[^\]]+\]',lambda m:m[1],s)
    return ''.join(x for x in s if x not in "{}!'")

def comma_words(s,split):
    return preprocess(s).replace(',' , '.' if split else '').split('.')

def split_keep_opaque(s):
    # Preserve literal bracketed alternatives as one cassette while scanning punctuation.
    cur=[]; all_blocks=[]
    for x in re.findall(r'\[[^\[\]]+\]|[^\[\]]',s):
        if x=='.':
            all_blocks.append(''.join(cur));cur=[]
        else:cur.append(x)
    all_blocks.append(''.join(cur))
    return all_blocks

def weak_units(s):
    for b in split_keep_opaque(drop_tags(s).strip()):
        parts=[]; cur=[]
        for t in re.findall(r'\[[^\[\]]+\]|[^\[\]]',b):
            if t==',':
                parts.append(''.join(cur));cur=[]
            else:cur.append(t)
        parts.append(''.join(cur))
        for i in range(len(parts)):
            for k in range(i+1,len(parts)+1):
                yield ''.join(parts[i:k])

@lru_cache(maxsize=None)
def matches(s,word):
    # Alternatives limited to published literal readings. '?' and rare codes
    # are not substituted, and no OCR/ligature guesses are invented.
    series=[tuple(k[1:-1].split(':')) if k.startswith('[') else (k,) for k in re.findall(r'\[[^\[\]]+\]|[^\[\]]',s)]
    positions={0}
    for variants in series:
        dd=set()
        for a in variants:
            a=''.join(c for c in a if c not in "{}!'")
            dd.update(i+len(a) for i in positions if word.startswith(a,i))
        positions=dd
        if not positions:return False
    return len(word) in positions

def source_signals(inp):
    a39=json.loads((inp/'m49more0.json').read_text())['f116v_embedded_voynich_word_profiles']['oror']
    a40=json.loads((inp/'m49more1.json').read_text())['bilingual_f116v_clause_synthesis']['line3_bilingual_recipe_clause']
    return [dict(locus=q['folio']+'.'+q['loc_id'],role=q['ltype'][1:],
                 position=q['pos_in_line'],len=q['line_len']) for q in a39['sample_loci']], a40['voynich_opening'].split(' . ')

def old_notes(inp):
    content=gzip.decompress((inp/'text16e6.evt.gz').read_bytes()).decode('latin-1').splitlines()
    choices={}
    for line in content:
        m=re.match(r'<((?:f102v2\.L1\.1|f100r\.L3\.2b|f116v\.P\.3));([A-Z])>\s+(\S+)',line)
        if m:
            loc,tag,text=m.groups()
            choices.setdefault(loc,{})[tag]=text.split('=')[0].replace('!','')
    assert choices['f102v2.L1.1']=={'H':'oror','V':'orar','U':'oror'}
    assert set(choices['f100r.L3.2b'].values())=={'orol'}
    assert choices['f116v.P.3']=={'U':'oror.sheey'}
    return choices

def independent(inp,orig):
    for f,src in json.loads((orig/'sources.json').read_text()).items():
        assert hashlib.sha256((inp/f).read_bytes()).hexdigest()==src['sha256'],f
    a39,a40=source_signals(inp)
    frozen=json.loads((orig/'result.json').read_text())
    assert len(a39)==8 and [row['locus'] for row in a39]==frozen['Attack39']
    out={'old_interlinear':old_notes(inp),'author_attack39_positions':a39,'author_attack40_Voynich_opening':a40}
    for ed,file in FILES.items():
        counts=Counter()
        literal={}
        opened={'optional_weak_any':[],'optional_weak_or_explicit_alternative':[]}
        near124={w:[] for w in ('oror','orar','okor')}
        data=list(raw_rows(inp/file))
        for eid,_,kind,s,_ in data:
            counts[kind]+=1
            if eid in REQUIRED_POS:
                literal[eid]={'role':kind,'normalized':comma_words(s,False)}
            if kind=='Lf' or eid.startswith(('f100r.','f102v2.')):
                possible=tuple(weak_units(s));first=tuple(weak_units(preprocess(s)))
                if kind=='Lf':
                    if any(matches(w,CANDIDATE) for w in first):opened['optional_weak_any'].append(eid)
                    if any(matches(w,CANDIDATE) for w in possible):opened['optional_weak_or_explicit_alternative'].append(eid)
                if eid.startswith('f102v2.'):
                    for c in near124:
                        if any(matches(w,c) for w in possible):near124[c].append(eid)
        comparison={}
        offsets_excluding_pure_unreadability=[]
        for split_mode in ('joined','separate'):
            hits=[]
            for eid,_,kind,s,n in data:
                tt=comma_words(s,split_mode=='separate')
                for i,v in enumerate(tt,1):
                    if v==CANDIDATE:
                        hits.append(dict(locus=eid,kind=kind,file_line=n,token_1based=i,word_count=len(tt)))
                        if split_mode=='joined':
                            pu=[j for j,t in enumerate(tt,1) if re.fullmatch(r'\?+',t)]
                            offsets_excluding_pure_unreadability.append(dict(locus=eid,role=kind,
                                position=i-sum(k<i for k in pu),len=len(tt)-len(pu),pure_unreadability_1based=pu))
            assert [[x['locus'],x['kind'],x['file_line']] for x in hits]==frozen[ed][split_mode]['exact']
            comparison[split_mode]=hits
        assert len(data)==frozen[ed]['n_loci']
        if ed=='ZL':
            q=[dict(locus=x['locus'],role=x['kind'],position=x['token_1based'],len=x['word_count'])
                for x in comparison['joined']]
            mismatched=[r['locus'] for a,r in zip(a39,q) if a!=r]
            assert mismatched==['fRos.133']
            clean=[{k:v for k,v in r.items() if k!='pure_unreadability_1based'}
                   for r in offsets_excluding_pure_unreadability]
            assert clean==a39,(clean,a39)
            assert literal['f116v.1']['normalized']==a40
            out['author_attack39_compare_literal_and_minus_question_only_slots']={
                'literal':q, 'minus_question_only':offsets_excluding_pure_unreadability}

        out[ed]={'n_loci':len(data),'n_Lf_loci':counts['Lf'],'exact':comparison,'restricted_maps':literal,
            'Lf_exact_sensitivities':opened,'f102v2_all_roles_comma_alternative_sensitivity':near124}
    return out

if __name__=='__main__':
    print(json.dumps(independent(Path(sys.argv[1]),Path(sys.argv[2])),indent=2,sort_keys=True))
