"""Exact inverse residuals: test consistency, do not rescore them as hits."""
from display import get_raw,outputs,trim
from chains import *
import itertools,math
def add(d,x,y):
  """Consistency of pairs; a class is opaque; a literal is an equality."""
  assert len(x)==len(y)
  e=d.copy()
  for a,b in zip(x,y):
    if b.startswith('[') and b!='['+a+']':return None
    if a in e and e[a]!=b:return None
    e[a]=b
  return e
def one_gaps(m,y):
  equal=[k for k,v in y.items() if len(v)==len(m.get(k,[]))]
  left=[k for k,v in y.items() if len(v)+1==len(m.get(k,[]))]
  other=[line(k)for k in y if k not in equal+left]
  direct={}; witness={}
  for k in equal:
    x=[z[0]for z in m[k]]
    direct=add(direct,x,y[k]);assert direct is not None
    for j,v in enumerate(x,1):witness.setdefault(v,[line(k),j])
  orig=json.loads(Path('display.json').read_text())['diagnostics']['overlength']
  choices={};example={}
  for k in left:
    x=[z[0]for z in m[k]]
    prev=orig[line(k)]['positions_strong']
    choices[k]={}
    for j in range(len(x)):
      shorter=x[:j]+x[j+1:]
      g=add(direct,shorter,y[k])
      if g is not None:
        assert j+1 in prev
        choices[k][j+1]={a:b for a,b in g.items() if a not in direct}
      elif j+1 in prev:
        for i,(a,b) in enumerate(zip(shorter,y[k]),1):
          if a in direct and direct[a]!=b:
            example[line(k)+'#'+str(j+1)]=dict(slot_after_gap=i,known_at=witness[a],type_sha=digest(a));break
  # Each choice adds assignments to the same unknown function. They are jointly
  # feasible iff they are pairwise compatible: a union then defines a function.
  good=[];tot=0
  def possible(option):
    a=[choices[k][j]for k,j in zip(left,option)]
    return all(f.get(w,t)==t for f,g in itertools.combinations(a,2) for w,t in g.items())
  for pick in itertools.product(*choices.values()):
    tot+=1
    if possible(pick):good.append(pick)
  # Independent direct check of all locally eligible assignments, without the
  # pairwise constraint reduction.
  directgood=[]
  for combo in itertools.product(*(orig[line(k)]['positions_strong']for k in left)):
    key=direct.copy()
    for k,j in zip(left,combo):
      x=[z[0]for z in m[k]]
      key=add(key,x[:j-1]+x[j:],y[k])
      if key is None:break
    if key is not None:directgood.append(combo)
  assert directgood==good
  assert len(good)>0
  stars=tuple(next(i for i,x in enumerate(m[k],1) if x[0].startswith('*')) for k in left)
  dist=Counter(sum(a==b for a,b in zip(pick,stars))for pick in good)
  return dict(exact_rows=len(equal),known_types=len(direct),not_aligned=other,overshoot=len(left),
        previous_combinations=math.prod(len(orig[line(k)]['positions_strong'])for k in left),
        order=[line(k)for k in left],pilot_and_training_pass=tot,solutions=len(good),alternatives={line(k):sorted({j[i]for j in good})for i,k in enumerate(left)},
        counts_by_n_star_initial=dist,all_initial_star_compatible=stars in good,
        unconditionally_forced_initial=sum(all(j[i]==s for j in good)for i,s in enumerate(stars)),
        other_positions_rejected_by_witness=example,
        solutions_sha=digest(json.dumps(good)),all_vectors=good if len(good)<=20 else None)
def main():
    assert sha256(Path('display.json').read_bytes()).hexdigest()=='327dab68142be89b852f942d33ddfea374fe94b918dee2d06b0a227debf6fb61'
    _,ev,_=long_table(N[0]);m=passage(ev,'index')
    out=outputs(get_raw(),'*')
    print(json.dumps({'with_metadata':one_gaps(m,out),'without_metadata':one_gaps(m,trim(out))},indent=1))
if __name__=='__main__':main()
