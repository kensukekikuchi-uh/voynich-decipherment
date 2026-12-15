"""Direct positional assertions in recorded abstract: raw counts, no guessed language."""
from alphabet import *
from itertools import permutations
from fractions import Fraction
from math import comb
P=['chan','saiin']
T=['shor','ckhy','chol']
def events(words,q):
 # Counts of target tokens. The center is ckhy, or the last token saiin.
 out=Counter();w=q[1];m=len(q)
 for i,v in enumerate(words):
  if v!=w:continue
  out['targets']+=1
  if i>0 and words[i-1:i+m-1]==q:out['adjacent']+=1
  left=q[0] in words[:i]
  right=m==3 and q[2]in words[i+1:]
  if left:out['prior']+=1
  if right:out['following']+=1
  if left and (m==2 or right):out['ordered']+=1
 return out
def expectation(words,q):
 # Uniformly placing one labelled anchor relative to a matching L and R copies.
 # P(no L before)=1/(a+1); P(no R after)=1/(b+1); the overlap requires
 # all R, then anchor, then all L; probability 1/[(a+b+1) * comb(a+b,a)].
 n=len(words);a=words.count(q[0]);t=words.count(q[1])
 if not t or not a:return Counter()
 e=Counter();e['ordered']=Fraction(t*a,a+1)
 if len(q)==2:
  e['adjacent']=Fraction(t*a,n)
 else:
  b=words.count(q[2]);e['ordered']+=t*(Fraction(1,(a+b+1)*comb(a+b,a))-Fraction(1,b+1))
  e['adjacent']=Fraction(t*a*b,n*(n-1))
 return e
def test():
 for q in (P,T):
  for words in [q,['x']+q*2,q[::-1],q+q[:-1],q+q[1:],q[1:]]:
   E=expectation(words,q);O=Counter()
   D=list(permutations(words))
   for perm in D:O.update(events(list(perm),q))
   assert all(E[k]==Fraction(O[k],len(D))for k in ('adjacent','ordered'))
 assert events(T,T)['adjacent']==events(P,P)['adjacent']==1
 assert events(T[:2]+['x']+T[2:],T)['ordered']==1 and not events(T[:2]+['x']+T[2:],T)['adjacent']
 assert not events(T[::-1],T)['ordered']and not events(P[::-1],P)['ordered']
def irows(ed):
 src=(R/iv.files[ed][0]).read_text(encoding='latin1')
 D=iv.sample(ed)
 labels={};keys={};last_p=None
 units=defaultdict(lambda:defaultdict(dict))
 for raw in src.splitlines():
  if m:=re.match(r'^<(f[^.,>]+)>\s+<!.*?\$I=(\w)',raw):
   page,section=m.groups();labels[page]=section;last_p=None
  if not (m:=re.match(r'^<(f[^.>]+[.]\d+),(.+?)>',raw)):continue
  key,locus=m.groups();assert page==key.split('.')[0]
  t=D[page][key]
  if locus[1:2]!='P':last_p=None;continue
  if last_p is None or '<%>' in raw or locus[0] in '@*':last_p=key
  units[page][last_p][key]=t
  if '<$>'in raw:last_p=None
 assert set(D)==set(labels)
 return D,units,labels
def describe(rows,q,use_line=False):
 S=Counter();E=Counter();ls=defaultdict(list);freq=Counter()
 for key,w in rows:
  stat=events(w,q);S.update(stat);freq.update(w)
  if use_line:E.update(expectation(w,q))
  for k in ('adjacent','prior','following','ordered'):
   if stat[k]:ls[k].append(key)
 answer={'groups':len(rows),'frequency':{v:freq[v]for v in q},'targets':S['targets'],'adjacent':S['adjacent'],'ordered':S['ordered'],'prior':S['prior'],'following':S['following']if len(q)==3 else None,'ordered_in':ls['ordered'],'adjacent_in':ls['adjacent']}
 if use_line:
  answer['row_shuffle_exact_mean']={k:str(E[k])for k in ('adjacent','ordered')}
 return answer
def group(ed):
 docs,units,labels=irows(ed)
 out=dict(source=iv.files[ed])
 for is_h,domain in ((1,'herbal'),(0,'other')):
  sub={f:D for f,D in docs.items() if int(labels[f]=='H')==is_h}
  result=out[domain]={'faces':len(sub)}
  for q in (T,P):
   # All loci wider unspaced search, respecting reading alternatives.
   tag='.'.join(q);res=result[tag]={'unspaced_loose':iv.permissive(q,sub)}
   for join in (False,True):
    rows=[];pars=[];ff=[]
    for f,D in sub.items():
     ff.append((f,[w for k,i,w in iv.words(D,join)]))
     for pid,p in units[f].items():
      words=[]
      for k,t in p.items():
       ws=iv.terms(t,join)
       rows.append((k,ws));words.extend(ws)
      pars.append((pid,words))
    res['join'if join else'split']={'line':describe(rows,q,True),'paragraph':describe(pars,q),'face':describe(ff,q)}
 return out
if __name__=='__main__':
 test()
 print(json.dumps({ed:group(ed)for ed in iv.files},indent=1,ensure_ascii=False))
