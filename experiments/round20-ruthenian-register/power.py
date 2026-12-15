"""Secondary support check. Never remove an unsupported letter from a candidate."""
from score import *
from fractions import Fraction
KEY=json.loads((k.D/'keys.json').read_text())['keys']
ALPHA=set(''.join(KEY.values()))
def compatible(w):return set(''.join(w))<=ALPHA
@lru_cache(None)
def witness(t):
 if set(t)-ALPHA:return None
 def paths(rest,letters):
  if not rest:
   if k.apply(letters,KEY)==t:yield letters
  else:
   for s,z in sorted(KEY.items()):
    if rest.startswith(z):yield from paths(rest[len(z):],letters+s)
 return next(paths(t,''),None)
def supported(w):return all(witness(t) is not None for t in w)
def gather(model,ev,kind,tests,main):
 idx=defaultdict(list);docs=set()
 for w,nxt in windows(ev):
  idx[forms(w)].append((w,nxt));docs.add(w[0].doc)
 summary=Counter();measures=defaultdict(Counter);observed=set();first=None;documents=defaultdict(Counter)
 for w,nxt in windows(ev):
  y=forms(w);s=sounds(y);doc=w[0].doc
  summary['all']+=1
  summary['all_alphabet']+=int(compatible(s));summary['all_reachable']+=int(supported(s))
  if s in model.signs:continue
  summary['unseen']+=1
  if 'М'in ''.join(s):summary['M_in_unseen']+=1
  if not compatible(s):continue
  summary['alphabet']+=1
  if not supported(s):continue
  p,tie,count,mode=model.decode(s)
  lengths=tuple(map(len,s));lengths_out=tuple(map(len,y))
  same_elsewhere=[(z,znext)for z,znext in idx.get(p,[])if z[0].doc!=doc]
  can_next=bool(nxt and len(same_elsewhere)==1 and same_elsewhere[0][1])
  assert p not in model.full
  for rec in (summary,measures[lengths],documents[doc]):
   rec['reachable']+=1;rec['available']+=int(bool(p));rec['truth_in_lexicon']+=int(all(z in model.unigram for z in y))
   rec['exact']+=int(p==y);rec['unique_score_exact']+=int(p==y and not tie)
   rec['exact_given_source_lengths']+=int(model.decode(s,lengths_out)[0]==y)
   rec['one_path']+=int(count==1);rec['shift_candidates']+=int(bool(model.decode(rotate(s))[0]))
   rec['seen_elsewhere']+=int(bool(same_elsewhere));rec['has_fourth']+=int(bool(nxt));rec['next_possible']+=int(can_next)
   rec['next_true']+=int(can_next and c.cons(nxt.val)==c.cons(same_elsewhere[0][1].val))
  if s not in observed:
   observed.add(s);summary['unique_total']+=1;summary['unique_candidates']+=int(bool(p))
  if kind!='P'and grammar(w):
   summary['grammar']+=1;summary['grammar_exact']+=int(p==y);summary['grammar_exact_unambiguous']+=int(p==y and not tie)
   if not first and p==y and not tie:first=transcript(w)
 assert summary['unseen']==main['historic']['groups']['unseen_sequence']['n']
 if 'native'not in main:return dict(summary=summary,first=first)
 native_counts=Counter();projected=defaultdict(Fraction);shared=set();seen_native=set();bylen=defaultdict(Counter)
 for t in tests:
  s=t['prediction'];lengths=tuple(map(len,s))
  assert supported(s)and s not in model.signs
  available=bool(model.decode(s)[0]);shift=bool(model.decode(rotate(s))[0])
  native_counts['all']+=1;native_counts['available']+=int(available)
  if s not in seen_native:
   seen_native.add(s);native_counts['unique_total']+=1;native_counts['unique_candidates']+=int(available)
  bylen[lengths]['sample']+=1;bylen[lengths]['candidates']+=int(available)
  if lengths not in measures:continue
  historical=measures[lengths];shared.add(lengths)
  for item in ('available','exact','unique_score_exact','shift_candidates'):
   projected[item]+=Fraction(historical[item],historical['reachable'])
  native_counts['same_length_support']+=1;native_counts['available_in_length_support']+=int(available)
  native_counts['shift_matches_in_length_support']+=int(shift)
 assert native_counts['available']==main['native']['groups']['main']['all_words']
 calc=lambda x:round(float(x),6)
 gap=100*(Fraction(native_counts['available'],native_counts['all'])-Fraction(summary['available'],summary['reachable']))
 e=native_counts['same_length_support'];gap_std=100*(native_counts['available_in_length_support']-projected['available'])/e if e else None
 return dict(summary=summary,first=first,docs=len(docs),docs_with_support=len(documents),document_total_candidates=sum(bool(x['available'])for x in documents.values()),
    shared_length_strata=len(shared),native=native_counts,actual_in_shared_strata=sum(measures[t]['reachable']for t in shared),
    projected={x:calc(y)for x,y in projected.items()},gap_percentage_points=calc(gap),gap_shared_percentage_points=calc(gap_std)if gap_std is not None else None,
    length_strata={'/'.join(map(str,t)):dict(native=bylen.get(t,{}),historic=measures.get(t,{}))for t in sorted(set(measures)|set(bylen))})
def run():
 lock('POWER-LOCK');lock('LOCK');lock('INGEST')
 old=json.loads((D/'results.json').read_text());meta,t=native();assert old['q3']==meta
 corp=corpus();models={x:Model(y['train'])for x,y in corp.items()}
 zz={}
 for z in ('P','U','N','U_to_N'):
  src,dest=z[0],z[-1]
  zz[z]=gather(models[src],corp[dest]['eval'],z,t,old['corpora'][z])
 return dict(supported=sorted(ALPHA),absent=sorted(set(c.letters.upper())-ALPHA),studies=zz)
if __name__=='__main__':
 z=run();s=json.dumps(z,ensure_ascii=False,indent=1)+'\n';f=D/'power.json'
 if '--record'in sys.argv:
  with f.open('x')as g:g.write(s)
 else:assert f.read_text()==s
 print('absent',z['absent'])
 for k2,x in z['studies'].items():
  print(k2,'counts',[x['summary'].get(y)for y in ['unseen','M_in_unseen','alphabet','reachable','available','exact','shift_candidates','seen_elsewhere','next_possible','next_true','grammar','grammar_exact']])
  print('main',x.get('gap_percentage_points'),'conditional',x.get('gap_shared_percentage_points'),x.get('native',{}).get('same_length_support'),x.get('native',{}).get('available_in_length_support'),x.get('projected',{}).get('available'),x['first'])
 print(c.sha(s.encode()))
