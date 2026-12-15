from pathlib import Path
from itertools import product
from collections import Counter
import math,json,re
from sources import data

P=Path(__file__).resolve().parent
ge=json.loads((P/'geometry.json').read_text())['panels']
ob=json.loads((P/'observations.json').read_text())
fo=json.loads((P/'foxton.json').read_text())

def matches_points(centres,markers,h):
 out={}
 for k,c in centres.items():
  if c is None:out[k]=None;continue
  if not markers:out[k]=[];continue
  d=[(name,math.dist(c,(x,y))) for x,y,name in markers]
  out[k]=[{'mark':a,'distance_px':round(b,3)} for a,b in sorted(d,key=lambda x:x[1]) if b<=2*h]
 return out

def read(f):
 D={}
 for l in data(f).decode('latin-1').splitlines():
  m=re.match(r'^<([^,]+),.(..)>\s*(.*)',l)
  if m and m[1].split('.')[0] in ('f67v2','f70r2'):
   s=re.sub(r'<[^>]*>','',m[3].replace('<->','.'))
   D[m[1].split('.')[0],m[2],int(m[1].split('.')[1])]=s
 return D

def main():
 source=ge['O-2-5-f193r'];pt=ob['O-2-5-f193r']
 prose=pt['fixed_prose_193r']['loci']+pt['held_prose_193v']['loci']
 refs=set(x for l in prose for x in l)
 candidates=[(x,y,p) for x,y,p,q in source['reference_candidate_points'] if q=='confirmed' and p in refs]
 strict=matches_points(source['zones'],candidates,source['local_h'])
 broad=matches_points(source['terminal_only'],candidates,source['local_h'])
 sts={str(h):matches_points(source['zones'],candidates,h) for h in [*source['bbox_h_range'],source['local_h']]}
 # Sensitivity ONLY: test how much uncertainty can move the control.
 uncertain=[(x,y,p) for x,y,p,q in source['reference_candidate_points'] if p in ('e','i','f') and p in refs]
 with_uncertain=matches_points(source['zones'],candidates+uncertain,source['local_h'])

 # Synthetic sensitivity: insert 1 geometric address at each V slot; use actual
 # geometry to test how many of those points are geometrically closer than 2h.
 # This assesses only coordinate detection and correct role labeling by construction.
 natives={}
 for n in ['V-f67v2','V-f70r2']:
  g=ge[n];q=ob[n]
  eligible={k:v for k,v in g['zones'].items() if v is not None}
  assert sorted(eligible)==sorted(q['strict'])
  hs=g['local_h']; H=2*hs
  markers=[(*xy,k) for k,xy in eligible.items()]
  double=matches_points(eligible,markers,hs)
  inter=[]
  for i,(p,(x,y)) in enumerate(eligible.items()):
   if i==0:continue
   cx,cy=eligible['Z0-center'];dx,dy=x-cx,y-cy
   for sign in [-1,1]:
    a=math.pi/4*sign; xx=cx+math.cos(a)*dx-math.sin(a)*dy;yy=cy+math.sin(a)*dx+math.cos(a)*dy
    inter.append((xx,yy))
  ref={f'A{i}':x for i,x in enumerate(inter)}
  diagonal_synth=matches_points(ref,markers,hs)
  natives[n]={
   'strict_zones_measurable':len(eligible),
   'strict_zones_missing_unsupported':len(g['zones'])-len(eligible),
   'dedicated_marks':len(q['independent_compass_point_ids']),
   'aux_check_sectors':len(g['terminal_only']),
   'direct_mark_prose_links':q['prose_links'],
   'artificial_true_mark_replay':sum(bool(v) for v in double.values()),
   'artificial_adjacent45_positions':len(diagonal_synth),
   'artificial_adjacent45_hits':sum(bool(v) for v in diagonal_synth.values())
  }
 Z=read('ZL3b-n.txt');I=read('IT2a-n.txt')
 RS=[]
 for name,dat in [('ZL',Z),('IT',I)]:
  line=next(x for (p,k,i),x in dat.items() if (p,k,i)==('f67v2','Ro',15))
  surrounding=[x for (p,k,i),x in dat.items() if p=='f67v2' and k=='Pb']
  count=sum(w=='o' for x in surrounding for w in re.split('[.,]',x))
  RS.append({'edition':name,'f67v2_15_starts_as_separate_token_o':line.startswith('o.'),'f67v2_15_first_unit':line.split('.')[0],'Pb_lines':len(surrounding),'free_token_o_adjacent_Pb':count})
 assert len(fo['disambiguated'])==14
 first=fo['disambiguated'][0]; second=fo['disambiguated'][1]
 shift=first.index(second[0])
 pred=[[first[(i+j*shift)%7] for i in range(7)] for j in range(14)]
 known=sum(a==b for r,p in zip(fo['disambiguated'][:7],pred[:7]) for a,b in zip(r,p))
 held=sum(a==b for r,p in zip(fo['disambiguated'][7:],pred[7:]) for a,b in zip(r,p))
 colour_flip=sum(a!=b for r,p in zip(fo['read_color_by_row'][:7],fo['read_color_by_row'][7:]) for a,b in zip(r,p))
 result={
  'source_whole_register_distinct_confirmed':sorted(x[-1] for x in candidates),
  'source_exact_geometry_registered_matches':strict,
  'source_exact_geometry_distinct_count':len({m['mark'] for hits in strict.values() for m in hits}),
  'source_terminal_sensitivity_matches':broad,
  'source_if_uncertain_e_f_i_are_admitted_sensitivity_only':{
   'zones':with_uncertain,'distinct_count':len({m['mark'] for hits in with_uncertain.values() for m in hits})},

  'source_h_sensitivity':{h:len({m['mark'] for hits in a.values() for m in hits}) for h,a in sts.items()},
  'source_threshold_4_strict_references_passes':len({m['mark'] for hits in strict.values() for m in hits})>=4,
  'native_geometry_roles':natives,
  'south_baseline_o_check':RS,
  'nonastronomical_controls':[ob[k] for k in ['O-2-5-f029v','V-f99v']],
  'foxton_calibration':{'shift':shift,'first_7_rows_matches':known,'next_7_rows_matches':held,'cells_per_block':49,'counterpart_ink_color_flips':colour_flip}
 }
 (P/'results.json').write_text(json.dumps(result,indent=2,sort_keys=True)+'\n')
 print(json.dumps(result,indent=2,sort_keys=True))
if __name__=='__main__':main()
