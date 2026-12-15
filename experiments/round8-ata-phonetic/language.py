"""Frozen restricted chart, trained on no manuscript target. Null uses all vowel or consonant permutations separately."""
import numpy as np
from chart import *
from collections import Counter
N=1999;SEED=33478
A=vowels+''.join(sorted(set((base|comp).values())-set(vowels)))
def lex(sp,gh):
 rows=(D/('ota_dudu-ud-'+sp+'.conllu')).read_text().splitlines()
 ww=[l.split('\t')[1] for l in rows if re.match(r'^\d+\t',l)]
 def use(w):return len(w)>0 and all(unicodedata.category(c)[0] in 'LM' for c in w)
 raw=[w for w in ww if use(w)]
 res=[norm(w.replace('ġ','ğ')if gh else w)for w in raw]
 return res,dict(integer_rows=len(ww),letters_only=len(res),unique_normalised=len(set(res)),alphabet=sorted(set(''.join(res))))
def inverse(samples,join):
 dec=(base|comp) if join else base
 inv={v:k for k,v in dec.items()};assert len(inv)==len(dec)
 for w in samples:
  if set(w)<=inv.keys():
   ech=''.join(inv[x] for x in w)
   if atomise(ech) and emit(ech,join)==w:yield ech
def permutations():
 rng=np.random.default_rng(SEED);n=len(vowels);a=np.array(list(A))
 yield A
 for _ in range(N):
  yield ''.join(rng.permutation(a[:n]))+''.join(rng.permutation(a[n:]))
def train(train_words,p):
 alph=''.join(sorted(set(''.join(train_words))|set(A)))+'$^'
 k=len(alph)
 c=np.zeros((k,k,k),float)+.1
 for w in train_words:
  enc=[alph.index(v) for v in '^^'+w+'$']
  for i,j,h in zip(enc,enc[1:],enc[2:]):c[i,j,h]+=1
 lm=np.log2(c/c[:,:,:-1].sum(axis=2,keepdims=True))
 # coefficients transform trigrams once per permutation: lower memory.
 starts=A+'$^';S=len(starts);m=np.array([[alph.index(x)for x in s+'$^'] for s in p])
 ijh=[(i,j,r)for i in range(S) for j in range(S)for r in range(S) if i!=S-2 and j!=S-2 and r!=S-1 and (j!=S-1 or i==S-1)]
 # representation dense but chunked.
 LP=np.zeros((len(m),S**3))
 for i,j,r in ijh:LP[:,i*S*S+j*S+r]=lm[m[:,i],m[:,j],m[:,r]]
 return starts,LP
def desc(arr):
 return dict(observed=round(float(arr[0]),6),null_mean=round(float(np.mean(arr[1:])),6),null95pct=[round(x,6) for x in map(float,np.quantile(arr[1:],[.025,.975]))],at_least_count_incl_observed=int(sum(arr>=arr[0]-1e-10)),p_ge=round(float((arr>=arr[0]-1e-10).mean()),6))
def score(words,join,train_set,p,abc,lp):
 # Equal raw EVA type weight, not decoded-variant weight. Fixed chart deterministic.
 freqs=Counter(words);types=sorted(freqs);forms=[emit(w,join) for w in types]
 s=len(abc);ct=np.zeros(s**3)
 for w in forms:
  z=[abc.index(k) for k in '^^'+w+'$']
  for i,j,l in zip(z,z[1:],z[2:]):ct[i*s*s+j*s+l]+=1/(len(w)+1)
 lpmean=lp@ct/len(types)
 hit=np.zeros(len(p),int);tot=np.zeros(len(p),int)
 f=np.asarray([freqs[w]for w in types])
 for t,seq in enumerate(p):
  trs=str.maketrans(A,seq)
  mask=np.fromiter((w.translate(trs)in train_set for w in forms),dtype=bool,count=len(forms))
  hit[t]=mask.sum();tot[t]=f[mask].sum()
 return dict(types=len(types),tokens=len(words),unique_decoded_types=len(set(forms)),mean_log2_char=desc(lpmean),exact_types=int(hit[0]),type_recall=desc(hit/len(types)),exact_tokens=int(tot[0]),token_recall=desc(tot/len(words)))
def run():
 p=list(permutations());out=dict(N=N,seed=SEED,alphabet=A)
 for gh in (False,True):
  train_words,train_scope=lex('train',gh);test_words,test_scope=lex('test',gh)
  train_set=set(train_words)
  abc,lp=train(train_words,p)
  for join in (True,False):
   reg=dict(train=train_scope,test=test_scope)
   tag=('GH' if gh else 'literal')+('_compound'if join else '_separate')
   for nm,W,scope in [*corpus_samples(),('inv_test',list(inverse(test_words,join)),test_scope)]:
    z=score(W,join,train_set,p,abc,lp)
    reg[nm]=dict(scope=scope,results=z)
    a=z['mean_log2_char'];r=z['type_recall']; print(tag,nm,z['tokens'],z['types'],round(a['observed'],3),round(a['null_mean'],3),a['p_ge'],z['exact_types'],round(r['null_mean'],4),r['p_ge'],flush=True)
   out[tag]=reg
 writeobj('language.json',out)
if __name__=='__main__':run()
