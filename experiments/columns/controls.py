"""Supplementary (post-inspection) checks: stricter repeat null, direct tests' sensitivity,
and a fixed predict-one-glyph-per-mark falsification. No alternative plaintext assigned.
Run after columns.py in this directory; Python >=3.9 + NumPy only.
"""
from fractions import Fraction
from collections import Counter,defaultdict
from columns import *
def longest(s):
 n=len(s)
 for k in range(n//2,0,-1):
  if any(s[i:i+k]==s[j:j+k]for i in range(n-2*k+1)for j in range(i+k,n-k+1)):return k
 return 0
def by_edges(s):
 # Every possible distinct sequence with these same ordered pairs and same initial sign
 # is equiprobable conditioned on counts in a homogeneous first-order Markov chain.
 G=defaultdict(Counter)
 for a,b in zip(s,s[1:]):G[a][b]+=1
 def walk(path):
  if len(path)==len(s):yield tuple(path);return
  d=G[path[-1]]
  for y in d:
   if d[y]>0:
    d[y]-=1;yield from walk(path+[y]);d[y]+=1
 return Counter(longest(x) for x in walk(s[:1]))
def exact_bound(s,k):
 # Fixed pair of disjoint k-runs, exact under random permutation without replacement:
 # sum over every ordered k-tuple matching itself. Multiply by number of possible pairs,
 # a union bound inclusive of scanning offsets/start/end. No independence assumption.
 n=len(s);coef=[Fraction(1)]+[Fraction(0)]*k
 for c in Counter(s).values():
  coef=[sum(coef[i-j]*Fraction(math.perm(c,2*j),math.factorial(j))for j in range(min(i,c//2)+1)) for i in range(k+1)]
 prob=coef[k]*math.factorial(k)/math.perm(n,2*k)
 return {'one_pair':str(prob),'pairs':math.comb(n-2*k+2,2),'upper_bound':min(1.,float(prob*math.comb(n-2*k+2,2)))}
def order_check(d):
 s=[x if x!='?' else '?'+str(i)for i,x in enumerate(d['mark_order'])]
 k=longest(s);assert k==d['repeats']['max_nonoverlap']
 D=by_edges(s);n=sum(D.values());passed=sum(c for j,c in D.items()if j>=k)
 return {'observed_longest':k,'fixed_inventory':exact_bound(s,k),
         'fixed_ordered_pairs':{'all':n,'at_least_observed':passed,'exact_tail':passed/n,'histogram':dict(sorted(D.items()))}}
def run_control(lines,groups,R=250,S=999):
 rng=np.random.default_rng(SEED+704);n=len(lines);assert n==26;g=np.array(groups)
 first=[(line[0][0],)for line in lines];F=list(map(features,lines))
 D=np.asarray([[direct(m,f)for f in F] for m in first],float)
 A=np.asarray([[pair(a,b)for b in lines]for a in lines],float)
 upper=np.triu_indices(n,k=1)
 M=np.asarray([m[0] for m in first]);Z={}
 def ptest(X):
  mu=X.mean(0);std=X.std(0);scores=((X-mu)/np.where(std<1e-9,1,std)).max(1)
  return float((scores>=scores[0]-1e-8).mean())
 for count in (0,4,8,12,16,20,26):
  direct_yes=bij_yes=acc=0
  for r in range(R):
   # Noise labels are independently shuffled true initials within paragraph.
   # Signal positions then take the exact opening glyph, or its consistently masked form.
   P=np.tile(np.arange(n),(S+2,1))
   for p in np.unique(g):
    ix=np.flatnonzero(g==p);P[1:,ix]=ix[rng.random((S+1,len(ix))).argsort(axis=1)]
   noise=P[-1].copy();pp=P[:-1];signal=rng.choice(n,count,replace=False)
   noise[signal]=signal;mm=M[noise];acc+=int((mm==M).sum())
   X=D[noise,pp].sum(axis=1)
   select=mm[upper[0]]==mm[upper[1]];a=upper[0][select];b=upper[1][select]
   Y=A[pp[:,a],pp[:,b]].sum(axis=1)
   direct_yes+=int(ptest(np.column_stack((X,Y)))<=.05)
   # A one-to-one relabeling with symbols disjoint from all body glyphs
   # deactivates every literal equality test; test only the remaining 8 measures.
   bij_yes+=int(ptest(Y)<=.05)
  Z[count]={'n_forced':count,'mean_true_initial_matches_including_chance':round(acc/R,4),
            'identity_detected':direct_yes,'masked_bijection_detected':bij_yes,
            'identity_rate':direct_yes/R,'masked_rate':bij_yes/R}
 return {'experiments_per_level':R,'permutations_per_experiment_including_obs':S+1,'alpha':.05,'data':Z}
def main(folder=HERE,out=HERE):
 results=json.loads((Path(out)/'results.json').read_text());extra={'adjacent_order':{},'six_row_prediction':{}}
 for t,pp in results['transcriptions'].items():
  d=pp['f49v'];extra['adjacent_order'][t]=order_check(d)
  loc=read(t,Path(folder))['f49v'];m,l,g=prepare(loc,pairing('f49v',loc),'group' if t!='GC2a-n' else 'raw')
  rec=[]
  for a,b in zip(range(8,14),range(15,21)):
   same=bool(isknown(m[a]) and m[a]==m[b])
   rec.append(dict(row1=a+1,row2=b+1,mark1=''.join(m[a]),mark2=''.join(m[b]),same_observed_mark=same,
                   predicted_first=l[a][0][0],actual_first=l[b][0][0],predicted_last=l[a][-1][-1],actual_last=l[b][-1][-1]))
  ex=[r for r in rec if r['same_observed_mark']]
  extra['six_row_prediction'][t]={'rows':rec,'known_pairs':len(ex),
             'same_first':sum(r['predicted_first']==r['actual_first']for r in ex),'same_last':sum(r['predicted_last']==r['actual_last']for r in ex)}
  if t=='ZL3b-n':
   extra['exclude_first_unaligned']=rowtest(m[1:],l[1:],g[1:])['maxZ_global_p']
   extra['power_f49v']=run_control(l,g)
 (Path(out)/'controls.json').write_text(json.dumps(extra,ensure_ascii=False,indent=2)+'\n')
if __name__=='__main__':main(*sys.argv[1:3])
