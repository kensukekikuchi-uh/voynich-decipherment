#!/usr/bin/env python3
"""Word-boundary and historical-grammar review of independently frozen round39-nom."""
from collections import Counter, defaultdict
from itertools import groupby, product
from pathlib import Path
import hashlib, json, re, sys
from PIL import Image, ImageFilter

R=Path(sys.argv[1])
A=Path(sys.argv[2])
assert hashlib.sha256((A/'SHA256SUMS').read_bytes()).hexdigest()=='74f7db9a38d928c68393093683f52d4b846233220d9fdd2ff9788bcb3527f319'
for ln in (A/'sources.txt').read_text().splitlines():
 _,n,h,url=ln.split()
 assert hashlib.sha256((R/n).read_bytes()).hexdigest()==h,n
EXPOSED={1,2,3,21,36,41,68,77,96,37,42,83,84,115}
EVA='daiin'
PRIMARY='dchaiin'
EG=[('f36v','pcharasy'),('f77v','sosoral'),('f96v','teo'),('f68r3','doaro'),('f21r','pchor'),('f21r','oeeockhy'),('f41v','keerodal'),('f3v','koaiin'),('f1r','dchaiin'),('f1r','daiin'),('f2r','kydainy'),('f1r','ydaraishy')]
KNOWN={w for f,w in EG}
FILES={'ZL':'ZL3b-n.txt','RF':'RF1b-e.txt','IT':'IT2a-n.txt','VT':'VT0e-n.txt'}
PICK=['f89r2.8','f35v.12','f1r.28']
all_edges={}
all_runs={}
selected={}
book_summary={}
def num(s):return int(re.match(r'f(\d+)',s)[1])
def tokens(s):
 # Preserve slots on either side of the illustration boundary; do not bridge it.
 form=re.sub(r'^<%>|<\$>$','',s.strip()).strip('. ')
 groups=[p.split('.') for p in form.split('<->')]
 sep=[sum(map(len,groups[:i]))for i in range(1,len(groups))]
 return [w for a in groups for w in a],set(sep)
for code,file in FILES.items():
 rows=defaultdict(list)
 for s in (R/file).read_text(encoding='latin1').splitlines():
  if (x:=re.match(r'^<(f[\d]+[rv][\d]*\.[\d]+),.(\w+)>\s+(.+)$',s)):
   rows[x[1]].append((x[2],*tokens(x[3])))
 duplicate=sum(len(a)>1 for a in rows.values())
 one={p:a[0]for p,a in rows.items()if len(a)==1}
 e=set(); runs=set()
 for loc,(kind,units,breakpoints) in one.items():
  if kind!='P0':continue
  start=0
  for end in sorted(breakpoints|{len(units)}):
   words=units[start:end]
   nth=units[:start].count(EVA); p=start
   for same, seq in groupby(words,key=lambda x:x==EVA):
    size=sum(1 for _ in seq)
    if same:
     if size>=2:runs.add((loc,nth+1,size,p+1))
     for j in range(p,p+size):
      for direction in [-1,1]:
       k=j+direction
       if start<=k<end and re.fullmatch(r'[a-z]+',units[k]):
        e.add((loc,nth+j-p+1,j+1,direction,units[k]))
     nth+=size
    p+=size
   start=end
 selected[code]={l:{'type':one[l][0],'prefix':one[l][1][:7]}for l in PICK}
 locs=sum(any(loc.rsplit('.',1)[0]==leaf and w in al for loc,(_,al,_) in one.items())for leaf,w in EG)
 all_edges[code]=e; all_runs[code]=runs
 book_summary[code]={'matched_examples_on_named_face':locs,'reserved_edges':sum(num(t[0])not in EXPOSED for t in e),
 'maximal_runs_all':len(runs), 'maximal_runs_reserved':sum(num(t[0])not in EXPOSED for t in runs),
 'runs_of_three_or_more':sorted([t for t in runs if t[2]>=3]),'ambiguous_duplicate_locations':duplicate}
s=set.intersection(*all_edges.values())
p=set.intersection(*all_runs.values())
def brief(z):
 ks=sorted(v for v in z if v[-1]in KNOWN and num(v[0])not in EXPOSED)
 return {'reserved_edges':sum(num(t[0])not in EXPOSED for t in z),'known':len(ks),
 'known_nonself':list(v for v in ks if v[-1]!=EVA),'self_pair_locations':sorted({v[0]for v in ks if v[-1]==EVA})}
strict=brief(s)
assert strict=={'reserved_edges':538,'known':10,'known_nonself':[],'self_pair_locations':['f25r.5','f32v.8','f5v.3','f78r.35','f89r2.8']}
assert (len(p),sum(num(t[0])not in EXPOSED for t in p))==(6,4)
# Secondary identity check: do not require same absolute dot index if ordinal of the same target within line agrees.
loose=brief(set.intersection(*[{(a,b,d,w)for a,b,c,d,w in e}for e in all_edges.values()]))
loose_runs=set.intersection(*[{(a,b,n)for a,b,n,p in r}for r in all_runs.values()])
assert loose['known_nonself']==[]
assert not any(t[2]>=3 for t in loose_runs)
# Historical periods: parse surface tokens, disjoint multiword spans, and no sentence crossing.
french={}
for lang in ['fro','frm']:
 surface=sentences=eligible=0;catches=[]
 for name in ['train','dev','test']:
  src=(R/f'm39{lang}-{name}.conllu').read_text(encoding='utf8')
  current_doc='?'
  for block in re.split(r'\n\s*\n',src.strip()):
   meta={}
   records=[]
   covers=[]
   for line in block.splitlines():
    if line.startswith('#'):
     if ' = 'in line:
      k,val=line[2:].split(' = ',1)
      meta[k]=val
     continue
    f=line.split('\t')
    if re.fullmatch(r'\d+-\d+',f[0]):
     a,b=map(int,f[0].split('-'));covers.append((a,b,f[1]))
    elif f[0].isdigit():
     records.append((int(f[0]),f[1],f[3]))
   current_doc=meta.get('doc_id',meta.get('newdoc id',current_doc))
   joined=sorted([(a,u,'MWT')for a,b,u in covers]+[(k,z,t) for k,z,t in records if not any(a<=k<=b for a,b,u in covers)])
   if not joined:continue
   sentences+=1;surface+=len(joined);eligible+=len(joined)-1
   for j,(u,v) in enumerate(zip(joined,joined[1:])):
    if (u[1].lower(),v[1].lower())!=('au','nom'):continue
    bef=joined[max(0,j-2):j]; aft=joined[j+2:j+5]
    out={'doc':current_doc,'sent_id':meta.get('sent_id'),'split':name,
         'before_surface':[tuple(z[1:])for z in bef], 'after_surface':[tuple(z[1:])for z in aft]}
    if current_doc.startswith('Jehpar'):
     assert tuple(bef[-2][1:])==('pour','ADP') and aft[0][1:] == ('du','MWT')
     assert aft[1][1:]==('roy','NOUN') and [(z,t)for p,z,t in records if p in (14,15,16)]==[('de','ADP'),('le','DET'),('roy','NOUN')]
    catches.append(out)
 french[lang]={'sentences':sentences,'surface_units':surface,'adjacent_positions_within_sentence':eligible,'attestations':catches}
assert ((french['fro']['surface_units'],len(french['fro']['attestations'])),(french['frm']['surface_units'],len(french['frm']['attestations'])))==((237750,0),(155379,2))
# Local contrast under horizontal and tilted axes. Relative position is kept, never avoid a neighboring ink spot.
orig=(895,800,1865,892)
im=Image.open(R/'m39_89top.jpg').crop(orig).getchannel('G')
W=[(122,186),(306,370),(518,582),(699,753),(744,778),(817,881)]
B=[(28,75),(33,71),(30,80)]
T=[130,140,150]
def maxblank(A,depth,contrast,maxdark,slope):
 lo,hi=depth
 mask=[]
 for x in range(A.width):
  dy=round((x-485)*slope)
  aa,bb=max(0,lo+dy),min(A.height,hi+dy)
  ct=sum(A.getpixel((x,y))<contrast for y in range(aa,bb))
  mask.append(ct<=maxdark)
 return [max([sum(1 for _ in s)for k,s in groupby(mask[l:r]) if k]or[0])for l,r in W]
def summary(allv):
 mm=[min(v[0:3]+v[5:]) for v in allv]
 ss=[max(v[3:5])for v in allv]
 get=lambda j:[min(v[j]for v in allv),max(v[j]for v in allv)]
 return {'n_settings':len(allv), 'n_o_px':get(3),'o_d_px':get(4),
 'each_major_gap_px_range':[min(min(v[:3]+v[5:])for v in allv),max(max(v[:3]+v[5:])for v in allv)],
 'min_major_minus_max_minor_range':[min(a-b for a,b in zip(mm,ss)),max(a-b for a,b in zip(mm,ss))],
 'both_minor_smaller_than_all_four_major':sum(a>b for a,b in zip(mm,ss))}
base=im.filter(ImageFilter.GaussianBlur(1.2))
ori=[maxblank(base,b,t,1,0)for b,t in product(B,T)]
source=json.loads((A/'spacing.json').read_text())
assert ori==[[d['width']for d in row['measure']]for row in source['bands']]
measure_all=[]
for blur,maxdark,slope in product([0.0,1.2],[0,1,2],[-.02,0,.02,.04,.06]):
 J=im.filter(ImageFilter.GaussianBlur(blur))
 obs=[maxblank(J,b,t,maxdark,slope)for b,t in product(B,T)]
 measure_all.append(((blur,maxdark,slope),obs))
side={'frozen':summary(ori),
 'frozen_contrast_and_blur_axes_0_to_0_06':summary([v for x,p in measure_all if x[0]==1.2 and x[1]==1 and x[2]>=0 for v in p]),
 'frozen_contrast_and_blur_all_axes':summary([v for x,p in measure_all if x[0]==1.2 and x[1]==1 for v in p]),
 'blurred_all_settings':summary([v for x,p in measure_all if x[0]==1.2 for v in p]),
 'unblurred_all_settings':summary([v for x,p in measure_all if x[0]==0 for v in p]),
 'per_setting':[{'blur':x[0],'maxdark':x[1],'axis_slope':x[2],**summary(p)}for x,p in measure_all]}
out={'books':book_summary,'selected_raw':selected,
     'strict_common':strict,'loose_common_book_slot_ignored':loose,
     'strict_runs':[list(z)for z in sorted(p)],'loose_runs':[list(z)for z in sorted(loose_runs)],
     'french':french,'spacing':side}
print(json.dumps(out,ensure_ascii=False,indent=2,sort_keys=True))
