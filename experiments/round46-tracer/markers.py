"""Exact operationalization of P2 and, secondarily, INV-020; tags in primary words never enter the geometry."""
from bridge import *
from math import comb
from statistics import median
P2={'ytedy':'[BEGIN_STEP]', 'yt':'[STEP]', 'daiin':'[PROCEED]'}
INV={'tedy':'[THEN]', 'yt':'[STEP]', 'daiin':'[PROCEED]'}
G=R/'round3-star-geometry'
faces=['f'+str(m)+s for m in [105,106,113,114] for s in 'rv']
omitleaf={f[:-1] for f in cards}
assert len(omitleaf)==11 and all(f[:-1]not in omitleaf for f in faces)
def groups(raw,join=False):
 # Retain a compound containing a code or other unknown inside its word but make that code opaque.
 # <-> and paragraph flags split even if the output will contain zero groups on one side.
 for s in re.split(r'<->|<%>|<\$>',raw):
  t=re.sub(r'<[^>]*>','',s)
  t=re.sub(r'@\d{3};|\[[^\]]*\]|\{[^}]*\}','?',t)
  w=[z for z in re.split(r'[.\s]+',t.replace(',','' if join else '.'))if z]
  if w:yield w
def linewords(raw,join=False):
 return list(itertools.chain.from_iterable(groups(raw,join)))
def submark(w,markers,sub=False):
 if not sub:return w if w in markers else None
 # Leftmost occurrence only per token, longest at that point.
 m=re.search('|'.join(sorted(markers,key=lambda x:(-len(x),x))),w)
 return m[0] if m else None
def countedges(records,markers,sub=False):
 counts={m:Counter()for m in [*markers,'ALL']}
 for r in records:
  n=len(r)
  for j,w in enumerate(r):
   x=submark(w,markers,sub)
   for name in ('ALL',x):
    if not name:continue
    c=counts[name];c['groups']+=1
    c['all_edge_groups']+=int(min(j,n-1-j)==0)
    c['all_slack_groups']+=int(min(j,n-1-j)<=1)
    if x:
     c['hits']+=1;c['first']+=int(j==0);c['last']+=int(j==n-1)
     c['edge']+=int(j==0 or j==n-1);c['slack']+=int(j<=1 or j>=n-2)
 for m,c in counts.items():
  # groups is marker mass for per-type rows; keep the denominator for all words only in ALL.
  if m!='ALL':
   for k in ['groups','all_edge_groups','all_slack_groups']:c.pop(k,None)
  for k in ['hits','first','last','edge','slack']:c[k]+=0
  n=c['hits'];c['strict_over_80_needs']=4*n//5+1 if n else None
  for mode in ['edge','slack']:
   c[mode+'_rate']=round(c[mode]/n,8)if n else None
   c[mode+'_additional_required']=max(0,4*n//5+1-c[mode])if n else None
 return counts
def demo_markers():
 aligned=[];unaligned=[];nums=[];ty=Counter();equal=0;cb=Counter()
 for f,rr in cards.items():
  for num,(vm,d)in enumerate(rr,1):
   if len(vm)==len(d):equal+=1
   for j,w in enumerate(vm):
    rec=dict(face=f,demo_ordinal=num,position=j+1,n=len(vm),spans=len(d),form=w)
    if w.isdigit():
     if len(vm)==len(d):rec['span']=d[j]
     nums.append(rec)
    if w in P2:
     if len(vm)==len(d):
      rec['exact']=d[j]==('marker',P2[w]);aligned.append(rec)
     else:unaligned.append(rec)
   for j,(cls,tag)in enumerate(d):
    if cls=='num':ty[tag]+=1
    if len(vm)==len(d)and tag in P2.values():cb[tag]+=1
 return dict(cards={f:len(v)for f,v in cards.items()},decimal=nums,number_span_count=ty,
             p2=countedges([vm for rows in cards.values()for vm,d in rows],P2),equal_count_rows=equal,aligned=aligned,unaligned=unaligned,equal_count_marker_outputs=cb)
def envelopes():
 ans={}
 for version in ['IT','ZL']:
  rs=list(rawrows(version))
  for unit in ['P0','all']:
   for mask in ['full','without_demo_leaves']:
    a=[r['raw']for r in rs if (unit=='all' or r['kind']==unit)and(mask=='full'or r['face'][:-1]not in omitleaf)]
    for join in [False,True]:
     rec=[w for raw in a for w in groups(raw,join)]
     x=':'.join([version,unit,mask,('join'if join else'split')])
     ans[x]=dict(rows=len(a),spans=len(rec),exact=countedges(rec,P2),substring=countedges(rec,P2,True),INV020_exact=countedges(rec,INV))
 return ans
def assign(rows,starlist):
 ys=[r[1]for r in rows]
 pitch=median(b-a for a,b in zip(ys,ys[1:]) if a and b and b>a)
 slots={};collisions=[]
 for j,y in enumerate(starlist):
  err,i=min((abs(y-v),i)for i,v in enumerate(ys)if v)
  if err>.6*pitch:continue
  if i in slots:collisions.append(i+1)
  if i not in slots or err<slots[i][0]:slots[i]=(err,j)
 return slots,dict(pitch=round(pitch,2),duplicate_ordinals=collisions)
def positions():
 lines=json.loads((G/'lines.json').read_text())['lines']
 stars=json.loads((G/'margins.json').read_text())
 published=json.loads((G/'results.json').read_text())['main']['aligned']
 detail={};allr=[]
 for f in faces:
  corpus=[r for r in rawrows('ZL')if r['page']==f and r['kind']=='P0']
  g=lines[f];Y=stars[f];slots,meta=assign(g,Y)
  assert [a[0]for a in g]==[r['n']for r in corpus]
  assert [g[i][0]for i in sorted(slots)]==[r['line']for r in published[f]]
  hashes=[]
  for i,(r,p)in enumerate(zip(corpus,g)):
   words=linewords(r['raw']);assert words
   near=lambda condition:any(condition(j)for j in range(max(0,i-1),min(len(g),i+2)))
   v=dict(face=f,locus=r['locus'],ordinal=i+1,n=len(words),row_ok=bool(p[1]),tag=int(p[4]),near_tag=near(lambda j:g[j][4]),
          star=(i in slots),near=near(lambda j:j in slots),near_missing=near(lambda j:not g[j][1]),star_number=(slots[i][1]+1 if i in slots else None),
          markers=[[j+1,w]for j,w in enumerate(words)if w in P2],source_sha16=asrow(words))
   hashes.append(v);allr.append(v)
  detail[f]=dict(**meta,total_stars=len(Y),mapped=len(slots),unmatched_numbers=[j+1 for j in range(len(Y))if j not in {k[1]for k in slots.values()}],detail=hashes)
 return detail,allr
def convolution(dists,obs):
 weights={0:1}
 for dst in dists:
  out=Counter()
  for k,m in weights.items():
   for j,v in dst.items():out[k+j]+=m*v
  weights=out
 n=sum(weights.values());high=sum(v for k,v in weights.items()if k>=obs)
 return dict(expected=round(sum(k*v for k,v in weights.items())/n,8),obs=obs,p_ge=float(format(high/n,'.11g')),numerator=str(high),denominator=str(n))
def nulls(rows,subset):
 bags=[];rots=[];obs=0;ev=0;unit=0
 for r in rows:
  if not subset(r):continue
  n=r['n'];m=[j-1 for j,w in r['markers']];k=len(m);edge={0,n-1};w=len(edge)
  unit+=n;ev+=k
  if k==0:continue
  obs+=sum(j in edge for j in m)
  dst={j:comb(w,j)*comb(n-w,k-j)for j in range(max(0,k-(n-w)),min(w,k)+1)}
  assert sum(dst.values())==comb(n,k)
  bags.append(dst)
  rots.append(Counter(sum((j+s)%n in edge for j in m)for s in range(n)))
 a=convolution(bags,obs);b=convolution(rots,obs)
 assert abs(a['expected']-b['expected'])<1e-6
 return dict(tokens=unit,hits=ev,uniform_without_repl=a,cyclic=b)
def geometry(rows,total):
 byline={(r['face'],r['ordinal']):r for r in rows};c=Counter();hits=Counter();distr=[];first=0
 for r in rows:
  near=[byline.get((r['face'],r['ordinal']+u),{})for u in (-1,0,1)]
  n=r['n'];m=[j for j,_ in r['markers']]
  edge={1,n};c['tokens']+=n;c['rows']+=1;c['no_height_rows']+=int(not r['row_ok']);c['paragraph_tags']+=r['tag'];c['marked_groups']+=len(m)
  for j,w in r['markers']:
   hits[w]+=1
   c['strict_first_on_star']+=int(j==1 and r['star'])
   c['either_edge_on_star']+=int(j in edge and r['star'])
   c['anywhere_on_star']+=int(r['star'])
   c['either_edge_near_star']+=int(j in edge and r['near'])
   c['anywhere_near_star']+=int(r['near'])
   c['anywhere_near_star_or_missing']+=int(r['near'] or r['near_missing'])
   c['all_strict_first']+=int(j==1)
   c['all_either_edge']+=int(j in edge)
  if not r['star']:continue
  c['mapped']+=1;c['tag']+=r['tag'];c['near_tag']+=int(r['near_tag'])
  c['first']+=int(1 in m);c['edge']+=int(any(z in edge for z in m));c['line']+=bool(m)
  c['within_one_edge']+=int(any(j in (1,q['n'])for q in near for j,_ in q.get('markers',[])))
  c['within_one_line']+=int(any(q.get('markers')for q in near))
  first+=int(1 in m)
  if m:distr.append(Counter(sum((j-1+s)%n==0 for j in m)for s in range(n)))
 c['marginal_stars']=total
 return dict(counts=c,markers=hits,strict_first_null=convolution(distr,first),edge_null={k:nulls(rows,p)for k,p in [('all',lambda r:True),('star',lambda r:r['star']),('near',lambda r:r['near'])]})
def stars():
 detail,rows=positions()
 n=sum(r['total_stars']for r in detail.values())
 emp=geometry(rows,n)
 cycle=itertools.cycle(P2)
 altered=[dict(r,markers=[[1,next(cycle)]]if r['star']else [])for r in rows]
 planted=geometry(altered,n)
 assert planted['counts']['strict_first_on_star']==emp['counts']['mapped']==planted['counts']['marked_groups']
 return dict(page_data=detail,observations=emp,exact_planted=planted)
if __name__=='__main__':
 out=dict(web=demo_markers(),envelope=envelopes(),physical=stars())
 dump('markers.json',out)
 print('Web',out['web']['p2']['ALL'],out['web']['number_span_count'])
 for x,r in out['envelope'].items():
  if ':P0:'in x and 'split'in x:print(x,r['exact']['ALL'])
 print('Physical',out['physical']['observations']['counts'])

