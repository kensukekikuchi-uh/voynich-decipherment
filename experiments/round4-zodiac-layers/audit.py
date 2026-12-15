from pathlib import Path
from collections import Counter, defaultdict
from statistics import median
from itertools import combinations,product
import argparse,math,json,re
from sources import data

HERE=Path(__file__).resolve().parent
D=json.loads((HERE/'geometry.json').read_text())['data']

def api(f):
 return json.loads(data(f'{f}.json'))

def rectdist(box,q):
 l,t,r,b=box;x,y=q
 return math.hypot(max(l-x,x-r,0),max(t-y,y-b,0))

def center(b):return ((b[0]+b[2])/2,(b[1]+b[3])/2)
def points(row):
 x,y=row['center']; u,v=center(row['month_box']); dx,dy=u-x,v-y
 return {'actual':(u,v),'mirror':(x-dx,y+dy),'clockwise':(x-dy,y+dx),'counterclockwise':(x+dy,y-dx)}
def primary_role(line,row):
 code=line[0].split('.')[1]
 if line[1]=='C':
  return 'medallion_circle' if code==row['circ'] else 'outer_circle'
 if line[1]=='L':
  return 'internal_star_label' if code in row['inside_star_loci'] else 'external_star_label'
 return 'other'
def tidy(w):
 if not isinstance(w,str) or re.search(r'[?*\[\]@{}!%<>]',w):return None
 w=w.replace('.',' ').replace(',',' ').strip()
 if not re.fullmatch('[a-z]+',w):return None  # no forced cross-edition splitting
 return re.sub(r'ckh|cth|cph|cfh|sh|ch',lambda m:dict(ckh='K',cth='T',cph='P',cfh='F',sh='S',ch='C')[m[0]],w)
def ranking(f,row,exclude=(),safe=False):
 d=api(f); G=defaultdict(list);lines=d['lines']; words=d['words']
 for w_idx,_glyph,box,tier,_conf,_trust in d['glyphs']:
  if box and (not safe or tier in ['T1','TA']):G[w_idx].append(box)
 cand=[]
 for i,bx in G.items():
  w=words[i]; ln=lines[w[1]]
  if w[0] in exclude:continue
  cand.append({'id':w[0],'line':ln[0],'role':primary_role(ln,row),'glyphs':bx,'box':w[2],'lex':w[3:6]})
 # Compact width/height minimum downweights ascenders and angular orientation.
 # Width/height chosen by geometry; no glyph names used for h.
 ref=[b for e in cand if e['role']=='medallion_circle' or row['circ'] is None and e['role']=='outer_circle' for b in e['glyphs']]
 h=median(min(b[2]-b[0],b[3]-b[1]) for b in ref) if ref else 1
 assert h>0
 result={}
 for k,q in points(row).items():
  ranked=[]
  for e in cand:
   distance=min(rectdist(b,q) for b in e['glyphs'])
   box=min(e['glyphs'],key=lambda b:rectdist(b,q))
   ranked.append((distance,box,e))
  ranked.sort(key=lambda k:(k[0],k[2]['id']))
  result[k]=[dict(x[2],distance=round(x[0],3),distance_h=round(x[0]/h,4),nearest_box=x[1]) for x in ranked[:5]]
 return h,result

def main():
 cli=argparse.ArgumentParser();cli.add_argument('--evidence',action='store_true');opt=cli.parse_args()
 ranking_results={}
 review_path=HERE/'review.json'
 review=json.loads(review_path.read_text()) if review_path.exists() else {}
 print('folio, median glyph-box short dimension, closest preliminary nearest roles at month/mirror/cw/ccw')
 for f,row in D.items():
  h,r=ranking(f,row,review.get(f,{}).get('exclude',[]))
  h_ref,r_safe=ranking(f,row,review.get(f,{}).get('exclude',[]),safe=True)
  if h_ref==1:h_ref=None
  record={'h_px':h,'slug':f,'positions':points(row),'raw':r,'tier_safe':r_safe,'h_safe_px':h_ref}
  if f in review:
   result1={}
   for k,word in zip(points(row),review[f]['select']):
    result1[k]=next((e for e in r[k] if e['id']==f'{f}.{word}'),None)
    if word is not None: assert result1[k],(f,k,word) 
   record['guarded']=result1
  ranking_results[f]=record
  print(f,h,' '.join(f"{k}:{x[0]['id']}/{x[0]['role']}/{x[0]['distance']/h:.2f}" for k,x in r.items()))
 out=HERE/'ranked.json'
 if opt.evidence:out.write_text(json.dumps(ranking_results,sort_keys=True,indent=2)+'\n')
 if len(review)!=len(D):return
 # Only visually confirmed nearest box; if two candidates are unresolved we censor the single-word result.
 complete=[f for f,a in D.items() if a['set']=='full']
 pp=list(points(next(iter(D.values()))))
 primary={p:Counter(review[f]['role'][i] for f in complete) for i,p in enumerate(pp)}
 half=['f70v1','f71r','f71v','f72r1']
 def pairscore(a,b,p='actual',q='actual'):
  lhs=ranking_results[a]['guarded'][p];rhs=ranking_results[b]['guarded'][q]
  if not lhs or not rhs: return None
  v=list(zip(lhs['lex'][:2],rhs['lex'][:2]))
  values=[(tidy(l),tidy(r)) for l,r in v]
  # Faithful pair comparison must agree under both independent transcriptions.
  return {'values':values,'IT_and_ZL_both_equal':None if any(a is None or b is None for a,b in values) else all(a==b for a,b in values)}
 pairs=[]
 for i,j in combinations(range(4),2):
  a,b=half[i],half[j]
  pairs.append({'pair':[a,b],'same_month':i//2==j//2,'month':pairscore(a,b),'both_mirror':pairscore(a,b,'mirror','mirror')})
 # Separate candidate-set sensitivity from the one-word result. Lists were fixed by photograph.
 def word(id,f):
  return next(x[3:5] for x in api(f)['words'] if x[0]==f'{f}.{id}')
 taur=[(a,b,word(a,'f71v'),word(b,'f72r1')) for a,b in product(review['f71v']['candidate_month'],review['f72r1']['candidate_month'])]
 taur_equal=sum(all(tidy(l) is not None and tidy(l)==tidy(r) for l,r in zip(a,b)) for _,_,a,b in taur)
 # Place a detectable heading at the true month point, then inspect whether fixed
 # decoy anchors also count it simply because they are nearby (not independent).
 positive={}
 for f in complete:
  g=ranking_results[f];q=g['positions']['actual'];h=g['h_px']
  positive[f]={p:int(math.dist(q,r)<=2*h) for p,r in g['positions'].items()}
 posr=[sum(v.values())/4 for v in positive.values()]
 def power(n):return {str(p):1-(1-p)**n for p in [.05,.10,.2,.3,.5]}
 out={
  'roles_nearest_any_dist_full':primary,
  'nearest_role_method':'manual image group confirmation, not assigned by single inferred word',
  'word_distance_unidentified_by_position':{p:sum(ranking_results[f]['guarded'][p] is None for f in complete) for p in pp},
  'taurus_prespecified_neighbor_sets':{'pairs':len(taur),'same_under_both_editions':taur_equal,'sets':{f:review[f]['candidate_month'] for f in ['f71v','f72r1']},'exploratory_under_position_uncertainty':True},
  'planted_heading_at_actual_point_positive':{'actual':sum(v['actual'] for v in positive.values()),'mirror':sum(v['mirror'] for v in positive.values()),'cw':sum(v['clockwise'] for v in positive.values()),'ccw':sum(v['counterclockwise'] for v in positive.values()),'by_folio':positive,'common_null_rate_by_folio':posr},
  'if_sagittarius_hidden_not_counted_parallel':{'n':7,'detection_if_per_sign_p':power(7),'upper_bound_95':1-.05**(1/7)},

  'full_within_h':{str(k):{p:sum(ranking_results[f]['guarded'][p] is not None and ranking_results[f]['guarded'][p]['distance_h']<=k for f in complete) for p in points(next(iter(D.values())))} for k in [1,2,3]},
  'nearest_anywhere_above_role_is_not_a_dedicated_heading':True,
  'inside_dedicated_primary_total':sum(review[f]['dedicated_in_centre'] for f in complete),
  'preregistered_actual_dedicated_within_2h':sum(review[f]['dedicated_near_month'] for f in complete),
  'paired_nearest':pairs,
  'power_if_per_sign_detectable_p':power(len(complete)),
  'zero_of_N_one_sided_upper_95_independent_detectable_frequency':1-.05**(1/len(complete)),
  'if_exactly_k_aligned_near_heading_across_independent_pages_best_rank_permutation_p':{str(k):{'four_nominal_positions':.25**k, 'min3_distinct_positions':(1/3)**k} for k in range(1,5)},
  'two_duplicate_pairs_minimum_exact_p':1/3
 }
 (HERE/'results.json').write_text(json.dumps(out,sort_keys=True,indent=2)+'\n')
 print(json.dumps(out,sort_keys=True,indent=2))
if __name__=='__main__': main()
