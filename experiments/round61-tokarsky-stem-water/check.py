#!/usr/bin/env python3
"""Pinned word-form and section denominators, not a Voynich decoder."""
from argparse import ArgumentParser
from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path
import json, random, math, re, subprocess, zipfile

POS='chtos ctos cthos cto ctho ctha cth ctol cthol cthal chtol chtal cty chty cthy'.split()
NEG='eotas chotas eotos chotos eatos chatos eatas chatas chtas ctas cthas chto chta cta cht ctal'.split()
WATER=['okaral','okaran']
FANS=['okchdldlo','okchdy','okchdldyo']
ZL='bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc'
IT='7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5'
BUNDLE='19f8fd1c04f36cc2b2ded74665238c51c3b61f31d9574254502d39823c445870'
RF='e7d3238e35743e06c63367a933909ec37b1e2de7ada3a1b449447eafa1918782'
SOURCE='ad38bebb2a10ebecf50e69736eaf17e01c41300b7806dd27c867f1d968aa1e92'

def h(b):return sha256(b).hexdigest()
def pin(p,expected):
    b=p.read_bytes();assert h(b)==expected,(p,h(b));return b

def authors(pdf):
    pin(pdf,SOURCE)
    text=subprocess.check_output(['pdftotext','-layout','-f','23','-l','25',str(pdf),'-']).decode()
    items=[]
    for row in text.splitlines():
        m=re.search(r'\b(bot|pharm|text|bio|astro)[ \t]+(\d+[rv]\d*)[ \t]+([0-9 \t]+)$',row)
        if m:
            s,f,cols=m.groups();vals=list(map(int,cols.split()))
            assert sum(vals[:-1])==vals[-1],(f,vals)
            items.append((f'f{f}',s,vals[-1]))
    assert sum(x[2] for x in items)==237
    assert len({x[0] for x in items})==len(items)
    return {f:(s,n) for f,s,n in items}


def read_edition(data):
    page={};lines=[]
    for ln in data.decode('utf-8-sig',errors='strict').splitlines():
        m=re.match(r'^\s*<(f[^,>.]+)>\s*<!([^>]*)>',ln)
        if m:
            face=m.group(1);page[face]=dict(re.findall(r'\$([A-Z])=([^\s>]+)',m.group(2)))
            continue
        m=re.match(r'^\s*<(f[^,.>]+)\.([^,>]+),([^>]+)>\s+(.+)',ln)
        if m:
            face,seq,k,text=m.groups()
            assert face in page,face
            lines.append((face,seq,k[1:],text))
    return page,lines

def tokens(text,mode):
    # Separate drawing and independent layout breaks, never glue across an ink region.
    text=re.sub(r'<!(?:[^>]*)>','',text)
    text=re.sub(r'<%>|<\$>','',text)
    text=re.sub(r'<[^>]*>','.',text)
    if mode=='first_split':
        text=re.sub(r'\[([^:\[\]]+):[^\[\]]+\]',r'\1',text)
        text=re.sub(r'\{([a-z]+)\}',r'\1',text)
        # Preserve a group index even when other words are unreadable.
        delim=r'[.,\-%]+'
    else:
        delim=r'[.\-%]+'
    raw=[p for p in re.split(delim,text.strip()) if p]
    return raw

def physical(f):
    m=re.match(r'f(\d+)[rv]',f)
    return m.group(1) if m else f

def rate(yes,no):return None if not no else yes/no

def show(y,n,cp):
    # [targets, all valid tokens, same-prefix non-target controls]
    y0,n0,c0=y;n1,no,c1=n
    return {'H':y,'non_H':n,'absolute_rate_delta':None if not(n0 and no) else y0/n0-n1/no,
            'rate_H':rate(y0,n0),'rate_non_H':rate(n1,no),
            'target_share_given_either_prefix_H':rate(y0,y0+c0),
            'target_share_given_either_prefix_non_H':rate(n1,n1+c1),
            'folio_strata':cp}

def cluster_ci(by):
    rows=list(by.values()); rng=random.Random(10442456);values=[[],[]];n=len(rows)
    for _ in range(3000):
        sumrow=[0]*6
        for r in rng.choices(rows,k=n):
            for i,k in enumerate(r):sumrow[i]+=k
        a,b,c,x,y,z=sumrow
        if b and y:values[0].append(a/b-x/y)
        if a+c and x+z:values[1].append(a/(a+c)-x/(x+z))
    ci=[]
    for counts in values:
        counts.sort();m=len(counts)
        ci.append({'valid':m,'percentile_2.5_97.5':[counts[round((m-1)*q)] for q in [.025,.975]] if m else None})
    return {'seed':10442456,'draws':3000,'folio_clusters':n,'all_readable_rate_delta':ci[0],'matched_prefix_rate_delta':ci[1]}

def scan(raw,source,mode):
    page,lines=read_edition(raw)
    by_section={scope:defaultdict(lambda:[0,0,0,0]) for scope in ('P0','ALL','L')}
    strata=defaultdict(lambda:[[0,0,0],[0,0,0]])
    stem_pos=[];water_pos=[];fan_pos=[];prefix=Counter(); phy=defaultdict(lambda:[0]*6)
    face=defaultdict(Counter); labels=Counter(); types=defaultdict(Counter)
    all_targets=set(POS+NEG)
    for f,seq,k,text in lines:
        g=page[f]; section=g.get('I','?');sk=(g.get('L','?'),g.get('H','?'))
        isherb=section=='H'; ii=0 if isherb else 1
        scopes=['ALL']+(['P0'] if k=='P0' else (['L'] if k.startswith('L') else []))
        words=tokens(text,mode); addr=f+'.'+seq
        for j,w in enumerate(words,1):
            suffix=[addr,k,j,w,section,*sk]
            valid=bool(re.fullmatch('[a-z]+',w))
            p=w.startswith(('cth','cht','ct')) and w not in all_targets if valid else False
            if not valid:
                for s in scopes:by_section[s][section][3]+=1
                continue
            target=w in all_targets
            for scope in scopes:
                d=by_section[scope][section];d[0]+=int(target);d[1]+=1;d[2]+=int(p)
            if k=='P0':
                for j0,val in enumerate((int(target),1,int(p))):
                    strata['all'][ii][j0]+=val
                    strata['/'.join(sk)][ii][j0]+=val
                    phy[physical(f)][3*ii+j0]+=val
                if p:prefix[(section,w)]+=1
            if target:
                stem_pos.append(suffix);face[f][w]+=1
                for scope in scopes:types[scope][(w,section)]+=1
            if w in WATER:water_pos.append(suffix)
            if w in FANS:fan_pos.append(suffix)
    pub={f:[g,n,sum(face.get(f,{}).values()),sum(1 for z,k,*_ in stem_pos if z.startswith(f+'.') and k=='P0')] for f,(g,n) in source.items()}
    extras={f:sum(v.values()) for f,v in face.items() if f not in source}
    return {'sha256':h(raw),'pages':len(page),'lines':len(lines),
        'by_section':{s:dict(c) for s,c in by_section.items()},
        'strata':{key:show(*val,key) for key,val in strata.items()},'cluster_primary_H_minus_non_H':cluster_ci(phy),
        'target_type_counts_per_section':{s:[[w,g,n]for (w,g),n in sorted(counter.items())] for s,counter in types.items()},
        'different_from_author_table':{f:a for f,a in pub.items() if a[1]!=a[2]},
        'author_faces_with_same_counts':sum(a[1]==a[2] for a in pub.values()),'present_faces_not_in_author_table':extras,
        'stems':stem_pos,'water':water_pos,'fans':fan_pos}

def main():
    p=ArgumentParser();p.add_argument('pdf',type=Path);p.add_argument('ZL',type=Path);p.add_argument('IT',type=Path);p.add_argument('rf_source',type=Path,help='pinned RF1b-e.txt, or original archive ZIP')
    a=p.parse_args(); base=authors(a.pdf)
    data={'ZL3b':pin(a.ZL,ZL),'IT2a':pin(a.IT,IT)}
    if zipfile.is_zipfile(a.rf_source):
        pin(a.rf_source,BUNDLE)
        with zipfile.ZipFile(a.rf_source) as z:
            names=[n for n in z.namelist() if n.endswith('/data/corpus/RF1b-e.txt')];assert len(names)==1
            data['RF1b-e']=z.read(names[0]);assert h(data['RF1b-e'])==RF
    else:
        data['RF1b-e']=pin(a.rf_source,RF)
    out={k:{mode:scan(raw,base,mode) for mode in ('strict','first_split')} for k,raw in data.items()}
    subs={}
    for mode in ('strict','first_split'):
        sets={kind:[{(r[0],r[1],r[3]) for r in x[mode][kind] if r[1].startswith('L') and physical(r[0].split('.')[0]) not in ('67','78')} for x in out.values()] for kind in ('water','stems')}
        subs[mode]={kind:{'three':sorted(set.intersection(*v)),'two':sorted(v[0]&v[1]),'any':sorted(set.union(*v))} for kind,v in sets.items()}
    print(json.dumps({'published_forms':POS,'published_zero_alternatives':NEG,'published_table':base,
          'held_label_candidates_excluding_f67_f78':subs,'editions':out},indent=1))
if __name__=='__main__':main()
