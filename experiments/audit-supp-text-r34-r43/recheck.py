#!/usr/bin/env python3
"""Local queries over named frozen public evidence; no author code executed."""
from collections import Counter, defaultdict
import argparse
import gzip
import hashlib
import io
import json
from pathlib import Path
import re
import sqlite3
from zipfile import ZipFile

BETEL = 'f98f518f6644be73eb07e92ea6085475016f17a5ba30624149bfde2ede227cfd'
PEREZ = '75e0f60c07cf5aaaf73bb84aed36cce2456a7f946e923a295b59332b3103b6dc'
EXT = ('ZL3b-n.txt','IT2a-n.txt','VT0e-n.txt','RF1b-e.txt')
LOCUS = {'f11r':1,'f20v':5,'f23r':6,'f23v':6,'f50r':3,'f99r':15}
TAGS = {'ZL3b-n.txt':'ZL','IT2a-n.txt':'IT','VT0e-n.txt':'VT','RF1b-e.txt':'RF'}
M44 = 'm34herm.raw','m34herm2.raw','m34longum.raw','m34alata.raw'
terms = tuple('dam daim daig daij sakar rakar solair solal ar oar'.split())
cite = {
 7: 'toal daim sakar dam',
 8: 'solair cfhey solal daly',
 9: 'okeol chol ar okol dam',
 10: 'koaiin ofyl ol ofalaiin oar'}
ivhead = re.compile(r'<(f\d+[rv]\d*)\.(\d+),(\S\w\w)>')
literal = re.compile('[a-z]+')
sha = lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
hashbytes = lambda x:hashlib.sha256(x).hexdigest()

def lock(where,target):
    assert sha(where/'SHA256SUMS')==target
    rows=(where/'SHA256SUMS').read_text().splitlines()
    for L in rows:
        a,b=L.split(None,1)
        assert sha(where/b)==a
    return len(rows)

def modern(path, selected, commas='hold', fast=True):
    content=path.read_text(encoding='latin1').splitlines()
    for s in content:
        if fast and not s.startswith(tuple('<'+f+'.' for f in selected)):continue
        m=ivhead.match(s)
        if not m or m[1] not in selected:continue
        v=s[m.end():].strip()
        frag=[]
        for ss in re.split(r'<[-~]>',v):
            ss=re.sub('<[^>]*>','',ss)
            if commas=='split':ss=ss.replace(',','.')
            if commas=='join':ss=ss.replace(',','')
            words=ss.split('.')
            frag.append(tuple(w for w in words if w))
        yield (m[1],int(m[2]),m[3][1:],tuple(frag),v)

def betel(folder, src):
    p=json.loads((folder/'audit.json').read_text())
    sources={}
    for line in (folder/'sources.txt').read_text().splitlines():
        kind,f,h,u=line.split()
        assert sha(src/f)==h,(f,h)
        sources[f]=h
    z4=ZipFile(src/'m30kb4.zip')
    db=z4.read('translation/voynich_v20_corpus.db')
    source_manifest=(src/'m30manifest7.md').read_text()
    declared=re.search(r'DB SHA256:\*\* (\w+)', source_manifest)[1]
    assert hashbytes(db)==p['bundled_DB']['sha256']
    assert declared==p['bundled_DB']['declared_sha_in_manifest']
    bits={}
    for name,Z in [('v4',z4),('supp_v6',ZipFile(src/'m30supp6.zip'))]:
        open_list=[(name,Z)]
        k=0
        while open_list:
            n,z=open_list.pop()
            k+=1
            assert not any('CANONICAL_PLANT_IDENTIFICATIONS' in x.upper() for x in z.namelist())
            for sub in (x for x in z.namelist() if x.lower().endswith('.zip')):
                open_list.append((sub,ZipFile(io.BytesIO(z.read(sub)))))
        bits[name]=k
    c=sqlite3.connect(':memory:')
    c.deserialize(db); c.execute('PRAGMA trusted_schema=OFF'); c.execute('PRAGMA query_only=ON')
    assert c.execute('select count(*) from tokens').fetchone()[0]==36633
    def query(col, token, mode):
        # col identifiers are internal fixed literals; token is a data argument.
        ex=(f'{col} = ?' if mode=='whole' else f'instr(coalesce({col},\'\'), ?) > 0')
        n,fs,lab=c.execute(f'select count(*),count(distinct folio),sum(is_label) from tokens where {ex}',(token,)).fetchone()
        by=dict(c.execute(f'select section,count(*) from tokens where {ex} group by section',(token,)))
        return {'n':n,'distinct_folios':fs,'section':by,'label':lab}
    groups={}
    for code,col,x in [('eva','eva','tshol'),('v17','decoded_v17','tamula'),('v20','decoded_v20','tamula')]:
        for mode in ('whole','includes'):
            k=code+'_'+mode
            q=query(col,x,mode)
            assert all(p['matches'][k][a]==v for a,v in q.items())
            groups[k]=q
    bits_db=[]
    for name,x in [(7,'decoded_v17'),(8,'decoded_v20')]:
        valid,n_b,mb=c.execute(f"select count(nullif({x},'')),sum(instr(lower(coalesce({x},'')),'b')>0),sum(instr(coalesce({x},''),'tambula')>0) from tokens").fetchone()
        assert p['b_diagnostic'][str(name)]=={'nonempty':valid,'has_b':n_b,'tambula':mb}
        bits_db.append((x,valid,n_b,mb))
    lex=[(f,s,e,v,w,b) for f,s,e,v,w,y,z in c.execute(
      "select folio,section,eva,decoded_v17,decoded_v20,meaning_fixed,is_label from tokens where (eva='tshol' and decoded_v17='tamula') or eva='otshol' order by token_id"
     ) for b in [(bool(re.search(r'\bbetel\b',y or '',re.I)),bool('root' in (y or '').lower()),int(z))]]
    assert {(f,s) for f,s,e,v,w,b in lex if e=='tshol'}=={(f,'PHARMA' if f=='f99r' else 'HERBAL') for f in LOCUS}
    assert all(b[0] and not b[2] for f,s,e,v,w,b in lex if e=='tshol')
    assert all(not b[0] and b[1] for f,s,e,v,w,b in lex if e=='otshol')
    true_headwords=collections_from_dpd(src/'m30dp.zip')
    assert all(true_headwords[k]==p['DPD_folded_headwords'][k]for k in true_headwords)
    c.close()

    labels={}
    for n in EXT:
        plots=defaultdict(dict)
        for policy in ('hold','split','join'):
            data={}
            for f,l,t,ss,raw in modern(src/n,tuple(LOCUS)+('f8r',),policy):
                sea=[(si,i) for si,g in enumerate(ss,1)for i,w in enumerate(g,1) if w=='tshol']
                if sea:data.setdefault(f,[]).extend((l,t,seg,i)for seg,i in sea)
            assert set(data)==LOCUS.keys() and len([j for a in data.values() for j in a])==6 and all(p in ('P0','Pb') for a in data.values() for _,p,_,_ in a)
            plots[policy]=dict(data)
        labels[n]=dict(plots)
    zhits=labels['ZL3b-n.txt']['hold']
    assert all(zhits[f][0][:2]==(LOCUS[f],'P0') for f in LOCUS)
    zmarks={f:{'P0_line':l,'separate_fragments':len(sp),'para_marker':'<%>' in raw,'gap_marker':'<!gap>'in raw}
      for f,l,t,sp,raw in modern(src/'ZL3b-n.txt',LOCUS) if LOCUS[f]==l}
    assert all(zmarks[f]['gap_marker']==p['paragraphs'][f]['explicit_gap'] for f in LOCUS)
    old=ZipFile(src/'m30kb2.zip').read('data/voynich_eva_transcription.txt').decode('latin1')
    knownh=defaultdict(list)
    for line in old.splitlines():
        if not line.startswith(tuple('<'+f+'.'for f in LOCUS)) or ';H>'not in line:
            continue
        lhs,tail=line.split(';H>',1)
        s=re.sub(r'\{[^}]+\}','',tail).replace('!','').strip(' .-=')
        for i,w in enumerate(re.split(r'[.\-=]+',s),1):
            if w=='tshol':knownh[lhs[1:].split('.')[0]].append((lhs[1:],i))
    assert len(knownh)==6 and all(len(l)==1 for l in knownh.values())

    collect=(folder/'raw.txt').read_text().split('B')
    readers={r:tuple(re.findall('[01?]{6}',a)) for r,a in zip(('A','B'),collect)}
    assert all(len(s)==18 for s in readers.values())
    images=json.loads((folder/'photos.json').read_text())
    scores={r:{k:[s[images[k]['n']-1].count('1'),6-s[images[k]['n']-1].count('0')] for k in M44} for r,s in readers.items()}
    contrast={r:{'likely_positive_lower':min(sc[k][0]for k in M44[:2]),
                 'negative_reported_upper':max(sc[k][1]for k in M44[2:]),
                 'negative_largest_lower_even_mask_negative':max(sc[k][0]for k in M44[2:])} for r,sc in scores.items()}
    for r in contrast:
        k=contrast[r]
        assert not (k['likely_positive_lower']>=4 and k['likely_positive_lower']>k['negative_reported_upper'])
        assert k['likely_positive_lower']<=k['negative_largest_lower_even_mask_negative']
    pairs=[(a,b) for x,y in zip(readers['A'],readers['B']) for a,b in zip(x,y)]
    n_known=sum(a!='?' and b!='?' for a,b in pairs)
    agree=sum(a==b and a!='?' for a,b in pairs)
    assert {images[k]['n'] for k in images}==set(range(1,19))
    return {'external_sources_sha_verified_count':len(sources), 'archive_containers_scanned_including_nested':bits,
            'db_version':{'frozen_input':hashbytes(db),'V7_declared':declared},
            'db_lexical_counts':groups,'no_b_fields':bits_db,'dpd_headwords':true_headwords,
            'charted_individual_positions':labels,'legacy_H_correspondence':dict(knownh),
            'ZL_layout_warnings':zmarks,'v4_db_locus_check':lex,
            'reader_ranges':scores,'positive_negative_gate_per_reader':contrast,
            'descriptive_comparison_of_dependent_reader_ratings':{'all_cells':len(pairs),'both_decisive':n_known,'same_decisive':agree},
            'occurrence_unit':{'face_count':6,'physical_folium_count':len({s[:-1] for s in LOCUS})}}

def collections_from_dpd(p):
    head=defaultdict(set)
    keep=['tamula','tambula','tambuli']
    for l in ZipFile(p).read('dpd.txt').decode().splitlines():
        if ',' not in l or not l or l[0].isspace(): continue
        s,_,t=l.partition(',')
        if not s:continue
        w=s.split(maxsplit=1)[0]
        x=w.casefold().translate(str.maketrans('āīū','aiu'))
        if x in keep:head[x].add(w)
    return {s:sorted(head[s])for s in keep}

def perez(folder, src, historical):
    legacy=historical
    assert sha(legacy)=='d29491a847529ff0b5fcff8b51e707b59e093c9629ce0cf2e179c6c8d65d52da'
    gene=gzip.decompress(legacy.read_bytes()).decode('latin1')
    declared={}
    prev=''
    for L in gene.splitlines():
        if (heading:=re.match(r'^<(f\d+[rv]\d*)>',L)):
            prev=heading[1]
        if L.startswith('#') and 'Bifolio: bI1 = f67+f68' in L and prev in ('f67v2','f68r1','f68r2','f68r3'):
            declared[prev]='bI1 = f67+f68'
    assert set(declared)=={'f67v2','f68r1','f68r2','f68r3'}

    lines={}
    for n,k in zip((7,8,9,10),('C.3a','C.3b','C.4a','C.4b')):
        for e in 'HCVU':
            pref=f'<f67v2.{k};{e}>'
            parts0=[l[len(pref):].strip() for l in gene.splitlines() if l.startswith(pref)]
            assert len(parts0)<=1
            if not parts0:
                lines[e,n]=None;continue
            row=parts0[0]
            cleaned=re.sub(r'\{[^}]*\}','',row).replace('!','').strip('.-=')
            vals=tuple(cleaned.split('.'))
            lines[e,n]=vals
    assert lines['C',9]==('***',) and lines['U',9] is None
    assert lines['V',9][-1]=='okaldam' and 'dam' not in lines['V',9]
    assert all(lines['H',n]==tuple(cite[n].split()) for n in cite)
    p=json.loads((folder/'results.json').read_text())
    work={}
    for f in EXT:
        mapping={}
        for pol in ('hold','split','join'):
            held=defaultdict(lambda:{'rows':0,'groups':0,'clear_groups':0,'clear_2seqs':0})
            hits=defaultdict(list)
            for fo,k,a,g,raw in modern(src/f,('f68r1','f68r2','f68r3'),pol):
                j='P0' if a=='P0' else 'caption' if a=='Pb' else 'label' if a.startswith('L') else 'radial_or_circular'
                d=held[j];d['rows']+=1
                for i,seq in enumerate(g,1):
                    clean=[s if literal.fullmatch(s) else None for s in seq]
                    d['groups']+=len(seq)
                    d['clear_groups']+=sum(x is not None for x in clean)
                    d['clear_2seqs']+=sum(x is not None and y is not None for x,y in zip(clean,clean[1:]))
                    for q,v in enumerate(clean,1):
                        if v in terms:hits[v].append((fo,k,a,i,q))
            if pol=='hold':
                P=p['held_modern'][TAGS[f]]
                H=defaultdict(Counter)
                for loc in P.values():
                    assert all(not k for k in loc['terms'].values())
                    for cat,V in loc['denominator_by_role'].items():
                        H[cat].update(V)
                assert not hits and all(H[k]==v for k,v in held.items())
            mapping[pol]={'denominators':dict(held),'targets_found':dict(hits)}
        work[TAGS[f]]=mapping
    current_south_west={}
    # Independent order check: compact all normalized four-line arrays into
    # tuple keys, then compare each row once for each planned word-order foil.
    def order_check(get):
        target={k:tuple(v.split()) for k,v in cite.items()}
        shapes={k:(v,v[1:]+v[:1],v[-1:]+v[:-1],v[::-1]) for k,v in target.items()}
        return {where:[sum(shapes[n][k] in get(n) for n in ids) for k in range(4)]
                for where,ids in [('south',(7,8)),('west',(9,10))]}
    controls={}
    for f in EXT:
        term_roles={k:(p0,g)for fo,k,p0,g,raw in modern(src/f,('f67v2',)) if k in cite}
        t=order_check(lambda n:term_roles[n][1])
        mode=TAGS[f]
        assert all(t[s]==p['caption_comparison'][mode][s]['n_4_controls'] for s in t)
        controls[mode]=t
        current_south_west[mode]={str(k):term_roles[k][1] for k in (7,9)}
    oldctrl={}
    for e in 'HCVU':
        t=order_check(lambda n:(lines[e,n],) if lines[e,n] else ())
        assert all(t[s]==p['published_1998_file_comparison'][e][s]['n_4_controls'] for s in t)
        oldctrl[e]=t
    # Explicit mathematical compatibility with one-to-string if empty and digraph output are allowed.
    example={'d':'ד','a':'','i':'אי','m':'ם'}
    assert ''.join(example[x]for x in 'dam')=='דם'
    assert ''.join(example[x]for x in 'daim')=='דאים'
    return {'archival_bifolium_headers':declared,
            'H_exact_caption_rows':4,'C_west_1_illegible':True,'U_west_1_no_entry':True,
            'located_current_southwest_parts':current_south_west,
            'legacy_selected_roles':{f'{e}:{n}':lines[e,n] for e,n in lines},
            'space_sensitivity':work,'archival_group_order_controls':oldctrl,'modern_group_order_controls':controls,
            'formal_counterexample_not_a_decoding_rule':example}

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('research',type=Path);parser.add_argument('public_inputs',type=Path);parser.add_argument('stolfi',type=Path)
    a=parser.parse_args(); R=a.research
    b=R/'round34-betel'; c=R/'round43-perez'
    result={'pinned_members':{'Betel':lock(b,BETEL),'Perez':lock(c,PEREZ)},
            'betel':betel(b,a.public_inputs),'perez':perez(c,a.public_inputs,a.stolfi)}
    print(json.dumps(result,ensure_ascii=False,indent=2,sort_keys=True))
