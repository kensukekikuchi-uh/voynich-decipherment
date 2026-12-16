"""Cross-case summary under the exact conditions of the frozen statements."""
from baseline import *
def load(f):
 return json.loads(Path(f+'.json').read_text())
def main():
 calend=load('calendar');plain=load('exact');full=load('full')
 mixed=load('intervals')['analysis'];extra=load('conflicts')
 counter=Counter();pubmax=0;results={};uniform={};N=math.factorial(22);evid={}
 for k,v in plain['scores'].items():
  old=calend['analysis'][k];s=full['analysis'][k]
  assert v['sum']==s['sum']==N
  assert v['known']==s['known']==old['n']-old['missing']
  assert not any(old['Pubs'].values())and not any(s['Pubs'].values())
  row={'n':old['n'],'known':v['known'],'unknown':old['missing'],'best':v['best'],'tied':v['n_optimal'],'max_if_unknown_score':v['unknown_as_free_hits'],'WLC_best':s['best'],'WLC_tied':s['n_optimal'],'WLC_max_if_unknown_score':s['unknown_as_free_hits']}
  for cal in ed53:
   p=old['calendars'][cal];q=s['calendars'][cal]
   assert v['subset'][cal]['witness_subset_score']==v['best']and q['native']['max']==s['best']
   assert p['length']['n']==q['length']['n']
   assert all(t['eligible']==t['starts'] and t['denominator']==old['n'] for u in (p,q)for t in u['phase'].values())
   row[cal]=dict(n_matched=p['length']['n'],hits=p['length']['hits'],WLC_hits=q['length']['hits'],row_min=min(t['min']for t in p['phase'].values()),WLC_row_min=min(t['min']for t in q['phase'].values()))
  uniform[k]=row
 for k,d in mixed.items():
  old=d['opt_over_union'];lo=d['realized'];hi=old['best']
  assert old['sum']==N and lo<=hi
  if hi>lo:
   assert extra[k]['union_max']==hi and extra[k]['lower']==lo and hi-lo==1
   assert sum(math.factorial(u['free']) for u in extra[k]['terminals'])==old['n_optimal']
   best=extra[k]['true_max']
  else:best=lo
  assert d['parses']=={'ZL':2**62,'IT':1,'RF':32}[k[:2]]
  assert len(d['published'])==8
  peak=max(x[2]for x in d['published'])
  assert peak==0
  pubmax=max(pubmax,peak)
  left=[t['low']for t in d['matched_envelope'].values()]
  right=[t['high']for t in d['matched_envelope'].values()]
  assert all(u<=v for a,b in zip(left,right)for u,v in zip(a,b))
  counter[k[:2]]+=1
  results[k]=dict(lo=lo,hi=hi,exact=best,min_available=min(x[0]for x in left),max_available=max(x[0]for x in right),min_hits=min(x[1]for x in left),min_hits_masked=min(x[2]for x in left),pubmax=peak)
 assert counter==dict.fromkeys(editions,8)
 for ed in [*editions,'all']:
  sub={k:v for k,v in results.items()if k.startswith(ed)or ed=='all'}
  stats={'n':len(sub)}
  for field,f in [('exact',max),('hi',max),('min_available',min),('max_available',max),('min_hits',min),('min_hits_masked',min)]:
   value=f(t[field]for t in sub.values());stats[field]=[value,sorted(k for k,t in sub.items()if t[field]==value)]
  evid[ed]=stats
  print(ed,*[(k,v[0])for k,v in stats.items()if k!='n'])
 assert evid['all']['exact'][0]==evid['all']['hi'][0]==21<evid['all']['min_hits_masked'][0]==41
 assert min(v[cal]['row_min']-v['max_if_unknown_score'] for v in uniform.values()for cal in ed53)>0
 assert min(v[cal]['WLC_row_min']-v['WLC_max_if_unknown_score'] for v in uniform.values()for cal in ed53)<0
 save('rollup.json',dict(conditions=results,summary=evid,original=uniform,published_adaptive_max=pubmax,n_22_permutations=N))
if __name__=='__main__':main()
