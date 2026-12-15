from blind import *
def report():
 for manifest,h in [('START','a875fae5d829e3f3ceb9481cbe21e6cb65b7b68d0bc7a8bd7a2c9010dae8c0e1'),('PHASE2','7a80b22f535e41296c72b2b58ab5778f99043fc06132ad7190b1bdff52d79f63')]:
  p=D/manifest
  assert v.sha(p)==h
  q,n=p.read_text().split()
  assert v.sha(D/n)==q
 data=json.loads((D/'reads.json').read_text())
 k=json.loads((D/'key.json').read_text())
 demo={a['photo']for a in k['demo']};test={a['photo']for a in k['test'] if not a['target']};targets={a['photo']for a in k['test'] if a['target']}
 assert len(demo)==3 and len(test)==11 and not (demo&test or demo&targets or targets&test)
 assert len(k['test'])==25
 for p in test:assert sorted(r['group']for r in k['test']if r['photo']==p)==['A','B']
 def score(rr):
  calls=''.join(rr['rows']);assert len(calls)==len(k['test']) and set(calls)<={'A','B','?'}
  control={};spot={}
  for c in 'AB':
   res=[x for x,r in zip(calls,k['test'])if not r['target']and r['group']==c]
   control[c]=dict(n=len(res),correct=res.count(c),missing=res.count('?'))
  for n,(x,r) in enumerate(zip(calls,k['test']),1):
   if r['target']:spot[r['word']]=dict(panel=n,verdict=x,edition=r['group'])
  balanced=sum(y['correct']/y['n']for y in control.values())/2
  return dict(controls=control,balanced_accuracy=round(balanced,5),eligible=balanced>=.75,spots=spot)
 scores={rr['id']:score(rr)for rr in data['readers']}
 elig=[s['spots']for s in scores.values() if s['eligible']]
 ok=len(elig)>=2 and all(all(u[k]['verdict']in 'AB' and u[k]['verdict']==elig[0][k]['verdict']for u in elig)for k in elig[0])
 out=dict(scores=scores,all_three_resolved=ok,distinct_response_vectors=len(set(''.join(r['rows'])for r in data['readers'])))
 if '--images'in sys.argv:
  for name in ['demo','test']:assert v.sha(v.C/'blindpair9'/(name+'.png'))==data[name+'_sha256']
 print(scores['R1']);print('All 3 resolved:',ok)
 save(out,'score.json')
if __name__=='__main__':report()
