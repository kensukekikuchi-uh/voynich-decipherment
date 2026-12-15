import numpy as np,random,json,pathlib
from rules import *
from acquire import check_lock
def synthetic(kind):
 # Only directly tested initials and fields, NOT a reconstructed running historical text.
 d={}
 if kind in ('G','GS'):
  d.update({i:'al' for i in (1,2,4,5,6,7,13,26)})
  d.update({i:'az' for i in (3,11,14,16)})
  d.update({10:'alg',15:'algafra',27:'algarfa'})
  if kind=='GS':
   d.update({i:'saad' for i in (22,23,24,25)})
 if kind=='R':
  d.update({15:'غفر',16:'زبانا',17:'اكليل',22:'سعدذابح',23:'سعدبلع',24:'سعدالسعود',25:'سعداخبيه',26:'مقدم',27:'مؤخر'})
 if kind=='Q':
  for group,z in zip(groups,['calhu','hucal','huidu','calidu','sicca','calsic']):
   for i in group:d[i]=z
  for a,b,f in hq:d[a]=d[b]
 return [tuple(d.get(i,chr(i+320)*2)) for i in range(1,29)]
def run():
 check_lock()
 result={}
 rng=random.Random(826)
 assert clean('a,bc<!a note here>-')[0]=='a'
 assert clean('a.ch[aa:y]k')==['a','ch?k']
 assert segment('ocphchsh',True)==('o','cph','ch','sh')
 assert lexical([['c','h','ch']],True,False)==[('c','h','ch')]
 assert pref(1)(('g','?'),('g','z')) and not pref(2)(('g','?'),('g','?'))
 assert not ident(('?',),('?',))
 assert len(set(map(tuple,A)))==56
 for kind in defining:
  rows=[]
  src=synthetic(kind)
  for orientation in [17,34]:
   alphabet=sorted(set(x for word in src for x in word))
   cipher=alphabet.copy();rng.shuffle(cipher)
   key=dict(zip(alphabet,cipher))
   for flip in [False,True]:
    trial=[None]*28
    for i,s in enumerate(src):
     trial[A[orientation,i]]=tuple(key[x] for x in (s[::-1] if flip else s))
    assert sorted(map(len,trial))==sorted(map(len,src))
    pat=Variant('planted',kind,[s[::-1] if flip else s for s in trial])
    z=pat.batch(A[None,...],True)
    pref_ans=str(orientation//2+4)+('-' if orientation%2 else '+')
    assert pref_ans in z['exact']
    if kind=='GS':
     assert pref_ans in z['pure4']
     assert pref_ans in z['extra_matching']
    if kind=='R':
     assert pref_ans in z['pure3']
    rows.append(dict(angle=pref_ans,flip=flip,n_exact=len(z['exact']),tied_train=z['tied'],T=z['T']))
  result[kind]=rows
  # Break a required holdout invariant, leaving the training part untouched.
  broken=list(src);broken[14]=tuple('zzzzzzzzz')
  h=Variant('negative',kind,broken).batch(A[None,...],True)
  assert '4+' not in h['exact']
 for k,v in result.items():print(k,v[0])
 p=pathlib.Path('controls.json')
 s=json.dumps(result,indent=1)+'\n'
 if p.exists():assert p.read_text()==s
 else:p.write_text(s)
if __name__=='__main__':run()
