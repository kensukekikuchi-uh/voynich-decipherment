"""Check coverage, classes, plate hashes, signed-down readings and probability independently."""
from lexicon import *
from math import isclose
def confirm_stats(result):
 # Independent float DP: enumerate each actual index as an endpoint, not a type pair.
 import numpy as np
 probs=np.ones(1,dtype=np.longdouble)
 for n,i,m,times in result['counts_profile']:
  s='i'*i+'m'*m+'-'*(n-i-m)
  scores=[int(s[a]=='i')+m-int(s[a]=='m')-int(s[b]=='m') for a,b in itertools.permutations(range(n),2)]
  pmf=np.bincount(scores).astype(np.longdouble)/len(scores)
  for _ in range(times):probs=np.convolve(probs,pmf)
 assert isclose(probs.sum(),1,abs_tol=1e-10)
 tail=float(probs[result['combined']['observed']:].sum())
 assert isclose(tail,float(result['combined']['inclusive_upper_tail']),rel_tol=2e-11,abs_tol=0)
def check():
 lock();lock('LOCK2')
 for ind in ('images.json','corpus.json'):
  for f in read(ind):source(f,ind)
 r=read('readers.json'); q=read('marks.json')
 from actual import plate as make
 if '--check-png' in sys.argv:
  import io
  b=io.BytesIO();make()[0].save(b,format='PNG');assert sha(b.getvalue())==r['chart']['sha256']
 out={}
 for agent in ('structure','cipher'):
  y=r['chart'][agent]['calls'];assert len(y)==len(q)
  known=[(a,d[-1])for a,d in zip(y,q)if d[-1]!='1/2']
  out[agent]={'known':len(known),'correct':sum(a==b for a,b in known),'uncertain':sum(a=='?' for a,b in known),'target':{d[-2]:a for a,d in zip(y,q)if d[-1]=='1/2'}}
 a=list(lines()); fs={n.split('.')[0]for n,t,x in a}
 labels=Counter(t[1:]for n,t,x in a for w in x if t[1]=='L'and t[1:]!='Lx')
 out['units']={'panel_ids':len(fs),'sides':len({re.match(r'^f\d+[rv]?',n)[0]for n in fs}),'printed_leaf_integers':len({re.match(r'^f\d+',n)[0]for n in fs}),'mapped_panels':len({n.split('.')[0]for n,t,x in a if set(x)&set(mappings_cached)}),'scored_role_panels':len({n.split('.')[0]for n,t,x in a if len(x)>=3 and set(x)&(initial|medial)}),'labels':sum(labels.values()),'classes':dict(labels)}
 info={x[1]:x[2]for tx in source('m23eva.txt').read_text().splitlines() if (x:=re.match(r'^<(f\w+)>.*?\$I=(\w)',tx))}
 z=read('positions.json');selected={'V':['f100r','f102v2'],'L':['f94v'],'A':['f90r2','f94v']}
 out['jar_context']=[[g,v,info[v],n,tc,w] for g,fo in selected.items()for v in fo for n,tc,ix,w in z['strict']['specified'][g][v]]
 assert len(out['jar_context'])==5 and not any(t[4][1:]=='Lc' for t in out['jar_context'])
 out['transfer']={}
 for mode in ('surface','strong'):
  versions={k:{g:s['same_as_origin']for g,s in t[mode]['stats'].items()}for k,t in z['other'].items()}
  common={g:[p for p in fo[1:]if all(p in t[g]for t in versions.values())]for g,fo in targets.items()}
  out['transfer'][mode]={'per_version':{k:sum(map(len,t.values()))for k,t in versions.items()},'all':common}
 confirm_stats(read('exact.json'))
 out['independent_float_dp_checked']=True
 save('review.json',out);print(out)
if __name__=='__main__':
 mappings_cached=mappings()
 check()
