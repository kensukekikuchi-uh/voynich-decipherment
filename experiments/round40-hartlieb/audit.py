import hashlib,re,json,os,itertools,statistics
from pathlib import Path
root=Path(os.environ['VOY_MARG_DATA'])
x=json.load(open("marks.json"))
author=(root/'m40cgm.md').read_text().splitlines()[58]
auth=re.search(r' (a–b–.*?–r) with',author)[1]
gloss=auth.replace('[','').replace(']','').replace('–','')
exposed=re.sub(r'\[.*?\]','',auth).replace('–','')
assert len(gloss)==18 and len(exposed)==14
davis=[q.split() for q in open('../round5-f1r/editorial.txt') if not q.startswith('#')]
records=[q.split() for q in open('../round5-f1r/readerC.txt') if not q.startswith('#')]
pts={q[1]:int(q[0]) for q in records if q[1] in list('abcdefop')}
upper=[pts[k] for k in 'abcdef']
step=pts['p']-pts['o']
post=[pts['p']+i*step for i in range(3,9)]
def measure(mask):
 ans=dict(on_post_pairs=[],on_known_pairs=[],pair_count_by_window=[])
 for n,offset in enumerate(x['windows']):
  x1,x2=([q[1]+offset for q in x[t][n] if q[0]<260 and q[2] in mask] for t in ['structure','language'])
  candidates=sorted((abs(v-w),v,w) for v,w in itertools.product(x1,x2) if abs(v-w)<=75)
  seen1=set();seen2=set()
  for cost,v,w in candidates:
   if v not in seen1 and w not in seen2:seen1.add(v);seen2.add(w)
  ans['pair_count_by_window'].append(len(seen1))
  for field,grid in [('on_post_pairs',post),('on_known_pairs',upper)]:
   for g in grid:
    if any(abs(v-g)<=75 and abs(w-g)<=75 for v,w in itertools.product(x1,x2)):ans[field].append(g)
 return ans
r=dict(visible=exposed,r_after_adding_lmn=gloss.replace('j',''),r_including_j=gloss,davis_table_rows=len(davis),davis_slots_left=len(davis)-1,davis_after_r=[v[0] for v in davis[18:]],upper=upper,upper_step=statistics.median([b-a for a,b in zip(upper,upper[1:])]),p=pts['p'],op_step=step,post=post,strict=measure("F"),tentative_inclusive=measure("FT"),physical_cgm_counts={k:[len(s.split()) for s in x['cgm7958'][k]] for k in ['text','validation']})
print(json.dumps(r,indent=1))
