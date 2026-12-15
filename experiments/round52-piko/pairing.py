from common import *
from math import factorial
def audit(a,b):
 ok=len(a)==len(b)and all(len(x)==len(y)for x,y in zip(a,b))
 mp={};rv={};tight=ok
 if ok:
  for t,u in zip(a,b):
   for x,y in zip(t,u):
    if x.isspace() or y.isspace():
     if x!=y:tight=False
     continue
    if mp.setdefault(x,y)!=y or rv.setdefault(y,x)!=x:tight=False
 return {'exact_equality':a==b,'same_shape':ok,'any_key':factorial(22-len(mp))if tight else 0,'mapping':mp if tight else None,'equal_positions':sum(x==y for x,y in zip(''.join(a),''.join(b)))if ok else None, 'same_rows':sum(x==y for x,y in zip(a,b))}
def info(n):
 rows=field(n);t=''.join(rows)
 assert not set(t)-set(K['R49'])-{' ','\xa0'}
 assert normalize(t)==' '.join(t.split())
 return dict(n=n,lines=len(rows),letters=sum(len(x)for x in he(t)),words=sum(len(he(r))for r in rows),alphabet=len(set(t)&set(K['R49'])),space=dict(Counter(c for c in t if c.isspace())),sha256=digest(rows))
def demo(n):
 q=[t.strip() for t in post(n).itertext() if re.fullmatch(r'[0-9 ,\u00a0]{16,}',t.strip())]
 r=[[int(v.strip() or '0')for v in t.split(',')]for t in q]
 assert r==K['demo']
 return {'post':n,'cells':[len(t)for t in r],'sha256_letter_rows':digest([render(t,'sheet')for t in r]),'red_ids':ids(''.join(K['sheet']),'sheet'),'space_columns':[[i+1 for i,x in enumerate(t)if x==0]for t in r]}
def main():
 version={};out={'pilot':[demo(20),demo(22)],'permutation':{x:y for x,y in zip(K['R49'],K['R50'])if x!=y},'factorial':factorial(22)}
 se=json.loads(Path('forecast.json').read_text())
 for f,(i,j) in side.items():
  a,b=field(i),field(j)
  key=dict(zip(K['R49'],K['R50']))
  pred=[x.translate(str.maketrans(key))for x in a]
  assert [ids(x,'R49')for x in a]==[ids(x,'R50')for x in b]
  if f=='v':
   assert se['learned']==key
   assert se['hash']==digest(b)==se['learnedhash']
   assert se['linehashes']==[sha(x.encode())for x in b]
  fi=audit(a,b);nr=sum(x!=y for x,y in zip(''.join(a),''.join(b)))
  assert fi['mapping']==key
  out[f]={'from':info(i),'target':info(j),'prediction':digest(pred),'fraction_letters_changed':[nr,info(j)['letters']],'raw_lookup':pred==b,'normalized_lookup':[normalize(t)for t in pred]==[normalize(t)for t in b],'literal_input_to_output':fi,'control_reverse_output':audit(a,[x[::-1]for x in b]),'control_wrong_face':audit(a,field(side['v' if f=='r'else 'r'][1]))}
  print(f,len(a),info(i)['letters'],nr,fi['same_rows'],fi['any_key'],pred==b)
 a=field(25)+field(26);b=field(28)+field(27)
 out['joint_satisfying_keys']=audit(a,b)['any_key'];assert out['joint_satisfying_keys']==1
 save('pairing.json',out)
if __name__=='__main__':main()
