"""Independent feature extraction from the frozen repository data.
Read only the lexical slots, string literals and ordering of the fixed template tables.
No import, execution or compilation of the downloaded modules. No procedures output.
"""
from proof import *
import random
assert hashlib.sha256((root/'m43repo.zip').read_bytes()).hexdigest()=='19f8fd1c04f36cc2b2ded74665238c51c3b61f31d9574254502d39823c445870'
files=['phase5/latin_corpus_expanded','phase6/improved_latin_corpus']
trees=[ast.parse(read('src/voynich/modules/'+s+'.py')) for s in files]
constants={s.targets[0].id:s.value for t in trees for s in t.body if type(s)==ast.Assign and type(s.targets[0])==ast.Name}
templates={s.name:s.body for t in trees for s in t.body if type(s)==ast.FunctionDef and s.name.startswith('_template_')}
assert len(templates)==36
phase5,phase6,gaps=[[v.id for v in constants[name].elts] for name in ('TEMPLATE_GENERATORS','NEW_TEMPLATES','GAP_FILLING_TEMPLATES')]
assert set(templates)==set(phase5+phase6+gaps)
lex={}
for s in ('macer_floridus','phase6_vocabulary','medical_vocabulary'):lex.update(get_json(s))
def choices(r,a,vars):
 if type(a)==ast.Constant:
  assert type(a.value) in (str,int);return a.value
 if type(a)==ast.Name:return vars[a.id]
 if type(a)==ast.JoinedStr:return ''.join(choices(r,f,vars) for f in a.values)
 if type(a)==ast.FormattedValue:return choices(r,a.value,vars)
 if type(a)==ast.List:return [choices(r,f,vars) for f in a.elts]
 if type(a)==ast.Subscript:
  i=ast.unparse(a)
  if i=='ASTROLOGICAL_TERMS[:12]':return lex['ASTROLOGICAL_TERMS'][:12]
  assert i in {'props[0]','props[1]','bodies[0]','bodies[1]','galenic[0]','galenic[1]','galenic[2]'}
  return vars[a.value.id][a.slice.value]
 if type(a)==ast.BinOp and ast.unparse(a)=='ANIMAL_INGREDIENTS + MINERAL_INGREDIENTS':
  return lex['ANIMAL_INGREDIENTS']+lex['MINERAL_INGREDIENTS']
 if type(a)==ast.Call:
  name=ast.unparse(a.func)
  if name=='rng.choice':return r.choice(choices(r,a.args[0],vars))
  if name=='rng.sample':
   pop=choices(r,a.args[0],vars);cnt=a.keywords[0].value.args[0].value
   assert cnt in (2,3)
   return r.sample(pop,k=min(len(pop),cnt))
  if name=="' '.join":return ' '.join(vars['parts'])
 raise ValueError(type(a))
def instance(r,name,base):
 v=dict(lex);v.update(zip(('plant','quality','moisture','degree'),base))
 stack=list(reversed(templates[name]))
 while stack:
  s=stack.pop()
  if type(s)==ast.Assign:
   v[s.targets[0].id]=choices(r,s.value,v)
  elif type(s)==ast.Expr and type(s.value)==ast.Constant:continue
  elif type(s)==ast.Expr and ast.unparse(s.value.func)=='parts.append':
   v['parts'].append(choices(r,s.value.args[0],v))
  elif type(s)==ast.While and ast.unparse(s.test)=='plant2 == plant':
   for i in range(100):
    if v['plant2']!=v['plant']:break
    v['plant2']=r.choice(lex['EXPANDED_PLANT_NAMES'])
   else:raise ValueError('repeated plant')
  elif type(s)==ast.If:
   key={'len(props) > 1':'props','len(bodies) > 1':'bodies'}[ast.unparse(s.test)]
   stack.extend(reversed(s.body if len(v[key])>1 else s.orelse))
  elif type(s)==ast.Return:return choices(r,s.value,v).split()
  else:raise ValueError(type(s))
 raise ValueError('no lexical slots')
def corpus(supplement=True,gap=True):
 r=random.Random(42);b=random.Random(42+7919);data=latin_list();cut=[len(data)]
 src=next(d for d in trees[1].body if type(d)==ast.ClassDef and d.name=='ImprovedLatinCorpus')
 labels=next(d for d in src.body if type(d)==ast.FunctionDef and d.name=='build_corpus').body
 # One list of short slot structures for the vocabulary expansion.
 cutwords=next(u.body for u in labels if type(u)==ast.For and ast.unparse(u.iter)=='ALL_NEW_VOCAB')[0].value
 catwords=next(u.value.elts for u in labels if type(u)==ast.Assign and ast.unparse(u.targets[0])=='_medical_templates')
 lcc=ast.parse(read('src/voynich/modules/phase11/phonetic_skeletonizer.py'))
 classes=ast.literal_eval(next(u.value for u in lcc.body if type(u)==ast.Assign and ast.unparse(u.targets[0])=='LATIN_CONSONANT_CLASSES'))
 for terms in get_json('phase6_vocabulary').values():
  for w in terms:data.extend(choices(r,cutwords,dict(lex,word=w)).split())
 cut.append(len(data))
 for cat in (('plant_names','anatomical_terms','pharmaceutical_terms','disease_terms','dosage_terms','process_verbs') if supplement else ()):
  for forms in lex['MEDICAL_'+cat.upper()].values():
   for form in forms:
    if len(list(itertools.groupby(classes[a] for a in form.lower() if a in classes)))<3:continue
    for _ in range(lex['CATEGORY_WEIGHTS'].get(cat,1)):
     pattern=r.choice(catwords).body
     data.extend(choices(r,pattern,dict(lex,w=form)).split())
 cut.append(len(data))
 qualities,moisture,degree=[ast.literal_eval(next(u.value for u in labels if type(u)==ast.Assign and ast.unparse(u.targets[0])==n)) for n in ('qualities','moistures','degrees')]
 slots=[lex['EXPANDED_PLANT_NAMES'],qualities,moisture,degree]
 for _ in range(100 if gap else 0):
  base=[b.choice(q) for q in slots];data.extend(instance(b,b.choice(gaps),base))
 cut.append(len(data))
 while len(data)<50000:
  base=[r.choice(q) for q in slots];data.extend(instance(r,r.choice(phase6 if r.random()<0.6 else phase5+phase6),base))
 cut.append(len(data))
 return data,cut
if __name__=='__main__':
 t,c=corpus();print(len(t),len(set(t)),c,hashlib.sha256(' '.join(t).encode()).hexdigest())
