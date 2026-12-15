"""Pre-registered three-form recovery; no reconstruction is taken to be plaintext."""
from corpus import *
from functools import lru_cache
from math import prod
def forms(w):return tuple(x.val for x in w)
def sounds(w):return tuple(map(c.cons,w))
def rotate(p):return tuple(x[1:]+x[:1]for x in p)
def winner(paths):
 best=None
 for val in paths:
  if best is None or val[0]*best[1]>best[0]*val[1]:best=val
  elif val[0]*best[1]==best[0]*val[1]:best=(best[0],best[1],min(val[2],best[2]),True)
 return best
class Model:
 def __init__(self,runs):
  self.N=sum(map(len,runs));self.unigram=Counter(word.val for seq in runs for word in seq)
  self.pairs=Counter((a.val,b.val) for seq in runs for a,b in zip(seq,seq[1:]))
  self.out=Counter()
  for (a,b),n in self.pairs.items():self.out[a]+=n
  self.full={forms(w)for w,_ in windows(runs)}
  self.signs={sounds(w)for w in self.full}
  idx=defaultdict(list)
  for word in sorted(self.unigram,key=lambda s:(-self.unigram[s],s)):
   idx[(c.cons(word),None)].append(word)
   idx[(c.cons(word),len(word))].append(word)
  self.idx=dict(idx)
 def candidates(self,signs,lengths=None):
  return [self.idx.get((s,n),())for s,n in zip(signs,lengths or (None,)*len(signs))]
 @lru_cache(None)
 def decode(self,signs,lengths=None):
  sets=self.candidates(signs,lengths);total=prod(map(len,sets))
  if not total:return None,False,0,None
  mode=tuple(col[0]for col in sets)
  dp={w:(self.unigram[w],1,(w,),False)for w in sets[0]}
  for col in sets[1:]:
   # Exact rational Viterbi with common powers of N removed.
   nxt={}
   for v in col:
    nxt[v]=winner((a*(self.N*self.pairs[u,v]+10*self.unigram[v]),b*(self.out[u]+10),words+(v,),tie)
                  for u,(a,b,words,tie)in dp.items())
   dp=nxt
  _,_,words,tie=winner(dp.values())
  return words,tie,total,mode
 def info(self,train):
  return dict(docs=len({r[0].doc for r in train}),tokens=self.N,lexicon=len(self.unigram),signature_types=len({c.cons(w)for w in self.unigram}),
   pair_types=len(self.pairs),triple_types=len(self.full))
def transcript(w):
 return dict(doc=w[0].doc,place=w[0].place,start=w[0].ix,signs=sounds(forms(w)),forms=forms(w),tags=[(x.ix,x.pos,x.head,x.rel)for x in w])
def collect(target,truth,pred,method):
 p,tie,total,base=pred
 assert p is None or len(p)==len(truth)
 target[method+'_available']+=int(p is not None)
 target[method+'_exact']+=int(p==truth)
 target[method+'_tie']+=int(tie)
 target[method+'_exact_no_tie']+=int(p==truth and not tie)
 target[method+'_one_path']+=int(total==1)
 target[method+'_exact_tokens']+=sum(a==b for a,b in zip(p,truth))if p else 0
 if method=='main':
  target['mode_exact']+=int(base==truth)
  target['mode_token_exact']+=sum(a==b for a,b in zip(base,truth))if base else 0
def historical(model,runs,ud):
 buckets=defaultdict(Counter);local=defaultdict(Counter);refs={};digest=[]
 docs={r[0].doc for r in runs};saw=set()
 for w,nxt in windows(runs):
  truth=forms(w);sg=sounds(truth);novel=sg not in model.signs
  known=all(z in model.unigram for z in truth)
  syntax=grammar(w)if ud else False
  kind=['all']
  if novel:kind+=['unseen_sequence']
  if sg not in saw:kind+=['first_signature_only'];saw.add(sg)
  if syntax and novel:kind+=['ud_verb_subject_or_object_unseen']
  ans=model.decode(sg);oracle=model.decode(sg,tuple(map(len,truth)))
  reverse=model.decode(sg[::-1]);swirl=model.decode(rotate(sg))
  assert not known or (ans[0]and oracle[0])
  digest.append((w[0].doc,w[0].place,w[0].ix,ans[0],ans[0]==truth))
  for grp in kind:
   t=buckets[grp];t['n']+=1;t['true_forms_in_vocabulary']+=int(known)
   t['preserved_rotations']+=int(rotate(sg)==sg)
   collect(t,truth,ans,'main');collect(t,truth,oracle,'lengths')
   collect(t,truth[::-1],reverse,'reversed');collect(t,truth,swirl,'rotated')
   if ans[0]==truth and grp not in refs:refs[grp]=transcript(w)
  if syntax and novel and ans[0]==truth and not ans[1] and 'ud_without_tie'not in refs:refs['ud_without_tie']=transcript(w)
  x=local[w[0].doc];x['n']+=1;x['mapped']+=int(bool(ans[0]));x['exact']+=int(ans[0]==truth)
 return dict(docs=len(docs),docs_containing_valid_triples=len(local),docs_with_exact=sum(v['exact']>0 for v in local.values()),test_tokens=sum(map(len,runs)),groups={g:dict(x)for g,x in buckets.items()},locators=refs,digest=c.digest(digest),breakdown={doc:dict(rec)for doc,rec in local.items()})
def native_score(model,hold,tests):
 index=defaultdict(list)
 for w,nxt in windows(hold):
  index[forms(w)].append((w,nxt))
 records=[];results=defaultdict(Counter)
 for t in tests:
  sg=t['prediction']
  for kind,inp in [('main',sg),('reverse',sg[::-1]),('rotated',rotate(sg))]:
   pred,tie,multiplicity,base=model.decode(inp)
   attested=index.get(pred,[])
   is_candidate=bool(pred and len(attested)==1 and pred not in model.full and attested[0][1]and t['following'])
   true_next=c.cons(attested[0][1].val)if is_candidate else None
   steps=[kind]
   if t['n_new']>=2:steps.append(kind+'_two_fresh')
   if inp not in model.signs:steps.append(kind+'_unseen_sequence')
   for label in steps:
    counter=results[label];counter['n']+=1
    counter['available_parts']+=sum(bool(group)for group in model.candidates(inp))
    counter['all_words']+=int(bool(pred))
    counter['one_path']+=int(multiplicity==1)
    counter['score_tie']+=int(tie)
    counter['in_training']+=int(pred in model.full)
    counter['in_reserve']+=int(bool(attested))
    counter['next_possible']+=int(is_candidate)
    counter['next_exact']+=int(is_candidate and true_next==t['following'])
   if pred:
    records.append(dict(test=kind,loc=t['loc'],start=t['j'],input=inp,n=multiplicity,tie=tie,
     proposal_hash=c.digest(pred),reserve_hits=len(attested),next_possible=is_candidate,
     occurrence=[(w[0].doc,w[0].place,w[0].ix)for w,nxt in attested],next_match=bool(is_candidate and true_next==t['following'])))
 return dict(groups={g:dict(x)for g,x in results.items()},anchors=records)
def report():
 lock('LOCK');lock('INGEST')
 corp=corpus();res={};models={}
 for src,stock in corp.items():
  tr,ev=stock['train'],stock['eval']
  models[src]=model=Model(tr)
  res[src]={'training':model.info(tr),'historic':historical(model,ev,src!='P')}
 res['U_to_N']={'historic':historical(models['U'],corp['N']['eval'],True)}
 meta,tests=native()
 for src,model in models.items():
  res[src]['native']=native_score(model,corp[src]['eval'],tests)
 return dict(q3=meta,corpora=res)
def shortprint(o):
 print(o['q3'])
 for src,results in o['corpora'].items():
  for g in ('all','unseen_sequence','ud_verb_subject_or_object_unseen'):
   a=results['historic']['groups'].get(g)
   if not a:continue
   print(src,g,[a[k]for k in ('n','main_available','true_forms_in_vocabulary','main_exact','lengths_exact','mode_exact','reversed_exact','rotated_available')])
  if 'native'in results:
   a=results['native']['groups'];print(src,'q3/main reverse rotated',[tuple(a[k][x]for x in ('all_words','in_reserve','next_possible','next_exact'))for k in ('main','reverse','rotated')])
if __name__=='__main__':
 o=report();s=json.dumps(o,ensure_ascii=False,indent=1)+'\n'
 f=D/'results.json'
 if '--record'in sys.argv:
  with f.open('x')as g:g.write(s)
 else:assert f.read_text()==s
 shortprint(o);print(c.sha(s.encode()))
