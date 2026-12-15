#!/usr/bin/env python3
"""Independent direct-ai scan and held-leaf model, not an SV copy nor a decoder."""
from pathlib import Path
from hashlib import sha256
from dataclasses import dataclass
from collections import Counter,defaultdict
from random import Random
import json, math, re, sys

VERS={
'RF':('calendar/RF1b-er.txt','eb857a1f353b18983fbc25b954e1bbce227a26d99cefabfda9206ff9b57644d2'),
'ZL':('ZL3b-n.txt','bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc'),
'IT':('calendar/IT2a-n.txt','7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5')
}
FACE=r'f(?:[0-9]+[rv][0-9]*|Ros)'
ROW=re.compile(r'^<('+FACE+r')\.([0-9]+),.P0>[ \t]*(.*)$')
META=re.compile(r'^<('+FACE+r')>\s+<!(.*)>$')
AI=re.compile(r'ai([rn])')
GROUP=re.compile(r'[a-z]+$')
REPLACE={'g':'y','j':'d','x':'s','v':'a','z':'ch','u':'an','b':'y'}

@dataclass(frozen=True)
class Event:
 address:tuple
 leaf:str
 q:str
 stem:str
 yn:int
 inner:bool
 line_end:bool
 w:str
 right:int
 artificial_boundary:bool

def parse(b,branch='strict',normalize=True):
 quire={}; tokens=[]; by_row=set()
 for ln in b.decode('latin-1').splitlines():
  h=META.match(ln)
  if h:
   z=h.group(2).split('$Q=',1)
   quire[h.group(1)]=(z[1].split(' ',1)[0] if len(z)==2 else '?')
   continue
  r=ROW.match(ln)
  if not r:continue
  p,i,s=r.groups();i=int(i)
  assert (p,i) not in by_row, (p,i)
  by_row.add((p,i))
  leaf='85/86' if p.startswith(('f85','f86')) or p=='fRos' else re.match(r'f([0-9]+)',p).group(1)
  bar=('<->' in s or '<~>' in s)
  visible=re.sub('<[^>]*>','',s.replace('<->','.').replace('<~>','.')).strip()
  if branch=='join':
   visible=re.sub(r'\[([^]:]+)[^]]*\]',r'\1',visible)
   visible=visible.translate(str.maketrans('','','{},\'')).lower()
  raw=[u for u in visible.split('.') if u]
  for j,w0 in enumerate(raw,1):
   if GROUP.fullmatch(w0) is None:continue
   w=''.join(REPLACE.get(x,x) for x in w0) if normalize else w0
   # ai+r/n cannot straddle a cut in M2. The r/n is a cut when more ink
   # follows. Therefore raw substring enumeration, not block enumeration,
   # locates all of the opportunities.
   for m in AI.finditer(w):
    preceding=0
    for k in range(m.start(),0,-1):
     a,c=w[k-1:k+1]
     if (a in 'lmnr'
       or a=='i' and c not in 'ilmnr'
       or (a in 'oay' and a+c!='oe' and c not in 'ilmnrktfp')):
      preceding=k;break
    tokens.append(Event((p,i,j,m.end()),leaf,quire[p],w[preceding:m.end()-1],
     int(m.group(1)=='n'),m.end()<len(w),j==len(raw),w,m.end(),bar))
 assert len({r.address for r in tokens})==len(tokens)
 return tokens,len(by_row)

def tid(leaf):return int.from_bytes(sha256(('m2-rn-2026-12-16|'+leaf).encode()).digest()[:1],'big')&1
def sig(x):return .5+.5*math.tanh(.5*x)
def row(e):
 return [[sum(i.inner and i.yn==y for i in e) for y in (0,1)],
         [sum(not i.inner and i.yn==y for i in e) for y in (0,1)]]
def get_off(xs):
 shift=0.
 for _ in range(45):
  p=[(sig(v+shift),y)for v,y in xs]
  step=(sum(y-s for s,y in p)-5*shift)/(sum(s*(1-s) for s,y in p)+5)
  shift+=step
  if abs(step)<1e-14:break
 return shift

def pred(train, test):
 sc=Counter((x.stem,x.yn)for x in train)
 sq=Counter((x.q,x.stem,x.yn)for x in train)
 n1=sum(x.yn for x in train)
 prior=(n1+.5)/(len(train)+1)
 def logits(x):
  p=(sc[x.stem,1]+4*prior)/(4+sc[x.stem,0]+sc[x.stem,1])
  p=(sq[x.q,x.stem,1]+6*p)/(6+sq[x.q,x.stem,0]+sq[x.q,x.stem,1])
  return math.log(p/(1-p))
 offsets=[get_off([(logits(e),e.yn) for e in train if e.inner==r])for r in (False,True)]
 evals=[]
 for e in test:
  l=logits(e); a=sig(l); b=sig(l+offsets[e.inner])
  evals.append((e,math.log2(b if e.yn else 1-b)-math.log2(a if e.yn else 1-a)))
 return evals,offsets

def score(xs):
 if not xs:return {'n':0}
 yy=[e for e,v in xs]
 return {'n':len(yy),'roles_r_n':row(yy),'gain':sum(v for e,v in xs)/len(xs)}

def partition(rows):
 full=[]; arms=[]; groups=defaultdict(list)
 for h in (0,1):
  train=[e for e in rows if tid(e.leaf)!=h]
  test=[e for e in rows if tid(e.leaf)==h]
  assert {r.leaf for r in train}.isdisjoint({r.leaf for r in test})
  evals,offs=pred(train,test)
  full+=evals
  arms.append({'held':h,'dev_leaves':len({e.leaf for e in train}),'held_leaves':len({e.leaf for e in test}),
    'offsets_terminal_inside':offs,**score(evals)})
  wordset={r.w for r in train}
  context=lambda r:r.w[:r.right-1]+'*'+r.w[r.right:]
  contexts={context(r) for r in train}
  stems={r.stem for r in train}
  for e,v in evals:
   if e.w not in wordset:groups['unseen_exact_word'].append((e,v))
   if context(e) not in contexts:groups['unseen_masked_word'].append((e,v))
   if e.stem not in stems:groups['unseen_stem'].append((e,v))
   if not e.artificial_boundary:groups['no_illustration_gap_on_source_row'].append((e,v))
   if not e.line_end:groups['not_last_group_of_source_row'].append((e,v))
 by=defaultdict(lambda:[0,0.])
 for e,v in full:by[e.leaf][0]+=1;by[e.leaf][1]+=v
 rr=Random(581609)
 draws=[]
 bins=list(by.values())
 for _ in range(2000):
  dup=rr.choices(bins,k=len(bins))
  draws.append(sum(x[1] for x in dup)/sum(x[0] for x in dup))
 draws.sort()
 return {'all':score(full),'arms':arms,'leaf_groups':len(by),
   'bootstrap_percentiles':(draws[49],draws[1949]),
   'posthoc_subset_scores_using_same_fitted_predictions':{k:score(v)for k,v in groups.items()}}

def jointly(rows):
 q=defaultdict(list)
 for e in rows:q[e.address[0],e.stem].append(e)
 a_exp=0.;n1=n0=overlap=matched_r_n=obs=0;mh_down=mh_up=0.
 for eps in q.values():
  ((b,a),(d,c))=row(eps)
  ni=a+b;nt=c+d;s=ni+nt
  if not (ni and nt):continue
  overlap+=1
  if not (a+c and b+d):continue
  matched_r_n+=1;n1+=ni;n0+=nt;obs+=a
  a_exp+=ni*(a+c)/s
  mh_up+=a*d/s;mh_down+=b*c/s
 return {'all_groups':len(q),'same_face_stem_both_positions':overlap,'informative':matched_r_n,
   'within_group_n':obs,'expected_n':a_exp,'inside_n_denominator':n1,'terminal_denominator':n0,
   'mantel_haenszel_inside_odds':mh_up/mh_down}

def main(root:Path):
 j={}
 orig=json.loads((root/'round59-m2-rn-position/observed.json').read_text())
 mode_id={('RF','strict'):'RF1b-er_strict',('RF','join'):'RF1b-er_canonical',('ZL','strict'):'ZL3b-n_strict',('IT','strict'):'IT2a-n_strict'}
 for name,(f,h) in VERS.items():
  b=(root/f).read_bytes()
  assert sha256(b).hexdigest()==h
  for mode in (('strict','join') if name=='RF' else ('strict',)):
   e,n=parse(b,mode)
   hpred=partition(e);match=jointly(e)
   primary=orig['prediction_tests'][mode_id[name,mode]]
   a=primary['prediction']['partition'];z=primary['matched']
   assert row(e)==[[a[k][g] for g in ('r','n')]for k in ('inside','written_end')]
   assert abs(hpred['all']['gain']-primary['prediction']['all_mean_gain_bits_per_item'])<1e-12
   for a1,b1 in zip(hpred['arms'],primary['prediction']['folds']):
    assert a1['n']==b1['held_count']
    assert max(abs(a-b)for a,b in zip(a1['offsets_terminal_inside'],b1['fitted_logodds_added_written_end_inside']))<1e-12
   assert match['informative']==z['informative_face_x_stem_strata']
   assert (match['within_group_n'],match['expected_n'])==(z['observed_inside_has_n'],z['expected_inside_has_n_given_margins'])
   j[f'{name}-{mode}']={'source_rows_P0':n,'stratified_comparison':match,'held_leaf':hpred}
  if name=='RF':
   e,n=parse(b,normalize=False)
   j['RF-strict_without_rare_glyph_mapping']={'source_rows_P0':n,'stratified_comparison':jointly(e),'held_leaf':partition(e)}
 print(json.dumps(j,indent=1))
if __name__=='__main__':main(Path(sys.argv[1]))
