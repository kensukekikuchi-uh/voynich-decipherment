#!/usr/bin/env python3
"""Independent positional/denominator audit for R50; no external code runs."""
from collections import Counter
from pathlib import Path
import ast
import gzip
import hashlib
import json
import re
import sys
from PIL import Image,ImageChops,ImageStat

FILES={'ZL':'m47fixzl.txt','IT':'IT2a-n.txt','RF':'RF1b-e.txt','VT':'VT0e-n.txt'}
WORD='poldchody'
NUMBERED=re.compile(r'<(f[^.>, ]+)[.]([0-9]+),([^<>])([A-Za-z0-9]{2})>\s*(.*)')
HASH_OF_SNAPSHOT='6a233158d28dcb9f14b95124eb299a0f0a4df862de28c6fff59fe38dc1eac7e5'

def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()

def rows(p):
    for n,raw in enumerate(p.read_text(encoding='latin-1').splitlines(),1):
        m=NUMBERED.fullmatch(raw)
        if m:
            f,ln,rel,role,b=m.groups()
            yield (f+'.'+ln,role,b,n)

def content(s,drawing=True):
    return re.sub(r'<[^<>]+>',lambda x:'.' if drawing and x[0] in ('<->','<~>') else '',s).strip()

def preferred(s):
    return re.sub(r'\[([^:\]]+):[^\]]+\]',lambda a:a[1],s)

def documentary(s,sep):
    return re.split(r'[.,]' if sep else r'[.]',preferred(content(s)).translate(str.maketrans('','','{}!\'')) if sep else
         preferred(content(s)).translate(str.maketrans('','','{},!\'')))

def author_units(s):
    # Re-derive the documented Attack 39 normalization from its public source.
    # Drawings and questions are not kept by that particular author counter.
    s=re.sub(r'<![^<>]*>','',s)
    chunks=[preferred(content(t,False)) for t in re.split(r'\s+|[.]',s.strip())]
    return [w for j in chunks if (w:=j.translate(str.maketrans('','','[]?!*,\'')))]

def weak_scans(s):
    # Enumerate preserved alternative chunks and every contiguous way to
    # join optional comma separated units. Never join across a drawing or dot.
    words=[]
    items=[[]]
    for t in re.findall(r'\[[^\[\]]+\]|[^\[\]]',content(s)):
        if t in (',','.'):
            items.append([])
            if t=='.':words.append(items[:-1]);items=[[]]
        else:items[-1].append(t)
    words.append(items)
    for g in words:
        for left in range(len(g)):
            for right in range(left+1,len(g)+1):
                i={0}
                for t in [z for part in g[left:right] for z in part]:
                    branches=t[1:-1].split(':') if t.startswith('[') else [t]
                    next_i=set()
                    for b in branches:
                        b=b.translate(str.maketrans('','','{}!\''))
                        next_i.update(j+len(b) for j in i if WORD.startswith(b,j))
                    i=next_i
                    if not i:break
                if len(WORD) in i:return True
    return False

def join_scope(xs, full=False):
    if full:
        return sorted(Counter(i[1] for i in xs).items())
    return {
        'count':len(xs),
        'first':sum(x[3]==1 for x in xs),
        'first_and_paragraph_mark':sum(x[3]==1 and x[4] for x in xs),
        'role_distribution':join_scope(xs,True)
    }

def profile(entries,unit):
    pol=[]
    sizes={}
    for loc,role,b,_ in entries:
        words=unit(b)
        if loc=='f11v.1':sizes[loc]=len(words)
        pol.extend((loc,role,x,n,b.lstrip().startswith('<%>')) for n,x in enumerate(words,1) if x.startswith('pol'))
    ans={}
    for name,xs in [('all_roles',pol),('prose_roles',list(filter(lambda x:x[1].startswith('P'),pol))),
                   ('normal_left_justified_P0',list(filter(lambda x:x[1]=='P0',pol)))]:
        ans[name]={
          'exact':join_scope([x for x in xs if x[2]=='pol']),
          'head_including_exact':join_scope(xs),
          'head_excluding_exact':join_scope([x for x in xs if x[2]!='pol'])
        }
    return ans,sizes

def source_claims(inp,root):
    # Check lineage from constants to JSON fields, not OCR or corpus extraction.
    a39=json.loads((inp/'m49more0.json').read_text())
    a40=json.loads((inp/'m49more1.json').read_text())
    maps=a39['f116v_german_latin_to_voynich_structural_mapping']
    entry=a40['bilingual_f116v_clause_synthesis']['line1_right_anchor']
    assert WORD in maps[0]['text'] and entry['inscription']==WORD
    expect_literals={
       'm50auth0.py':{'authority_position':maps[0]['f116v_line'],
                      'line_rendering':maps[0]['text'],'pol_prose':maps[0]['structural_analysis']},
       'm50auth1.py':{'listed_glyphs':entry['inscription'],'match':entry['exact_manuscript_match']}
    }
    path={}
    for name,address in expect_literals.items():
        syntax=ast.parse((inp/name).read_text(encoding='utf-8'))
        path[name]={k:[v.lineno for v in ast.walk(syntax) if isinstance(v,ast.Constant) and v.value==a] for k,a in address.items()}
        assert all(path[name].values())
    pub=a39['f116v_embedded_voynich_word_profiles']
    assert pub[WORD]['total_occurrences']==1 and pub[WORD]['sample_loci'][0]['folio']=='f11v'
    return (path, {x:y for x,y in pub['pol'].items() if x!='sample_loci'},
           {k:[s.split('>')[0]+'>' for s in v.get('f116v',[]) if s.startswith('<f116v.')]
            for k,v in a39['cross_transliteration_lines'].items()})

def old_counts(inp):
    r=gzip.decompress((inp/'text16e6.evt.gz').read_bytes()).decode('latin-1').splitlines()
    w=[l.split('>')[0]+'>' for l in r if WORD in l]
    assert w==[f'<f11v.P.1;{x}>' for x in 'HCFU']
    assert len([t for t in r if t.startswith('# Line 1 Roman:') and 'porta8' in t])==1
    return {'mentions':w,'mixed_rows':[l.split('>')[0]+'>' for l in r if l.startswith('<f116v.')]}

def image_check(inp):
    out={}
    for suffix,f,rect in [(1,'1006097.jpg',(755,1910,1625,2110)),(2,'1006277.jpg',(1370,286,2550,434))]:
        full=Image.open(inp/f).convert('RGB')
        iiif=Image.open(inp/f'm50crop{suffix}.jpg').convert('RGB')
        assert iiif.size==(rect[2]-rect[0], rect[3]-rect[1])
        out[f]={'size':list(full.size),'coords':list(rect),'mean_absolute_pixel_delta':[
            round(v,2) for v in ImageStat.Stat(ImageChops.difference(full.crop(rect),iiif)).mean]}
    for f,rot in [('mn-116-psc.jpg',True),('mn-116-pca.jpg',False)]:
        im=Image.open(inp/f)
        if rot:im=im.transpose(Image.Transpose.ROTATE_180)
        assert im.size==(6132,8176)
        assert im.crop((4010,720,6125,1150)).size==(2115,430)
        out[f]={'size':list(im.size),'rotation_180':rot,'coords':[4010,720,6125,1150]}
    return out

def run(inp,root):
    assert sha(root/'SHA256SUMS')==HASH_OF_SNAPSHOT
    for f,row in json.loads((root/'sources.json').read_text()).items():assert sha(inp/f)==row['sha256'],f
    fixed=json.loads((root/'result.json').read_text())
    path,pol_pub,mapped=source_claims(inp,root)
    out={'source_claim_constants':path,'source_mapped_ids':mapped,'old':old_counts(inp),'images':image_check(inp)}
    for ed,f in FILES.items():
        rx=list(rows(inp/f))
        tt={}
        for outcome,sep in [('joined',False),('separate',True)]:
            exact=[];ends=[];larger=[];near={}
            for loc,role,b,n in rx:
                w=documentary(b,sep)
                for i,u in enumerate(w,1):
                    if u==WORD:exact.append([loc,role,n,i])
                    elif WORD in u:larger.append([loc,role,n,i])
                if loc in ('f11v.1','f116v.1'):
                    near[loc]=[n,w[:3]]
                    if loc=='f11v.1':ends.append(len(w))
            assert exact==fixed[ed][outcome]['exact'] and larger==fixed[ed][outcome]['longer_tokens']
            assert near==fixed[ed][outcome]['selected']
            tt[outcome]={'exact':exact,'larger':larger,'near':near,'f11v.1_position_count':ends}
        assert len(rx)==fixed[ed]['n_loci']
        aloud=[loc for loc,role,b,n in rx if weak_scans(b)]
        assert aloud==['f11v.1'],(ed,aloud)
        tt['alternatives_and_mixed_commas_exact_loc']=aloud
        tt['n_loci']=len(rx)
        if ed=='ZL':
            diag,n=profile(rx,author_units)
            assert n['f11v.1']==6
            assert diag['all_roles']['exact']['count']==pol_pub['total_occurrences']
            assert diag['all_roles']['exact']['first']==pol_pub['line_initial_count']
            assert diag['all_roles']['exact']['first_and_paragraph_mark']==7
            assert diag['all_roles']['head_including_exact']['count']==90
            assert diag['all_roles']['head_including_exact']['first']==78
            tt['Attack39_author_like_normalization']={'f11v_counter_parts':n,'pol_population_counts':diag}
            x,xd=profile(rx,lambda b:documentary(b,False))
            tt['IVTFF_drawing_breaks_and_unreadable_retained']={'f11v_counter_parts':xd,'pol_population_counts':x}
        out[ed]=tt
    return out

if __name__=='__main__':
    print(json.dumps(run(Path(sys.argv[1]),Path(sys.argv[2])),indent=2,sort_keys=True))
