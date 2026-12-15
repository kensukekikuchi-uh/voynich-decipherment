"""Falsify arbitrary-length, possibly null, context-free symbol-to-string keys by multiset constraints."""
from anchors import *
from functools import lru_cache
def vectors(ss):
 return {u:tuple(t.count(u) for t in ss) for u in sorted(set(''.join(ss)))}
def feasible(V,b):
 # A bounded search because every nonzero generating vector reduces residual length.
 relevant=[r for r in V if all(x<=y for x,y in zip(r,b))]
 opts={i:[r for r in relevant if r[i]] for i,t in enumerate(b) if t}
 @lru_cache(None)
 def can(y):
  if not any(y):return True
  i=min((i for i,t in enumerate(y) if t),key=lambda i:len(opts[i]))
  return any(can(tuple(j-k for j,k in zip(y,v))) for v in opts[i] if all(p>=q for p,q in zip(y,v)))
 return can(b)
def failure(src,tgt):
 # Deterministic order (rarest output symbol first), not a score.
 V=list(vectors(src).values());T=vectors(tgt)
 for c,t in sorted(T.items(),key=lambda t:sum(t[1])):
  if not feasible(V,t):return c
 return None
def strings(L,f,a,b,form,unit):
 w=[L[f+'.'+str(i)] for i in range(a,b)]
 words=[d['join'] if form=='join' else d['words'][0 if form=='first' else -1] for d in w]
 if unit=='compact':
  words=[re.sub('ckh|cth|cph|cfh|sh|ch',lambda m:dict(ckh='K',cth='T',cph='P',cfh='F',sh='S',ch='C')[m[0]],t) for t in words]
 n=itertools.count(0xf001)
 return [re.sub(r'\?',lambda m:chr(next(n)),t) for t in words]
def run():
 groups,names=families()
 rows=[]; passes=[]
 for source in PATH:
  L=read(source)
  for form,u,(tag,(f,a,b)) in itertools.product(['join','first','last'],['eva','compact'],groups.items()):
   ws=strings(L,f,a,b,form,u)
   for template,series in names.items():
    seq=series.split()
    for way in ['to_plain','to_EVA']:
     count=0
     for d,h,aligned in dihedral(seq):
      inp,out=(ws,aligned) if way=='to_plain' else (aligned,ws)
      err=failure(inp,out)
      if err is None:
       count+=1
       passes.append(dict(source=source,form=form,unit=u,group=tag,template=template,direction=d,phase=h,map=way,inputs=inp,outputs=out))
     rows.append([source,form,u,tag,template,way,24,count])
 # Planted check with nonconstant-length expansion, a null and a repeated letter
 positive_src=names['roman_month'].split()
 K={k:('' if j%5==0 else chr(97+j%26)*(1+j%3)) for j,k in enumerate(sorted(set(''.join(positive_src))))}
 positive_tgt=[''.join(K[k] for k in x) for x in positive_src]
 assert failure(positive_src,positive_tgt) is None
 assert failure(['aaa','bbb','aa'],['ee','ccc','e'])=='e'
 print('Checked',len(rows)*24,'passed necessary counts',len(passes))
 print(collections.Counter((x['template'],x['map']) for x in passes))
 result=dict(tests=len(rows)*24,survived_counts=len(passes),passing=passes,table_columns=['source','part','unit','group','template','way','alignments','passing_count'],table=rows,positive_control=dict(key=K,passed=True))
 (BASE/'stringkeys.json').write_text(json.dumps(result,indent=2))
if __name__=='__main__':run()
