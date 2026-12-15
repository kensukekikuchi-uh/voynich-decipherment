#!/usr/bin/env python3
"""Pointwise audit of the frozen round32-stations artifact; never imports its or upstream decoder's code."""
from pathlib import Path
from collections import Counter, defaultdict
from itertools import combinations, permutations, product, groupby
from io import StringIO
from statistics import mean, median
import csv, hashlib, json, math, re, sqlite3, sys, zipfile
import numpy as np
from PIL import Image

src, inp = map(Path,sys.argv[1:])
sha = lambda b: hashlib.sha256(b).hexdigest()
assert sha((src/'SHA256SUMS').read_bytes())=='1f48f1f87758cf92b754ee5284bfc2d4cd62e4c73c143f9c05d5a74daf7094a6'
for line in (src/'SHA256SUMS').read_text().splitlines():
 h,name=line.split()
 assert sha((src/name).read_bytes())==h,name
for line in (src/'sources.txt').read_text().splitlines():
 kind,name,h,url=line.split()
 assert sha((inp/name).read_bytes())==h,name
with zipfile.ZipFile(inp/'m30kb4.zip') as z:
 old=z.read('translation/voynich_v20_corpus.db')
manifest = (inp/'m30manifest7.md').read_text()
claimed_v7=re.search(r'\*\*DB SHA256:\*\* ([0-9a-f]{64})',manifest)[1]
assert claimed_v7!=sha(old)
paper=(inp/'m30paper7.md').read_text().splitlines()
target=paper[740].strip('"').split(' | ')
subs=zipfile.ZipFile(inp/'m30supp6.zip').read('supplementary/COSMO_EXHAUSTIVE_ANALYSIS.md').decode().splitlines()
assert sha(paper[740].encode())==json.loads((src/'stations.json').read_text())['sample_sha256']
rowmap={}
claim={}
for ln in subs[451:473]:
 c=ln.split('|')
 n=int(c[1].strip()[1:]);term=c[2].strip().replace('**','').split()[0]
 rowmap[n]=term
 text=c[3].strip().lower()
 if 'blue' in text or 'green' in text:
  claim[n]='B' if 'blue' in text else 'G'
targets=tuple(n for n in rowmap if rowmap[n]=='kuda')
assert targets==(5,8,12,21,22,23) and len(claim)==13
con=sqlite3.connect(':memory:');con.deserialize(old);con.execute('PRAGMA trusted_schema=OFF');con.execute('PRAGMA query_only=ON')
all_rows=con.execute('select folio,paragraph,line_no,position,token_id,eva,decoded_v15,decoded_v17,decoded_v20 from tokens').fetchall()
assert len(all_rows)==36633
def column(row,c):
 if c=='old_v17':return row[7] or '?'
 if c=='old_v20_raw':return row[8] or '?'
 return next((j for j in (row[8],row[7],row[6]) if j is not None),'') or '?'
panels=defaultdict(list)
for r in all_rows:panels[(r[0],r[1],r[2])].append(r)
if any(len(x)>1 and len({r[3] for r in x})!=len(x) for x in panels.values()):
 raise ValueError('Nonunique positions inside a fixed unit')
for x in panels.values():x.sort(key=lambda r:r[3:5])
locrows=sorted((r for r in all_rows if r[0]=='f70r1' and r[2]==1),key=lambda r:r[3:5])
assert len(locrows)==20 and {r[1] for r in locrows}==set('CYIX')
def count_emb(seq):
 # Consume the repeated-symbol target with prefix DP, leaving originals untouched.
 reach={0:1}
 for q in seq:
  for j,n in list(reach.items()):
   if j<len(target) and q==target[j]:
    reach[j+1]=reach.get(j+1,0)+n
 return reach.get(len(target),0)
def cyclic(seq):
 m=len(target)
 if len(seq)<m:return False
 for t in (seq,seq[::-1]):
  if any((t+t)[j:j+m]==target for j in range(len(t))):return True
 return False
def occurrences(seq,pat):
 m=len(pat)
 return sum(seq[i:i+m]==pat for i in range(len(seq)-m+1))
groups=[list(g) for p,g in groupby(locrows,key=lambda r:r[3])]
ordered_report={}
for c in ('old_v17','old_v20_raw','old_v20_coalesced'):
 t=[column(x,c) for x in locrows]
 ix=[i for i in combinations(range(len(t)),len(target)) if [t[j] for j in i]==target]
 tie=Counter(count_emb([column(r,c) for single in order for r in single]) for order in product(*[list(permutations(g)) for g in groups]))
 seqs={u:[column(r,c) for r in v] for u,v in panels.items()}
 ordered_report[c]={'selected_in_fixed_sort':[[j+1 for j in a] for a in ix],
  'selected_units_and_positions':[[(locrows[j][1],locrows[j][3],locrows[j][4]) for j in a] for a in ix],
  'all_merged_candidate_rows_have_nonNULL_old_v20':all(r[8] is not None for r in locrows),
  'embeddings_by_tie_policy':dict(sorted(tie.items())),'linear_inside_single_unit':sum(occurrences(seq,target) for seq in seqs.values()),
  'cyclic_inside_single_unit':sum(cyclic(seq) for seq in seqs.values()),
  'deletion_inside_single_unit':sum(bool(count_emb(seq)) for seq in seqs.values() if len(seq)>=len(target)),
  'wheel_exact_labels':sum([column(r,c) for r in panels['f69v','L',n]]==[rowmap[n]] for n in rowmap),
  'six_surface_forms':[[column(r,c) for r in panels['f69v','L',n]] for n in targets],
  'f102v2_first_two_body':[column(r,c) for r in panels['f102v2','P1',1][:2]],
  'f102v2_plant_label':[column(r,c) for r in panels['f102v2','L2',1]],
  'native_KT_f70r1_I_position1':[j+1 for j in range(len(seqs['f70r1','I',1])-1) if seqs['f70r1','I',1][j:j+2]==['kuda','tusa']],
 }
assert ordered_report['old_v17']['wheel_exact_labels']==22
assert ordered_report['old_v20_coalesced']['wheel_exact_labels']==0
assert ordered_report['old_v20_coalesced']['selected_in_fixed_sort']==[[4,5,6,8,9,10,12,13,15,17,18,19,20]]
assert ordered_report['old_v20_raw']==ordered_report['old_v20_coalesced']
assert ordered_report['old_v17']['embeddings_by_tie_policy']=={0:96}
assert ordered_report['old_v20_coalesced']['embeddings_by_tie_policy']=={0:48,1:48}
# Analytic cyclic counting independent of selecting a set of six numbers at a time.
# Each ordered composition of 28 into six positive distances can be anchored at each
# of 28 positions. Each six-subset is counted six times by choice of its starting member.
def cyclic_gaps(a,n=28):
 return [b-a for a,b in zip(a,a[1:]+(n+a[0],))]
g=Counter()
for x in combinations(range(1,28),5):
 c=(0,)+x+(28,)
 dif=[j-i for i,j in zip(c,c[1:])]
 g.update({'total':1, 'at_least_a_4':int(4 in dif), 'all_3_to_5':int(all(3<=i<=5 for i in dif)),'all_exact_4':int(dif==[4]*6)})
assert all(z*28%6==0 for z in g.values())
gap_report={k:v*28//6 for k,v in g.items()}
assert list(gap_report.values())==[376740,189168,98,0]
# Independently unfold the manuscript's native H labels using only literal EVA.
with zipfile.ZipFile(inp/'m30kb2.zip') as z:
 H=z.read('data/voynich_eva_transcription.txt').decode('latin1')
def lex(s):
 return [w if re.fullmatch('[a-z]+',w) else '?' for w in s]
def hparse():
 found={}
 for line in H.splitlines():
  q=re.match(r'^<f69v\.L\.(\d+);H>(.*)$',line)
  if not q:continue
  n,t=q.groups();t=re.sub(r'\{[^}]*\}','',t.strip()).replace('!','').strip('-=.')
  found[int(n)]=lex(re.split(r'[.\-=]+',t)) if t else []
 return found
h=hparse()
assert tuple(sorted(h))==tuple(range(1,29))
label_alignment={}
for key,name in [('IT','structure/IT2a-n.txt'),('VT','structure/VT0e-n.txt'),('ZL','ZL3b-n.txt'),('RF','structure/RF1b-e.txt')]:
 raw=(inp/name).read_bytes().decode('latin1')
 r={}
 for line in raw.splitlines():
  q=re.match(r'^<f69v\.(\d+),.Ri>\s*(.*)$',line)
  if not q:continue
  n,t=q.groups();t=re.sub(r'<[^>]*>','',t.replace('<->','.')).replace('{','').replace('}','').strip('.')
  t=re.sub(r'\[[^\]]*\]','?',t)
  r[int(n)]=lex(t.split('.')) if t else []
 assert set(r)==set(range(4,32))
 rank=sorted((sum(h[k]==r[(start-4+(k-1)*sign)%28+4] and '?' not in h[k] for k in h),start,sign)
   for start in range(4,32) for sign in (-1,1))
 label_alignment[key]={'n_exact':rank[-1][0],'first_locus':rank[-1][1],'direction':rank[-1][2],'next_best':rank[-2][0]}
 assert rank[-1][1:]==(7,1) and rank[-1][0]>rank[-2][0]
# Use the raw word masks and a separately eyeballed hub of each section.
# This evaluates ordinary and robust scores, not a color-dependent alignment.
W=defaultdict(list); boxes={}
with zipfile.ZipFile(inp/'glyph.zip') as z:
 for q in csv.DictReader(StringIO(z.read('glyph-map/words.tsv').decode()),delimiter='\t'):
  if q['page'] not in ('f69v','f70r1'):continue
  n=int(q['locus'].split('.')[1])
  b=tuple(int(q['ink_'+x]) for x in ('x0','y0','x1','y1'))
  if q['page']=='f69v' and n>=4:
   W[n].append(((b[0]+b[2])/2,(b[1]+b[3])/2))
  if q['word_id'] in ('f70r1.15.w1','f70r1.6.w2','f70r1.13.w1'):
   boxes[q['word_id']]={'xyxy':b,'source_trust':q['trust']}
assert len(W)==21 and len(boxes)==3
reader=json.loads((src/'READERS.json').read_text())
def dist(a,b):return abs((a-b+180)%360-180)
def reg(x,y,arr,fn):
 ang={n:math.degrees(math.atan2(mean(a for a,b in q)-x,y-mean(b for a,b in q)))%360 for n,q in W.items()}
 return sorted((round(fn(dist(theta,arr[(st+sign*(n-4))%28])for n,theta in ang.items()),5),st,sign)
    for st in range(28) for sign in (-1,1))[:2]
photo=np.asarray(Image.open(inp/'f69v+f70r.jpg').convert('RGB'),dtype=np.int16)
measure={}
for who,t in reader.items():
 a=t['degrees']; c=t['main']
 center1=(1905,1745); center2=(1891,1728)
 per_center={}
 for q,center in (('visually_recentered',center1),('source_reader',center2)):
  v,u=center
  fit1=reg(v,u,a,mean);fit2=reg(v,u,a,median)
  assert fit1[0][1:]==(22,1) and fit2[0][1:]==(22,1)
  mapping={n:(fit1[0][1]+fit1[0][2]*(n+2))%28 for n in targets}
  out=[]
  for lo,hi in ((250,320),(280,350),(310,370)):
   values=[]
   for n in targets:
    phi=np.deg2rad(np.array([a[mapping[n]]-1,a[mapping[n]],a[mapping[n]]+1]))[None,:]
    r=np.arange(lo,hi)[:,None]; X=np.rint(v+np.sin(phi)*r).astype(int); Y=np.rint(u-np.cos(phi)*r).astype(int)
    px=photo[Y,X]
    values.append(round(float(np.median(px[:,:,2]-px[:,:,0])),2))
   out.append({'radii':[lo,hi],'median_B_minus_R_by_target':values,'n_over_threshold_10':sum(v>10 for v in values)})
  per_center[q]={'hub':center,'fit_mean':fit1,'fit_median':fit2,'stem_color_proxy':out}
 def view(st,sgn):
  m={n:c[(st+sgn*(n-1))%28] for n in claim}
  return {'observed_6':''.join(m[n]for n in targets),'blue_6':sum(m[n]=='B' for n in targets),'match_13':sum(m[n]==claim[n]for n in claim)}
 measure[who]={'colored_stem':{'printed_CCW':view(27,-1),'alternative_top_side':view(0,-1),'label_aligned':view(25,1)},'objective_checks':per_center}
 assert measure[who]['colored_stem']['printed_CCW']=={'observed_6':'BGGBGB','blue_6':3,'match_13':8}
 assert measure[who]['colored_stem']['label_aligned']==measure[who]['colored_stem']['printed_CCW']
out={'freeze':sha((src/'SHA256SUMS').read_bytes()),'archive_old_db_tokens':len(all_rows),'archive_old_db_sha256':sha(old),
 'v7_manifest_db_sha256_not_observed':claimed_v7,'sample_length':len(target),'merged_rows':len(locrows),'sample_choice_space':math.comb(len(locrows),len(target)),
 'literal_db_analysis':ordered_report,'original_h_order_to_ivtff':label_alignment,
 'gap_counts_independent_compositions':gap_report,'ordinal_sample_gaps':cyclic_gaps(targets),
 'observed_wheel_color_geometry':measure,'first_3_sample_boxes':boxes}
print(json.dumps(out,indent=2,ensure_ascii=False))
