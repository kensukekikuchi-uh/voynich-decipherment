"""Same positions and alternative positive controls, not an interpretation of daiin."""
from literal import *
from endings import marks
t=q[0]
def prefix(s):
 return len(s)>=len(t) and all(c=='?'or c==z for c,z in zip(s,t))
def detail(s):
 dot=tok(s);first=dot[0]if dot else '?'
 return dict(n=1,hard=int(t==first),clear=int(iv.clear(first)),split=int((iv.terms(s,False)or ['?'])[0]==t),joined=int((iv.terms(s,True)or['?'])[0]==t),
  prefix=int(any(prefix(clean(v))for v in iv.variants(s))),any_hard=int(t in dot),any_soft=int(hit({0:s},[t],True)))
def fields(rows):
 return {k:sum(x[k]for x in rows)for k in detail('.')}
def archive():
 V=list(csv.DictReader(io.StringIO(st)))
 rows=[];prior=None;bound=False
 for l in L.decode('latin1').splitlines():
  if not(m:=re.match(r'^<(f1(?:0[3-8]|1[1-6])[rv])\.(\d+),([^;>]+);H>',l)):continue
  p,n,kind=m.groups();value=l.split('>')[1].split()[0].split('.')[0]
  rows.append((p,int(n),kind,value,p!=prior or bound))
  prior=p;bound='<$>'in l
 assert [(p,n,x)for p,n,k,x,y in rows]==[(r['folio'],int(r['index']),r['word']) for r in V]
 assert len(set((p,n)for p,n,*rest in rows))==len(rows)
 def group(openings):
  chosen=[(p,n,x)for p,n,k,x,y in rows if openings==y]
  F=Counter(x for p,n,x in chosen)
  return dict(n=len(chosen),raw=F[t],remove_bang=sum(x.replace('!','')==t for p,n,x in chosen),top=F.most_common(6),hits=[[p,n]for p,n,x in chosen if x==t])
 heads=group(True);others=group(False)
 H=author()['H']
 affected=[(p,n,v,H[p][p+'.'+str(n)].split('.')[0]) for p,n,k,v,y in rows if v!=H[p][p+'.'+str(n)].split('.')[0]]
 return dict(n=len(rows),kinds=Counter(k for p,n,k,x,y in rows),heads=heads,other_lines=others,clipped_tags=affected,unknown=[(p,n,k)for p,n,k,x,y in rows if '%'in x],top=Counter(x for p,n,k,x,y in rows).most_common(8),
  rank_first=sum(x>heads['raw']+others['raw']for x in Counter(v for p,n,k,v,y in rows).values())+1,
  index29=next(y for y in V if y['folio']=='f114r' and y['index']=='29'))
def controls():
 h=json.loads(get(R/'round3-headings/results.json','9a1cf4d47dd9f8e891ad0d57d974df0ccaff58fd84bed291af8a42239e2d80a2'))['controls']['F120']
 return {k:y['first'] for k,y in h.items()}
def column(p,e,D):
 v=D[e][p];stars=assign(p);Z=D['ZL'][p];I=D['IT'][p]
 align=list(v)==list(I)==list(Z)==[l[0]for l in lines[p]]
 selected=align and p in held
 E=sum(x[4]for x in lines[p])==len(marks[p])
 conservative=E and p not in {'f105r','f113r','f114r','f114v','f115r'}
 stats=defaultdict(list);heads=[];anchors=[];edits=[];firsts=[]
 for n,(a,b,s)in v.items():
  t0=detail(s);stats['lines'].append(t0)
  if a:edits.append(n);stats['opening'].append(t0)
  else:stats['interior'].append(t0)
  if not selected:continue
  if n in stars:stats['nearstar'].append(t0)
  if n-1 not in I:continue # no previous terminator: exclude line 1 and any gap
  proof=[n in stars,I[n][0],Z[n][0],I[n-1][1],Z[n-1][1]]
  if all(proof):
   anchors.append(n)
   stats['strong'].append(t0)
   firsts.append([n,(tok(s)or['?'])[0]])
   if n not in uncertain[p] and n-1 not in uncertain[p]:stats['boxes_ok'].append(t0)
   if conservative:stats['conservative'].append(t0)
   stats['plant'].append(detail(t+'.'+s));stats['after'].append(detail('x.'+t+'.'+s))
  elif not any(proof):stats['negative'].append(t0)
 # Generous non-local bounds. Intervals run start through the next *marked* opening, or page end.
 # This also counts every intervening unmarked unit and any ambiguous line. 
 for n in anchors:
  for key,A in [('tag_span',edits),('weak_span',anchors)]:
   b=next((k for k in A if k>n),max(v)+1)
   DD={k:s for k,(_,_,s)in v.items()if n<=k<b}
   heads.append((key,n,b,int(any(t in tok(s)for s in DD.values())),int(hit(DD,[t],True))))
 ss={key:dict(n=sum(h[0]==key for h in heads),literal_anywhere=sum(h[3]for h in heads if h[0]==key),relaxed_anywhere=sum(h[4]for h in heads if h[0]==key))for key in ['tag_span','weak_span']}
 groups=['lines','opening','interior','nearstar','strong','negative','boxes_ok','conservative','plant','after']
 out={g:fields(stats[g])for g in groups}
 return dict(p=p,selected=selected,align=align,conservative_face=conservative,scores=out,spans=ss,star_agreed_start=firsts,edited_starts=edits)
def crosswalk(A,D):
 # No editorial/physical restriction on these 44 archive rows.
 out=[];H=author()['H']
 for p,n in A['other_lines']['hits']+A['heads']['hits']:
  I=D['IT'][p];Z=D['ZL'][p]
  w=H[p][p+'.'+str(n)].replace('!','')
  # Unique same-face IT reproduction, not a short string lookup.
  assert [k for k,(_,_,x)in I.items()if x==w]==[n]
  assert list(I)==list(Z)==[v[0]for v in lines[p]]
  out.append(dict(page=p,line=n,H_equals_IT=True,IT_start=I[n][0],ZL_start=Z[n][0],
   ZL_same_first=tok(Z[n][2])[0]==t,nearest_star=assign(p).get(n)))
 return dict(n=len(out),H_equals_IT=sum(v['H_equals_IT']for v in out),
  IT_start=sum(v['IT_start']for v in out),ZL_start=sum(v['ZL_start']for v in out),
  same_first=sum(v['ZL_same_first']for v in out),star_hits=sum(bool(v['nearest_star'])for v in out),rows=out)
def run():
 D={e:read(e)for e in ['IT','ZL']}
 data={}
 for e in D:
  P=[column(p,e,D)for p in held]
  groups={g:{k:sum(u['scores'][g][k]for u in P)for k in detail('.')}for g in P[0]['scores']}
  spans={g:{k:sum(u['spans'][g][k]for u in P)for k in P[0]['spans'][g]}for g in P[0]['spans']}
  assert groups['strong']['n']==133 and groups['plant']['hard']==133 and groups['after']['prefix']==0
  data[e]=dict(n_selected=sum(u['selected']for u in P),groups=groups,spans=spans,top=Counter(x for u in P for n,x in u['star_agreed_start']).most_common(7),panels=P)
 ar=archive()
 return dict(archive=ar,crosswalk=crosswalk(ar,D),historical=controls(),checks=data)
if __name__=='__main__':print(json.dumps(run(),indent=2))

