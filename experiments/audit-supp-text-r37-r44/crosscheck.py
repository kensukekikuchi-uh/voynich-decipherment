#!/usr/bin/env python3
"""Independent read-only checks of fixed manuscript-study packets, no network.
Usage: python3 crosscheck.py <project> <R37 cached inputs> <R44 cached images>
Requires Python >=3.11 with SQLite deserialize. Pillow used for JPEG sizes.
"""
import csv
from collections import Counter
import hashlib
import json
import math
from pathlib import Path
import re
import sqlite3
import sys
from zipfile import ZipFile

R44_HASH='518210855d36b201bf31839ad691e705a92f488f23d903aa9d130a54be7714fe'
R37_HASH='6fffb87c351a8bfb329894eb008126ca61a8eea61179740aa0993a9aa5075189'

def sha_bytes(x):
    return hashlib.sha256(x).hexdigest()

def sha(path):
    h=hashlib.sha256()
    with path.open('rb') as f:
        while b:=f.read(1<<18):
            h.update(b)
    return h.hexdigest()

def frozen(project,name,expected):
    d=project/name
    sums=d/'SHA256SUMS'
    assert sha(sums)==expected,name
    entries=[line.split(None,1) for line in sums.read_text().splitlines()]
    assert len({f for h,f in entries})==len(entries)
    for h,n in entries:
        assert '/' not in n and sha(d/n)==h,(name,n)
    return d,len(entries)

def edelstein(prj,cache):
    from PIL import Image
    d,members=frozen(prj,'round44-edelstein',R44_HASH)
    table={r['id']:r for r in csv.DictReader((d/'SCORES.tsv').open(),delimiter='\t')}
    meta={r['id']:r for r in csv.DictReader((d/'SOURCES.tsv').open(),delimiter='\t')}
    files={'VMS-CAN':prj/'calendar/yale/129.jpg',
           'VMS-PIS':prj.parent/'voy_marginal/1006200.jpg',
           'BERN':cache/'bern-104-max.jpg',
           'H4':cache/'h794-50r-direct.jpg',
           'H2':cache/'h314-35v-direct.jpg',
           'W1':cache/'wolf-34v.jpg',
           'FRANK':cache/'frank-169v.jpg'}
    inputs={}
    for k,p in files.items():
        h=sha(p); t=meta[k]
        assert h==t['sha256_of_reviewed_original_or_master_derivative']
        with Image.open(p) as i:
            assert 'x'.join(map(str,i.size))==t['raster_px']
            x,y,w,h1=map(int,t['xywh_pixels'].split(','))
            assert x>=0 and y>=0 and w>0 and h1>0 and x+w<=i.width and y+h1<=i.height
            inputs[k]={'sha256':h,'dimensions':list(i.size),'frozen_crop_xywh':[x,y,w,h1]}
    crops={i:sha(cache/'peer'/f'{i}.png') for i in ('r17','r34','r56')}
    assert crops=={
       'r17':'5859cc5fabfa93d904c8091f4ea61daadf723b3c63b445f940357ce170b2a924',
       'r34':'b39e70f78656098bc69f8752e600f0cac4dbbba08f81aee423847442a22d7dc9',
       'r56':'aaf501682834c81c7ed728214562b2ca541dfc320242df22fd92253d07c44a6c'}
    fields=['stack_opp','post_first','post_second','spanning_stroke','strict_mouth_line']
    def vals(k): return [table[k][f] for f in fields]
    b=[k for k,t in table.items() if t['stage']=='B' and t['state']=='primary']
    assert set(b)=={'H4','H2','W1'}
    controls=[k for k,t in table.items() if t['state']!='primary']
    assert controls==['BASEL','BNF-PIS','BNF-CAN']
    # Confirm direct-cartoon denials even without deciding the native endpoints.
    m=[k for k in ['BERN']+b if '0' in (vals(k)[0],vals(k)[3])]
    assert m==['BERN','H4','H2','W1']
    assert vals('VMS-CAN')==['1','1','?','1','?']
    return {'packet_members':members,'exact_images':inputs,'existing_anonymous_crops':crops,
      'score_columns':fields,'native_and_comparators':{k:vals(k) for k in files},
      'transfer_B_inspected':b,'B_opposed_stacks':[k for k in b if vals(k)[0]=='1'],
      'layout_or_spanning_disagrees_even_without_strict_mouth_certainty':m,
      'not_scored':controls}

def raw_records(path,regex):
    out={}
    for line in path.read_text(encoding='latin1').splitlines():
        if m:=regex.fullmatch(line):
            k=int(m[1])
            assert k not in out
            out[k]=m[2]
    return out

def left_panel(prj,cache):
    d,members=frozen(prj,'round37-f68r1',R37_HASH)
    files={}
    for row in (d/'sources.txt').read_text().splitlines():
        _typ,name,h,_=row.split()
        assert sha(cache/name)==h,name
        files[name]=h
    with ZipFile(cache/'m30kb2.zip') as z:
        input_text=z.read('data/voynich_eva_transcription.txt').decode('latin1')
        script=z.read('scripts/build_database.py').decode()
    with ZipFile(cache/'m30kb4.zip') as z:
        db=z.read('translation/voynich_v20_corpus.db')
    with ZipFile(cache/'m30supp6.zip') as z:
        s=z.read('supplementary/COSMO_EXHAUSTIVE_ANALYSIS.md').decode().splitlines()
    paper=(cache/'m30paper7.md').read_text().splitlines()
    assert all(x in script for x in ('is_label', 'len(words) == 1'))
    con=sqlite3.connect(':memory:')
    con.deserialize(db);con.execute('PRAGMA trusted_schema=OFF');con.execute('PRAGMA query_only=ON')
    sql='''with g as (select folio,paragraph,line_no,count(*) n from tokens group by 1,2,3)
           select count(*),sum(case when tokens.is_label != (g.n=1) then 1 else 0 end)
           from tokens join g using (folio,paragraph,line_no)'''
    count,bad=con.execute(sql).fetchone(); assert (count,bad)==(36633,0)
    role_summary=con.execute("""select paragraph,count(distinct line_no),count(*),sum(is_label)
                                from tokens where folio='f68r1' group by 1 order by 1""").fetchall()
    assert role_summary==[('P',4,27,0),('S',29,29,29),('X',3,3,3),('Y',1,5,0)]
    notes_781='galeda' in paper[780] and 'specific star position' in paper[780]
    notes_193='MOON-FACE' in s[192] and 'not a star' in s[192]
    earlier_star='SPECIFIC STAR' in s[178]
    assert all((notes_781,notes_193,earlier_star))
    labels={x:Counter(x1[0] for x1 in con.execute(
        f"select {x} from tokens where folio=? and paragraph=?", ('f68r1','S'))) for x in ('decoded_v17','decoded_v20')}
    candidates='pha phatha tara kha galeda tula tasa agada tada teda kuda atuda tasea kulada kudala'.split()
    counts={k:{t:c.get(t,0) for t in candidates} for k,c in labels.items()}
    assert [sum(n!=0 for n in counts[k].values()) for k in ('decoded_v17','decoded_v20')]==[14,2]
    loc=[row for row in con.execute("""select paragraph,line_no,position,eva,decoded_v17,decoded_v20
                                 from tokens where folio=?""" ,('f68r1',))
     if row[4] in ('pha','phatha','tara','kha','galeda','tula','kuda','kudala') or row[3]=='ofcheor']
    con.close()
    expected=(cache/'m30manifest7.md').read_text()
    want=re.search(r"(?i)DB SHA256:\*\* ([0-9a-f]{64})",expected)[1].lower()
    got=sha_bytes(db)
    assert want=='9de4c7032311ea627e0d89f5c04f7b4ced83c2369f4c0e630580e536081522a3'
    assert got=='947e429d384fa17022fc3ac370d559a7b17650890972bad0b37959ea865251cd'
    assert got!=want
    h={}
    for line in input_text.splitlines():
        if m:=re.fullmatch(r'<f68r1\.(\w+)\.(\d+);H>\s+(.*)',line):
            h[(m[1],int(m[2]))]=m[3]
    assert Counter(k for k,n in h) == Counter(P=4,S=29,X=3,Y=1)
    keys={'pha':(5,31,'S24'),'phatha':(2,17,'S11'),'tara':(22,26,'S19'),
          'central':(9,22,'S18'),'kha':(4,21,'S17'),'galeda':(3,36,'S29'),
          'tula':(21,25,'S14')}
    iv={}
    rx=re.compile(r'<f68r1\.(\d+),.Ls>\s+(.*)')
    for n in ('ZL3b-n.txt','IT2a-n.txt','VT0e-n.txt','RF1b-e.txt'):
        allstars=raw_records(cache/n,rx)
        assert len(allstars)==29
        iv[n]={k:allstars[j] for k,(_,j,_) in keys.items()}
    assert iv['RF1b-e.txt']['galeda']=='dolche@152;y'
    for n,r in iv.items():
        for k,expect in {'pha':'ocphy','phatha':'cphocthy','tara':'otor','kha':'ockhy',
                         'central':'ofcheor','tula':'otol'}.items():
            assert r[k]==expect,(n,k)
    geom=json.loads((d/'geometry.json').read_text())
    stars,faces=geom['stars'],geom['faces']
    assert len(stars)==29
    def metric(obj):
        t=stars[obj]; x,y=t['label']; X,Y,r=t['star']
        disks={k:round(math.hypot(x-a,y-b)-c) for k,(a,b,c) in faces.items()}
        ds=round(math.hypot(x-X,y-Y)-r)
        return {'label':t['label'],'star':t['star'],'own_star_edge':ds,
          'face_edge':disks,'nearest_face_minus_own_star':min(disks.values())-ds}
    geom_test={k:metric(st) for k,(_,j,st) in keys.items()}
    for k in ('pha','phatha','tara','kha','galeda','central'):
        assert geom_test[k]['nearest_face_minus_own_star']>130 # bounded illustration: see README
    sx,sy,_=stars['S29']['star']
    theta=math.degrees(math.atan2(sx-1210,1715-sy))%360
    assert 151<theta<153
    alternatives=[metric(k) for k in ('S01','S25')]
    assert [x['nearest_face_minus_own_star'] for x in alternatives]==[29,19]
    return {'packet_members':members,'input_sha256':files,'labels_all_db_words_and_flag_mismatches':[count,bad],
       'f68r1_flag_groups_columns':['H-class','lines','tokens','flags_1'],'f68r1_flag_groups':role_summary,
       'db17_and_db20_S_counts':counts,'special_h_rows':{k:h['S',i] for k,(i,j,s0) in keys.items()},
       'v4_db_sha256':got,'v7_manifest_db_sha256':want,'database_candidates':loc,
       'printed_capsules_only':{'V6_179_specific_star':earlier_star,'V6_193_moon_not_a_star':notes_193,'V7_781_specific_star':notes_781},
       'target_spellings_in_fixed_modern_editions':iv,'physical_edges_from_frozen_centres':geom_test,
       'clock_S29':round(theta,3),'old_S01_S25_competing_gaps':[29,19]}

proj,r37,r44=map(Path,sys.argv[1:])
print(json.dumps({'round44':edelstein(proj,r44),'round37':left_panel(proj,r37)},ensure_ascii=False,indent=2))
