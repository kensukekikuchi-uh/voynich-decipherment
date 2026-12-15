from pathlib import Path
import itertools as it,hashlib,json
B=Path(__file__).resolve().parent
def rd(n):return json.loads((B/(n+'.json')).read_text())
assert hashlib.sha256((B/'before.md').read_bytes()).hexdigest()=='beb99ffba10d5d7565cabd5aa457af7315377df30d44119582e756578079d04c'
sites=rd('sites');panels=rd('screen');controls=rd('controls');yale=rd('yale')
assert list(panels)==[f'f{i}{s}'for i in range(75,85)for s in 'rv']==[d['panel']for d in yale]
assert [int(r['url'].split('/')[5])for r in yale]==list(range(1006208,1006228))
assert list(sites)==[c['id']for c in controls]
BANDS=[(0,.15),(.60,.78),(.74,.93),(.90,1)]
def score(q):
 a,b=q['body'];zones=[f for f,pts in enumerate(q['sites']) if pts]
 for j in zones:
  for x,y in q['sites'][j]:assert 0<=x<q['size'][0] and 0<=y<q['size'][1]
 ys=[(sum(p[1] for p in q['sites'][j])/len(q['sites'][j])-a)/(b-a) for j in zones]
 def inside(z):return sum(BANDS[i][0]<=y<=BANDS[i][1]for i,y in zip(zones,z))
 n=inside(ys);ps=list(map(inside,it.permutations(ys)))
 return ' '.join(f'{i}:{p:.3f}'for i,p in zip(zones,ys)),n,len(zones),ps.count(n),len(ps)
for k,v in sites.items():
 loc,n,N,s,P=score(v);assert n==N
 print(f'{k} {loc} | hits {n}/{N}, equally scoring permutations {s}/{P}')
print('Q13:',len(panels),'screens; no body meeting double-anchor criterion in inspection. Not a classifier.')
