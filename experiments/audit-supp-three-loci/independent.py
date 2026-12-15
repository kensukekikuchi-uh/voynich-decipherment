#!/usr/bin/env python3
"""Independent checking of three-locus evidence. Read-only SQLite and canonical coordinates."""
import collections
import csv
import hashlib
import io
import json
import math
import os
import pathlib
import re
import sqlite3
import statistics
import sys
import zipfile
from itertools import product

origin,m,g=map(pathlib.Path,sys.argv[1:4])
sha=lambda b:hashlib.sha256(b).hexdigest()
assert sha((origin/'SHA256SUMS').read_bytes())=='aa5bb75bcbac72d140bc7589580fe0014960a30853329687de95f2e1ed22598b'
for row in (origin/'SHA256SUMS').read_text().splitlines():
 h,f=row.split()
 assert sha((origin/f).read_bytes())==h,f
checks={}
for row in (origin/'sources.txt').read_text().splitlines():
 kind,f,h,url=row.split()
 file=g if f=='glyph.zip' else m/f
 assert sha(file.read_bytes())==h,f
 checks[f]=h
history=zipfile.ZipFile(m/'m30kb2.zip')
later=zipfile.ZipFile(m/'m30kb4.zip')
comp=history.read('scripts/scan_recipe_templates.py')
assert sha(comp)=='1a95fc0ce1907724987d034e424bff6843e3462a9b4fff4cc75d80c67e877b12'
# Typed once from original lines 289–297. Unrelated lexical content is not rendered in output.
C=(frozenset({'pura','pena'}),frozenset({'teda','meda','q-teda','q-meda','tea','mea'}),
frozenset({'gala','lageda','lara','q-lageda'}))
assert 'ch-esa' not in C[0]|C[1]|C[2]
bkeys=('tusa','ch-esa','era','sena','ch-ea')
f55forms=('q-cera','kena','ch-asa')
score_summary={}
data_versions={}
def query_db(archive,member):
 raw=archive.read(member)
 o=sqlite3.connect(':memory:');o.deserialize(raw)
 o.execute('PRAGMA trusted_schema=OFF')
 o.execute('PRAGMA query_only=ON')
 s=o.execute('SELECT COUNT(*) FROM tokens').fetchone()[0]
 return sha(raw),o,s
cpositions='''SELECT paragraph,line_no,is_label,position+1,eva,decoded_v17,meaning_fixed FROM tokens'''
v2,db2,n2=query_db(history,'translation/voynich_v17_corpus.db')
v4,db4,n4=query_db(later,'translation/voynich_v20_corpus.db')
def vectors(db,form):
 rows=list(db.execute(f"""SELECT paragraph,line_no,is_label,COUNT(*),
     SUM({form}='tusa'),SUM({form}='ch-esa'),SUM({form}='era'),SUM({form}='sena'),SUM({form}='ch-ea')
     FROM tokens WHERE folio='f73r' AND line_no=1 GROUP BY paragraph,line_no,is_label ORDER BY MIN(token_id)"""))
 for x in rows:
  assert len(x)==9 and all(i is not None for i in x[-5:]),x
 def colsum(p):return [sum(r[i]for r in p) for i in range(3,9)]
 return {'separate_rows':rows,'bands':colsum([r for r in rows if r[0] in ('R1','R2','R3')]),
  'line_number_only':colsum(rows),'face_counts':dict(db.execute(f"SELECT {form},count(*) FROM tokens WHERE folio='f73r' AND {form} IN ('tusa','ch-esa','era','sena','ch-ea') GROUP BY {form}"))}
def physical_rows(db,form):
 r=list(db.execute(f"""SELECT paragraph,line_no,position+1,eva,{form} FROM tokens
                     WHERE folio='f55r' AND {form} IN ('q-cera','kena','ch-asa')
                     ORDER BY paragraph,line_no,position"""))
 a=collections.defaultdict(set)
 for p,l,n,f,t in r:a[p,l].add(t)
 q=db.execute(f"""SELECT folio,paragraph,line_no,position+1,eva FROM tokens
                     WHERE {form}='q-cera' ORDER BY token_id""").fetchall()
 return {'positions':r,'any_row_contains_all':[[p,l] for (p,l),xs in a.items() if xs==set(f55forms)],
         'whole_DB_q_cera':q}
cache_output=json.loads(history.read('scripts/recipe_template_matches.json'))['SHARNGADHARA_PASTE']
sortkeys=lambda r:(-r[0],-r[1],r[2])
target=('f116r',18,'RECIPE')
def local(W):
 m=tuple(next((i+1 for i,t in enumerate(W) if t in S),0)for S in C)
 return (sum(bool(t) for t in m) if m[0] else 0,m)
def scan(db):
 D=collections.defaultdict(list)
 # Preserve the original ordering key, then sort tuples locally as released V2 loader.
 for f,l,p,v,m,s in db.execute("""SELECT folio,line_no,position,decoded_v17,meaning_fixed,section FROM tokens
            WHERE section IN ('RECIPE','BALNEO','PHARMA') ORDER BY folio,line_no,position,token_id"""):
  D[f,l,s].append((p,v or '',m or ''))
 O={k:[j[1] for j in sorted(v)]for k,v in D.items()}
 orig=O[target]
 no={k:[s for s in w if s!='ch-esa'] for k,w in O.items()}
 rk=lambda Q:sorted([(local(w)[0],len(w),k)for k,w in Q.items() if local(w)[0]],key=sortkeys)
 meta=lambda Rank:next(i+1 for i,(_,_,k)in enumerate(Rank) if k==target)
 R,M=rk(O),rk(no)
 expected=[(x['score'],len(x['forms']),(x['folio'],x['line_no'],x['section'])) for x in cache_output]
 return {'groups':len(O),'full_score_locations':[[*k,len(w),w.count('ch-esa')]
          for k,w in O.items()if local(w)[0]==3],
          'score_histogram':dict(collections.Counter(local(w)[0]for w in O.values())),
          'changed_numeric_score_after_deleting_all_target_forms':sum(local(w)[0]!=local(no[k])[0] for k,w in O.items()),
          'same_as_archived_v2_top8_positions_lengths_and_scores':R[:len(expected)]==expected,
          'same_as_archived_v2_top8_forms':all(O[k]==x['forms']for x,(_,_,k)in zip(cache_output,R)),
          'target_line_n':len(orig),'target_form_positions':[i+1 for i,w in enumerate(orig)if w=='ch-esa'],
          'target_score_and_first_positions':local(orig),'no_target_score_and_first_positions':local(no[target]),
          'reversed_score_and_first_positions':local(orig[::-1]),'target_rank_before_after':[meta(R),meta(M)],
          'top8_loci_before':[[*k,n] for _,n,k in R[:8]],
          'top8_loci_after':[[*k,n] for _,n,k in M[:8]],
          'any_top8_rank_swap_caused_by_length': [k for _,_,k in R[:8]]!=[k for _,_,k in M[:8]]}
for tag,db,h,n in [('v2_v17',db2,v2,n2),('v4_v17',db4,v4,n4),('v4_v20',db4,v4,n4)]:
 note=tag!='v4_v20'
 f='decoded_'+tag[-3:]
 d={'inner_db_sha':h,'total_tokens':n,'f73r':vectors(db,f),'f55r':physical_rows(db,f)}
 d['f73r_eye_head_counts_by_origin']= [list(a[:-1])+[bool(re.search(r'\beye\b',a[-1] or '',re.I)),bool(re.search(r'\bhead\b',a[-1] or '',re.I))]
   for a in db.execute(cpositions+f" WHERE folio='f73r' AND {f}='ch-esa' ORDER BY token_id")]
 if note:d['template']=scan(db)
 data_versions[tag]=d
old=data_versions['v4_v17']
assert old['f73r']['bands']==[66,2,3,2,1,2]
assert old['f73r']['line_number_only']==[69,2,3,2,1,2]
assert not old['f55r']['any_row_contains_all']
assert old['template']['target_score_and_first_positions']==old['template']['no_target_score_and_first_positions']==(3,(5,4,6))
assert not old['template']['changed_numeric_score_after_deleting_all_target_forms']
assert not set(data_versions['v2_v17']['f55r']['positions']) ^ set(data_versions['v4_v17']['f55r']['positions'])
# Approximate boxes; disjoint radial bands over every corner of the reader-estimated centre rectangle.
glyph=zipfile.ZipFile(g)
cols=csv.DictReader(io.TextIOWrapper(glyph.open('glyph-map/words.tsv')),delimiter='\t')
ring_label=('f73r.5','f73r.22','f73r.33')
good={p:[] for p in ring_label}
look={'f55r.1.w3','f55r.3.w8','f55r.4.w4','f55r.4.w6','f55r.9.w9','f55r.12.w6',
      'f116r.18.w12'}
boxes={}
for r in cols:
 p=r['locus']
 if p not in good and r['word_id'] not in look:continue
 if not r['box_x0']:continue
 x0,y0,x1,y1=(int(r[z]) for z in ('box_x0','box_y0','box_x1','box_y1'))
 if p in good:
  assert r['trust']=='auto'
  good[p].append(((x0+x1)/2,(y0+y1)/2))
 else:boxes[r['word_id']]=[r['reading'],r['trust'],(x0,y0,x1,y1)]
def radii(points,C):
 d=[math.dist(P,C) for P in points]
 return len(d),round(min(d),2),round(statistics.median(d),2),round(max(d),2)
central=(1285,1735)
# Since distance is 1-Lipschitz in the centre, ±15 in x and y can shift any radius by <=sqrt(450).
margin=math.sqrt(2*15**2)+0.02 # account for rounding of two displayed radii
mid={p:radii(pts,central)for p,pts in good.items()}
safe={k:[round(v[1]-margin,2),round(v[3]+margin,2)]for k,v in mid.items()}
assert all(safe[a][0]>safe[b][1] for a,b in zip(ring_label,ring_label[1:]))
v7=(m/'m30manifest7.md').read_text()
declared=re.search(r'DB SHA256:\*\* ([a-f0-9]{64})',v7)[1]
assert declared not in (v2,v4)
note={
 'after_primary_manifest_hashes':checks,
 'V7_declared_db_not_local':declared,
 'versions':data_versions,
 'glyphmap':{'centred_min_median_max':mid,'enclosure_centres_x1270to1300_y1720to1750':safe,
             'nonoverlap_all_centres':True,'f55r_and_f116r_guide_boxes_not_manual_word_transcriptions':boxes},
 'source_logic': 'Historic V2 script loaded as plain text and hashed, not executed; its fixed 3 finite sets retyped for numeric checking.',
}
print(json.dumps(note,indent=2,sort_keys=True,ensure_ascii=False))
