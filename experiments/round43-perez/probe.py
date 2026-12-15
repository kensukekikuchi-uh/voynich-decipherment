#!/usr/bin/env python3
"""Check fixed VOYNICH Roman transcriptions, not a translation or conjectural mapping."""
import collections
import gzip
import hashlib
import json
import os
import pathlib
import re
import sys

pack, root, historical=map(pathlib.Path,sys.argv[1:4])
sha=lambda v: hashlib.sha256(v.read_bytes()).hexdigest()
assert sha(pack/'PLAN.md')=='57bfb4d14a4509d631a7dca97892aef3c34ca2f1cc1ac7352a62b428caa758fc'
assert sha(historical)=='d29491a847529ff0b5fcff8b51e707b59e093c9629ce0cf2e179c6c8d65d52da'
m={
 'ZL':('ZL3b-n.txt','bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc'),
 'IT':('structure/IT2a-n.txt','7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5'),
 'VT':('structure/VT0e-n.txt','e13ba5e073cae54722bc095db8eb9a1aa9c7105f45a70f66a0aad236077f2426'),
 'RF':('structure/RF1b-e.txt','e7d3238e35743e06c63367a933909ec37b1e2de7ada3a1b449447eafa1918782'),
}
for fn,h in m.values():
 assert sha(root/fn)==h,fn
# exact units from primary proposal, under 25 source words; manuscript readings, not meaning.
C={
 'south':['toal.daim.sakar.dam','solair.cfhey.solal.daly'],
 'west': ['okeol.chol.ar.okol.dam','koaiin.ofyl.ol.ofalaiin.oar'],
}
base={'south':(7,8),'west':(9,10)}
old={'south':('C.3a','C.3b'),'west':('C.4a','C.4b')}
F=['f67v2','f68r1','f68r2','f68r3']
terms='dam daim daig daij sakar rakar solair solal ar oar'.split()
rares=set(terms)-{'ar','oar'}
def modern(line):
 line=re.sub(r'<[^>]*>','',line.replace('<->','|').replace('<~>','|'))
 return [[w for w in unit.split('.') if w] for unit in line.strip().split('|')]
def archival(line):
 line=re.sub(r'\{[^}]*\}','',line).replace('!','')
 # terminal lines from the archival form: the forced break never joins the next row.
 return [[w for w in unit.split('.') if w]
         for unit in re.split(r'[-=]',line.strip()) if unit.strip()]
def by_role(role):
 s=role[1:]
 if s=='P0':return 'P0'
 if s=='Pb':return 'caption'
 if s.startswith('L'):return 'label'
 if s.startswith(('R','C')):return 'radial_or_circular'
 return s
def read_m(path):
 out=collections.defaultdict(dict)
 for line in path.read_bytes().decode('latin1').splitlines():
  mm=re.fullmatch(r'<(f\d+r\d|f\d+v\d)\.(\d+),(.\w\w)>\s*(\S.*)?',line)
  if not mm:continue
  f,n,role,content=mm.groups()
  if f not in F:continue
  assert int(n) not in out[f]
  out[f][int(n)]=(by_role(role),modern(content or ''))
 return out
def read_h(path):
 out=collections.defaultdict(dict)
 for line in gzip.decompress(path.read_bytes()).decode('latin1').splitlines():
  mm=re.fullmatch(r'<(f\d+r\d|f\d+v\d)\.([^;]+);([HCVU])>\s*(.*)',line)
  if not mm:continue
  f,n,w,content=mm.groups()
  if f not in F:continue
  assert (w,n) not in out[f]
  out[f][w,n]=archival(content)
 return out
def norm_words(line):
 return [x if re.fullmatch(r'[a-z]+',x) else None for x in line]
def transform(words,v):
 if v==0:return words
 if v==1:return words[1:]+words[:1]
 if v==2:return words[-1:]+words[:-1]
 if v==3:return words[::-1]
 raise ValueError(v)
def same_span(spans,target):
 return [m+1 for m,part in enumerate(spans or ()) if part==target]
def exact_cohort(a,b):
 return len(a)==len(b) and all(i==j for i,j in zip(a,b))
def sequence_probe(rows,fn):
 research={}
 for side,target in C.items():
  w=[s.split('.') for s in target]
  observed=[fn(rows,side,i) for i in range(2)]
  by_row=[]
  for want,obs in zip(w,observed):
   x={'observed':obs,'exact':bool(same_span(obs,want)),
      'group_counts':None if obs is None else [len(p) for p in obs]}
   if obs is not None:
    if len(obs)==1 and len(obs[0])==len(want):
     x['fixed_pos_agree']=sum(u==v for u,v in zip(obs[0],want))
   by_row.append(x)
  args=[sum(bool(same_span(o,transform(p,v))) for o,p in zip(observed,w)) for v in range(4)]
  research[side]={'rows':by_row,'n_4_controls':args,'both_rows_exact':args[0]==2}
 return research
def held(rows):
 other={}
 sequences=[(side,i+1,line.split('.')) for side,a in C.items() for i,line in enumerate(a)]
 double=[(side,'wrap',a[0].split('.')+a[1].split('.')) for side,a in C.items()]
 targets=[(side,ix,pr,pr[z:z+2]) for side,ix,pr in sequences for z in range(len(pr)-1) if all(term in rares for term in pr[z:z+2])]
 for f in F[1:]:
  breakdown=collections.defaultdict(collections.Counter)
  locations={a:[] for a in terms}
  rare_pairs=[]
  full=[]
  for k,(j,parts) in rows[f].items():
   breakdown[j]['rows']+=1
   for seg,s in enumerate(parts,1):
    n=norm_words(s)
    breakdown[j]['groups']+=len(s)
    breakdown[j]['clear_groups']+=sum(x is not None for x in n)
    breakdown[j]['clear_2seqs']+=sum(x is not None and y is not None for x,y in zip(n,n[1:]))
    for i,x in enumerate(n,1):
     if x in terms:locations[x].append((k,j,seg,i))
    for side,ix,pr in sequences+double:
     for off in range(len(n)-len(pr)+1):
      if exact_cohort(n[off:off+len(pr)],pr):full.append((side,ix,k,seg,off+1))
    for side,ix,pr,x in targets:
     for off in range(len(n)-len(x)+1):
      if exact_cohort(n[off:off+len(x)],x):rare_pairs.append((side,ix,k,seg,off+1))
  other[f]={'denominator_by_role':breakdown,'terms':locations,'exact_single_physical_span':full,'ordered_rare_pairs':rare_pairs}
 return other
def witnesses(h):
 return {edition:sequence_probe(h,lambda a,side,i:a.get((edition,old[side][i]))) for edition in 'HCVU'}
assert modern("aa.cc,d<->sakar.dam") == [['aa','cc,d'],['sakar','dam']]
assert archival('dam.!daig<no>-') == [['dam','daig<no>']]
assert archival('okeol.chol.ar.okal!dam-') == [['okeol','chol','ar','okaldam']]
assert archival('***{Illegible}!!!=') == [['***']]
assert exact_cohort(['dam'],['dam']) and not exact_cohort(['dam'],['daim'])
assert not exact_cohort(['d','aim'],['daim'])
assert transform(['aaa','bb','c'], 1)==['bb','c','aaa']
rows={a:read_m(root/fn) for a,(fn,h) in m.items()}
for e,r in rows.items():
 assert set(r)==set(F),(e,set(r))
archive=read_h(historical)
ret={
 'caption_comparison':{e:sequence_probe(r['f67v2'],lambda d,b,i:(d.get(base[b][i]) or (None,None))[1]) for e,r in rows.items()},
 'published_1998_file_comparison':witnesses(archive['f67v2']),
 'stolfi_native_training_bifolio_test_note':'f67 and f68 are on the same bI1 according to Stolfi. Not a physically independent sheet.',
 'held_modern':{e:held(r) for e,r in rows.items()},
}
print(json.dumps(ret,ensure_ascii=False,sort_keys=True,indent=2))
