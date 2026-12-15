"""Post-measurement audit of finite support. Neither a new score nor a rescue.
If literal trigrams are preserved, the cross-boundary trigrams bcd and def must be attested.
The converse is not true: those occurrences may be on the wrong folios or in the wrong slots.
"""
from chain import *
def support(text):
 idx,types=makeindex(text);rows={}
 for v in sorted(types):
  if len(idx[v])!=2:continue
  left=[t for t in sorted(types)if v!=t and t[-1]==v[0]]
  right=[t for t in sorted(types)if v!=t and t[0]==v[-1]]
  K=[a for a in left if (a[1],v[0],v[1])in idx]
  L=[b for b in right if (v[1],v[2],b[1])in idx]
  rows[' '.join(v)]=dict(U=[' '.join(a)for a in left],W=[' '.join(a)for a in right],
                         U_with_bridge=[' '.join(a)for a in K],W_with_bridge=[' '.join(b)for b in L],
                         combinations=sum(a!=b for a in K for b in L))
 return rows
def target(tags,text,within):
 # Which of the layer assignments can influence the fixed anchor event, not the existence of any chain?
 # Required word positions are underlined by intervals in zero-based full segmented lines, end excluded.
 wanted={'f79v.40':(7,10),'f80r.16':(1,6),'f80v.31':(3,8),'f75v.47':(0,3)}
 required=defaultdict(set)
 for line,(i,j)in wanted.items():
  indices=[(r,u)for r,(f,s,l,u,n)in enumerate(tags)if l==line and u<=i and u+len(text[r])>=j]
  assert len(indices)==1
  r,u=indices[0];required[r]=set(range(i-u,j-u))
 goal={r:{i:text[r][i]for i in ps}for r,ps in required.items()}
 classes0=classes(tags,text,2,within);needed=[]
 for d,rows in classes0[::-1]:
  # If a word is in a suffix, any donor in this class is possible, preserving its distance from the end.
  depths={len(text[r])-i for r in rows for i in required[r]if i>=len(text[r])-d}
  if not depths:continue
  for r in rows:required[r].update(len(text[r])-j for j in depths)
  needed.append((d,rows))
 needed.reverse();results=Counter()
 for combo in itertools.product(*(list(itertools.permutations(rows))for _,rows in needed)):
  copy=text.copy()
  for (d,rows),perm in zip(needed,combo):
   old=copy.copy()
   for r,p in zip(rows,perm):copy[r]=old[r][:-d]+old[p][-d:]
  match=all(copy[r][i]==letter for r,words in goal.items()for i,letter in words.items())
  results[match]+=1
 return dict(classes=[dict(depth=d,rows=[tags[r][2]for r in rows],tails=[' '.join(text[r][-d:])for r in rows])for d,rows in needed],
             anchored=results[True],choices=sum(results.values()))
def optional():
 output={};f=triples.voy(ED[0])[1]
 for group in (TEST,DISC):
  tags,text=extract(f,SELECT[group]);a=support(text);n=sum(bool(row['combinations'])for row in a.values())
  output[group]=dict(possible_centers_upper=n,detail=a)
  if group==TEST:assert n==0
  if group==DISC:
   for k,within in [('folio',True),('stratum',False)]:
    b=target(tags,text,within)
    assert b['choices']==(2 if within else 3)*b['anchored']
    output[group][k]=b
    print(k,b)
  print(group,n)
 z={}
 for ed in ED[:2]:
  f=triples.voy(ed)[1];tags,text=extract(f,SELECT[DISC])
  idx,_=makeindex(text)
  c=idx['ol','chedy','qokain']
  z[ed]=dict(centers=[tags[r][2]for r,i in c],
   line18=next(l for l in triples.source(ed).read_text('latin1').splitlines()if l.startswith('<f78r.18,')))
 output['segmentation']=z
 s=json.dumps(output,sort_keys=True,indent=1)+'\n';p=P/'graph.json'
 if '--make'in sys.argv:p.write_text(s)
 else:assert s==p.read_text()
if __name__=='__main__':optional()
