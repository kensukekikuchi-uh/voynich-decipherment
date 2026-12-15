from ava import *
from math import factorial
ex=load('examples.json')
main=[k for k in ex if ex[k].get('headline')];extra=[k for k in ex if k not in main]
def tidy(x):return x.replace(' ','')
def matrix_prob(mat,names,length_constrained):
 # Exact distribution by DP over columns; every allowed reassignment once.
 n=len(mat);states={(0,0):1}; own=sum(mat[i][i] for i in range(n))
 for i,row in enumerate(mat):
  fresh=Counter()
  for (mask,z),cnt in states.items():
   for j,v in enumerate(row):
    if mask&(1<<j):continue
    if length_constrained and len(names[i])!=len(names[j]):continue
    fresh[(mask|(1<<j),z+v)]+=cnt
  states=fresh
 dist={z:c for (mask,z),c in sorted(states.items())}
 expected=1
 if length_constrained:
  for c in Counter(map(len,names)).values():expected*=factorial(c)
 else:expected=factorial(n)
 assert expected==sum(dist.values())
 return {'self':own,'all':expected,'at_least':sum(c for z,c in dist.items() if z>=own),'hist':dist}
def pre():
 results={}
 for p,d in ex.items():
  a,b=map(tidy,(d['goal'],d['target']))
  r={'extra':list((Counter(a)-Counter(b)).elements()),'lacking':list((Counter(b)-Counter(a)).elements()),'anagram':bag(a)==bag(b)}
  for k in ['readerA','readerB']:
   if not d.get(k):r[k]=None;continue
   r[k]={m:sorted(ava(d[k].split(),m)) for m in MODES}
  if 'lines' in d:r['both_readers_exact']=all(d.get(k) and ava(d[k].split(),'strict')=={a} for k in ['readerA','readerB'])
  results[p]=r
 return results
def run(s):
 rows=corpus(s)
 out={}
 for mode in MODES:
  # Aggregate counts for two primary predictions; do not save other-folio plaintext.
  all_hits={k:defaultdict(Counter) for k in main}
  series={p:defaultdict(list) for p in ex}
  win=Counter();pages=defaultdict(set)
  for p,words in rows.items():
   for loc,seq in windows(words):
    if p not in ex and mode!='strict':continue
    win[('clean',len(seq))]+=1
    vals=ava(seq,mode)
    if not vals:continue
    win[('mapped',len(seq))]+=1
    if p in ex:series[p]['folio'].append((loc,seq,vals))
    if p in extra and {loc[0],loc[2]}<={str(j) for j in ex[p]['lines']}:series[p]['line'].append((loc,seq,vals))
    if mode=='strict':
     v=next(iter(vals));assert len(vals)==1
     for j in main:
      target=ex[j]['goal']
      for key,test in [('ordered',v==target),('anagram',bag(v)==bag(target)),('exact_eva',''.join(seq)==ex[j]['text'])]:
       if test:all_hits[j][key][len(seq)]+=1;pages[(j,key,len(seq))].add(p)
  report={}
  for p,d in ex.items():
   a,b=map(tidy,(d['goal'],d['target']))
   r={}
   for which in ('folio','line'):
    if which=='line' and p in main:continue
    for kind,ok in [('order',lambda v:v==a),('bag',lambda v:bag(v)==bag(b)),('bare',lambda v:bag(v)==bag('loto'))]:
     if kind=='bare' and p!='2v':continue
     r[which+'_'+kind]=[(loc,'.'.join(seq),sorted(v for v in vs if ok(v))) for loc,seq,vs in series[p][which] if any(ok(v) for v in vs)]
   if p in main:
    r['one_word_eva']=[(loc,seq[0]) for loc,seq in windows(rows[p]) if len(seq)==1 and seq[0]==d['text']]
    if mode=='strict':
     r['full_corpus']={key:{'all_pages':len(set.union(*(pages[p,key,j] for j in range(1,4)))),'occurrences':[all_hits[p][key][j] for j in range(1,4)],'pages':[len(pages[p,key,j]) for j in range(1,4)]} for key in ['ordered','anagram','exact_eva']}
   report[p]=r
  swap={}
  for kind,goal,fn in [('order','goal',lambda z:z),('bag','target',bag)]:
   names=[fn(tidy(ex[j][goal])) for j in extra]
   for where in ['line','folio']:
    sets=[{fn(v) for loc,seq,vs in series[p][where] for v in vs} for p in extra]
    mat=[[int(k in A) for k in names] for A in sets]
    swap[kind+'_'+where]={'rows_cols':extra,'matrix':mat,'free':matrix_prob(mat,names,False),'same_length':matrix_prob(mat,names,True)}
  out[mode]={'pages':report,'swap':swap}
  if mode=='strict':out[mode]['counts']={'surfaces':len(rows),'raw_slots':sum(map(len,rows.values())),'clean_windows':[win['clean',j] for j in range(1,4)],'mapped_windows':[win['mapped',j] for j in range(1,4)]}
 return out
if __name__=='__main__':
 results={'printed':pre()}
 for s in ('ZL','IT','RF','VT'):
  results[s]=run(s)
  print(s,results[s]['strict']['counts'])
  for j in main:print(j,results[s]['strict']['pages'][j])
  for m in MODES:
   rs=results[s][m]
   print(s,m,'order/line',[k for k in extra if rs['pages'][k]['line_order']],'bag/line',[k for k in extra if rs['pages'][k]['line_bag']], 'ordered across page',[k for k in extra if rs['pages'][k]['folio_order']])
 (H/'audit.json').write_text(json.dumps(results,ensure_ascii=False,indent=1)+'\n')
