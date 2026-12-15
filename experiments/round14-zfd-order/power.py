"""Post-check: calibrate detector compatibility, not manuscript content."""
import itertools, string, collections, json
from pathlib import Path
from functools import lru_cache
from transfer import table,build,faces,check
from gate import ORDER, SLOTS, near, investigate, chain, events
from transfer import bilingual
def inverse(alpha,gold):
 raw=table('decoder.txt',['EVA_TO_CRO'])['EVA_TO_CRO']
 forward={k:v for k,v in raw.items()if set(k)<=set(alpha)}
 for k in alpha:forward.setdefault(k,k)
 ordered=sorted(forward.items(),key=lambda kv:-len(kv[0]))
 assert all(1<=len(a)<=3 and len(b)>0 for a,b in ordered)
 alphabet=sorted(set(''.join(forward.values())))
 # Build candidates from right to left. Because every rule emits non-empty
 # text recursion shortens the target. To prepend a chunk k exactly, it has
 # to be the greedy first match on k + tail. The two initial letters of tail
 # are sufficient (max input chunk length 3). Carry 1 witness per such state.
 @lru_cache(None)
 def pre(w):
  if not w:return ('',)
  memo={}
  for k,v in ordered:
   if not w.startswith(v):continue
   for tail in pre(w[len(v):]):
    a=k+tail
    first=next(s for s,t in ordered if a.startswith(s))
    if first==k:
     if a[:2] not in memo or (len(a),a)<(len(memo[a[:2]]),memo[a[:2]]):memo[a[:2]]=a
  return tuple(memo.values())
 def candidates(w):
  yield w
  if len(w)<4:return
  for i in range(len(w)):
   if len(w)>4:yield w[:i]+w[i+1:]
   for c in alphabet:yield w[:i]+c+w[i+1:]
  for i in range(len(w)+1):
   for c in alphabet:yield w[:i]+c+w[i:]
 @lru_cache(None)
 def best(w,soft):
  pairs=[]
  for u in dict.fromkeys(candidates(w) if soft else [w]):
   if not near(u,w):continue
   for seq in pre(u):
    assert gold(seq)==u
    pairs.append((int(u!=w),len(seq),seq,u))
  if not pairs:return None
  _,_,seq,out=min(pairs)
  return (seq,out)
 # Independent exhaustive check for all nonempty outputs from short inputs.
 demo='ckhspt'
 if set(demo)<=set(alpha):
  for size in range(1,5):
   for a in itertools.product(demo,repeat=size):
    w=gold(''.join(a))
    assert pre(w)and all(gold(k)==w for k in pre(w))
 return best
def groups(alpha,layer):
 sub=inverse(alpha,layer)
 output={}
 for soft in (False,True):
  found={}
  for k in ORDER:
   choices=[]
   for phrase in SLOTS[k]:
    p=phrase.split();r=[sub(w,soft)for w in p]
    if all(r):choices.append((sum(x[1]!=y for x,y in zip(r,p)),phrase,r))
   if choices:
    score,w,r=min(choices);found[k]=dict(phrase=w,source=[t for t,u in r],returns=[u for t,u in r],edits=score)
  seq=[s for v in found.values()for s in v['source']]
  assert set(''.join(seq))<=set(alpha)
  ev=investigate([layer(t)for t in seq],soft)
  assert ev['score']==len(found)
  output['soft' if soft else 'exact']=dict(supported=''.join(found),joint=ev['score'],role_score=ev['roles'],
       fixture=found)
 # Secondary pair: deliberate synthetic evidence only, no VMS lookup.
 n=sub('cilidonie',False);u=sub('rosopast',False)
 assert n and u
 seq=[n[0]]+['i']*10+[u[0]]
 text=[layer(s)for s in seq]
 assert bilingual(text,True)['paired']==[1] and not bilingual(text,False)['paired']
 assert not bilingual(text[:-2]+text[-1:],True)['paired']
 output['bilingual_sensitivity_fixture']=[n,u]
 return output
def alphabet2(alpha):
 b=table('batch.txt','OPERATORS SUFFIXES GALLOWS BENCH_GALLOWS LIGATURE_SUFFIXES MEDIAL_UNITS GLYPH_VALUES'.split())
 # Enumerating all output chunks is an overbound, not a reachability assertion.
 out=set(alpha)
 out.difference_update(b['GALLOWS'])
 out.difference_update(b['GLYPH_VALUES'])
 for k,v in b.items():
  for x,y in (v.items()if isinstance(v,dict) else v):out.update(y)
 return out
def main():
 check();mode=build();data={}
 for tag in ('LSI','IT','ZL'):
  rows,stats=faces(tag)
  cnt=collections.Counter(c for r in rows.values()for w in r if w is not None for c in w)
  alpha=''.join(sorted(cnt))
  model=groups(alpha,mode['recipe_CRO'])
  broad=set(string.ascii_lowercase)
  x=table('decoder.txt',['EVA_TO_CRO'])['EVA_TO_CRO']
  chars=broad|set(''.join(x.values()))
  bound=alphabet2(broad)
  assert 'ž' not in chars and 'ь' not in chars
  assert not {'ž','f','ь'}&bound
  # literal slot C 'žafrana' has at least two substitutions/deletions in batch.
  # no accepted changes for a whole string when two distinct required letters are unavailable.
  data[tag]=dict(eva_alphabet=alpha,counts={ch:cnt[ch]for ch in string.ascii_lowercase},fixture=model,
     batch_out_overbound_ascii=''.join(sorted(bound)),direct_out_overbound_ascii=''.join(sorted(chars)))
 return data
if __name__=='__main__':
 data=main()
 Path('power.json').write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
 for k,v in data.items():
  print(k,[(n,u['supported'],u['role_score']) for n,u in v['fixture'].items()if type(u)is dict])

