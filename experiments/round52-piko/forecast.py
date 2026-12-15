from common import *
# No inspection of the post 27 Hebrew cell. Direct substitution for each Unicode position.
a,b,v=map(field,(25,28,26))
def transform(t):
 return t.translate(str.maketrans(dict(zip(K['R49'],K['R50']))))
assert len(a)==len(b)and all(len(x)==len(y) for x,y in zip(a,b))
observed=defaultdict(set)
for x,y in zip(a,b):
 for l,r in zip(x,y):
  assert l.isspace()==r.isspace()
  if not l.isspace():observed[l].add(r)
unique={k:next(iter(vv)) for k,vv in observed.items()if len(vv)==1}
assert all(x in K['R49'] or x.isspace()for x in ''.join(a+v))
pred=[transform(x) for x in v]
learn=[ ''.join(c if c.isspace() else unique.get(c,'?')for c in t) for t in v]
save('forecast.json',{'learned':unique,'known':len(unique),'same_on_recto':list(map(transform,a))==b,'versions_equal':learn==pred,'target':27,'from':26,'input':digest(v),'hash':digest(pred),'learnedhash':digest(learn),'hash_normal':digest([normalize(p)for p in pred]),'linehashes':[sha(x.encode()) for x in pred],'nrows':len(v),'nletters':sum(not x.isspace() for x in ''.join(v)),'spaces':dict(Counter(x for x in ''.join(v) if x.isspace()))})
print(len(unique),len(v),digest(pred),learn==pred)
