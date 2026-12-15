from match import *
from itertools import product
from collections import Counter
import re
sys.path.insert(0,str(D.parent/'round12-hannig-terms'))
import study
K={'k':('l',),'o':('o',),'a':('a',),'y':('a',),'e':('c','e','i'),'i':('i','n'),'r':('r',),'d':('b','s','u','v')}
def pieces(w):return re.findall('ch|.',w)
def readings(w,k):
 pts=pieces(w);x=[(p,k.get(p,()))for p in pts]
 return sorted({''.join(z)for z in product(*(a for p,a in x))}),[p for p,a in x if not a]
def main():
 lock('TEST-LOCK')
 cs=json.loads((D/'cases.json').read_text());shot=json.loads((D/'positions.json').read_text())
 assert [k for k,v in shot.items()if v['pass_rule']]==['10','11','13','17','18']
 l,b=readings('k',K)[0][0],readings('or',K)[0][0];f='liror'
 assert f.startswith(l)and f.endswith(b)
 L=K|{'ch':(f[len(l):-len(b)],)}
 assert readings(cs['11']['ZL'][0],L)[0]==[f]
 tests={}
 for n,q in cs.items():
  if q['role']=='train':continue
  w=q.get('crop',q['ZL'][0]);a,e=readings(w,K);b,g=readings(w,L);target=q['target']
  d=dict(input=w,figure=target,isolated_full_group=n in ('13','17','18'),direct_table=dict(output=a,unassigned=e),conditional=dict(output=b,unassigned=g,contains=target in b,unique=b==[target]))
  if n=='14':
   v,why=readings(q['ZL'][0],L)
   d['rest']=dict(input=q['ZL'][0],unassigned=why,minimum_characters=sum(len(z[0])if len(z)and len({len(c)for c in z})==1 else 1 for z in (L.get(y,[])for y in pieces(q['ZL'][0]))),literal=target in v)
  if n=='17':
   x,_=readings(w,L|{'o':('o','u')})
   d['unattested_sensitivity']=dict(allow_o_u=True,ignore_nasal_mark=True,outputs=x,normal_form='luair'in x)
  tests[n]=d
 controls={}
 for e in ('ZL','IT'):
  for c in (False,True):
   d=study.read(e,c)[1];scope={'f4v','f13v'};rows=[];prefix=Counter();types=Counter();loci=defaultdict(list)
   for n,q in cs.items():
    if c:continue
    z=q[e];i=q['index']-1
    assert d[q['loc']]['kind']=='P0';assert d[q['loc']]['w'][i:i+len(z)]==z,(e,n,d[q['loc']]['w'])
   for loc,r in d.items():
    if r['kind']!='P0':continue
    clause=[(i+1,v)for i,v in enumerate(r['w'])if re.fullmatch('[a-z]+',v)]
    if r['page'] in scope:
     for i,v in clause:
      k=(loc,i)
      named=k in {('f4v.1',3),('f13v.1',1),('f13v.1',4)}
      rows.append([loc,i,v.startswith('k'),i==1,named])
    for i,v in clause:
     if v.startswith('kcho'):
      prefix[loc.split('.')[0]]+=1;types[v]+=1
     if v in ('kchoy','kchod','koair'):loci[v].append([loc,i])
   if not c:
    assert sum(z[4]and z[2]for z in rows)==3
   controls[e+('_split'if c else '_join')]=dict(same_2_leaves=dict(all_clear=len(rows),head_clear=sum(x[3]for x in rows),start_k=sum(x[2]for x in rows),head_k=sum(x[2]and x[3]for x in rows),start_k_controls=sum(x[2]and not x[4]for x in rows)),rest_prefix=dict(count=sum(prefix.values()),folios=len(prefix),types=dict(types)),exact_loci=loci)
 return dict(cases=tests,comparison=controls)
from collections import defaultdict
if __name__=='__main__':
 data=main();s=json.dumps(data,ensure_ascii=False,indent=1)+'\n';q=D/'test.json'
 if '--record'in sys.argv:
  with q.open('x')as f:f.write(s)
 else:assert q.read_text()==s
 for i,v in data['cases'].items():print(i,v['conditional'],v.get('rest'))
 for i,v in data['comparison'].items():print(i,v['same_2_leaves'],v['rest_prefix']['count'],v['exact_loci'])
 print(sha(s.encode()))
