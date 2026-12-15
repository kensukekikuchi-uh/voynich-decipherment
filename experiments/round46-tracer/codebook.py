"""Published word values and order-preserving exact phrase constraints. No invented dictionary."""
from bridge import *
from math import comb
from functools import lru_cache
BAD={'f1r#1','f104v#1'}
def normal(cls,value,relax):
 s=value.strip().strip('{}[]()').strip()
 return s.casefold() if relax else cls+':'+s
def extract(grouped=False,clean=False,relax=False):
 out={};K=defaultdict(set)
 root=html.fromstring(demo.read_text())
 for table in root.xpath('//table[@class="key-table"]'):
  for a,b in table:
   v=b.text_content().split('→',1)[1].strip()
   assert a.get('class')==b.get('class')
   K[a.text_content().strip()].add((normal(b.get('class'),v,relax),))
 for c in root.xpath('//div[@class="page-card"]'):
  f=c.xpath('.//span[@class="page-num"]')[0].text_content().strip()
  for i,z in enumerate(c.xpath('./div[@class="page-row"]')):
   name=f+'#'+str(i+1)
   if clean and name in BAD:continue
   v=cards[f][i][0];dec=z.xpath('./div[@class="dec"]')[0]
   units=[];begin=True
   for s in dec.xpath('./span'):
    term=normal(s.get('class'),s.text_content(),relax)
    if not grouped or begin:units.append(term)
    else:units[-1]+='|'+term
    begin=bool(s.tail and s.tail.strip()=='' )
   out[name]=(v,tuple(units))
 return out,dict(K)
def forced(rows):
 fit=defaultdict(Counter);occ=defaultdict(list);total=no=0
 for tag,(v,d)in rows.items():
  if len(v)!=len(d):continue
  no+=1
  for i,(w,z)in enumerate(zip(v,d),1):
   fit[w][(z,)]+=1;occ[w].append((tag,i,z));total+=1
 summary=[]
 for w,t in fit.items():
  if len(t)>1:summary.append(dict(word=w,required_changes=t.total()-max(t.values()),occurrences=[(tag,i,sha(z.encode())[:12])for tag,i,z in occ[w]]))
 cross=Counter()
 for w,positions in occ.items():
  for tag,i,z in positions:
   leaf=tag.split('#')[0][:-1]
   alt={z1 for t,j,z1 in positions if t.split('#')[0][:-1]!=leaf}
   if not alt:continue
   cross['seen_elsewhere']+=1
   cross['among_prior_outputs']+=int(z in alt)
   if len(alt)==1:
    cross['other_leaves_unique']+=1;cross['predict_correct']+=int(z in alt)
 info=dict(rows=no,positions=total,types=len(fit),singletons=sum(t.total()==1 for t in fit.values()),ambiguous=len(summary),minimum_changed_positions=sum(t['required_changes']for t in summary),conflicts=summary,cross_leaf=cross)
 return {w:set(t)for w,t in fit.items()},info
def piece(v,d,known):
 # Every positive-length composition of m into n contributes exactly one consecutive cut.
 n,m=len(v),len(d);force=sum(x in known for x in v);loose=[];strict=[];total=0;best=None
 if m>=n:
  for cuts in itertools.combinations(range(1,m),n-1):
   L=(0,)+cuts+(m,)
   labels=tuple(d[a:b]for a,b in zip(L,L[1:]))
   total+=1
   miss=sum(w in known and z not in known[w]for w,z in zip(v,labels))
   if best is None or miss<best:best=miss
   if miss:continue
   loose.append(cuts)
   h=dict(zip(v,labels))
   if all(h[w]==z for w,z in zip(v,labels)):strict.append(h)
  assert total==comb(m-1,n-1)
 return dict(in_words=n,out_units=m,constrained=force,strictly_predicted=sum(w in known and len(known[w])==1 for w in v),cuts=total,minimum_deviations_ignoring_repetitions=best,pass_loose=len(loose),pass_strict=len(strict)),strict
def common(dom):
 # Identify whether a single globally consistent dictionary exists for all individually feasible rows.
 # For each cross-row word, take the intersection of allowed strings and eliminate inconsistent cuts.
 # Recurse by smallest projection, bringing the projected dictionaries together exactly.
 cross=Counter(w for sols in dom.values()for w in sols[0])
 words={w for w,n in cross.items()if n>1}
 tables=[{tuple(sorted((w,z)for w,z in d.items()if w in words))for d in sols}for sols in dom.values()]
 def solve(tables):
  if any(not t for t in tables):return False
  if not tables:return True
  key=min(range(len(tables)),key=lambda i:len(tables[i]))
  other=tables[:key]+tables[key+1:]
  for vals in sorted(tables[key]):
   fixed=dict(vals)
   rest=[{tuple((w,z)for w,z in t if w not in fixed)for t in s if all(fixed.get(w,z)==z for w,z in t)}for s in other]
   if solve(rest):return True
  return False
 intersections=Counter()
 for w in words:
  s=None
  for row in dom.values():
   if w in row[0]:
    here={v[w]for v in row};s=here if s is None else s&here
  if not s:intersections[w]+=1
 return dict(attempted=len(dom),shared_types=len(words),empty_intersections=sorted(intersections),consistent=solve(tables))
def test(rows,D,phase):
 table={};poss={};counts=Counter()
 for tag,(v,d)in rows.items():
  if phase=='transfer'and len(v)==len(d):continue
  t,sol=piece(v,d,D);table[tag]=t
  counts['lines']+=1;counts['input_groups']+=len(v)
  counts['constrained_groups']+=t['constrained']
  counts['known_exact_groups']+=t['strictly_predicted']
  counts['has_constraint']+=int(t['constrained']>0)
  counts['has_known_exact']+=int(t['strictly_predicted']>0)
  counts['not_enough_output']+=int(t['cuts']==0)
  counts['pass_ignore_repeat']+=int(t['pass_loose']>0)
  counts['pass_repetition']+=int(bool(sol))
  counts['pass_repetition_with_constraint']+=int(bool(sol)and t['constrained']>0)
  counts['pass_repetition_with_unique_constraint']+=int(bool(sol)and t['strictly_predicted']>0)
  if sol:poss[tag]=sol
 # If constrained domains were disjunctive, global consistency also forces one value across well-formed test rows.
 return dict(counts=counts,joint_on_passers=common(poss),by_row=table)
def study(grouped,clean,relax):
 rows,K=extract(grouped,clean,relax)
 D,force=forced(rows)
 eq=Counter()
 for tag,(v,d)in rows.items():
  if len(v)!=len(d):continue
  for w,z in zip(v,d):
   if w not in K:continue
   eq['positions']+=1;eq['compatible']+=int((z,)in K[w]);eq['singleton']+=int(len(K[w])==1);eq['singleton_pass']+=int(len(K[w])==1 and (z,)in K[w])
 ks=dict(types=len(K),values=sum(map(len,K.values())),ambiguous=sorted(w for w,g in K.items()if len(g)>1),aligned=eq)
 return dict(rows=len(rows),key=ks,fit=force,transfer=test(rows,D,'transfer'),printed_key=test(rows,K,'table'))
def control():
 a=['u','v','u'];d=('A','C','D','A')
 known={'u':{('A',)}}
 passok,s=piece(a,d,known);fail,_=piece(a,d[:3]+('B',),known)
 loose,_=piece(a,d[:3]+('B',),{})
 assert passok['pass_strict']==1 and s[0]['v']==('C','D')
 assert fail['pass_strict']==0 and loose['pass_loose']==3 and loose['pass_strict']==0
 assert not common({'1':s,'2':[dict(u=('A',),v=('C',))]})['consistent']
 assert common({'1':s,'2':[dict(u=('A',),v=('C',)),dict(u=('A',),v=('C','D'))]})['consistent']
 return dict(correct=passok,tampered=fail,repetition_only=loose)
if __name__=='__main__':
 results={}
 for i,j,k in itertools.product(range(2),repeat=3):
  if i and not j:continue
  label=('adjacent'if i else 'literal')+('-clean'if j else'-all')+('-lower'if k else'-strict')
  r=study(i,j,k);results[label]=r
  print(label,{k:v for k,v in r['fit'].items()if k!='conflicts'})
  print('transfer',r['transfer']['counts'],r['transfer']['joint_on_passers'])
  print('table',r['key'],r['printed_key']['counts'],r['printed_key']['joint_on_passers'])
 results['toy']=control()
 dump('codes.json',results)

