"""Integer certificate for the hard supplemental question; no MILP or core imports."""
import collections,os,itertools,json,re
from pathlib import Path
R=Path(os.environ['VM_ROOT'])
def read(p):return json.loads(Path(p).read_text())
def put(p,v):Path(p).write_text(json.dumps(v,sort_keys=True,indent=1)+'\n')
def label(cut):
 return cut[:3] if cut[1:3]in ('04','12','13') else cut[1:3]
def parse(p):
 d=collections.defaultdict(lambda:collections.defaultdict(set))
 pool=read(R/'round19-linear-leaf/images.json')
 for s in p.read_text().splitlines():
  q=re.match(r'^<([^.,]+)\.(\d+),.P\d[^>]*>\s*(.*)',s)
  if q and q[1]in pool:
   body=re.sub('<[^>]*>','',q[3].replace('<->','.').replace('<~>','.'))
   for token in re.findall(r'(?<![^.\s])[a-z]+(?![^.\s])',body):
    d[q[1]][token].add(int(q[2]))
 assert len(d)==120
 return d
def main():
 maps=read('chart.json');caps=collections.defaultdict(set)
 for c,forms in maps.items():caps[label(c)].update(w for w in forms if '.'not in w)
 assert len(caps)==16
 records={e:parse(R/p)for e,p in [('ZL','ZL3b-n.txt'),('IT','calendar/IT2a-n.txt'),('RF','calendar/RF1b-er.txt')]}
 faces=sorted(records['ZL'])
 words={f:set.intersection(*(set(d[f]) for d in records.values()))for f in faces}
 def support(w,ff=faces):return sum(w in words[f]for f in ff)
 def leaves(w):return {f[:-1]for f in faces if w in words[f]}
 available={k:sorted(w for w in forms if len(leaves(w))>=4)for k,forms in caps.items()}
 # Hard words: even if the caller ignores the optional 'all bands' constraint, two classes are impossible.
 assert [k for k in sorted(available) if not available[k]]==['R12','R13']
 picked=read('hard-witness.json')
 assert len(picked['faces'])==len({f[:-1]for f in picked['faces']})==12
 assert 'f9v'in picked['faces'] and len(set(picked['symbols'].values()))==len(picked['symbols'])==14
 assert sorted(picked['symbols'])==sorted(k for k in available if available[k])
 assert {k[-2:]for k in picked['symbols']}=={f'{k:02d}'for k in range(1,14)}
 for k,w in picked['symbols'].items():
  assert w in available[k]
  actual={f for f in picked['faces']if w in words[f]}
  assert len(actual)>=4 and actual==set(picked['lines'][k])
  for f,row in picked['lines'][k].items():
   assert all(row[e]in records[e][f][w] for e in records)
 assert any(w in words['f9v'] for w in picked['symbols'].values())
 fixed=['06','10','11','L13','L04','R04']
 sets=[t for t in itertools.product(*(available[k]for k in fixed))if len(set(t))==len(t)]
 assert len(sets)==3
 # 6 forced roles x 4 leaves = 24 required incidences. A subset of <=11 leaves including f9v
 # can be padded to 11 with no loss. The first bound permits opposite sides, except f9r.
 cases=[]
 for group in sets:
  tally={f:sum(v in words[f]for v in group)for f in faces if f!='f9r'}
  top=tally['f9v']+sum(sorted((a for f,a in tally.items()if f!='f9v'),reverse=True)[:10])
  case={'roles':dict(zip(fixed,group)),'upper':top};cases.append(case)
  if top<24:continue
  triples=[f for f,a in tally.items()if a==3];pairs=[f for f,a in tally.items()if a==2]
  solos=[f for f,a in tally.items()if a==1 and 'qotal'in words[f]]
  assert top==25 and max(tally.values())==3 and len(triples)==4 and tally['f9v']==1
  assert 'qotal'in group
  # At most three of the six qotal faces co-witness another of these six; a singleton is forced.
  assert len([f for f,a in tally.items()if a>=2 and 'qotal'in words[f]])==3
  # f9v + four triples + five doubles + one extra singleton can hit 24 only at equality.
  assert 'qotal'not in words['f9v'] and len(solos)==3 and len(pairs)==14
  rows=[];outcome=collections.Counter()
  for single,extra in itertools.product(solos,itertools.combinations(pairs,5)):
   choose=['f9v']+triples+list(extra)+[single]
   if len(set(f[:-1]for f in choose))<11:continue
   if min(support(w,choose)for w in group)<4:continue
   bounds={w:support(w,choose)for w in available['L12']}
   assert max(bounds.values())<4
   outcome[max(bounds.values())]+=1
   rows.append([choose,bounds])
  case.update(forced_three=triples,double_options=pairs,forced_single_options=solos,states=len(rows),best_histogram=outcome,admissible_6=rows)
  assert len(rows)==48
  print('Bound for L12',outcome)
 assert [v['upper']for v in cases]==[22,23,25]
 put('certificate.json',{'eligible':available,'six':cases,'capacity':24,'hard_minimum':12})
 # Independently check every upper-envelope segmentation witness; support is role-wise, no common parsing asserted.
 inc=read('incidence.json')
 for case,sols in read('witnesses.json').items():
  for num,proof in sols.items():
   ff=proof['pages']
   assert len(set(ff))==proof['witness_size']==len(ff)<=11
   lab=label if num=='16'else lambda x:x[1:3]
   counts=collections.Counter(k for f in ff for k in {lab(x)for x in inc[case][f]})
   assert proof['eligible']==sorted(k for k,n in counts.items()if n>=4)
   assert len(proof['eligible'])>=(14 if num=='16'else 13)
 print('12-leaf certificate and 64 permissive certificates verified')
if __name__=='__main__':main()
